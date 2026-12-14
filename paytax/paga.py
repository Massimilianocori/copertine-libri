"""National minimum wage e Parental Leave Pay (14/12/2026): calcoli di riferimento, copie JS e testi delle due pagine.

Dati: dati/paga.json, scritto da raccolta/paga.py (ogni cifra con la fonte e la frase in cui è scritta). Fonti: dati/fonti.json, id mw_* e
plp_*. Il national minimum wage order della Fair Work Commission non è stato letto (fwc.gov.au risponde 403): le due cifre della paga vengono
da business.gov.au, sito del governo australiano, e la pagina lo dice. I calcoli sono scritti due volte, qui in Python (riferimento, usato
per i risultati stampati e per verifica.py) e nei due blocchi JS copiati nelle pagine: verifica.py (6f) li confronta su una griglia di casi
e rilegge ogni cifra dentro la frase della fonte.

Regole dei testi (le stesse di lavoro.py): le parti tra <q> sono parola per parola dentro una frase controllata della fonte; [[id]] diventa
il rimando numerato; {nome} è una cifra presa dai dati; ogni numero scritto fuori dalle <q> deve stare in una frase controllata delle fonti
della pagina (verifica.py 6f); i numeri calcolati da noi stanno in blocchi data-nostro e vengono dalle funzioni qui sotto.
"""
import json
from datetime import date
from pathlib import Path

from lavoro import JS_COMUNE, cent, num, soldi, tondo

DATI = json.loads((Path(__file__).resolve().parent / "dati" / "paga.json").read_text(encoding="utf-8"))
NMW = DATI["nmw"]
PLP = DATI["plp"]
SG = DATI["sg"]["pct"]
PERCORSI = ("minimum-wage/", "parental-leave-pay/")
SETTIMANE_ANNO = 52  # scelta nostra del calcolatore, scritta nella pagina
GIORNI_SETTIMANA = PLP["giorni"] // PLP["settimane"]  # 130 giorni della legge / 26 settimane di business.gov.au = 5 (controllato da raccolta/paga.py)
LOADING_AWARD = 25  # la percentuale letta nei sei modern award della pagina /casual-loading/ (dati/fair_work.json); non è quella dell'order

# Dati passati al JS delle due pagine
DATI_JS_MW = {"orario_cent": cent(NMW["orario"]), "sett_cent": cent(NMW["settimanale"]), "ore": NMW["ore_settimana"], "settimane_anno": SETTIMANE_ANNO}
DATI_JS_PLP = {"giorni": PLP["giorni"], "giorni_settimana": GIORNI_SETTIMANA, "decimi_ora": round(PLP["ore_giorno"] * 10), "sg": SG}


def paga_minima(orario, ore, pct, D=DATI_JS_MW):
    """Paga oraria (a centesimi) più l'eventuale loading; settimana = paga oraria × ore; anno = settimana × 52. Con la paga minima, 38 ore e
    nessun loading la settimana è la cifra pubblicata ($1,004.90), non 38 × $26.44. Importi in centesimi."""
    b = cent(orario)
    extra = tondo(b * pct / 100)
    h = b + extra
    ufficiale = b == D["orario_cent"] and pct == 0 and ore == D["ore"]
    sett = D["sett_cent"] if ufficiale else tondo(h * ore)
    return {"extra": extra, "orario": h, "settimana": sett, "anno": sett * D["settimane_anno"], "ufficiale": ufficiale}


def plp(settimane, orario, D=DATI_JS_PLP):
    """Settimane di cinque giorni -> giorni (non oltre il massimo della legge); importo = giorni × 7,6 × paga oraria, arrotondato una volta sola.
    «giorno» è l'importo di un giorno arrotondato al centesimo (solo per mostrarlo); «super» è l'importo × la percentuale del super guarantee."""
    giorni = min(D["giorni"], tondo(settimane * D["giorni_settimana"]))
    b = cent(orario)
    importo = tondo(giorni * b * D["decimi_ora"] / 10)
    return {"giorni": giorni, "giorno": tondo(b * D["decimi_ora"] / 10), "importo": importo, "super": tondo(importo * D["sg"] / 100)}


def giorni_parola(n):
    return f"{n} day" if n == 1 else f"{n} days"


