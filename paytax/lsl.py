"""Long service leave (sezione /long-service-leave/, 11/12/2026): regola di calcolo e testi delle pagine.

Dati: dati/long_service_leave.json (regole, fasce, tabella, cifre con la frase della fonte). Fonti: dati/fonti.json, id lsl_*.
Il calcolo è scritto due volte, qui in Python (riferimento, usato per le cifre stampate e per verifica.py) e in CALC_JS
(copiato nella pagina): verifica.py li confronta su una griglia di casi e sugli esempi ufficiali.

Regole dei testi: le parti tra <q> sono parola per parola una frase controllata della fonte; [[id]] diventa il rimando numerato;
ogni numero scritto fuori dalle <q> deve avere la sua voce in «cifre» (verifica.py 6c); i numeri calcolati da noi stanno in
blocchi data-nostro e vengono da calcola().
"""
import json
import math
from datetime import date
from pathlib import Path

DATI = json.loads((Path(__file__).resolve().parent / "dati" / "long_service_leave.json").read_text(encoding="utf-8"))
REGOLE = DATI["regole"]
SETT_ANNO = DATI["settimane_anno"]
LETTI = [s for s in DATI["ordine"] if "fonte" in DATI["stati"][s]]
NON_LETTI = [s for s in DATI["ordine"] if "non_letta" in DATI["stati"][s]]


def calcola(stato, anni):
    """Settimane di congedo: «congedo» = quelle che si possono prendere restando al lavoro; «fine» = quelle pagate se il rapporto
    finisce adesso e le condizioni della fascia sono rispettate. Non toglie il congedo già preso."""
    r = REGOLE[stato]
    c = f = 0.0
    if r["tipo"] == "sessantesimo":  # VIC: 1/60 del periodo, da 7 anni
        if anni >= r["min"]:
            c = f = anni * SETT_ANNO / 60
    else:
        if anni >= r["anni_base"]:
            if r["tipo"] == "proporzione":  # QLD s 95(2): 8.6667 a 10 anni; dopo almeno altri 5 anni, in proporzione
                c = r["base"] * anni / r["anni_base"] if anni >= r["anni_base"] + r["anni_passo"] else r["base"]
            else:  # NSW, WA, TAS: 8 2/3 a 10 anni, 4 1/3 per ogni 5 anni in più
                c = r["base"] + math.floor((anni - r["anni_base"]) / r["anni_passo"]) * r["passo"]
        if anni >= r["min_fine"]:
            f = r["base"] * anni / r["anni_base"]
    return {"congedo": c, "fine": f}


def due(x):
    """Settimane con due decimali, arrotondamento a metà in su (uguale al JS)."""
    return f"{math.floor(x * 100 + 0.5) / 100:.2f}"


def fascia(stato, anni):
    ff = [x for x in DATI["fasce"][stato] if anni >= x["da"]]
    return ff[-1]


def anni_tra(dal, al):
    return (date.fromisoformat(al) - date.fromisoformat(dal)).days / 365.25


# Copia del calcolo per il browser. verifica.py estrae la funzione tra i due segni e la confronta con calcola().
CALC_JS = """(function(){var f=document.querySelector('[data-lsl]');if(!f)return;var D=JSON.parse(document.getElementById('lsl-dati').textContent);
/*lsl-inizio*/function lslCalc(D,s,y){var r=D.regole[s],c=0,t=0;if(r.tipo==='sessantesimo'){if(y>=r.min){c=t=y*D.settimane_anno/60;}}else{if(y>=r.anni_base){c=r.tipo==='proporzione'?(y>=r.anni_base+r.anni_passo?r.base*y/r.anni_base:r.base):r.base+Math.floor((y-r.anni_base)/r.anni_passo)*r.passo;}if(y>=r.min_fine){t=r.base*y/r.anni_base;}}return{congedo:c,fine:t};}/*lsl-fine*/
function due(x){return (Math.floor(x*100+0.5)/100).toFixed(2);}
function esc(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');}
var out=f.querySelector('[data-lsl-out]');
function render(){var s=f.elements.stato.value,a=Math.max(0,Math.min(70,parseInt(f.elements.anni.value,10)||0)),m=Math.max(0,Math.min(11,parseInt(f.elements.mesi.value,10)||0)),y=a+m/12,res=lslCalc(D,s,y),ff=D.fasce[s],fa=ff[0];
for(var i=0;i<ff.length;i++){if(y>=ff[i].da)fa=ff[i];}
out.innerHTML='<div class="tot"><div class="main"><span>Leave you can take while employed</span><b>'+due(res.congedo)+' weeks</b></div></div><p class="small">'+esc(fa.congedo)+'</p>'+
'<div class="tot"><div class="main"><span>'+(fa.cond?'Paid out only if the conditions below are met':'Paid out if employment ends now')+'</span><b>'+due(res.fine)+' weeks</b></div></div><p class="small">'+esc(fa.fine)+'</p>'+
(D.note[s]?'<p class="small">'+esc(D.note[s])+'</p>':'')+
'<p class="small">'+esc(D.nomi[s])+', '+a+(a===1?' year':' years')+(m?' and '+m+(m===1?' month':' months'):'')+' of continuous service. Source: <a '+'href'+'="/long-service-leave/'+s+'/">'+esc(D.leggi[s])+'</a>.</p>';}
var q=new URLSearchParams(location.search),qs=q.get('state');if(qs&&D.regole[qs]){f.elements.stato.value=qs;}
var qy=parseInt(q.get('years'),10);if(qy>=0&&qy<=70){f.elements.anni.value=qy;}
f.addEventListener('input',render);f.addEventListener('change',render);f.addEventListener('submit',function(e){e.preventDefault();});
var nl=qs&&D.non_letti[qs];if(nl){out.innerHTML='<p><strong>'+esc(nl.nome)+': not checked by us.</strong> We could not read the official source for this state or territory, so the calculator has no rule for it. Read the official source: <a '+'href'+'="'+esc(nl.url)+'" rel="noopener">'+esc(nl.titolo)+'</a>.</p><p class="small">Choose one of the states in the list to see a result.</p>';}else{render();}})();"""


