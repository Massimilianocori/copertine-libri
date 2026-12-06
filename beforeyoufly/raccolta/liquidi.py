"""Ricontrollo mensile delle regole sui liquidi (dati/aeroporti.json).

Uso (dalla radice del repository):
    python3 -I beforeyoufly/raccolta/liquidi.py

Dal 6/12/2026 solo un client semplice (urllib, User-Agent «Python-urllib/3 (client semplice, nessun browser)»): tolta la vecchia
modalità BYF_BROWSER=1 (Chromium headless). Nessun browser, nessun JavaScript, nessun blocco aggirato.

Per ogni aeroporto scarica la pagina ufficiale e controlla che ogni frase citata sia ancora presente, parola per parola; per gli aeroporti
aggiunti dal 5/11/2026 (campo "impronta") controlla anche che il testo tra la prima e l'ultima frase citata non sia cambiato.
NON modifica i dati: stampa un rapporto. Se una frase manca, la regola può essere cambiata: aprire la pagina, leggerla,
aggiornare a mano dati/aeroporti.json (frasi, regola, data del controllo) e rigenerare il sito.
I siti che bloccano le richieste semplici o caricano il testo con JavaScript escono come «[DA LEGGERE A MANO]»: la data resta quella
dell'ultima lettura buona; si leggono solo a mano da un browser vero, mai aggirando il blocco.
"""
import hashlib
import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
UA = "Python-urllib/3 (client semplice, nessun browser)"


def norm(s):
    """Spazi uniti; dal 5/11/2026 anche senza lo spazio prima della punteggiatura che lasciano i tag (Aena: "100 ml , placed"),
    sia nel testo della pagina sia nelle frasi citate, così una frase copiata dalla pagina si ritrova uguale."""
    return re.sub(r" ([,.;:!?])", r"\1", re.sub(r"\s+", " ", s.replace("\xa0", " "))).strip()


def testo_html(h):
    h = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", h)
    return norm(unescape(re.sub(r"<[^>]+>", " ", h)))


def impronta_zona(testo, frasi):
    """sha256 (16 caratteri) del testo normalizzato della pagina dalla prima all'ultima frase citata; None se una frase manca.
    Salvata in dati/aeroporti.json ("impronta") per gli aeroporti aggiunti dal 5/11/2026: se cambia, il testo attorno alle frasi è cambiato."""
    pos = [(testo.find(norm(x)), len(norm(x))) for x in frasi]
    if not pos or any(i < 0 for i, _ in pos):
        return None
    a, b = min(i for i, _ in pos), max(i + n for i, n in pos)
    return hashlib.sha256(testo[a:b].encode("utf-8")).hexdigest()[:16]


def diretta(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-GB,en;q=0.9", "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, testo_html(r.read().decode("utf-8", "replace"))


def main():
    d = json.loads((RADICE / "dati" / "aeroporti.json").read_text(encoding="utf-8"))
    voci = []
    for a in d["aeroporti"] + d["nazionali"]:
        voci.append(a)
        if a.get("fonte2"):  # seconda pagina ufficiale citata (es. FAQ del gestore)
            voci.append({"iata": a.get("iata", "") + " (2)", "slug": a["slug"], "nome": a["nome"], "url": a["fonte2"]["url"],
                         "lettura": "diretta" if a.get("lettura") == "diretta" and a["fonte2"].get("impronta") else "browser",
                         "citazioni": a["fonte2"].get("citazioni", []), "impronta": a["fonte2"].get("impronta")})
    risultati = {}
    for a in voci:
        try:
            s, t = diretta(a["url"])
            risultati[a["url"]] = (s, t)
        except Exception as e:  # noqa: BLE001
            risultati[a["url"]] = (getattr(e, "code", 0), "")
    problemi = 0
    for a in voci:
        s, t = risultati[a["url"]]
        mancano = [q for q in a["citazioni"] + a.get("eccezioni", []) if norm(q) not in t]
        if not t:
            print(f"[DA LEGGERE A MANO] {a.get('iata', a['slug'])} {a['nome']}: pagina non leggibile con un client semplice (HTTP {s}); "
                  f"data lasciata al {a.get('controllato_il')}, da leggere a mano senza aggirare il blocco – {a['url']}")
            problemi += 1
        elif mancano:
            print(f"[CAMBIATA?] {a.get('iata', a['slug'])} {a['nome']}: {len(mancano)} frasi non trovate"
                  + (" (pagina letta col browser fino a novembre 2026: forse il testo si carica solo con JavaScript; da leggere a mano)"
                     if a.get("lettura") == "browser" else "") + f" – {a['url']}")
            for q in mancano:
                print("     -", q[:120])
            problemi += 1
        elif a.get("impronta") and impronta_zona(t, a["citazioni"] + a.get("eccezioni", [])) != a["impronta"]:
            print(f"[ZONA CAMBIATA] {a.get('iata', a['slug'])} {a['nome']}: frasi presenti, ma il testo tra la prima e l'ultima è cambiato "
                  f"(impronta {impronta_zona(t, a['citazioni'] + a.get('eccezioni', []))} invece di {a['impronta']}): rileggere la pagina – {a['url']}")
            problemi += 1
        else:
            print(f"[OK] {a.get('iata', a['slug'])} {a['nome']}")
    print(f"\n{len(voci) - problemi} pagine invariate su {len(voci)}; {problemi} da controllare.")
    sys.exit(1 if problemi else 0)


if __name__ == "__main__":
    main()
