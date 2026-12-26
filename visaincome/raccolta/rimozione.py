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

SECONDO SFOLTIMENTO DEL 26/12/2026 (AdSense ha rifiutato il sito il 26/12 per «Low value content»; studio-business/DA-PUBBLICARE.md,
voce del 26/12/2026). Stesso meccanismo, primo giro INTATTO: le chiavi qui sopra non si riscrivono; il secondo giro è una chiave nuova,
"sfoltimento_2026_12_26", scritta UNA volta da

    python3 -I visaincome/raccolta/rimozione.py --2026-12-26

Parte dal sito al commit COMMIT_2 (sitemap = pagine in indice prima del secondo giro) e dalle visite per pagina da Google e da assistenti di chat (referral) dal
1/11 al 25/12/2026 (studio-business/strumenti/visa_visite_nov_dic.json, chiavi = percorso senza «/» iniziale e finale).
REGOLE DEL SECONDO GIRO
1. Esce ogni pagina in indice con 0 visite nel periodo, TRANNE: la home; ogni pagina di primo livello (indici di sezione, pagine dei
   programmi, About, contatti, privacy, How it works); ogni pagina linkata dal menu in testata o dal piè di pagina (navigazione del sito:
   menu e piè di pagina delle sezioni es/ e pt/); ogni pagina sopra una pagina che resta nel percorso (le briciole di chi resta).
   Le pagine con almeno 1 visita restano.
