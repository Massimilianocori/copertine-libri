"""Public holidays by state (sezione /public-holidays/, 13/12/2026): regole di calcolo delle date e testi delle pagine.

Dati: dati/public_holidays.json, scritto da raccolta/festivi.py (ogni riga con fonte, indirizzo e data di lettura).
Fonti: dati/fonti.json, id ph_*. Tre modi di avere una data, scritti in ogni riga («origine»):
  listed  la data è stampata dalla fonte ufficiale (NSW e WA: pagina del governo; VIC e ACT: file di dati del governo);
  rule    la legge dello Stato dà la regola («the first Monday in May») e la data la calcola righe_qld()/righe_tas();
  easter  la legge nomina il giorno (Good Friday) senza data: la data è quella stampata dalle pagine NSW e WA.
SA e NT: nessuna fonte leggibile, nessuna riga, solo «Not checked by us» con il link ufficiale.

Regole dei testi (come lsl.py): le parti tra <q> sono parola per parola una frase controllata della fonte; [[id]] diventa il
rimando numerato; le date nei testi si scrivono con {d:AAAA-MM-GG} (giorno della settimana calcolato dal codice) e verifica.py
(6d) controlla che ogni data scritta in una pagina di uno Stato sia una riga di quello Stato.
"""
import json
from datetime import date, timedelta
from pathlib import Path

FILE = Path(__file__).resolve().parent / "dati" / "public_holidays.json"
DATI = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {"ordine": [], "stati": {}, "righe": [], "non_controllate": [], "anni": []}
ORDINE = DATI["ordine"]
STATI = DATI["stati"]
RIGHE = DATI["righe"]
LETTI = [s for s in ORDINE if "fonte" in STATI[s]]
NON_LETTI = [s for s in ORDINE if "fonte" not in STATI[s]]

GIORNI = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MESI = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
LUN, MAR, MER, GIO, VEN, SAB, DOM = range(7)

# ambito di una riga -> etichetta mostrata
AMBITI = {
    "statewide": "Public holiday",
    "additional": "Additional public holiday",
    "substitute": "Public holiday (moved day)",
    "part-day": "Part-day public holiday",
    "regional": "Part of the state only",
    "restricted": "Not a public holiday",
    "unclear": "Listed by the source; status of the weekend day not checked",
}
GIORNO_INTERO = ("statewide", "additional", "substitute")  # ambiti che valgono in tutto lo Stato per l'intera giornata


def giorno(d):
    return GIORNI[d.weekday()]


def lunga(d, con_giorno=True):
    """date -> 'Monday 28 December 2026' (il giorno della settimana lo calcola il codice, non è mai scritto a mano)."""
    if isinstance(d, str):
        d = date.fromisoformat(d)
    return (giorno(d) + " " if con_giorno else "") + f"{d.day} {MESI[d.month - 1]} {d.year}"


def ennesimo(anno, mese, gs, n):
    """L'n-esimo giorno della settimana gs (0 = lunedì) del mese."""
    d = date(anno, mese, 1)
    d += timedelta(days=(gs - d.weekday()) % 7)
    return d + timedelta(days=7 * (n - 1))


def ultimo(anno, mese, gs):
    d = date(anno + (mese == 12), mese % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - gs) % 7)


def prima_di(d, gs):
    """L'ultimo giorno della settimana gs che viene prima di d (d escluso)."""
    return d - timedelta(days=(d.weekday() - gs) % 7 or 7)


def dopo(d, gs):
    """Il primo giorno della settimana gs che viene dopo d (d escluso)."""
    return d + timedelta(days=(gs - d.weekday()) % 7 or 7)


def pasqua_calcolata(anno):
    """Domenica di Pasqua con il calcolo gregoriano. NON è la fonte delle date: serve a verifica.py come controllo incrociato."""
    a, b, c = anno % 19, anno // 100, anno % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h_ = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h_ - k) % 7
    m = (a + 11 * h_ + 22 * l_) // 451
    mese = (h_ + l_ - 7 * m + 114) // 31
    return date(anno, mese, (h_ + l_ - 7 * m + 114) % 31 + 1)


def _r(d, nome, ambito, frase, dettaglio="", origine="rule", **altro):
    return dict({"data": d.isoformat(), "nome": nome, "ambito": ambito, "dettaglio": dettaglio, "origine": origine, "frase": frase}, **altro)


# ------------------------------------------------------------------ Queensland: Holidays Act 1983, s 2 e schedule
QLD_ACT = {
    "1gen": "A public holiday is to be observed on 1 January.",
    "2gen": "A public holiday is to be observed on 2 January only if 1 January is a Sunday.",
    "3gen": "A public holiday is to be observed on 3 January only if 1 January is a Saturday.",
    "26gen": "A public holiday is to be observed on— (a) 26 January; or (b) if 26 January is a Saturday or Sunday—the following Monday.",
    "venerdi": "A public holiday is to be observed on the Friday publicly observed as Good Friday.",
    "sabato": "A public holiday is to be observed on the day after Good Friday.",
    "domenica": "A public holiday is to be observed on the Sunday following Good Friday.",
    "lunedi": "A public holiday is to be observed on the Monday following Good Friday.",
    "anzac": "A public holiday is to be observed on— (a) 25 April; or (b) if 25 April is a Sunday—the following Monday.",
    "lavoro": "A public holiday is to be observed on the first Monday in May.",
    "sovrano": "A public holiday is to be observed on the first Monday in October.",
    "25dic": "A public holiday is to be observed on 25 December.",
    "26dic": "A public holiday is to be observed on 26 December.",
    "27dic": "A public holiday is to be observed on 27 December only if 25 December is a Saturday or Sunday.",
    "28dic": "A public holiday is to be observed on 28 December only if 26 December is a Saturday or Sunday.",
    "vigilia": "A public holiday is to be observed for the part of the day on 24 December (Christmas Eve) from 6p.m. to midnight.",
    "ministro": "The Minister may, by Gazette notice, substitute another day for a public holiday under section 2 .",
    "show": "except where the holiday is in respect of an annual agricultural, horticultural or industrial show when it shall also be a public holiday",
}


def righe_qld(anno, venerdi_santo):
    """Le festività del Queensland per un anno, dalla regola della legge. venerdi_santo: data letta dalle pagine NSW e WA."""
    A, out = QLD_ACT, []
    capodanno = date(anno, 1, 1)
    out.append(_r(capodanno, "New Year's Day", "statewide", A["1gen"]))
    if capodanno.weekday() == DOM:
        out.append(_r(date(anno, 1, 2), "Additional public holiday for New Year's Day", "additional", A["2gen"], "1 January is a Sunday, so 2 January is a public holiday as well."))
    if capodanno.weekday() == SAB:
        out.append(_r(date(anno, 1, 3), "Additional public holiday for New Year's Day", "additional", A["3gen"], "1 January is a Saturday, so Monday 3 January is a public holiday as well."))
    au = date(anno, 1, 26)
    if au.weekday() in (SAB, DOM):
        out.append(_r(dopo(au, LUN), "Australia Day", "substitute", A["26gen"], f"26 January is a {giorno(au)}, so the public holiday is the following Monday; 26 January itself is not the public holiday."))
    else:
        out.append(_r(au, "Australia Day", "statewide", A["26gen"]))
    pasqua = {"origine": "easter"}
    out.append(_r(venerdi_santo, "Good Friday", "statewide", A["venerdi"], **pasqua))
    out.append(_r(venerdi_santo + timedelta(days=1), "The day after Good Friday (Easter Saturday)", "statewide", A["sabato"], **pasqua))
    out.append(_r(venerdi_santo + timedelta(days=2), "Easter Sunday", "statewide", A["domenica"], **pasqua))
    out.append(_r(venerdi_santo + timedelta(days=3), "Easter Monday", "statewide", A["lunedi"], **pasqua))
    anzac = date(anno, 4, 25)
    if anzac.weekday() == DOM:
        out.append(_r(dopo(anzac, LUN), "Anzac Day", "substitute", A["anzac"], "25 April is a Sunday, so the public holiday is the following Monday; the Sunday itself is not the public holiday."))
    else:
        out.append(_r(anzac, "Anzac Day", "statewide", A["anzac"],
                      "25 April is a Saturday: the Act moves the holiday only when 25 April is a Sunday, so there is no extra weekday." if anzac.weekday() == SAB else ""))
    out.append(_r(ennesimo(anno, 5, LUN, 1), "Labour Day", "statewide", A["lavoro"]))
    out.append(_r(ennesimo(anno, 10, LUN, 1), "King's Birthday (Birthday of the Sovereign)", "statewide", A["sovrano"]))
    out.append(_r(date(anno, 12, 24), "Christmas Eve, 6pm to midnight", "part-day", A["vigilia"],
                  "Part-day public holiday from 6pm to midnight. The Act says it counts only for working out entitlements under industrial laws and instruments, including the Fair Work Act."))
    natale, stefano = date(anno, 12, 25), date(anno, 12, 26)
    out.append(_r(natale, "Christmas Day", "statewide", A["25dic"]))
    out.append(_r(stefano, "Boxing Day", "statewide", A["26dic"]))
    if natale.weekday() in (SAB, DOM):
        out.append(_r(date(anno, 12, 27), "Additional public holiday for Christmas Day", "additional", A["27dic"], f"25 December is a {giorno(natale)}, so 27 December is a public holiday as well."))
    if stefano.weekday() in (SAB, DOM):
        out.append(_r(date(anno, 12, 28), "Additional public holiday for Boxing Day", "additional", A["28dic"], f"26 December is a {giorno(stefano)}, so 28 December is a public holiday as well."))
    return out


