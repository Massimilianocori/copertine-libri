"""Legge le fonti ufficiali delle festività (public holidays) 2026 e 2027 e scrive paytax/dati/public_holidays.json.

Uso (dalla radice del repository):
    python3 paytax/raccolta/festivi.py           # scarica, salva i file grezzi, scrive i dati
    python3 paytax/raccolta/festivi.py --frasi   # in più stampa, fonte per fonte, le frasi da tenere in «cerca» di raccolta/fonti.py

Client: lo stesso di raccolta/fonti.py (urllib, User-Agent dichiarato, nessun browser). Nessun blocco aggirato: una fonte che
risponde 403 resta non letta e lo Stato non riceve date. I file scaricati restano in raccolta/grezzi/festivi/ così come sono arrivati.

Da dove viene ogni data (campo «origine» di ogni riga):
  NSW  pagina nsw.gov.au, tabella 2026/2027 (listed)        WA   pagina wa.gov.au, tabella 2026/2027 (listed)
  VIC  file CSV «Important Dates» del governo del Victoria   ACT  file CSV dell'ACT Government su data.act.gov.au (listed)
  QLD  Holidays Act 1983: regola della legge (rule); i giorni di Pasqua, che la legge nomina senza data, dalla data del
       Good Friday stampata da NSW e WA (easter)             TAS  Statutory Holidays Act 2000, allo stesso modo
  SA, NT  nessuna fonte leggibile: nessuna riga.
Dopo questo: python3 paytax/raccolta/fonti.py <id ph_*> per registrare le fonti e le frasi in dati/fonti.json.
"""
import csv
import html
import io
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
sys.path.insert(0, str(QUI))
sys.path.insert(0, str(RADICE))
import festivi as PH  # noqa: E402
import fonti as F  # noqa: E402

GREZZI = QUI / "grezzi" / "festivi"
FILE = RADICE / "dati" / "public_holidays.json"
ANNI = (2026, 2027)
OGGI = date.today().isoformat()
MESI = {m: i + 1 for i, m in enumerate(PH.MESI)}
RE_DATA = re.compile(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{1,2}) (" + "|".join(PH.MESI) + r")(?: (\d{4}))?")

# Stati: fonte letta (id in raccolta/fonti.py) e, dove la pagina del governo con l'elenco non si legge, l'id di quella pagina.
STATI = {
    "nsw": {"nome": "New South Wales", "breve": "NSW", "fonte": "ph_nsw", "tipo_fonte": "NSW Government public holidays page",
            "come": "Dates as printed in the table of the NSW Government page."},
    "vic": {"nome": "Victoria", "breve": "VIC", "fonte": "ph_vic", "elenco_non_letto": "ph_vic_gov", "tipo_fonte": "Victorian Government “Important Dates” data file",
            "come": "Dates as listed in the Victorian Government data file, publisher Business Victoria."},
    "qld": {"nome": "Queensland", "breve": "QLD", "fonte": "ph_qld", "elenco_non_letto": "ph_qld_gov", "tipo_fonte": "Holidays Act 1983 (Qld), current text",
            "come": "Dates worked out by us from the rules in the Act; Easter dates as printed by the NSW and WA governments for the same days."},
    "wa": {"nome": "Western Australia", "breve": "WA", "fonte": "ph_wa", "tipo_fonte": "WA Government public holidays page",
           "come": "Dates as printed in the table of the WA Government page."},
    "sa": {"nome": "South Australia", "breve": "SA", "non_letta": "ph_sa"},
    "tas": {"nome": "Tasmania", "breve": "TAS", "fonte": "ph_tas", "elenco_non_letto": "ph_tas_gov", "tipo_fonte": "Statutory Holidays Act 2000 (Tas), current text",
            "come": "Dates worked out by us from the rules in the Act; Easter dates as printed by the NSW and WA governments for the same days."},
    "act": {"nome": "Australian Capital Territory", "breve": "ACT", "fonte": "ph_act", "elenco_non_letto": "ph_act_gov", "tipo_fonte": "ACT Government open data file",
            "come": "Dates as listed in the ACT Government data file of public holidays and school terms."},
    "nt": {"nome": "Northern Territory", "breve": "NT", "non_letta": "ph_nt"},
}
ORDINE = ["nsw", "vic", "qld", "wa", "sa", "tas", "act", "nt"]