# ------------------------------------------------------------------ risultati stampati (stessa forma del JS)
def html_minima(orario, ore, pct):
    r = paga_minima(orario, ore, pct)
    out = (f'<div class="tot"><div class="main"><span>Pay for the week</span><b>{soldi(r["settimana"])}</b></div>'
           f'<div><span>Hourly rate{" with loading" if pct else ""}</span><b>{soldi(r["orario"])}</b></div>'
           f'<div><span>Pay for {SETTIMANE_ANNO} weeks</span><b>{soldi(r["anno"])}</b></div></div>')
    if r["ufficiale"]:
        out += (f'<p class="small">{num(ore)} hours at the national minimum wage: the published weekly figure, {soldi(r["settimana"])}. '
                f'{num(ore)} × {soldi(r["orario"])} comes to {soldi(tondo(r["orario"] * ore))}; pay at least the published figure.</p>')
    else:
        out += (f'<p class="small">{soldi(cent(orario))} an hour' + (f' + {num(pct)}% = {soldi(r["orario"])} an hour' if pct else '')
                + f' × {num(ore)} {"hour" if ore == 1 else "hours"} = {soldi(r["settimana"])}.</p>')
    if cent(orario) < DATI_JS_MW["orario_cent"]:
        out += f'<p class="small">The base rate entered is below the national minimum wage of {soldi(DATI_JS_MW["orario_cent"])} an hour.</p>'
    out += f'<p class="small">{SETTIMANE_ANNO} weeks is the weekly amount × {SETTIMANE_ANNO}. Ordinary hours only, before tax and super.</p>'
    return out


def html_plp(settimane, orario):
    r = plp(settimane, orario)
    out = (f'<div class="tot"><div class="main"><span>Parental Leave Pay before tax</span><b>{soldi(r["importo"])}</b></div>'
           f'<div><span>Payable days</span><b>{giorni_parola(r["giorni"])}</b></div>'
           f'<div><span>Daily amount</span><b>{soldi(r["giorno"])}</b></div></div>'
           f'<p class="small">{giorni_parola(r["giorni"])} × {num(PLP["ore_giorno"])} hours × {soldi(cent(orario))} = {soldi(r["importo"])}. The daily amount is shown to the nearest cent.</p>'
           f'<p class="small">Super contribution on that amount at {num(SG)}%, paid by the ATO to the super fund and not by the employer: {soldi(r["super"])}, before the interest component.</p>')
    if tondo(settimane * GIORNI_SETTIMANA) > PLP["giorni"]:
        out += f'<p class="small">The Act stops at {PLP["giorni"]} days for a child born on or after 1 July 2026, so the result is capped there.</p>'
    return out


# ------------------------------------------------------------------ copie JS (verifica.py estrae le funzioni tra i segni e le confronta)
JS_MINIMA = """(function(){var f=document.querySelector('[data-pg-mw]');if(!f)return;var D=JSON.parse(document.getElementById('pg-mw-dati').textContent);
""" + JS_COMUNE + """
/*pg-mw-inizio*/function pgMw(D,orario,ore,pct){var b=fwCent(orario),extra=fwTondo(b*pct/100),h=b+extra,uff=(b===D.orario_cent&&pct===0&&ore===D.ore),sett=uff?D.sett_cent:fwTondo(h*ore);return{extra:extra,orario:h,settimana:sett,anno:sett*D.settimane_anno,ufficiale:uff};}/*pg-mw-fine*/
var out=f.querySelector('[data-fw-out]');
function render(){var o=fwNum(f,'orario',0,100000,0),ore=fwNum(f,'ore',0,168,0),p=fwNum(f,'pct',0,200,0),r=pgMw(D,o,ore,p);
var h='<div class="tot"><div class="main"><span>Pay for the week</span><b>'+fwSoldi(r.settimana)+'</b></div><div><span>Hourly rate'+(p?' with loading':'')+'</span><b>'+fwSoldi(r.orario)+'</b></div><div><span>Pay for '+D.settimane_anno+' weeks</span><b>'+fwSoldi(r.anno)+'</b></div></div>';
if(r.ufficiale){h+='<p class="small">'+ore+' hours at the national minimum wage: the published weekly figure, '+fwSoldi(r.settimana)+'. '+ore+' × '+fwSoldi(r.orario)+' comes to '+fwSoldi(fwTondo(r.orario*ore))+'; pay at least the published figure.</p>';}
else{h+='<p class="small">'+fwSoldi(fwCent(o))+' an hour'+(p?' + '+p+'% = '+fwSoldi(r.orario)+' an hour':'')+' × '+ore+(ore===1?' hour':' hours')+' = '+fwSoldi(r.settimana)+'.</p>';}
if(fwCent(o)<D.orario_cent){h+='<p class="small">The base rate entered is below the national minimum wage of '+fwSoldi(D.orario_cent)+' an hour.</p>';}
h+='<p class="small">'+D.settimane_anno+' weeks is the weekly amount × '+D.settimane_anno+'. Ordinary hours only, before tax and super.</p>';
out.innerHTML=h;}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});})();"""

