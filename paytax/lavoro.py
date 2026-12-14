"""Redundancy pay, annual leave loading, casual loading (13/12/2026): calcoli di riferimento, copie JS e testi delle tre pagine.

Dati: dati/fair_work.json (tabelle delle sezioni 117 e 119 del Fair Work Act 2009, soglie, percentuali degli award, ognuna con la frase
della fonte). Fonti: dati/fonti.json, id fw_*. I calcoli sono scritti due volte, qui in Python (riferimento, usato per i risultati
stampati e per verifica.py) e nei tre blocchi JS copiati nelle pagine: verifica.py (6e) li confronta su una griglia di casi e rilegge le
tabelle dentro le frasi citate della legge.

Regole dei testi: le parti tra <q> sono parola per parola dentro una frase controllata della fonte; [[id]] diventa il rimando numerato;
ogni numero scritto fuori dalle <q> deve stare in una frase controllata delle fonti fw_* (verifica.py 6e); gli esempi calcolati da noi
stanno in blocchi data-nostro e vengono dalle funzioni qui sotto. Nessuna cifra fiscale: il sito dell'ATO non si legge (403).
"""
import json
import math
from pathlib import Path

DATI = json.loads((Path(__file__).resolve().parent / "dati" / "fair_work.json").read_text(encoding="utf-8"))
T119 = DATI["s119"]["righe"]
T117 = DATI["s117"]["righe"]
EXTRA = DATI["s117_extra"]
MIN_MESI = DATI["s121"]["min_mesi"]
SOGLIA_PICCOLA = DATI["s23"]["soglia"]
LOADING_FERIE = DATI["loading_ferie"]["default"]
LOADING_CASUAL = DATI["loading_casual"]["default"]
SETT_FERIE = DATI["s87"]["settimane"]
PERCORSI = ("redundancy-pay/", "annual-leave-loading/", "casual-loading/")


def anni_parola(n):
    return f"{n} year" if n == 1 else f"{n} years"


def sett_parola(n):
    return f"{n} week" if n == 1 else f"{n} weeks"


def etichetta_119(r):
    """Le parole della tabella della sezione 119(2)."""
    if r["a"] is None:
        return f"At least {anni_parola(r['da'])}"
    return f"At least {anni_parola(r['da'])} but less than {anni_parola(r['a'])}"


def etichetta_117(r):
    """Le parole della tabella della sezione 117(3)(a)."""
    if r["oltre"] is None:
        return f"Not more than {anni_parola(r['fino'])}"
    if r["fino"] is None:
        return f"More than {anni_parola(r['oltre'])}"
    return f"More than {anni_parola(r['oltre'])} but not more than {anni_parola(r['fino'])}"


# Dati passati al JS della pagina (stessa forma usata da redundancy()).
DATI_JS = {"t119": [{"da": r["da"], "settimane": r["settimane"], "etichetta": etichetta_119(r)} for r in T119],
           "t117": [{"fino_mesi": None if r["fino"] is None else r["fino"] * 12, "settimane": r["settimane"], "etichetta": etichetta_117(r)} for r in T117],
           "min_mesi": MIN_MESI, "eta_oltre": EXTRA["eta_oltre"], "extra_mesi": EXTRA["anni_min"] * 12, "extra_sett": EXTRA["settimane"]}


def redundancy(mesi, paga, eta, piccola, D=DATI_JS):
    """mesi: mesi interi di servizio continuo; paga: paga base settimanale; eta: anni compiuti; piccola: small business employer.
    Restituisce le settimane della sezione 119 (0 se esclusa dalla sezione 121), l'importo, il preavviso minimo della sezione 117."""
    anni = mesi // 12
    sett, riga = 0, -1
    if not piccola and mesi >= D["min_mesi"]:
        for i, r in enumerate(D["t119"]):
            if anni >= r["da"]:
                sett, riga = r["settimane"], i
    pre, riga_pre = 0, -1
    for i, r in enumerate(D["t117"]):
        if r["fino_mesi"] is None or mesi <= r["fino_mesi"]:
            pre, riga_pre = r["settimane"], i
            break
    # «over 45 years old»: chi ha compiuto 45 anni ha più di 45 anni dal giorno dopo il compleanno; il campo chiede l'età all'ultimo compleanno
    extra = D["extra_sett"] if (eta >= D["eta_oltre"] and mesi >= D["extra_mesi"]) else 0
    return {"settimane": sett, "riga": riga, "importo": sett * cent(paga), "preavviso": pre + extra, "riga_preavviso": riga_pre, "extra": extra}


# Tutti gli importi sono centesimi interi: si arrotonda a centesimi ogni grandezza (paga, base, loading, paga oraria) e poi si moltiplica o si somma.
def tondo(x):
    """Arrotonda a metà in su un numero di centesimi; le 12 cifre significative tolgono gli scarti binari (1.005 × 100 = 100.49999…). Uguale al JS."""
    return math.floor(float(f"{x:.12g}") + 0.5)


def cent(dollari):
    return tondo(dollari * 100)


def ferie(paga, settimane, pct):
    """Paga base settimanale (a centesimi) × settimane di ferie; il loading è la percentuale di quella somma. Importi in centesimi."""
    base = tondo(cent(paga) * settimane)
    load = tondo(base * pct / 100)
    return {"base": base, "loading": load, "totale": base + load}


def casual(base, pct, ore):
    """Paga oraria base → paga oraria casual con il loading (tutte e due a centesimi); totale per le ore indicate. Importi in centesimi."""
    b = cent(base)
    extra = tondo(b * pct / 100)
    orario = b + extra
    return {"extra": extra, "orario": orario, "totale": tondo(orario * ore)}


def soldi(c):
    """Centesimi interi -> $1,234.50 (uguale al JS)."""
    return f"${c // 100:,}.{c % 100:02d}"


def num(x):
    """17.5 -> «17.5», 25.0 -> «25» (uguale al JS String(x))."""
    return f"{x:g}"