def scarica(fid, nome_file):
    """Legge la fonte con il client di fonti.py e salva i byte così come arrivano. Restituisce (http, byte)."""
    codice, corpo = F.leggi(F.FONTI[fid]["url"])
    if codice == 200:
        GREZZI.mkdir(parents=True, exist_ok=True)
        (GREZZI / nome_file).write_bytes(corpo)
    return codice, corpo


def cella(x):
    return F.normalizza(re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", " ", x, flags=re.S)))


def tabella(pagina_html, intestazione):
    """Righe [nome, cella 2026, cella 2027] della prima tabella la cui intestazione contiene «intestazione»."""
    for m in re.finditer(r"<table\b.*?</table>", pagina_html, re.S):
        righe = [[cella(c) for c in re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr\b[^>]*>(.*?)</tr>", m.group(0), re.S)]
        if righe and all(x in " ".join(righe[0]) for x in intestazione):
            return righe[1:]
    raise SystemExit(f"tabella con intestazione {intestazione} non trovata: la pagina è cambiata")


def date_in(testo, anno):
    """[(date, giorno scritto dalla fonte)] delle date «Friday 25 December [2026]» in una cella."""
    out = []
    for g, n, mese, a in RE_DATA.findall(testo):
        if a and int(a) != anno:
            raise SystemExit(f"cella dell'anno {anno} con una data di un altro anno: {testo}")
        out.append((date(anno, MESI[mese], int(n)), g))
    return out


def riga(stato, d, nome, ambito, frase, dettaglio="", origine="listed", giorno_fonte=None, **altro):
    fid = STATI[stato]["fonte"]
    r = {"stato": stato, "anno": d.year, "data": d.isoformat(), "nome": nome, "ambito": ambito, "dettaglio": dettaglio, "origine": origine,
         "fonte": fid, "url": F.FONTI[fid]["url"], "checked_on": OGGI, "frase": frase}
    if giorno_fonte:
        r["giorno_fonte"] = giorno_fonte
    r.update(altro)
    return r


# ---------------------------------------------------------------- NSW
def leggi_nsw():
    codice, corpo = scarica("ph_nsw", "nsw.html")
    if codice != 200:
        raise SystemExit(f"ph_nsw: HTTP {codice}")
    out = []
    precedente = None
    for nome, *celle in tabella(corpo.decode("utf-8", errors="replace"), ["Holiday", "2026", "2027"]):
        frase = F.normalizza(" ".join([nome] + celle))
        for anno, c in zip(ANNI, celle):
            if c == "Not applicable":
                continue
            dd = date_in(c, anno)
            if len(dd) != 1:
                raise SystemExit(f"NSW: cella non capita: {nome} {anno}: {c}")
            d, g = dd[0]
            if nome == "Additional Day":
                out.append(riga("nsw", d, f"Additional public holiday for {precedente}", "additional", frase,
                                f"{precedente} falls on a weekend in {anno}, so this weekday is a public holiday as well.", giorno_fonte=g, per=precedente))
            elif nome == "Bank Holiday":
                out.append(riga("nsw", d, "Bank Holiday", "restricted", frase,
                                "Not a declared public holiday. Retail bank branches and certain financial institutions must stay closed; other employers treat it as a normal working day.", giorno_fonte=g))
            else:
                out.append(riga("nsw", d, nome, "statewide", frase, giorno_fonte=g))
        if nome != "Additional Day":
            precedente = nome
    return out


# ---------------------------------------------------------------- WA
def leggi_wa():
    codice, corpo = scarica("ph_wa", "wa.html")
    if codice != 200:
        raise SystemExit(f"ph_wa: HTTP {codice}")
    out = []
    for nome, *celle in tabella(corpo.decode("utf-8", errors="replace"), ["2026", "2027"]):
        frase = F.normalizza(" ".join([nome] + celle))
        for anno, c in zip(ANNI, celle):
            dd = date_in(c, anno)
            if not 1 <= len(dd) <= 2:
                raise SystemExit(f"WA: cella non capita: {nome} {anno}: {c}")
            d, g = dd[0]
            nota = "Some regional areas of WA hold this holiday on another date; the page says the 2027 regional dates will be published when known." if nome == "King's Birthday" else ""
            out.append(riga("wa", d, nome, "statewide", frase, nota, giorno_fonte=g))
            if len(dd) == 2:
                d2, g2 = dd[1]
                out.append(riga("wa", d2, f"Additional public holiday for {nome}", "additional", frase,
                                f"{nome} falls on a {g} in {anno}, so this day is also a public holiday.", giorno_fonte=g2, per=nome))
    return out


# ---------------------------------------------------------------- VIC (CSV del governo)
def leggi_vic():
    codice, corpo = scarica("ph_vic", "vic-important-dates.csv")
    if codice != 200:
        raise SystemExit(f"ph_vic: HTTP {codice}")
    out, visti = [], {}
    for x in csv.DictReader(io.StringIO(corpo.decode("utf-8-sig", errors="replace"))):
        if x["dateType"] != "PUBLIC_HOLIDAY":
            continue
        g, m, a = (int(v) for v in x["important_date"].split("/"))
        if a not in ANNI:
            continue
        d = date(a, m, g)
        nome, descr = x["name"].strip(), F.normalizza(x["description"])
        frase = ",".join([x["dateType"], x["name"], x["important_date"], x["publisher"]])
        if "additional public holiday" in descr:
            out.append(riga("vic", d, f"Additional public holiday for {nome}", "additional", frase, descr, per=nome))
        else:
            out.append(riga("vic", d, {"Melbourne Cup": "Melbourne Cup Day", "ANZAC Day": "Anzac Day"}.get(nome, nome), "statewide", frase, descr))
        visti[(a, nome)] = visti.get((a, nome), 0) + 1
    return out


# ---------------------------------------------------------------- ACT (CSV del governo)
ACT_GIORNO = {"Canberra Day": 0, "Reconciliation Day": 0, "King's Birthday": 0, "Labour Day": 0, "Good Friday": 4,
              "Easter Saturday - the day after Good Friday": 5, "Easter Sunday": 6, "Easter Monday": 0}
ACT_FISSE = {"New Year's Day": (1, 1), "Australia Day": (1, 26), "Anzac Day": (4, 25), "Christmas Day": (12, 25), "Boxing Day": (12, 26)}
ACT_ESCLUSE = re.compile(r"Term|Pupil free|School", re.I)
RE_OSSERVATA = re.compile(r"the public holiday is observed on the following (Monday|Tuesday) (\d{1,2}) (" + "|".join(PH.MESI) + ")")


def leggi_act():
    codice, corpo = scarica("ph_act", "act-public-holidays-and-term-dates.csv")
    if codice != 200:
        raise SystemExit(f"ph_act: HTTP {codice}")
    out, incoerenti = [], []
    for x in csv.DictReader(io.StringIO(corpo.decode("utf-8-sig", errors="replace"))):
        nome, descr = x["term_information_holiday"].strip(), F.normalizza(x["term_and_holiday_description"])
        d = date.fromisoformat(x["date"][:10])
        if d.year not in ANNI or ACT_ESCLUSE.search(nome) or x["jurisdiction"] != "act":
            continue
        frase = f'"{x["date"]}","{x["term_information_holiday"]}"'
        if nome in ACT_GIORNO:
            if d.weekday() != ACT_GIORNO[nome]:
                incoerenti.append({"nome": nome, "anno": d.year, "data_nel_file": d.isoformat(), "atteso": PH.GIORNI[ACT_GIORNO[nome]], "frase": frase, "descrizione": descr})
                continue
            out.append(riga("act", d, {"Easter Saturday - the day after Good Friday": "Easter Saturday"}.get(nome, nome), "statewide", frase))
        elif nome in ACT_FISSE:
            fissa = date(d.year, *ACT_FISSE[nome])
            if d == fissa:
                m = RE_OSSERVATA.search(descr)
                nota = ""
                if m:
                    oss = date(d.year, MESI[m.group(3)], int(m.group(2)))
                    if oss.weekday() != PH.GIORNI.index(m.group(1)) or not 0 < (oss - d).days <= 3:
                        raise SystemExit(f"ACT: giorno osservato non coerente: {descr}")
                    nota = (f"A {PH.giorno(d)} in {d.year}: the file says the public holiday is observed on the following {m.group(1)}, {oss.day} {PH.MESI[oss.month - 1]}, "
                            f"and does not say whether the {PH.giorno(d)} itself is also a public holiday.")
                    out.append(riga("act", oss, f"{nome} public holiday (observed day)", "substitute", m.group(0),
                                    f"The file lists {nome} on {d.day} {PH.MESI[d.month - 1]} and says the public holiday is observed on this day.", giorno_fonte=m.group(1), per=nome))
                elif d.weekday() >= 5:
                    nota = f"A {PH.giorno(d)} in {d.year}. The file lists no additional or observed weekday for it."
                out.append(riga("act", d, nome, "unclear" if m else "statewide", frase, nota))
            elif fissa.weekday() >= 5 and 0 < (d - fissa).days <= 3 and d.weekday() in (0, 1):
                out.append(riga("act", d, nome, "substitute", frase,
                                f"Listed by the source on this {PH.giorno(d)}; the status of {PH.giorno(fissa)} {fissa.day} {PH.MESI[fissa.month - 1]} {d.year} is not checked.", etichetta="Public holiday"))
            else:
                incoerenti.append({"nome": nome, "anno": d.year, "data_nel_file": d.isoformat(), "atteso": f"{fissa.day} {PH.MESI[fissa.month - 1]}", "frase": frase, "descrizione": descr})
        else:
            raise SystemExit(f"ACT: voce non prevista nel file: {nome} {d}")
    return out, incoerenti


# ---------------------------------------------------------------- QLD e TAS (testo della legge)
def leggi_legge(stato, nome_file, funzione, frasi, venerdi):
    fid = STATI[stato]["fonte"]
    codice, corpo = scarica(fid, nome_file)
    if codice != 200:
        raise SystemExit(f"{fid}: HTTP {codice}")
    testo = F.testo_html(corpo)
    mancano = [f for f in frasi if F.normalizza(f) not in testo]
    if mancano:
        raise SystemExit(f"{fid}: frasi della legge non trovate (testo cambiato, rifare le regole in festivi.py): {mancano}")
    out = []
    for anno in ANNI:
        for r in funzione(anno, venerdi[anno]):
            d = date.fromisoformat(r.pop("data"))
            x = riga(stato, d, r.pop("nome"), r.pop("ambito"), r.pop("frase"), r.pop("dettaglio"), r.pop("origine"))
            if x["origine"] == "easter":
                x["fonte_data"] = ["ph_nsw", "ph_wa"]
            out.append(x)
    return out


def non_controllate(incoerenti_act, righe):
    """Le righe «Not checked by us»: cosa manca, perché, e il link ufficiale da aprire."""
    def v(stato, cosa, fid, anno=None):
        return {"stato": stato, "anno": anno, "cosa": cosa, "fonte": fid, "url": F.FONTI[fid]["url"], "titolo": F.FONTI[fid]["titolo"], "checked_on": OGGI}
    out = [
        v("sa", "All South Australian public holidays for 2026 and 2027, including any part-day holidays", "ph_sa"),
        v("nt", "All Northern Territory public holidays for 2026 and 2027, including any part-day holidays", "ph_nt"),
        v("qld", "The Queensland Government list of dates, any day the Minister has substituted by Gazette notice, and the show holidays of each district", "ph_qld_gov"),
        v("tas", "The Tasmanian Government list of dates, and any change the Minister has made to the local holidays by public notice", "ph_tas_gov"),
        v("nsw", "Local public holidays and local event days declared for single council areas in regional NSW", "ph_nsw"),
    ]
    if not any(r["stato"] == "vic" and r["anno"] == 2027 and "AFL" in r["nome"] for r in righe):
        out.append(v("vic", "Friday before the AFL Grand Final 2027: the data file has no 2027 date for it", "ph_vic_gov", 2027))
    out.append(v("vic", "Local holidays arranged by non-metropolitan councils in place of Melbourne Cup Day", "ph_vic_gov"))
    for i in incoerenti_act:
        d = date.fromisoformat(i["data_nel_file"])
        out.append(dict(v("act", f"{i['nome']} {i['anno']}: the data file gives {PH.lunga(d)}, but this holiday falls on a {i['atteso']}; the row contradicts itself, so we print no date",
                          "ph_act_gov", i["anno"]), frase=i["frase"], data_nel_file=i["data_nel_file"]))
    for r in righe:
        if r["stato"] == "act" and r["ambito"] == "statewide" and "lists no additional" in r["dettaglio"]:
            d = date.fromisoformat(r["data"])
            out.append(dict(v("act", f"Whether a weekday is added for {r['nome']} {r['anno']}, which falls on a {PH.giorno(d)}: the data file lists none", "ph_act_gov", r["anno"]),
                            dubbia=PH.dopo(d, 0).isoformat()))  # il lunedì dopo: nella tabella di confronto la cella dell'ACT dice «not checked»
    return out


def main():
    nsw, wa = leggi_nsw(), leggi_wa()
    venerdi = {}
    for anno in ANNI:
        a = {r["data"] for r in nsw if r["nome"] == "Good Friday" and r["anno"] == anno}
        b = {r["data"] for r in wa if r["nome"] == "Good Friday" and r["anno"] == anno}
        if len(a) != 1 or a != b:
            raise SystemExit(f"Good Friday {anno}: NSW {a} e WA {b} non coincidono")
        venerdi[anno] = date.fromisoformat(a.pop())
        if venerdi[anno].weekday() != 4:
            raise SystemExit(f"Good Friday {anno} non è un venerdì")
    vic = leggi_vic()
    act, incoerenti = leggi_act()
    qld = leggi_legge("qld", "qld-holidays-act-1983.html", PH.righe_qld, PH.QLD_ACT.values(), venerdi)
    tas = leggi_legge("tas", "tas-statutory-holidays-act-2000.html", PH.righe_tas, list(PH.TAS_ACT.values()) + [x[0] for x in PH.TAS_LOCALI], venerdi)
    righe = sorted(nsw + vic + qld + wa + tas + act, key=lambda r: (ORDINE.index(r["stato"]), r["data"], r["nome"]))
    chiavi = [(r["stato"], r["data"], r["nome"]) for r in righe]
    if len(chiavi) != len(set(chiavi)):
        raise SystemExit("righe doppie: " + str([k for k in chiavi if chiavi.count(k) > 1]))
    for r in righe:  # il giorno scritto dalla fonte deve essere quello del calendario
        if r.get("giorno_fonte") and r["giorno_fonte"] != PH.giorno(date.fromisoformat(r["data"])):
            raise SystemExit(f"la fonte scrive {r['giorno_fonte']} per {r['data']} ({r['stato']} {r['nome']}), il calendario dice {PH.giorno(date.fromisoformat(r['data']))}")
    out = {
        "_nota": ("Scritto da raccolta/festivi.py: non modificare a mano. Una riga per festività: data, nome, Stato, ambito, fonte ufficiale (id in fonti.json), "
                  "indirizzo, data di lettura, frase della fonte da cui viene la riga, origine (listed = data stampata dalla fonte; rule = data calcolata dalla regola "
                  "della legge; easter = giorno nominato dalla legge, data stampata da NSW e WA). non_controllate = righe «Not checked by us» con il link ufficiale."),
        "letto_il": OGGI, "anni": list(ANNI), "ordine": ORDINE, "ambiti": PH.AMBITI,
        "venerdi_santo": {str(a): d.isoformat() for a, d in venerdi.items()},
        "stati": STATI, "righe": righe, "non_controllate": non_controllate(incoerenti, righe),
    }
    FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for s in ORDINE:
        n = [r for r in righe if r["stato"] == s]
        print(f"{s:4} {len(n):3} righe ({sum(1 for r in n if r['anno'] == 2026)} nel 2026, {sum(1 for r in n if r['anno'] == 2027)} nel 2027)"
              + ("" if "fonte" in STATI[s] else "  fonte non leggibile: nessuna riga"))
    print(f"ACT: {len(incoerenti)} voci del file scartate perché incoerenti: " + "; ".join(f"{i['nome']} {i['data_nel_file']}" for i in incoerenti))
    if "--frasi" in sys.argv:
        for fid in sorted({r["fonte"] for r in righe}):
            frasi = []
            for r in righe:
                if r["fonte"] == fid and r["frase"] not in frasi:
                    frasi.append(r["frase"])
            print(f"\n{fid}:")
            for f in frasi:
                print("    " + json.dumps(f, ensure_ascii=False) + ",")


if __name__ == "__main__":
    main()
