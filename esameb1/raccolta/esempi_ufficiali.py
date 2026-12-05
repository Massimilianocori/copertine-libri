"""Controllo ripetibile delle 6 pagine «esempi ufficiali» del 5/12/2026 di EsameB1 (genera_ufficiali.py, dati/esempi_ufficiali.json):
/esempi/cils-b2/, /esempi/celi-3/, /esempi/plida-b2/, /esempi/cils-a2/, /esempi/celi-1/, /esempi/plida-a2/.

Uso (dalla radice del repository):
    python3 esameb1/raccolta/esempi_ufficiali.py           # controlla fonti, frasi e file; esce con 1 se qualcosa non va
    python3 esameb1/raccolta/esempi_ufficiali.py --salva   # in più, se è tutto a posto, porta «verificato_il» a oggi e aggiorna i byte cambiati

Legge con un client semplice (campo «client» dei dati: nessun browser). Una fonte che risponde 403 o con un blocco anti-robot è una
fonte non usata: lo script lo segnala come errore e non prova mai ad aggirarlo.
1. ogni fonte risponde 200 e ogni frase in «citazioni» è ancora nel testo della fonte (HTML senza tag, PDF con pdftotext);
2. ogni file con link diretto risponde 200; tipo e dimensione uguali a quelli scritti (se cambiano: AVVISO, rileggere la descrizione);
3. CILS: ogni file è ancora linkato dalla pagina ufficiale del suo gruppo, e la pagina non ha file nuovi (AVVISO se ne ha);
4. PLIDA: ogni file è ancora nell'elenco che la pagina «Preparati all'esame» legge dal sito (campo «elenco» della fonte), al suo
   livello, e l'elenco non ha file nuovi (AVVISO se ne ha);
5. CELI (nessun link diretto: i file stanno su www.unistrapg.it, che al client semplice dà un errore di certificato): la pagina del
   CVCL linka ancora i file attesi («file_attesi»); i file non vengono aperti.
I file non si scaricano interi (HEAD o richiesta parziale). Usa le funzioni di raccolta/esempi.py e raccolta/esempi_livelli.py.
Nessun dato personale.
"""
import html
import json
import re
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import esempi as E  # noqa: E402
import esempi_livelli as L  # noqa: E402

FILE = QUI.parent / "dati" / "esempi_ufficiali.json"


def testo_fonte(f, cartella):
    """Testo della fonte. Con «testo_da»: «elenco» (FAQ PLIDA, 5/12/2026) la pagina scrive il testo nel browser e lo prende
    dall'indirizzo «elenco» (JSON): il client semplice legge quello, toglie i tag e normalizza. Nessun browser."""
    if f.get("testo_da") != "elenco":
        return E.testo_di(f["url"], cartella)
    if f["elenco"] in E.cache_testi:
        return E.cache_testi[f["elenco"]]
    stato, _, corpo = E.richiesta(f["elenco"])
    E.cache_testi[f["elenco"]] = None
    if stato != 200 or not corpo:
        return None
    pezzi = []

    def raccogli(x):
        if isinstance(x, str):
            pezzi.append(x)
        elif isinstance(x, dict):
            for v in x.values():
                raccogli(v)
        elif isinstance(x, list):
            for v in x:
                raccogli(v)
    try:
        raccogli(json.loads(corpo.decode("utf-8")))
    except ValueError:
        return None
    E.cache_testi[f["elenco"]] = E.normalizza(html.unescape(re.sub(r"<[^>]+>", " ", " ".join(pezzi))))
    return E.cache_testi[f["elenco"]]