JS_PLP = """(function(){var f=document.querySelector('[data-pg-plp]');if(!f)return;var D=JSON.parse(document.getElementById('pg-plp-dati').textContent);
""" + JS_COMUNE + """
/*pg-plp-inizio*/function pgPlp(D,settimane,orario){var giorni=Math.min(D.giorni,fwTondo(settimane*D.giorni_settimana)),b=fwCent(orario),imp=fwTondo(giorni*b*D.decimi_ora/10);return{giorni:giorni,giorno:fwTondo(b*D.decimi_ora/10),importo:imp,super:fwTondo(imp*D.sg/100)};}/*pg-plp-fine*/
var out=f.querySelector('[data-fw-out]');
function render(){var s=fwNum(f,'settimane',0,D.giorni/D.giorni_settimana,0),o=fwNum(f,'orario',0,100000,0),r=pgPlp(D,s,o);
var h='<div class="tot"><div class="main"><span>Parental Leave Pay before tax</span><b>'+fwSoldi(r.importo)+'</b></div><div><span>Payable days</span><b>'+r.giorni+(r.giorni===1?' day':' days')+'</b></div><div><span>Daily amount</span><b>'+fwSoldi(r.giorno)+'</b></div></div>'+
'<p class="small">'+r.giorni+(r.giorni===1?' day':' days')+' × '+(D.decimi_ora/10)+' hours × '+fwSoldi(fwCent(o))+' = '+fwSoldi(r.importo)+'. The daily amount is shown to the nearest cent.</p>'+
'<p class="small">Super contribution on that amount at '+D.sg+'%, paid by the ATO to the super fund and not by the employer: '+fwSoldi(r.super)+', before the interest component.</p>';
if(fwTondo(s*D.giorni_settimana)>D.giorni){h+='<p class="small">The Act stops at '+D.giorni+' days for a child born on or after 1 July 2026, so the result is capped there.</p>';}
out.innerHTML=h;}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});})();"""

# valori iniziali dei due calcolatori (il risultato stampato nella pagina è calcolato con questi)
INIZIO_MW = {"orario": NMW["orario"], "ore": NMW["ore_settimana"], "pct": 0}
INIZIO_PLP = {"settimane": PLP["settimane"], "orario": NMW["orario"]}

AVVISO = ("<strong>General information, not legal or workplace advice.</strong> The figures on this page are the ones published by business.gov.au, the Australian Government's website for businesses, "
          "and the rules are those of the Fair Work Act 2009 and the Paid Parental Leave Act 2010 as we read them in the compilations linked here. We could not read the national minimum wage order itself "
          "or the Services Australia pages. This site cannot tell which award or agreement covers a job, or whether a person meets the tests for a payment. "
          "Before paying or claiming, check with the Fair Work Ombudsman, Services Australia or a workplace adviser.")

LEGGE_FW = "Fair Work Act 2009, Compilation No. 73 (in force from 7 July 2026)"
LEGGE_PPL = "Paid Parental Leave Act 2010, Compilation No. 50 (27 November 2026)"


def data_inglese(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][d.month - 1]} {d.year}"


def prossimo_cambio():
    """Il 1° luglio successivo a quello dell'ordine in vigore (sezione 287(1): l'ordine di ogni revisione parte il 1° luglio)."""
    d = date.fromisoformat(NMW["dal"])
    return date(d.year + 1, DATI["revisione"]["mese"], DATI["revisione"]["giorno"]).isoformat()