FORMULE = {
    "nsw": "2 months at 10 years and one month for each additional 5 years; a month is 4 1/3 weeks. Pro rata: the same 2 months for 10 years, in proportion to total service.",
    "vic": "1/60th of the total period of continuous employment, from 7 years. We turn years into weeks at 52 weeks a year: that conversion is ours, not a figure in the Act.",
    "qld": "8.6667 weeks at 10 years; once a further 5 years are completed, and for the proportionate payment, 8.6667 × years ÷ 10.",
    "wa": "8 2/3 weeks for 10 years, 4 1/3 weeks for each further 5 years; proportionate amount: 8 2/3 weeks × years ÷ 10.",
    "tas": "8 2/3 weeks for the first 10 years, 4 1/3 weeks for each additional 5 years; proportionate period: 8 2/3 weeks × years ÷ 10 (employees who are not mining employees).",
}

AVVISO = ("<strong>General information, not legal or workplace advice.</strong> These are the general state rules as we read them in the official sources linked on this page. "
          "An award, an enterprise agreement, a contract or an Act for your industry can give a different long service leave entitlement, and portable schemes "
          "(building and construction, contract cleaning, community services, coal mining) follow their own rules. This site cannot tell which rule covers a given job, "
          "or whether service counts as continuous. Before paying or claiming long service leave, check the instrument that covers the employment and ask the state regulator.")

