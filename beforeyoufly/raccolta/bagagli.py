"""Ricontrollo mensile del bagaglio a mano (Before You Fly).

Uso (dalla radice del repository):
    python3 -I beforeyoufly/raccolta/bagagli.py            # legge e aggiorna dati/bagagli.json
    python3 -I beforeyoufly/raccolta/bagagli.py --prova    # legge e stampa il rapporto, non scrive nulla

Dal 6/12/2026 solo un client semplice (urllib, User-Agent «Python-urllib/3 (client semplice, nessun browser)»): nessun browser,
nessun JavaScript, nessun blocco aggirato. Prima usava Chromium headless: non più ammesso.

Per ogni compagnia di dati/bagagli.json (e per le pagine ufficiali UE della regola sull'oggetto personale) chiede ogni pagina ufficiale
UNA volta e controlla che ogni frase citata sia ancora nel testo, parola per parola (spazi normalizzati). Nuovi tentativi solo per errori
di rete (fino a 3, con attesa), sempre dentro una scadenza complessiva di SCADENZA_RICHIESTA secondi per pagina (tentativi, attese e
lettura del corpo compresi: un sito che risponde a gocce o tiene aperta la connessione non ferma il giro; dal 6/12/2026); una risposta 429
si rimette in coda e si richiede dopo una pausa lunga (fino a 2 giri). Esiti:
  [OK]                    tutte le frasi presenti su tutte le pagine della compagnia: controllato_il = oggi, lettura «diretta»,
                          tolti ultimo_tentativo_fallito / ultimo_errore;
  [DA LEGGERE A MANO]     403 o altro errore HTTP, pagina anti-robot, pagina senza testo (si carica con JavaScript), rinvii in giro,
                          errore di certificato, connessione chiusa, 429 anche dopo i nuovi giri: controllato_il NON cambia (la pagina
                          del sito continua a mostrare la data dell'ultima lettura buona), ultimo_tentativo_fallito = oggi e
                          ultimo_errore = il motivo;
  [CAMBIATA?]             pagina leggibile ma con frasi che mancano: controllato_il NON cambia, ultimo_errore lo dice; si apre la pagina,
                          si rileggono misure, pesi e tariffe e si aggiorna dati/bagagli.json a mano (frasi, cm, pollici, incluso).
Il testo delle pagine leggibili va in raccolta/.cache/bagagli/ (escluso da git); una pagina di blocco non sovrascrive la copia buona.
La data generale controllato_il del file = giorno dell'ultimo giro completo. Esce con 1 se c'è qualcosa da controllare.
Ci vogliono 5-15 minuti: al massimo SCADENZA_RICHIESTA (60 s) per pagina, 53 pagine con 2 s di pausa (al peggio circa 55 minuti, più
2 giri da 5 minuti se ci sono risposte 429; il 6/12/2026 il giro completo ha preso 12 min 39 s, con 10 pagine ferme alla scadenza).
"""
import json
import re
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "dati" / "bagagli.json"
CACHE = RADICE / "raccolta" / ".cache" / "bagagli"
UA = "Python-urllib/3 (client semplice, nessun browser)"
TENTATIVI_RETE, PAUSA_TRA_PAGINE, GIRI_429, PAUSA_429 = 3, 2, 2, 300
SCADENZA_RICHIESTA = 60  # secondi in tutto per una pagina (6/12/2026): un solo sito non può fermare il giro
MIN_TESTO = 500
ANTI_ROBOT = ("Just a moment", "Attention Required", "Pardon Our Interruption", "verify that you're not a robot", "Access Denied",
              "Access Restricted", "You are being rate limited", "experiencing high demand", "Enable JavaScript and cookies",
              "Request unsuccessful", "captcha")


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ").replace("​", "").replace(" ", " ")).strip()


def norm2(s):
    """Anche senza lo spazio che i tag lasciano prima della punteggiatura."""
    return re.sub(r" ([,.;:!?])", r"\1", norm(s))


def testi(h):
    """Varianti del testo della pagina (tag come spazio o come niente), senza script, stili e commenti."""
    h = re.sub(r"(?is)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>|<!--.*?-->", " ", h)
    a = norm(unescape(re.sub(r"<[^>]+>", " ", h)))
    b = norm(unescape(re.sub(r"<[^>]+>", "", h)))
    return [a, b, norm2(a), norm2(b)]


def nome_file(u):
    return re.sub(r"[^a-zA-Z0-9]+", "_", re.sub(r"^https?://", "", u))[:120] + ".txt"


