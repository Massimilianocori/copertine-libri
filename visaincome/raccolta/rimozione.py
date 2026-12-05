#!/usr/bin/env python3
"""Elenco CONGELATO delle pagine tolte dal sito il 5/12/2026 (studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md, azioni V1, V2, V3).

    python3 -I visaincome/raccolta/visite_sfoltimento.py          # visite dal 17/10/2026 a oggi (dati/visite.json)
    python3 -I visaincome/raccolta/rimozione.py <misura.json>     # scrive dati/rimozione.json

Fatto UNA volta, il 5/12/2026. genera.py legge dati/rimozione.json a ogni generazione e non chiama il contatore.
Parte dal sito pubblicato (commit COMMIT, cartella visaincome/sito) e dalle visite di GoatCounter (qualunque sorgente, dominio nuovo +
vecchio indirizzo netlify.app, dal 17/10/2026).

REGOLE
1. Pagine fuori indice (noindex, follow: «in scala» del 12/11, sfoltimento del 4/12, pagina fissa): con almeno SOGLIA visite nel periodo
   tornano in indice, senza pubblicità ("rientrate"); tutte le altre NON si generano più ("rimosse").
2. Unioni ("unite"): cerimonie australiane = pagine di council o di Stato in indice con meno di SOGLIA visite e non forti (meno di 200
   parole proprie fuori dalle citazioni, oppure somiglianza ≥ 0,6: misura dello studio); test d'inglese = pagine di città o Paese in
   indice con meno di SOGLIA visite e meno di 100 parole proprie fuori dalle citazioni. La pagina diventa una riga (cerimonie) o un blocco
   (test d'inglese) dell'indice della sezione, con un'ancora; il vecchio indirizzo risponde 301 verso l'ancora.
3. Che cosa risponde il vecchio indirizzo di una pagina rimossa: 301 se la pagina ha avuto almeno 1 visita nel periodo, oppure era nella
   sitemap del vecchio indirizzo netlify.app (dati/vecchi_indirizzi.json: indirizzi noti a Google, il loro 301 deve arrivare in un salto),
   oppure era in indice fino al 4/12 (dati/sfoltimento_congelato.json). Altrimenti niente regola: la pagina non esiste e Netlify risponde
   404 con la pagina 404 del sito (Netlify non ha il 410 nelle regole di rinvio).
4. Destinazione del 301: la pagina in indice più vicina salendo nel percorso (indice della nazionalità, dell'occupazione, della sezione;
   la home per le schede country/); per le cerimonie la riga del council nell'indice (#c-<council>).
"""
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "dati"
COMMIT = "654c1982c"
SOGLIA = 3
SEZ_CER = "australian-citizenship-ceremony-wait-times/"
SEZ_SELT = "uk-english-test/"


def sito_pubblicato():
    """{percorso: html} del sito al commit pubblicato."""
    tar = subprocess.run(["git", "-C", str(RADICE.parent), "archive", COMMIT, "visaincome/sito"], capture_output=True, check=True).stdout
    out = {}
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if m.isfile() and m.name.endswith(".html"):
                p = m.name[len("visaincome/sito/"):]
                out[p[:-len("index.html")] if p.endswith("index.html") else p] = t.extractfile(m).read().decode("utf-8")
    return out