# ------------------------------------------------------------------ pagine per Stato
PAGINE = {
    "nsw": {
        "titolo": "Long Service Leave NSW: 8.67 Weeks After 10 Years, Pro Rata",
        "h1": "Long service leave in NSW: 8.67 weeks after 10 years, pro rata from 5",
        "descrizione": "Long service leave NSW: 2 months (8.67 weeks) after 10 years, pro rata from 5 years for set reasons, and payment when employment ends, from NSW guidance.",
        "sub": "The general New South Wales rule under the Long Service Leave Act 1955, quoted from the guidance of NSW Industrial Relations: the entitlement, pro rata, and what is paid when a job ends.",
        "risposta": ("<p>In New South Wales a worker covered by the Long Service Leave Act 1955 gets <strong>8.67 weeks (2 months) of paid leave after 10 years</strong> of continuous service with one employer, "
                     "and 4.33 weeks more for each additional 5 years. From 5 years a pro-rata payment is due if the job ends for certain reasons; from 10 years it is due whatever the reason.[[lsl_nsw]]</p>"),
        "sezioni": [
            ("rule", "The rule: 2 months after 10 years", [
                "The Long Service Leave Act 1955 is the general long service leave law of New South Wales. NSW Industrial Relations, the regulator, sums it up in one sentence: the Act "
                "<q>entitles full-time, part-time and casual workers in NSW to 2 months paid long service leave on completion of 10 years continuous service and one month of paid leave for each additional 5 years' service.</q>[[lsl_nsw]] "
                "A month has a fixed length here: <q>The LSL Act defines a month as 4 1/3 weeks (4.3333 recurring).</q> That is why the tables in the guidance show "
                "<q>10 years 8.67 weeks (2 months) of paid long service leave</q> and, for every further 5 years, an <q>Additional 4.33 weeks (one month) of paid long service leave</q>. "
                "The guidance gives its own total for a long career: <q>20 years’ continuous service = 17.33 weeks (4 months) paid long service leave</q>.[[lsl_nsw]]",
                "The leave is counted in weeks whatever hours someone works: <q>The entitlement is measured in weeks not days or hours.</q> A part-timer reaches the same number of weeks as a full-timer "
                "at the same anniversary; what changes is the pay for each week, which follows that worker's ordinary pay.[[lsl_nsw]]"]),
            ("pro-rata", "Pro rata long service leave in NSW", [
                "Pro rata is money, not time off. The guidance calls it <q>a payment made to the worker when their employment ends (instead of the worker taking long service leave)</q>, and sets three bands by length of service.[[lsl_nsw]] "
                "At the bottom: <q>Less than 5 years No entitlement</q>. In the middle band, from 5 years up to 10, a payment is due only when the job ends for one of three reasons. "
                "At the top the reason stops mattering: <q>10+ years Entitled to pro-rata long service leave if employment ends for any reason</q>.[[lsl_nsw]]",
                "The three reasons of the middle band are a dismissal, where the <q>Worker is terminated by the employer for any reason other than serious and wilful misconduct</q>; "
                "a resignation, where the <q>Worker terminates their employment on account of illness, incapacity, domestic or other pressing necessity</q>; and the death of the worker.[[lsl_nsw]] "
                "Someone who leaves in that band simply to take a better job is outside all three. The guidance adds that a worker who resigns has to show the qualifying reason was a genuine cause of the resignation, "
                "and that a domestic or pressing necessity is more than a lifestyle choice.",
                "How much is paid? For the top band the guidance says workers <q>are entitled to pro-rata long service leave calculated proportionately based on the worker’s total service</q>.[[lsl_nsw]] "
                "For the middle band it gives an example. Dean <q>started working at Blockbuster as a part time worker on 1 November 2009</q>; then "
                "<q>The store Dean worked at closed down on 1 May 2015 and Dean’s employment was terminated.</q> The outcome: <q>Dean’s pro-rata entitlement is 4.76 weeks.</q>[[lsl_nsw]] "
                "<span data-nostro>Our check of that figure: the two dates are 2,007 days apart, about 5.49 years, and 8 2/3 weeks × 5.49 ÷ 10 gives 4.76 weeks.</span>"]),
            ("ending", "Dismissal, redundancy, resignation, death", [
                "<strong>Dismissal for misconduct.</strong> Misconduct only removes the payment in the middle band, and only if it is both serious and wilful: "
                "<q>No long service leave payment if the worker’s misconduct was serious AND wilful.</q>[[lsl_nsw]] The guidance says the employer has to prove it and that poor performance is not enough. "
                "A worker in the top band who is dismissed for misconduct still receives the pro-rata payment.",
                "<strong>Redundancy.</strong> A redundancy is a termination by the employer for a reason other than misconduct, so the middle band applies: "
                "<q>the employer is required to pay the worker any accrued and untaken long service leave provided the worker has continuous service with that employer for at least 5 years</q>.[[lsl_nsw]]",
                "<strong>Resignation and retirement.</strong> In the top band any resignation or retirement brings the payment. In the middle band only a resignation for illness, incapacity or a domestic or other pressing necessity does.",
                "<strong>Death.</strong> When a worker who was entitled to long service leave dies, <q>the employer is required to pay accrued and untaken long service leave to that worker’s personal representative upon the representative’s request</q>.[[lsl_nsw]]"]),
            ("payment", "When and how the payment is made", [
                "The timing leaves no room: <q>The employer must pay the worker the amount to which they are entitled immediately upon termination or resignation.</q> Elsewhere the same page repeats that "
                "<q>the employer must pay the worker any accrued and untaken long service leave immediately from the date the employment ends</q>.[[lsl_nsw]] According to the guidance, not paying long service leave when it is due is an offence that can end in court.",
                "The amount is the worker's ordinary pay, worked out at what the Act calls the prescribed date; for someone who is leaving, that is the day before the last day of employment. "
                "Ordinary pay leaves out overtime, shift and other penalty rates and expense allowances, but casual loading stays in. For people on commission, bonuses or variable hours the guidance sets out averages over earlier periods; "
                "we do not reproduce those steps, and the calculator on this site stops at weeks.[[lsl_nsw]]"]),
            ("taking", "Taking the leave: notice, public holidays, cashing out", [
                "When the leave is taken is a matter for agreement, yet the employer can fix it: <q>An employer may ask a worker to take long service leave by giving the worker at least 1 months’ notice.</q>[[lsl_nsw]] "
                "For a worker who would normally be paid for a public holiday that falls inside the leave, <q>The period of leave is extended by one day for each public holiday that occurs during their leave.</q>",
                "Leave has to be taken as leave: <q>Long service leave cannot be cashed out.</q>[[lsl_nsw]] The guidance treats payment in place of leave as an offence for both sides; the entitlement turns into money only when the employment ends. "
                "Employer and worker may agree to take the leave in separate periods, to postpone it, or to take it in advance before the milestone is reached."]),
            ("service", "Continuous service: what counts and what breaks it", [
                "Every figure above assumes continuous service with the one employer. The guidance lists as a break the case where <q>An employer terminates a worker’s contract of employment and does not re-employ the worker within 2 months.</q>[[lsl_nsw]] "
                "Absences for illness or injury count as service. Unpaid leave agreed with the employer and unpaid parental leave do not break service, but they do not count either, so the milestone arrives later by the same number of days.",
                "Casual work is covered: <q>Casual workers in NSW are entitled to long service leave under the LSL Act</q>, provided the shifts form a continuing pattern.[[lsl_nsw]] "
                "When a business is sold and carries on as the same business with the worker in it, service with the old owner counts with the new one. Employers have a paperwork duty that outlasts the job: "
                "<q>The employer must keep these records for at least 6 years following the termination of the workers employment</q>.[[lsl_nsw]]"]),
            ("covered", "Who is not covered by the NSW Act", [
                "Not every job in the state takes its long service leave from this Act. Among those the guidance leaves out are <q>Private sector (national system) workers who are entitled to long service leave under an award, agreement or pre-modernised award.</q>[[lsl_nsw]] "
                "State public servants, Commonwealth employees and council staff under the local government award have their own rules, and black coal mining has a national scheme. "
                "Workers in building and construction, contract cleaning and community services <q>may be eligible for portable long service leave</q>, which lets service with several employers in the same industry add up.[[lsl_nsw]] "
                "If one of these applies, the figures on this page may not be yours."]),
        ],
    },
    "vic": {
        "titolo": "Long Service Leave VIC (Victoria): 1/60th After 7 Years",
        "h1": "Long service leave in Victoria: 1/60th of your service after 7 years",
        "descrizione": "Long service leave VIC: after 7 years, 1/60th of the period of continuous employment, paid in full when employment ends. From the Victorian Act.",
        "sub": "The Victorian rule, quoted from the Long Service Leave Act 2018 as in force when we read it: the entitlement, what happens when employment ends, and how leave is taken.",
        "risposta": ("<p>In Victoria an employee is entitled to long service leave <strong>after 7 years of continuous employment with one employer: 1/60th of the whole period</strong>, on ordinary pay, "
                     "less leave already taken. When employment ends after 7 years, the unused entitlement is paid in full on that day.[[lsl_vic]]</p>"),
        "sezioni": [
            ("rule", "The rule: one sixtieth, from 7 years", [
                "Victoria has no milestones every few years. The Long Service Leave Act 2018 puts the whole entitlement in one sentence: "
                "<q>At any time after completing 7 years of continuous employment with one employer, an employee is entitled to an amount of long service leave on ordinary pay equal to 1/60th of the employee's total period of continuous employment less any period of long service leave taken during that period.</q>[[lsl_vic]]",
                "Two things follow from that wording. The first leave can be taken as soon as 7 years are complete. After that there is no next step to wait for: the entitlement keeps growing with the period of employment and can be used as it grows. "
                "An employee may ask for leave <q>for a period of not less than 1 day</q>, so it does not have to be taken in one block.[[lsl_vic]]",
                "We read the authorised version of the Act that incorporates amendments as at 12 December 2025, the one shown as in force on the Victorian legislation website on the day of our check.[[lsl_vic]]"]),
            ("pro-rata", "Is there pro rata long service leave in Victoria?", [
                "Not as a separate rule. In the states that use a milestone at ten years, pro rata fills the gap between the years already worked and the next milestone. The Victorian entitlement is already proportional to the time worked, "
                "so after 7 years nothing needs filling: whatever has built up and has not been taken is the entitlement.",
                "Before 7 years, section 6 gives nothing, and the Act has no list of reasons, such as illness or redundancy, that would open a payment earlier. The one opening is leave in advance: "
                "<q>An employer may agree to an employee taking long service leave</q> before the 7 years are complete.[[lsl_vic]] It is the employer's choice, and leave taken that way is not earned a second time later."]),
            ("ending", "Resignation, dismissal, redundancy, death", [
                "Section 9 deals with employment that ends before all the leave is taken. It does not sort endings by reason. For any ending other than death, "
                "<q>the employee is taken to have started long service leave on the day on which the employment ends</q>, and "
                "<q>the full amount of the employee's long service leave entitlement, calculated as at the day on which the employment ends, is due and payable to the employee on that day</q>.[[lsl_vic]]",
                "So resignation, redundancy and dismissal lead to the same place once 7 years are complete, and the section has no exception for misconduct. Failing to pay is an offence, with a penalty for each day the amount stays unpaid.",
                "Death has its own section: <q>the employee's employer must pay to the employee's personal representative the full amount of the long service leave entitlement still owed to the employee</q>.[[lsl_vic]]"]),
            ("payment", "What a week of leave is worth", [
                "Leave is paid at ordinary pay: the pay the employee is entitled to on the day the leave starts, for normal weekly hours at the ordinary time rate, plus the cash value of board or lodging the employer provides. "
                "Where hours are not fixed, or changed in the two years before the leave, the Act takes the greatest of several averages, the shortest of them over the last 52 weeks.[[lsl_vic]] The calculator on this site gives weeks, not dollars.",
                "A pay rise during the leave is passed on: <q>If the ordinary pay of an employee who is on long service leave increases, the employee is entitled to be paid at the increased rate from the time of the increase.</q>[[lsl_vic]] "
                "Payment can be made in any way agreed before the leave starts; with no agreement, either in full at the start or on the normal pay days."]),
            ("taking", "Taking the leave: requests, directions, half pay", [
                "An employee asks, and the employer must grant the request as soon as practicable unless it has reasonable business grounds to refuse. The employer can also choose the time: "
                "<q>An employer may direct an employee to take long service leave at a specified time and for a specified period by giving the employee at least 12 weeks' written notice.</q>[[lsl_vic]]",
                "Leave can be stretched: an employee may ask for a period <q>twice as long as the period to which the employee would otherwise be entitled</q> at half the ordinary pay.[[lsl_vic]] "
                "Public holidays and annual leave are kept apart from it: <q>Long service leave does not include any public holiday occurring, or annual leave taken, during the period when the long service leave is taken.</q>",
                "Swapping leave for money while the job continues is ruled out: <q>An employer must not give an employee a payment in lieu of long service leave, or in lieu of any part of long service leave, except as permitted under this or any other Act or under the relevant fair work instrument.</q>[[lsl_vic]]"]),
            ("service", "Continuous employment: gaps that do not break it", [
                "The Act lists absences that leave employment continuous: annual leave, long service leave, parental leave, carer's leave, illness or injury, and other leave provided for in the employment agreement. "
                "Paid leave counts towards the period. Unpaid leave counts up to a limit: <q>if a period of unpaid leave is less than or is 52 weeks, that period</q> is treated as employment.[[lsl_vic]]",
                "A termination followed by a prompt return does not restart the clock; employment stays continuous <q>if the employee is re-employed by the employer within 12 weeks after the termination</q>, although the gap itself is not counted.[[lsl_vic]] "
                "For casual and seasonal employees a longer gap can still leave employment continuous, for instance where <q>the employee has been employed by the employer on a regular and systematic basis</q> and reasonably expects to be engaged again. "
                "When a business changes owner and the job continues, the employee is treated as having started with the new owner on the day they started in that business."]),
            ("covered", "Who the Victorian Act does not cover", [
                "Section 5 lists the exceptions. One is an employee who <q>is entitled under the Construction Industry Long Service Leave Act 1997 to long service leave</q> and to benefits from that industry's fund. "
                "Another is an employee whose employment agreement provides long service leave that the Industrial Division of the Magistrates' Court regards as better, where "
                "<q>the long service leave entitlements are more favourable under that agreement than those provided by this Act</q>.[[lsl_vic]] "
                "An agreement cannot go below the Act: a term that cuts down the Act's provisions has no effect. If an award, enterprise agreement or industry scheme covers the job, the figures on this page may not apply."]),
        ],
    },
    "qld": {
        "titolo": "Long Service Leave QLD: 8.6667 Weeks After 10 Years",
        "h1": "Long service leave in Queensland: 8.6667 weeks after 10 years, payment from 7",
        "descrizione": "Long service leave QLD: 8.6667 weeks after 10 years, proportionate payment from 7 years in set cases. Quoted from Queensland's Industrial Relations Act.",
        "sub": "The Queensland rule, quoted from the long service leave division of the Industrial Relations Act 2016: the entitlement, the proportionate payment and how leave is taken.",
        "risposta": ("<p>In Queensland an employee who has completed <strong>10 years of continuous service is entitled to 8.6667 weeks of long service leave on full pay</strong>, and to more in the same proportion once a further 5 years are completed. "
                     "From 7 years a proportionate payment is due when the job ends, but before 10 years only in the cases the Act lists.[[lsl_qld]]</p>"),
        "sezioni": [
            ("rule", "The rule: section 95 of the Industrial Relations Act", [
                "Queensland has no separate long service leave Act for general employment. The rule sits in the Industrial Relations Act 2016, in a division that belongs to the Queensland Employment Standards. "
                "Section 95 gives long service leave on full pay: <q>(a) if the employee has completed 10 years continuous service—8.6667 weeks; and</q> then, "
                "<q>after 10 years service, if the employee has completed at least a further 5 years continuous service</q>, "
                "<q>a period that bears to 8.6667 weeks the proportion that the employee’s further period of continuous service bears to 10 years</q>.[[lsl_qld]]",
                "The section is not limited to state government jobs. The Act says: <q>The provisions of the Queensland Employment Standards about long service leave, jury service leave and emergency service leave may apply to employers and employees who are generally covered by the Commonwealth Fair Work Act</q>.[[lsl_qld]] "
                "It also works as a floor: <q>An employee who is entitled to long service leave other than under this Act is entitled to leave that is at least as favourable as the entitlement under this section.</q>",
                "Section 95 is for employees other than seasonal employees. Seasonal workers in the sugar industry and in meat works have a formula of their own in the same division, based on the part of each year actually worked."]),
            ("pro-rata", "Pro rata: the proportionate payment from 7 years", [
                "The Act's name for pro rata is the proportionate payment: <q>An employee who has completed at least 7 years continuous service is entitled to a proportionate payment for long service leave on the termination of the employee’s service.</q>[[lsl_qld]] "
                "The next subsection narrows it: <q>if the employee’s service is terminated before the employee has completed 10 years continuous service, the employee is entitled to a proportionate payment only if</q> one of four situations applies.",
                "They are: death, where <q>the employee’s service is terminated because of the employee’s death</q>; a resignation because of the employee's illness or <q>a domestic or other pressing necessity</q>; "
                "a dismissal because of the employee's illness, or where the employer <q>dismisses the employee for another reason other than the employee’s conduct, capacity or performance</q> or <q>unfairly dismisses the employee</q>; "
                "and employment that ends by the passing of time although <q>the employee had a reasonable expectation that the employment with the employer would continue until the employee had completed at least 10 years continuous service</q> "
                "and was prepared to go on.[[lsl_qld]] Illness, the section adds, includes injury, incapacity or another medical condition.",
                "The amount is defined in the same section: <q>proportionate payment means a payment equal to the employee’s full pay for a period that represents the same proportion of 8.6667 weeks that the employee’s period of continuous service bears to 10 years.</q>[[lsl_qld]]"]),
            ("ending", "Dismissal, redundancy, resignation, death", [
                "<strong>Before 7 years</strong> the division gives no payment on termination, whatever the reason.",
                "<strong>Between 7 and 10 years</strong> the reason decides. As we read section 95(4)(c)(ii), a redundancy is usually a dismissal for a reason other than conduct, capacity or performance, so it would fit the list. A dismissal for conduct, capacity or performance pays nothing unless it is unfair. "
                "An ordinary resignation, for example to change jobs, is not on the list; a resignation forced by illness or a domestic or other pressing necessity is. Death always qualifies.",
                "<strong>From 10 years</strong> the list no longer applies: the proportionate payment is due on termination, worked out on the period of continuous service. "
                "The division we read does not set a number of days for making the termination payment; for leave that is being taken, the amount is payable at a time agreed between employee and employer or, failing agreement, decided by the commission.[[lsl_qld]]"]),
            ("taking", "Taking the leave: agreement, notice, public holidays", [
                "<q>An employee and employer may agree when the employee will take long service leave.</q> Without agreement the employer may decide, and must "
                "<q>give the employee at least 3 months written notice of the date on which the employee must take at least 4 weeks long service leave</q>.[[lsl_qld]] "
                "A public holiday inside the leave is not swallowed by it: <q>Long service leave is exclusive of a public holiday that falls during the period of the leave.</q>",
                "Pay during leave is the ordinary rate the employee was being paid immediately before the leave, or a higher rate if the employee was on one; a rise in the ordinary rate during the leave has to be passed on. "
                "Commission earners and pieceworkers have their own provisions, and the commission can settle disputes about the rate.[[lsl_qld]]"]),
            ("cashing", "Cashing out long service leave in Queensland", [
                "Payment instead of leave is allowed in two ways only. If an industrial instrument provides for it, employee and employer can sign an agreement and the payment follows that instrument. "
                "If no instrument provides for it, the employee must apply to the Queensland Industrial Relations Commission, and "
                "<q>The commission may order the payment only if satisfied the payment should be made— (a) on compassionate grounds; or (b) on the ground of financial hardship.</q>[[lsl_qld]]"]),
            ("service", "Casual employees and continuous service", [
                "A casual employee's service is continuous even though the employment is broken, is not full-time, or runs under several contracts. There is one limit: "
                "<q>the continuous service ends if the employment is broken by more than 3 months between the end of 1 contract of employment and the start of the next contract of employment</q>.[[lsl_qld]] "
                "For anyone who was casual or regular part-time at any point in the period, the minimum payment is worked out from the ordinary hours actually worked, not from a count of calendar weeks, "
                "so the weeks shown by our calculator are only a guide for them.",
                "Industry schemes sit beside the Act. Its provisions on payment instead of leave also reach workers registered under <q>the Building and Construction Industry (Portable Long Service Leave) Act 1991</q> and the similar scheme for community services.[[lsl_qld]] "
                "Awards, certified agreements and federal instruments can give more than section 95. If one covers the job, read it first."]),
        ],
    },
    "wa": {
        "titolo": "Long Service Leave WA: 8 2/3 Weeks After 10 Years",
        "h1": "Long service leave in Western Australia: 8 2/3 weeks after 10 years, pro rata from 7",
        "descrizione": "Long service leave WA: 8 2/3 weeks after 10 years, 4 1/3 weeks for each 5 years after, pro rata from 7 years. Quoted from the Long Service Leave Act 1958.",
        "sub": "The Western Australian rule, quoted from the Long Service Leave Act 1958 as in force when we read it: the entitlement, pro rata on termination, cashing out and taking leave.",
        "risposta": ("<p>In Western Australia an employee with <strong>10 years of continuous employment is entitled to 8⅔ weeks of long service leave</strong> on ordinary pay, and to 4⅓ weeks for each further 5 years. "
                     "From 7 years a proportionate amount is paid if the employment ends, unless the employer dismisses for serious misconduct.[[lsl_wa]]</p>"),
        "sezioni": [
            ("rule", "The rule: section 8 of the 1958 Act", [
                "The Long Service Leave Act 1958 gives the general entitlement in section 8: <q>An employee who has completed at least 10 years of continuous employment is entitled to an amount of long service leave as follows</q>. "
                "For the 10 years completed the amount is 8⅔ weeks; for each 5 years of continuous employment completed after that, 4⅓ weeks.[[lsl_wa]] The leave is on ordinary pay and the service has to be with the same employer.",
                "The Act's definition of employee is wide: it <q>includes a casual or seasonal employee</q>, and apprentices are named as well.[[lsl_wa]] "
                "The version we read is the one shown as current on the Western Australian legislation website on the day of our check; the list of sources below gives its reference."]),
            ("pro-rata", "Pro rata long service leave in WA: from 7 years", [
                "The Act covers shorter service in its own subsection: <q>Where an employee has completed at least 7 years but less than 10 years of continuous employment, and the employment is terminated</q> by the employee's death "
                "or <q>in any circumstances other than by the employer for serious misconduct</q>, the employee is entitled to a proportionate amount, on the basis of 8⅔ weeks for 10 years.[[lsl_wa]]",
                "Compared with the other states on this site the wording is broad. It does not ask why the employee left: a resignation to take another job counts, and so do redundancy, retirement and a dismissal for poor performance. "
                "The single exclusion is a dismissal by the employer for serious misconduct. Before 7 years the section gives nothing.",
                "After the 10-year mark the same idea carries on. When the employment ends, the years worked since the last milestone are added in proportion, again unless the employer dismisses for serious misconduct. "
                "That exclusion does not reach leave already earned at a milestone: the 8⅔ weeks for the first 10 years are an entitlement in their own right.[[lsl_wa]]"]),
            ("ending", "Payment when employment ends, and on death", [
                "The Act treats the end of the job as the start of the leave: <q>An employee whose employment is terminated is taken to have commenced long service leave on the day of termination if</q> there is an entitlement and some of it has not been taken. "
                "On that day <q>the employer must pay the full amount to which the employee is entitled in respect of the leave to</q> the employee or, <q>if the employee has died — on request, to the employee’s personal representative</q>.[[lsl_wa]]",
                "The payment is at ordinary pay: the remuneration for the employee's normal weekly hours at the ordinary time rate that applies when the leave starts or is taken to start. Where hours have varied, the Act uses the average weekly hours over the period; "
                "for people paid by results, such as commission or piecework, it uses an average of earnings over the previous year. Our calculator gives weeks, not dollars.[[lsl_wa]]"]),
            ("taking", "Taking the leave: timing, half pay, public holidays", [
                "Leave is to be taken as soon as reasonably practicable after it falls due, in one period or, if both sides agree, in several. Employer and employee can agree on the timing. If they have not, the employer cannot refuse leave "
                "<q>to which the employee became entitled more than 12 months before that time</q>, and <q>The employee is to give to the employer at least 2 weeks’ notice of the period during which the employee intends to take the long service leave.</q>[[lsl_wa]]",
                "The length can be traded against the rate of pay. An employee may ask for leave <q>twice as long as the period to which the employee would otherwise be entitled</q> at half pay, or "
                "<q>half as long as the period to which the employee would otherwise be entitled</q> at double pay.[[lsl_wa]] For a public holiday the employee would otherwise be entitled to, "
                "<q>the period of long service leave is increased by one day for each such public holiday</q>.",
                "Long service leave is meant to be a break from that job: <q>An employee must not, during any period when the employee is on long service leave, engage in any employment for reward in substitution for the employment from which the employee is on leave.</q>[[lsl_wa]] "
                "An employee who does so forfeits the rest of the leave."]),
            ("cashing", "Cashing out long service leave in WA", [
                "Unlike some states, Western Australia lets employer and employee agree to swap accrued leave for a benefit. The agreement has to be in writing and signed by both, and the benefit has to be adequate: "
                "<q>a benefit is not adequate unless the employee is paid at least the amount of ordinary pay the employee would have received had the employee taken the long service leave or part of the leave</q>.[[lsl_wa]] "
                "It cannot be arranged ahead of time: <q>Nothing in this section enables the employer and employee to reach the agreement before the employee’s entitlement to long service leave has accrued.</q> "
                "The employer must keep a record of any such agreement."]),
            ("service", "Continuous employment and records", [
                "Continuous employment survives absences on annual leave, leave for illness or injury, carer's leave, parental leave, public holidays and other leave that is part of the job, whether paid or unpaid. "
                "Length is a separate question: when the years are counted, leave for which the employee received payment is included and leave without payment is left out. An employer who ends the employment in order to avoid long service leave does not break continuity. "
                "The Act also has rules for employees who move to a new employer when a business is transferred; we do not summarise them here.[[lsl_wa]]",
                "Employers must keep employment records, including leave taken and any cashing-out agreement, and <q>each employment record is retained during the employment of the employee and for not less than 7 years after that</q>.[[lsl_wa]]"]),
            ("covered", "Who the WA Act does not cover", [
                "The Act steps back where another source already gives the same or more: <q>This Act does not apply to an employee who has a separate LSL entitlement to take long service leave and to be paid on termination instead of long service leave that is at least equivalent to the entitlement to WA LSL</q>.[[lsl_wa]] "
                "A separate entitlement can come from an award, an industrial agreement, an agreement between employer and employee, or another Act of the state, the Commonwealth or another state. A loading paid in place of long service leave is not one. "
                "If such an instrument covers the job, start from it, not from the figures on this page."]),
        ],
    },
    "tas": {
        "titolo": "Long Service Leave Tasmania: 8 2/3 Weeks After 10 Years",
        "h1": "Long service leave in Tasmania: 8 2/3 weeks after 10 years, pro rata from 7",
        "descrizione": "Long service leave Tasmania (TAS): 8 2/3 weeks after 10 years, 4 1/3 weeks per 5 more, pro rata from 7 years in set cases. From the Tasmanian Act.",
        "sub": "The Tasmanian rule, quoted from the Long Service Leave Act 1976 as in force when we read it: the entitlement, the cases for pro rata, death, and how leave is taken and paid.",
        "risposta": ("<p>In Tasmania an employee who completes <strong>10 years of continuous employment is entitled to 8⅔ weeks of long service leave</strong>, and to 4⅓ weeks for each additional 5 years. "
                     "Between 7 and 10 years a proportionate period is due only in the cases the Act lists, such as retirement age, illness or dismissal that is not for serious and wilful misconduct.[[lsl_tas]]</p>"),
        "sezioni": [
            ("rule", "The rule: section 8 of the 1976 Act", [
                "Section 8 of the Long Service Leave Act 1976 sets the period of leave <q>on the completion by an employee of at least 10 years' continuous employment with his employer</q>: "
                "<q>8 2/3 weeks' long service leave in respect of the first 10 years' continuous employment with his employer; and</q> "
                "<q>4 1/3 weeks' long service leave in respect of each additional 5 years' continuous employment with his employer; and</q> a further period when the employment ends, covered below.[[lsl_tas]] "
                "The Act dates from the seventies and says he and his throughout; it applies to every employee.",
                "That scale is for employees who are not mining employees. People employed in mining have a section of their own, with <q>13 weeks' long service leave in respect of every period of 10 years' continuous employment with his employer</q>.[[lsl_tas]] "
                "The rest of this page, and the calculator, follow the general scale."]),
            ("pro-rata", "Pro rata long service leave in Tasmania: from 7 years, for listed cases", [
                "Before the first milestone the Act gives leave only to certain employees. For one <q>who has completed 7 years', but has not completed 10 years', continuous employment with his employer</q> the period is "
                "<q>such period of long service leave as bears the same proportion to 8 2/3 weeks as the total period of the employee's continuous employment with his employer bears to 10 years</q>.[[lsl_tas]]",
                "The employees who qualify are named one by one: <q>(a) an employee who attains the age for retirement; (b) an employee whose employment is terminated on account of illness of such a nature as to justify the termination of that employment; "
                "(c) an employee who terminates his employment on account of incapacity or domestic or other pressing necessity of such a nature as to justify the termination of that employment; and "
                "(d) an employee whose employment is terminated by his employer for any reason other than the serious and wilful misconduct of the employee.</q>[[lsl_tas]]",
                "Read the list for what is missing. A resignation to move to another employer is not there. A redundancy is, because it is a termination by the employer for a reason other than misconduct. "
                "A dismissal for misconduct shuts the door only when the misconduct is both serious and wilful.",
                "After the first milestone the Act adds, on termination, a period for the years since the last accrual: "
                "<q>such period of long service leave as bears the same proportion to 8 2/3 weeks as that number of years bears to 10 years</q>.[[lsl_tas]] This part is not tied to the list of cases above."]),
            ("ending", "When employment ends, and on death", [
                "Termination turns the leave into pay. Where the employment ends before the leave is taken, or where an entitlement arises because of the termination, "
                "<q>the employee shall be deemed to have commenced to take his leave on the date of the termination of employment and to be entitled to be paid by his employer ordinary pay in respect of that leave accordingly</q>.[[lsl_tas]]",
                "Death is handled in section 9. If the employee was already entitled to leave, the employer pays the personal representatives the ordinary pay for the leave not taken. If the employee dies in service with "
                "<q>at least 7 years', but less than 10 years', continuous employment with that employer, the employer shall pay to the employee's personal representatives a sum equal to the amount of the employee's ordinary pay for a period equalling 1/60th of the period of his continuous employment.</q>[[lsl_tas]] "
                "<span data-nostro>One sixtieth of the period is the same pace as the main scale: 10 years are 520 weeks, and 520 ÷ 60 is 8.67 weeks.</span>",
                "Ordinary pay is what the employee would reasonably have received for the period at normal weekly hours, without overtime. Discretionary bonuses and travel payments are left out, and board and lodging provided by the employer count at their cash value. "
                "Where pay depends on results, the Act averages the previous three months; where no ordinary rate or no normal hours are fixed, the previous twelve.[[lsl_tas]]"]),
            ("taking", "Taking the leave: timing, two periods, how it is paid", [
                "Once an employee is entitled, <q>that leave shall be granted by the employer as soon as practicable after the employee becomes entitled to it, having regard to the needs of the employer's establishment</q>.[[lsl_tas]] "
                "It can be postponed by agreement, and without agreement the Secretary of the department can set a date; the entitlement is never lost because the employer delayed. "
                "Leave is normally taken in one period, but <q>An employer and employee may agree that any accrued entitlement to long service leave shall be taken in 2 periods</q>.",
                "The Act offers three ways of paying it: <q>(a) in full when the employee commences his leave; (b) at the same times as it would have been paid if the employee were still on duty; (c) in any other way agreed upon between the employer and the employee</q>.[[lsl_tas]] "
                "Holidays are not absorbed: <q>Long service leave under this Act is not inclusive of any trade holiday, public holiday, statutory holiday</q> or annual leave falling in the same period."]),
            ("cashing", "Payment in place of leave", [
                "Tasmania allows the swap by agreement. Where an employee has become entitled to a period of leave, <q>he may, by agreement with his employer, elect to accept payment in lieu of the period of long service leave to which he is so entitled</q>, "
                "and the employer may then pay the ordinary pay for a period of the same length.[[lsl_tas]] The entitlement has to exist first: the section speaks of an employee who becomes entitled, so it does not reach service below the milestone."]),
            ("service", "Continuous employment", [
                "Employment is treated as continuous despite annual leave and long service leave, public holidays, absences for illness or injury certified by a medical practitioner, and maternity leave taken under the terms of employment. "
                "An interruption made by the employer in order to avoid the Act does not break it either. When a business passes from one employer to another and the employee goes with it, continuity is kept and the time with the first employer counts with the second.[[lsl_tas]] "
                "Whether a particular gap breaks service is the kind of question the Act sends to the Secretary or the Tasmanian Industrial Commission, not one a table can answer."]),
            ("covered", "Exemptions and other schemes", [
                "The Act lets the Secretary exempt an employer whose own scheme is at least as good, where the employees are entitled to "
                "<q>benefits that are not less favourable to those employees, or that class of employees, than those prescribed by this Act</q> and the exemption is in their interest.[[lsl_tas]] "
                "Mining employees follow the separate scale mentioned above. Awards, enterprise agreements and industry schemes can also set the entitlement for a job. Where one of them applies, the figures on this page may not be the ones that count."]),
        ],
    },
}