def voci(d):
    """[(chiave, etichetta, fonte, url, [frasi])]: chiave = indice della compagnia o "ue"."""
    v = []
    for i, C in enumerate(d["compagnie"]):
        cits = [c for b in C["borse"] for c in b["cit"]] + [c for t in C["tariffe"] for c in t["cit"]] + C["avvisi"] + C.get("extra", [])
        for k, f in C["fonti"].items():
            v.append((i, C["nome"], k, f["url"], sorted({norm(" ".join(c["righe"])) for c in cits if c["f"] == k})))
    U = d["ue"]
    for k, f in U["fonti"].items():
        frasi = {norm(" ".join(c["righe"])) for c in U["citazioni"] if c["f"] == k}
        if k == "oeil":
            frasi |= {f"{x['data'][8:10]}/{x['data'][5:7]}/{x['data'][:4]} {x['evento']}" for x in U["iter"]}
        v.append(("ue", "UE", k, f["url"], sorted(frasi)))
    return v


def _tentativo(req, u, fine, out):
    """Un tentativo: out = (stato, url finale, html, motivo con prefisso "rete:" se si può ritentare). Lettura a blocchi fino a «fine»."""
    try:
        with urllib.request.urlopen(req, timeout=max(1.0, min(45.0, fine - time.monotonic()))) as r:
            pezzi = []
            while True:
                if time.monotonic() > fine:
                    out[:] = [0, u, "", f"nessuna risposta completa entro {SCADENZA_RICHIESTA} s (scadenza della richiesta)"]
                    return
                x = r.read(65536)
                if not x:
                    break
                pezzi.append(x)
            out[:] = [r.status, r.geturl(), b"".join(pezzi).decode("utf-8", "replace"), ""]
    except urllib.error.HTTPError as e:
        try:
            corpo = e.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            corpo = ""
        out[:] = [e.code, u, corpo, f"rinvii in giro (HTTP {e.code})" if 300 <= e.code < 400 else f"HTTP {e.code}"]
    except (ssl.SSLError, ssl.CertificateError) as e:
        out[:] = [0, u, "", f"errore di certificato ({e})"]
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLError):
            out[:] = [0, u, "", f"errore di certificato ({e.reason})"]
        else:
            out[:] = [0, u, "", f"rete:non raggiungibile ({e.reason})"]
    except Exception as e:  # noqa: BLE001  (RemoteDisconnected, timeout...)
        out[:] = [0, u, "", "rete:connessione chiusa senza risposta" if "RemoteDisconnected" in repr(e) else f"rete:errore di rete ({e!r})"]