# ------------------------------------------------------------------ risultati stampati (stessa forma del JS)
def html_redundancy(anni, mesi_extra, paga, eta, piccola):
    mesi = anni * 12 + mesi_extra
    r = redundancy(mesi, paga, eta, piccola)
    if piccola:
        perche = ("Small business employer: section 121 removes redundancy pay under the Act, unless the insolvency exception applies. "
                  "Check the award or agreement, which can add redundancy pay for small employers.")
    elif mesi < MIN_MESI:
        perche = "Less than 12 months of continuous service: no redundancy pay under the Act."
    else:
        perche = f"Section 119 table: {DATI_JS['t119'][r['riga']]['etichetta']} = {sett_parola(r['settimane'])}, at the weekly base rate entered."
    nota = f"Section 117 table: {DATI_JS['t117'][r['riga_preavviso']]['etichetta']} = {sett_parola(r['preavviso'] - r['extra'])}"
    if r["extra"]:
        nota += ", plus 1 week because the employee is over 45 with at least 2 years of service"
    nota += ". Paid in lieu, notice is at the full rate of pay, which this calculator does not work out."
    out = (f'<div class="tot"><div class="main"><span>Redundancy pay under the Act</span><b>{soldi(r["importo"])}</b></div>'
           f'<div><span>Redundancy pay period</span><b>{sett_parola(r["settimane"])}</b></div>'
           f'<div><span>Minimum notice</span><b>{sett_parola(r["preavviso"])}</b></div></div>'
           f'<p class="small">{perche}</p><p class="small">{nota}</p>')
    if eta == EXTRA["eta_oltre"]:
        out += ('<p class="small">Age 45 at last birthday: the Act says “over 45 years old”, and an employee who has turned 45 is past that age, so the extra week is counted. '
                'Only on the day of the 45th birthday itself is the point arguable.</p>')
    servizio = anni_parola(anni) + (f" and {mesi_extra} {'month' if mesi_extra == 1 else 'months'}" if mesi_extra else "")
    out += (f'<p class="small">{servizio} of continuous service, age {eta}, {"fewer than 15 employees" if piccola else "15 or more employees"}. '
            'Minimums in the Fair Work Act 2009; an award, agreement or contract can give more.</p>')
    return out


def html_ferie(paga, settimane, pct):
    r = ferie(paga, settimane, pct)
    return (f'<div class="tot"><div class="main"><span>Leave pay with loading</span><b>{soldi(r["totale"])}</b></div>'
            f'<div><span>Base pay for the leave</span><b>{soldi(r["base"])}</b></div>'
            f'<div><span>Leave loading</span><b>{soldi(r["loading"])}</b></div></div>'
            f'<p class="small">{soldi(cent(paga))} a week × {num(settimane)} {"week" if settimane == 1 else "weeks"} = {soldi(r["base"])}; loading {num(pct)}% of that = {soldi(r["loading"])}.</p>'
            '<p class="small">The percentage method only. Where an award pays the greater of the loading and the penalty rates the employee would have earned, compare the two.</p>')


def html_casual(base, pct, ore):
    r = casual(base, pct, ore)
    return (f'<div class="tot"><div class="main"><span>Casual hourly rate</span><b>{soldi(r["orario"])}</b></div>'
            f'<div><span>Loading per hour</span><b>{soldi(r["extra"])}</b></div>'
            f'<div><span>Pay for {num(ore)} {"hour" if ore == 1 else "hours"}</span><b>{soldi(r["totale"])}</b></div></div>'
            f'<p class="small">{soldi(cent(base))} an hour + {num(pct)}% = {soldi(r["orario"])} an hour for ordinary hours.</p>'
            '<p class="small">Overtime, weekend and public holiday rates for casuals are set by each award, and are not worked out here.</p>')


# ------------------------------------------------------------------ copie JS (verifica.py estrae le funzioni tra i segni e le confronta)
JS_COMUNE = ("function fwTondo(x){return Math.floor(Number(x.toPrecision(12))+0.5);}function fwCent(d){return fwTondo(d*100);}"
             "function fwSoldi(c){var d=String(Math.floor(c/100)),r=c%100;return '$'+d.replace(/\\B(?=(\\d{3})+(?!\\d))/g,',')+'.'+(r<10?'0':'')+r;}"
             "function fwNum(f,n,a,b,d){var v=parseFloat(f.elements[n].value);if(isNaN(v))v=d;return Math.max(a,Math.min(b,v));}"
             "function fwInt(f,n,a,b,d){var v=parseInt(f.elements[n].value,10);if(isNaN(v))v=d;return Math.max(a,Math.min(b,v));}"
             "function fwSett(n){return n+(n===1?' week':' weeks');}")

JS_REDUNDANCY = """(function(){var f=document.querySelector('[data-fw-red]');if(!f)return;var D=JSON.parse(document.getElementById('fw-red-dati').textContent);
""" + JS_COMUNE + """
/*fw-red-inizio*/function fwRed(D,mesi,paga,eta,piccola){var anni=Math.floor(mesi/12),sett=0,riga=-1,i;if(!piccola&&mesi>=D.min_mesi){for(i=0;i<D.t119.length;i++){if(anni>=D.t119[i].da){sett=D.t119[i].settimane;riga=i;}}}var pre=0,rp=-1;for(i=0;i<D.t117.length;i++){if(D.t117[i].fino_mesi===null||mesi<=D.t117[i].fino_mesi){pre=D.t117[i].settimane;rp=i;break;}}var extra=(eta>=D.eta_oltre&&mesi>=D.extra_mesi)?D.extra_sett:0;return{settimane:sett,riga:riga,importo:sett*fwCent(paga),preavviso:pre+extra,riga_preavviso:rp,extra:extra};}/*fw-red-fine*/
var out=f.querySelector('[data-fw-out]');
function render(){var a=fwInt(f,'anni',0,60,0),m=fwInt(f,'mesi',0,11,0),paga=fwNum(f,'paga',0,1000000,0),eta=fwInt(f,'eta',14,100,40),piccola=f.elements.dimensione.value==='piccola',mesi=a*12+m,r=fwRed(D,mesi,paga,eta,piccola),perche;
if(piccola){perche='Small business employer: section 121 removes redundancy pay under the Act, unless the insolvency exception applies. Check the award or agreement, which can add redundancy pay for small employers.';}
else if(mesi<D.min_mesi){perche='Less than 12 months of continuous service: no redundancy pay under the Act.';}
else{perche='Section 119 table: '+D.t119[r.riga].etichetta+' = '+fwSett(r.settimane)+', at the weekly base rate entered.';}
var nota='Section 117 table: '+D.t117[r.riga_preavviso].etichetta+' = '+fwSett(r.preavviso-r.extra);
if(r.extra){nota+=', plus 1 week because the employee is over 45 with at least 2 years of service';}
nota+='. Paid in lieu, notice is at the full rate of pay, which this calculator does not work out.';
var h='<div class="tot"><div class="main"><span>Redundancy pay under the Act</span><b>'+fwSoldi(r.importo)+'</b></div><div><span>Redundancy pay period</span><b>'+fwSett(r.settimane)+'</b></div><div><span>Minimum notice</span><b>'+fwSett(r.preavviso)+'</b></div></div><p class="small">'+perche+'</p><p class="small">'+nota+'</p>';
if(eta===D.eta_oltre){h+='<p class="small">Age 45 at last birthday: the Act says “over 45 years old”, and an employee who has turned 45 is past that age, so the extra week is counted. Only on the day of the 45th birthday itself is the point arguable.</p>';}
h+='<p class="small">'+a+(a===1?' year':' years')+(m?' and '+m+(m===1?' month':' months'):'')+' of continuous service, age '+eta+', '+(piccola?'fewer than 15 employees':'15 or more employees')+'. Minimums in the Fair Work Act 2009; an award, agreement or contract can give more.</p>';
out.innerHTML=h;}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});})();"""