def main(salva=False):
    D = json.loads(FILE.read_text(encoding="utf-8"))
    E.UA = D["client"]  # client semplice dichiarato nei dati
    errori, avvisi, cambiati = [], [], {}
    with tempfile.TemporaryDirectory() as cartella:
        for k, f in D["fonti"].items():
            testo = testo_fonte(f, cartella)
            print(f"  {'ok ' if testo else 'NO '} {k}")
            if not testo:
                errori.append(f"{k}: fonte non leggibile con il client semplice: fonte da non usare ({f['url']})")
        n = 0
        for c in D["citazioni"]:
            testo = testo_fonte(D["fonti"][c["fonte"]], cartella)
            if testo and E.normalizza(c["testo"]) in testo:
                n += 1
            elif testo:
                errori.append(f"{c['fonte']}: frase non trovata: «{c['testo']}»")
        print(f"  frasi citate: {n}/{len(D['citazioni'])} trovate nelle fonti")
    n_file = 0
    for nome, g in D["gruppi"].items():
        for x in g["file"]:
            if not x.get("url"):
                continue
            r = E.controlla_file(x["url"])
            if r["stato"] != 200:
                errori.append(f"{nome} · {x['nome']}: stato {r['stato']} ({x['url']})")
                continue
            n_file += 1
            if r["byte"] and r["byte"] != x["byte"]:
                avvisi.append(f"{nome} · {x['nome']}: dimensione cambiata {x['byte']} → {r['byte']} byte: rileggere la descrizione")
                cambiati[x["url"]] = r["byte"]
            if r["tipo"] and r["tipo"] != x["tipo"] and not (x["formato"] == "ZIP" and "zip" in r["tipo"]):
                avvisi.append(f"{nome} · {x['nome']}: tipo {r['tipo']} (atteso {x['tipo']})")
    print(f"  file con link diretto: {n_file} rispondono 200")
    for nome, g in D["gruppi"].items():
        pagina = D["fonti"][g["fonte"]]
        if g["ente"] == "CILS":
            stato, sulla_pagina = L.link_file(pagina["url"])
            if not sulla_pagina:
                time.sleep(5)
                stato, sulla_pagina = L.link_file(pagina["url"])
            if not sulla_pagina:
                errori.append(f"{nome}: pagina ufficiale non leggibile (stato {stato}): {pagina['url']}")
                continue
            nostri = [x["url"] for x in g["file"]]
            errori += [f"{nome}: file non più linkato dalla pagina ufficiale: {u}" for u in nostri if u not in sulla_pagina]
            avvisi += [f"{nome}: la pagina ufficiale ha un file che non elenchiamo: {u}" for u in sulla_pagina if u not in nostri]
        elif g["ente"] == "PLIDA":
            stato, _, corpo = E.richiesta(pagina["elenco"])
            try:
                comp = json.loads(corpo.decode("utf-8"))["response"][0]["components"]
                elenco = [f for c in comp if isinstance(c.get("data"), dict) for f in (c["data"].get("files") or [])]
            except (ValueError, KeyError, IndexError, AttributeError):
                errori.append(f"{nome}: elenco dei materiali PLIDA non leggibile ({pagina['elenco']})")
                continue
            del_livello = [f["file"]["url"] for f in elenco if f.get("level") == g["livello_feed"]]
            nostri = [x["url"] for x in g["file"]]
            errori += [f"{nome}: file non più nell'elenco PLIDA del livello: {u}" for u in nostri if u not in del_livello]
            avvisi += [f"{nome}: l'elenco PLIDA del livello ha un file che non elenchiamo: {u}" for u in del_livello if u not in nostri]
        elif g["ente"] == "CELI":
            stato, _, corpo = E.richiesta(pagina["url"])
            t = html.unescape(corpo.decode("utf-8", "replace"))
            for nome_file in g["file_attesi"]:
                if not re.search(r'href="[^"]*/' + re.escape(nome_file) + '"', t):
                    errori.append(f"{nome}: la pagina del CVCL non linka più {nome_file}")
            print(f"  ok  {nome}: la pagina del CVCL linka i {len(g['file_attesi'])} file attesi (non aperti)")
    print(f"\nFonti: {len(D['fonti'])}; frasi: {len(D['citazioni'])}; file: {n_file}; errori: {len(errori)}; avvisi: {len(avvisi)}")
    for a in avvisi:
        print("AVVISO:", a)
    for e in errori:
        print("ERRORE:", e)
    if errori:
        return 1
    if salva:
        for g in D["gruppi"].values():
            for x in g["file"]:
                if x.get("url") in cambiati:
                    x["byte"] = cambiati[x["url"]]
        D["verificato_il"] = date.today().isoformat()
        FILE.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("verificato_il aggiornato")
    return 0


if __name__ == "__main__":
    sys.exit(main("--salva" in sys.argv))