# ------------------------------------------------------------------ Tasmania: Statutory Holidays Act 2000, s 4, s 5 e Schedule 1
TAS_ACT = {
    "capodanno": "(a) New Year's Day (1 January), unless that day falls on a Saturday or Sunday, in which case the Monday following New Year's Day;",
    "australia": "(b) Australia Day (26 January), unless that day falls on a Saturday or Sunday, in which case the following Monday;",
    "otto_ore": "(c) the second Monday in March, known as Eight Hours Day or Labour Day;",
    "venerdi": "(d) Good Friday;",
    "domenica": "[Section 4 Amended by No. 18 of 2026, s. 4, Applied:09 Oct 2026] Easter Sunday;",
    "lunedi": "(e) Easter Monday;",
    "anzac": "(g) Anzac Day (25 April);",
    "sovrano": "(h) the second Monday in June, for the anniversary of the birthday of the Sovereign;",
    "natale": "Christmas Day (25 December);",
    "natale_sab": "if Christmas Day falls on a Saturday, the Monday following Christmas Day;",
    "natale_dom": "if Christmas Day falls on a Sunday, the Tuesday following Christmas Day;",
    "stefano": "(j) Boxing Day (26 December), unless that day falls on a Saturday or Sunday, in which case – (i) the Monday following Boxing Day, if that day falls on a Saturday; or "
               "(ii) the Tuesday following Boxing Day, if that day falls on a Sunday.",
    "generali": "The following are statutory holidays to be observed as public holidays generally:",
    "locali": "are statutory holidays to be observed as public holidays for the full day in respect of the occasions specified in column 2 of that Part for the areas of the State specified in column 3 of that Part",
    "martedi": "A person to whom this section applies is entitled, without loss of pay, to the following: (a) a holiday on Easter Tuesday;",
}
TAS_DOMENICA_DAL = date(2026, 10, 9)  # «Applied:09 Oct 2026»: la domenica di Pasqua entra nella legge da questa data
# Schedule 1, Part 1: (frase della legge = giorno + occasione + zona, nome, zona in breve, funzione dell'anno)
TAS_LOCALI = [
    ("1. Second Monday in February Royal Hobart Regatta All that part of Tasmania south of and including Oatlands and Swansea excluding Bronte Park, Catagunya, Strathgordon, Tarraleah, Wayatinah and the West Coast",
     "Royal Hobart Regatta", "Southern Tasmania: south of and including Oatlands and Swansea, excluding Bronte Park, Catagunya, Strathgordon, Tarraleah, Wayatinah and the West Coast",
     lambda a: ennesimo(a, 2, LUN, 2)),
    ("3. First Tuesday in March King Island Show Municipal area of King Island", "King Island Show", "Municipal area of King Island", lambda a: ennesimo(a, 3, MAR, 1)),
    ("10. Friday following the first Thursday in May Agfest Municipal Area of Circular Head", "Agfest", "Municipal area of Circular Head",
     lambda a: ennesimo(a, 5, GIO, 1) + timedelta(days=1)),
    ("4. Friday preceding first Saturday in October Burnie Show Municipal areas of Burnie, Waratah-Wynyard and West Coast", "Burnie Show",
     "Municipal areas of Burnie, Waratah-Wynyard and West Coast", lambda a: ennesimo(a, 10, SAB, 1) - timedelta(days=1)),
    ("5. Thursday preceding second Saturday in October Royal Launceston Show Municipal areas of Break O'Day, Dorset, George Town, Launceston, Meander Valley, Northern Midlands and West Tamar",
     "Royal Launceston Show", "Municipal areas of Break O'Day, Dorset, George Town, Launceston, Meander Valley, Northern Midlands and West Tamar",
     lambda a: ennesimo(a, 10, SAB, 2) - timedelta(days=2)),
    ("6. Friday preceding third Saturday in October Flinders Island Show Municipal area of Flinders", "Flinders Island Show", "Municipal area of Flinders",
     lambda a: ennesimo(a, 10, SAB, 3) - timedelta(days=1)),
    ("7. Thursday preceding fourth Saturday in October Royal Hobart Show All that part of Tasmania south of and including Oatlands and Swansea, also Bronte Park, Strathgordon, Tarraleah and Wayatinah, excluding the West Coast",
     "Royal Hobart Show", "Southern Tasmania: south of and including Oatlands and Swansea, also Bronte Park, Strathgordon, Tarraleah and Wayatinah, excluding the West Coast",
     lambda a: ennesimo(a, 10, SAB, 4) - timedelta(days=2)),
    ("8. First Monday in November Recreation Day All parts of Tasmania in which a statutory holiday is not observed for the Royal Hobart Regatta", "Recreation Day",
     "All parts of Tasmania where the Royal Hobart Regatta holiday is not observed", lambda a: ennesimo(a, 11, LUN, 1)),
    ("9. Friday nearest last day in November, but not later than first day in December Devonport Show Municipal areas of Devonport, Kentish and Latrobe", "Devonport Show",
     "Municipal areas of Devonport, Kentish and Latrobe", lambda a: tas_devonport(a)),
]


def tas_devonport(anno):
    """«Friday nearest last day in November, but not later than first day in December»: il venerdì più vicino al 30 novembre tra quelli fino al 1° dicembre."""
    fine = date(anno, 11, 30)
    candidati = [fine + timedelta(days=k) for k in range(-6, 2) if (fine + timedelta(days=k)).weekday() == VEN]
    return min(candidati, key=lambda d: abs((d - fine).days))


def righe_tas(anno, venerdi_santo):
    A, out = TAS_ACT, []
    for chiave, nome, d in (("capodanno", "New Year's Day", date(anno, 1, 1)), ("australia", "Australia Day", date(anno, 1, 26))):
        if d.weekday() in (SAB, DOM):
            out.append(_r(dopo(d, LUN), nome, "substitute", A[chiave], f"{d.day} January is a {giorno(d)}, so the public holiday is the following Monday instead."))
        else:
            out.append(_r(d, nome, "statewide", A[chiave]))
    out.append(_r(ennesimo(anno, 3, LUN, 2), "Eight Hours Day (Labour Day)", "statewide", A["otto_ore"]))
    pasqua = {"origine": "easter"}
    out.append(_r(venerdi_santo, "Good Friday", "statewide", A["venerdi"], **pasqua))
    domenica = venerdi_santo + timedelta(days=2)
    if domenica >= TAS_DOMENICA_DAL:
        out.append(_r(domenica, "Easter Sunday", "statewide", A["domenica"], "Easter Sunday was added to the Act by an amendment applied from 9 October 2026.", **pasqua))
    out.append(_r(venerdi_santo + timedelta(days=3), "Easter Monday", "statewide", A["lunedi"], **pasqua))
    anzac = date(anno, 4, 25)
    out.append(_r(anzac, "Anzac Day", "statewide", A["anzac"],
                  f"25 April is a {giorno(anzac)}: the Act names 25 April with no replacement weekday." if anzac.weekday() in (SAB, DOM) else ""))
    out.append(_r(ennesimo(anno, 6, LUN, 2), "King's Birthday", "statewide", A["sovrano"]))
    natale, stefano = date(anno, 12, 25), date(anno, 12, 26)
    out.append(_r(natale, "Christmas Day", "statewide", A["natale"]))
    if natale.weekday() == SAB:
        out.append(_r(dopo(natale, LUN), "Additional public holiday for Christmas Day", "additional", A["natale_sab"], "25 December is a Saturday, so the following Monday is a public holiday as well."))
    if natale.weekday() == DOM:
        out.append(_r(dopo(natale, MAR), "Additional public holiday for Christmas Day", "additional", A["natale_dom"], "25 December is a Sunday, so the following Tuesday is a public holiday as well."))
    if stefano.weekday() == SAB:
        out.append(_r(dopo(stefano, LUN), "Boxing Day", "substitute", A["stefano"], "26 December is a Saturday, so the Boxing Day public holiday is the following Monday; the Saturday itself is not the public holiday."))
    elif stefano.weekday() == DOM:
        out.append(_r(dopo(stefano, MAR), "Boxing Day", "substitute", A["stefano"], "26 December is a Sunday, so the Boxing Day public holiday is the following Tuesday; the Sunday itself is not the public holiday."))
    else:
        out.append(_r(stefano, "Boxing Day", "statewide", A["stefano"]))
    for frase, nome, zona, f in TAS_LOCALI:
        out.append(_r(f(anno), nome, "regional", frase, zona))
    return out


# ------------------------------------------------------------------ letture sui dati
def righe_stato(s, anno=None, ambiti=None):
    return sorted((r for r in RIGHE if r["stato"] == s and (anno is None or r["anno"] == anno) and (ambiti is None or r["ambito"] in ambiti)),
                  key=lambda r: (r["data"], r["nome"]))


def prossima(s, oggi):
    """La prossima giornata intera di festa in tutto lo Stato da oggi in poi (oggi compreso); None se i dati finiscono."""
    for r in righe_stato(s, ambiti=GIORNO_INTERO):
        if date.fromisoformat(r["data"]) >= oggi:
            return r
    return None


def riga(s, iso):
    """La riga di uno Stato per una data (la prima se ce n'è più d'una); errore se manca: i testi non possono citare date senza riga."""
    rr = [r for r in RIGHE if r["stato"] == s and r["data"] == iso]
    if not rr:
        raise SystemExit(f"public holidays: il testo cita {iso} per {s}, ma nei dati non c'è nessuna riga")
    return rr[0]


