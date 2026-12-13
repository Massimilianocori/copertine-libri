"""Controlla lo stato ufficiale di EES ed ETIAS e scrive dati/ees_etias.json.

Uso (dalla radice del repository):
    python3 -I beforeyoufly/raccolta/eesetias.py

Fonti (tutte ufficiali):
  - Commissione europea, DG Migration and Home Affairs: pagina Smart Borders, pagina EES, notizia del 30/3/2026.
  - GOV.UK (FCDO), travel advice Spain, sezione "New Schengen entry requirements" (Content API, OGL v3).
  - travel-europe.europa.eu (sito ufficiale EES/ETIAS): le pagine rispondono 200 ma vuote (il testo lo carica JavaScript). Dal 13/12/2026 si legge
    il testo dal servizio pubblico dei contenuti dello stesso sito (/.rest/delivery/pages/v1/..., JSON: è quello che la pagina stessa carica),
    sempre con il client semplice: nessun browser, nessuna verifica TLS disattivata. Da lì: tariffa, durata, chi deve averla, chi no, periodi
    transitorio e di tolleranza, notizie datate sul calendario, elenco dei 30 Paesi (/.rest/delivery/countries/v1).
  Se una pagina non si apre (errore, 429, 403) NON si aggira il blocco: restano le frasi dell'ultima lettura buona, con la loro data ("letta_il").

Il sito pubblica SOLO le frasi elencate in FRASI_UE che risultano presenti, parola per parola, nella pagina scaricata.
Se una frase sparisce (per esempio "ETIAS is currently not in operation"), lo script lo segnala ed esce con 1:
è il segnale che lo stato è cambiato e la pagina va riscritta a mano.
"""
import json
import re
import sys
import time
import urllib.request
from datetime import date
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "dati"
UA = "Python-urllib/3 (client semplice, nessun browser)"