def main():
    misura = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["visaincomechecker.com"]
    V = json.loads((DATI / "visite.json").read_text(encoding="utf-8"))
    vis = V["visite"]
    pagine = sito_pubblicato()
    fuori = sorted(p for p, t in pagine.items() if 'content="noindex, follow"' in t)
    in_indice = {p for p, t in pagine.items() if 'content="noindex' not in t}
    assert set(misura) == in_indice, "la misura dello studio non è sulle pagine in indice del commit pubblicato"
    vecchi = set(json.loads((DATI / "vecchi_indirizzi.json").read_text(encoding="utf-8"))["percorsi"])
    cong = json.loads((DATI / "sfoltimento_congelato.json").read_text(encoding="utf-8"))
    sfoltite = set(cong["pagine"]) - set(cong["eccezioni"])

    rientrate = sorted(p for p in fuori if vis.get(p, 0) >= SOGLIA)
    unite = {}
    for p in sorted(in_indice):
        m, v = misura[p], vis.get(p, 0)
        if p.startswith(SEZ_CER) and p != SEZ_CER and v < SOGLIA and (m["ownq"] < 200 or m["sim"] >= 0.6):
            unite[p] = {"visite": v, "parole_proprie": m["ownq"], "somiglianza": m["sim"]}
        elif p.startswith(SEZ_SELT) and p != SEZ_SELT and v < SOGLIA and m["ownq"] < 100:
            unite[p] = {"visite": v, "parole_proprie": m["ownq"], "somiglianza": m["sim"]}
    restano = (in_indice | set(rientrate)) - set(unite)

    def destinazione(p):
        if p.startswith(SEZ_CER):
            return SEZ_CER + ("" if p in {SEZ_CER + s + "/" for s in STATI} else "#c-" + p[len(SEZ_CER):].strip("/"))
        if p.startswith(SEZ_SELT):
            return SEZ_SELT + ("#centres-" + p[len(SEZ_SELT):].strip("/") if p in unite else "")
        su = p.rstrip("/")
        while "/" in su:
            su = su.rsplit("/", 1)[0]
            if su + "/" in restano:
                return su + "/"
        return ""

    STATI = ("new-south-wales", "victoria", "queensland", "western-australia", "south-australia", "tasmania", "northern-territory",
             "australian-capital-territory")
    rimosse = {}
    for p in fuori:
        if p in rientrate:
            continue
        v = vis.get(p, 0)
        motivo = "visite" if v else "vecchio indirizzo" if p in vecchi else "in indice fino al 4/12" if p in sfoltite else None
        rimosse[p] = {"visite": v, "rinvio": destinazione(p) if motivo else None, "motivo": motivo}
    for p in unite:
        unite[p]["rinvio"] = destinazione(p)
    for d in [x["rinvio"] for x in list(rimosse.values()) + list(unite.values()) if x["rinvio"] is not None]:
        assert d.split("#")[0] in restano, d
    esito = {
        "_nota": "Elenco CONGELATO delle pagine tolte dal sito il 5/12/2026 (STUDIO-ADSENSE-RECUPERO-2026-12-05.md, V1-V3). Scritto da "
                 "raccolta/rimozione.py (regole lì): non modificare a mano. genera.py non genera le pagine di 'rimosse' e di 'unite', toglie "
                 "ogni link interno verso di loro e scrive sito/_redirects con i 301 ('rinvio' = percorso di arrivo; null = nessuna regola, "
                 "il vecchio indirizzo risponde 404). 'rientrate' = pagine fuori indice con almeno 3 visite: tornano in indice senza pubblicità.",
        "fatto_il": V["letto_il"], "commit_pubblicato": COMMIT, "periodo_visite": V["periodo"], "soglia_visite": SOGLIA,
        "pagine_online_prima": len(pagine) - 1, "in_indice_prima": len(in_indice), "fuori_indice_prima": len(fuori),
        "rientrate": {p: vis[p] for p in rientrate},
        "unite": unite,
        "rimosse": rimosse,
    }
    (DATI / "rimozione.json").write_text(json.dumps(esito, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    con301 = [x for x in rimosse.values() if x["rinvio"] is not None]
    print(f"Fuori indice {len(fuori)}: rientrano {len(rientrate)}, rimosse {len(rimosse)} ({len(con301)} con 301, {len(rimosse) - len(con301)} con 404; "
          f"{sum(1 for x in rimosse.values() if x['visite'])} con visite, {sum(x['visite'] for x in rimosse.values())} visite). "
          f"Unite {len(unite)} ({sum(1 for p in unite if p.startswith(SEZ_CER))} cerimonie, {sum(1 for p in unite if p.startswith(SEZ_SELT))} test; "
          f"{sum(x['visite'] for x in unite.values())} visite). In indice: {len(in_indice)} -> {len(restano)}.")


if __name__ == "__main__":
    main()
