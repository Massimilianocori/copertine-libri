"""Controllo ripetibile delle fonti di dati/locale_citta.json (testo locale delle pagine città, 14/12/2026).

Uso (dalla radice del repository):
    python3 esameb1/raccolta/locale_citta.py --controlla            # tutte le città
    python3 esameb1/raccolta/locale_citta.py --controlla macerata   # una città

Per ogni fonte di ogni città scarica la pagina con un client semplice (user agent dichiarato, nessun browser, nessun
aggiramento di blocchi: una pagina che non risponde resta «non riletta») e controlla che ogni frase di «citazioni» sia
ancora nel testo della pagina (spazi e apostrofi tipografici normalizzati). Per l'anagrafe del Ministero controlla i
campi nel file CSV. Le fonti «da_sedi_json» (elenchi ufficiali degli enti) le controlla già raccolta/raccogli.py; quelle
«da_cpia_json» sono frasi lette il 20/11/2026 per dati/cpia.json e si controllano che siano ancora lì.
Non scrive niente: stampa le frasi non trovate ed esce con 1 se ce ne sono. Una richiesta al secondo.
"""
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

DATI = Path(__file__).resolve().parent.parent / "dati"
UA = "Python-urllib/3 (client semplice, nessun browser)"
_cache = {}


def scarica(url):
    if url not in _cache:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                _cache[url] = r.read().decode("utf-8", "replace")
        except Exception as e:  # blocco, 403, 410, rete: la fonte resta non riletta
            _cache[url] = e
        time.sleep(1)
    return _cache[url]


def norma(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", t)))
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def main():
    solo = [a for a in sys.argv[1:] if not a.startswith("--")]
    dati = json.loads((DATI / "locale_citta.json").read_text(encoding="utf-8"))["citta"]
    cpia = {c["slug"]: json.dumps(c, ensure_ascii=False) for c in json.loads((DATI / "cpia.json").read_text(encoding="utf-8"))["cpia"]}
    mancanti = non_rilette = trovate = 0
    for sl, g in dati.items():
        if solo and sl not in solo:
            continue
        for k, f in g["fonti"].items():
            frasi = [x["testo"] for x in g["citazioni"] if x["fonte"] == k]
            if f.get("da_sedi_json") or not frasi:
                continue
            if f.get("da_cpia_json"):
                testo = norma(cpia[f["da_cpia_json"]].replace('\\"', '"'))
            else:
                pagina = scarica(f.get("file") or f["url"])
                if isinstance(pagina, Exception):
                    non_rilette += 1
                    print(f"NON RILETTA {sl} / {k}: {f['url']} ({pagina})")
                    continue
                testo = pagina if f.get("file") else norma(pagina)
            for frase in frasi:
                if (frase if f.get("file") else norma(frase)) in testo:
                    trovate += 1
                else:
                    mancanti += 1
                    print(f"NON TROVATA {sl} / {k}: «{frase}»")
    print(f"citazioni trovate {trovate}, non trovate {mancanti}, fonti non rilette {non_rilette}")
    sys.exit(1 if mancanti or non_rilette else 0)


if __name__ == "__main__":
    main()