PAGINE_UE = {
    "smart_borders": ("https://home-affairs.ec.europa.eu/policies/schengen/smart-borders_en", "European Commission – Smart Borders"),
    "ees": ("https://home-affairs.ec.europa.eu/policies/schengen/smart-borders/entry-exit-system_en", "European Commission – Entry/Exit System (EES)"),
    "notizia": ("https://home-affairs.ec.europa.eu/news/entryexit-system-will-become-fully-operational-10-april-2026-2026-03-30_en",
                "European Commission news, 30 March 2026 – The Entry/Exit System will become fully operational on 10 April 2026"),
}
# (chiave pagina, argomento, frase esatta da cercare)
FRASI_UE = [
    ("smart_borders", "etias", "ETIAS is currently not in operation and no applications for travel authorisations are collected at this point."),
    ("smart_borders", "etias", "The European Union will inform about the specific date for the start of ETIAS several months prior to its launch."),
    ("smart_borders", "ees", "EES became fully operational on 10 April 2026."),
    ("ees", "ees", "The EES is an automated IT system for registering non-EU nationals travelling for a short stay, each time they cross the external borders of 29 European countries using the system."),
    ("ees", "ees", "The system registers the person's name, travel document data, biometric data (fingerprints and captured facial images) and the date and place of entry and exit, in full respect of fundamental rights and data protection."),
    ("ees", "ees", "As of 10 April 2026, the EES replaces the stamping of passports allowing the automatic detection of overstayers (travellers who have exceeded the maximum duration of their authorised stay)."),
    ("ees", "ees", "On 30 July 2025, the Commission set 12 October 2025 as the launch date for the progressive start of operations of the Entry/Exit System (EES). The system became fully operational on 10 April 2026."),
    ("notizia", "ees", "The EU’s new Entry/Exit System (EES) started operations on 12 October 2025 with a progressive roll-out in 29 European countries."),
]
# Sito ufficiale travel-europe.europa.eu: chiave -> (pagina pubblica, percorso nel servizio dei contenuti, titolo, è una notizia datata)
TE = "https://travel-europe.europa.eu"
TE_API = TE + "/.rest/delivery/pages/v1/etias/ltr"
NEWS = "/about-etias/news-corner"
PAGINE_TE = {
    "te_etias": ("", "Official ETIAS website (EU) – home page", False),
    "te_what": ("/about-etias/what-is-etias", "Official ETIAS website (EU) – What is ETIAS", False),
    "te_who": ("/about-etias/who-should-apply", "Official ETIAS website (EU) – Who should apply", False),
    "te_apply": ("/how-to-apply/what-you-need-to-apply", "Official ETIAS website (EU) – What you need to apply", False),
    "te_faq": ("/faq", "Official ETIAS website (EU) – Frequently asked questions", False),
    "te_revised": (NEWS + "/revised-timeline-ees-and-etias", "Official ETIAS website (EU) – news: Revised timeline for the EES and ETIAS", True),
    "te_uk": (NEWS + "/UK-nationals-and-ETIAS", "Official ETIAS website (EU) – news: UK nationals and ETIAS", True),
    "te_timeline": (NEWS + "/etias-timeline-explained", "Official ETIAS website (EU) – news: ETIAS timeline explained", True),
}
NON_OPERATIVA = "ETIAS is currently not in operation and no applications for travel authorisations are collected at this point."
DATA_DA_ANNUNCIARE = "The European Union will inform about the specific date for the start of ETIAS several months prior to its launch."
# (chiave pagina, argomento, frase esatta). Argomenti: etias_oggi (stato di oggi), etias_calendario (notizie datate), etias_periodi,
# etias_costo, etias_durata, etias_chi, etias_esenti, etias_domanda
FRASI_TE = [
    ("te_etias", "etias_oggi", NON_OPERATIVA),
    ("te_etias", "etias_oggi", DATA_DA_ANNUNCIARE),
    ("te_faq", "etias_oggi", "ETIAS is currently not in operation, so no applications are being collected and no action is required from travellers at this point."),
    ("te_revised", "etias_calendario", "After the EES becomes operational first in October 2025, ETIAS is expected to follow in the last quarter of 2026."),
    ("te_revised", "etias_calendario", "The specific date for the launch of ETIAS will be announced later by the European Commission and published on this website."),
    ("te_uk", "etias_calendario", "Starting from the last quarter of this year, nationals of the United Kingdom will be required to have an ETIAS travel authorisation when travelling to Europe."),
    ("te_timeline", "etias_periodi", "The launch of ETIAS will be followed by a transitional period of at least six months."),
    ("te_timeline", "etias_periodi", "This means that, for travel during this time, travellers should already apply for their ETIAS travel authorisation, but those without one will not be refused entry as long as they fulfil all remaining entry conditions."),
    ("te_timeline", "etias_periodi", "During this period travellers must have an ETIAS travel authorisation to enter the 30 European countries."),
    ("te_timeline", "etias_periodi", "There is an exception: only those coming to Europe for the first time since the end of the transitional period will be allowed to enter without an ETIAS provided they fulfil all remaining entry conditions."),
    ("te_timeline", "etias_periodi", "The grace period will last at least six months."),
    ("te_apply", "etias_costo", "You will need a payment card to cover the EUR 20 fee."),
    ("te_apply", "etias_costo", "Applicants who are under 18 or above 70 years of age are exempt from this payment."),
    ("te_faq", "etias_costo", "Applying for ETIAS travel authorisation directly costs EUR 20. Any additional fee charged on top of that goes to the intermediary services provider."),
    ("te_what", "etias_durata", "Your ETIAS travel authorisation is valid for three years or until the travel document you used in your application expires - whichever comes first."),
    ("te_what", "etias_durata", "If you get a new passport, you need to get a new ETIAS travel authorisation."),
    ("te_what", "etias_durata", "With a valid ETIAS travel authorisation, you can enter the territory of these European countries as often as you want for short-term stays - normally for up to 90 days in any 180-day period."),
    ("te_what", "etias_durata", "Having a valid ETIAS travel authorisation does not guarantee an automatic right of entry."),
    ("te_who", "etias_chi", "UK nationals are required to have a valid ETIAS travel authorisation if they travel to any of the European countries requiring ETIAS for a short-term stay (90 days in any 180-day period)."),
    ("te_who", "etias_esenti", "a national of a European country requiring ETIAS or of Ireland"),
    ("te_who", "etias_esenti", "a holder of a residence permit issued by any European country requiring ETIAS except for Cyprus"),
    ("te_who", "etias_esenti", "a holder of a national long-stay visa"),
    ("te_who", "etias_esenti", "UK nationals and their family members who are beneficiaries of the Withdrawal Agreement are exempt from ETIAS if they hold a Withdrawal Agreement residence document issued in the uniform format by any of the European countries requiring ETIAS."),
    ("te_what", "etias_domanda", "Most applications are processed within minutes."),
    ("te_what", "etias_domanda", "This is why you should apply for an ETIAS travel authorisation well in advance of your planned journey."),
    ("te_apply", "etias_domanda", "Your travel document should not expire in less than three months and it should not be older than 10 years."),
    ("te_apply", "etias_domanda", "You can apply using the official ETIAS website or the official ETIAS mobile app."),
]
GOVUK = ("https://www.gov.uk/api/content/foreign-travel-advice/spain", "https://www.gov.uk/foreign-travel-advice/spain/entry-requirements",
         "GOV.UK (FCDO) – Spain travel advice, Entry requirements: 'New Schengen entry requirements'")