# ================================================================== testi delle pagine
# Segni nei testi: {d:AAAA-MM-GG} data di una riga dello Stato della pagina (nell'indice {d:stato:AAAA-MM-GG}); {n:AAAA-MM-GG} giorno che
# NON è festa in quello Stato (verifica.py controlla che davvero non ci sia una riga a giornata intera); {conta:AAAA} giornate intere di
# festa in tutto lo Stato in quell'anno; [[id]] rimando alla fonte; <q>…</q> parola per parola da una frase controllata.
AVVISO = ("<strong>General information, not legal or workplace advice.</strong> The dates are those in the official sources linked on this page, read on the date shown; "
          "a government can declare, move or cancel a public holiday after that. What an employee is paid depends on the award, enterprise agreement or contract "
          "that covers the job, which this site cannot see. Check the official list of the state or territory before a pay run, and the award or the Fair Work Ombudsman before settling a rate.")

ORIGINI = {
    "listed": "date printed by the source",
    "rule": "date worked out by us from the rule in the Act",
    "easter": "day named in the Act; date as printed by the NSW and WA governments",
}

# Date scritte nei testi che non sono festività: modifiche di legge, compilazioni, «last updated» di una pagina (verifica.py 6d le ammette).
ALTRE_DATE = {"2026-10-09": "Tasmania: amendment that added Easter Sunday, applied 9 October 2026", "2026-07-07": "Fair Work Act, compilation date",
              "2026-11-05": "WA page, last updated"}

# Finestra della tabella di confronto dell'indice: da Natale 2026 a Pasqua 2027.
CONFRONTO = ("2026-12-24", "2027-03-29")

# Link ufficiali per gli Stati non letti e per gli elenchi del governo non letti: (testo, indirizzo)
LINK_UFFICIALI = {
    "sa": [("SafeWork SA: public holidays", "https://www.safework.sa.gov.au/resources/public-holidays")],
    "nt": [("Northern Territory Government: public holidays", "https://nt.gov.au/nt-public-holidays")],
}