2. Ogni pagina tolta ha un 301 verso la pagina più vicina sopra di lei nel percorso che resta online (revisione del 26/12, stesso giorno:
   prima era sempre l'indice di sezione): es/visados/x/ -> es/visados/, moved-to/americans/spain/ -> moved-to/americans/, un'area H-1B
   -> la sua occupazione; per le pagine di secondo livello è l'indice della sezione; la home se sopra non resta niente (country/).
   Ancora: se la pagina di arrivo ha una riga di tabella (<tr>) con un link alla pagina, l'id della riga (quello che ha già, oppure
   "r-<percorso sotto la pagina di arrivo>", che genera.py aggiunge alla riga); se no, se la pagina di arrivo ha già un elemento con
   id = ultimo pezzo del percorso (es. mexico-residency/#fees), quello; se no, nessuna ancora.
3. Una pagina del primo giro il cui 301 porta a una pagina tolta ora: genera.py segue la catena e scrive il 301 verso l'arrivo finale
   (un salto solo); il dato del primo giro non cambia. Una pagina «rientrata» del primo giro tolta ora resta scritta tra le rientrate.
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


# ---------------------------------------------------------------- secondo sfoltimento del 26/12/2026 (regole nella docstring)
COMMIT_2 = "68fac89b4"
GIRO_2 = "sfoltimento_2026_12_26"
VISITE_2 = RADICE.parent / "studio-business" / "strumenti" / "visa_visite_nov_dic.json"
PERIODO_2 = "2026-11-01 / 2026-12-25"


def _link_interni(percorso, frammento):
    """Percorsi del sito linkati in un frammento della pagina `percorso` (come li scrive genera.py: relativi)."""
    import posixpath
    import re
    base = "/" + (percorso if percorso.endswith("/") or not percorso else percorso.rsplit("/", 1)[0] + "/" if "/" in percorso else "")
    out = set()
    for h in re.findall(r'href="([^"#?]*)', frammento):
        if not h or re.match(r"[a-z][a-z0-9+.-]*:|//", h):
            continue
        q = posixpath.normpath(posixpath.join(base, h)).lstrip("/")
        out.add("" if q in ("", ".") else q + "/" if h.endswith("/") or "." not in q.rsplit("/", 1)[-1] else q)
    return out


def secondo_giro():
    import re
    tar = subprocess.run(["git", "-C", str(RADICE.parent), "archive", COMMIT_2, "visaincome/sito"], capture_output=True, check=True).stdout
    pagine, in_indice = {}, set()
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if not m.isfile():
                continue
            n = m.name[len("visaincome/sito/"):]
            if n.endswith(".html"):
                pagine[n[:-len("index.html")] if n.endswith("index.html") else n] = t.extractfile(m).read().decode("utf-8")
            elif re.fullmatch(r"sitemap-(?!vecchi-indirizzi).*\.xml", n):
                in_indice |= {u[len("https://visaincomechecker.com/"):] for u in re.findall(r"<loc>(.*?)</loc>", t.extractfile(m).read().decode("utf-8"))}
    assert in_indice <= set(pagine)
    vis = json.loads(VISITE_2.read_text(encoding="utf-8"))
    visite = lambda p: vis.get(p.strip("/"), 0)   # noqa: E731
    nav = set()
    for p in in_indice:
        for blocco in re.findall(r'(?s)<nav class="menu".*?</nav>|<footer.*?</footer>', pagine[p]):
            nav |= _link_interni(p, blocco)
    motivo = {}
    for p in sorted(in_indice):
        if visite(p):
            continue
        if p.count("/") <= 1:
            motivo[p] = "home" if p == "" else "primo livello"
        elif p in nav:
            motivo[p] = "menu o piè di pagina"
    resta = {p for p in in_indice if visite(p) or p in motivo}
    while True:
        sopra = {"/".join(p.split("/")[:i]) + "/" for p in resta for i in range(1, p.rstrip("/").count("/") + 1)} & in_indice
        if sopra <= resta:
            break
        for p in sopra - resta:
            motivo[p] = "sopra una pagina che resta"
        resta |= sopra
    tolte = {}
    righe_usate = {}
    for p in sorted(in_indice - resta):
        # arrivo: la pagina più vicina sopra p che resta (revisione del 26/12)
        sez = next((a for a in ("/".join(p.split("/")[:i]) + "/" for i in range(p.rstrip("/").count("/"), 0, -1)) if a in resta), None)
        if sez is None:
            tolte[p] = {"visite": 0, "rinvio": ""}
            continue
        indice = pagine[sez]
        ancora = ""
        righe = [(i, r) for i, r in enumerate(re.findall(r"(?s)<tr\b.*?</tr>", indice)) if p in _link_interni(sez, r)]
        if righe:
            i, r = righe[0]
            m = re.match(r'<tr id="([^"]+)"', r)
            ancora = m.group(1) if m else righe_usate.get((sez, i)) or "r-" + p[len(sez):].strip("/").replace("/", "-")
            righe_usate[(sez, i)] = ancora
            assert m or f'id="{ancora}"' not in indice, (p, ancora)
        elif f'id="{p.rstrip("/").rsplit("/", 1)[1]}"' in indice:
            ancora = p.rstrip("/").rsplit("/", 1)[1]
        tolte[p] = {"visite": 0, "rinvio": sez + ("#" + ancora if ancora else "")}
    R = json.loads((DATI / "rimozione.json").read_text(encoding="utf-8"))
    prima = json.dumps({k: v for k, v in R.items() if k != GIRO_2}, ensure_ascii=False, indent=0)
    assert not set(tolte) & (set(R["rimosse"]) | set(R["unite"]))
    R[GIRO_2] = {
        "_nota": "Secondo sfoltimento, 26/12/2026 (AdSense: «Low value content»). Scritto UNA volta da raccolta/rimozione.py --2026-12-26 "
                 "(regole lì): non modificare a mano. Le chiavi del primo giro (5/12) non cambiano. 'tolte' = pagine in indice al commit "
                 "con 0 visite da Google e da assistenti di chat nel periodo: genera.py non le genera, toglie i link verso di loro e scrive i 301 "
                 "('rinvio' = pagina più vicina sopra di lei che resta, con l'ancora della riga, '' = home). 'tenute_senza_visite' = pagine con 0 visite che "
                 "restano, con il motivo. Un 301 del primo giro che porta a una pagina tolta qui segue la catena fino all'arrivo finale.",
        "fatto_il": "2026-12-26", "commit_pubblicato": COMMIT_2, "periodo_visite": PERIODO_2,
        "fonte_visite": "studio-business/strumenti/visa_visite_nov_dic.json", "sorgenti_visite": "Google e assistenti di chat (referral)",
        "in_indice_prima": len(in_indice), "con_visite": sum(1 for p in in_indice if visite(p)),
        "tenute_senza_visite": dict(sorted(motivo.items())),
        "tolte": tolte,
    }
    assert json.dumps({k: v for k, v in R.items() if k != GIRO_2}, ensure_ascii=False, indent=0) == prima
    (DATI / "rimozione.json").write_text(json.dumps(R, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    from collections import Counter
    per = Counter(p.split("/")[0] for p in tolte)
    print(f"Secondo giro: in indice {len(in_indice)}, senza visite {sum(1 for p in in_indice if not visite(p))}, tenute senza visite "
          f"{len(motivo)}, tolte {len(tolte)} ({sum(1 for x in tolte.values() if '#' in x['rinvio'])} con ancora); restano {len(resta)}. "
          + ", ".join(f"{k} {v}" for k, v in sorted(per.items())))


if __name__ == "__main__":
    if sys.argv[1:] == ["--2026-12-26"]:
        secondo_giro()
    else:
        main()
