"""Rende le 40 tracce del libro «Test Italiano A2 Permesso di Soggiorno» (esameb1.eu/audio-a2).

Stesso metodo delle tracce del libro B1 (esameb1/audio-libro/genera_audio_chatterbox.py): Chatterbox Multilingual V3
(Resemble AI, licenza MIT), voci clonate dalle due clip sintetiche voci/ref-F.flac e voci/ref-M.flac (nessuna persona
reale); F2/M2 = stessa voce resa più grave, quando nello stesso testo servono due voci dello stesso sesso.
Ogni pezzo viene ritrascritto con faster-whisper «small» e rigenerato se la somiglianza con il testo è sotto SOGLIA.

Regole del file dei testi (A2_testi_audio.txt): italiano standard, lento (110-120 parole al minuto), 0,5 s tra le
battute, 2 s tra un messaggio e l'altro; i nomi prima dei due punti non si leggono, «Annuncio N», «Messaggio N»,
«Persona N», «Notizia N» sì; voci col sesso indicato.
Ogni file contiene il testo DUE volte (richiesta di Massimiliano del 30/12/2026): testo, 10 s di silenzio, lo stesso audio.

Uso: python genera_audio_a2.py A2_testi_audio.txt CARTELLA_USCITA [numeri tracce...]
Variabili: THREADS (thread torch), TEMPO (velocità applicata a ogni pezzo con rubberband, <1 = più lento).
"""
import re, sys, json, subprocess, tempfile, os, time, difflib, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf, librosa, torch

os.environ.setdefault("TQDM_DISABLE", "1")
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel

QUI = Path(__file__).resolve().parent
RIF = {"F": QUI.parent / "audio-libro" / "voci" / "ref-F.flac", "M": QUI.parent / "audio-libro" / "voci" / "ref-M.flac"}
SOGLIA, TENTATIVI = 0.95, 4
MAX_CARATTERI = 200
TEMPO = float(os.environ.get("TEMPO", "0.75"))  # 30/12/2026: Chatterbox parla a ~170 parole/min; 0,75 → ~125 nel parlato, ~115 con le pause
CFG = float(os.environ.get("CFG", "0.5"))  # cfg_weight di Chatterbox: più basso = parlato più lento e posato
F, M, M2, F2 = "F", "M", "M2", "F2"

PAUSA_BATTUTA = 0.5      # tra le battute e tra i paragrafi
PAUSA_FRASE = 0.25       # tra i pezzi della stessa battuta
PAUSA_ELEMENTI = 2.0     # tra un messaggio (annuncio, persona, notizia) e l'altro
PAUSA_DOPO_NUMERO = 0.8  # dopo «Annuncio uno.»
PAUSA_RIPETIZIONE = 9.0  # + 1 s di coda della prima lettura = 10 s di silenzio tra le due letture

# Voce di ogni testo letto da una persona sola, e degli elementi numerati (scelte dove il file dice «a scelta» o «F o M»)
VOCE_UNICA = {2: F, 4: F, 8: M, 10: F, 12: M, 16: M, 18: M, 20: F, 24: M, 26: F, 28: F, 32: M, 34: F, 36: M, 40: F}
VOCE_ELEMENTI = {6: [F, M, F2, M2, F], 14: [F, M, M2, F2, F], 22: [M, F, M2, F2, M], 30: [M, F, F2, M2, M],
                 38: [M, F, M2, F2, M]}
ELEMENTO = re.compile(r"^(Annuncio|Messaggio|Persona|Notizia) (\d+): (.+)$")

TESTO = [("e-mail", "email"), ('"', "")]
UNITA = "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici sedici diciassette diciotto diciannove".split()
DECINE = {2: "venti", 3: "trenta", 4: "quaranta", 5: "cinquanta", 6: "sessanta", 7: "settanta", 8: "ottanta", 9: "novanta"}


def lettere(n):
    if n < 20:
        return UNITA[n]
    if n < 100:
        d, u = DECINE[n // 10], n % 10
        if u in (1, 8):
            d = d[:-1]
        s = d + (UNITA[u] if u else "")
    elif n < 1000:
        c, r = n // 100, n % 100
        s = "cento" if c == 1 else UNITA[c] + "cento"
        if r // 10 == 8:
            s = s[:-1]
        s += lettere(r) if r else ""
    else:
        m, r = n // 1000, n % 1000
        s = ("mille" if m == 1 else lettere(m) + "mila") + (lettere(r) if r else "")
    return s[:-3] + "tré" if n > 20 and s.endswith("tre") else s


def numeri_in_lettere(t):
    return re.sub(r"\d+", lambda m: lettere(int(m.group())), t)


def da_dire(t):
    for a, b in TESTO:
        t = t.replace(a, b)
    return numeri_in_lettere(t)


def normalizza(t):
    t = re.sub(r"(\d)[.:,](\d)", r"\1 \2", t)
    t = numeri_in_lettere(t.replace("’", "'").replace("%", " per cento").replace("e-mail", "email")).lower()
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]+", " ", t).split()