PAGINE = {
    "nsw": {
        "titolo": "NSW Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "NSW public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "NSW public holidays for 2026 and 2027 from the NSW Government list, with additional days, the Bank Holiday, and who is paid what under the Fair Work Act.",
        "sub": "Every date from the NSW Government page, the additional days when a holiday lands on a weekend, and what an employer owes for the day.",
        "risposta": ("<p>The NSW Government list has <strong>{conta:2026} public holidays in 2026 and {conta:2027} in 2027</strong>, counting the additional days that follow a holiday "
                     "falling on a weekend. Over Christmas 2026 the public holidays are {d:2026-12-25}, {d:2026-12-26} and {d:2026-12-28}, then {d:2027-01-01}.[[ph_nsw]] "
                     "An employee who would normally work on one of those days gets the day off on the base rate of pay for their ordinary hours; anything above that, "
                     "such as a penalty rate for working the day, comes from the award or agreement.[[ph_fwa]]</p>"),
        "sezioni": [
            ("weekend", "When Christmas Day, Boxing Day or New Year's Day falls on a weekend", [
                "New South Wales adds a day and keeps the original one. The government page puts it this way: <q>when New Year's Day, Christmas Day or Boxing Day falls on a Saturday or Sunday "
                "there is to be an additional public holiday on the following Monday or Tuesday</q>.[[ph_nsw]] In 2026 only Boxing Day is caught: {d:2026-12-26} stays a public holiday and "
                "{d:2026-12-28} is added. In 2027 both days are caught, so the list runs {d:2027-12-25}, {d:2027-12-26}, {d:2027-12-27} and {d:2027-12-28}, four public holidays in a row.",
                "For rosters this matters more than it looks. A shop that trades on the Saturday after Christmas 2026 is trading on a public holiday, and an office that reopens on the Monday "
                "is reopening on one too. Staff who work both have worked two public holidays, not a holiday and an ordinary day."]),
            ("anzac-australia-day", "Australia Day and Anzac Day in NSW", [
                "Australia Day follows a different rule: the holiday moves instead of doubling. In the words of the page, <q>when Australia Day (26 January) falls on a Saturday or Sunday, "
                "there will be no public holiday on that day and instead the following Monday is to be the public holiday</q>.[[ph_nsw]] Neither year needs it: {d:2026-01-26} and {d:2027-01-26} are weekdays.",
                "Anzac Day falls on a weekend in both years, and the NSW table adds a Monday in both: Anzac Day on {d:2026-04-25} with an additional public holiday on {d:2026-04-27}, "
                "and Anzac Day on {d:2027-04-25} with an additional public holiday on {d:2027-04-26}. One of the questions further down the same page says <q>The Anzac Day holiday is always recognised and observed "
                "on the 25 April every year. This includes when it falls on a weekend.</q> That answer only confirms that 25 April itself is kept as the holiday; it does not take the Monday away. "
                "So both days are public holidays in NSW in 2026 and in 2027.[[ph_nsw]]"]),
            ("bank-holiday", "Bank Holiday, local public holidays and local event days", [
                "The first Monday in August sits in the NSW table as Bank Holiday ({d:2026-08-03} and {d:2027-08-02}) with a footnote that settles its status: <q>The Bank Holiday is not a declared public holiday</q>. "
                "It is listed because <q>Retail bank branches and certain financial institutions are required to remain closed on the first Monday in August (Bank Holiday) unless otherwise exempt</q>.[[ph_nsw]] "
                "For every other employer it is an ordinary Monday in the pay run, unless an award or agreement gives that industry the day.",
                "Regional councils can ask for days of their own, and the two kinds are treated differently at work. <q>A local public holiday is a declared public holiday for that area for work purposes.</q> "
                "A local event day is not: <q>Importantly, Local Event Days are not a declared public holiday for work purposes.</q>[[ph_nsw]] The lists of those days are on separate pages that we have not checked, "
                "so none of them is in the tables above. With staff based in a regional council area, look the area up on the NSW Government page before paying a week that has a show or race day in it."]),
            ("employers", "Who is paid for a NSW public holiday, and how much", [
                "For employers in the national workplace system the NSW page points to the Fair Work Act, and section 116 sets the floor: when an employee is absent because the day is a public holiday, "
                "<q>the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work</q>.[[ph_nsw,ph_fwa]] The test is the employee's own pattern of work, day by day.",
                "Take the last week of December 2026. A full-timer whose ordinary hours run Monday to Friday is paid a normal day for the Friday and for the additional Monday without working either; "
                "the Saturday costs nothing for that employee, because Saturday is not one of their days. A part-timer who works Thursday to Saturday is in the opposite position: paid for the Friday and the Saturday "
                "if the business is shut, and not for the Monday, since their hours <q>do not include the day of the week on which the public holiday occurs</q>. "
                "A casual is paid only for shifts worked; the note to section 116 gives <q>a casual employee who is not rostered on for the public holiday</q> as its example of someone with no entitlement.[[ph_fwa]]",
                "Working the day is a separate question. The NSW page says <q>In most cases an employee that works on a gazetted public holiday is entitled to extra payment. This is usually in the form of an additional penalty or loading.</q>[[ph_nsw]] "
                "The size of that penalty is not in the Fair Work Act and not on this site. It is the public holiday rate in the modern award or enterprise agreement that covers the job, "
                "and it changes from award to award and between permanent and casual staff."]),
            ("payroll", "The Christmas 2026 pay run in NSW, step by step", [
                "<ol><li>Enter {d:2026-12-25}, {d:2026-12-26}, {d:2026-12-28} and {d:2027-01-01} as public holidays in the pay calendar. The additional Monday is the one a calendar built from fixed dates leaves out.</li>"
                "<li>Set each holiday against each employee's ordinary hours. Hours fall on that weekday: pay them at the base rate, with no leave deducted. No hours that day: nothing is due.</li>"
                "<li>Staff on annual leave over the break keep those days, because on a public holiday <q>the employee is taken not to be on paid annual leave on that public holiday</q>.[[ph_fwa]]</li>"
                "<li>For hours actually worked on any of the four days, apply the public holiday rate of the award or agreement and keep the roster that shows who worked.</li>"
                "<li><a href=\"/long-service-leave/nsw/\">Long service leave in NSW</a> that runs across the break gets longer: where the holiday is a normal working day, the page says <q>an extra day must be added to the Long Service Leave period</q>.[[ph_nsw]]</li></ol>"]),
        ],
    },
    "vic": {
        "titolo": "Victoria Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "Victoria public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "Victoria public holidays 2026 and 2027 from the Victorian Government dates file: Christmas extra days, Melbourne Cup, AFL Grand Final Friday, and holiday pay.",
        "sub": "Dates from the Victorian Government's own data file of important dates, the extra days at Christmas, the two holidays only Victoria has, and what the day costs an employer.",
        "risposta": ("<p>The Victorian Government dates file lists <strong>{conta:2026} public holidays for 2026 and {conta:2027} for 2027</strong>. Christmas 2026 gives {d:2026-12-25}, "
                     "{d:2026-12-26} and an additional {d:2026-12-28}; New Year's Day is {d:2027-01-01}. The 2027 list has no date yet "
                     "for the Friday before the AFL Grand Final: that day is not yet in the file.[[ph_vic]] Pay for the day follows the Fair Work Act: base rate for the ordinary hours of an employee who would have worked, "
                     "and the award or agreement for anyone who does work.[[ph_fwa]]</p>"),
        "sezioni": [
            ("weekend", "Christmas and Boxing Day on a weekend: Victoria adds a day", [
                "The file explains each extra day in a note. For 2026: <q>As Boxing Day falls on a Saturday, an additional public holiday is given on the following Monday.</q> So {d:2026-12-26} is a public holiday in its own right "
                "and {d:2026-12-28} is one more.[[ph_vic]] For 2027 there are two notes, <q>As Christmas Day falls on a Saturday, an additional public holiday is given on the following Monday.</q> and "
                "<q>As Boxing Day falls on a Sunday, an additional public holiday is given on the following Tuesday.</q> The run is {d:2027-12-25}, {d:2027-12-26}, {d:2027-12-27} and {d:2027-12-28}.",
                "Anzac Day gets no such treatment. The note against it reads <q>ANZAC Day is commemorated on the day it falls. There is no replacement holiday when ANZAC Day falls on a weekend.</q>[[ph_vic]] "
                "That bites in both years: {d:2026-04-25} and {d:2027-04-25}. A Monday-to-Friday workforce gets no day off for Anzac Day in either year, while weekend staff are working, or absent on, a public holiday."]),
            ("cup-grand-final", "Melbourne Cup Day and the Friday before the AFL Grand Final", [
                "Two days on the Victorian list exist in no other state. Melbourne Cup Day is {d:2026-11-03} and {d:2027-11-02}, with a condition attached: "
                "<q>Melbourne Cup Day is a public holiday across all of Victoria unless alternate local holiday has been arranged by a non-metro council.</q>[[ph_vic]] "
                "A business outside Melbourne should check with its council which of the two days applies, because the swap replaces Cup Day for that area and does not add to it. The council arrangements are not in the file and we have not checked them.",
                "The Friday before the AFL Grand Final was {d:2026-09-25}. The date depends on the football fixture, and the file we read, dated October 2026, has no entry for 2027. "
                "Until Business Victoria publishes one, treat the 2027 date as unknown; the table marks it as not checked by us and links to the official page."]),
            ("easter", "Easter in Victoria: four public holidays", [
                "All four days of the Easter weekend are on the list. In 2027 they are {d:2027-03-26} (Good Friday), {d:2027-03-27}, which the file calls Saturday before Easter Sunday, {d:2027-03-28} (Easter Sunday) and {d:2027-03-29} (Easter Monday).[[ph_vic]] "
                "The Fair Work Act names only Good Friday and Easter Monday itself; the Saturday and the Sunday count because Victoria declares them, which the Act accepts for any day "
                "<q>declared or prescribed by or under a law of a State or Territory to be observed generally within the State or Territory, or a region of the State or Territory, as a public holiday</q>.[[ph_fwa]] "
                "Cafes, shops and venues that trade through Easter are therefore rostering four public holidays, with the award rate for each."]),
            ("employers", "Who is paid for a Victorian public holiday", [
                "An employee is entitled to the day off, and section 116 of the Fair Work Act says what the absence is worth: <q>the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work</q>.[[ph_fwa]] "
                "Base rate means the plain hourly rate. The Act's definition leaves out <q>(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.</q>",
                "Cup Day shows how the ordinary-hours test works, because it is always a Tuesday. A part-timer who works Monday, Tuesday and Wednesday is paid for it every year. One who works Wednesday to Friday never is: "
                "their hours <q>do not include the day of the week on which the public holiday occurs</q>.[[ph_fwa]] The same test applies to Grand Final Friday for anyone whose week ends on a Thursday."
                "",
                "Casuals have no paid absence. The note to section 116 gives <q>a casual employee who is not rostered on for the public holiday</q> as the example of an employee who gets nothing; one who is rostered and works "
                "is paid whatever public holiday rate the award sets for casuals.[[ph_fwa]] An employer can ask staff to work Cup Day or Grand Final Friday if the request is reasonable, and an employee can say no on reasonable grounds; "
                "the factors the Act lists are on the <a href=\"/public-holidays/#refuse\">main public holidays page</a>."]),
            ("payroll", "Payroll notes for Victorian employers", [
                "<ol><li>Load {d:2026-12-28} as well as Christmas Day and Boxing Day. Staff who normally work Saturdays are owed the Saturday too.</li>"
                "<li>For Anzac Day in 2026 and 2027 pay nothing to Monday-to-Friday staff: the holiday is on the weekend and Victoria gives no replacement.</li>"
                "<li>For Cup Day, confirm the council area of each workplace outside Melbourne before the first November pay run.</li>"
                "<li>Leave the 2027 Grand Final Friday out of next year's calendar until the date is published, then add it.</li>"
                "<li>Annual leave or personal leave booked over any of these days is not deducted for the holiday itself.[[ph_fwa]]</li></ol>",
                "For the tax on wages paid in this state see <a href=\"/vic/\">Victorian payroll tax</a>; for leave earned over years of service, <a href=\"/long-service-leave/vic/\">long service leave in Victoria</a>."]),
        ],
    },
    "qld": {
        "titolo": "QLD Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "QLD public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "QLD public holidays 2026 and 2027 worked out from the Holidays Act 1983: Christmas Eve from 6pm, extra days at Christmas, Anzac Day Monday, and holiday pay.",
        "sub": "Queensland dates worked out from the rules in the Holidays Act 1983, including the Christmas Eve part-day from 6pm, and what an employer owes for each.",
        "risposta": ("<p>Under the Holidays Act 1983 Queensland has <strong>{conta:2026} full-day public holidays in 2026 and {conta:2027} in 2027</strong>, plus a part-day on Christmas Eve from 6pm. "
                     "Christmas 2026: {d:2026-12-24} from 6pm to midnight, {d:2026-12-25}, {d:2026-12-26} and an additional {d:2026-12-28}; then {d:2027-01-01}.[[ph_qld]] "
                     "The Queensland Government's own list refused our checking server, so these dates are our calculation from the Act and do not include show holidays or any day the Minister has moved.</p>"),
        "sezioni": [
            ("how", "Where these Queensland dates come from", [
                "The official list at qld.gov.au answered our server with an error on the day we checked, and we do not go around a refusal. The law behind the list is readable, though, and it is precise. "
                "Section 2 of the Holidays Act 1983 says a public holiday is observed on the days in its schedule, and the schedule gives each day as a rule: "
                "<q>A public holiday is to be observed on the first Monday in May.</q> for Labour Day, <q>A public holiday is to be observed on the first Monday in October.</q> for the Sovereign's birthday, and so on.[[ph_qld]] "
                "Our code applies those rules to 2026 and 2027; that is why Labour Day shows as {d:2026-05-04} and {d:2027-05-03}, and the King's Birthday as {d:2026-10-05} and {d:2027-10-04}.",
                "Easter is the exception. The schedule ties the four days to <q>the Friday publicly observed as Good Friday</q> without giving a date. We took the date of Good Friday from the NSW and WA government pages, "
                "which print the same day for both years, and counted the Saturday, Sunday and Monday from it: {d:2027-03-26} to {d:2027-03-29}.[[ph_qld,ph_nsw,ph_wa]]"]),
            ("christmas", "Christmas in Queensland: a part-day, then up to four days", [
                "Queensland starts early. Section 2 adds a part-day: <q>A public holiday is to be observed for the part of the day on 24 December (Christmas Eve) from 6p.m. to midnight.</q>[[ph_qld]] "
                "The Act limits its effect to working out entitlements under industrial laws and instruments, the Fair Work Act among them, so it changes pay and the right to be absent that evening and nothing else.",
                "Then the weekend rules. Christmas Day and Boxing Day are always holidays on 25 and 26 December. On top of that, <q>A public holiday is to be observed on 27 December only if 25 December is a Saturday or Sunday.</q> "
                "and <q>A public holiday is to be observed on 28 December only if 26 December is a Saturday or Sunday.</q>[[ph_qld]] In 2026 that produces {d:2026-12-26} and {d:2026-12-28}, with nothing on the 27th. "
                "In 2027 it produces all four: {d:2027-12-25}, {d:2027-12-26}, {d:2027-12-27} and {d:2027-12-28}."]),
            ("anzac", "Anzac Day and Australia Day: the holiday moves", [
                "For these two the Queensland schedule moves the holiday and does not add one. Anzac Day is observed on <q>(a) 25 April; or (b) if 25 April is a Sunday—the following Monday.</q> "
                "In 2026 the 25th is a Saturday, which the rule does not cover, so the holiday stays on {d:2026-04-25} and weekday staff get nothing. In 2027 the 25th is a Sunday and the public holiday is {d:2027-04-26}; "
                "{n:2027-04-25} is then an ordinary Sunday for pay purposes.[[ph_qld]] Australia Day has the same shape for both weekend days, but {d:2026-01-26} and {d:2027-01-26} are weekdays."]),
            ("show-holidays", "Show holidays and days moved by the Minister: not checked by us", [
                "Two things can change the picture and neither is in the text of the Act. First, <q>The Minister may, by Gazette notice, substitute another day for a public holiday under section 2 .</q> "
                "Second, the Minister can appoint a holiday for a district, and one appointed for an annual agricultural, horticultural or industrial show is a public holiday there; this is how each district gets its show day, "
                "the Brisbane show included.[[ph_qld]] Those dates are published by the Queensland Government, district by district, on the page we could not read. "
                "Before paying a week with a show day in it, open the official list and find the district where the employee is based."]),
            ("employers", "Paying Queensland staff: the evening of 24 December and the Saturday after", [
                "The Fair Work Act covers part-days in the same sentence as whole days: the entitlement to be absent, and the payment for it, apply to a day or a part-day that is <q>a public holiday in the place where the employee is based for work purposes</q>, "
                "and the payment is the base rate for the ordinary hours in that part of the day.[[ph_fwa]] In practice, a retail worker whose ordinary shift on Thursday 24 December 2026 runs from 3pm to 9pm has three ordinary hours "
                "inside the part-day. If the store closes at 6pm, those three hours are paid at the base rate. If the worker stays to 9pm, the hours after 6pm are public holiday hours, at whatever rate the award or agreement sets for a public holiday. "
                "Someone who finishes at 5pm is not touched by it.",
                "Boxing Day 2026 is a Saturday and remains a public holiday, so weekend staff are covered on the day itself, and the Monday is an additional holiday for everyone whose hours include Mondays. "
                "A part-timer rostered Tuesday to Thursday that week is paid for neither, because their hours <q>do not include the day of the week on which the public holiday occurs</q>. "
                "A casual is paid for the shifts worked, at the award's public holiday rate if the shift falls on one, and is not paid for a holiday they were not rostered on.[[ph_fwa]]"]),
            ("payroll", "Payroll notes for Queensland employers", [
                "<ol><li>Split the Christmas Eve timesheet at 6pm for anyone working that evening.</li>"
                "<li>Enter {d:2026-12-28} as a public holiday; do not enter {n:2026-12-27}, which the rule skips this year.</li>"
                "<li>For Anzac Day 2027 move the holiday in the pay calendar to the Monday.</li>"
                "<li>Add the show holiday of each workplace's district from the official list, and check it for days moved by Gazette notice.</li></ol>",
                "For the tax on wages paid in this state see <a href=\"/qld/\">Queensland payroll tax</a>; for leave earned over years of service, "
                "<a href=\"/long-service-leave/qld/\">long service leave in Queensland</a>."]),
        ],
    },
    "wa": {
        "titolo": "WA Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "WA public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "WA public holidays 2026 and 2027 from the WA Government list: Labour Day, WA Day, King's Birthday in September, extra days at Christmas, and holiday pay.",
        "sub": "Western Australia's dates as the WA Government prints them, the days that differ from the eastern states, the changes coming in 2028, and the pay rules.",
        "risposta": ("<p>The WA Government page lists <strong>{conta:2026} public holidays for 2026 and {conta:2027} for 2027</strong>. Christmas 2026 is {d:2026-12-25}, {d:2026-12-26} and an additional {d:2026-12-28}, "
                     "followed by {d:2027-01-01}. Western Australia keeps its own calendar for the rest: Labour Day on {d:2027-03-01}, Western Australia Day on {d:2027-06-07} and the King's Birthday on {d:2027-09-27}, "
                     "and no public holiday on Easter Saturday until 2028.[[ph_wa]]</p>"),
        "sezioni": [
            ("weekend", "Weekend holidays in WA: which ones get a second day", [
                "The page states the provisions in three sentences. <q>When New Year’s Day, Anzac Day, or Christmas Day falls on a Saturday or Sunday the next following Monday is also a public holiday.</q> "
                "<q>When Boxing Day falls on a Saturday the next following Monday is also a public holiday, and when Boxing Day falls on a Sunday or Monday the next following Tuesday is also a public holiday.</q> "
                "And for Australia Day the holiday moves: <q>When 26 January (Australia Day) falls on a Saturday or Sunday, the first Monday following 26 January is the public holiday.</q>[[ph_wa]]",
                "Applied to the two years, Anzac Day doubles both times: {d:2026-04-25} with {d:2026-04-27}, and {d:2027-04-25} with {d:2027-04-26}. Boxing Day 2026 doubles ({d:2026-12-26} and {d:2026-12-28}). "
                "At the end of 2027 both Christmas days double, which gives {d:2027-12-25}, {d:2027-12-26}, {d:2027-12-27} and {d:2027-12-28}. "
                "The word in the provisions is also: the weekend day does not stop being a public holiday when the weekday is added."]),
            ("easter-2028", "No Easter Saturday yet, and what changes in 2028", [
                "The 2026 and 2027 columns of the WA table have Good Friday, Easter Sunday and Easter Monday and no Saturday. In 2027 that means {d:2027-03-26}, {d:2027-03-28} and {d:2027-03-29}; "
                "{n:2027-03-27} is an ordinary Saturday in Western Australia while it is a public holiday in New South Wales, Victoria and Queensland.[[ph_wa]] A business with staff on both sides of the country pays that Saturday differently in each place.",
                "The page also announces a reshuffle. <q>These changes will commence in 2028.</q> From then Labour Day moves to the second Monday in March in most years, Western Australia Day to the second Monday in November, "
                "the King's Birthday to the second Monday in June, a Show Day is added, and <q>Easter Saturday will be a public holiday; and</q> so on down the page's list.[[ph_wa]] Nothing on that list touches 2026 or 2027, "
                "but a pay calendar copied forward from 2027 will be wrong in five places."]),
            ("regional", "King's Birthday on a different date in some regions", [
                "The September date is not universal inside the state. <q>Some regional areas in WA will hold the King's Birthday 2027 public holiday on an alternative date to coincide with a significant date or event for that area.</q> "
                "The page adds <q>The dates for 2027 will be published when known.</q> and spells out the consequence: <q>In these regional areas, the alternative public holiday is observed instead of the public holiday observed in the rest of WA.</q>[[ph_wa]] "
                "So for a regional workplace {d:2027-09-27} may be a normal Monday, with the holiday on a local date that was not yet published when we read the page. "
                "The Fair Work Act follows the place where the employee is based, so it is the workplace's region that counts, not the head office in Perth."]),
            ("two-systems", "State system or national system: check before you apply the rules below", [
                "In Western Australia a private business may be outside the Fair Work Act. The government page says <q>Two systems of employment law operate for the private sector in Western Australia, "
                "the state industrial relations system and the national fair work system.</q> and that public holiday pay depends on <q>which system covers a particular employee, the employee’s award or agreement coverage, "
                "and whether they are full time, part time or casual.</q>[[ph_wa]] The employer notes on this page describe the national system only. For a business in the state system the WA Government has a separate page on public holiday pay, "
                "linked from the official list, which we have not checked."]),
            ("employers", "National system employers in WA: who is paid", [
                "Under section 116 of the Fair Work Act an employee who is absent on a public holiday is paid <q>at the employee’s base rate of pay for the employee’s ordinary hours of work</q> on that day.[[ph_fwa]] "
                "Labour Day 2027 is a clean example. On {d:2027-03-01} a full-timer is paid a normal Monday. A part-timer whose days are Tuesday and Thursday is paid nothing extra and does not get another day in exchange, "
                "unless the award or agreement says so. A casual who is not rostered that Monday is not paid; a casual who works it is paid the award's public holiday rate for casuals.",
                "Fly-in fly-out and other continuous rosters raise the request to work. An employer may ask an employee to work a public holiday if the request is reasonable, and one of the factors the Act lists is "
                "<q>(c) whether the employee could reasonably expect that the employer might request work on the public holiday;</q> another is whether the pay already reflects it.[[ph_fwa]] "
                "A roster that has always run through Christmas weighs towards a reasonable request; it does not remove the employee's right to refuse on reasonable grounds of their own."]),
            ("payroll", "Payroll notes for WA employers", [
                "<ol><li>Confirm which system covers the business before applying Fair Work rules.</li>"
                "<li>Enter the WA-only days for 2027: 1 March, 7 June and 27 September, and for regional sites replace the September date once the local one is published.</li>"
                "<li>Do not load Easter Saturday for WA staff in 2026 or 2027.</li>"
                "<li>Load both the weekend day and the weekday where a holiday doubles; weekend staff are owed the first, weekday staff the second.</li></ol>",
                "For the tax on wages paid in this state see <a href=\"/wa/\">WA payroll tax</a>. For leave that builds up over years of service see <a href=\"/long-service-leave/wa/\">long service leave in WA</a>, "
                "where the Act lengthens a period of leave by a day for each public holiday that falls inside it.[[lsl_wa]]"]),
        ],
    },
    "tas": {
        "titolo": "Tasmania Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "Tasmania public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "Tasmania public holidays 2026 and 2027 worked out from the Statutory Holidays Act 2000: statewide days, regional show days, Boxing Day on Monday 28 December.",
        "sub": "Tasmanian dates worked out from the rules in the Statutory Holidays Act 2000, the regional holidays area by area, and what an employer owes for each.",
        "risposta": ("<p>Under the Statutory Holidays Act 2000 Tasmania has <strong>{conta:2026} statewide public holidays in 2026 and {conta:2027} in 2027</strong>, plus regional days for shows, the Hobart regatta and Recreation Day. "
                     "For Christmas 2026 the holidays are {d:2026-12-25} and {d:2026-12-28}: the Act moves Boxing Day to the Monday, so {n:2026-12-26} is not a public holiday. New Year's Day is {d:2027-01-01}.[[ph_tas]] "
                     "WorkSafe Tasmania's own list refused our checking server; these dates are our calculation from the Act.</p>"),
        "sezioni": [
            ("how", "Where these Tasmanian dates come from", [
                "The government list of Tasmanian holidays answered our server with a refusal, and we do not go around one. The Act itself is open on the Tasmanian legislation site and reads like a calendar. "
                "Section 4 opens <q>The following are statutory holidays to be observed as public holidays generally:</q> and then gives each day as a rule, for example "
                "<q>(c) the second Monday in March, known as Eight Hours Day or Labour Day;</q> and <q>(h) the second Monday in June, for the anniversary of the birthday of the Sovereign</q>.[[ph_tas]] "
                "Our code turns the rules into dates: Eight Hours Day on {d:2026-03-09} and {d:2027-03-08}, the King's Birthday on {d:2026-06-08} and {d:2027-06-14}.",
                "Good Friday and Easter Monday are named without a date, so we use the date of Good Friday printed by the NSW and WA governments and count from it.[[ph_nsw,ph_wa]] "
                "The Minister can change the regional schedule by public notice; a change made that way would show in the official list before it reaches the consolidated text we read."]),
            ("christmas", "Boxing Day moves, Christmas Day doubles", [
                "Tasmania treats the two days differently, and the difference decides this year's pay. Boxing Day is a holiday on <q>(j) Boxing Day (26 December), unless that day falls on a Saturday or Sunday, in which case – "
                "(i) the Monday following Boxing Day, if that day falls on a Saturday; or (ii) the Tuesday following Boxing Day, if that day falls on a Sunday.</q>[[ph_tas]] "
                "The word is unless. In 2026 the holiday is {d:2026-12-28} and {n:2026-12-26} is an ordinary Saturday under this Act. In 2027 it is {d:2027-12-28}, and {n:2027-12-26} is an ordinary Sunday.",
                "Christmas Day never moves. It is a holiday on 25 December, and the Act adds a weekday: <q>if Christmas Day falls on a Saturday, the Monday following Christmas Day</q>. "
                "So at the end of 2027 Tasmania has {d:2027-12-25}, {d:2027-12-27} and {d:2027-12-28}, three days where New South Wales and Victoria list four.[[ph_tas]] "
                "New Year's Day and Australia Day also move to the Monday when they land on a weekend, which neither does in 2026 or 2027. Anzac Day stays on 25 April with no weekday in exchange: {d:2026-04-25} and {d:2027-04-25}."]),
            ("easter", "Easter: Sunday is new, Saturday is not on the list, Tuesday is for some", [
                "The general list in section 4 has Good Friday, Easter Sunday and Easter Monday. Easter Sunday is a recent addition: the text we read shows it inserted by an amendment applied from 9 October 2026, "
                "so the first one is {d:2027-03-28}, and Easter Sunday 2026 does not appear in our 2026 table.[[ph_tas]] The Saturday between is not in the section, so {n:2027-03-27} is a normal trading and working day under this Act.",
                "Easter Tuesday is in the Act, but not as a general public holiday. Section 6 gives <q>(a) a holiday on Easter Tuesday;</q> without loss of pay to a class of people defined by another Act, "
                "which we have not read. A private employer should not assume it applies to their staff."]),
            ("regional", "Regional holidays: shows, the regatta and Recreation Day", [
                "Section 5 makes the days in Schedule 1 public holidays <q>for the full day in respect of the occasions specified in column 2 of that Part for the areas of the State specified in column 3 of that Part</q>.[[ph_tas]] "
                "They are real public holidays, but only where the schedule says. The south has the Royal Hobart Regatta on {d:2027-02-08} and the Royal Hobart Show on {d:2027-10-21}; the north has the Royal Launceston Show on {d:2027-10-07}; "
                "the areas that do not observe the regatta take Recreation Day on {d:2027-11-01} in its place. Burnie, Devonport, Flinders Island, King Island and Circular Head each have their own day, listed in the tables with the area as the Act words it.",
                "One rule needed interpreting. The Devonport Show is the <q>Friday nearest last day in November, but not later than first day in December</q>; we read that as the Friday closest to 30 November among those up to 1 December, "
                "which gives {d:2026-11-27} and {d:2027-11-26}. For a workplace near the edge of an area, the municipal boundary decides, and the council or WorkSafe Tasmania can confirm it."]),
            ("employers", "Paying Tasmanian staff when the holiday is not where the calendar puts it", [
                "The Fair Work Act pays an absent employee <q>at the employee’s base rate of pay for the employee’s ordinary hours of work</q> on the public holiday, and gives nothing where the employee has no ordinary hours that day.[[ph_fwa]] "
                "Combine that with Tasmania's moved Boxing Day and the result surprises people. A Saturday-only retail assistant gets no public holiday on {n:2026-12-26}: the holiday is the Monday, a day they do not work. "
                "A Monday-to-Friday clerk gets Friday 25 and Monday 28 December paid. If the shop opens on the Saturday, the hours are Saturday hours under the award, not public holiday hours, unless the award or agreement itself names 26 December.",
                "That last point is worth checking before the roster goes out, because an award or agreement may deal with the day in its own terms. The Fair Work Act lets one provide for substituting a day by agreement, "
                "and section 6A of the Tasmanian Act says it does not affect existing entitlements under awards and agreements, as far as that is consistent with the Fair Work Act.[[ph_fwa,ph_tas]] "
                "For regional days the place of work decides: an employee based in Launceston has the Launceston Show day, a colleague based in Hobart does not, even on the same payroll."]),
            ("payroll", "Payroll notes for Tasmanian employers", [
                "<ol><li>For Christmas 2026 enter Friday 25 and Monday 28 December only.</li>"
                "<li>Give every workplace its area, then attach the regional days of that area; Recreation Day and the regatta never apply to the same site.</li>"
                "<li>From 2027 add Easter Sunday for staff whose ordinary hours include Sundays.</li>"
                "<li>Read the award's definition of public holiday against these dates before paying {n:2026-12-26}.</li></ol>",
                "For the tax on wages paid in this state see <a href=\"/tas/\">Tasmanian payroll tax</a>. On <a href=\"/long-service-leave/tas/\">long service leave in Tasmania</a> the leave does not swallow the holiday: "
                "the long service leave Act says the leave is not inclusive of a public holiday.[[lsl_tas]]"]),
        ],
    },
    "act": {
        "titolo": "ACT Public Holidays 2026 and 2027: Dates and Pay Rules",
        "h1": "ACT public holidays 2026 and 2027, with the pay rules for employers",
        "descrizione": "ACT public holidays 2026 and 2027 from the ACT Government open data file: Canberra Day, Reconciliation Day, Christmas observed days, and public holiday pay.",
        "sub": "Dates from the ACT Government's open data file, the rows we could not use and why, and what an employer in Canberra owes for the day.",
        "risposta": ("<p>The ACT Government data file gives {d:2026-12-25} and {d:2026-12-26} as the Christmas 2026 public holidays and {d:2027-01-01} as New Year's Day. "
                     "It lists no weekday in place of the Saturday, and the ACT Government page that would settle it refused our checking server, so <strong>whether {x:2026-12-28} is a public holiday in the ACT is not checked by us</strong>. "
                     "For 2027 the file gives {conta:2027} public holidays that we could date, including Canberra Day on {d:2027-03-08} and Reconciliation Day on {d:2027-05-31}.[[ph_act]]</p>"),
        "sezioni": [
            ("file", "What the ACT data file contains, and three rows we left out", [
                "The page of ACT public holidays at act.gov.au sits behind a check that turns our server away. The territory also publishes the dates as open data: a file of public holidays and school term dates on data.act.gov.au, "
                "kept by the Education directorate, where each row has a date, a name and a description and links back to the act.gov.au page. That file is what we read.[[ph_act]]",
                "Before printing a row we test it against its own description, and three rows for 2026 failed. Reconciliation Day is described with the words <q>As 27 May (Reconciliation Day) does not fall on a Monday in 2026, "
                "the public holiday is observed on the following Monday.</q> but carries a date that is a Tuesday. The King's Birthday, <q>Celebrated on second Monday in June except in Western Australia and Queensland.</q>, and Labour Day have the same one-day slip. "
                "The matching rows for 2027 are consistent: {d:2027-05-31}, {d:2027-06-14} and {d:2027-10-04} are all Mondays. We print the 2027 dates and mark the three 2026 rows as not checked; all three dates have passed, so they matter only for correcting past pay."]),
            ("christmas", "Christmas in the ACT: the Saturday question", [
                "For 2027 the file is explicit. Against Christmas Day it says the public holiday is observed on the following Monday, 27 December, and against Boxing Day on the following Tuesday, 28 December, so we show {d:2027-12-27} and {d:2027-12-28} as public holidays. "
                "It still lists {d:2027-12-25} and {d:2027-12-26} under their own names and does not say whether an employee who works that Saturday or Sunday is working a public holiday.[[ph_act]]",
                "For 2026 the file says less. Christmas Day is {d:2026-12-25}, a Friday, which is simple. Boxing Day is {d:2026-12-26}, a Saturday, with the description that it is the day after Christmas and nothing about a weekday. "
                "New South Wales, Victoria, Queensland and Western Australia all add {x:2026-12-28}; the ACT file neither adds it nor rules it out. An employer in Canberra should open the ACT Government page before that week is paid. "
                "The same gap exists for Anzac Day 2026, a Saturday, and for 2027 the file lists Anzac Day on {d:2027-04-26}, the Monday, without saying what {n:2027-04-25} is."]),
            ("own-days", "Canberra Day and Reconciliation Day", [
                "Two holidays belong to the territory alone. Canberra Day is <q>Held on the second Monday of March each year in Canberra</q>, which is {d:2026-03-09} and {d:2027-03-08}. "
                "Reconciliation Day <q>Takes place on the first Monday on or after 27 May each year the anniversary of the 1967 referendum</q>: {d:2027-05-31}.[[ph_act]] "
                "Queanbeyan is across the border and keeps the New South Wales calendar, so a business with staff based on both sides has one group off on Canberra Day and the other at work. "
                "The Fair Work Act settles which group an employee is in by <q>the place where the employee is based for work purposes</q>, not by where they live.[[ph_fwa]]",
                "Easter is listed in full, {d:2027-03-26} to {d:2027-03-29}, with the Saturday and the Sunday both in the file, and Labour Day falls in October, on {d:2027-10-04}."]),
            ("employers", "Who is paid for an ACT public holiday", [
                "The rule for absence is section 116 of the Fair Work Act: <q>the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work</q> on the day.[[ph_fwa]] "
                "On Canberra Day 2027, a Monday, a full-timer is paid as usual and a part-timer who works Mondays is paid for their Monday hours. A part-timer whose week is Wednesday to Friday is paid nothing for it. "
                "The note to the section says an employee with no ordinary hours on the day has no entitlement, and gives the casual not rostered on and the part-timer whose days miss the holiday as its two examples.",
                "If the business opens, the employer may ask staff to work provided the request is reasonable, and the employee <q>may refuse the request if: (a) the request is not reasonable; or (b) the refusal is reasonable.</q>[[ph_fwa]] "
                "What they are paid for working is in the award or agreement. Where the status of a day is unclear, as with {x:2026-12-28}, confirm the date with the ACT Government first and set the rate second."
                ""]),
            ("payroll", "Payroll notes for ACT employers", [
                "<ol><li>Enter Friday 25 and Saturday 26 December 2026, then confirm the Monday after on the official page before the pay run that covers it.</li>"
                "<li>Add Canberra Day and Reconciliation Day for staff based in the ACT only; staff based in New South Wales follow the NSW list.</li>"
                "<li>For Christmas 2027 load Monday 27 and Tuesday 28 December, and check the status of the Saturday and Sunday for weekend staff.</li>"
                "<li>Keep a note of where each employee is based: it is the fact that decides which calendar applies.</li></ol>",
                "For the tax on wages paid in the territory see <a href=\"/act/\">ACT payroll tax</a>. The <a href=\"/public-holidays/nsw/\">NSW public holidays</a> page has the dates for staff based across the border."]),
        ],
    },
    "sa": {
        "titolo": "SA Public Holidays 2026 and 2027: Official Links, Pay Rules",
        "h1": "SA public holidays 2026 and 2027: where to find the dates, and the pay rules",
        "descrizione": "SA public holidays 2026 and 2027: the South Australian sources refused our checks, so this page links the official list and sets out the federal pay rules.",
        "sub": "We could not read South Australia's official list, so this page prints no SA dates. It links the official source and sets out the federal rules that apply whatever the dates are.",
        "risposta": ("<p><strong>South Australian dates: not checked by us.</strong> SafeWork SA publishes the state's public holidays, and its site, like sa.gov.au and the South Australian legislation site, "
                     "answered our checking server with a refusal on the day we tried. We do not go around a refusal and we do not copy dates from other websites, so there is no South Australian table here.[[ph_sa]] "
                     "What does not depend on the state list is the pay rule, which comes from the Fair Work Act and is set out below.[[ph_fwa]]</p>"),
        "sezioni": [
            ("federal-days", "The days the Fair Work Act names for every state", [
                "Eight public holidays are fixed by federal law and do not wait for a state to declare them. Section 115 lists <q>(i) 1 January (New Year’s Day); (ii) 26 January (Australia Day); (iii) Good Friday; (iv) Easter Monday; "
                "(v) 25 April (Anzac Day); (vi) the holiday for the birthday of the Sovereign (on the day on which it is celebrated in a State or Territory or a region of a State or Territory); "
                "(vii) 25 December (Christmas Day); (viii) 26 December (Boxing Day)</q>.[[ph_fwa]] These apply to national system employees based in South Australia as they do anywhere else.",
                "Everything beyond that list is the state's business: extra days, days added because a holiday falls on a weekend, days moved to a Monday, and part-days. The Act takes them in by reference, counting any day or part-day "
                "<q>declared or prescribed by or under a law of a State or Territory to be observed generally within the State or Territory, or a region of the State or Territory, as a public holiday</q>, "
                "and where state law substitutes one day for another, the substituted day is the holiday.[[ph_fwa]] That is exactly the part we could not read for South Australia, and it is the part that changes from year to year."]),
            ("check", "What to look for on the official South Australian list", [
                "Three questions decide an Adelaide pay run around Christmas, and the SafeWork SA page is where each is answered. Is a weekday added or substituted when Christmas Day, Boxing Day or New Year's Day falls on a weekend, "
                "as it does for Boxing Day 2026 and for both days in 2027? Does the state declare a part-day holiday on the evening before Christmas or New Year, and from what hour? And which Monday carries the Sovereign's birthday and the state's own days in the year you are paying?",
                "Part-days deserve the most care because they split a shift. Queensland, whose Act we could read, has one on Christmas Eve from 6pm;[[ph_qld]] we cannot tell you from an official source whether South Australia's hours match, "
                "so read them on the state list and do not carry another state's hours across the border."]),
            ("employers", "Paying South Australian staff: the rules that hold whatever the dates", [
                "Once the dates are confirmed, the entitlement is the same as in every state. An employee <q>is entitled to be absent from his or her employment</q> on the holiday, or on the part of the day that is one, "
                "and for that absence <q>the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work</q>.[[ph_fwa]] "
                "A full-timer on a Monday-to-Friday week is paid for a Monday holiday; a part-timer whose days are Wednesday and Thursday is not; a casual is paid only for shifts worked.",
                "For a part-day, count the ordinary hours that fall inside it. A hospitality worker rostered from 4pm to 10pm on an evening where the holiday starts partway through the shift has some ordinary hours before the start and some after. "
                "Absent after the start: base rate for those later hours. At work after the start: the award's public holiday rate for them. The hours before the start are ordinary in both cases.",
                "Penalty rates for working a public holiday are set by the modern award or enterprise agreement that covers the job. This site does not list them, for South Australia or anywhere, because they differ by award, "
                "by classification and between permanent and casual employees."]),
            ("payroll", "Payroll notes for South Australian employers", [
                "<ol><li>Take the 2026 and 2027 dates from the SafeWork SA list, including any part-day hours, and enter them by hand.</li>"
                "<li>Check the list again shortly before each holiday period: a state can add or substitute a day by notice.</li>"
                "<li>Match each holiday to each employee's ordinary hours for that weekday, and for a part-day to the hours inside it.</li>"
                "<li>Apply the award or agreement rate to hours worked, and keep the timesheets that show start and finish times on a part-day.</li></ol>",
                "For the tax on wages paid in this state see <a href=\"/sa/\">South Australian payroll tax</a>. Dates for the states we could read are on the <a href=\"/public-holidays/\">public holidays by state</a> page."]),
        ],
    },
    "nt": {
        "titolo": "NT Public Holidays 2026 and 2027: Official Links, Pay Rules",
        "h1": "NT public holidays 2026 and 2027: where to find the dates, and the pay rules",
        "descrizione": "NT public holidays 2026 and 2027: the Northern Territory sources refused our checks, so this page links the official list and explains public holiday pay.",
        "sub": "We could not read the Northern Territory's official list, so this page prints no NT dates. It links the official source and explains what an employer owes once the dates are known.",
        "risposta": ("<p><strong>Northern Territory dates: not checked by us.</strong> The Territory Government's public holidays page answered our checking server with a refusal, and the Territory legislation site showed a maintenance notice "
                     "in place of the Public Holidays Act. We print no Northern Territory date, because none of them reached us from an official source.[[ph_nt]] "
                     "The pay rules below come from the Fair Work Act, which we did read, and they apply in Darwin and Alice Springs as elsewhere.[[ph_fwa]]</p>"),
        "sezioni": [
            ("why", "Why there is no Northern Territory table", [
                "Every date on this site is tied to an official page or file that our server fetched, with the day it was fetched. For six jurisdictions that worked, in three different ways: a government web page, a government data file, or the text of the holidays Act. "
                "For the Territory none of the three was available on the day. Filling the gap from unofficial calendars would produce a table that looks the same as the others and is not, so the row stays empty and the link goes to the Territory's own page.",
                "Any days the Territory declares beyond the national ones, and any regional days that apply to one town only, are the entries an employer most needs and the ones a general calendar is most likely to miss, "
                "which is one more reason to read them at the source."]),
            ("federal-days", "What federal law fixes, and what the Territory decides", [
                "The Fair Work Act counts as a public holiday any day <q>declared or prescribed by or under a law of a State or Territory to be observed generally within the State or Territory, or a region of the State or Territory, as a public holiday</q>.[[ph_fwa]] "
                "The words about a region matter in the Territory: a show day declared for one town is a public holiday for employees based in that town and an ordinary day for the rest. "
                "The Act also names eight days itself, among them Good Friday, Easter Monday, Christmas Day and Boxing Day, so those are public holidays for national system employees in the Territory whatever else the local list holds.",
                "Where Territory law substitutes a day, for instance a Monday for a holiday that falls on a weekend, the Act follows it: the substituted day <q>is the public holiday</q>.[[ph_fwa]] "
                "Whether the Territory substitutes or adds, and for which days, is on the page we could not open."]),
            ("employers", "Paying Territory staff for a public holiday", [
                "The entitlement has two halves. The employee may be absent, and the absence is paid <q>at the employee’s base rate of pay for the employee’s ordinary hours of work</q> on that day.[[ph_fwa]] "
                "Base rate leaves out loadings, allowances and penalty rates, so a remote-area allowance or a shift loading that is normally paid on top of the hourly rate is not part of this payment unless the award or agreement says it is.",
                "An employer can ask for work on the day if the request is reasonable. Among the things the Act says must be weighed are <q>(a) the nature of the employer’s workplace or enterprise (including its operational requirements), "
                "and the nature of the work performed by the employee;</q> and <q>(f) the amount of notice in advance of the public holiday given by the employer when making the request</q>.[[ph_fwa]] "
                "A roadhouse or a tourism operator in peak season has operational reasons that an office does not, but late notice counts against any employer.",
                "A part-time employee whose days do not include the weekday of the holiday is paid nothing for it, and a casual is paid for shifts worked and not for holidays they were not rostered on. "
                "The rate for hours worked on the holiday is in the modern award or enterprise agreement, not in the Act and not on this site."]),
            ("payroll", "Payroll notes for Northern Territory employers", [
                "<ol><li>Copy the dates for 2026 and 2027 from the Territory Government list, noting any that apply to one town or region only.</li>"
                "<li>Record the town where each employee is based, so that a regional show day reaches the right people.</li>"
                "<li>If the list shows a part-day holiday, record its start time and split timesheets at that hour.</li>"
                "<li>Pay absences at the base rate for ordinary hours and worked hours at the award or agreement rate.</li></ol>",
                "For the tax on wages paid in the Territory see <a href=\"/nt/\">Northern Territory payroll tax</a>. The <a href=\"/public-holidays/\">public holidays by state</a> page compares the jurisdictions we could read."]),
        ],
    },
}