FRASI_GOVUK = [
    "This means that when you travel into the Schengen area for short stays, you may need to register your biometric details, such as fingerprints and a photo. There is no cost for EES registration.",
    "On your first visit into a Schengen country, you may be asked to register your details at a special booth before proceeding to the immigration desk.",
    "Children aged 11 or younger will not have their fingerprints scanned but can be required to have their photo taken.",
    "You do not need to take any action before you arrive at the border on entry to the Schengen area, but EES may take each passenger extra time to complete so be prepared to wait longer than usual at the border and to allow more time for immigration controls when you depart the Schengen area.",
    "If you are departing the Schengen area by plane, allow extra time to reach your departure gate as EES checks may take place before boarding.",
    "If you enter the Schengen area through the Port of Dover, Eurotunnel at Folkestone or Eurostar at St Pancras International, any information will be taken at the border before you leave the UK.",
    "Your digital EES record is valid for 3 years.",
    "If you are long-term resident in a Schengen country, you are exempt from EES in all Schengen countries.",
]


def leggi(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read().decode("utf-8", "replace")


def testo(html_):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", html_)
    t = re.sub(r"</?(?:strong|b|em|i|a|span|abbr)\b[^>]*>", "", t)  # tag in linea: nessuno spazio
    t = unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def testo_json(o):
    """Tutte le stringhe di una pagina del servizio dei contenuti (JSON), ripulite dai tag come testo()."""
    out = []

    def giro(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if not k.startswith(("@", "mgnl:", "jcr:")):
                    giro(v)
        elif isinstance(x, list):
            for v in x:
                giro(v)
        elif isinstance(x, str):
            out.append(testo(x))
    giro(o)
    return norm(" ".join(out))


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def main():
    oggi = date.today().isoformat()
    try:
        prima = json.loads((DATI / "ees_etias.json").read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        prima = {}
    pagine, mancanti, non_lette = {}, [], []
    for n, (k, (url, titolo)) in enumerate(PAGINE_UE.items()):
        if n:
            time.sleep(8)  # il sito della Commissione risponde 429 a letture ravvicinate
        try:
            stato, h = leggi(url)
        except Exception as e:  # noqa: BLE001
            print(f"ERRORE {url}: {e}")
            stato, h = getattr(e, "code", 0), ""
        m = re.search(r'"dateModified"\s*:\s*"([0-9-]{10})', h)
        t = norm(testo(h))
        # risposta senza data di modifica e senza nessuna delle frasi attese (pagina di cortesia, di blocco o vuota): non è «la frase
        # è cambiata», è «pagina non letta»: resta l'ultima lettura buona
        if not m and not any(norm(f) in t for k2, _, f in FRASI_UE if k2 == k):
            if t:
                print(f"NON LETTA {url}: risposta senza data di modifica e senza frasi attese")
            t = ""
        pagine[k] = {"url": url, "titolo": titolo, "http": stato, "modificata": m.group(1) if m else None, "letta_il": oggi, "_t": t}
    for k, (percorso, titolo, notizia) in PAGINE_TE.items():
        time.sleep(2)
        api = TE_API + percorso + "?lang=en"
        mod = pubbl = None
        try:
            stato, corpo = leggi(api)
            j = json.loads(corpo)
            t = testo_json(j)
            mod = (j.get("mgnl:lastModified") or "")[:10] or None
            pubbl = (j.get("customDate") or "")[:10] or None
        except Exception as e:  # noqa: BLE001
            print(f"ERRORE {api}: {e}")
            stato, t = getattr(e, "code", 0), ""
        pagine[k] = {"url": TE + "/en/etias" + percorso, "api": api, "titolo": titolo, "http": stato,
                     "modificata": None if notizia else mod, "letta_il": oggi, "_t": t}
        if notizia:
            pagine[k]["pubblicata"] = pubbl
    frasi = []
    for k, arg, f in FRASI_UE + FRASI_TE:
        if not pagine[k]["_t"]:
            # pagina non letta oggi (errore o blocco): nessun aggiramento, restano le frasi dell'ultima lettura buona con la loro data
            vecchia = (prima.get("pagine") or {}).get(k)
            if k not in non_lette:
                non_lette.append(k)
            if vecchia:
                vecchia.setdefault("letta_il", prima.get("controllato_il"))
                pagine[k] = dict(vecchia, non_letta_il=oggi, _t="")
                frasi += [x for x in prima.get("frasi", []) if x["pagina"] == k and x["frase"] == f]
            continue
        c = norm(f) in pagine[k]["_t"]
        if not c:
            mancanti.append(f"{k}: {f[:80]}")
        frasi.append({"pagina": k, "argomento": arg, "frase": f, "trovata": c})
    # i 30 Paesi che chiederanno ETIAS: dall'elenco dei Paesi dello stesso sito ufficiale (countryType "memberState")
    paesi = (prima.get("paesi_etias") or {})
    try:
        time.sleep(2)
        _, corpo = leggi(TE + "/.rest/delivery/countries/v1?lang=en")
        nomi = sorted(c["name"].strip() for c in json.loads(corpo)["results"] if c.get("countryType") == "memberState")
        if len(nomi) == 30:
            paesi = {"nomi": nomi, "letta_il": oggi, "url": TE + "/en/etias/about-etias/who-should-apply"}
        else:
            mancanti.append(f"elenco dei Paesi ETIAS: {len(nomi)} invece di 30")
    except Exception as e:  # noqa: BLE001
        print(f"ERRORE elenco Paesi: {e}")
    try:
        _, corpo = leggi(GOVUK[0])
        j = json.loads(corpo)
        ent = [p for p in j["details"]["parts"] if p["slug"] == "entry-requirements"][0]["body"]
        t_gov = norm(testo(ent))
        agg = j["public_updated_at"][:10]
    except Exception as e:  # noqa: BLE001
        print(f"ERRORE GOV.UK: {e}")
        t_gov, agg = "", None
    gov = []
    for f in FRASI_GOVUK:
        c = norm(f) in t_gov
        if not c:
            mancanti.append(f"govuk: {f[:80]}")
        gov.append({"frase": f, "trovata": c})
    for p in pagine.values():
        p.pop("_t")
    out = {"controllato_il": oggi, "pagine": pagine, "frasi": frasi, "paesi_etias": paesi,
           "govuk": {"url": GOVUK[1], "api": GOVUK[0], "titolo": GOVUK[2], "aggiornata": agg, "frasi": gov,
                     "licenza": "Open Government Licence v3.0"},
           "sito_ufficiale": {"ees": "https://travel-europe.europa.eu/ees_en", "etias": "https://travel-europe.europa.eu/etias_en",
                              "nota": "Official EU website for EES and ETIAS. Its pages load their text with JavaScript, which we do not run: we read the same text from the site's own public content service, with a plain reader."}}
    (DATI / "ees_etias.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Frasi ufficiali trovate: {sum(f['trovata'] for f in frasi)}/{len(frasi)} (UE), {sum(g['trovata'] for g in gov)}/{len(gov)} (GOV.UK)")
    if non_lette:
        print("Pagine non lette oggi (resta l'ultima lettura buona, con la sua data):", ", ".join(non_lette))
    if mancanti:
        print("ATTENZIONE: frasi non più presenti (lo stato può essere cambiato, ricontrollare a mano):")
        for m in mancanti:
            print("  -", m)
        sys.exit(1)


if __name__ == "__main__":
    main()
