#!/usr/bin/env python3
"""Taglio del 5/12/2026 (studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md, sezione 5, taglio 1): decide quali pagine di Before You Fly
escono dal sito e scrive dati/taglio.json. genera.py legge quel file: le pagine elencate non vengono più scritte, nessuna pagina le linka,
e sito/_redirects porta al loro indice quelle con un rinvio. Regola e numeri: NOTE.md, sezione del 5/12/2026.

    python3 -I beforeyoufly/raccolta/visite.py 2026-12-04     # prima: visite per pagina (GoatCounter, client semplice)
    python3 -I beforeyoufly/raccolta/taglio.py                # poi: legge sito/ com'è adesso e AGGIUNGE le uscite a dati/taglio.json
    python3 -I beforeyoufly/raccolta/taglio.py --prova        # solo i numeri, non scrive
    python3 -I beforeyoufly/raccolta/taglio.py --sito=CARTELLA   # misura una copia del sito (il 5/12: la copia del sito prima del taglio)

Legge il sito generato (pagine in indice = quelle nelle sitemap; fuori indice = le altre pagine online), dati/visite.json e misura:
 - parole proprie FUORI dalle citazioni: testo senza testata, menu, piè di pagina, script e riquadri di affiliazione; gruppi di 5 parole;
   un gruppo è comune se sta in almeno 3 pagine in indice; una parola è propria se non sta in un gruppo comune né in <blockquote>/<q>;
 - somiglianza: quota dei gruppi di 5 parole in comune (Jaccard) con la pagina in indice più simile della stessa sezione.
Resta una pagina in indice se è un indice (pagina di primo livello, pagina con altre pagine sotto, pagina di un servizio «Available in», strumento STRUMENTI),
se è forte (almeno 200 parole proprie fuori citazione e somiglianza sotto 0,6) o se ha almeno 3 visite nel periodo. Le pagine per Paese
dei tre passaporti e la sezione /it/ escono tutte. Una pagina già fuori indice esce, salvo che abbia almeno 3 visite (torna in indice).
Rinvio: 301 verso l'indice più vicino che resta se la pagina era in indice fino a oggi o ha avuto almeno una visita; altrimenti niente
regola (risponde 404). La sezione /it/ non ha una pagina vicina che resta: sempre 404. Lo script non cancella nulla: lo fa genera.py."""
import datetime as dt
import json
import re
import sys
from collections import Counter
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
SITO, DATI = RADICE / "sito", RADICE / "dati"
URL_SITO = "https://before-you-fly.com"
MIN_FORTE, MAX_SIM, MIN_VISITE, N, MIN_COMUNE = 200, 0.6, 3, 5, 3
PASSAPORTI = ("passport-validity/", "canadian-passport/", "australian-passport/")
SENZA_VICINA = ("it/",)
STRUMENTI = ("cabin-bags/does-my-bag-fit/",)  # pagine con un calcolatore usato dalle altre pagine della sezione: restano come gli indici
_FUORI = re.compile(r"(?s)<head.*?</head>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>|<script.*?</script>|<style.*?</style>|<svg.*?</svg>"
                    r"|<select.*?</select>|<!--riquadro-esim-->.*?<!--/riquadro-esim-->|<!--riquadro-affiliati-->.*?<!--/riquadro-affiliati-->")


def parole(html):
    """(parole, citata): parole del testo della pagina e, per ognuna, True se sta in una citazione."""
    w, q = [], []
    for pezzo in re.split(r"(?s)(<blockquote.*?</blockquote>|<q\b.*?</q>)", _FUORI.sub(" ", html)):
        p = re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", pezzo)).lower())
        w += p
        q += [pezzo.startswith(("<blockquote", "<q"))] * len(p)
    return w, q