def chiedi(u):
    """(stato, url finale, html, motivo dell'errore o ""). Nuovi tentativi solo per errori di rete; scadenza complessiva SCADENZA_RICHIESTA s
    (il tentativo gira in un thread: se il server non chiude, si smette di aspettare alla scadenza)."""
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en-GB,en;q=0.9", "Accept": "text/html,*/*"})
    fine, motivo, scaduta = time.monotonic() + SCADENZA_RICHIESTA, "", False
    for t in range(TENTATIVI_RETE):
        if fine - time.monotonic() < 2:
            scaduta = True
            break
        out = [0, u, "", f"nessuna risposta entro {SCADENZA_RICHIESTA} s (scadenza della richiesta)"]
        th = threading.Thread(target=_tentativo, args=(req, u, fine, out), daemon=True)
        th.start()
        th.join(max(0.0, fine - time.monotonic()) + 1)
        if th.is_alive():
            return 0, u, "", f"nessuna risposta entro {SCADENZA_RICHIESTA} s (scadenza della richiesta)"
        stato, finale, html, motivo = out
        if not motivo.startswith("rete:"):
            return stato, finale, html, motivo
        motivo = motivo[len("rete:"):]
        time.sleep(min(5 * (t + 1), max(0.0, fine - time.monotonic())))
    if scaduta:
        motivo = (motivo + "; " if motivo else "") + f"nessuna risposta entro {SCADENZA_RICHIESTA} s (scadenza della richiesta)"
    return 0, u, "", motivo


def esito(s, fin, h, err, u):
    """(motivo per cui la pagina non è leggibile, o None; [varianti del testo])."""
    tt = testi(h) if h else [""] * 4
    t = tt[0]
    if any(x.lower() in t[:3000].lower() for x in ANTI_ROBOT) and len(t) < 5000:
        return f"pagina anti-robot ({err or f'HTTP {s}'})", tt
    if err:
        return err, tt
    if s != 200:
        return f"HTTP {s} (pagina anti-robot o non pronta)", tt
    if len(t) < MIN_TESTO:
        altro = urllib.parse.urlparse(fin).hostname != urllib.parse.urlparse(u).hostname
        return "pagina senza testo: si carica con JavaScript" + (f" (rinvio a {urllib.parse.urlparse(fin).hostname})" if altro else ""), tt
    return None, tt


def main():
    prova = "--prova" in sys.argv
    oggi = date.today().isoformat()
    raw = DATI.read_text(encoding="utf-8")
    d = json.loads(raw)
    V = voci(d)
    urls = sorted({u for *_, u, _ in V})
    letti, coda = {}, []
    for u in urls:
        letti[u] = chiedi(u)
        print(f"  {letti[u][0]} {u} {letti[u][3]}", flush=True)
        if letti[u][0] == 429:
            coda.append(u)
        time.sleep(PAUSA_TRA_PAGINE)
    for giro in range(GIRI_429):  # 429: non è un blocco, si riprova più tardi
        if not coda:
            break
        print(f"  {len(coda)} pagine con 429: nuovo giro tra {PAUSA_429} s", flush=True)
        time.sleep(PAUSA_429)
        ancora = []
        for u in coda:
            letti[u] = chiedi(u)
            if letti[u][0] == 429:
                ancora.append(u)
            time.sleep(PAUSA_TRA_PAGINE)
        coda = ancora
    CACHE.mkdir(parents=True, exist_ok=True)
    per_pagina = {}
    for u, (s, fin, h, err) in letti.items():
        if s == 429:
            err = "HTTP 429 (troppe richieste) anche dopo i nuovi giri: rilanciare più tardi"
        motivo, tt = esito(s, fin, h, err, u)
        per_pagina[u] = (motivo, tt)
        if not motivo:
            (CACHE / nome_file(u)).write_text(f"STATUS {s}\nURL {u}\nFINALE {fin}\nLETTO {oggi} (urllib, client semplice)\n\n{tt[0]}", encoding="utf-8")
    stato = {}  # chiave -> {"ok": bool, "motivi": [...], "cambiata": bool}
    problemi = 0
    for chiave, etichetta, k, u, frasi in V:
        motivo, tt = per_pagina[u]
        st = stato.setdefault(chiave, {"ok": True, "motivi": [], "cambiata": False, "nome": etichetta})
        if motivo:
            print(f"[DA LEGGERE A MANO] {etichetta} ({k}): {motivo} – {u}")
            st["ok"] = False
            st["motivi"].append(f"fonte {k}: {motivo}")
            problemi += 1
            continue
        mancano = [q for q in frasi if not any(q in t or norm2(q) in t for t in tt)]
        if mancano:
            print(f"[CAMBIATA?] {etichetta} ({k}): {len(mancano)} frasi su {len(frasi)} non trovate – {u}")
            for q in mancano:
                print("     -", q[:140])
            st["ok"] = False
            st["cambiata"] = True
            st["motivi"].append(f"fonte {k}: pagina letta, {len(mancano)} frasi citate non trovate (rileggere a mano)")
            problemi += 1
        else:
            print(f"[OK] {etichetta} ({k}): {len(frasi)} frasi presenti")
    for chiave, st in stato.items():
        X = d["ue"] if chiave == "ue" else d["compagnie"][chiave]
        if st["ok"]:
            X["controllato_il"] = oggi
            for f in X["fonti"].values():
                if "lettura" in f:
                    f["lettura"] = "diretta"
            X.pop("ultimo_tentativo_fallito", None)
            X.pop("ultimo_errore", None)
        else:
            X["ultimo_tentativo_fallito"] = oggi
            X["ultimo_errore"] = ("richiesta semplice (urllib): " + "; ".join(st["motivi"])
                                  + ("; da rileggere a mano" if st["cambiata"] else "; pagina non letta, da leggere a mano"))
    d["controllato_il"] = oggi
    a_mano = sorted(st["nome"] for st in stato.values() if not st["ok"])
    ok = sum(1 for st in stato.values() if st["ok"])
    print(f"\n{len(V) - problemi} pagine con tutte le frasi su {len(V)}; {problemi} da controllare. Compagnie (e UE) aggiornate a oggi: {ok}; "
          f"con la data di prima: {len(a_mano)} ({', '.join(a_mano)}). Testi in {CACHE}")
    if not prova:
        DATI.write_text(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")
        print(f"Scritto {DATI}")
    sys.exit(1 if problemi else 0)


if __name__ == "__main__":
    main()