def somiglianza(rif, trascr):
    a, b = normalizza(rif), normalizza(trascr)
    return max(difflib.SequenceMatcher(None, a, b).ratio(), difflib.SequenceMatcher(None, " ".join(a), " ".join(b)).ratio())


def silenzio(s):
    return np.zeros(int(SR * s), dtype=np.float32)


def gruppi(testo):
    out, cur = [], ""
    for fr in [x for x in re.split(r"(?<=[.!?])\s+", testo.strip()) if x]:
        prova = (cur + " " + fr).strip()
        if cur and len(prova) > MAX_CARATTERI:
            out.append(cur)
            cur = fr
        else:
            cur = prova
    return out + ([cur] if cur else [])


def taglia(a):
    _, (i, j) = librosa.effects.trim(a, top_db=50, frame_length=512, hop_length=128)
    m = int(SR * 0.04)
    return a[max(0, i - m):min(len(a), j + m)]


def ritocca(audio, altezza, tempo):
    """Voce più grave (F2/M2) e/o più lenta, con rubberband (formanti conservate)."""
    if altezza == 1.0 and tempo == 1.0:
        return audio
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, "a.wav"), os.path.join(t, "b.wav")
        sf.write(a, audio, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af",
                        f"rubberband=pitch={altezza}:tempo={tempo}:formant=preserved", b], check=True)
        return sf.read(b, dtype="float32")[0]


def pezzo(g, voce, seme):
    MODELLO.conds = CONDS[{M2: M, F2: F}.get(voce, voce)]
    dire = da_dire(g)
    migliore = None
    for k in range(TENTATIVI):
        torch.manual_seed(seme * 10 + k)
        t0 = time.time()
        a = taglia(MODELLO.generate(dire, language_id="it", cfg_weight=CFG).squeeze().numpy().astype(np.float32))
        a = ritocca(a, {M2: 0.89, F2: 0.92}.get(voce, 1.0), TEMPO)  # il controllo si fa sull'audio definitivo (rallentato)
        sec = time.time() - t0
        segs, _ = WHISPER.transcribe(librosa.resample(a, orig_sr=SR, target_sr=16000), language="it", beam_size=5)
        trascr = " ".join(s.text for s in segs).strip()
        s = somiglianza(g, trascr)
        prova = {"voce": voce, "testo": g, "detto": dire, "tentativo": k + 1, "somiglianza": round(s, 3),
                 "trascrizione": trascr, "durata": round(len(a) / SR, 2), "secondi_cpu": round(sec, 1)}
        print(f"   [{voce} t{k + 1} {s:.3f} {len(a) / SR:4.1f}s/{sec:4.0f}s] {g[:60]}", flush=True)
        if migliore is None or s > migliore[0]["somiglianza"]:
            migliore = (prova, a)
        if s >= SOGLIA:
            break
    LOG.append(migliore[0])
    a = migliore[1]
    PAROLATO[0] += len(normalizza(g))
    PAROLATO[1] += len(a) / SR
    return a


def sintesi(testo, voce):
    pezzi = []
    for g in gruppi(testo):
        CONTATORE[0] += 1
        pezzi += [pezzo(g, voce, CONTATORE[0]), silenzio(PAUSA_FRASE)]
    return np.concatenate(pezzi[:-1])


def tracce(file):
    testo = Path(file).read_text(encoding="utf-8")
    blocchi = re.split(r"^=== Traccia (\d+) \(file: (a2-traccia-\d+\.mp3)\) - (.+?)\s*$", testo, flags=re.M)
    for i in range(1, len(blocchi), 4):
        corpo = blocchi[i + 3].split("\n################")[0]
        yield int(blocchi[i]), blocchi[i + 1], blocchi[i + 2].strip(), corpo


def voci_dialogo(riga_voci):
    """«Voci: Impiegata F, Uomo M» → {"Impiegata": F, "Uomo": M}; il secondo dello stesso sesso diventa F2/M2."""
    out, visti = {}, set()
    for nome, sesso in re.findall(r"([A-ZÀ-Ü][\wà-ü']+) ([FM])\b", riga_voci):
        v = sesso if sesso not in visti else sesso + "2"
        visti.add(sesso)
        out[nome] = v
    return out