JS_FERIE = """(function(){var f=document.querySelector('[data-fw-all]');if(!f)return;
""" + JS_COMUNE + """
/*fw-all-inizio*/function fwAll(paga,settimane,pct){var base=fwTondo(fwCent(paga)*settimane),load=fwTondo(base*pct/100);return{base:base,loading:load,totale:base+load};}/*fw-all-fine*/
var out=f.querySelector('[data-fw-out]');
function render(){var paga=fwNum(f,'paga',0,1000000,0),s=fwNum(f,'settimane',0,52,0),p=fwNum(f,'pct',0,200,0),r=fwAll(paga,s,p);
out.innerHTML='<div class="tot"><div class="main"><span>Leave pay with loading</span><b>'+fwSoldi(r.totale)+'</b></div><div><span>Base pay for the leave</span><b>'+fwSoldi(r.base)+'</b></div><div><span>Leave loading</span><b>'+fwSoldi(r.loading)+'</b></div></div>'+
'<p class="small">'+fwSoldi(fwCent(paga))+' a week × '+s+(s===1?' week':' weeks')+' = '+fwSoldi(r.base)+'; loading '+p+'% of that = '+fwSoldi(r.loading)+'.</p>'+
'<p class="small">The percentage method only. Where an award pays the greater of the loading and the penalty rates the employee would have earned, compare the two.</p>';}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});})();"""

JS_CASUAL = """(function(){var f=document.querySelector('[data-fw-cas]');if(!f)return;
""" + JS_COMUNE + """
/*fw-cas-inizio*/function fwCas(base,pct,ore){var b=fwCent(base),extra=fwTondo(b*pct/100),orario=b+extra;return{extra:extra,orario:orario,totale:fwTondo(orario*ore)};}/*fw-cas-fine*/
var out=f.querySelector('[data-fw-out]');
function render(){var b=fwNum(f,'base',0,100000,0),p=fwNum(f,'pct',0,200,0),o=fwNum(f,'ore',0,168,0),r=fwCas(b,p,o);
out.innerHTML='<div class="tot"><div class="main"><span>Casual hourly rate</span><b>'+fwSoldi(r.orario)+'</b></div><div><span>Loading per hour</span><b>'+fwSoldi(r.extra)+'</b></div><div><span>Pay for '+o+(o===1?' hour':' hours')+'</span><b>'+fwSoldi(r.totale)+'</b></div></div>'+
'<p class="small">'+fwSoldi(fwCent(b))+' an hour + '+p+'% = '+fwSoldi(r.orario)+' an hour for ordinary hours.</p>'+
'<p class="small">Overtime, weekend and public holiday rates for casuals are set by each award, and are not worked out here.</p>';}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});})();"""

# valori iniziali dei tre calcolatori (il risultato stampato nella pagina è calcolato con questi)
INIZIO_RED = {"anni": 5, "mesi": 0, "paga": 1200, "eta": 40, "piccola": False}
INIZIO_FERIE = {"paga": 1200, "settimane": SETT_FERIE, "pct": LOADING_FERIE}
INIZIO_CASUAL = {"base": 30, "pct": LOADING_CASUAL, "ore": 20}

AVVISO = ("<strong>General information, not legal or workplace advice.</strong> These are the minimum rules of the Fair Work Act 2009 as we read them in the compilation linked on this page, "
          "and the clauses of the modern awards named here. An award, an enterprise agreement or a contract can give more than the Act, and this site cannot tell which instrument covers a given job, "
          "whether service is continuous, or whether the facts of a termination meet the Act's tests. Before paying or claiming, read the instrument that covers the employment and ask the Fair Work Ombudsman or a workplace adviser.")

LEGGE = "Fair Work Act 2009, Compilation No. 73 (in force from 7 July 2026)"

