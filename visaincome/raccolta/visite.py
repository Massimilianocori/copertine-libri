"""Legge dal contatore pubblico (GoatCounter, rete-siti) le pagine del sito con almeno una visita negli ultimi 28 giorni e scrive
visaincome/dati/pagine_con_visite.json (dal 4/12/2026).

Uso (dalla radice del repository):
    python3 -I visaincome/raccolta/visite.py

Serve a genera.py per il «testo aggiunto» dell'audit AdSense del 26/11/2026 (sezione 4.3, punti 2 e 3): i blocchi nuovi (andamento dei
consigli australiani, cambi dell'elenco SELT, note delle pagine es/visados) compaiono solo sulle pagine elencate qui. L'elenco è
CONGELATO: genera.py legge il file e non chiama il contatore; una pagina entra o esce solo rilanciando questo script (decisione, non routine).
Nessun dato personale: il contatore dà solo percorso e numero di visite.
"""
import json
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
USCITA = RADICE / "dati" / "pagine_con_visite.json"
API = "https://rete-siti.goatcounter.com/api/v0/stats/hits"
SITO = "/visaincomechecker.com"
FAMIGLIE = ("australian-citizenship-ceremony-wait-times/", "uk-english-test/", "es/visados/")
GIORNI = 28


def main():
    a = date.today()
    da = a - timedelta(days=GIORNI - 1)
    tot, visti = {}, []
    while True:
        u = f"{API}?start={da}T00:00:00Z&end={a}T23:59:59Z&limit=100" + ("&exclude_paths=" + ",".join(map(str, visti)) if visti else "")
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}), timeout=60))
        if not d.get("hits"):
            break
        for h in d["hits"]:
            tot[h["path"]] = h["count"]
            visti.append(h["path_id"])
        if not d.get("more"):
            break
        time.sleep(0.4)
    pagine = {}
    for p, n in tot.items():
        if not p.startswith(SITO + "/") or "/clic/" in p:
            continue
        rel = p[len(SITO) + 1:].split("?")[0].split("#")[0]
        rel = rel if rel.endswith("/") or rel.endswith(".html") else rel + "/"
        if rel.startswith(FAMIGLIE) and rel not in FAMIGLIE and (RADICE / "sito" / rel / "index.html").exists():
            pagine[rel] = pagine.get(rel, 0) + n
    if len(pagine) < 20:
        sys.exit(f"ERRORE: solo {len(pagine)} pagine con visite: file non scritto")
    dati = {"_nota": "Generato da raccolta/visite.py: non modificare a mano. Percorso -> visite negli ultimi 28 giorni (contatore pubblico GoatCounter).",
            "fonte": API, "dal": da.isoformat(), "al": a.isoformat(), "famiglie": list(FAMIGLIE),
            "pagine": dict(sorted(pagine.items(), key=lambda x: (-x[1], x[0])))}
    USCITA.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Scritto {USCITA}: {len(pagine)} pagine con visite dal {da} al {a} ("
          + ", ".join(f"{f}: {sum(1 for p in pagine if p.startswith(f))}" for f in FAMIGLIE) + ")")


if __name__ == "__main__":
    main()
