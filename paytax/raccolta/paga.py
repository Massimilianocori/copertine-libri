"""Legge le fonti ufficiali del national minimum wage e del Parental Leave Pay e scrive paytax/dati/paga.json.

Uso (dalla radice del repository):
    python3 paytax/raccolta/paga.py           # scarica, salva i file grezzi, scrive i dati
    python3 paytax/raccolta/paga.py --frasi   # in più stampa le frasi da tenere in «cerca» di raccolta/fonti.py
Dopo questo: python3 paytax/raccolta/fonti.py mw_bga_pay mw_bga_news mw_act mw_award_c13 plp_act plp_sa plp_dss (registra fonti e frasi in dati/fonti.json).

Client: lo stesso di raccolta/fonti.py (urllib, User-Agent dichiarato, nessun browser). Nessun blocco aggirato. I file scaricati restano in
raccolta/grezzi/paga/ così come sono arrivati.

Da dove viene ogni cifra (ognuna con la frase della fonte in cui è scritta):
  paga oraria dal 1° luglio 2026      business.gov.au, notizia «Changes for businesses from 1 July 2026» (pubblicata il 9 giugno 2026): la sola
                                      frase letta che lega la cifra alla data; la stessa cifra sta nella pagina «Employees' pay, leave and entitlements»
  paga per la settimana di 38 ore     business.gov.au, pagina «Employees' pay, leave and entitlements»
  1° luglio di ogni anno              Fair Work Act 2009, sezione 287(1)
  giorni di Parental Leave Pay        Paid Parental Leave Act 2010, sezione 31ABA(1) e (2); «26 weeks» dalla notizia di business.gov.au
  7,6 ore al giorno                   Paid Parental Leave Act 2010, sezione 65(2)
  limiti di reddito di partenza, prova del lavoro, 40 giorni, 12 mesi, 14 giorni, 7 anni: Paid Parental Leave Act 2010
  percentuale del super guarantee     frase già controllata della fonte super_rate_now (non riscaricata qui)

Non letti e non usati: il national minimum wage order (fwc.gov.au risponde 403), www.fairwork.gov.au, servicesaustralia.gov.au e dss.gov.au
(chiudono la connessione). Se la cifra oraria con la data del 1° luglio non si legge, lo script si ferma e non scrive niente.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
sys.path.insert(0, str(QUI))
import fonti as F  # noqa: E402

GREZZI = QUI / "grezzi" / "paga"
FILE = RADICE / "dati" / "paga.json"
OGGI = date.today().isoformat()
FILE_GREZZI = {"mw_bga_pay": "business-gov-au-employees-pay.html", "mw_bga_news": "business-gov-au-changes-1-july-2026.html",
               "mw_act": "fair-work-act-2009-c73-volume-2.html", "mw_award_c13": "manufacturing-award-ma000010.html", "plp_act": "paid-parental-leave-act-2010-c50.html"}
MESI = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NON_LETTE = ["fw_fwc", "fw_fwo", "plp_sa", "plp_dss"]


def scarica(fid):
    """Legge la fonte con il client di fonti.py, salva i byte così come arrivano e restituisce il testo normalizzato."""
    codice, corpo = F.leggi(F.FONTI[fid]["url"])
    if codice != 200:
        raise SystemExit(f"{fid}: HTTP {codice}. La fonte non si legge: niente dati, niente pagina (nessun blocco si aggira).")
    GREZZI.mkdir(parents=True, exist_ok=True)
    (GREZZI / FILE_GREZZI[fid]).write_bytes(corpo)
    return F.testo_html(corpo)


def frase(testo, modello, nome):
    """La frase della fonte che corrisponde al modello (una sola volta nel testo, oppure tutte uguali)."""
    trovate = {m.group(0) for m in re.finditer(modello, testo)}
    if len(trovate) != 1:
        raise SystemExit(f"{nome}: frase attesa non trovata una sola volta ({len(trovate)}): la fonte è cambiata, rileggere a mano")
    return trovate.pop()


def dollari(s):
    return float(s.replace(",", ""))


def giorno(s):
    """«1 July 2026» -> 2026-07-01."""
    g, m, a = s.split()
    return date(int(a), MESI.index(m) + 1, int(g)).isoformat()


def main():
    t = {fid: scarica(fid) for fid in FILE_GREZZI}

    # ---- national minimum wage: cifra oraria con la data (notizia), cifra settimanale (pagina)
    f_news = frase(t["mw_bga_news"], r"From \d{1,2} [A-Z][a-z]+ \d{4}, the National Minimum Wage will increase by [\d.]+%\. This means the new National Minimum Wage will be \$[\d.,]+ per hour, or \$[\d.,]+ per week\.", "notizia")
    m = re.search(r"From (\d{1,2} [A-Z][a-z]+ \d{4}),.*?will be \$([\d.,]+) per hour, or \$([\d.,]+) per week\.", f_news)
    dal, orario_news, sett_tonda = giorno(m.group(1)), dollari(m.group(2)), dollari(m.group(3))
    f_pub = frase(t["mw_bga_news"], r"Published: \d{1,2} [A-Z][a-z]+ \d{4}", "data della notizia")
    f_pay = frase(t["mw_bga_pay"], r"The national minimum wage is \$[\d.,]+ per week \(for a \d+-hour week\) or \$[\d.,]+ per hour\. This is the least you can pay employees\.", "pagina pay")
    m = re.search(r"is \$([\d.,]+) per week \(for a (\d+)-hour week\) or \$([\d.,]+) per hour", f_pay)
    settimanale, ore, orario = dollari(m.group(1)), int(m.group(2)), dollari(m.group(3))
    if dal != "2026-07-01":
        raise SystemExit(f"la notizia parla del {dal}, non del 1° luglio 2026: cifra non usata")
    if orario != orario_news:
        raise SystemExit(f"le due pagine di business.gov.au danno paghe orarie diverse ({orario} e {orario_news}): cifra non usata")
    if round(settimanale / ore, 2) != orario or round(settimanale) != sett_tonda:
        raise SystemExit(f"cifra settimanale {settimanale} incoerente con {orario} l'ora per {ore} ore o con «{sett_tonda} per week» della notizia")
    f_pp = frase(t["mw_bga_news"], r"This increase will apply from the first full pay period starting on or after \d{1,2} [A-Z][a-z]+ \d{4}\.", "primo periodo di paga")

    # ---- conferma: le stesse due cifre nella riga C13 / V2 del Manufacturing Award consolidato alla stessa data (solo riscontro)
    f_cons = frase(t["mw_award_c13"], r"This Fair Work Commission consolidated modern award incorporates all amendments up to and including \d{1,2} [A-Z][a-z]+ \d{4}", "consolidamento dell'award")
    f_c13 = frase(t["mw_award_c13"], r"Classification level Minimum weekly rate \(full-time employee\) Minimum hourly rate \$ \$ C14 / V1 [\d.]+ [\d.]+ C13 / V2 [\d.]+ [\d.]+", "riga C13 dell'award")
    m = re.search(r"C13 / V2 ([\d.]+) ([\d.]+)$", f_c13)
    if giorno(re.search(r"including (.*)$", f_cons).group(1)) != dal or (dollari(m.group(1)), dollari(m.group(2))) != (settimanale, orario):
        raise SystemExit("la riga C13 del Manufacturing Award non conferma le due cifre alla data del 1° luglio 2026: togliere la frase di conferma dalla pagina")

    # ---- Fair Work Act: l'ordine entra in vigore il 1° luglio
    f_287 = frase(t["mw_act"], r"\(1\) A national minimum wage order that is made in an annual wage review comes into operation on \d{1,2} [A-Z][a-z]+ in the next financial year \(the year of operation \)\.", "sezione 287(1)")
    m = re.search(r"on (\d{1,2}) ([A-Z][a-z]+) in the next", f_287)
    g_op, m_op = int(m.group(1)), MESI.index(m.group(2)) + 1
    f_comp_fw = frase(t["mw_act"], r"Compilation No\. \d+ Compilation date: \d{1,2} [A-Z][a-z]+ \d{4}", "compilazione Fair Work Act")

    # ---- Paid Parental Leave Act
    a = t["plp_act"]
    f_comp = frase(a, r"Compilation No\. \d+ Compilation date: \d{1,2} [A-Z][a-z]+ \d{4}", "compilazione PPL Act")
    riga = r"\(a\) for a child born before (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child; or \(b\) for a child born between (\d{1,2} [A-Z][a-z]+ \d{4}) and (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child; or \(c\) for a child born between (\d{1,2} [A-Z][a-z]+ \d{4}) and (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child; or \(d\) for a child born on or after (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child\."
    f_tot = frase(a, r"\(1\) For the purposes of subsections 31AB\(2\), \(4\) and \(5\), the number of flexible PPL days for a child is: " + riga, "sezione 31ABA(1)")
    f_par = frase(a, r"\(2\) For the purposes of subsections 31AB\(3\) and \(6\), the number of flexible PPL days for a child is: " + riga, "sezione 31ABA(2)")

    def righe(f):
        g = re.search(riga, f).groups()
        return [{"da": None, "prima_del": giorno(g[0]), "giorni": int(g[1])},
                {"da": giorno(g[2]), "a": giorno(g[3]), "giorni": int(g[4])},
                {"da": giorno(g[5]), "a": giorno(g[6]), "giorni": int(g[7])},
                {"da": giorno(g[8]), "a": None, "giorni": int(g[9])}]
    r_tot, r_par = righe(f_tot), righe(f_par)
    tabella = []
    for x, y in zip(r_tot, r_par):
        if {k: v for k, v in x.items() if k != "giorni"} != {k: v for k, v in y.items() if k != "giorni"} or y["giorni"] > x["giorni"]:
            raise SystemExit("sezione 31ABA: le due tabelle non hanno le stesse date")
        tabella.append(dict(x, giorni_con_partner=y["giorni"]))
    ultima = tabella[-1]
    if ultima["da"] != "2026-07-01":
        raise SystemExit(f"sezione 31ABA: l'ultima riga parte dal {ultima['da']}, non dal 1° luglio 2026: rileggere la legge")
    f_26 = frase(t["mw_bga_news"], r"Paid Parental Leave will increase to \d+ weeks from \d{1,2} [A-Z][a-z]+ \d{4}, giving families more time and financial support\.", "26 settimane")
    m = re.search(r"increase to (\d+) weeks from (\d{1,2} [A-Z][a-z]+ \d{4})", f_26)
    settimane = int(m.group(1))
    if giorno(m.group(2)) != ultima["da"] or ultima["giorni"] % settimane or ultima["giorni"] // settimane != 5:
        raise SystemExit(f"{ultima['giorni']} giorni della legge e {settimane} settimane di business.gov.au non danno 5 giorni la settimana: rileggere")
    f_65 = frase(a, r"\(2\) The daily national minimum wage amount for a day is [\d.]+ times the amount of the national minimum wage \(when expressed as a monetary amount per hour\) set by a national minimum wage order that is in operation on that day \(whether or not the order has also taken effect on that day\)\.", "sezione 65(2)")
    ore_giorno = float(re.search(r"is ([\d.]+) times", f_65).group(1))
    f_red = frase(a, r"To satisfy the income test, the person’s income for a particular income year must not be more than either the individual PPL income limit \(which is \$[\d,]+ until \d{1,2} [A-Z][a-z]+ \d{4} and then indexed\) or the family PPL income limit \(which is \$[\d,]+ until \d{1,2} [A-Z][a-z]+ \d{4} and then indexed\)\. If the person has a partner, their partner’s income is also counted towards the family PPL income limit\.", "prova del reddito")
    m = re.search(r"which is \$([\d,]+) until (\d{1,2} [A-Z][a-z]+ \d{4}) and then indexed\) or the family PPL income limit \(which is \$([\d,]+) until (\d{1,2} [A-Z][a-z]+ \d{4})", f_red)
    lim_ind, fino_ind, lim_fam, fino_fam = int(dollari(m.group(1))), giorno(m.group(2)), int(dollari(m.group(3))), giorno(m.group(4))
    f_idx = frase(a, r"the amount of the individual PPL income limit and the amount of the family PPL income limit are to be indexed under this Subdivision on \d{1,2} [A-Z][a-z]+ each year \(the indexation day \)\.", "indicizzazione")
    f_lav = frase(a, r"Step 4\. Work out whether there is a period \(a qualifying period \) of \d+ consecutive days in the work test period that are days: \(a\) on which the person has performed qualifying work; or \(b\) that fall within a permissible break\. Step 5\. If the person has performed at least \d+ hours of qualifying work in a qualifying period, the person satisfies the work test \.", "prova del lavoro")
    m = re.search(r"of (\d+) consecutive days.*at least (\d+) hours", f_lav)
    giorni_lavoro, ore_lavoro = int(m.group(1)), int(m.group(2))
    f_dat = frase(a, r"\(b\) instalments are likely, if the determination is made under this section, to be payable by the employer to the person for at least \d+ consecutive flexible PPL days that are week days; and \(c\) the person has, or will have, been employed by the employer for at least \d+ months immediately before:", "sezione 101(1)")
    m = re.search(r"at least (\d+) consecutive flexible PPL days that are week days; and \(c\).*at least (\d+) months", f_dat)
    giorni_datore, mesi_datore = int(m.group(1)), int(m.group(2))
    f_14 = frase(a, r"Within \d+ days after the date of the notice given under section 102, the employer must do one of the following: \(a\) give the Secretary a written notice \(the acceptance notice \) that complies with section 104; \(b\) apply for a review of the employer determination under Part 5 - 1 or 5 - 2\.", "sezione 103")
    giorni_risposta = int(re.search(r"Within (\d+) days", f_14).group(1))
    f_7 = frase(a, r"\(1\) An employer must make, and keep for \d+ years, records of the kind prescribed by the PPL rules in relation to each person for whom an employer determination for the employer comes into force\.", "sezione 81(1)")
    anni_registri = int(re.search(r"keep for (\d+) years", f_7).group(1))
    f_ora = frase(a, r"\(c\) on that day the person is performing no more than one hour of paid work;", "sezione 31AA(2)(c)")

    # ---- percentuale del super guarantee: frase già controllata e trovata della fonte super_rate_now (dati/fonti.json)
    esiti = json.loads(F.FILE.read_text(encoding="utf-8"))["fonti"]
    f_sg = next((c for c in F.FONTI["super_rate_now"]["cerca"] if re.fullmatch(r"charge percentage means \d+(\.\d+)?\.", c)), None)
    if not f_sg or not esiti.get("super_rate_now", {}).get("trovate", {}).get(f_sg):
        raise SystemExit("super_rate_now: la frase «charge percentage means …» non è tra quelle trovate in dati/fonti.json")
    sg = float(re.search(r"means ([\d.]+)\.$", f_sg).group(1))

    out = {
        "_nota": ("Scritto da raccolta/paga.py: non modificare a mano. Dati delle pagine /minimum-wage/ e /parental-leave-pay/. Ogni cifra ha la fonte (id in "
                  "dati/fonti.json) e la frase in cui è scritta; verifica.py (6f) rilegge i numeri dentro le frasi. Il national minimum wage order della Fair "
                  "Work Commission non è stato letto (fwc.gov.au risponde 403): le due cifre della paga vengono da business.gov.au. Nessuna cifra a memoria."),
        "letto_il": OGGI,
        "non_lette": NON_LETTE,
        "nmw": {"orario": orario, "settimanale": settimanale, "ore_settimana": ore, "settimanale_tonda": sett_tonda, "dal": dal,
                "fonte_orario": "mw_bga_news", "frase_orario": f_news, "pubblicata": f_pub,
                "fonte_settimanale": "mw_bga_pay", "frase_settimanale": f_pay,
                "frase_primo_periodo": f_pp,
                "conferma": {"fonte": "mw_award_c13", "frase_consolidamento": f_cons, "frase_riga": f_c13, "riga": "C13 / V2"}},
        "revisione": {"fonte": "mw_act", "frase": f_287, "giorno": g_op, "mese": m_op, "compilazione": f_comp_fw},
        "plp": {"fonte": "plp_act", "compilazione": f_comp,
                "tabella": tabella, "frase_giorni": f_tot, "frase_giorni_con_partner": f_par,
                "giorni": ultima["giorni"], "giorni_con_partner": ultima["giorni_con_partner"], "nati_dal": ultima["da"],
                "settimane": settimane, "fonte_settimane": "mw_bga_news", "frase_settimane": f_26,
                "ore_giorno": ore_giorno, "frase_ore_giorno": f_65,
                "limite_individuale_base": lim_ind, "limite_individuale_fino": fino_ind, "limite_famiglia_base": lim_fam, "limite_famiglia_fino": fino_fam,
                "frase_reddito": f_red, "frase_indicizzazione": f_idx,
                "giorni_lavoro": giorni_lavoro, "ore_lavoro": ore_lavoro, "frase_lavoro": f_lav, "frase_un_ora": f_ora,
                "giorni_datore": giorni_datore, "mesi_datore": mesi_datore, "frase_datore": f_dat,
                "giorni_risposta": giorni_risposta, "frase_risposta": f_14, "anni_registri": anni_registri, "frase_registri": f_7},
        "sg": {"fonte": "super_rate_now", "frase": f_sg, "pct": sg},
    }
    FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"national minimum wage dal {dal}: {orario} l'ora (notizia del governo, {f_pub}), {settimanale} per {ore} ore (pagina del governo)")
    print(f"Parental Leave Pay: {ultima['giorni']} giorni per i nati dal {ultima['da']} ({ultima['giorni_con_partner']} per chi ha un partner), "
          f"{settimane} settimane, {ore_giorno} ore al giorno; super guarantee {sg:g}%")
    print(f"file grezzi in {GREZZI.relative_to(RADICE.parent)}: " + ", ".join(sorted(FILE_GREZZI.values())))
    if "--frasi" in sys.argv:
        for nome, v in out.items():
            if isinstance(v, dict):
                for k, x in v.items():
                    if k.startswith("frase") or k in ("pubblicata", "compilazione"):
                        print(f"    {nome}.{k}: " + json.dumps(x, ensure_ascii=False) + ",")


if __name__ == "__main__":
    main()