# ------------------------------------------------------------------ /redundancy-pay/
REDUNDANCY = {
    "titolo": "Redundancy Pay Australia: Payment Table and Calculator",
    "h1": "Redundancy pay in Australia: the payment table, who is excluded, and a calculator",
    "descrizione": "Redundancy pay in Australia: the Fair Work Act table of redundancy payments by years of service, who is excluded, notice of termination and a calculator.",
    "sub": "The redundancy pay and notice tables of the National Employment Standards, quoted from the Fair Work Act 2009, with the exclusions as the Act writes them.",
    "risposta": ("<p>Under the National Employment Standards an employee whose job is made redundant is paid <strong>between 4 and 16 weeks of redundancy pay</strong> at the base rate, "
                 "set by years of continuous service; from 10 years the Act gives 12 weeks. The Act gives nothing before 12 months of service, nothing to a casual employee and, "
                 "apart from one insolvency case, nothing where the employer has fewer than 15 employees.[[fw_act_term]]</p>"),
    "sezioni": [
        ("table", "Redundancy payment table: weeks of pay by years of service", [
            "Redundancy pay is one of the National Employment Standards, the minimum conditions written into the Fair Work Act 2009. The amount is fixed by a table in section 119, and the Act introduces it in one sentence: "
            "<q>The amount of the redundancy pay equals the total amount payable to the employee for the redundancy pay period worked out using the following table at the employee’s base rate of pay for his or her ordinary hours of work</q>.[[fw_act_term]] "
            "The table below repeats the ten rows of that section in the Act's own words.",
            "{tabella119}",
            "Two things in the table surprise people. The steps are uneven: the second year adds two weeks, the third adds one. And the last row is lower than the one before it: 16 weeks for an employee with nine years, 12 weeks from ten years on. "
            "That is how the section is printed in the compilation we read; it is not a slip on this page. The section does not explain the drop. What we can say from our own reading of the state laws is that ten years is the point at which "
            "<a href=\"/long-service-leave/\">long service leave</a> is reached in four of the five states we could read.",
            "Only completed years move an employee down the table. Someone with four years and eleven months is still in the row for at least 4 years but less than 5 years."]),
        ("when", "When redundancy pay is owed", [
            "The entitlement has two triggers, and the Act puts both in a single subsection: <q>An employee is entitled to be paid redundancy pay by the employer if the employee’s employment is terminated: (a) at the employer’s initiative because the employer no longer requires the job done by the employee to be done by anyone, "
            "except where this is due to the ordinary and customary turnover of labour; or (b) because of the insolvency or bankruptcy of the employer.</q>[[fw_act_term]]",
            "The first trigger is about the job, not the person. If the work still has to be done and someone else is hired to do it, the test in paragraph (a) is not met. The words about <q>the ordinary and customary turnover of labour</q> "
            "take out businesses where jobs ending is a normal part of how the work is organised; whether that applies is a question of fact that this page cannot answer for a given workplace.",
            "The pay is worked out on the base rate for ordinary hours. The Act defines the base rate as the rate for ordinary hours <q>but not including any of the following</q>, and the list that follows takes out bonuses and, in its words, "
            "<q>(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.</q>[[fw_act_term]] An employee who usually earns shift penalties or allowances is therefore paid redundancy pay on a lower weekly figure than a normal pay slip shows.",
            "The Act covers what it calls national system employees. Most private sector employment in Australia falls inside it, but not all: the Western Australian Government, for one, says that "
            "<q>Two systems of employment law operate for the private sector in Western Australia, the state industrial relations system and the national fair work system.</q>[[ph_wa]] An employee in a state system looks to that state's rules, not to this table."]),
        ("excluded", "Who is excluded from redundancy pay", [
            "The Act takes employees out of redundancy pay in three places, and it helps to keep them apart.",
            "<strong>Section 121: short service and small business.</strong> <q>Section 119 does not apply to the termination of an employee’s employment if, immediately before the time of the termination, or at the time when the person was given notice of the termination as described in subsection 117(1) (whichever happened first): "
            "(a) the employee’s period of continuous service with the employer (other than periods of employment as a casual employee of the employer) is less than 12 months; or (b) the employer is a small business employer.</q>[[fw_act_term]] "
            "Both tests are applied at the earlier of two moments, the notice or the termination, so service that builds up during the notice period does not rescue a claim.",
            "<strong>Section 123(1): employees outside the whole Division.</strong> Notice of termination and redundancy pay sit in the same Division, and that Division <q>does not apply to any of the following employees: (a) an employee employed for a specified period of time, for a specified task, or for the duration of a specified season; "
            "(b) an employee whose employment is terminated because of serious misconduct; (c) a casual employee; (d) an employee (other than an apprentice) to whom a training arrangement applies and whose employment is for a specified period of time or is, for any reason, limited to the duration of the training arrangement; "
            "(e) an employee prescribed by the regulations as an employee to whom this Division does not apply.</q>[[fw_act_term]] There is a guard against misuse of the first item: it <q>does not prevent this Division from applying to an employee if a substantial reason for employing the employee as described in that paragraph was to avoid the application of this Division.</q>",
            "<strong>Section 123(4): outside redundancy pay only.</strong> Apprentices keep their right to notice but have no redundancy pay under the Act. The same goes for an employee covered by a redundancy scheme written for one industry in a modern award: that scheme applies in place of the table.[[fw_act_term]] "
            "We did not read the regulations made under these sections, so any class of employee they add is not listed here.",
            "<strong>Section 122: a new employer takes over.</strong> When a business changes hands and the new employer recognises the employee's past service, the old employer owes no redundancy pay. An employee who turns down an offer from the new employer can also lose it, where the offer "
            "<q>is on terms and conditions substantially similar to, and, considered on an overall basis, no less favourable than, the employee’s terms and conditions of employment with the first employer immediately before the termination</q> and recognises past service. "
            "The Fair Work Commission can step in: <q>If the FWC is satisfied that subsection (3) operates unfairly to the employee, the FWC may order the first employer to pay the employee a specified amount of redundancy pay</q>.[[fw_act_term]]",
            "A modern award can narrow the entitlement further, because <q>A modern award may include a term specifying other situations in which section 119 does not apply to the termination of an employee’s employment.</q>[[fw_act_term]]"]),
        ("small-business", "Small business employers: how the 15 employees are counted", [
            "The small business exclusion turns on a head count, and the Act says how to do it. The definition: <q>A national system employer is a small business employer at a particular time if the employer employs fewer than 15 employees at that time.</q>[[fw_act_term]] "
            "It is a count of people, not of full-time equivalents: the section speaks of employees, and makes no allowance for hours.",
            "Who goes into the count is set out next: <q>(a) subject to paragraph (b), all employees employed by the employer at that time are to be counted; and (b) a casual employee is not to be counted unless, at that time, the employee is a regular casual employee of the employer.</q> "
            "A regular casual is one who <q>has been employed by the employer on a regular and systematic basis</q>.[[fw_act_term]] So part-timers count as one each, a casual with a steady roster counts, and a casual called in now and then does not.",
            "Two more rules stop the count being arranged to suit. Related companies are added together: <q>For the purpose of calculating the number of employees employed by the employer at a particular time, associated entities are taken to be one entity.</q> "
            "And the people being dismissed are still in the count: <q>the employees that are to be counted include (subject to paragraph (2)(b)): (a) the employee who is being dismissed or whose employment is being terminated; and (b) any other employee of the employer who is also being dismissed or whose employment is also being terminated.</q>[[fw_act_term]] "
            "An employer with sixteen staff that retrenches three at once is counted at sixteen, not thirteen.",
            "There is one case where a small business employer does pay. It concerns a business that shrank below the threshold by shedding staff on its way to insolvency. The Act opens the rule like this: "
            "<q>Despite subsection (1), an employee whose employment is terminated is entitled to be paid redundancy pay in accordance with this Division if: (a) at the time of the termination, section 119 did not apply to the termination because the employer was a small business employer; and (b) the employer is bankrupt or in liquidation (other than only because of a members’ voluntary winding up); and (c) the employer is a small business employer because the employment of one or more employees was terminated;</q> "
            "and then limits which earlier terminations count: those within 6 months before the insolvency, or those that were, in the Act's words, <q>due to the insolvency of the employer</q>.[[fw_act_term]]",
            "An award can also reach small employers. The Manufacturing and Associated Industries and Occupations Award 2020 says of itself: <q>Clause 46.4 supplements the NES by providing redundancy pay for some employees of a small business employer.</q>[[fw_award_manufacturing]] "
            "That clause is limited to a group it calls furnishing employees. We print none of its amounts: an employer in that position has to read the clause."]),
        ("variation", "Section 120: when the Fair Work Commission can reduce redundancy pay", [
            "An employer cannot decide for itself to pay less than the table. It has to apply to the Fair Work Commission, and only in two situations: where <q>(a) an employee is entitled to be paid an amount of redundancy pay by the employer because of section 119; and (b) the employer: (i) obtains other acceptable employment for the employee; or (ii) cannot pay the amount.</q>[[fw_act_term]]",
            "What the Commission can then do is stated in one line: <q>On application by the employer, the FWC may determine that the amount of redundancy pay is reduced to a specified amount (which may be nil) that the FWC considers appropriate.</q> "
            "If it does, <q>The amount of redundancy pay to which the employee is entitled under section 119 is the reduced amount specified in the determination.</q>[[fw_act_term]]",
            "The section gives no formula and no scale. It does not say what makes other employment acceptable or how inability to pay is shown, and we do not guess at what the Commission would decide on any set of facts. "
            "The practical points are the ones the words carry: the application is the employer's to make, the reduction can go all the way to nothing, and until there is a determination the amount in the table is the amount owed."]),
        ("notice", "Notice of termination: the section 117 table", [
            "Notice is a separate entitlement from redundancy pay, and an employee made redundant is usually owed both. The starting rule: <q>An employer must not terminate an employee’s employment unless the employer has given the employee written notice of the day of the termination (which cannot be before the day the notice is given).</q>[[fw_act_term]] "
            "The minimum length of that notice comes from a second table.",
            "{tabella117}",
            "After the table comes an addition for older employees with some service: <q>then increase the period by 1 week if the employee is over 45 years old and has completed at least 2 years of continuous service with the employer at the end of the day the notice is given.</q>[[fw_act_term]] "
            "The longest minimum notice in the Act is therefore five weeks.",
            "The employer can pay instead of having the employee work the notice, but the rate is different from the one used for redundancy pay. The payment has to be <q>at the full rate of pay for the hours the employee would have worked had the employment continued until the end of the minimum period of notice</q>. "
            "The full rate is defined as the rate <q>payable to the employee, including all the following</q>: bonuses, loadings, allowances, overtime and penalty rates.[[fw_act_term]] Notice paid in lieu is on what the employee would really have earned; redundancy pay is on the bare base rate.",
            "The small business exclusion does not touch notice. Section 121 switches off section 119 only, so an employer with five staff still has to give the notice in this table. "
            "The employees left out of notice are the ones in section 123(1) quoted above, plus a few named groups such as <q>a daily hire employee working in the building and construction industry</q>.[[fw_act_term]]"]),
        ("service", "Continuous service: what counts", [
            "Both tables run on continuous service with the employer, and both leave out time worked as a casual: <q>A reference in this section to continuous service with the employer does not include periods of employment as a casual employee of the employer.</q>[[fw_act_term]] "
            "Someone who was a casual for three years and then permanent for two is in the two-year rows.",
            "For redundancy pay, some periods neither count nor break the service. The Act lists them: <q>The following periods do not count as service: (a) any period of unauthorised absence; (b) any period of unpaid leave or unpaid authorised absence, other than:</q> "
            "a short list of exceptions that includes community service leave and stand down. The effect is spelled out: <q>An excluded period does not break a national system employee’s continuous service with his or her national system employer, but does not count towards the length of the employee’s continuous service.</q>[[fw_act_term]] "
            "Six months of unpaid leave pushes each anniversary back by six months.",
            "For notice the Act uses a narrower list. There, service <q>does not include: (i) any period of unauthorised absence; or (ii) any other period of a kind prescribed by the regulations</q>, so unpaid leave that was authorised counts towards the notice table even though it does not count towards the redundancy table.[[fw_act_term]] "
            "The calculator on this page takes one figure for both; where the two differ, run it twice."]),
        ("more", "Awards, agreements and contracts can give more", [
            "Everything above is a floor. The Act describes the National Employment Standards as <q>minimum standards that apply to the employment of employees which cannot be displaced</q>, and lets awards and agreements add to them with <q>terms that supplement the National Employment Standards</q>, "
            "provided the result <q>is not detrimental to an employee in any respect</q>.[[fw_act_term]]",
            "Five of the six modern awards we read simply point back to the Act. The General Retail Industry Award 2020 does it in a note: <q>Redundancy pay is provided for in the NES</q>.[[fw_award_retail]] The sixth adds something, as the manufacturing clause for small employers shows. "
            "An enterprise agreement or an employment contract can carry its own redundancy scale, and where it is more generous it is what the employee is owed. We print no award, agreement or contract figure for redundancy pay, because each instrument has to be read for itself.",
            "Redundancy pay is rarely the only item in a final pay. Untaken annual leave is paid out, in some awards with <a href=\"/annual-leave-loading/\">annual leave loading</a>; long service leave may be due under <a href=\"/long-service-leave/\">the state rules</a>; "
            "and a casual, who gets neither notice nor redundancy pay under the Act, has been paid a <a href=\"/casual-loading/\">casual loading</a> on each hour instead."]),
        ("tax", "Tax on a redundancy payment", [
            "How a redundancy payment is taxed is set by the ATO; we could not read its page, because the ATO website refuses our checking server, so we print no tax-free amount, cap or rate here.[[fw_ato_redundancy]] "
            "Take the figures for the current income year from <a href=\"{ato_url}\" rel=\"noopener\">the address we have for the ATO page, which we could not open</a>, or from a registered tax agent.",
            "The amounts in the table and the calculator on this page are gross, before any tax is withheld. Whether a termination payment counts as wages for state payroll tax is a separate question, decided by each state's payroll tax law, and this page does not cover it."]),
    ],
}