# ------------------------------------------------------------------ pagina indice
INDICE = {
    "titolo": "Long Service Leave by State: Weeks, Pro Rata, Calculator",
    "h1": "Long service leave by state: weeks of leave, years of service and pro rata",
    "descrizione": "Long service leave in NSW, VIC, QLD, WA and Tasmania: weeks, years of service and pro rata from official sources, with a calculator. SA, ACT, NT: links only.",
    "sub": "How much long service leave each state gives, after how many years, and when pro rata is paid, quoted from the official source of each state we could read. With a calculator in weeks.",
    "risposta": ("<p>Each state and territory has its own long service leave rules. In <strong>New South Wales, Queensland, Western Australia and Tasmania</strong> the general entitlement is "
                 "8⅔ weeks of paid leave after 10 years with the same employer (written as 8.67 weeks in the NSW guidance and 8.6667 in the Queensland Act). In <strong>Victoria</strong> it is 1/60th of the period of employment, "
                 "and it can be taken after 7 years. A pro rata payment when the job ends starts at 5 years in NSW and at 7 years in Queensland, WA and Tasmania, in most cases only for the reasons each law lists."
                 "[[lsl_nsw,lsl_vic,lsl_qld,lsl_wa,lsl_tas]]</p>"),
    "sezioni": [
        ("read", "How to read the table", [
            "The second column is the leave itself: paid time off that can be taken while the job continues. The third is the continuous service with one employer needed before any of it can be taken. "
            "The fourth is what people usually mean by pro rata long service leave: payment for part of the entitlement when the employment ends before the first milestone or between two milestones.",
            "Four of the five states we could read share one scale, 8⅔ weeks for 10 years. <span data-nostro>That is one sixtieth of the service: 10 years are 520 weeks, and 520 ÷ 60 is 8.67. For Victoria the table and the calculator use the same 52 weeks a year (8.67 weeks at 10 years, 6.07 at 7); the conversion from years to weeks is ours, not a figure in the Act.</span> "
            "Victoria writes the sixtieth straight into its Act and lets the entitlement start three years earlier, with no steps after that.[[lsl_vic]]",
            "The states differ most on who is paid when leaving before 10 years. Western Australia is the widest: from 7 years, any ending counts except a dismissal for serious misconduct.[[lsl_wa]] "
            "New South Wales, Queensland and Tasmania list the reasons that qualify, such as illness, a domestic or other pressing necessity, or a dismissal that is not for misconduct, and an ordinary resignation is not among them.[[lsl_nsw,lsl_qld,lsl_tas]] "
            "New South Wales opens its list at 5 years, the other two at 7. Victoria pays nothing before 7 years and everything after, whatever the reason.[[lsl_vic]]"]),
        ("seven-years", "Long service leave after 7 years: what it means in each state", [
            "Seven years is the length of service people ask about most, and the answer changes at the border. In Victoria it is the point where leave can be taken: the Act gives the entitlement "
            "<q>At any time after completing 7 years of continuous employment with one employer</q>.[[lsl_vic]]",
            "In Queensland, Western Australia and Tasmania 7 years does not give leave to take. It opens a payment if the job ends: in Queensland <q>An employee who has completed at least 7 years continuous service is entitled to a proportionate payment for long service leave on the termination of the employee’s service</q>, "
            "but before 10 years only in the listed cases;[[lsl_qld]] in Western Australia on any termination other than a dismissal for serious misconduct;[[lsl_wa]] in Tasmania for the employees named in section 8 of its Act.[[lsl_tas]] "
            "In New South Wales nothing changes at 7 years: the pro rata band runs from 5 years to 10.[[lsl_nsw]]"]),
        ("ending", "When employment ends: who is paid, and when", [
            "<strong>New South Wales.</strong> The guidance says the amount is paid <q>immediately upon termination or resignation</q>. Between 5 and 10 years the reason has to be one of the three listed; from 10 years any reason will do.[[lsl_nsw]]",
            "<strong>Victoria.</strong> After 7 years the unused entitlement <q>is due and payable to the employee on that day</q>, the day the employment ends, with no test of the reason.[[lsl_vic]]",
            "<strong>Queensland.</strong> A proportionate payment from 7 years, limited before 10 years to death, illness, a domestic or other pressing necessity, dismissal not based on conduct, capacity or performance, and unfair dismissal. "
            "The division we read sets no number of days for making the payment.[[lsl_qld]]",
            "<strong>Western Australia.</strong> The employee is treated as starting leave on the day of termination, and on that day <q>the employer must pay the full amount to which the employee is entitled in respect of the leave</q>.[[lsl_wa]]",
            "<strong>Tasmania.</strong> The employee is deemed to start the leave on the date of termination and is paid ordinary pay for it.[[lsl_tas]]",
            "<strong>Death.</strong> All five sources provide for payment to the worker's personal representative. In New South Wales and Western Australia it is made on the representative's request; "
            "in Tasmania, between 7 and 10 years of service, it is the ordinary pay for 1/60th of the period of employment.[[lsl_nsw,lsl_vic,lsl_qld,lsl_wa,lsl_tas]]"]),
        ("cashing-out", "Can long service leave be cashed out while you keep the job?", [
            "It depends on the state. New South Wales: no, <q>Long service leave cannot be cashed out.</q>[[lsl_nsw]] Victoria: an employer must not pay in place of leave <q>except as permitted under this or any other Act or under the relevant fair work instrument</q>.[[lsl_vic]] "
            "Queensland: only where an industrial instrument provides for it and both sign an agreement, or by order of the commission <q>on compassionate grounds</q> or <q>on the ground of financial hardship</q>.[[lsl_qld]]",
            "Western Australia and Tasmania allow it by agreement. In Western Australia the agreement must be written and signed, for leave that has already accrued, and the employee must receive at least the ordinary pay the leave would have brought.[[lsl_wa]] "
            "In Tasmania an employee who has become entitled may, <q>by agreement with his employer, elect to accept payment in lieu</q>.[[lsl_tas]]"]),
        ("not-covered", "Awards, enterprise agreements and portable schemes", [
            "The figures on this page are the general state rules. Each source says, in its own way, that another instrument can take their place. "
            "The NSW guidance leaves out <q>Private sector (national system) workers who are entitled to long service leave under an award, agreement or pre-modernised award.</q>[[lsl_nsw]] "
            "The Victorian Act gives way to an employment agreement where <q>the long service leave entitlements are more favourable under that agreement than those provided by this Act</q>.[[lsl_vic]] "
            "Queensland makes its section a floor: <q>An employee who is entitled to long service leave other than under this Act is entitled to leave that is at least as favourable as the entitlement under this section.</q>[[lsl_qld]] "
            "The WA Act does not apply to an employee with <q>a separate LSL entitlement</q> that is at least equivalent,[[lsl_wa]] and the Tasmanian Act lets an employer be exempted for a scheme that gives <q>benefits that are not less favourable</q> than its own.[[lsl_tas]]",
            "Some industries have portable long service leave, where service with several employers adds up in a fund. In NSW, workers in building and construction, contract cleaning and community services <q>may be eligible for portable long service leave</q>;[[lsl_nsw]] "
            "Victoria's Act excludes employees covered by the <q>Construction Industry Long Service Leave Act 1997</q>;[[lsl_vic]] Queensland's refers to <q>the Building and Construction Industry (Portable Long Service Leave) Act 1991</q>.[[lsl_qld]] "
            "We have not read those schemes: for a job in one of these industries, go to the scheme itself."]),
        ("employers", "For employers: continuity and records", [
            "The rule that most often decides a claim is continuity of service, and here too the states differ. In New South Wales a dismissal breaks service when the employer <q>does not re-employ the worker within 2 months</q>;[[lsl_nsw]] "
            "in Victoria employment stays continuous <q>if the employee is re-employed by the employer within 12 weeks after the termination</q>;[[lsl_vic]] "
            "for Queensland casuals the limit is a break of <q>more than 3 months</q> between contracts.[[lsl_qld]]",
            "Records outlive the job. The NSW guidance says <q>The employer must keep these records for at least 6 years following the termination of the workers employment</q>;[[lsl_nsw]] "
            "the WA Act requires each record to be kept <q>for not less than 7 years after that</q>.[[lsl_wa]] "
            "Long service leave is an employment entitlement. Payroll tax and super are separate obligations: see the <a href=\"/calculator/\">payroll tax calculator</a>, the page on <a href=\"/payday-super/\">Payday Super</a>, "
            "and ask the revenue office of your state how leave payments count in taxable wages."]),
    ],
    "non_letti": ("On {data} the official long service leave pages and legislation websites of South Australia, the Australian Capital Territory and the Northern Territory refused our checking server. "
                  "We do not go round such blocks, and we do not copy figures from other websites. So this page prints no number for these three: read the official source."),
}
# link ufficiali mostrati per gli Stati non letti (nessuna cifra)
LINK_NON_LETTI = {
    "sa": [("SafeWork SA: long service leave", "https://www.safework.sa.gov.au/workers/wages-and-conditions/long-service-leave"),
           ("South Australian Legislation", "https://www.legislation.sa.gov.au/")],
    "act": [("WorkSafe ACT: long service leave", "https://www.worksafe.act.gov.au/laws-and-compliance/long-service-leave"),
            ("ACT Legislation Register", "https://www.legislation.act.gov.au/")],
    "nt": [("Northern Territory Government: long service leave", "https://nt.gov.au/employ/for-employees-in-nt/holidays-and-leave/long-service-leave"),
           ("Northern Territory Legislation", "https://legislation.nt.gov.au/")],
}
