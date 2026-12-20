"""Scrive in ccnl/dati/contratti_meta.json il campo «inquadramento» dei livelli: declaratoria completa, profili ed esempi,
note del contratto sullo stesso livello e righe di altri articoli che cambiano con il livello (periodo di prova). 20/12/2026.

Uso (dalla radice del repository, dopo raccolta/fonti.py):
    python3 ccnl/raccolta/declaratorie.py          # scrive
    python3 ccnl/raccolta/declaratorie.py --mostra # stampa soltanto

Tutto il testo viene da raccolta/_grezzi (testi ufficiali già scaricati). Il programma taglia il pezzo dell'articolo tra due
intestazioni scritte qui sotto e lo divide in declaratoria, profili ed esempi seguendo le parole del contratto («Declaratoria»,
«Profilo:», «Esempi:», «Profili esemplificativi», «e cioè:»). Ritocchi solo di impaginazione: numeri di pagina, testate e note a
piè di pagina tolti, parole spezzate a fine riga riunite (con il trattino se nei testi la forma con il
trattino è la più frequente), legature «ﬁ»/«ﬂ» sciolte, numerazione degli elenchi tolta. Nessuna parola aggiunta o cambiata.
Ogni testo scritto qui viene ricercato nel documento (stessa normalizzazione in verifica.py): se non c'è, il programma si ferma.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1]
G = R / "raccolta" / "_grezzi"
META = R / "dati" / "contratti_meta.json"

RAW = {}


def raw(fid):
    if fid not in RAW:
        RAW[fid] = (G / f"{fid}.txt").read_text(encoding="utf-8")
    return RAW[fid]


# ---------------------------------------------------------------- pulizia dell'impaginazione
RE_TESTATA_MM = re.compile(r"^\s*(?:CCNL 05-02-2021|\d*\s*Sez\. [A-Za-z]+ – Titolo [IVX]+ – .*?)\s*$", re.M)
RE_PAGINA = re.compile(r"^\s*(?:\d{1,3}|Pagina \d{1,3}|CCNL SULLA DISCIPLINA DEL LAVORO DOMESTICO)\s*$", re.M)
RE_NOTA_PIEDE = re.compile(r"^\d{1,2}\n(?:[ \t]+\S.*\n)+", re.M)    # nota a piè di pagina del testo unico del commercio


def senza_impaginazione(t):
    t = RE_NOTA_PIEDE.sub("", t)
    t = RE_TESTATA_MM.sub("", t)
    t = RE_PAGINA.sub("", t)
    return t


_PAROLE = None


def parole_note():
    global _PAROLE
    if _PAROLE is None:
        tutto = " ".join(x.read_text(encoding="utf-8") for x in G.glob("*.txt")).replace("ﬁ", "fi").replace("ﬂ", "fl")
        _PAROLE = Counter(w.lower() for w in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", tutto))
    return _PAROLE


def unisci_a_capo(t):
    """«co-\\nnoscenze» -> «conoscenze»; «tecnico-\\npratiche» -> «tecnico-pratiche» se nei testi la forma col trattino è la più frequente."""
    def sost(m):
        a, b = m.group(1), m.group(2)
        intera = (a + b).lower()
        col_trattino = f"{a}-{b}".lower()
        if parole_note()[col_trattino] > parole_note()[intera]:
            return f"{a}-{b}"
        return a + b
    return re.sub(r"([^\W\d_]+)-[ \t]*\n\s*([^\W\d_]+)", sost, t)


def pulisci(t):
    t = t.replace("ﬁ", "fi").replace("ﬂ", "fl")
    t = senza_impaginazione(t)
    t = unisci_a_capo(t)
    t = re.sub(r"(?<=[a-zàèéìòù)])\d{1,2}(?=[;,.:]?(?:\s|$))", "", t)   # rimando a una nota a piè di pagina («merci11;»)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- normalizzazione per il controllo (uguale in verifica.py)
def norm_controllo(t, sorgente=False):
    t = t.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'").replace("‘", "'").replace("\u00a0", " ")
    if sorgente:
        t = senza_impaginazione(t)
        t = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", t)
    t = re.sub(r"(?<=\w)-(?=\w)", "", t)
    t = re.sub(r"(?<=[a-zàèéìòù)])\d{1,2}(?=[;,.:]?(?:\s|$))", "", t)
    return re.sub(r"\s+", " ", t).strip()


NORM = {}


def trovato(fid, s):
    """Il testo è nel documento: senza impaginazione (numeri di pagina, testate, note a piè di pagina) oppure così com'è
    (le note a piè di pagina si citano dal testo intero)."""
    if fid not in NORM:
        NORM[fid] = (norm_controllo(raw(fid), sorgente=True), norm_controllo(re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", raw(fid))))
    q = norm_controllo(s)
    return q in NORM[fid][0] or q in NORM[fid][1]


def trovato_vicino(fid, pezzi, distanza=400):
    """Testo su due colonne nel PDF: il primo pezzo è nel documento e ogni altro pezzo sta entro «distanza» caratteri dopo di lui."""
    trovato(fid, "")
    t = NORM[fid][0]
    q0 = norm_controllo(pezzi[0])
    i = t.find(q0)
    while i >= 0:
        finestra = t[i:i + distanza]
        if all(norm_controllo(p) in finestra for p in pezzi[1:]):
            return True
        i = t.find(q0, i + 1)
    return False


def controlla(fid, x):
    if isinstance(x, str):
        if not trovato(fid, x):
            sys.exit(f"NON TROVATO in {fid}: {x[:120]}")
    elif isinstance(x, list):
        for y in x:
            controlla(fid, y)
    elif isinstance(x, dict) and "pezzi" in x:
        if not trovato_vicino(fid, x["pezzi"]):
            sys.exit(f"PEZZI NON TROVATI vicini in {fid}: {x['pezzi']}")
    elif isinstance(x, dict):
        for k, y in x.items():
            if k not in ("dove", "fonte", "gruppo", "titolo"):
                controlla(fid, y)


def pezzo(fid, inizio, fine, dopo=0):
    """Testo grezzo tra la riga che comincia con «inizio» (la prima dopo il carattere «dopo») e la riga che comincia con «fine»."""
    t = raw(fid)
    i = t.index(inizio, dopo)
    j = t.index(fine, i + len(inizio))
    return t[i:j]


def fine_voce(v):
    """Toglie il «;» o la «,» che chiude la voce di un elenco (e il punto finale, tranne in «etc.» ed «ecc.»)."""
    v = v.rstrip(";, ")
    return v if v.endswith(("etc.", "ecc.", "ecc..")) else v.rstrip(".")


def voci_numerate(t, segno=r"\d+(?:\.\d+)?\.?"):
    """Divide «1.1 Primo; 1.2 Secondo» (o «● primo; ● secondo») in voci, senza la numerazione."""
    parti = re.split(rf"(?:^|\n)\s*(?:{segno})\s+", "\n" + t)
    return [pulisci(p) for p in parti if pulisci(p)]


# ---------------------------------------------------------------- multiservizi: art. 10 del CCNL 31 maggio 2011
def multiservizi():
    fid, dove = "cnel_105782", "art. 10 del CCNL 31 maggio 2011"
    t = pezzo(fid, "Articolo 10 - INQUADRAMENTO DEL PERSONALE", "Art. 11 – CONTRATTO DI LAVORO A TEMPO DETERMINATO")
    teste = [("q", "QUADRI"), ("7", "VII LIVELLO"), ("6", "VI LIVELLO"), ("5", "V LIVELLO"), ("4", "IV LIVELLO"), ("3", "III LIVELLO"),
             ("2", "II LIVELLO"), ("1", "I LIVELLO")]
    pos = []
    for lid, testa in teste:
        m = re.search(rf"^{re.escape(testa)}\s*$", t, re.M)
        pos.append((m.start(), lid, m.end()))
    pos.append((len(t), None, None))
    out = {}
    for (a, lid, b), (c, _, _) in zip(pos, pos[1:]):
        s = t[b:c]
        s = re.split(r"\nNOTA A VERBALE|\nDICHIARAZIONE A VERBALE|\nLIVELLO PARAMETRO", s)[0]   # note che citano importi del 2011: fuori
        x = {"fonte": fid, "dove": dove}
        if lid == "q":
            disp, dec = s.split("Declaratoria", 1)
            punti = re.split(r"\n\s*\d\.\s+", "\n" + disp.split("le Parti convengono quanto segue:", 1)[1])
            x["premessa"] = pulisci(disp.split("le Parti convengono quanto segue:", 1)[0] + "le Parti convengono quanto segue:")
            x["disposizioni"] = [pulisci(p) for p in punti if pulisci(p)]
            x["declaratoria"] = [pulisci(dec)]
        else:
            dec, _, resto = s.partition("Declaratoria")
            corpo = re.split(r"\n\s*(?:Profilo:|Esempi:)", resto, maxsplit=1)
            x["declaratoria"] = [pulisci(p) for p in re.split(r"\.\n\s*(?=[A-Z])", corpo[0].strip()) if pulisci(p)]
            x["declaratoria"] = [p if p.endswith(".") else p + "." for p in x["declaratoria"]]
            # profili: «Profilo: N. testo  Esempi: N.M voce; ...»
            profili = []
            blocchi = re.split(r"\n\s*Profilo:\s*", resto)[1:]
            if blocchi:
                for bl in blocchi:
                    if re.search(r"Esempio?:", bl):
                        desc, es = re.split(r"Esempio?:", bl, maxsplit=1)
                    else:
                        desc, es = bl, ""
                    desc = re.sub(r"^\s*\d+\.?\s*", "", desc.strip())
                    # testo dopo la descrizione senza «Esempi:» (II livello, profilo 4: «4.1 Operai comuni...»)
                    m_es = re.search(r"\n\s*\d+\.\d+\s", desc)
                    if m_es and not es:
                        desc, es = desc[:m_es.start()], desc[m_es.start():]
                    voci = voci_numerate(es, r"\d+\.\d+") if es.strip() else []
                    if es.strip() and not re.search(r"\d+\.\d+", es):
                        voci = [pulisci(es)]
                    profili.append({"profilo": pulisci(desc), "esempi": [fine_voce(v) for v in voci]})
            else:
                es = resto.split("Esempi:", 1)[1] if "Esempi:" in resto else ""
                voci = voci_numerate(es, r"\d+\.\d+") if re.search(r"\d+\.\d+", es) else [pulisci(v) for v in es.strip().split("\n") if pulisci(v)]
                voci = [fine_voce(v) for v in voci]
                if voci:
                    profili.append({"profilo": None, "esempi": voci})
            if profili:
                x["profili"] = profili
            # nel V livello il «Profilo: 1.» comincia con il testo che sta prima di «Esempi:», già preso sopra
        out[lid] = x
    # parametri (tabella «LIVELLO PARAMETRO QUALIFICA PAROLE CHIAVE» in fondo all'articolo)
    tab = t[t.index("LIVELLO PARAMETRO"):]
    for lid, rom in [("q", "Q"), ("7", "VII"), ("6", "VI"), ("5", "V"), ("4", "IV"), ("3", "III"), ("2", "II"), ("1", "I")]:
        m = re.search(rf"^\s+{rom}\s+(\d{{3}})\b", tab, re.M)
        out[lid]["parametro"] = {"valore": int(m.group(1)), "riga": pulisci(m.group(0))}
    # periodo di prova (art. 8)
    prova = {"q": "- mesi 6 per i lavoratori inquadrati al livello Quadro;", "7": "- mesi 4 per i lavoratori inquadrati al 7° livello;",
             "6": "- mesi 3 per i lavoratori inquadrati al 6° livello;"}
    imp = "- mesi 2 per i lavoratori con mansioni impiegatizie inquadrati al 5°, 4°, 3° e 2° livello;"
    op45 = "- 30 giorni di effettivo lavoro, per i lavoratori con mansioni di operaio inquadrati al 4° e 5° livello;"
    op123 = "- 26 giorni di effettivo lavoro, per i lavoratori con mansioni di operaio inquadrati al 1°, 2° e 3° livello."
    righe = {"q": [prova["q"]], "7": [prova["7"]], "6": [prova["6"]], "5": [imp, op45], "4": [imp, op45], "3": [imp, op123], "2": [imp, op123], "1": [op123]}
    for lid, rr in righe.items():
        out[lid]["prova"] = {"dove": "art. 8 del CCNL 31 maggio 2011", "righe": [r.lstrip("- ").rstrip(";.") for r in rr]}
    return out


# ---------------------------------------------------------------- logistica: art. 6 del testo del 25 settembre 2025
def logistica():
    fid, dove = "cnel_223634", "art. 6"
    t = pezzo(fid, "Art. 6 - Classificazione del personale", "Art. 7 - Mutamento di mansioni")
    nv, vg = t.split("PERSONALE VIAGGIANTE", 1)
    teste = [("q", r"Quadri – parametro (\d+)"), ("1", r"1° Livello – parametro (\d+)"), ("2", r"2° Livello – parametro (\d+)"),
             ("3s", r"3° Livello Super – parametro (\d+)"), ("3", r"3° Livello – parametro (\d+)"), ("4", r"4° Livello – parametro (\d+)"),
             ("4j", r"4° Livello Junior – parametro (\d+)"), ("5", r"5° Livello – parametro (\d+)"), ("6", r"6° Livello – parametro (\d+)"),
             ("6j", r"6° Livello Junior – parametro (\d+)")]
    pos = []
    for lid, rx in teste:
        m = re.search(rf"^\s*{rx}\s*$", nv, re.M)
        pos.append((m.start(), lid, m.end(), m))
    pos.append((len(nv), None, None, None))
    out = {}
    for (a, lid, b, m), (c, *_) in zip(pos, pos[1:]):
        if lid == "6j":
            continue
        s = nv[b:c]
        x = {"fonte": fid, "dove": dove, "parametro": {"valore": int(m.group(1)), "riga": pulisci(m.group(0))}}
        if lid == "q":
            disp, s = s.split("Declaratoria", 1)
            x["disposizioni"] = [pulisci(p) for p in re.split(r"\n\s*\d\.\s+", "\n" + disp.split("Disposizioni generali", 1)[1]) if pulisci(p)]
        else:
            s = s.split("Declaratoria", 1)[1]
        parti = re.split(r"\n(Profili esemplificativi|Norma transitoria|Nota a verbale)\s*\n", s)
        x["declaratoria"] = [pulisci(p) for p in re.split(r"\n\s*\d\.\s+", "\n" + parti[0]) if pulisci(p)]
        for tit, corpo in zip(parti[1::2], parti[2::2]):
            if tit == "Profili esemplificativi":
                gruppi = re.split(r"\n\s*(Operai|Impiegati)\s*\n", "\n" + corpo)
                lista = []
                if len(gruppi) == 1:
                    lista.append({"gruppo": None, "esempi": voci_numerate(corpo, "●")})
                else:
                    for g, c_ in zip(gruppi[1::2], gruppi[2::2]):
                        lista.append({"gruppo": g, "esempi": voci_numerate(c_, "●")})
                x["profili"] = lista
            elif tit == "Norma transitoria":
                righe_nt = [pulisci(p) for p in re.split(r"\n(?=I seguenti|Profili rinominati:|- (?!Ex CCNL))", "\n" + corpo) if pulisci(p)]
                x["norma_transitoria"] = [r_[2:] if r_.startswith("- ") else r_ for r_ in righe_nt]
            else:
                x["nota_a_verbale"] = pulisci(corpo)
        for g in x.get("profili", []):
            g["esempi"] = [fine_voce(e.rstrip("● ")) for e in g["esempi"]]
        out[lid] = x
    # correzioni d'impaginazione (testo su due colonne nel PDF): ogni pezzo è controllato nel documento, nell'ordine
    imp = out["3s"]["profili"][1]["esempi"]
    i = next(k for k, e in enumerate(imp) if e.startswith("addetti alla gestione di:"))
    pezzi = ["addetti alla gestione di: contabilità generale;", "contabilità industriale;", "controllo gestione commesse;", "stipendi e paghe;",
             "(CCNL Parte speciale, Sezione seconda -", "Ex CCNL magazzini generali, depositi", "per conto terzi e aziende produttrici di",
             "energia refrigerante e ghiaccio)"]
    imp[i] = {"testo": " ".join(pezzi).replace("paghe; (", "paghe (").replace("seconda - Ex", "seconda - Ex"), "pezzi": pezzi}
    op5 = out["5"]["profili"][0]["esempi"]
    k = next(k for k, e in enumerate(op5) if e.startswith("addetto nell’attività di trasloco"))
    op5[k:] = ["addetto nell’attività di trasloco"]
    p5 = ["(CCNL", "Parte speciale, Sezione seconda - Ex CCNL magazzini", "generali, depositi per conto terzi e aziende produttrici di",
          "energia refrigerante e ghiaccio)"]
    out["5"]["profili"].append({"gruppo": "Impiegati", "nota_gruppo": {"testo": " ".join(p5), "pezzi": p5},
                                "esempi": ["Fattorini", "addetti a mansioni semplici di segreteria"]})
    # personale viaggiante
    area = pulisci(vg.split("●", 1)[0])
    q3, resto = vg.split("Qualifica 3:", 1)[1].split("Qualifica 2:", 1)
    q2, resto = resto.split("Qualifica 1:", 1)
    q1, rider = resto.split("Rider:", 1)

    def qualifica(blocco, lettere):
        intest, _, prof = blocco.partition("Profili esemplificativi - Operai")
        righe_par = re.findall(r"Lettera ([A-Z]) parametro ([\d,]+)", intest)
        dec = pulisci(re.split(r"\n\s*\n", intest.split("parametro", 1)[1].split("\n", len(righe_par))[-1].strip(), maxsplit=1)[0] if False else
                      re.sub(r"^.*?parametro [\d,]+\s*\n(?:\s*Lettera [A-Z] parametro [\d,]+\s*\n)*", "", intest, flags=re.S))
        prof = prof.split("Conducenti adibiti a:", 1)[-1]
        per = {}
        for lettera, corpo in re.findall(r"\n\s*([A-Z]):\s*(.*?)(?=\n\s*[A-Z]:\s|\Z)", "\n" + prof, re.S):
            per[lettera] = [fine_voce(pulisci(v).rstrip("● ")) for v in re.split(r"(?:^|\n)\s*-\s+", corpo) if pulisci(v)]
        return dec, dict(righe_par), per
    for nq, blocco, sigle in [(3, q3, {"C": "c3", "B": "b3", "A": "a3"}), (2, q2, {"F": "f2", "E": "e2", "D": "d2"}), (1, q1, {"H": "h1", "G": "g1"})]:
        dec, par, per = qualifica(blocco, sigle)
        for lettera, lid in sigle.items():
            out[lid] = {"fonte": fid, "dove": dove, "area": area, "declaratoria": [dec],
                        "parametro": {"valore": float(par[lettera].replace(",", ".")), "riga": f"Lettera {lettera} parametro {par[lettera]}"},
                        "qualifica": nq, "lettera": lettera,
                        "profili": [{"gruppo": "Conducenti adibiti a" if nq in (3, 2) else None, "esempi": per[lettera]}]}
    rid_dec, _, righe = rider.partition("\n-")
    rid_dec = pulisci("Lavoratori" + rid_dec.split("Lavoratori", 1)[1])
    lett = {m.group(1): fine_voce(pulisci(m.group(2))) for m in re.finditer(r"Lettera ([IL]): (.*?)(?=\n-\s+Lettera|\Z)", "\n-" + righe, re.S)}
    for lid, l_ in [("i_p110", "I"), ("i_p116", "I"), ("l_p110", "L"), ("l_p116", "L"), ("l_p119", "L")]:
        out[lid] = {"fonte": fid, "dove": dove, "area": area, "declaratoria": [rid_dec], "lettera": l_,
                    "profili": [{"gruppo": f"Lettera {l_}", "esempi": [lett[l_]]}]}
    out["f2"]["nota_nostra"] = ("Per la lettera F il contratto dà la declaratoria della qualifica 2 e gli esempi qui sopra; le cifre di questo livello "
                                "non le pubblichiamo (minimo ed EPA non sommano al totale stampato).")
    # periodo di prova (art. 5)
    pr = {"q": "6 mesi per i quadri;", "1": "5 mesi per i dipendenti del 1° livello;",
          "2": "4 mesi per i dipendenti del 2° livello e per i conducenti di autoveicoli inquadrati nella qualifica 3 parametro A, B, C e nella qualifica 2 parametro D, E, F;",
          "3": "3 mesi per i dipendenti del 3° livello Super, 3° livello, 4° livello, 4° livello Junior e per i conducenti di autoveicoli inquadrati nella qualifica 1 parametro G, H;",
          "altri": "1 mese per tutti gli altri lavoratori."}
    mappa = {"q": "q", "1": "1", "2": "2", "c3": "2", "b3": "2", "a3": "2", "f2": "2", "e2": "2", "d2": "2", "3s": "3", "3": "3", "4": "3", "4j": "3",
             "h1": "3", "g1": "3", "5": "altri", "6": "altri", "i_p110": "altri", "i_p116": "altri", "l_p110": "altri", "l_p116": "altri", "l_p119": "altri"}
    for lid, k in mappa.items():
        out[lid]["prova"] = {"dove": "art. 5", "righe": [pr[k].rstrip(";.")]}
    return out


# ---------------------------------------------------------------- terziario: art. 115 e art. 125 del testo unico 3 febbraio 2026
def terziario():
    fid = "cnel_246574"
    t = pezzo(fid, "Art. 115 - Classificazione", "Art. 116 - Classificazione settore distribuzione del farmaco")
    nomi = [("i", "Primo livello"), ("ii", "Secondo livello"), ("iii", "Terzo livello"), ("iv", "Quarto livello"), ("v", "Quinto livello"),
            ("vi", "Sesto livello"), ("vii", "Settimo livello")]
    pos = [(re.search(rf"^{n}\s*$", t, re.M), lid) for lid, n in nomi]
    fine_art = re.search(r"^Dichiarazione a verbale n\. 1 all’art\. 115", t, re.M).start()
    out = {}
    for i, (m, lid) in enumerate(pos):
        c = pos[i + 1][0].start() if i + 1 < len(pos) else fine_art
        s = t[m.end():c]
        note = {}
        for tit in ("Dichiarazione a verbale", "Nota a verbale"):
            parti_n = re.split(rf"\n\s*{tit}\s*\n", s, maxsplit=1)
            if len(parti_n) == 2:
                s, n = parti_n
                note[tit] = pulisci(n)
        dec, _, el = s.partition("e cioè:")
        x = {"fonte": fid, "dove": "art. 115", "declaratoria": [pulisci(dec + "e cioè:")]}
        voci = re.split(r"\n\s*\d{1,2}\.\s*", "\n" + el)
        x["profili"] = [{"gruppo": None, "esempi": [fine_voce(pulisci(v)) for v in voci if pulisci(v)]}]
        if note:
            x["note"] = [{"titolo": k, "testo": v} for k, v in note.items()]
        out[lid] = x
    # note a piè di pagina che riguardano un profilo del livello (aiutante commesso, 5° livello; operazioni ausiliarie, 4° livello)
    out["v"]["note_piede"] = [{"profilo": "aiutante commesso", "testo": "L’aiutante commesso è il lavoratore addetto alla vendita che non ha compiuto l’apprendistato nel settore merceologico "
                              "nel quale è chiamato a prestare servizio (o perché ha superato l’età o perché proviene da altri settori). L’aiutante "
                              "commesso permane al Quinto livello per un periodo di 18 mesi."}]
    out["iv"]["note_piede"] = [{"profilo": "addetto alle operazioni ausiliarie alla vendita nelle aziende a integrale libero servizio",
                                "testo": "L’esercizio delle funzioni di incasso e relativa registrazione non sono determinanti ai fini dell’attribuzione di questa "
                               "figura al Quarto livello nei tempi stabiliti dal presente contratto."}]
    q = pezzo(fid, "Art. 125 - Declaratoria", "Art. 126 - Formazione e aggiornamento")
    q = q.split("\n", 1)[1]
    testa, _, resto = q.partition("e quindi:")
    alternative = re.split(r"\n\s*ovvero\s*\n", resto)
    out["q"] = {"fonte": fid, "dove": "art. 125", "declaratoria": [pulisci(testa + "e quindi:")],
                "alternative": [pulisci(re.sub(r"^\s*-\s*", "", a)).rstrip(",.") for a in alternative]}
    pr = {"q": "Quadri e Primo Livello 6 mesi", "i": "Quadri e Primo Livello 6 mesi", "ii": "Secondo e Terzo Livello 60 giorni",
          "iii": "Secondo e Terzo Livello 60 giorni", "iv": "Quarto e Quinto Livello 60 giorni", "v": "Quarto e Quinto Livello 60 giorni",
          "vi": "Sesto e Settimo Livello 45 giorni", "vii": "Sesto e Settimo Livello 45 giorni"}
    conto = {"q": "Il periodo indicato per Quadri e Primo livello deve essere computato in giorni di calendario.",
             "i": "Il periodo indicato per Quadri e Primo livello deve essere computato in giorni di calendario."}
    for lid, r_ in pr.items():
        out[lid]["prova"] = {"dove": "art. 124", "righe": [r_], "nota": conto.get(lid, "I giorni indicati per i restanti livelli devono intendersi di lavoro effettivo.")}
    return out


# ---------------------------------------------------------------- metalmeccanici: Sez. IV, Tit. II, art. 1 del CCNL 5 febbraio 2021
def metalmeccanici():
    fid = "cnel_157071"
    dove = "Sezione quarta, Titolo II, art. 1 (CCNL 5 febbraio 2021)"
    t = pezzo(fid, "1.1. DECLARATORIE GENERALI.", "1.2. ")
    nomi = ["D1", "D2", "C1", "C2", "C3", "B1", "B2", "B3", "A1"]
    pos = [re.search(rf"^Livello {n}\s*$", t, re.M) for n in nomi]
    out = {}
    for i, (m, n) in enumerate(zip(pos, nomi)):
        c = pos[i + 1].start() if i + 1 < len(pos) else len(t)
        s = t[m.end():c]
        s = re.split(r"\nCampo [A-D] - ", s)[0]
        s = s.split("Appartengono a questo livello:", 1)[1]
        paragrafi = [pulisci(p) for p in re.split(r"\n(?= {4,6}\S)", senza_impaginazione(s)) if pulisci(p)]
        paragrafi[0] = "Appartengono a questo livello: " + paragrafi[0]
        x = {"fonte": fid, "dove": dove, "declaratoria": paragrafi}
        out[n.lower()] = x
    out["d1"]["campo"] = "Campo D - Ruoli operativi: livelli D1 e D2"
    out["d2"]["campo"] = "Campo D - Ruoli operativi: livelli D1 e D2"
    for k in ("c1", "c2", "c3"):
        out[k]["campo"] = "Campo C - Ruoli tecnico specifici: livelli C1, C2 e C3"
    # passaggi di livello (punto 1.2) e raggruppamenti dei lavoratori discontinui (art. 6, punto V) che nominano il livello
    A_ = "A) Lavoratori con la qualifica giuridica di operaio."
    B_ = "B) Lavoratori con qualifica giuridica di impiegato."
    out["d1"]["passaggi"] = [
        {"gruppo": A_, "righe": [
            "I passaggi dal livello D1 al Livello D2 avverranno come segue:",
            "a) i lavoratori senza specifica pratica di lavoro, provenienti da scuole professionali ed in possesso del relativo titolo di studio (livello 4 QEQ) saranno inseriti nel livello D2 dopo 3 mesi dall’assunzione;",
            "b) per i lavoratori inseriti in figure professionali articolate su più livelli, l’assegnazione al livello D2 avverrà entro il termine di 18 mesi di svolgimento della prestazione; per i lavoratori che abbiano acquisito conoscenze e capacità in corsi professionali specifici di Livello 3 QEQ l’inserimento in D2 avverrà entro il termine di 9 mesi;",
            "c) per i lavoratori del livello D1 connessi al ciclo produttivo, il cui sviluppo nei livelli superiori è collegato a modifiche di carattere organizzativo o tecnologico comportanti un cambio di ruolo, il passaggio al livello D2 avverrà comunque entro il termine di 36 mesi di svolgimento della prestazione. Tali passaggi non comporteranno necessariamente un cambiamento di mansioni.",
            "d) Per i lavoratori del livello D1 addetti alle linee a catena o a cadenza si darà luogo al passaggio al Livello D2 al termine dei 36 mesi di svolgimento della prestazione in linee di montaggio. Tale passaggio non presuppone necessariamente un cambiamento delle mansioni."]},
        {"gruppo": B_, "righe": ["c) i lavoratori inquadrati nel Livello D1 dopo 18 mesi di ininterrotta permanenza passeranno al Livello D2."]},
    ]
    out["d1"]["passaggi_dove"] = "Sezione quarta, Titolo II, art. 1, punto 1.2"
    out["c2"]["passaggi"] = [{"gruppo": B_, "righe": [
        "b) i lavoratori in possesso di diploma di scuole medie superiori (Livello QEQ 4 – limitatamente a percorsi quinquennali), in fase di inserimento nell’azienda, verranno inquadrati nel Livello C2.",
        "Tali lavoratori passeranno in ogni caso al Livello C3 dopo 24 mesi di ininterrotta permanenza in attività inerenti al diploma conseguito;"]}]
    out["c2"]["passaggi_dove"] = "Sezione quarta, Titolo II, art. 1, punto 1.2"
    out["d1"]["discontinui"] = "D) (corrispondente al livello D1): – inservienti e simili, custodi, fattorini, uscieri, lavoratori con compiti di vigilanza o di sorveglianza del patrimonio aziendale."
    out["c2"]["discontinui"] = ("B) (corrispondente al livello C2): – infermieri professionali, autisti esterni meccanici, motoscafisti, addetti cabine di produzione e "
                                "trasformazione di energia elettrica, addetti alla sorveglianza, presidio e/o conduzione di apparecchiature ed impianti ed addetti "
                                "servizio estinzione incendi con interventi di manutenzione ordinaria, portieri;")
    for k in ("d1", "c2"):
        out[k]["discontinui_dove"] = "Sezione quarta, Titolo II, art. 6 (addetti a mansioni discontinue o di semplice attesa o custodia), punto V"
    celle = {"d": ["D1, D2 e C1", "1 mese e ½", "1 mese"], "c": ["C2, C3 e B1", "3 mesi", "2 mesi"], "b": ["B2, B3 e A1", "6 mesi", "3 mesi"]}
    gruppo = {"d1": "d", "d2": "d", "c1": "d", "c2": "c", "c3": "c", "b1": "c", "b2": "b", "b3": "b", "a1": "b"}
    ridotta = ["I periodi di prova sono ridotti nelle misure sopra indicate per i lavoratori:",
               "a) che con identiche mansioni abbiano prestato servizio per almeno un biennio presso altre aziende;",
               "b) che abbiano completato presso altre aziende il periodo complessivo di apprendistato professionalizzante con riferimento allo stesso profilo professionale di assunzione."]
    for k, g in gruppo.items():
        out[k]["prova"] = {"dove": "Sezione quarta, Titolo I, art. 2", "righe": ridotta,
                           "tabella": {"intestazione": ["Livello", "Durata ordinaria", "Durata ridotta"], "celle": celle[g],
                                       "riga": " ".join(celle[g]), "riga_intestazione": "Livello Durata ordinaria Durata ridotta"}}
    return out


# ---------------------------------------------------------------- lavoro domestico: art. 9 del CCNL 28 ottobre 2025
def domestico():
    fid, dove = "cnel_245143", "art. 9"
    t = pezzo(fid, "Art. 9 - Inquadramento dei lavoratori\n", "Art. 10 - Discontinue prestazioni notturne di cura alla persona\n")
    corpo, note = t.split("Note a verbale:", 1)
    nomi = [("a", "Livello A"), ("as", "Livello A Super"), ("b", "Livello B"), ("bs", "Livello B Super"), ("c", "Livello C"), ("cs", "Livello C Super"),
            ("d", "Livello D"), ("ds", "Livello D Super")]
    pos = [(re.search(rf"^{n}\s*$", corpo, re.M), lid) for lid, n in nomi]
    out = {}
    for i, (m, lid) in enumerate(pos):
        c = pos[i + 1][0].start() if i + 1 < len(pos) else len(corpo)
        s_ = senza_impaginazione(corpo[m.end():c])
        dec, _, prof = re.split(r"\n\s*(Profil[io]:)\s*\n", s_, maxsplit=1) if re.search(r"Profil[io]:", s_) else (s_, "", "")
        x = {"fonte": fid, "dove": dove}
        if pulisci(dec):
            x["declaratoria"] = [pulisci(dec)]
        x["profili"] = [{"gruppo": None, "esempi": [fine_voce(v) for v in voci_numerate(prof, r"[a-h]\.")]}]
        out[lid] = x
    nv = [pulisci(p) for p in re.split(r"\n\s*\d\.\s+", "\n" + senza_impaginazione(note)) if pulisci(p)]
    # note a verbale che riguardano i livelli dell'assistenza: 1 (mansioni promiscue) per tutti, 2 (autosufficiente) per BS e CS, 3 (formazione) per CS e DS
    for lid in out:
        out[lid]["note_a_verbale"] = [nv[0]] + ([nv[1]] if lid in ("as", "bs", "cs") else []) + ([nv[2]] if lid in ("cs", "ds") else []) + ([nv[3], nv[4]] if lid == "ds" else [])
    out["cs"]["altri_articoli"] = [{"dove": "art. 10, comma 1", "testo": (
        "Al personale non infermieristico espressamente assunto per discontinue prestazioni assistenziali di attesa notturna in favore di soggetti "
        "autosufficienti (bambini, anziani, portatori di handicap o ammalati), e conseguentemente inquadrato nel livello B Super, ovvero per discontinue "
        "prestazioni assistenziali notturne in favore di soggetti non autosufficienti, e conseguentemente inquadrato nel livello C Super (se non formato) "
        "o nel livello D Super (se formato), qualora la collocazione temporale della prestazione sia ricompresa tra le ore 20.00 e le ore 8.00 sarà "
        "corrisposta la retribuzione prevista dalla tabella D allegata al presente contratto, relativa al livello di inquadramento, fermo restando quanto "
        "previsto dal successivo art. 14.")}]
    return out


# ---------------------------------------------------------------- dove deve stare ogni testo (controllo del livello giusto)
# Per ogni livello: il pezzo del documento in cui deve stare ogni campo. «da» è una catena di intestazioni cercate una dopo l'altra
# (la prima può comparire anche nell'indice: si provano tutte), «a» è l'intestazione che chiude il pezzo.
_MS_ART, _MS_FINE = "Articolo 10 - INQUADRAMENTO DEL PERSONALE", "Art. 11 – CONTRATTO DI LAVORO A TEMPO DETERMINATO"
_MS_TESTE = [("q", "QUADRI"), ("7", "VII LIVELLO"), ("6", "VI LIVELLO"), ("5", "V LIVELLO"), ("4", "IV LIVELLO"), ("3", "III LIVELLO"),
             ("2", "II LIVELLO"), ("1", "I LIVELLO"), (None, "LIVELLO PARAMETRO")]
_LG_ART, _LG_FINE = "Art. 6 - Classificazione del personale", "Art. 7 - Mutamento di mansioni"
_LG_TESTE = [("q", "Quadri – parametro"), ("1", "1° Livello – parametro"), ("2", "2° Livello – parametro"), ("3s", "3° Livello Super – parametro"),
             ("3", "3° Livello – parametro"), ("4", "4° Livello – parametro"), ("4j", "4° Livello Junior – parametro"), ("5", "5° Livello – parametro"),
             ("6", "6° Livello – parametro"), (None, "6° Livello Junior – parametro")]
_LG_QUAL = {"c3": "Qualifica 3:", "b3": "Qualifica 3:", "a3": "Qualifica 3:", "f2": "Qualifica 2:", "e2": "Qualifica 2:", "d2": "Qualifica 2:",
            "h1": "Qualifica 1:", "g1": "Qualifica 1:"}
_LG_DOPO = {"Qualifica 3:": "Qualifica 2:", "Qualifica 2:": "Qualifica 1:", "Qualifica 1:": "Rider:"}
_TZ_ART, _TZ_FINE = "Art. 115 - Classificazione", "Dichiarazione a verbale n. 1 all’art. 115"
_TZ_TESTE = [("i", "Primo livello"), ("ii", "Secondo livello"), ("iii", "Terzo livello"), ("iv", "Quarto livello"), ("v", "Quinto livello"),
             ("vi", "Sesto livello"), ("vii", "Settimo livello"), (None, _TZ_FINE)]
_MM_ART, _MM_FINE = "1.1. DECLARATORIE GENERALI.", "1.2. CRITERI DI INSERIMENTO E MOBILITÀ."
_MM_TESTE = [(n.lower(), f"Livello {n}") for n in ["D1", "D2", "C1", "C2", "C3", "B1", "B2", "B3", "A1"]] + [(None, _MM_FINE)]
_DM_ART, _DM_FINE = "Art. 9 - Inquadramento dei lavoratori", "Art. 10 - Discontinue prestazioni notturne di cura alla persona"
_DM_TESTE = [("a", "Livello A"), ("as", "Livello A Super"), ("b", "Livello B"), ("bs", "Livello B Super"), ("c", "Livello C"), ("cs", "Livello C Super"),
             ("d", "Livello D"), ("ds", "Livello D Super"), (None, "Note a verbale:")]


def _tra(teste, art, lid):
    i = next(k for k, (x, _) in enumerate(teste) if x == lid)
    return ([art, teste[i][1]], teste[i + 1][1])


def ambito(cid, lid, campo):
    """(catena di intestazioni, intestazione finale) del pezzo di documento in cui deve stare il campo «campo» del livello."""
    if campo == "prova":
        return {"multiservizi": (["Articolo 8 - PERIODO DI PROVA"], "Articolo 9 - CONDIZIONI DI MIGLIOR FAVORE"),
                "logistica": (["Art. 5 - Periodo di prova"], _LG_ART),
                "terziario": (["Art. 124 - Periodo di prova"], "Art. 125 - Declaratoria"),
                "metalmeccanici": (["Art. 2. – Periodo di prova."], "Art. 3. – Documenti, residenza e domicilio.")}[cid]
    if cid == "multiservizi":
        return ([_MS_ART, "LIVELLO PARAMETRO"], _MS_FINE) if campo == "parametro" else _tra(_MS_TESTE, _MS_ART, lid)
    if cid == "logistica":
        if campo == "area":
            return ([_LG_ART, "PERSONALE VIAGGIANTE"], "Qualifica 3:")
        if lid in _LG_QUAL:
            return ([_LG_ART, "PERSONALE VIAGGIANTE", _LG_QUAL[lid]], _LG_DOPO[_LG_QUAL[lid]])
        if lid.startswith(("i_", "l_")):
            return ([_LG_ART, "PERSONALE VIAGGIANTE", "Rider:"], _LG_FINE)
        return _tra(_LG_TESTE, _LG_ART, lid)
    if cid == "terziario":
        return (["Art. 125 - Declaratoria"], "Art. 126 - Formazione e aggiornamento") if lid == "q" else _tra(_TZ_TESTE, _TZ_ART, lid)
    if cid == "metalmeccanici":
        return {"campo": ([_MM_ART], _MM_FINE), "passaggi": ([_MM_FINE], "Art. 2. – Iniziative sperimentali."),
                "discontinui": (["Art. 6. – Addetti a mansioni discontinue o di semplice attesa o custodia."], "Art. 7. – Lavori indirettamente produttivi")
                }.get(campo) or _tra(_MM_TESTE, _MM_ART, lid)
    if cid == "domestico":
        return {"note_a_verbale": ([_DM_ART, "Note a verbale:"], _DM_FINE),
                "altri_articoli": ([_DM_FINE], "Art. 11 - Prestazioni esclusivamente d’attesa")}.get(campo) or _tra(_DM_TESTE, _DM_ART, lid)
    raise KeyError(cid)


def _cerca(t, ancora, da=0):
    return re.compile(r"(?<![A-Za-zÀ-ÿ])" + re.escape(norm_controllo(ancora))).search(t, da)


def nel_suo_ambito(fid, x, catena, fine):
    """Il testo (o i pezzi su due colonne) sta nel pezzo di documento che va dalla catena di intestazioni a «fine»."""
    trovato(fid, "")
    for t in NORM[fid]:
        for m0 in re.finditer(r"(?<![A-Za-zÀ-ÿ])" + re.escape(norm_controllo(catena[0])), t):
            pos = m0.start()
            for anc in catena[1:]:
                m = _cerca(t, anc, pos)
                pos = m.start() if m else -1
                if pos < 0:
                    break
            if pos < 0:
                continue
            m_f = _cerca(t, fine, pos + 1)
            pezzo_ = t[pos:m_f.start() if m_f else len(t)]
            if isinstance(x, dict):
                q0 = norm_controllo(x["pezzi"][0])
                i = pezzo_.find(q0)
                while i >= 0:
                    if all(norm_controllo(p) in pezzo_[i:i + 400] for p in x["pezzi"][1:]):
                        return True
                    i = pezzo_.find(q0, i + 1)
            elif norm_controllo(x) in pezzo_:
                return True
    return False


def citazioni(q):
    """(campo, testo o {"pezzi"}) per ogni testo del campo «inquadramento» di un livello (stesse regole di costruisci())."""
    for k, v in q.items():
        if k in ("fonte", "dove", "passaggi_dove", "discontinui_dove", "nota_nostra", "qualifica", "lettera"):
            continue
        if k == "parametro":
            yield k, v["riga"]
        elif k == "prova":
            for r_ in v["righe"] + ([v["nota"]] if v.get("nota") else []) + ([v["tabella"]["riga"], v["tabella"]["riga_intestazione"]] if v.get("tabella") else []):
                yield k, r_
        else:
            for f in _foglie(v):
                yield k, f


def _foglie(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from _foglie(y)
    elif isinstance(x, dict) and "pezzi" in x:
        yield x
    elif isinstance(x, dict):
        for k, y in x.items():
            if k not in ("dove", "fonte", "gruppo", "titolo"):
                yield from _foglie(y)


def costruisci():
    tutti = {"multiservizi": multiservizi(), "logistica": logistica(), "terziario": terziario(), "metalmeccanici": metalmeccanici(), "domestico": domestico()}
    for cid, livelli in tutti.items():
        for lid, x in livelli.items():
            fid = x["fonte"]
            for k, v in x.items():
                if k in ("fonte", "dove", "passaggi_dove", "discontinui_dove", "nota_nostra", "qualifica", "lettera"):
                    continue
                if k == "parametro":
                    controlla(fid, v["riga"])
                elif k == "prova":
                    controlla(fid, v["righe"])
                    if v.get("nota"):
                        controlla(fid, v["nota"])
                    if v.get("tabella"):
                        controlla(fid, [v["tabella"]["riga"], v["tabella"]["riga_intestazione"]])
                else:
                    controlla(fid, v)
            for campo, y in citazioni(x):
                if not nel_suo_ambito(fid, y, *ambito(cid, lid, campo)):
                    sys.exit(f"FUORI DAL SUO PEZZO ({cid}/{lid}, {campo}) in {fid}: {(y['testo'] if isinstance(y, dict) else y)[:100]}")
    return tutti


if __name__ == "__main__":
    tutti = costruisci()
    if "--mostra" in sys.argv:
        quali = [a for a in sys.argv[1:] if not a.startswith("--")]
        for cid, livelli in tutti.items():
            for lid, x in livelli.items():
                if not quali or f"{cid}/{lid}" in quali or cid in quali:
                    print(f"===== {cid}/{lid}")
                    print(json.dumps(x, ensure_ascii=False, indent=1))
        sys.exit()
    meta = json.loads(META.read_text(encoding="utf-8"))
    n = 0
    for cid, livelli in tutti.items():
        for L in meta["contratti"][cid]["livelli"]:
            if L["id"] in livelli:
                L["inquadramento"] = livelli[L["id"]]
                n += 1
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"inquadramento scritto per {n} livelli")