# ------------------------------------------------------------------ /annual-leave-loading/
FERIE = {
    "titolo": "Annual Leave Loading: What It Is, Who Gets It, Calculator",
    "h1": "Annual leave loading: what it is, who is entitled to it, and how to work it out",
    "descrizione": "What annual leave loading is, why the National Employment Standards do not require it, the 17.5% clause in five modern awards, and a calculator.",
    "sub": "What the Fair Work Act says about pay during annual leave, where the loading comes from, and the wording of the clause in five modern awards.",
    "risposta": ("<p>Annual leave loading is an extra payment on top of base pay for the time an employee is on annual leave. <strong>The National Employment Standards do not require it</strong>: "
                 "they give 4 weeks of paid annual leave a year, paid at the base rate. The loading comes from a modern award, an enterprise agreement or a contract. "
                 "In each of the five modern awards we read it is 17.5%, in three of them with a penalty-rate alternative.[[fw_act_leave,fw_award_retail,fw_award_clerks,fw_award_fastfood,fw_award_hospitality,fw_award_misc]]</p>"),
    "sezioni": [
        ("what", "What annual leave loading is", [
            "An employee on annual leave is paid for the ordinary hours they would have worked. Under the Act that payment is at the base rate, and the base rate is a stripped-down figure: the rate for ordinary hours <q>but not including any of the following</q>, "
            "a list that ends with <q>(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.</q>[[fw_act_leave]] "
            "For someone whose normal week includes weekend penalties, shift rates or allowances, a week of leave at the base rate is a pay cut.",
            "Leave loading is the extra amount an award, agreement or contract adds for the period of leave. In the five awards we read it is written as a percentage and is owed for the period of leave, not spread across the year, "
            "so on those awards it is a separate amount in the pay for the weeks of leave."]),
        ("nes", "What the National Employment Standards give: 4 weeks at the base rate", [
            "Annual leave itself is in sections 86 to 94 of the Fair Work Act 2009. The entitlement: <q>For each year of service with an employer (other than periods of employment as a casual employee of the employer), an employee is entitled to: (a) 4 weeks of paid annual leave; or (b) 5 weeks of paid annual leave</q> "
            "for some shiftworkers, the first group being those for whom <q>a modern award applies to the employee and defines or describes the employee as a shiftworker for the purposes of the National Employment Standards</q>.[[fw_act_leave]]",
            "The leave builds up as the year goes: <q>An employee’s entitlement to paid annual leave accrues progressively during a year of service (other than periods of employment as a casual employee of the employer) according to the employee’s ordinary hours of work, and accumulates from year to year.</q> "
            "A part-timer therefore accrues four of their own weeks, not four full-time weeks.[[fw_act_leave]]",
            "The payment rule is one sentence: <q>If, in accordance with this Division, an employee takes a period of paid annual leave, the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work in the period.</q>[[fw_act_leave]] "
            "We read the whole Division. The word loading does not appear in it. An employer whose staff are covered by no award, no agreement and no contract term on the point owes annual leave at the base rate and nothing more."]),
        ("where", "Where the loading comes from", [
            "The Act leaves room for it in two places. In the list of what a modern award may deal with it names <q>leave, leave loadings and arrangements for taking leave</q>. "
            "And in the section on how awards and agreements sit with the National Employment Standards, it gives as an example of a permitted extra a term <q>that provide for an employee to be paid for taking a period of paid annual leave or paid/personal carer’s leave at a rate of pay that is higher than the employee’s base rate of pay (which is the rate required by sections 90 and 99)</q>.[[fw_act_leave]]",
            "So the loading has three possible homes. A modern award covering the industry or occupation may require it. An enterprise agreement may set its own figure or fold the loading into a higher hourly rate. "
            "An employment contract may promise it to an employee who has no award or agreement. Which of these applies to a given job is the first thing to find out, because the Act itself will not supply the answer."]),
        ("awards", "The loading clause in five modern awards", [
            "We read five modern awards on the Fair Work Ombudsman's awards site. All five require a loading, all five use the same percentage, and they differ in what the percentage is compared with.",
            "{tabella_ferie}",
            "In the retail, clerks and fast food awards the loading is a comparison, not a flat add-on. The employer works out 17.5% of the minimum rate for the hours of leave, sets it against an amount based on the penalty rates the award gives for those hours, and pays the greater of the two. "
            "An employee rostered mostly on weekends can be owed more than the percentage. The fast food award limits the comparison to weekends, in the words <q>the relevant weekend penalty amounts payable to the employee for all ordinary hours they would have worked on a weekend if they were not on leave during the period</q>.[[fw_award_fastfood]]",
            "The hospitality award is the simple case, a loading <q>on the amount payable to the employee under the NES for a period of paid annual leave</q>.[[fw_award_hospitality]] The Miscellaneous Award 2020 has its own comparison: "
            "the loading is paid <q>in addition to the payment required by the NES or the ordinary pay they would have received for the period of the leave, whichever is the greater</q>.[[fw_award_misc]]",
            "Notice the base in three of the clauses: the award's minimum hourly rate. An employee paid above the award still gets leave at their own higher rate, as the Miscellaneous Award notes: "
            "<q>Where an employee is receiving over-award payments such that the employee’s base rate of pay is higher than the rate specified under this award, the employee is entitled to receive the higher rate while on a period of paid annual leave</q>.[[fw_award_misc]] "
            "Whether the loading is then worked out on the award rate or the higher rate depends on the wording of the award and the contract.",
            "These are five awards, read on the date shown in the sources. Other awards have their own clause, and some may have none: the figure on this page is what these five say, not a rule for every job."]),
        ("who", "Who is entitled to annual leave loading", [
            "An employee is entitled to the loading if the instrument that covers them says so. In practice that means a full-time or part-time employee covered by a modern award with a loading clause, by an enterprise agreement that provides one, or by a contract that promises one.",
            "Casual employees are not, because they have no annual leave to load. The annual leave Division opens with the words <q>This Division applies to employees, other than casual employees.</q>[[fw_act_leave]] "
            "A casual is paid a <a href=\"/casual-loading/\">casual loading</a> on each hour instead.",
            "Employees with no award and no agreement are entitled to it only if their contract gives it. A contract can also say that a salary already takes leave loading into account. "
            "Whether a clause like that is effective for an employee who is in fact covered by an award is a legal question outside what we have read."]),
        ("ending", "Leave loading when employment ends", [
            "Untaken annual leave is paid out when a job ends, whatever the reason. The Act sets the amount by reference to what the leave would have cost if taken: "
            "<q>If, when the employment of an employee ends, the employee has a period of untaken paid annual leave, the employer must pay the employee the amount that would have been payable to the employee had the employee taken that period of leave.</q>[[fw_act_leave]]",
            "As we read that sentence, an employee who would have received a loading on the leave if they had taken it is owed the loading on the payout as well. The hospitality award removes any doubt for its own employees: "
            "its loading applies to a period of paid annual leave <q>including a period of untaken paid annual leave when the employment of the employee ends</q>.[[fw_award_hospitality]] "
            "For other instruments, read the clause before a final pay is run. The same final pay may include <a href=\"/redundancy-pay/\">redundancy pay and notice</a>.",
            "Cashing out leave during employment follows the same logic. Where an award or agreement allows it, <q>the employee must be paid at least the full amount that would have been payable to the employee had the employee taken the leave that the employee has forgone</q>, "
            "and the cashing out cannot leave the employee with a balance <q>less than 4 weeks</q>.[[fw_act_leave]]",
            "An employee with no award and no agreement can cash out too, under section 94. <q>An employer and an award/agreement free employee may agree to the employee cashing out a particular amount of the employee’s accrued paid annual leave.</q> "
            "The floor is the same, since they <q>must not agree to the employee cashing out an amount of paid annual leave if the agreement would result in the employee’s remaining accrued entitlement to paid annual leave being less than 4 weeks</q>, "
            "and the paperwork is strict: <q>Each agreement to cash out a particular amount of paid annual leave must be a separate agreement in writing.</q>[[fw_act_leave]]"]),
        ("calculating", "Working it out, and what the calculator leaves aside", [
            "The percentage method is short. Take the base pay for the ordinary hours of the leave, multiply by the loading percentage, and add the result to the base pay. "
            "<span data-nostro>{esempio_ferie}</span>",
            "The calculator above does exactly that and nothing else. It does not run the penalty-rate comparison that three of the five awards require, because that depends on the roster the employee would have worked. "
            "It does not know whether the loading in a given instrument is taken on the award minimum or on the employee's actual rate. And it treats the weeks as whole pay weeks: for part of a week, enter a decimal.",
            "Two related rules sit on other pages of this site. A public holiday that falls inside a period of annual leave is not annual leave, in the Act's words <q>the employee is taken not to be on paid annual leave on that public holiday</q>,[[ph_fwa]] "
            "so, as we read it, no leave loading is due for that day; the dates are on <a href=\"/public-holidays/\">public holidays by state</a>. And <a href=\"/long-service-leave/\">long service leave</a> is a state entitlement with its own pay rules; "
            "as we read it, a clause about annual leave loading does not reach long service leave unless the instrument says so."]),
    ],
}