def main():
    global SITO
    for a in sys.argv[1:]:
        if a.startswith("--sito="):
            SITO = Path(a[len("--sito="):])
    pagine = {}
    for f in SITO.rglob("*.html"):
        if f.name.startswith("google") or f.name == "404.html":
            continue
        r = f.relative_to(SITO).as_posix()
        pagine[r[:-len("index.html")] if f.name == "index.html" else r] = f.read_text(encoding="utf-8")
    indice = set()
    for f in SITO.glob("sitemap-*.xml"):
        if f.name != "sitemap-vecchi-indirizzi.xml":
            indice |= {u[len(URL_SITO) + 1:] for u in re.findall(r"<loc>([^<]+)</loc>", f.read_text(encoding="utf-8"))}
    assert indice <= set(pagine), sorted(indice - set(pagine))[:5]
    V = json.loads((DATI / "visite.json").read_text(encoding="utf-8"))
    vis = V["visite"]
    f_t = DATI / "taglio.json"
    gia = json.loads(f_t.read_text(encoding="utf-8"))["rimosse"] if f_t.exists() else {}
    # misura sulle pagine in indice
    testi = {u: parole(pagine[u]) for u in indice}
    gruppi = {u: {tuple(w[i:i + N]) for i in range(len(w) - N + 1)} for u, (w, _) in testi.items()}
    in_pagine = Counter()
    for g in gruppi.values():
        in_pagine.update(g)
    proprie, simile = {}, {}
    per_sezione = {}
    for u in indice:
        if "/" in u.rstrip("/"):
            per_sezione.setdefault(u.split("/")[0], []).append(u)
    for u in indice:
        w, q = testi[u]
        comune = [False] * len(w)
        for i in range(len(w) - N + 1):
            if in_pagine[tuple(w[i:i + N])] >= MIN_COMUNE:
                comune[i:i + N] = [True] * N
        proprie[u] = sum(1 for c, x in zip(comune, q) if not c and not x)
        m = 0.0
        if "/" in u.rstrip("/") and gruppi[u] and not u.startswith(PASSAPORTI):
            for t in per_sezione[u.split("/")[0]]:
                if t != u:
                    c = len(gruppi[u] & gruppi[t])
                    if c:
                        m = max(m, c / (len(gruppi[u]) + len(gruppi[t]) - c))
        simile[u] = round(m, 3)
    sotto = set()  # pagine con altre pagine sotto
    for u in pagine:
        p = u.rstrip("/")
        while "/" in p:
            p = p.rsplit("/", 1)[0]
            sotto.add(p + "/")

    def e_indice(u):
        return u.count("/") < 2 or u in sotto or (u.startswith("available-in/") and u.count("/") == 2) or u in STRUMENTI

    resta, motivo = set(), {}
    for u in sorted(pagine):
        n = vis.get(u, 0)
        if u.startswith(SENZA_VICINA):
            motivo[u] = "sezione in italiano"
        elif u.startswith(PASSAPORTI) and u.count("/") > 1:
            motivo[u] = "pagina per Paese dei passaporti (testo del governo)"
        elif u not in indice:
            if n >= MIN_VISITE:
                resta.add(u)
            else:
                motivo[u] = "già fuori indice"
        elif e_indice(u) or (proprie[u] >= MIN_FORTE and simile[u] < MAX_SIM) or n >= MIN_VISITE:
            resta.add(u)
        else:
            motivo[u] = "debole"
    rimosse = dict(gia)
    for u, m in motivo.items():
        a = None
        if not u.startswith(SENZA_VICINA) and (u in indice or vis.get(u, 0) >= 1):
            p = u.rstrip("/")
            while "/" in p and a is None:
                p = p.rsplit("/", 1)[0]
                if p + "/" in resta:
                    a = p + "/"
        rimosse[u] = {"a": a, "motivo": m, "visite": vis.get(u, 0), "era_in_indice": u in indice,
                      **({"proprie": proprie[u], "somiglianza": simile[u]} if u in indice else {})}
    tot = sum(vis.get(u, 0) for u in pagine)
    tenute = sum(vis.get(u, 0) for u in resta)
    nuove = {u: x for u, x in rimosse.items() if u not in gia}
    out = {"_nota": "Scritto da raccolta/taglio.py: pagine uscite dal sito con il taglio del 5/12/2026 (regola nello script e in NOTE.md). "
                    "\"a\": pagina che resta a cui porta il rinvio 301 (sito/_redirects); null = nessuna regola, la pagina risponde 404. "
                    "genera.py non scrive queste pagine e toglie ogni link verso di loro. Per far tornare una pagina: toglierla da qui e rigenerare. "
                    "Una nuova misura AGGIUNGE uscite, non toglie quelle già decise.",
           "deciso_il": dt.date.today().isoformat(), "periodo_visite": V.get("periodo", ""), "visite_lette_il": V.get("letto_il", ""),
           "regola": {"forte_parole_proprie_fuori_citazione": MIN_FORTE, "forte_somiglianza_sotto": MAX_SIM, "visite_minime": MIN_VISITE},
           "prima": {"pagine_online": len(pagine), "in_indice": len(indice)},
           "dopo": {"pagine_online": len(resta), "tornate_in_indice": sorted(resta - indice)},
           "visite_periodo": {"tutte_le_pagine": tot, "pagine_che_restano": tenute},
           "con_301": sum(1 for x in rimosse.values() if x["a"]), "senza_regola_404": sum(1 for x in rimosse.values() if not x["a"]),
           "rimosse": dict(sorted(rimosse.items()))}
    if "--prova" not in sys.argv:
        f_t.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    fam = Counter(u.split("/")[0] for u in resta)
    print(f"Taglio: online {len(pagine)} (in indice {len(indice)}) -> restano {len(resta)}; uscite nuove {len(nuove)} "
          f"(301: {sum(1 for x in nuove.values() if x['a'])}, 404: {sum(1 for x in nuove.values() if not x['a'])}); "
          f"visite {V.get('periodo', '')}: {tenute} su {tot} ({tenute * 100 // max(tot, 1)} %) sulle pagine che restano")
    print("Restano per sezione:", dict(sorted(fam.items())))
    print("Motivi:", dict(Counter(x["motivo"] for x in nuove.values())))
    print("Tornano in indice:", sorted(resta - indice))


if __name__ == "__main__":
    main()