# Cifre scritte nei testi con {nome}: tutte prese dai dati (e quindi dalle frasi delle fonti)
CIFRE = {
    "ora": soldi(cent(NMW["orario"])), "sett": soldi(cent(NMW["settimanale"])), "ore": str(NMW["ore_settimana"]), "dal": data_inglese(NMW["dal"]),
    "giorni": str(PLP["giorni"]), "giorni_partner": str(PLP["giorni_con_partner"]), "settimane": str(PLP["settimane"]), "ore_giorno": num(PLP["ore_giorno"]),
    "lim_ind": f"${PLP['limite_individuale_base']:,}", "lim_fam": f"${PLP['limite_famiglia_base']:,}",
    "giorni_lavoro": str(PLP["giorni_lavoro"]), "ore_lavoro": str(PLP["ore_lavoro"]), "giorni_datore": str(PLP["giorni_datore"]), "mesi_datore": str(PLP["mesi_datore"]),
    "giorni_risposta": str(PLP["giorni_risposta"]), "anni_registri": str(PLP["anni_registri"]), "sg": num(SG), "loading": str(LOADING_AWARD),
}

# ------------------------------------------------------------------ /minimum-wage/
MINIMA = {
    "titolo": "Minimum Wage Australia 2026-27: Hourly Rate and Calculator",
    "h1": "Minimum wage in Australia: what it is from 1 July 2026, per hour and per week",
    "descrizione": "The Australian national minimum wage from 1 July 2026: $26.44 an hour, $1,004.90 for a 38-hour week, who it covers, casual loading and a pay calculator.",
    "sub": "The national minimum wage as the Australian Government publishes it for employers, with the rules of the Fair Work Act 2009 on who it covers and when it changes.",
    "risposta": ("<p>From {dal} the national minimum wage in Australia is <strong>{ora} an hour</strong>, or <strong>{sett} for a {ore}-hour week</strong>, before tax. "
                 "Those are the figures published by business.gov.au, the Australian Government's website for businesses.[[mw_bga_news,mw_bga_pay]] "
                 "It is the lowest base rate for an adult employee who has no award and no enterprise agreement; most employees are covered by an award, which sets its own minimum rates. "
                 "The Fair Work Commission reviews the figure every year and each new order starts on 1 July.[[mw_act]]</p>"),
    "sezioni": [
        ("rate", "The national minimum wage per hour and per week", [
            "The government announced the figure in a news item for employers: <q>the new National Minimum Wage will be $26.44 per hour, or $1,005 per week</q>, from {dal}.[[mw_bga_news]] "
            "Its page on employees' pay gives the weekly amount to the cent: <q>The national minimum wage is $1004.90 per week (for a 38-hour week) or $26.44 per hour. This is the least you can pay employees.</q>[[mw_bga_pay]]",
            "{tabella_nmw}",
            "The two published figures do not multiply exactly. <span data-nostro>{confronto}</span> The Fair Work Act says the wage in the order <q>must be expressed in a way that produces a monetary amount per hour</q>, "
            "but we could not read the order to see how it writes the weekly figure.[[mw_act,fw_fwc]] Business.gov.au publishes both amounts; the weekly one is for a 38-hour week.",
            "The same two amounts appear as the C13 / V2 minimum rate in the Manufacturing and Associated Industries and Occupations Award 2020, in the text consolidated up to and including {dal} on the awards site of the Fair Work Ombudsman.[[mw_award_c13]] "
            "That is a cross-check of the two amounts against a second official page. It does not show how the order is written, and we do not say the national minimum wage is tied to that classification.",
            "The new rate does not start on the same calendar day for everyone. In the words of business.gov.au, <q>This increase will apply from the first full pay period starting on or after 1 July 2026.</q>[[mw_bga_news]] "
            "The Act puts it the same way: <q>The order takes effect in relation to a particular employee from the start of the employee’s first full pay period that starts on or after 1 July in the year of operation.</q>[[mw_act]] "
            "A pay week that began before 1 July is finished at the old rate.",
            "Both figures are gross pay, before tax is withheld. They are base rates for ordinary hours: penalty rates, overtime and allowances, where an instrument gives them, are separate. Super guarantee contributions are a separate employer obligation, set out on our <a href=\"/super-guarantee-rate/\">super guarantee rate</a> page."]),
        ("who", "Who the national minimum wage applies to", [
            "The national minimum wage is narrower than its name suggests. The Act says who it covers: <q>The national minimum wage applies to all award/agreement free employees who are not: (a) junior employees; or (b) employees to whom training arrangements apply; or (c) employees with a disability.</q>[[mw_act]] "
            "Award/agreement free means that no modern award and no enterprise agreement covers the job.",
            "That is a minority of employees. As business.gov.au tells employers, <q>an award covers most employees. Awards set minimum wages for different industries and types of work.</q>[[mw_bga_pay]] "
            "For an employee under an award, the figure that matters is the minimum rate for their classification in that award, not the national minimum wage. The Act lists what those award rates include: "
            "<q>(a) wage rates for junior employees, employees to whom training arrangements apply and employees with a disability; and (b) casual loadings; and (c) piece rates.</q>[[mw_act]]",
            "For the employees it does cover, the order works on the base rate of pay. It <q>must require employers to pay employees to whom the national minimum wage applies a base rate of pay that at least equals the national minimum wage</q>, "
            "and the Act adds a plain prohibition: <q>An employer must not contravene a term of a national minimum wage order.</q>[[mw_act]] A contract that sets a lower hourly rate does not change what is owed.",
            "The Act applies to what it calls national system employees and employers. Which award, if any, covers a particular job is a question this site cannot answer; the Fair Work Ombudsman is the body that helps with it."]),
        ("juniors", "Juniors, apprentices, trainees and employees with disability", [
            "The adult figure is not the only one in the order. The Act requires it to set separate minimums for three groups: the order <q>must set special national minimum wages for all award/agreement free employees in the following classes: "
            "(i) junior employees; (ii) employees to whom training arrangements apply; (iii) employees with a disability</q>.[[mw_act]]",
            "Business.gov.au describes the same groups for employers under awards: <q>Some employees have special minimum wages in an award, like juniors (people under 21 years old) or apprentices and trainees</q>, and "
            "<q>Employees with reduced capacity for work because of a disability may receive a percentage of a full wage.</q>[[mw_bga_pay]]",
            "We print none of the special rates. They are set in the order and in each award, the government page we read gives no amounts for them, and the order is published on a website that refuses our checking server.[[fw_fwc]] "
            "An employer of a junior, an apprentice or a trainee has to take the rate from the award that covers the job, or from the order if there is no award."]),
        ("casual", "Casual loading on the minimum wage", [
            "A casual employee with no award and no agreement is owed the national minimum wage plus a loading. The order <q>must set the casual loading for award/agreement free employees</q>, it has to be <q>expressed as a percentage</q>, "
            "and employers must pay <q>a casual loading that at least equals the casual loading for award/agreement free employees (as applied to the employees’ base rates of pay)</q>.[[mw_act]]",
            "We could not read the order, so we do not print its percentage.[[fw_fwc]] What we did read is the casual clause of six modern awards, and in each of them the loading for ordinary hours is {loading}%: "
            "the clauses are quoted on our <a href=\"/casual-loading/\">casual loading</a> page.[[fw_award_retail]] <span data-nostro>{esempio_casual}</span> That is an illustration of the sum, not a statement of what the order requires.",
            "The calculator on this page has a loading field for that reason. It starts at zero; enter the percentage in the instrument that covers the employee."]),
        ("review", "When the minimum wage changes next: the Annual Wage Review", [
            "The figure is reset once a year by the Fair Work Commission, in a process the Act calls the annual wage review. <q>The FWC must conduct and complete an annual wage review in each financial year.</q> "
            "In it the Commission <q>must make a national minimum wage order</q> and may vary the minimum wages in modern awards.[[mw_act]]",
            "The timing is fixed by the Act: <q>A national minimum wage order that is made in an annual wage review comes into operation on 1 July in the next financial year</q>.[[mw_act]] "
            "<span data-nostro>{prossimo}</span> The amount of that change is not known until the Commission publishes its decision, and nothing on this page forecasts it.",
            "The Act tells the Commission what to weigh. It <q>must establish and maintain a safety net of fair minimum wages</q>, taking into account the state of the economy, gender equality, workforce participation and the needs of the low paid.[[mw_act]] "
            "The wage has to be uniform as well: the national minimum wage and the casual loading <q>set by the order must be the same for all employees</q>, with an exception only for exceptional circumstances.",
            "For payroll, the practical date is the first full pay period on or after 1 July each year. Award minimum wages can be varied in the same review, so it is the week to re-check every pay table, not only the national minimum wage."]),
        ("read", "What we read, and what we could not", [
            "The two dollar figures on this page were read on {letto} on two pages of business.gov.au, which is run by the Australian Government.[[mw_bga_news,mw_bga_pay]] The rules were read in the Fair Work Act 2009 on the Federal Register of Legislation.[[mw_act]]",
            "The national minimum wage order itself is published by the Fair Work Commission, and the pay guides by the Fair Work Ombudsman. The Commission's website answers our checking server with a refusal and the Ombudsman's main website closes the connection, "
            "so neither was read and neither is quoted.[[fw_fwc,fw_fwo]] We do not work around such blocks. That is why this page has no junior, apprentice or trainee rate and no casual loading percentage from the order.",
            "The same hourly figure sets the daily amount of the government's <a href=\"/parental-leave-pay/\">Parental Leave Pay</a>. Super is paid on top of wages at the rate on our <a href=\"/super-guarantee-rate/\">super guarantee rate</a> page, "
            "by the deadlines on the <a href=\"/payday-super/\">Payday Super</a> page."]),
    ],
}