# ------------------------------------------------------------------ /casual-loading/
CASUAL = {
    "titolo": "Casual Loading: What It Is, the 25% Rate and a Calculator",
    "h1": "Casual loading: what it is, the 25% in modern awards, and a calculator",
    "descrizione": "What casual loading is, the 25% rate in six modern awards, how the Fair Work Act defines a casual employee, employee choice, and a calculator.",
    "sub": "The casual loading clauses of six modern awards, the definition of a casual employee in the Fair Work Act 2009, and the rules for moving to permanent work.",
    "risposta": ("<p>Casual loading is a percentage added to a casual employee's hourly rate, paid in place of entitlements that casuals do not get, such as paid annual leave. "
                 "<strong>In all six modern awards we read it is 25%</strong> for ordinary hours, with one small group on a different figure. The Fair Work Act does not set the percentage: "
                 "awards and agreements do, and for employees with neither, the national minimum wage order of the Fair Work Commission.[[fw_award_retail,fw_act_casual,fw_act_wages]]</p>"),
    "sezioni": [
        ("what", "What casual loading is and what it replaces", [
            "A casual employee is paid by the hour for the hours worked, and the loading is an amount on top of the hourly rate a permanent employee in the same classification would get. "
            "The General Retail Industry Award 2020 says what it is for: <q>The casual loading is payable instead of entitlements from which casuals are excluded by the terms of this award and the NES</q>.[[fw_award_retail]] "
            "The clerks award has the same note with one more word, <q>instead of other entitlements</q>.[[fw_award_clerks]]",
            "The entitlements a casual misses are in the Act. Paid annual leave: its Division <q>applies to employees, other than casual employees</q>. Notice of termination and redundancy pay: the list of employees outside that Division includes "
            "<q>(c) a casual employee</q>.[[fw_act_casual]] Payment for a public holiday not worked reaches a casual only if they were rostered on, since <q>the employee is not entitled to payment if the employee is a casual employee who is not rostered on for the public holiday</q>.[[ph_fwa]] "
            "The loading is the price of those gaps, paid hour by hour.",
            "It is also part of what makes someone a casual in law. One limb of the statutory definition is that the employee <q>would be entitled to a casual loading or a specific rate of pay for casual employees under the terms of a fair work instrument</q> or under the contract.[[fw_act_casual]]"]),
        ("rate", "The 25% casual loading in six modern awards", [
            "The Fair Work Act contains no percentage for casual loading. The figure is in the awards. We read six on the Fair Work Ombudsman's awards site, and each sets the loading for ordinary hours at 25%.",
            "{tabella_casual}",
            "The clauses agree on the number and differ on the base. Four apply it to the minimum hourly rate in the award, two to the ordinary hourly rate, a term each of those awards defines for itself. "
            "For an employee paid above the award, the contract decides whether the loading is taken on the higher rate.",
            "They also differ on what happens outside ordinary hours. The Miscellaneous Award 2020 is blunt: <q>The casual loading will not be paid for overtime hours worked.</q>[[fw_award_misc]] "
            "The retail and hospitality awards print separate tables of penalty percentages for casuals, headed as inclusive of the casual loading. No single rule covers weekends, public holidays and overtime: the table in the award is the only safe source for those hours.",
            "The one exception we met is in the manufacturing award, for vehicle manufacturing employees in what it calls the technical field. They <q>are entitled to a casual loading of 17.5% and, in addition, are entitled to annual leave and annual leave loading on a pro rata basis, provided that a casual loading of 25% may apply instead of these entitlements.</q>[[fw_award_manufacturing]] "
            "It shows the trade the loading stands for: a lower loading with leave, or the full loading without."]),
        ("award-free", "Casuals with no award and no agreement", [
            "Some jobs are covered by no modern award and no enterprise agreement. For them the Act hands the question to the Fair Work Commission's yearly national minimum wage order, which <q>must set the casual loading for award/agreement free employees</q> "
            "and <q>must require employers to pay, to award/agreement free employees who are casual employees, a casual loading that at least equals the casual loading for award/agreement free employees (as applied to the employees’ base rates of pay).</q>[[fw_act_wages]]",
            "The order is published by the Fair Work Commission, whose website refuses our checking server, so we do not print the figure it sets.[[fw_fwc]] An employer of an award-free casual should take it from the current order. "
            "The base rate it is added to is on our <a href=\"/minimum-wage/\">national minimum wage</a> page, which also explains where we read that rate."]),
        ("definition", "Who is a casual employee: section 15A", [
            "Whether the loading is owed starts with whether the person is a casual at all. The Act's general rule has two limbs: <q>An employee is a casual employee of an employer only if: (a) the employment relationship is characterised by an absence of a firm advance commitment to continuing and indefinite work; and "
            "(b) the employee would be entitled to a casual loading or a specific rate of pay for casual employees under the terms of a fair work instrument if the employee were a casual employee, or the employee is entitled to such a loading or rate of pay under the contract of employment.</q>[[fw_act_casual]]",
            "The first limb is judged on what actually happens, <q>on the basis of the real substance, practical reality and true nature of the employment relationship</q>, not only on what the contract is called. The Act lists things to weigh, among them "
            "<q>whether there is an inability of the employer to elect to offer, or not offer, work or an inability of the employee to elect to accept or reject work (and whether this occurs in practice)</q>, whether continuing work of the same kind is likely to be available, whether permanent staff do the same work, and "
            "<q>whether there is a regular pattern of work for the employee</q>.[[fw_act_casual]]",
            "No single one of these settles the matter. The considerations <q>must all be considered but no single consideration is determinative</q>, and a steady roster is expressly not enough: <q>A regular pattern of work does not of itself indicate a firm advance commitment to continuing and indefinite work.</q>[[fw_act_casual]]",
            "Status does not drift. <q>A person who commences employment as a casual employee within the meaning of subsections (1) to (4) remains a casual employee of the employer until</q> one of a short list of events: a change under the employee choice rules below, an order of the Fair Work Commission, a change under an award or agreement, or where "
            "<q>the employee accepts an alternative offer of employment (other than as a casual employee) by the employer and commences work on that basis</q>.[[fw_act_casual]] An employer does not find one morning that a casual has become permanent by the passing of time."]),
        ("employee-choice", "Casual conversion now: the employee choice rules", [
            "The Act as compiled sets out one statutory route from casual to permanent work, and the employee starts it. <q>A casual employee may give an employer a written notification under this section if: (a) having regard to subsections 15A(1) to (4) and the employee’s current employment relationship with the employer, the employee believes that the employee no longer meets the requirements of those subsections</q>.[[fw_act_casual]]",
            "There is a waiting period, and it is longer in a small business. The notification can be given where the employer <q>(i) is a small business employer at the time the notification is given—the employee has been employed by the employer for a period of at least 12 months beginning the day the employment started; or "
            "(ii) is not a small business employer at the time the notification is given—the employee has been employed by the employer for a period of at least 6 months beginning the day the employment started</q>. A small business employer is one with fewer than 15 employees, counted as for <a href=\"/redundancy-pay/#small-business\">redundancy pay</a>. "
            "An employee whose earlier notification was refused has to wait as well: the section rules out anyone who <q>in the period of 6 months before the day the notification is given</q> received a response <q>not accepting a previous notification</q>.[[fw_act_casual]]",
            "The employer then has a deadline and a duty to talk first. <q>An employer must give an employee a written response to a notification given under section 66AAB within 21 days after the notification is given to the employer.</q> "
            "<q>Before giving a response under subsection (1), the employer must consult with the employee about the notification</q>.[[fw_act_casual]] A response that accepts has to say whether the job becomes full-time or part-time, the hours, and the day of the change; one that refuses has to give reasons.",
            "The grounds for refusing are closed. The employer may decline only where <q>(a) having regard to subsections 15A(1) to (4) and the employee’s current employment relationship with the employer, the employee still meets the requirements of those subsections; (b) there are fair and reasonable operational grounds for not accepting the notification; "
            "(c) accepting the notification would result in the employer not complying with a recruitment or selection process required by or under a law of the Commonwealth or a State or a Territory.</q> Operational grounds include that <q>(a) substantial changes would be required to the way in which work in the employer’s enterprise is organised; "
            "(b) there would be significant impacts on the operation of the employer’s enterprise</q>.[[fw_act_casual]]",
            "If the notification is accepted the change takes effect on the day named in the response, which <q>must be the first day of the employee’s first full pay period that starts after the day the employer response is given, unless the employer and employee agree to another day.</q> "
            "From that day the casual loading stops and the entitlements of a permanent employee begin, annual leave among them. Nothing in the Division <q>requires an employer to increase the hours of work of an employee who gives a notification</q>.[[fw_act_casual]]",
            "The Act protects the process. <q>An employer must not do any of the following in order to avoid any right or obligation under this Division: (a) reduce or vary an employee’s hours of work; (b) change the employee’s pattern of work; (c) terminate an employee’s employment.</q> "
            "A disagreement goes first to discussion at the workplace, and then <q>If discussions at the workplace level do not resolve the dispute, a party to the dispute may refer the dispute to the FWC.</q>[[fw_act_casual]] The choice is the employee's: no casual has to notify, and the employer cannot require it."]),
        ("calculating", "Working out a casual hourly rate", [
            "For ordinary hours the sum is one line: the base hourly rate plus the loading percentage of that rate. <span data-nostro>{esempio_casual}</span>",
            "The calculator above applies that sum to whatever base rate and percentage are entered, and multiplies by the hours. It is right for ordinary hours under a clause that adds a percentage to an hourly rate. "
            "It is not a pay calculator for a roster with weekend, evening, public holiday or overtime hours, where each award has its own casual percentages, and it does not check the base rate against the award minimum for the classification.",
            "The loading also follows a casual into other calculations. A casual who works regular and systematic hours is counted when an employer checks whether it has fewer than 15 employees; time worked as a casual does not count as service for the <a href=\"/redundancy-pay/\">redundancy pay and notice tables</a>; "
            "and whether casual service counts for <a href=\"/long-service-leave/\">long service leave</a> is decided by each state's law, not by the Fair Work Act. For the days themselves see <a href=\"/public-holidays/\">public holidays by state</a>."]),
    ],
}

PAGINE = {"redundancy-pay": REDUNDANCY, "annual-leave-loading": FERIE, "casual-loading": CASUAL}
