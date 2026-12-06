#!/usr/bin/env python3
"""Clic sul libro B1 (percorsi esameb1.eu/clic/libro-*) in un giorno, da GoatCounter.

Uso: python3 studio-business/strumenti/clic_libro.py [AAAA-MM-GG]   (default: ieri, UTC)
Scorre tutte le pagine di stats/hits con exclude_paths separati da virgola
(i clic sono pochi e non stanno nella prima pagina da 100).
"""
import datetime, json, sys, time, urllib.error, urllib.request

G = "https://rete-siti.goatcounter.com/api/v0"
UA = {"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}


def get(u):
    for _ in range(8):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(15)
                continue
            raise
    raise SystemExit("GoatCounter: troppe richieste (429)")


def clic(giorno):
    visti, trovati = [], {}
    while True:
        ex = ("&exclude_paths=" + ",".join(map(str, visti))) if visti else ""
        d = get(f"{G}/stats/hits?start={giorno}T00:00:00Z&end={giorno}T23:59:59Z&limit=100{ex}")
        hs = d.get("hits", [])
        for h in hs:
            visti.append(h["path_id"])
            if h["path"].lstrip("/").startswith("esameb1.eu/clic/libro"):
                trovati[h["path"]] = h["count"]
        if not d.get("more") or not hs:
            return trovati


if __name__ == "__main__":
    g = sys.argv[1] if len(sys.argv) > 1 else (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    t = clic(g)
    print(g, sum(t.values()), t)