INDICE = {
    "titolo": "Public Holidays Australia 2026-27: Dates and Public Holiday Pay",
    "h1": "Public holidays by state for 2026 and 2027, and how public holiday pay works",
    "descrizione": "Public holidays by state for Christmas 2026, Australia Day and Easter 2027, each from an official source, and how public holiday pay works for employers.",
    "sub": "One table for Christmas 2026 to Easter 2027 across the states and territories, each date traced to an official source, then the pay rules an employer has to apply.",
    "risposta": ("<p>Christmas Day 2026 is {d:nsw:2026-12-25} in every jurisdiction we could read. Boxing Day is where they split: New South Wales, Victoria, Queensland and Western Australia keep "
                 "{d:nsw:2026-12-26} as a public holiday and add {d:nsw:2026-12-28}; Tasmania moves the holiday to the Monday; the ACT file lists the Saturday and is silent on the Monday. "
                 "New Year's Day is {d:nsw:2027-01-01}, Australia Day {d:nsw:2027-01-26}, and Easter 2027 runs from {d:nsw:2027-03-26} (Good Friday) to {d:nsw:2027-03-29} (Easter Monday).[[ph_nsw,ph_vic,ph_qld,ph_wa,ph_tas,ph_act]] "
                 "South Australia and the Northern Territory are not checked by us: their official pages refused our server.[[ph_sa,ph_nt]]</p>"),
    "sezioni": [
        ("how", "How to read the table, and where each column comes from", [
            "Each state column has its own kind of source, named with the date we read it in the list of states below the table. New South Wales and Western Australia publish a dated table on a government page. "
            "Victoria and the ACT publish the dates as a government data file. For Queensland and Tasmania the government list refused our server, so the dates are worked out by our code from the rules in each state's holidays Act, "
            "which we could read.[[ph_nsw,ph_wa,ph_vic,ph_act,ph_qld,ph_tas]] A dash means the source we read lists no public holiday that day. Not checked means we have no official source for the answer, and the state page links to the official list."]),
        ("substitute", "Additional day or substitute day: the difference shows up in pay", [
            "When a holiday lands on a weekend the states do one of two things, and the wording is the clue. An additional day keeps the weekend holiday and adds a weekday: Western Australia's page says the following Monday is "
            "<q>also a public holiday</q> when Christmas Day falls on a weekend.[[ph_wa]] A substitute day moves the holiday: Tasmania's Act makes Boxing Day a holiday on 26 December <q>unless that day falls on a Saturday or Sunday</q>, "
            "in which case it is the Monday or Tuesday.[[ph_tas]]",
            "The payroll effect is direct. Where the day is additional, weekend staff are on a public holiday on the Saturday and weekday staff on the Monday, and someone who works both has two. "
            "Where the day is substituted, the Saturday is an ordinary Saturday and only the Monday counts. The Fair Work Act follows whichever the state chose: under section 115(2), if state law substitutes a day, the substituted day is the public holiday.[[ph_fwa]] Boxing Day 2026 is the live example, with {d:nsw:2026-12-26} and {d:nsw:2026-12-28} both public holidays in Sydney and only {d:tas:2026-12-28} in Hobart."]),
        ("entitlement", "Who is entitled to a public holiday, and what they are paid", [
            "The rule sits in the National Employment Standards, sections 114 to 116 of the Fair Work Act 2009, and it has two parts. First the day off: an employee <q>is entitled to be absent from his or her employment</q> on a day, or part of a day, that is <q>a public holiday in the place where the employee is based for work purposes</q>. "
            "Then the pay for it: <q>the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work</q> on that day or part-day.[[ph_fwa]]",
            "Three phrases in those sentences do the work. <em>Where the employee is based</em>: an employee based in Brisbane has Queensland's holidays even if payroll is run from Sydney, which is why a multi-state employer needs one holiday calendar per work location. "
            "<em>Ordinary hours</em>: the payment exists only for hours the employee would have worked that day. <em>Base rate</em>: the Act defines it as the rate for ordinary hours <q>but not including any of the following:</q> incentive payments and bonuses, then "
            "<q>(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.</q>[[ph_fwa]]"]),
        ("part-time-casual", "Part-time employees and casuals", [
            "The Act answers the two most common questions in a note to section 116. <q>If the employee does not have ordinary hours of work on the public holiday, the employee is not entitled to payment under this section.</q> "
            "Its examples are the casual not rostered on for the holiday, and the part-timer whose hours do not include the weekday on which the holiday falls.[[ph_fwa]]",
            "So a part-time employee who always works Monday and Tuesday is paid for Easter Monday every year and never for Good Friday. Nothing in the Act gives them another day in exchange for a holiday that falls on a day off; "
            "if such a right exists it is in the award or agreement. A casual has no paid absence at all: a casual who works the holiday is paid the public holiday rate their award sets for casuals, and one who does not work it is paid nothing for the day."]),
        ("refuse", "Working on a public holiday: when an employer can ask and an employee can refuse", [
            "The right to the day off is not absolute. <q>However, an employer may request an employee to work on a public holiday if the request is reasonable.</q> The employee, in turn, "
            "<q>may refuse the request if: (a) the request is not reasonable; or (b) the refusal is reasonable.</q>[[ph_fwa]] The section frames it as a request that can be refused, not as a direction.",
            "What counts as reasonable is weighed from a list in section 114(4). It includes <q>(a) the nature of the employer’s workplace or enterprise (including its operational requirements), and the nature of the work performed by the employee;</q> "
            "<q>(b) the employee’s personal circumstances, including family responsibilities;</q> <q>(c) whether the employee could reasonably expect that the employer might request work on the public holiday;</q> "
            "<q>(d) whether the employee is entitled to receive overtime payments, penalty rates or other compensation for, or a level of remuneration that reflects an expectation of, work on the public holiday;</q> and "
            "<q>(f) the amount of notice in advance of the public holiday given by the employer when making the request</q>.[[ph_fwa]] A hospital or a hotel will usually clear the first test; an employee with no childcare on a day when everything is closed may clear the second."]),
        ("pay-rates", "Public holiday pay rates: why this page has no percentages", [
            "The Fair Work Act sets the payment for not working. It does not set a rate for working. Penalty rates are among the terms a modern award may contain, and the Act's list of cases includes <q>(ii) employees working on weekends or public holidays</q>.[[ph_fwa]] The figure people remember from one industry is that industry's award. Another award has a different figure, a different rule for casuals, "
            "and sometimes a choice between extra pay and time off later.",
            "For that reason we print no rate. The place to find one is the pay guide of the award that covers the employee, for their classification and employment type, or the enterprise agreement if there is one. "
            "For an employee covered by neither, the Act itself sets no penalty rate for the day, though the contract may, and the entitlement to be absent on the base rate still applies. "
            "Western Australia adds a wrinkle: some private employers there are in the state system and not under the Fair Work Act at all, as the <a href=\"/public-holidays/wa/#two-systems\">WA page</a> explains."]),
        ("payroll", "What to set up in payroll before a holiday period", [
            "<ol><li>One holiday calendar for each place where employees are based, taken from that state's official list, with additional and substitute days entered as the state defines them.</li>"
            "<li>Each employee's ordinary hours by weekday, so that absence pay goes only to those who would have worked.</li>"
            "<li>Part-day holidays as a start time, not a date, so a shift can be split at that hour.</li>"
            "<li>Leave: a public holiday inside a period of annual leave or personal leave is not leave. On that day <q>the employee is taken not to be on paid annual leave on that public holiday</q>, and the balance is not reduced.[[ph_fwa]]</li>"
            "<li>The award or agreement rate for hours worked, by employment type, and a record of who was asked to work and who agreed.</li></ol>",
            "Related pages on this site: <a href=\"/\">payroll tax by state</a> for the tax on the wages themselves, <a href=\"/payday-super/\">Payday Super</a> for when super is due, and "
            "<a href=\"/long-service-leave/\">long service leave by state</a>, since the long service leave rules of New South Wales and Western Australia lengthen the leave for a public holiday that falls inside it.[[lsl_nsw,lsl_wa]]"]),
    ],
}

# Risposta breve per la riga di ogni Stato nella tabella degli Stati dell'indice (solo Stati letti): cosa lo distingue.
DISTINTIVO = {
    "nsw": "Additional day for Anzac Day; Bank Holiday in August is not a public holiday",
    "vic": "Melbourne Cup Day and Grand Final Friday; no replacement for Anzac Day",
    "qld": "Christmas Eve from 6pm; Labour Day in May; show holidays by district not checked",
    "wa": "No Easter Saturday until 2028; King's Birthday in September",
    "tas": "Boxing Day moves to the Monday; regional show days",
    "act": "Canberra Day and Reconciliation Day; three 2026 rows left out",
}