# ------------------------------------------------------------------ /parental-leave-pay/
PARENTALE = {
    "titolo": "Parental Leave Pay 2026-27: Weeks, Rate and Employer Role",
    "h1": "Parental Leave Pay: weeks, daily rate and what the employer must do from 1 July 2026",
    "descrizione": "Parental Leave Pay from the government: 130 days (26 weeks) for a child born from 1 July 2026, the daily rate, income test, super and the employer's role.",
    "sub": "The government payment under the Paid Parental Leave Act 2010: how many days, how the daily amount is set, and the employer's duties, as the Act writes them.",
    "risposta": ("<p>For a child born on or after 1 July 2026 the Paid Parental Leave Act gives up to <strong>{giorni} days of Parental Leave Pay</strong>, which the government describes as {settimane} weeks.[[plp_act,mw_bga_news]] "
                 "Each day is paid at {ore_giorno} times the hourly national minimum wage, which business.gov.au gives as {ora} from {dal}.[[mw_bga_pay]] <span data-nostro>{sintesi}</span> "
                 "The money comes from the government; an employer can be required to pass it on through payroll, and the super contribution on it is paid by the ATO.</p>"),
    "sezioni": [
        ("weeks", "How many weeks of Parental Leave Pay", [
            "The Act counts in days, not weeks. It calls them flexible PPL days and sets a maximum by the child's date of birth, the last step being <q>for a child born on or after 1 July 2026—130 flexible PPL days for the child</q>.[[plp_act]] "
            "Business.gov.au gives employers the same change in weeks: <q>Paid Parental Leave will increase to 26 weeks from 1 July 2026</q>.[[mw_bga_news]]",
            "{tabella_giorni}",
            "A parent with a partner cannot take the whole amount alone, subject to exceptions in the Act (section 31AB), which we do not set out. For them the Act sets a lower limit, {giorni_partner} days for a child born on or after 1 July 2026, and explains the gap: the difference "
            "<q>is reserved for other claimants</q>.[[plp_act]] In a couple, the days above that limit are there for the other parent.",
            "The days do not have to be taken in one block. <q>A day is a flexible PPL day for a child if the day occurs in the period that: (a) starts on the day the child is born; and (b) ends on the day before the child’s second birthday.</q>[[plp_act]] "
            "A day counts only if the parent is caring for the child and, in the Act's words, <q>is performing no more than one hour of paid work</q> on it."]),
        ("rate", "The daily rate, and where it comes from", [
            "Parental Leave Pay has no rate of its own. It borrows the national minimum wage: <q>The daily national minimum wage amount for a day is 7.6 times the amount of the national minimum wage (when expressed as a monetary amount per hour) set by a national minimum wage order that is in operation on that day</q>.[[plp_act]]",
            "The hourly figure we could read is the one on business.gov.au, {ora} from {dal}.[[mw_bga_pay,mw_bga_news]] <span data-nostro>{conto_giorno}</span> "
            "We found no rounding rule in the sections we read, and we could not read the Services Australia page that publishes the amount, so treat the cents as ours.[[plp_sa]]",
            "It is the same for everyone. The amount does not depend on what the parent earned before the birth: a part-timer and a manager are paid the same daily amount. An instalment is the sum of the daily amounts for the payable days in the pay period.[[plp_act]]",
            "The amount moves with the minimum wage. A new order comes into operation each 1 July, so days taken after that date are paid at the new figure even if the leave began before it; see <a href=\"/minimum-wage/\">the national minimum wage</a> for the current figure and the next change.",
            "Parental Leave Pay is taxable. The Act lets whoever pays it take tax out: <q>An employer or the Secretary (the payer ) may deduct an amount from an instalment that is payable to a person if the payer is required to withhold the amount</q> under the tax law.[[plp_act]] The amounts on this page are before tax."]),
        ("eligibility", "Income test and work test", [
            "Two tests decide whether a parent qualifies, and the government applies them, not the employer. The Act summarises the income test: <q>the person’s income for a particular income year must not be more than either the individual PPL income limit "
            "(which is $150,000 until 30 June 2021 and then indexed) or the family PPL income limit (which is $350,000 until 30 June 2024 and then indexed). If the person has a partner, their partner’s income is also counted towards the family PPL income limit.</q>[[plp_act]]",
            "Those two amounts are starting points, not today's limits. Both <q>are to be indexed under this Subdivision on 1 July each year</q>, and we could not read the indexed figures for the current year: the Services Australia website, where business.gov.au sends employers for this payment, "
            "closes the connection to our checking server.[[plp_act,plp_sa]] We therefore print only the starting amounts in the Act, {lim_ind} and {lim_fam}, and no current limit.",
            "The work test looks back before the birth. The parent needs a qualifying period <q>of 295 consecutive days</q> and, within it, <q>at least 330 hours of qualifying work</q>.[[plp_act]] "
            "The Act has separate rules for premature births, pregnancy complications and special circumstances, which we do not set out here.",
            "There is also a residency test, and the parent has to be caring for the child. An employer is not asked to check any of this: its part begins only when it is given notice of an employer determination."]),
        ("employer", "What the employer must do", [
            "The payment is funded by the government, but the Act can route it through the employer's payroll. Its overview says Parental Leave Pay <q>is paid by either the person’s employer (if it is for at least 40 consecutive flexible PPL days for a child that are week days) or the Secretary.</q>[[plp_act]] "
            "The Secretary is the Act's name for the government side of the scheme; business.gov.au sends employers to Services Australia for it.",
            "An employer becomes the payer only after the Secretary makes what the Act calls an employer determination. The conditions include that instalments are likely to be payable <q>for at least 40 consecutive flexible PPL days that are week days</q>, "
            "that the employee <q>has, or will have, been employed by the employer for at least 12 months</q> before the expected date of birth (or the birth itself, if it came later and the claim was made after it), that the employee is likely to be <q>an Australian - based employee of the employer during that period</q>, "
            "and that <q>the employer has an ABN</q>.[[plp_act]] No determination is made <q>if the person is receiving an income support payment</q>.",
            "<strong>Answer the notice.</strong> <q>Within 14 days after the date of the notice given under section 102, the employer must do one of the following: (a) give the Secretary a written notice (the acceptance notice ) that complies with section 104; "
            "(b) apply for a review of the employer determination</q>.[[plp_act]] The acceptance notice <q>must contain a declaration to the effect that the employer accepts the employer’s obligation to pay instalments to the person</q>, with the bank account for the funds and the pay cycle.",
            "<strong>Pay on the usual payday, once funded.</strong> <q>An employer must pay an instalment to a person on the payday for the instalment if: (a) the instalment is payable to the person; and (b) an employer determination is in force for the employer and the person on a day during the instalment period to which the instalment relates; "
            "and (c) as at the payroll cut - off for the instalment, the employer has been paid enough to fund the instalment.</q>[[plp_act]] The employer does not pay from its own money. Where the employee has a regular pay period, the instalment follows it: the payday "
            "<q>is the day on which the person would usually be paid</q>.",
            "<strong>Give a record and keep records.</strong> <q>An employer must, before the end of the next working day after paying an instalment to a person, give the person the information prescribed by the PPL rules</q>, and "
            "<q>An employer must make, and keep for 7 years, records of the kind prescribed by the PPL rules</q>.[[plp_act]] We did not read the PPL rules, so the content of the pay record is not listed here.",
            "<strong>Tell the Secretary when things change.</strong> The Act lists events to notify, among them where <q>the person performs more than one hour of paid work for the employer at any time during the person’s continuous flexible period for the child</q> "
            "or <q>the person ceases to be employed by the employer before the end of the person’s continuous flexible period for the child</q>.[[plp_act]]",
            "An employer who is not required to pay can choose to. <q>An employer may elect to pay instalments to one or more employees of the employer by giving the Secretary a notice</q>.[[plp_act]] "
            "Where no determination is made, the government pays the parent directly, for example where <q>the person is a contractor and so does not have an employer</q>."]),
        ("super", "Superannuation on Parental Leave Pay", [
            "For the births this page covers, from {dal}, super is paid on Parental Leave Pay, and the Act gives the job to the tax office, not to the employer. The compilation we read does not print the date from which the contribution first applied, so we say nothing about earlier births. <q>The Commissioner of Taxation works out the amount of the PPL superannuation contribution on the basis of the sum of all PPL funding amounts and instalments paid for the person during the income year multiplied by the SG charge percentage.</q>[[plp_act]]",
            "The SG charge percentage is the super guarantee rate, {sg}% for the current year in the Superannuation Guarantee (Administration) Act 1992; our <a href=\"/super-guarantee-rate/\">super guarantee rate</a> page quotes the section.[[super_rate_now]] "
            "Because the contribution is paid later than the payments themselves, <q>An interest component is then added to the amount of the contribution</q>.",
            "It goes straight to the fund: <q>The Commissioner of Taxation generally pays a PPL superannuation contribution (and any underpaid amounts) for a person to the trustee of a complying superannuation fund for crediting to an account of the person within that fund.</q>[[plp_act]] "
            "Nothing in the Chapter we read asks the employer to calculate or pay it, including when the employer is the one handing over the instalments.",
            "Whether an employer owes its own super guarantee contributions on Parental Leave Pay it passes on is a question for the super guarantee law, which we did not read for this page. "
            "Super on ordinary wages follows the deadlines on our <a href=\"/payday-super/\">Payday Super</a> page."]),
        ("leave", "Parental Leave Pay and leave from the employer", [
            "Parental Leave Pay is a payment, not a period of leave. The Act says so in its objects: <q>The financial support provided by this Act is intended to complement and supplement existing entitlements to paid or unpaid leave in connection with the birth or adoption of a child.</q>[[plp_act]]",
            "So three things can run side by side: unpaid parental leave under the National Employment Standards, any paid parental or maternity leave the employer gives under an agreement, a contract or a policy, and the government payment. "
            "We did not read the unpaid parental leave sections of the Fair Work Act for this page, and we print no figure for them.",
            "For the business, the change on 1 July 2026 is about time away, not cost. In the words of business.gov.au, <q>While the payments are government-funded, employers will need to manage longer periods of employee leave.</q>[[mw_bga_news]]"]),
        ("read", "What we read, and what we could not", [
            "The days, the tests and the employer duties on this page were read on {letto} in the Paid Parental Leave Act 2010 on the Federal Register of Legislation.[[plp_act]] The hourly figure and the weeks were read the same day on business.gov.au.[[mw_bga_pay,mw_bga_news]]",
            "Services Australia, where business.gov.au sends employers for this payment, and the Department of Social Services, which administers the Act, both close the connection to our checking server, so their pages were not read and are not quoted.[[plp_sa,plp_dss]] "
            "The national minimum wage order is on the website of the Fair Work Commission, which refuses our server as well.[[fw_fwc]] We do not work around such blocks. "
            "That is why this page has no current income limit, no published daily amount and no claim steps: for those, go to Services Australia."]),
    ],
}

PAGINE = {"minimum-wage": MINIMA, "parental-leave-pay": PARENTALE}
