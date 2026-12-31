"""Controllo finale delle 40 tracce A2 prima di metterle nel sito (30/12/2026).

Per ogni a2-traccia-NN.mp3 della cartella: titolo e numero nei tag ID3; un solo silenzio di circa 10 s (le due letture);
le due metà ritrascritte con faster-whisper «small» e confrontate con il testo della traccia (stesso numero!);
parole al minuto del parlato. Se tutto è in regola copia gli MP3 in esameb1/audio-a2/ e scrive dati/audio_a2.json.

Uso: python controlla_audio_a2.py CARTELLA [--copia]
"""
import json, re, subprocess, sys, shutil, difflib, unicodedata
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
TESTI = QUI / "A2_testi_audio.txt"
SOGLIA = 0.88  # intera lettura: la stessa registrazione ritrascritta due volte dà fino a 0,04 di differenza (traccia 14: 0,899 e 0,935); ogni pezzo ha già passato 0,95 nel generatore


def norm(t):
    from genera_audio_a2 import normalizza  # stessa normalizzazione del generatore (numeri in lettere)
    return normalizza(t)


def testo_detto(n, corpo):
    """Tutto quello che la voce dice nella traccia n, nell'ordine (senza nomi di chi parla)."""
    out = []
    for riga in corpo.strip().splitlines()[1:]:
        riga = riga.strip()
        m = re.match(r"^(Annuncio|Messaggio|Persona|Notizia) (\d+): (.+)$", riga)
        if m:
            out += [f"{m.group(1)} {m.group(2)}.", m.group(3)]
            continue
        m = re.match(r"^([A-ZÀ-Ü][\wà-ü']+): (.+)$", riga)
        out.append(m.group(2) if m else riga)
    return " ".join(out)


def ffprobe(f, chiave):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", chiave, "-of", "default=nw=1:nk=1", str(f)],
                          capture_output=True, text=True).stdout.strip()


def silenzi(f, minimo):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", f"silencedetect=noise=-50dB:d={minimo}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    dur = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r)]
    return list(zip(ini, dur))


def main():
    cart = Path(sys.argv[1])
    from genera_audio_a2 import tracce
    from faster_whisper import WhisperModel
    w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    righe, errori = [], []
    for n, nome, titolo, corpo in tracce(TESTI):
        f = cart / nome
        if not f.exists():
            errori.append(f"{nome}: manca")
            continue
        durata = float(ffprobe(f, "format=duration"))
        tag = ffprobe(f, "format_tags=title")
        if tag != f"Traccia {n:02d} · {titolo}":
            errori.append(f"{nome}: tag titolo «{tag}»")
        lunghi = [s for s in silenzi(f, 5) if s[1] >= 5]
        if len(lunghi) != 1 or not 9.5 <= lunghi[0][1] <= 11.0:
            errori.append(f"{nome}: atteso un solo silenzio di ~10 s, trovati {lunghi}")
            continue
        taglio = lunghi[0][0] + lunghi[0][1] / 2
        # le due letture tagliate e ritrascritte separatamente (sul file intero la trascrizione «scivola» dopo la pausa)
        import librosa
        a, sr = librosa.load(str(f), sr=16000, mono=True)
        k = int(taglio * sr)
        parti = [" ".join(s.text for s in w.transcribe(x, language="it", beam_size=5, condition_on_previous_text=False)[0])
                 for x in (a[:k], a[k:])]
        rif = norm(testo_detto(n, corpo))
        sim = [round(difflib.SequenceMatcher(None, rif, norm(p)).ratio(), 3) for p in parti]
        ppm = round(len(rif) / max(1, lunghi[0][0]) * 60, 1)
        if min(sim) < SOGLIA:
            errori.append(f"{nome}: somiglianza con il testo della traccia {n} {sim}")
        righe.append({"numero": n, "titolo": titolo, "durata_s": round(durata), "somiglianza": sim,
                      "parole_al_minuto_con_pause": ppm, "silenzio_s": round(lunghi[0][1], 1)})
        print(f"{n:02d} {round(durata):4d} s  silenzio {lunghi[0][1]:.1f} s  somiglianza {sim}  {ppm} parole/min  {titolo}", flush=True)
    print("ERRORI:" if errori else "tutte le 40 tracce in regola", *errori, sep="\n")
    if errori or "--copia" not in sys.argv:
        return 1 if errori else 0
    dest = QUI.parent / "audio-a2"
    dest.mkdir(exist_ok=True)
    for r in righe:
        shutil.copy(cart / f"a2-traccia-{r['numero']:02d}.mp3", dest / f"a2-traccia-{r['numero']:02d}.mp3")
    (QUI.parent / "dati" / "audio_a2.json").write_text(json.dumps(
        {"_nota": "Tracce del libro «Test Italiano A2 Permesso di Soggiorno», pagina /audio-a2/ (noindex, fuori sitemap, senza AdSense). "
                  "File in esameb1/audio-a2/, generati con audio-a2-sorgente/genera_audio_a2.py e controllati con controlla_audio_a2.py: "
                  "testo due volte con 10 s di silenzio, somiglianza della ritrascrizione con il testo per ciascuna lettura.",
         "tracce": righe}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("copiati in", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