def elementi(n, corpo):
    righe = [r.strip() for r in corpo.strip().splitlines() if r.strip()]
    assert righe[0].startswith("Voci:"), (n, righe[0])
    parlanti = voci_dialogo(righe[0]) if n not in VOCE_UNICA and n not in VOCE_ELEMENTI else {}
    out = []
    for riga in righe[1:]:
        m = ELEMENTO.match(riga)
        if m:
            voce = VOCE_ELEMENTI[n][int(m.group(2)) - 1]
            out.append({"numero": f"{m.group(1)} {lettere(int(m.group(2)))}.", "voce": voce, "battute": [(voce, m.group(3))]})
            continue
        if not out:
            out.append({"numero": None, "voce": None, "battute": []})
        m = re.match(r"^([A-ZÀ-Ü][\wà-ü']+): (.+)$", riga)
        if parlanti:
            if not m or m.group(1) not in parlanti:
                raise SystemExit(f"traccia {n}: riga senza interlocutore noto: {riga[:60]}")
            out[-1]["battute"].append((parlanti[m.group(1)], m.group(2)))
        else:
            if n in VOCE_ELEMENTI:
                raise SystemExit(f"traccia {n}: riga fuori dagli elementi: {riga[:60]}")
            out[-1]["battute"].append((VOCE_UNICA[n], riga))
    return out


def rendi(n, nome_file, titolo, corpo, uscita):
    parti = [silenzio(0.7)]
    for k, e in enumerate(elementi(n, corpo)):
        if k:
            parti.append(silenzio(PAUSA_ELEMENTI))
        if e["numero"]:
            parti += [sintesi(e["numero"], e["voce"]), silenzio(PAUSA_DOPO_NUMERO)]
        for j, (v, t) in enumerate(e["battute"]):
            if j:
                parti.append(silenzio(PAUSA_BATTUTA))
            parti.append(sintesi(t, v))
    parti.append(silenzio(1.0))
    una = np.concatenate(parti)
    # 30/12/2026 (Massimiliano): il testo due volte, come al test: testo, 10 secondi di pausa, lo stesso audio
    audio = np.concatenate([una, silenzio(PAUSA_RIPETIZIONE), una[int(SR * 0.7):]])
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.89
    wav = uscita / nome_file.replace(".mp3", ".wav")
    sf.write(wav, audio, SR, subtype="PCM_16")
    mp3 = uscita / nome_file
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ac", "1", "-codec:a", "libmp3lame", "-b:a", "64k",
                    "-id3v2_version", "3", "-metadata", f"title=Traccia {n:02d} · {titolo}",
                    "-metadata", "album=Test Italiano A2 Permesso di Soggiorno", "-metadata", "artist=esameb1.eu",
                    "-metadata", f"track={n}/40", "-metadata", "comment=Voce sintetica. esameb1.eu/audio-a2",
                    str(mp3)], check=True)
    wav.unlink()
    return len(audio) / SR, mp3.stat().st_size


if __name__ == "__main__":
    uscita = Path(sys.argv[2])
    uscita.mkdir(parents=True, exist_ok=True)
    scelte = {int(x) for x in sys.argv[3:]}
    tutte = list(tracce(sys.argv[1]))
    assert [t[0] for t in tutte] == list(range(1, 41)), "servono le tracce 1-40 in ordine"
    for n, _, _, corpo in tutte:  # controllo della struttura prima di caricare il modello
        elementi(n, corpo)
    if os.environ.get("SOLO_CONTROLLO"):
        print("struttura ok: 40 tracce")
        sys.exit()
    MODELLO = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    SR = MODELLO.sr
    CONDS = {}
    for g, f in RIF.items():
        MODELLO.prepare_conditionals(str(f), exaggeration=0.5)
        CONDS[g] = MODELLO.conds
    WHISPER = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4")))
    for n, nome_file, titolo, corpo in tutte:
        if scelte and n not in scelte:
            continue
        LOG, CONTATORE, PAROLATO = [], [n * 1000 + int(os.environ.get("SEME", "0"))], [0, 0.0]  # SEME: altri semi per rifare una traccia
        t0 = time.time()
        durata, peso = rendi(n, nome_file, titolo, corpo, uscita)
        sotto = [x for x in LOG if x["somiglianza"] < SOGLIA]
        ppm = round(PAROLATO[0] / PAROLATO[1] * 60, 1)
        (uscita / f"{nome_file[:-4]}.log.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=1))
        (uscita / f"{nome_file[:-4]}.riepilogo.json").write_text(json.dumps(
            {"numero": n, "titolo": titolo, "durata": round(durata, 1), "byte": peso, "pezzi": len(LOG),
             "parole_al_minuto": ppm, "tempo": TEMPO, "cfg": CFG, "rigenerati": sum(x["tentativo"] > 1 for x in LOG),
             "sotto_soglia": sotto, "minuti_cpu": round((time.time() - t0) / 60, 1)}, ensure_ascii=False, indent=1))
        print(f"{n:02d} {durata:6.1f} s {peso / 1e6:5.2f} MB  {ppm} parole/min  pezzi {len(LOG)} sotto soglia {len(sotto)}  "
              f"{(time.time() - t0) / 60:.1f} min  {titolo}", flush=True)
