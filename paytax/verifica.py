"""Controlli di Payroll Tax by State (paytax/sito/) prima di pubblicare.

Uso (dalla radice del repository):
    python3 paytax/verifica.py              # controlli sui file (senza rete)
    python3 paytax/verifica.py --rete       # + rilettura di tutte le fonti ufficiali (HTTP 200 e frasi ancora presenti)
    python3 paytax/verifica.py --browser    # + Playwright: 375 e 1280 px, chiaro e scuro, calcolatore (verifica_browser.js)

Cosa controlla:
 1. Fonti: ogni fonte di dati/fonti.json letta con HTTP 200, impronta SHA-256 e tutte le frasi cercate trovate, oppure
    dichiarata non letta con il motivo (ATO, ACT Revenue Office, NT Treasury: 403 Cloudflare, mai aggirato).
    Con --rete le rilegge oggi; "Last updated" più recente del nostro controllo = avviso.
 2. Parametri: ogni cifra di dati/giurisdizioni.json (soglie, aliquote, rapporti) è scritta in una frase trovata
    nella sua pagina ufficiale; aliquote tra 0 e 10 %; anno fiscale non scaduto.
 3. Esempi ufficiali (dati/esempi_ufficiali.json): ricalcolati con motore.py e con il JS pubblicato; tabella RevenueSA,
    scaglioni ACT, regole NT, soglie mensili NSW, soglie delle sovrattasse VIC.
 4. JS = Python: il motore nel file app.*.js pubblicato e motore.py danno gli stessi numeri su 5.000 casi casuali
    (anni parziali, regionali, gruppi grandi, Stati a zero); coerenza (nessuna imposta negativa, soglia ripartita ≤ piena).
 5. Numeri stampati: risultato statico della home e dati del calcolatore uguali al motore; nessun segnaposto.
 6. FAQ: ogni domanda viene da una ricerca salvata (dati/domanda.json, gl=au) o da una ricerca con volume misurato in
    Australia (dati/volumi-2026-11-13.json, volume > 0); JSON-LD FAQPage = testo visibile.
 6b. Ricerche misurate (genera.RICERCHE_PAGINA): ogni ricerca ha volume > 0 nel file misurato; la prima di ogni pagina ha
    tutte le parole nel titolo, le altre in titolo + h1 + descrizione + FAQ della pagina; titoli e descrizioni unici,
    descrizioni ≤ 160 caratteri; il file misurato non contiene chiavi.
 6d. Public holidays (dati/public_holidays.json): ogni riga ha fonte letta con HTTP 200, indirizzo, data di lettura e la frase
    della fonte da cui viene; il giorno della settimana scritto dalla fonte e quello atteso per nome coincidono con il calendario;
    le righe «rule» escono di nuovo dalle regole di festivi.py; Good Friday uguale in tutti gli Stati e al calcolo della Pasqua;
    ogni <time> e ogni data scritta nei testi delle pagine è una riga di quello Stato; gli Stati senza fonte letta (SA, NT) non
    mostrano date; il riquadro «next public holiday» è quello calcolato sui dati.
 6e. Redundancy pay, annual leave loading, casual loading (dati/fair_work.json, lavoro.py): le tabelle delle sezioni 117 e 119 e le
    soglie (12 mesi, 15 dipendenti, 45 anni, 4 settimane di ferie) rilette dentro le frasi citate del Fair Work Act e confrontate con i
    dati e con le tabelle stampate; le percentuali 17.5% e 25% presenti nella clausola letta di ogni award; i tre calcolatori JS delle
    pagine uguali a lavoro.py e a un ricalcolo indipendente fatto dalle frasi della legge; nessun numero, percentuale o importo nei
    testi che non stia in una frase letta; nessuna cifra nella sezione sulle imposte (sito dell'ATO non leggibile).
 6f. National minimum wage e Parental Leave Pay (dati/paga.json, paga.py): ogni cifra riletta dentro la frase della fonte in cui è scritta
    (paga oraria e settimanale su business.gov.au, 1° luglio nel Fair Work Act, giorni, 7,6 ore, limiti, prove e doveri del datore nel
    Paid Parental Leave Act) e dentro i file grezzi salvati; le fonti non leggibili restano segnate come non lette e la pagina lo dice;
    le cifre stampate nelle due pagine uguali ai dati; nessun numero, importo o data nei testi che non stia in una frase letta; i due
    calcolatori JS uguali a paga.py e a un ricalcolo indipendente con decimali esatti; collegamenti da e verso le pagine vicine.
 7. Struttura: canonical, titoli, descrizioni, link interni e ancore, sitemap = pagine con canonical, file accessori,
    contatore GoatCounter in ogni pagina, fonti con data di controllo in ogni pagina di contenuto; parole del contenuto proprio
    (solo <main>, senza calcolatore, fonti, griglie e avviso): almeno 500, almeno 900 per payday-super, regional-rates,
    what-changed-2026-27 e how-we-check; modulo Netlify "corrections" con honeypot e consenso; spazio pubblicitario
    sempre dopo il calcolatore.
 8. Monetizzazione: controlli comuni (monetizzazione.py); nessun link di affiliazione finché i riquadri sono spenti;
    il riquadro, se acceso, ha rel="sponsored noopener" e la riga di trasparenza.
 9. Niente dati personali, niente nomi di modelli AI nei file del sito e nel codice.
"""
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from datetime import date
from decimal import ROUND_HALF_UP, Decimal as Dec
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent
SITO = RADICE / "sito"
sys.path.insert(0, str(RADICE))
sys.path.insert(0, str(RADICE / "raccolta"))
import genera as G  # noqa: E402
import monetizzazione as MON  # noqa: E402
import motore  # noqa: E402

ERRORI = []
AVVISI = []


def errore(m):
    ERRORI.append(m)


def testo(html):
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def pagine():
    return sorted(SITO.rglob("*.html"))


# 29/12/2026: pagine noindex,follow ammesse (festività senza date: elenco ufficiale non letto), fuori dalla sitemap e dai menu
NOINDEX_AMMESSE = {f"public-holidays/{s}/" for s in G.PH.ORDINE if G.PH.STATI[s].get("non_letta")}


def percorso_di(f):
    rel = f.relative_to(SITO).as_posix()
    return rel[:-len("index.html")] if rel.endswith("index.html") else rel


MESI = {m.lower(): i + 1 for i, m in enumerate(G.MESI)}


def data_agg(t):
    """'Last updated: 01 July 2026' / 'Updated: 29 September 2026' / 'Last updated on: 28/10/2026' -> date."""
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", t)
    if m:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(r"(\d{1,2}) ([A-Za-z]+) (\d{4})", t)
    if m and m.group(2).lower() in MESI:
        return date(int(m.group(3)), MESI[m.group(2).lower()], int(m.group(1)))
    return None


# ---------------------------------------------------------------- 1. fonti
def controlla_fonti(rete):
    lette = non_lette = frasi = 0
    controllo = G.CONTROLLO
    for fid, f in G.FONTI.items():
        e = G.ESITI.get(fid)
        if not e:
            errore(f"fonte {fid}: nessun esito in dati/fonti.json (lanciare raccolta/fonti.py)")
            continue
        if f.get("non_letta"):
            non_lette += 1
            if not (f.get("motivo") and e.get("motivo")):
                errore(f"fonte {fid}: non letta senza motivo scritto")
            continue
        lette += 1
        if e.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", e.get("sha256", "")):
            errore(f"fonte {fid}: HTTP {e.get('http')} o impronta mancante")
        trovate = e.get("trovate", {})
        mancano = [c for c, ok in trovate.items() if not ok]
        if mancano or set(trovate) != set(f.get("cerca", [])):
            errore(f"fonte {fid}: frasi non trovate o non controllate: {mancano or sorted(set(f.get('cerca', [])) - set(trovate))}")
        frasi += len(trovate)
        d = data_agg(e.get("aggiornata", "")) if e.get("aggiornata") else None
        if d and d > controllo:
            AVVISI.append(f"fonte {fid}: la pagina dice «{e['aggiornata']}», dopo il nostro controllo del {controllo}: rileggere le cifre")
    if rete:
        import fonti as RF
        for fid, f in G.FONTI.items():
            if f.get("non_letta"):
                continue
            nuovo = RF.controlla(fid, f)
            if nuovo["http"] != 200:
                errore(f"fonte {fid}: oggi HTTP {nuovo['http']} (registrata 200)")
                continue
            mancano = [c for c, ok in nuovo.get("trovate", {}).items() if not ok]
            if mancano:
                errore(f"fonte {fid}: oggi mancano le frasi {mancano}: la pagina è cambiata, ricontrollare le cifre")
            vecchia = G.ESITI.get(fid, {}).get("aggiornata")
            if nuovo.get("aggiornata") and nuovo.get("aggiornata") != vecchia:
                AVVISI.append(f"fonte {fid}: data della pagina cambiata ({vecchia} -> {nuovo['aggiornata']})")
            if nuovo.get("sha256") != G.ESITI.get(fid, {}).get("sha256"):
                AVVISI.append(f"fonte {fid}: il testo è cambiato dall'ultima lettura (le frasi controllate ci sono ancora)")
    print(f"1. Fonti: {lette} lette con HTTP 200 e impronta, {frasi} frasi trovate, {non_lette} non lette con motivo scritto"
          f"{' (rilette oggi in rete)' if rete else ''}.")


# ---------------------------------------------------------------- 2. parametri
def num_it(x, sep=","):
    return f"{x:,.0f}".replace(",", sep)


def controlla_parametri():
    P = G.P
    trovate = {fid: [c for c, ok in G.ESITI.get(fid, {}).get("trovate", {}).items() if ok] for fid in G.FONTI}

    def deve(fid, frammento, cosa):
        if not any(frammento in c for c in trovate.get(fid, [])):
            errore(f"parametro {cosa}: «{frammento}» non è in nessuna frase trovata nella fonte {fid}")

    def pc(x):
        return f"{x:g}%"
    deve("nsw_rates", f"${num_it(P['nsw']['soglia'])}", "nsw.soglia")
    deve("nsw_rates", pc(P["nsw"]["aliquota"]), "nsw.aliquota")
    v = P["vic"]
    deve("vic_rates", f"${num_it(v['soglia'])}", "vic.soglia")
    deve("vic_rates", pc(v["aliquota"]), "vic.aliquota")
    deve("vic_rates", pc(v["regionale"]), "vic.regionale")
    deve("vic_rates", f"it is {v['phase_quota']:g}%", "vic.phase_quota")
    deve("vic_rates", f"between ${num_it(v['phase_da'])} and ${num_it(v['phase_a'])}", "vic.phase_da/a")
    deve("vic_rates", f"above ${v['sovrattasse'][0][0] / 1e6:g} million will pay a combined {v['sovrattasse'][0][1]:g}%", "vic.sovrattasse[0]")
    deve("vic_rates", f"above ${v['sovrattasse'][1][0] / 1e6:g} million will pay a combined {v['sovrattasse'][0][1] + v['sovrattasse'][1][1]:g}%", "vic.sovrattasse[1]")
    q = P["qld"]
    deve("qld_rates", f"${q['soglia'] / 1e6:g} million", "qld.soglia")
    deve("qld_deductions", f"$1 for every ${q['rapporto']}", "qld.rapporto")
    deve("qld_rates", f"{q['aliquota']:g}% for employers or groups of employers who pay ${q['aliquota_alta_da'] / 1e6:g} million or less", "qld.aliquota")
    deve("qld_rates", f"{q['aliquota_alta']:g}% for employers or groups of employers who pay more than", "qld.aliquota_alta")
    deve("qld_regional", f"{q['aliquota'] - q['sconto_regionale']:g}% for employers", "qld.sconto_regionale")
    deve("qld_regional", f"more than ${q['regionale_max'] / 1e6:g} million", "qld.regionale_max")
    deve("portal_rates", f"Additional {q['levy'][0][1]:g}% (primary rate) more than ${q['levy'][0][0] / 1e6:g} million", "qld.levy[0]")
    deve("portal_rates", f"+ {q['levy'][1][1]:g}% (additional rate) more than ${q['levy'][1][0] / 1e6:g} million", "qld.levy[1]")
    w = P["wa"]
    deve("wa_calc", f"${num_it(w['soglia'])} - [", "wa.soglia")
    deve("wa_calc", f"upper threshold of ${num_it(w['soglia_superiore'])}", "wa.soglia_superiore")
    deve("wa_calc", f"payroll tax rate is {w['aliquota']:g}%", "wa.aliquota")
    tv = w["soglia"] / (w["soglia_superiore"] - w["soglia"])
    if abs(tv - 2 / 13) > 1e-12:
        errore(f"wa: tapering value {tv} diverso da 2/13 scritto dall'ufficio")
    sa = P["sa"]
    deve("sa_act", f"TA or threshold amount is ${num_it(sa['soglia'], ' ')}", "sa.soglia")
    deve("sa_act", f"EA is ${num_it(sa['deduzione'], ' ')}", "sa.deduzione")
    deve("sa_act", f"more than ${num_it(sa['piena_da'], ' ')}, R is {sa['aliquota']:g}%", "sa.piena_da/aliquota")
    t = P["tas"]
    deve("tas_rates", f"0 to {num_it(t['soglia'], ' ')} 0 {num_it(t['soglia'] + 1, ' ')} to {num_it(t['soglia2'], ' ')} {t['aliquota1']:g} {num_it(t['soglia2'] + 1, ' ')} and above {t['aliquota2']:g}", "tas")
    a = P["act"]
    deve("act_det2026", f"is ${num_it(a['soglia'], ' ')}", "act.soglia")
    prec = a["soglia"]
    for lim, al in a["scaglioni"]:
        if lim is None:
            deve("act_det2026", f"more than ${prec / 1e6:g} million {al:g} per cent", "act.scaglione finale")
        else:
            deve("act_det2026", f"more than ${prec / 1e6:g} million but not more than ${lim / 1e6:g} million {al:g} per cent", f"act.scaglione {lim}")
            prec = lim
    n = P["nt"]
    deve("nt_act", f"TA or threshold amount means ${num_it(n['soglia'], ' ')}", "nt.soglia")
    deve("nt_act", f"the rate of payroll tax is {n['aliquota']:g}%", "nt.aliquota")
    deve("nt_act", f"is {n['aliquota_alta']:g}% if either", "nt.aliquota_alta")
    deve("nt_act", f"the threshold amount is ${num_it(n['aliquota_alta_da'], ' ')}", "nt.aliquota_alta_da")
    for s in motore.ORDINE:
        for k, x in P[s].items():
            if ("aliquota" in k and not k.endswith("_da")) or k == "regionale":
                if not 0 < x < 10:
                    errore(f"{s}.{k} = {x}: aliquota fuori scala")
    oggi = date.today()
    fine = date.fromisoformat(G.GJ["fine"])
    if oggi > fine:
        errore(f"oggi {oggi} è dopo la fine dell'anno fiscale {G.ANNO} ({fine}): aggiornare i dati (NOTE.md, procedura del 1° luglio)")
    if G.GIORNI_ANNO != (fine - date.fromisoformat(G.GJ["inizio"])).days + 1:
        errore("giorni_anno non coincide con le date dell'anno fiscale")
    print(f"2. Parametri {G.ANNO}: ogni soglia e aliquota delle 8 giurisdizioni è scritta nella sua fonte ufficiale; anno fiscale in corso.")


# ---------------------------------------------------------------- motore JS pubblicato
def js_motore():
    f = next((SITO / "assets").glob("app.*.js"))
    js = f.read_text(encoding="utf-8")
    parte = js.split("(function(){")[0]
    if "function calcola(" not in parte:
        errore("JS: motore non trovato nel file pubblicato")
    return parte


def esegui_js(casi):
    """casi: [{"P": parametri, "salari", "giorni", "rv", "rq"}] -> risultati del JS pubblicato."""
    prog = js_motore() + "\nconst fs=require('fs');const C=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));" \
        "console.log(JSON.stringify(C.map(function(c){return calcola(c.P,c.salari,c.giorni,365,c.rv,c.rq);})));"
    with tempfile.TemporaryDirectory() as d:
        pj, pc = Path(d) / "m.js", Path(d) / "c.json"
        pj.write_text(prog, encoding="utf-8")
        pc.write_text(json.dumps(casi), encoding="utf-8")
        r = subprocess.run(["node", str(pj), str(pc)], capture_output=True, text=True, timeout=300)
    if r.returncode:
        errore(f"node non esegue il motore JS: {r.stderr[:400]}")
        return None
    return json.loads(r.stdout)


def uguali(a, b):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def confronta(py, js, nome):
    diff = []
    for k in ("W", "f", "totale", "extra", "complessivo", "mensile"):
        if not uguali(py[k], js[k]):
            diff.append(f"{k} {py[k]} vs {js[k]}")
    if py["non_calcolati"] != js["non_calcolati"] or len(py["righe"]) != len(js["righe"]):
        diff.append("righe o non calcolati diversi")
    else:
        for rp, rj in zip(py["righe"], js["righe"]):
            for k in ("soglia", "imponibile", "aliquota", "tassa", "extra"):
                if not uguali(rp[k], rj[k]):
                    diff.append(f"{rp['s']}.{k} {rp[k]} vs {rj[k]}")
            if rp["stato"] != rj["stato"] or rp["avvisi"] != rj["avvisi"]:
                diff.append(f"{rp['s']} stato/avvisi {rp['stato']}{rp['avvisi']} vs {rj['stato']}{rj['avvisi']}")
    if diff:
        errore(f"JS ≠ Python ({nome}): " + "; ".join(diff[:4]))
    return not diff


# ---------------------------------------------------------------- 3. esempi ufficiali
def parametri_con(over):
    par = json.loads(json.dumps(G.P))
    for s, v in (over or {}).items():
        par[s].update(v)
    return par


def controlla_esempi():
    E = G.ESEMPI
    casi_js, n = [], 0
    for c in E["casi"]:
        if c["fonte"] not in G.FONTI:
            errore(f"esempio {c['id']}: fonte {c['fonte']} inesistente")
        par = parametri_con(c.get("parametri"))
        giorni = c.get("giorni", 365)
        res = motore.calcola(par, c["salari"], giorni, 365)
        casi_js.append({"P": par, "salari": c["salari"], "giorni": giorni, "rv": False, "rq": False})
        per = {r["s"]: r for r in res["righe"]}
        for chiave, atteso in c["atteso"].items():
            s, campo = chiave.split(".")
            div = 1
            if "/" in campo:
                campo, d = campo.split("/")
                div = int(d)
            v = per[s][campo] / div
            n += 1
            if abs(v - atteso) > c["toll"]:
                errore(f"esempio ufficiale {c['id']}: {chiave} = {v:.4f}, l'ufficio scrive {atteso} (tolleranza {c['toll']})")
    js = esegui_js(casi_js)
    if js:
        for c, cj, r in zip(E["casi"], casi_js, js):
            confronta(motore.calcola(cj["P"], cj["salari"], cj["giorni"], 365), r, "esempio " + c["id"])
    # tabella indicativa RevenueSA: ogni riga entro 0,01 punti dalla formula della legge
    righe = E["sa_tabella"]["righe"]
    peggiore = 0.0
    for W, tab in righe:
        r = motore.calcola_stato("sa", G.P, W, W, 1.0)
        nostro = (r["aliquota"] or 0) * 100
        peggiore = max(peggiore, abs(nostro - tab))
        if abs(nostro - tab) > 0.01 + 1e-9:
            errore(f"SA: con ${W:,} la formula dà {nostro:.4f}%, la tabella RevenueSA {tab}%")
    if len(righe) != 200:
        errore(f"SA: attese 200 righe della tabella, trovate {len(righe)}")
    # scaglioni ACT
    for W, al in E["scaglioni_act"]["casi"]:
        r = motore.calcola_stato("act", G.P, W, W, 1.0)
        if not uguali(r["aliquota"], al / 100):
            errore(f"ACT: con ${W:,} aliquota {r['aliquota']} invece di {al}%")
    # regole NT
    for c in E["nt_legge"]["casi"]:
        W = c["W"]
        r = motore.calcola_stato("nt", G.P, W, W, 1.0)
        if "AD" in c and not uguali(r["soglia"], c["AD"]):
            errore(f"NT: con ${W:,} deduzione {r['soglia']} invece di {c['AD']}")
        if "R" in c and not uguali(r["aliquota"], c["R"] / 100):
            errore(f"NT: con ${W:,} aliquota {r['aliquota']} invece di {c['R']}%")
    for giorni, atteso in E["soglie_mensili_nsw"]["casi"]:
        if math.floor(G.P["nsw"]["soglia"] * giorni / 365 + 0.5) != atteso:
            errore(f"NSW: soglia mensile di {giorni} giorni diversa da {atteso}")
    for c in E["soglie_sovrattasse_vic"]["casi"]:
        v = c["lim"] * c["q"] * c["giorni"] / 365  # stessa espressione del motore (lim × q × f)
        if abs(v - c["atteso"]) > c["toll"]:
            errore(f"VIC sovrattasse: soglia {v:.2f} invece di {c['atteso']}")
    legge = sum(1 for c in E["casi"] if c.get("legge"))
    print(f"3. Esempi: {len(E['casi']) - legge} ufficiali + {legge} dalla formula della legge (VIC anno parziale), {n} cifre entro la tolleranza, anche nel JS; tabella RevenueSA {len(righe)} righe "
          f"(scarto massimo {peggiore:.4f} punti); {len(E['scaglioni_act']['casi'])} limiti ACT; {len(E['nt_legge']['casi'])} regole NT; soglie mensili NSW e sovrattasse VIC.")


# ---------------------------------------------------------------- 4. JS = Python su casi casuali + coerenza
def casi_casuali(n, seme=20261111):
    rnd = random.Random(seme)
    scale = [0, 50_000, 300_000, 900_000, 1_250_000, 1_600_000, 2_400_000, 4_000_000, 7_000_000, 12_000_000, 60_000_000, 140_000_000, 400_000_000]
    casi = []
    for i in range(n):
        sal = {}
        k = rnd.choice([1, 1, 2, 3, 4, 8])
        for s in rnd.sample(motore.ORDINE, k):
            base = rnd.choice(scale)
            sal[s] = round(base * rnd.uniform(0.5, 1.6), rnd.choice([0, 2])) if base else 0
        if rnd.random() < 0.25:
            sal["altro"] = rnd.choice([0, 500_000, 3_000_000, 20_000_000])
        giorni = rnd.choice([365] * 6 + [1, 31, 120, 184, 200, 300, 364])
        casi.append({"P": G.P, "salari": sal, "giorni": giorni, "rv": rnd.random() < 0.3, "rq": rnd.random() < 0.3})
    # casi limite scritti a mano: soglie esatte e confini degli scaglioni
    for s, W in [("nsw", 1_200_000), ("vic", 3_000_000), ("vic", 5_000_000), ("qld", 6_500_000), ("qld", 10_400_000), ("wa", 1_000_000), ("wa", 7_500_000),
                 ("sa", 1_500_000), ("sa", 1_700_000), ("tas", 1_250_000), ("tas", 2_000_000), ("act", 1_750_000), ("act", 20_000_000), ("act", 150_000_001),
                 ("nt", 2_500_000), ("nt", 7_500_000), ("nt", 100_000_000), ("qld", 350_000_001), ("vic", 100_000_001)]:
        for giorni in (365, 200):
            casi.append({"P": G.P, "salari": {s: W}, "giorni": giorni, "rv": True, "rq": True})
    return casi


def controlla_js_python():
    casi = casi_casuali(5000)
    js = esegui_js(casi)
    if js is None:
        return
    ok = 0
    incoerenti = 0
    piene = {"nsw": "soglia", "vic": "soglia", "qld": "soglia", "wa": "soglia", "sa": "deduzione", "tas": "soglia", "act": "soglia", "nt": "soglia"}
    for i, (c, rj) in enumerate(zip(casi, js)):
        py = motore.calcola(c["P"], c["salari"], c["giorni"], 365, c["rv"], c["rq"])
        if confronta(py, rj, f"caso casuale {i}"):
            ok += 1
        for r in py["righe"]:
            if r["tassa"] < 0 or r["extra"] < 0 or r["imponibile"] < 0 or r["soglia"] < 0:
                incoerenti += 1
                errore(f"caso {i}: valori negativi in {r['s']}: {r}")
            elif r["stato"] in ("ok",) and r["soglia"] > G.P[r["s"]][piene[r["s"]]] + 1e-6 and r["s"] != "qld":
                incoerenti += 1
                errore(f"caso {i}: soglia ripartita {r['soglia']:.2f} oltre la soglia piena di {r['s']}")
            elif r["aliquota"] is not None and not 0 <= r["aliquota"] < 0.1:
                incoerenti += 1
                errore(f"caso {i}: aliquota {r['aliquota']} fuori scala in {r['s']}")
        if len(ERRORI) > 40:
            break
    print(f"4. Calcolatore: JS pubblicato e motore.py uguali in {ok} casi su {len(casi)} (casuali e limite); {incoerenti} incoerenze.")


# ---------------------------------------------------------------- 5. numeri stampati
def controlla_stampati():
    t = (SITO / "index.html").read_text(encoding="utf-8")
    res = motore.calcola(G.P, G.ESEMPIO_HOME, 365, 365)
    m = re.search(r'data-o="totale">([^<]+)<', t)
    if not m or m.group(1) != G.soldi(res["complessivo"]):
        errore(f"home: totale stampato {m.group(1) if m else '?'} invece di {G.soldi(res['complessivo'])}")
    for r in res["righe"]:
        m = re.search(rf'data-o="tassa-{r["s"]}">([^<]+)<', t)
        if not m or m.group(1) != G.soldi(r["tassa"]):
            errore(f"home: imposta {r['s']} stampata {m.group(1) if m else '?'} invece di {G.soldi(r['tassa'])}")
    n = 0
    for f in pagine():
        h = f.read_text(encoding="utf-8")
        for blocco in re.findall(r'<script type="application/json" id="calc-dati">(.*?)</script>', h, re.S):
            d = json.loads(blocco)
            n += 1
            if d["parametri"] != G.P or d["giorni_anno"] != G.GIORNI_ANNO:
                errore(f"{f.relative_to(SITO)}: parametri del calcolatore diversi da dati/giurisdizioni.json")
            for c in d["campi"]:
                if not re.search(rf'name="{c}"', h):
                    errore(f"{f.relative_to(SITO)}: campo {c} del calcolatore assente")
        if re.search(r"\{(bc|s|g|ANNO)\}|\[\[[a-z_, ]+\]\]|\bNone\b|\bnan\b", testo(h)):
            errore(f"{f.relative_to(SITO)}: segnaposto o valore vuoto nel testo")
    print(f"5. Numeri stampati: risultato della home uguale al motore; {n} calcolatori con i parametri di {G.ANNO}; nessun segnaposto.")


# ---------------------------------------------------------------- 6. FAQ
FILE_VOLUMI = RADICE / "dati" / "volumi-2026-11-13.json"
FILE_VOLUMI_TUTTI = sorted((RADICE / "dati").glob("volumi-*.json"))  # 13/11/2026 e 7/12/2026 (super guarantee e scadenze del super)


def volumi_au():
    """Ricerche misurate in Australia con volume > 0 (api.seodata.dev, 13/11/2026 e misure successive in dati/volumi-*.json)."""
    out = {}
    for f in FILE_VOLUMI_TUTTI:
        d = json.loads(f.read_text(encoding="utf-8"))
        out.update({k: v["volume"] for k, v in d["au"].items() if (v.get("volume") or 0) > 0})
    return out


def controlla_faq():
    tutte = set()
    for v in json.loads((RADICE / "dati" / "domanda.json").read_text(encoding="utf-8"))["radici"].values():
        if isinstance(v, list):
            tutte |= set(v)
    misurate = volumi_au()
    for x in G.FAQ:
        if x["ricerca"] not in tutte and x["ricerca"] not in misurate:
            errore(f"FAQ «{x['q']}»: la ricerca «{x['ricerca']}» non è nell'autocompletamento salvato né tra le ricerche misurate")
        for i in x["fonti"]:
            if i not in G.FONTI:
                errore(f"FAQ «{x['q']}»: fonte {i} inesistente")
        # citazioni tra virgolette: parola per parola dentro una frase controllata (e trovata) di una fonte della FAQ
        esiti = json.loads((RADICE / "dati" / "fonti.json").read_text(encoding="utf-8"))["fonti"]
        for cit in re.findall(r"“([^”]+)”", x["a"]):
            if not any(cit in c and esiti.get(i, {}).get("trovate", {}).get(c) for i in x["fonti"] if i in G.FONTI
                       for c in G.FONTI[i]["cerca"]):
                errore(f"FAQ «{x['q']}»: citazione non trovata parola per parola nelle frasi controllate delle sue fonti: «{cit}»")
    n = 0
    for f in pagine():
        t = f.read_text(encoding="utf-8")
        for blocco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            d = json.loads(blocco)
            if d.get("@type") != "FAQPage":
                continue
            visibile = re.sub(r"\s*\[\d+\](,\[\d+\])*", "", testo(t))
            for q in d["mainEntity"]:
                n += 1
                if re.sub(r"\s+", " ", q["name"]) not in visibile:
                    errore(f"{f.relative_to(SITO)}: domanda JSON-LD non visibile: {q['name']}")
                if re.sub(r"\s+", " ", q["acceptedAnswer"]["text"]) not in visibile:
                    errore(f"{f.relative_to(SITO)}: risposta JSON-LD diversa dal testo: {q['name']}")
    if n != len(G.FAQ):
        errore(f"FAQ: {n} domande nelle pagine, {len(G.FAQ)} in dati/faq.json")
    # 7/12/2026: ogni citazione <q>…</q> di una pagina è parola per parola dentro una frase controllata e trovata di una fonte
    frasi_ok = [c for i, f_ in G.FONTI.items() for c in f_.get("cerca", []) if esiti.get(i, {}).get("trovate", {}).get(c)]
    nq = 0
    for f in pagine():
        for cit in re.findall(r"<q>(.*?)</q>", f.read_text(encoding="utf-8"), re.S):
            nq += 1
            c = unescape(re.sub(r"\s+", " ", cit))
            if not any(c in fr for fr in frasi_ok):
                errore(f"{f.relative_to(SITO)}: citazione <q> non trovata parola per parola nelle frasi controllate delle fonti: «{c}»")
    da_misura = sum(1 for x in G.FAQ if x["ricerca"] in misurate and x["ricerca"] not in tutte)
    print(f"6. FAQ: {n} domande da ricerche vere (autocompletamento gl=au; {da_misura} da ricerche misurate in Australia); JSON-LD FAQPage uguale al testo visibile; "
          f"{nq} citazioni <q> nelle pagine, tutte parola per parola nelle fonti.")


# ---------------------------------------------------------------- 6c. long service leave (11/12/2026)
LSL_MESI = "January|February|March|April|May|June|July|August|September|October|November|December"
LSL_NUM = re.compile(r"\d+[⅓⅔]|\d+(?:[.,]\d+)*(?:/\d+)?")


def lsl_frazioni(t):
    """«8 2/3», «8 2 / 3» -> 8⅔; «4 1/3» -> 4⅓ (le fonti scrivono la frazione in modi diversi)."""
    t = re.sub(r"(\d+) 2 ?/ ?3(?!\d)", "\\1⅔", t)
    return re.sub(r"(\d+) 1 ?/ ?3(?!\d)", "\\1⅓", t)


def lsl_numeri(t):
    return set(LSL_NUM.findall(lsl_frazioni(t)))


def lsl_testo_citabile(html):
    """Testo nostro di una pagina long service leave in cui ogni numero deve avere la sua frase: <main> senza citazioni <q>, rimandi,
    elenco delle fonti, calcolatore, blocchi data-nostro (numeri calcolati da noi), griglie, avviso finale. Tolti anche gli anni nei
    nomi delle leggi e i numeri degli articoli, che non sono cifre della regola."""
    m = re.search(r"<main\b.*?</main>", html, re.S)
    t = m.group(0) if m else html
    for pat in (r"<script\b.*?</script>", r"<q>.*?</q>", r'<sup class="ref">.*?</sup>', r'<section class="fonti-box".*?</section>', r'<section class="card calc".*?</section>',
                r"<(div|span|p)\b[^>]*\bdata-nostro\b[^>]*>.*?</\1>", r'<p class="disclaimer">.*?</p>', r'<ul class="griglia[^"]*">.*?</ul>', r"<nav\b.*?</nav>"):
        t = re.sub(pat, " ", t, flags=re.S)
    t = testo(t)
    t = re.sub(r"\b(Act|Regulation|Award) (19|20)\d\d\b", r"\1", t)
    t = re.sub(r"\bthe (19|20)\d\d Act\b", "the Act", t)
    t = re.sub(r"\b[Ss]ections? \d+[A-Z]?(\(\w+\))*( (to|and|or) \d+[A-Z]?(\(\w+\))*)?", "section", t)
    return t


def controlla_lsl():
    L = G.LSL
    D = L.DATI
    esiti = G.ESITI
    lsl_fonti = [i for i in G.FONTI if i.startswith("lsl_")]
    trovate = {i: [c for c in G.FONTI[i].get("cerca", []) if esiti.get(i, {}).get("trovate", {}).get(c)] for i in lsl_fonti}
    # 1. Stati letti e non letti
    for s in D["ordine"]:
        st = D["stati"][s]
        pag = SITO / "long-service-leave" / s / "index.html"
        if "fonte" in st:
            e = esiti.get(st["fonte"], {})
            if G.FONTI[st["fonte"]].get("non_letta") or e.get("http") != 200 or not trovate[st["fonte"]]:
                errore(f"long service leave {s}: la fonte {st['fonte']} non è letta con HTTP 200 e frasi trovate")
            if not pag.exists():
                errore(f"long service leave {s}: manca la pagina dello Stato")
        else:
            if not G.FONTI[st["non_letta"]].get("non_letta"):
                errore(f"long service leave {s}: fonte {st['non_letta']} non segnata come non letta")
            if pag.exists() or s in D["regole"] or s in D["fasce"] or s in D["tabella"] or s in L.PAGINE or any(c["stato"] == s for c in D["cifre"]):
                errore(f"long service leave {s}: Stato con fonte non leggibile ma con pagina, regola o cifre")
    # 2. ogni cifra ha la sua frase, trovata nella fonte, e il numero sta nella frase
    permessi = {}
    for c in D["cifre"]:
        if c["fonte"] != D["stati"][c["stato"]].get("fonte") or c["frase"] not in trovate.get(c["fonte"], []):
            errore(f"long service leave {c['stato']}: frase non controllata o non trovata nella fonte {c['fonte']}: «{c['frase'][:70]}»")
            continue
        nella_frase = lsl_numeri(c["frase"])
        for n in c["mostra"]:
            if n not in nella_frase:
                errore(f"long service leave {c['stato']}: la cifra {n} non è nella frase «{c['frase'][:70]}»")
            permessi.setdefault(c["stato"], set()).add(n)
    tutti = set().union(*permessi.values()) if permessi else set()
    # 3. ogni numero scritto da noi nelle pagine, nella tabella, nelle note del calcolatore e nelle regole ha la sua frase
    date_ok = {G.data_lunga(esiti[i]["letto_il"]) for i in lsl_fonti if esiti.get(i, {}).get("letto_il")}
    frasi_tutte = " ".join(c for i in lsl_fonti for c in trovate[i])

    def controlla_testo(dove, t, ammessi):
        for d in re.findall(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", t):
            if d not in date_ok and d not in frasi_tutte:
                errore(f"{dove}: data «{d}» che non è la data di lettura di una fonte né sta in una frase controllata")
        t = re.sub(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", " ", t)
        fuori = sorted(lsl_numeri(t) - ammessi)
        if fuori:
            errore(f"{dove}: numeri senza la loro frase nella fonte (dati/long_service_leave.json, cifre): {fuori}")
        return len(lsl_numeri(t))

    n_num = 0
    pagine_lsl = {"": tutti}
    pagine_lsl.update({s: permessi.get(s, set()) for s in L.LETTI})
    for s, ammessi in pagine_lsl.items():
        f = SITO / "long-service-leave" / s / "index.html" if s else SITO / "long-service-leave" / "index.html"
        if not f.exists():
            errore(f"long service leave: manca {f.relative_to(SITO)}")
            continue
        html_ = f.read_text(encoding="utf-8")
        n_num += controlla_testo(str(f.relative_to(SITO)), lsl_testo_citabile(html_), ammessi)
        if "General information, not legal or workplace advice" not in html_ or "award" not in html_ or "portable" not in html_:
            errore(f"{f.relative_to(SITO)}: manca la nota «non è consulenza, contano award, accordi e regole portatili»")
        if s and not re.search(r"read on \d{1,2} [A-Z][a-z]+ 20\d\d", testo(html_)):
            errore(f"{f.relative_to(SITO)}: manca la data di lettura della fonte")
    for s in L.LETTI:
        for x in D["fasce"][s]:
            controlla_testo(f"long_service_leave.json fasce {s}", lsl_testo_citabile(x["congedo"] + " " + x["fine"]), permessi.get(s, set()))
        controlla_testo(f"long_service_leave.json tabella {s}", lsl_testo_citabile(" ".join(D["tabella"][s].values())), permessi.get(s, set()))
        controlla_testo(f"lsl.py FORMULE {s}", L.FORMULE[s], permessi.get(s, set()) | {"52"})  # 52 settimane l'anno: conversione nostra dichiarata (Victoria)
    indice = (SITO / "long-service-leave" / "index.html").read_text(encoding="utf-8") if (SITO / "long-service-leave" / "index.html").exists() else ""
    for s in L.NON_LETTI:
        riga = re.search(rf'<tr id="{s}">(.*?)</tr>', indice, re.S)
        if not riga or "Not checked by us: read the official source" not in riga.group(1) or lsl_numeri(testo(re.sub(r"<span class=\"small\">.*?</span>|<sup.*?</sup>", " ", riga.group(1), flags=re.S))):
            errore(f"long service leave indice: la riga {s} deve dire «Not checked by us: read the official source» senza cifre")
    for s in L.LETTI:
        fid = D["stati"][s]["fonte"]
        if f'href="{G.url_fonte(fid)}"' not in indice.replace("&amp;", "&") or f"read {G.lsl_letto(fid)}" not in indice:
            errore(f"long service leave indice: la riga {s} non ha la fonte con la data di lettura")
    # 4. calcolo: esempi ufficiali, risultato stampato, JS della pagina = Python
    for e in D["esempi_ufficiali"]:
        anni = e["anni"] if "anni" in e else L.anni_tra(e["dal"], e["al"])
        v = L.calcola(e["stato"], anni)[e["voce"]]
        if abs(v - e["atteso"]) > 0.006 or any(fr not in trovate.get(e["fonte"], []) for fr in e["frasi"]):
            errore(f"long service leave: esempio ufficiale «{e['descr']}» atteso {e['atteso']}, calcolato {v:.4f} (o frase non trovata)")
    if G.lsl_risultato("nsw", 10) not in indice:
        errore("long service leave indice: il risultato stampato del calcolatore non è quello di lsl.calcola")
    casi = [(s, a + m / 12) for s in L.LETTI for a in range(0, 46) for m in (0, 1, 6, 11)]
    mjs = re.search(r"/\*lsl-inizio\*/(.*?)/\*lsl-fine\*/", indice, re.S)
    mdati = re.search(r'<script type="application/json" id="lsl-dati">(.*?)</script>', indice, re.S)
    diversi = None
    if not mjs or not mdati:
        errore("long service leave indice: calcolatore o dati del calcolatore assenti")
    else:
        prog = (mjs.group(1) + ";var D=" + mdati.group(1) + ";var casi=" + json.dumps(casi)
                + ";console.log(JSON.stringify(casi.map(function(c){var r=lslCalc(D,c[0],c[1]);return [r.congedo,r.fine];})));")
        r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=120)
        if r.returncode:
            errore("long service leave: il JS del calcolatore non gira: " + r.stderr.strip()[-300:])
        else:
            js = json.loads(r.stdout)
            diversi = 0
            for (s, a), (c, fi) in zip(casi, js):
                py = L.calcola(s, a)
                if abs(py["congedo"] - c) > 1e-9 or abs(py["fine"] - fi) > 1e-9 or c < 0 or fi < 0 or c > fi + 1e-9:
                    diversi += 1
            if diversi:
                errore(f"long service leave: JS e Python diversi (o incoerenti) in {diversi} casi su {len(casi)}")
    print(f"6c. Long service leave: {len(L.LETTI)} Stati con fonte letta ({', '.join(L.LETTI)}), {len(L.NON_LETTI)} senza cifre ({', '.join(L.NON_LETTI)}: fonte non leggibile); "
          f"{len(D['cifre'])} cifre ognuna con la sua frase trovata nella fonte; {n_num} numeri diversi nei testi delle {len(pagine_lsl)} pagine, tutti coperti; "
          f"{len(D['esempi_ufficiali'])} esempi ufficiali ricalcolati; calcolatore JS = Python in {len(casi)} casi.")


# ---------------------------------------------------------------- 6e. redundancy pay, annual leave loading, casual loading (13/12/2026)
FW_RE_119 = re.compile(r"(\d+) At least (\d+) years?(?: but less than (\d+) years?)? (\d+) weeks?")
FW_RE_117 = re.compile(r"(\d+) (?:Not more than (\d+) years?|More than (\d+) years?(?: but not more than (\d+) years?)?) (\d+) weeks?")


def fw_testo_citabile(html):
    """Testo nostro di una delle tre pagine: come per il long service leave, più i numeri delle clausole degli award."""
    t = lsl_testo_citabile(html)
    return re.sub(r"\b[Cc]lauses? \d+(\.\d+)*(\([a-z0-9]+\))*", "clause", t)


def dec_tondo(x):
    """Centesimi interi, a metà in su, con aritmetica decimale esatta (ricalcolo indipendente dai float del calcolatore)."""
    return int(Dec(x).quantize(Dec(1), rounding=ROUND_HALF_UP))


def dec_cent(dollari):
    return dec_tondo(Dec(str(dollari)) * 100)


def fw_node(prog):
    with tempfile.TemporaryDirectory() as d:
        pj = Path(d) / "fw.js"
        pj.write_text(prog, encoding="utf-8")
        r = subprocess.run(["node", str(pj)], capture_output=True, text=True, timeout=300)
    if r.returncode:
        errore("pagine Fair Work: il JS del calcolatore non gira: " + r.stderr.strip()[-300:])
        return None
    return json.loads(r.stdout)


def controlla_lavoro():
    FW = G.FW
    D = FW.DATI
    esiti = G.ESITI
    fw_fonti = [i for i in G.FONTI if i.startswith("fw_")]
    trovate = {i: [c for c in G.FONTI[i].get("cerca", []) if esiti.get(i, {}).get("trovate", {}).get(c)] for i in fw_fonti}
    for i in fw_fonti:
        if G.FONTI[i].get("non_letta"):
            continue
        if esiti.get(i, {}).get("http") != 200 or not trovate[i] or len(trovate[i]) != len(G.FONTI[i]["cerca"]):
            errore(f"pagine Fair Work: la fonte {i} non è letta con HTTP 200 e tutte le frasi trovate")
    for i in ("fw_ato_redundancy", "fw_fwo", "fw_fwc"):
        if not G.FONTI.get(i, {}).get("non_letta"):
            errore(f"pagine Fair Work: la fonte {i} deve restare segnata come non letta finché non si legge davvero (e allora si riscrive il testo)")

    def frase_ok(voce, nome):
        ok = voce["frase"] in trovate.get(voce["fonte"], [])
        if not ok:
            errore(f"fair_work.json {nome}: la frase non è tra quelle trovate nella fonte {voce['fonte']}")
        return ok

    # 1. tabelle e soglie rilette dentro le frasi della legge
    righe119, righe117 = [], []
    if frase_ok(D["s119"], "s119"):
        m = FW_RE_119.findall(D["s119"]["frase"])
        righe119 = [{"da": int(da), "a": int(a) if a else None, "settimane": int(w)} for _, da, a, w in m]
        if [int(n) for n, *_ in m] != list(range(1, len(m) + 1)) or righe119 != D["s119"]["righe"]:
            errore(f"sezione 119: la tabella dei dati non è quella scritta nella frase della legge ({righe119})")
        for x, y in zip(righe119, righe119[1:]):
            if x["a"] != y["da"]:
                errore("sezione 119: le righe della legge non sono contigue")
    if frase_ok(D["s117"], "s117"):
        m = FW_RE_117.findall(D["s117"]["frase"])
        righe117 = [{"oltre": int(o) if o else None, "fino": int(f1 or f2) if (f1 or f2) else None, "settimane": int(w)} for _, f1, o, f2, w in m]
        if [int(x[0]) for x in m] != list(range(1, len(m) + 1)) or righe117 != D["s117"]["righe"]:
            errore(f"sezione 117: la tabella dei dati non è quella scritta nella frase della legge ({righe117})")
    if frase_ok(D["s117_extra"], "s117_extra"):
        m = re.search(r"increase the period by (\d+) week if the employee is over (\d+) years old and has completed at least (\d+) years", D["s117_extra"]["frase"])
        if not m or [int(x) for x in m.groups()] != [D["s117_extra"]["settimane"], D["s117_extra"]["eta_oltre"], D["s117_extra"]["anni_min"]]:
            errore("sezione 117: settimana in più, età o anni diversi dalla frase della legge")
    for nome, pat, campi in (("s121", r"is less than (\d+) months", ["min_mesi"]), ("s23", r"fewer than (\d+) employees", ["soglia"]),
                             ("s87", r"\(a\) (\d+) weeks of paid annual leave; or \(b\) (\d+) weeks of paid annual leave", ["settimane", "settimane_turnisti"])):
        if frase_ok(D[nome], nome):
            m = re.search(pat, D[nome]["frase"])
            if not m or [int(x) for x in m.groups()] != [D[nome][c] for c in campi]:
                errore(f"fair_work.json {nome}: numeri diversi dalla frase della legge")
    for chiave in ("loading_ferie", "loading_casual"):
        pct = f"{D[chiave]['default']:g}%"
        for a in D[chiave]["award"]:
            if frase_ok(a, f"{chiave} {a['fonte']}"):
                if pct not in a["frase"] or a.get("mostra", a["frase"]) not in a["frase"] or pct not in a.get("mostra", a["frase"]):
                    errore(f"fair_work.json {chiave}: {pct} non è nella clausola letta di {a['fonte']}, o la parte mostrata non è nella frase")
                if a["clausola"] not in G.FONTI[a["fonte"]]["titolo"]:
                    errore(f"fair_work.json {chiave}: la clausola {a['clausola']} non è nel titolo della fonte {a['fonte']}")
    if FW.LOADING_FERIE != 17.5 or FW.LOADING_CASUAL != 25 or FW.INIZIO_FERIE["pct"] != FW.LOADING_FERIE or FW.INIZIO_CASUAL["pct"] != FW.LOADING_CASUAL:
        errore("pagine Fair Work: le percentuali iniziali dei calcolatori non sono quelle delle clausole lette")

    # 2. pagine: tabelle stampate, avviso, data di lettura, numeri dei testi
    pag = {}
    for nome in FW.PAGINE:
        f = SITO / nome / "index.html"
        if not f.exists():
            errore(f"pagine Fair Work: manca /{nome}/")
            continue
        pag[nome] = f.read_text(encoding="utf-8")
    numeri_frasi = lsl_numeri(" ".join(c for i in fw_fonti for c in trovate[i]))
    frasi_tutte = " ".join(c for i in fw_fonti for c in trovate[i])
    date_ok = {G.data_lunga(esiti[i]["letto_il"]) for i in fw_fonti if esiti.get(i, {}).get("letto_il")}
    n_num = 0
    for nome, html_ in pag.items():
        dove = f"{nome}/index.html"
        if "General information, not legal or workplace advice" not in html_ or "General information, not tax advice" in html_:
            errore(f"{dove}: avviso della pagina mancante, o avviso del payroll tax presente")
        if not re.search(r"read on \d{1,2} [A-Z][a-z]+ 20\d\d", testo(html_)) or f"read on {G.fw_letto()}" not in testo(html_):
            errore(f"{dove}: manca la data di lettura della fonte")
        if "an award, enterprise agreement or contract can give more" not in html_:
            errore(f"{dove}: manca la frase «an award, enterprise agreement or contract can give more»")
        i, j = html_.find('class="ad-slot"'), html_.find('id="calculator"')
        if j < 0 or (0 <= i < j):
            errore(f"{dove}: calcolatore assente o spazio pubblicitario prima del calcolatore")
        t = fw_testo_citabile(html_)
        for d in re.findall(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", t):
            if d not in date_ok and d not in frasi_tutte:
                errore(f"{dove}: data «{d}» che non è la data di lettura di una fonte né sta in una frase controllata")
        t = re.sub(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", " ", t)
        fuori = sorted(lsl_numeri(t) - numeri_frasi)
        if fuori:
            errore(f"{dove}: numeri che non stanno in nessuna frase letta delle fonti fw_*: {fuori}")
        n_num += len(lsl_numeri(t))
        if "$" in t:
            errore(f"{dove}: importo in dollari fuori dal calcolatore e dai blocchi data-nostro")
        for pc in set(re.findall(r"\d+(?:\.\d+)?%", t)):
            citate = [c for i in fw_fonti if i.startswith("fw_award_") and f'href="{G.url_fonte(i)}"' in html_ for c in trovate[i]]
            if pc not in ("17.5%", "25%") or not any(pc in c for c in citate):
                errore(f"{dove}: percentuale {pc} che non sta in una clausola letta di un award citato nella pagina")
    red = pag.get("redundancy-pay", "")
    if red:
        for attr, righe, etich, frase in (("data-fw-t119", D["s119"]["righe"], FW.etichetta_119, D["s119"]["frase"]),
                                          ("data-fw-t117", D["s117"]["righe"], FW.etichetta_117, D["s117"]["frase"])):
            m = re.search(rf"<table class=\"dati\" {attr}>.*?<tbody>(.*?)</tbody>", red, re.S)
            celle = re.findall(r"<tr><td>(.*?)</td><td class=\"n\">(.*?)</td></tr>", m.group(1)) if m else []
            stampata = " ".join(f"{n} {unescape(a)} {unescape(b)}" for n, (a, b) in enumerate(celle, 1))
            if not celle or not frase.endswith(stampata) or len(celle) != len(righe):
                errore(f"redundancy-pay: la tabella stampata ({attr}) non è parola per parola quella della frase della legge")
        for n in set(re.findall(r"\b(\d+) weeks?\b", fw_testo_citabile(red))):
            if not re.search(rf"\b{n} weeks?\b", " ".join(trovate.get("fw_act_term", []))):
                errore(f"redundancy-pay: «{n} weeks» non sta in nessuna frase letta del Fair Work Act")
        m = re.search(r'<h2 id="tax">.*?(?=<h2 |<div class="nota">)', red, re.S)
        tassa = testo(re.sub(r'<sup class="ref">.*?</sup>', " ", m.group(0), flags=re.S)) if m else ""
        if not tassa or re.search(r"[\d$%]", tassa) or "is set by the ATO" not in tassa or "which we could not open" not in tassa or f'href="{G.url_fonte("fw_ato_redundancy")}"' not in red:
            errore("redundancy-pay: la sezione sulle imposte deve rimandare all'ATO senza nessuna cifra")
        if "can give more" not in red or "We print no award, agreement or contract figure" not in red:
            errore("redundancy-pay: manca la frase su award, accordi e contratti")
    # collegamenti dalle pagine vicine
    for da, verso in (("index.html", FW.PERCORSI), ("long-service-leave/index.html", FW.PERCORSI), ("public-holidays/index.html", FW.PERCORSI)):
        f = SITO / da
        tt = f.read_text(encoding="utf-8") if f.exists() else ""
        m = re.search(r"<main\b.*?</main>", tt, re.S)
        corpo = re.sub(r'<ul class="griglia[^"]*">.*?</ul>', " ", m.group(0), flags=re.S) if m else ""
        for u in verso:
            if f'href="/{u}"' not in corpo:
                errore(f"{da}: manca il collegamento nel testo verso /{u}")

    # 3. calcolatori: risultato stampato, JS della pagina = lavoro.py = ricalcolo indipendente dalle frasi della legge
    n_casi = 0
    if red:
        i = FW.INIZIO_RED
        if FW.html_redundancy(i["anni"], i["mesi"], i["paga"], i["eta"], i["piccola"]) not in red:
            errore("redundancy-pay: il risultato stampato del calcolatore non è quello di lavoro.redundancy")
        mjs = re.search(r"/\*fw-red-inizio\*/(.*?)/\*fw-red-fine\*/", red, re.S)
        mdati = re.search(r'<script type="application/json" id="fw-red-dati">(.*?)</script>', red, re.S)
        msol = re.search(r"function fwTondo\(x\)\{.*?\}(?=function fwNum)", red, re.S)
        if not mjs or not mdati or not msol:
            errore("redundancy-pay: calcolatore, dati del calcolatore o funzione degli importi assenti")
        else:
            casi = [(m_, p_, e, pic) for m_ in range(0, 50 * 12 + 1) for p_ in (0, 850.5, 1200, 1999.99) for e in (20, 44, 45, 46, 60) for pic in (False, True)]
            importi = [0, 0.004, 0.005, 0.015, 1, 1.005, 1.115, 2.675, 999.995, 1000, 1234.5, 12000, 1234567.891, 31999.84]
            js = fw_node(mjs.group(1) + ";" + msol.group(0) + ";var D=" + mdati.group(1) + ";var casi=" + json.dumps(casi) + ";var imp=" + json.dumps(importi)
                         + ";console.log(JSON.stringify({r:casi.map(function(c){var r=fwRed(D,c[0],c[1],c[2],c[3]);return [r.settimane,r.importo,r.preavviso,r.extra];}),s:imp.map(function(x){return fwSoldi(fwCent(x));})}));")
            if js:
                diversi = 0
                for (m_, p_, e, pic), (sett, imp, pre, extra) in zip(casi, js["r"]):
                    py = FW.redundancy(m_, p_, e, pic)
                    # ricalcolo indipendente: righe lette dalle frasi della legge, soglie lette dalle frasi
                    anni = m_ // 12
                    o_sett = 0
                    if not pic and m_ >= D["s121"]["min_mesi"]:
                        o_sett = next((r["settimane"] for r in righe119 if anni >= r["da"] and (r["a"] is None or anni < r["a"])), 0)
                    o_pre = next((r["settimane"] for r in righe117 if (r["oltre"] is None or m_ > r["oltre"] * 12) and (r["fino"] is None or m_ <= r["fino"] * 12)), None)
                    o_extra = 1 if (e >= 45 and m_ >= 24) else 0  # età all'ultimo compleanno: da 45 compiuti si è «over 45 years old»
                    if (sett, pre, extra) != (py["settimane"], py["preavviso"], py["extra"]) or imp != py["importo"] \
                            or (sett, pre, extra) != (o_sett, (o_pre or 0) + o_extra, o_extra) or imp != o_sett * dec_cent(p_) \
                            or not 0 <= sett <= 16 or not 1 <= pre <= 5 or (pic and sett) or (m_ < 12 and sett):
                        diversi += 1
                if diversi:
                    errore(f"redundancy-pay: JS, lavoro.py e ricalcolo dalle frasi della legge diversi (o incoerenti) in {diversi} casi su {len(casi)}")
                if js["s"] != [FW.soldi(FW.cent(x)) for x in importi] or js["s"] != [f"${dec_cent(x) // 100:,}.{dec_cent(x) % 100:02d}" for x in importi]:
                    errore(f"redundancy-pay: gli importi scritti dal JS sono diversi da quelli di Python: {js['s']}")
                n_casi += len(casi)
    griglia = [(p_, s, pc) for p_ in (0, 0.01, 1.005, 26.55, 640.37, 987.65, 1200, 2500, 9999.99) for s in (0, 0.5, 1, 2.5, 4, 5, 6.2, 52) for pc in (0, 10, 17.5, 20, 25, 33.3, 100)]
    for nome, segno, fn, py, stampato, diretto in (
            ("annual-leave-loading", "fw-all", "fwAll", lambda a, b, c: list(FW.ferie(a, b, c).values()), FW.html_ferie(**FW.INIZIO_FERIE),
             lambda a, b, c: (lambda base: [base, dec_tondo(base * Dec(str(c)) / 100), base + dec_tondo(base * Dec(str(c)) / 100)])(dec_tondo(dec_cent(a) * Dec(str(b))))),
            ("casual-loading", "fw-cas", "fwCas", lambda a, b, c: list(FW.casual(a, c, b).values()), FW.html_casual(**FW.INIZIO_CASUAL),
             lambda a, b, c: (lambda bc, ex: [ex, bc + ex, dec_tondo((bc + ex) * Dec(str(b)))])(dec_cent(a), dec_tondo(dec_cent(a) * Dec(str(c)) / 100)))):
        html_ = pag.get(nome, "")
        if not html_:
            continue
        if stampato not in html_:
            errore(f"{nome}: il risultato stampato del calcolatore non è quello di lavoro.py")
        mjs = re.search(rf"/\*{segno}-inizio\*/(.*?)/\*{segno}-fine\*/", html_, re.S)
        if not mjs:
            errore(f"{nome}: calcolatore assente")
            continue
        ordine = "c[0],c[1],c[2]" if nome == "annual-leave-loading" else "c[0],c[2],c[1]"
        campi = "[r.base,r.loading,r.totale]" if nome == "annual-leave-loading" else "[r.extra,r.orario,r.totale]"
        maiuto = re.search(r"function fwTondo\(x\)\{.*?\}(?=function fwNum)", html_, re.S)
        js = fw_node((maiuto.group(0) if maiuto else "") + ";" + mjs.group(1) + ";var casi=" + json.dumps(griglia) + f";console.log(JSON.stringify(casi.map(function(c){{var r={fn}({ordine});return {campi};}})));")
        if js:
            diversi = 0
            for (a, b, c), ris in zip(griglia, js):
                # centesimi interi: uguali a lavoro.py e al ricalcolo con decimali esatti (arrotondamento a metà in su a ogni passo)
                if list(ris) != list(py(a, b, c)) or list(ris) != list(diretto(a, b, c)) or min(ris) < 0:
                    diversi += 1
            if diversi:
                errore(f"{nome}: JS, lavoro.py e formula diretta diversi in {diversi} casi su {len(griglia)}")
            n_casi += len(griglia)
    print(f"6e. Redundancy pay, annual leave loading, casual loading: tabelle delle sezioni 117 ({len(righe117)} righe) e 119 ({len(righe119)} righe) rilette nelle frasi della legge "
          f"e uguali ai dati e alle tabelle stampate; soglie 12 mesi, 15 dipendenti, 45 anni, 4 settimane dalle frasi; {len(D['loading_ferie']['award'])} clausole con 17.5% e "
          f"{len(D['loading_casual']['award'])} con 25% lette negli award; {n_num} numeri nei testi delle {len(pag)} pagine, tutti in frasi lette; nessuna cifra fiscale; "
          f"calcolatori JS = Python = ricalcolo indipendente in {n_casi} casi.")


# ---------------------------------------------------------------- 6f. national minimum wage, Parental Leave Pay (14/12/2026)
PG_RE_RIGHE = re.compile(r"\(a\) for a child born before (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child; or \(b\) for a child born between (\d{1,2} [A-Z][a-z]+ \d{4}) and (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) "
                         r"flexible PPL days for the child; or \(c\) for a child born between (\d{1,2} [A-Z][a-z]+ \d{4}) and (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child; or "
                         r"\(d\) for a child born on or after (\d{1,2} [A-Z][a-z]+ \d{4})—(\d+) flexible PPL days for the child\.")


def pg_testo_citabile(html):
    """Testo nostro di una delle due pagine: come per le pagine Fair Work, tolte anche le celle data-nostro (numeri calcolati da noi)."""
    html = re.sub(r"<td\b[^>]*\bdata-nostro\b[^>]*>.*?</td>", " ", html, flags=re.S)
    return re.sub(r"\b[Ss]ections? \d+[A-Z]*(\(\w+\))*", "section", fw_testo_citabile(html))


def pg_senza_virgole(numeri):
    return {n.replace(",", "") for n in numeri}


def controlla_paga():
    PG = G.PG
    D = PG.DATI
    esiti = G.ESITI
    N, L = D["nmw"], D["plp"]
    pg_fonti = [i for i in G.FONTI if i.startswith(("mw_", "plp_"))]
    trovate = {i: [c for c in G.FONTI[i].get("cerca", []) if esiti.get(i, {}).get("trovate", {}).get(c)] for i in G.FONTI}
    for i in pg_fonti:
        if G.FONTI[i].get("non_letta"):
            continue
        if esiti.get(i, {}).get("http") != 200 or not trovate[i] or len(trovate[i]) != len(G.FONTI[i]["cerca"]):
            errore(f"minimum wage / Parental Leave Pay: la fonte {i} non è letta con HTTP 200 e tutte le frasi trovate")
        if not G.FONTI[i]["url"].startswith(("https://business.gov.au/", "https://www.legislation.gov.au/", "https://awards.fairwork.gov.au/")):
            errore(f"minimum wage / Parental Leave Pay: la fonte {i} non è su un sito ufficiale letto")
    for i in D["non_lette"]:
        if not G.FONTI.get(i, {}).get("non_letta") or esiti.get(i, {}).get("sha256") or esiti.get(i, {}).get("trovate"):
            errore(f"minimum wage / Parental Leave Pay: la fonte {i} deve restare segnata come non letta, senza frasi, finché non si legge davvero")
    if set(D["non_lette"]) != {"fw_fwc", "fw_fwo", "plp_sa", "plp_dss"}:
        errore("paga.json: elenco delle fonti non lette cambiato: riscrivere i testi delle due pagine")

    # 1. ogni frase dei dati è dentro una frase trovata della sua fonte e dentro il file grezzo salvato; i numeri si rileggono nella frase
    import fonti as RF
    import importlib.util  # raccolta/paga.py ha lo stesso nome del modulo dei testi (G.PG): si carica dal suo percorso
    spec = importlib.util.spec_from_file_location("raccolta_paga", RADICE / "raccolta" / "paga.py")
    RP = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(RP)
    grezzi = {}
    for fid, nome in RP.FILE_GREZZI.items():
        f = RP.GREZZI / nome
        if not f.exists():
            errore(f"raccolta/grezzi/paga/{nome}: file grezzo mancante (lanciare raccolta/paga.py)")
            continue
        grezzi[fid] = RF.testo_html(f.read_bytes())

    def frase_ok(fid, frase, nome):
        ok = any(frase in c for c in trovate.get(fid, []))
        if not ok:
            errore(f"paga.json {nome}: la frase non è dentro una frase trovata della fonte {fid}")
        if fid in grezzi and frase not in grezzi[fid]:
            errore(f"paga.json {nome}: la frase non è nel file grezzo salvato della fonte {fid}")
            ok = False
        return ok

    def iso(s_):
        g, m, a = s_.split()
        return date(int(a), G.MESI.index(m) + 1, int(g)).isoformat()

    def rileggi(fid, frase, nome, modello, attesi, conv=float):
        if not frase_ok(fid, frase, nome):
            return
        m = re.search(modello, frase)
        if not m or [conv(x.replace(",", "")) if not re.search(r"[A-Za-z]", x) else iso(x) for x in m.groups()] != attesi:
            errore(f"paga.json {nome}: i numeri dei dati non sono quelli scritti nella frase della fonte ({m.groups() if m else 'modello non trovato'} ≠ {attesi})")

    rileggi(N["fonte_orario"], N["frase_orario"], "paga oraria", r"From (\d{1,2} [A-Z][a-z]+ \d{4}),.*will be \$([\d.,]+) per hour, or \$([\d.,]+) per week\.", [N["dal"], N["orario"], N["settimanale_tonda"]])
    rileggi(N["fonte_settimanale"], N["frase_settimanale"], "paga settimanale", r"is \$([\d.,]+) per week \(for a (\d+)-hour week\) or \$([\d.,]+) per hour", [N["settimanale"], N["ore_settimana"], N["orario"]])
    rileggi(N["fonte_orario"], N["frase_primo_periodo"], "primo periodo di paga", r"on or after (\d{1,2} [A-Z][a-z]+ \d{4})\.", [N["dal"]])
    frase_ok(N["fonte_orario"], N["pubblicata"], "data della notizia")
    # conferma: le stesse due cifre nella riga C13 / V2 del Manufacturing Award consolidato alla stessa data (riscontro, non equivalenza con l'order)
    C = N["conferma"]
    rileggi(C["fonte"], C["frase_riga"], "riga C13 dell'award", r"C13 / V2 ([\d.]+) ([\d.]+)$", [N["settimanale"], N["orario"]])
    rileggi(C["fonte"], C["frase_consolidamento"], "consolidamento dell'award", r"up to and including (\d{1,2} [A-Z][a-z]+ \d{4})$", [N["dal"]])
    if N["dal"] != "2026-07-01" or round(N["settimanale"] / N["ore_settimana"], 2) != N["orario"] or round(N["settimanale"]) != N["settimanale_tonda"]:
        errore("paga.json: paga oraria, settimanale e data non coerenti tra loro (o non del 1° luglio 2026)")
    R = D["revisione"]
    if frase_ok(R["fonte"], R["frase"], "sezione 287(1)"):
        m = re.search(r"comes into operation on (\d{1,2}) ([A-Z][a-z]+) in the next financial year", R["frase"])
        if not m or (int(m.group(1)), G.MESI.index(m.group(2)) + 1) != (R["giorno"], R["mese"]) or (R["giorno"], R["mese"]) != (1, 7):
            errore("paga.json revisione: giorno e mese diversi dalla frase della sezione 287(1)")
    frase_ok(R["fonte"], R["compilazione"], "compilazione del Fair Work Act")
    frase_ok(L["fonte"], L["compilazione"], "compilazione del Paid Parental Leave Act")
    for campo in ("compilazione",):
        if re.search(r"No\. (\d+)", R[campo]).group(1) not in PG.LEGGE_FW or re.search(r"No\. (\d+)", L[campo]).group(1) not in PG.LEGGE_PPL:
            errore("paga.py: il numero della compilazione scritto nei testi non è quello letto")
    tab = []
    for chiave, campo in (("frase_giorni", "giorni"), ("frase_giorni_con_partner", "giorni_con_partner")):
        if frase_ok(L["fonte"], L[chiave], chiave):
            g = PG_RE_RIGHE.search(L[chiave]).groups()
            righe = [(None, iso(g[0]), int(g[1])), (iso(g[2]), iso(g[3]), int(g[4])), (iso(g[5]), iso(g[6]), int(g[7])), (iso(g[8]), None, int(g[9]))]
            dati = [(r["da"], r.get("prima_del") if r["da"] is None else r["a"], r[campo]) for r in L["tabella"]]
            if righe != dati:
                errore(f"paga.json {chiave}: la tabella dei dati non è quella scritta nella frase della legge")
            tab.append(righe)
    ultima = L["tabella"][-1]
    if (L["giorni"], L["giorni_con_partner"], L["nati_dal"]) != (ultima["giorni"], ultima["giorni_con_partner"], ultima["da"]) or L["nati_dal"] != N["dal"]:
        errore("paga.json: giorni e data dell'ultima riga della tabella diversi dai campi usati nelle pagine")
    rileggi(L["fonte_settimane"], L["frase_settimane"], "26 settimane", r"increase to (\d+) weeks from (\d{1,2} [A-Z][a-z]+ \d{4})", [L["settimane"], L["nati_dal"]])
    if L["giorni"] != L["settimane"] * PG.GIORNI_SETTIMANA or PG.GIORNI_SETTIMANA != 5:
        errore("paga.py: i giorni della legge non sono le settimane di business.gov.au per cinque giorni")
    rileggi(L["fonte"], L["frase_ore_giorno"], "7,6 ore", r"is ([\d.]+) times the amount of the national minimum wage", [L["ore_giorno"]])
    rileggi(L["fonte"], L["frase_reddito"], "limiti di reddito", r"which is \$([\d,]+) until (\d{1,2} [A-Z][a-z]+ \d{4}) and then indexed\) or the family PPL income limit \(which is \$([\d,]+) until (\d{1,2} [A-Z][a-z]+ \d{4})",
            [L["limite_individuale_base"], L["limite_individuale_fino"], L["limite_famiglia_base"], L["limite_famiglia_fino"]])
    frase_ok(L["fonte"], L["frase_indicizzazione"], "indicizzazione")
    rileggi(L["fonte"], L["frase_lavoro"], "prova del lavoro", r"of (\d+) consecutive days.*at least (\d+) hours", [L["giorni_lavoro"], L["ore_lavoro"]])
    frase_ok(L["fonte"], L["frase_un_ora"], "un'ora di lavoro")
    rileggi(L["fonte"], L["frase_datore"], "datore", r"at least (\d+) consecutive flexible PPL days that are week days; and \(c\).*at least (\d+) months", [L["giorni_datore"], L["mesi_datore"]])
    rileggi(L["fonte"], L["frase_risposta"], "14 giorni", r"Within (\d+) days", [L["giorni_risposta"]])
    rileggi(L["fonte"], L["frase_registri"], "7 anni", r"keep for (\d+) years", [L["anni_registri"]])
    rileggi(D["sg"]["fonte"], D["sg"]["frase"], "super guarantee", r"means ([\d.]+)\.$", [D["sg"]["pct"]])
    for fid in ("mw_bga_pay", "mw_bga_news", "mw_act", "mw_award_c13", "plp_act"):
        if esiti.get(fid, {}).get("letto_il", "") < D["letto_il"]:
            errore(f"fonte {fid}: registrata in fonti.json prima della lettura di paga.json ({D['letto_il']}): rilanciare raccolta/fonti.py per quella fonte")

    # 2. pagine: cifre stampate uguali ai dati, avviso, data di lettura, fonti non lette dette, numeri e date dei testi
    ammesse = pg_fonti + ["super_rate_now"] + [i for i in G.FONTI if i.startswith("fw_award_")]
    frasi_tutte = " ".join(c for i in ammesse for c in trovate.get(i, []))
    numeri_frasi = pg_senza_virgole(lsl_numeri(frasi_tutte))
    date_ok = {G.data_lunga(esiti[i]["letto_il"]) for i in ammesse if esiti.get(i, {}).get("letto_il")}
    pag, n_num = {}, 0
    attese = {
        "minimum-wage": [PG.CIFRE["ora"], PG.CIFRE["sett"], f'{N["ore_settimana"]}-hour week', G.data_lunga(N["dal"]), "first full pay period", "could not read the order",
                         f'href="{G.url_fonte("fw_fwc")}"', f'href="{G.url_fonte("mw_bga_pay")}"', f'href="{G.url_fonte("mw_bga_news")}"', f'href="{G.url_fonte("mw_act")}"',
                         'href="/casual-loading/"', 'href="/parental-leave-pay/"', "annual wage review", f'href="{G.url_fonte("mw_award_c13")}"', "The same two amounts appear as the C13 / V2 minimum rate",
                         "we do not say the national minimum wage is tied to that classification", "Next order comes into operation", f'first full pay period starting on or after {G.data_lunga(N["dal"])}</td>'],
        "parental-leave-pay": [f'{L["giorni"]} days', f'{L["settimane"]} weeks', f'{L["giorni_con_partner"]} days', f'{PG.num(L["ore_giorno"])} times', PG.CIFRE["ora"], PG.CIFRE["lim_ind"], PG.CIFRE["lim_fam"],
                               f'of {L["giorni_lavoro"]} consecutive days', f'at least {L["ore_lavoro"]} hours', f'at least {L["giorni_datore"]} consecutive flexible PPL days', f'at least {L["mesi_datore"]} months',
                               f'Within {L["giorni_risposta"]} days', f'keep for {L["anni_registri"]} years', "no current limit", f'href="{G.url_fonte("plp_sa")}"', f'href="{G.url_fonte("plp_act")}"',
                               f'href="{G.url_fonte("fw_fwc")}"', 'href="/minimum-wage/"', 'href="/super-guarantee-rate/"', "paid by the ATO", "rounded to the nearest whole day", "subject to exceptions in the Act",
                               "For the births this page covers", f'max="{L["settimane"]}"', "fwNum(f,'settimane',0,D.giorni/D.giorni_settimana,0)"],
    }
    for nome in PG.PAGINE:
        f = SITO / nome / "index.html"
        if not f.exists():
            errore(f"minimum wage / Parental Leave Pay: manca /{nome}/")
            continue
        html_ = pag[nome] = f.read_text(encoding="utf-8")
        dove = f"{nome}/index.html"
        for pezzo in attese[nome]:
            if pezzo not in html_:
                errore(f"{dove}: manca «{pezzo}» (cifra dei dati, fonte o collegamento)")
        if "General information, not legal or workplace advice" not in html_ or "General information, not tax advice" in html_:
            errore(f"{dove}: avviso della pagina mancante, o avviso del payroll tax presente")
        # 29/12/2026: la riga delle fonti non lette è ora «Not verified by us: see the official page.» (spiegazione in /how-we-check/)
        if f"read on {G.pg_letto()}" not in testo(html_) or "Not verified by us: see the official page." not in html_:
            errore(f"{dove}: manca la data di lettura della fonte o la riga delle fonti non leggibili")
        i, j = html_.find('class="ad-slot"'), html_.find('id="calculator"')
        if j < 0 or (0 <= i < j):
            errore(f"{dove}: calcolatore assente o spazio pubblicitario prima del calcolatore")
        t = pg_testo_citabile(html_)
        for d in re.findall(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", t):
            if d not in date_ok and d not in frasi_tutte:
                errore(f"{dove}: data «{d}» che non è la data di lettura di una fonte né sta in una frase controllata")
        t = re.sub(rf"\b\d{{1,2}} (?:{LSL_MESI}) \d{{4}}\b", " ", t)
        fuori = sorted(pg_senza_virgole(lsl_numeri(t)) - numeri_frasi)
        if fuori:
            errore(f"{dove}: numeri che non stanno in nessuna frase letta delle fonti della pagina: {fuori}")
        n_num += len(lsl_numeri(t))
        for imp in set(re.findall(r"\$[\d,]+(?:\.\d+)?", t)):
            if imp.replace(",", "") not in frasi_tutte.replace(",", ""):
                errore(f"{dove}: importo {imp} che non sta in nessuna frase letta")
        for pc in set(re.findall(r"\d+(?:\.\d+)?%", t)):
            if not ((pc == f"{PG.LOADING_AWARD}%" and any(pc in c for i in ammesse if i.startswith("fw_award_") for c in trovate[i]) and 'href="/casual-loading/"' in html_)
                    or (pc == f"{PG.num(D['sg']['pct'])}%" and 'href="/super-guarantee-rate/"' in html_)):
                errore(f"{dove}: percentuale {pc} che non viene da una frase letta citata nella pagina")
    mw = pag.get("minimum-wage", "")
    if mw:
        m = re.search(r"<table class=\"dati\" data-pg-nmw>.*?<tbody>(.*?)</tbody>", mw, re.S)
        celle = re.findall(r"<tr><td>(.*?)</td><td class=\"n\"[^>]*>(.*?)</td>", m.group(1)) if m else []
        if [unescape(b) for _, b in celle[:3]] != [PG.CIFRE["ora"], PG.CIFRE["sett"], G.data_lunga(N["dal"])] or unescape(celle[4][1]) != G.data_lunga(PG.prossimo_cambio()) \
                or PG.prossimo_cambio() != f"{int(N['dal'][:4]) + 1}-07-01":
            errore("minimum-wage: la tabella stampata non ha le cifre dei dati")
        if re.search(r"4\.75", testo(mw)) or "special national minimum wages" not in mw or "We print none of the special rates" not in mw:
            errore("minimum-wage: percentuale dell'aumento stampata, o manca la frase sui minimi speciali non letti")
    pl = pag.get("parental-leave-pay", "")
    if pl:
        m = re.search(r"<table class=\"dati stack\" data-pg-giorni>.*?<tbody>(.*?)</tbody>", pl, re.S)
        righe = [[testo(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", r, re.S)] for r in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S)] if m else []
        attesa = [[G.pg_nato(r), str(r["giorni"]), str(r["giorni_con_partner"]), str(r["giorni"] - r["giorni_con_partner"]), f"{r['giorni'] / 5:g}"] for r in L["tabella"]]
        if righe != attesa or len(tab) != 2 or [x[2] for x in tab[0]] != [int(r[1]) for r in righe] or [x[2] for x in tab[1]] != [int(r[2]) for r in righe]:
            errore("parental-leave-pay: la tabella dei giorni stampata non è quella della sezione 31ABA")
        m = re.search(r'<h2 id="eligibility">.*?(?=<h2 )', pl, re.S)
        if not m or "no current limit" not in m.group(0) or re.search(r"\$[\d,]+", re.sub(r"<q>.*?</q>", "", m.group(0), flags=re.S).replace(PG.CIFRE["lim_ind"], "").replace(PG.CIFRE["lim_fam"], "")):
            errore("parental-leave-pay: la sezione sui limiti di reddito deve dare solo le due cifre di partenza della legge")
    # collegamenti dalle pagine vicine
    for da, verso in (("index.html", PG.PERCORSI), ("how-we-check/index.html", PG.PERCORSI), ("casual-loading/index.html", ("minimum-wage/",)),
                      ("minimum-wage/index.html", ("parental-leave-pay/", "casual-loading/", "super-guarantee-rate/", "payday-super/")),
                      ("parental-leave-pay/index.html", ("minimum-wage/", "super-guarantee-rate/", "payday-super/"))):
        f = SITO / da
        tt = f.read_text(encoding="utf-8") if f.exists() else ""
        m = re.search(r"<main\b.*?</main>", tt, re.S)
        corpo = re.sub(r'<ul class="griglia[^"]*">.*?</ul>', " ", m.group(0), flags=re.S) if m else ""
        for u in verso:
            if f'href="/{u}"' not in corpo:
                errore(f"{da}: manca il collegamento nel testo verso /{u}")
    sm = (SITO / "sitemap.xml").read_text(encoding="utf-8")
    for u in PG.PERCORSI:
        if f"<loc>{G.URL_SITO}/{u}</loc>" not in sm or not any(u == x for x, _ in G.MENU_M) or not any(u == x[0] for x in G.GUIDE):
            errore(f"/{u}: manca nella sitemap, nel menu del telefono o nella griglia delle guide")

    # 3. calcolatori: risultato stampato, JS della pagina = paga.py = ricalcolo indipendente dalle cifre rilette nelle frasi
    n_casi = 0
    ora_c, sett_c, ore_s = dec_cent(N["orario"]), dec_cent(N["settimanale"]), N["ore_settimana"]
    h_g, max_g, sg = Dec(str(L["ore_giorno"])), L["giorni"], Dec(str(D["sg"]["pct"]))

    def dir_mw(o, ore, pc):
        b = dec_cent(o)
        extra = dec_tondo(b * Dec(str(pc)) / 100)
        uff = b == ora_c and pc == 0 and ore == ore_s
        sett = sett_c if uff else dec_tondo((b + extra) * Dec(str(ore)))
        return [extra, b + extra, sett, sett * 52, uff]

    def dir_plp(sw, o):
        giorni = min(max_g, dec_tondo(Dec(str(sw)) * 5))
        b = dec_cent(o)
        imp = dec_tondo(giorni * b * h_g)
        return [giorni, dec_tondo(b * h_g), imp, dec_tondo(imp * sg / 100)]

    g_mw = [(o, ore, pc) for o in (0, 0.01, 1.005, 24.1, 26.44, 26.445, 30, 33.05, 99.99, 1234.5) for ore in (0, 0.25, 1, 7.6, 20, 37.5, 38, 40, 76, 168) for pc in (0, 17.5, 25, 33.3, 100)]
    g_plp = [(sw, o) for sw in (0, 0.2, 0.4, 0.5, 1, 2.5, 8, 12.6, 18, 22, 25.8, 26, 26.2, 30, 104) for o in (0, 0.01, 1.005, 24.1, 26.44, 26.445, 27.5, 30, 99.99)]
    for nome, segno, fn, griglia, py, diretto, stampato, campi, id_dati in (
            ("minimum-wage", "pg-mw", "pgMw", g_mw, lambda c: list(PG.paga_minima(*c).values()), lambda c: dir_mw(*c), PG.html_minima(**PG.INIZIO_MW),
             "[r.extra,r.orario,r.settimana,r.anno,r.ufficiale]", "pg-mw-dati"),
            ("parental-leave-pay", "pg-plp", "pgPlp", g_plp, lambda c: list(PG.plp(*c).values()), lambda c: dir_plp(*c), PG.html_plp(**PG.INIZIO_PLP),
             "[r.giorni,r.giorno,r.importo,r.super]", "pg-plp-dati")):
        html_ = pag.get(nome, "")
        if not html_:
            continue
        if stampato not in html_:
            errore(f"{nome}: il risultato stampato del calcolatore non è quello di paga.py")
        mjs = re.search(rf"/\*{segno}-inizio\*/(.*?)/\*{segno}-fine\*/", html_, re.S)
        mdati = re.search(rf'<script type="application/json" id="{id_dati}">(.*?)</script>', html_, re.S)
        maiuto = re.search(r"function fwTondo\(x\)\{.*?\}(?=function fwNum)", html_, re.S)
        if not mjs or not mdati or not maiuto:
            errore(f"{nome}: calcolatore, dati del calcolatore o funzione degli importi assenti")
            continue
        args = "c[0],c[1],c[2]" if nome == "minimum-wage" else "c[0],c[1]"
        js = fw_node(maiuto.group(0) + ";" + mjs.group(1) + ";var D=" + mdati.group(1) + ";var casi=" + json.dumps(griglia)
                     + f";console.log(JSON.stringify(casi.map(function(c){{var r={fn}(D,{args});return {campi};}})));")
        if js:
            diversi = sum(1 for c, ris in zip(griglia, js) if list(ris) != py(c) or list(ris) != diretto(c) or min(ris[:4]) < 0)
            if diversi:
                errore(f"{nome}: JS, paga.py e ricalcolo con decimali esatti diversi in {diversi} casi su {len(griglia)}")
            n_casi += len(griglia)
    # i due casi che la pagina stampa: 38 ore alla paga minima = cifra settimanale pubblicata; tutti i giorni = giorni × 7,6 × paga oraria
    r = PG.paga_minima(N["orario"], ore_s, 0)
    if not r["ufficiale"] or r["settimana"] != sett_c or r["anno"] != sett_c * 52 or PG.paga_minima(N["orario"], ore_s, 25)["ufficiale"] or PG.paga_minima(N["orario"], 37, 0)["settimana"] != ora_c * 37:
        errore("minimum-wage: 38 ore alla paga minima non danno la cifra settimanale pubblicata, o la regola si applica fuori da quel caso")
    r = PG.plp(L["settimane"], N["orario"])
    if r["giorni"] != max_g or Dec(r["importo"]) != (max_g * ora_c * h_g).quantize(Dec(1), rounding=ROUND_HALF_UP) or PG.plp(104, N["orario"])["giorni"] != max_g:
        errore("parental-leave-pay: il totale per tutti i giorni non è giorni × 7,6 × paga oraria, o il massimo della legge non è rispettato")
    print(f"6f. National minimum wage e Parental Leave Pay: {N['orario']} l'ora e {N['settimanale']} per {ore_s} ore dal {N['dal']} rilette nelle frasi di business.gov.au; "
          f"1° luglio dalla sezione 287; {max_g} giorni ({L['settimane']} settimane), {L['ore_giorno']} ore al giorno, limiti, prove e doveri del datore riletti nel Paid Parental Leave Act "
          f"e nei file grezzi; {len(D['non_lette'])} fonti non lette dichiarate; {n_num} numeri nei testi delle {len(pag)} pagine, tutti in frasi lette; "
          f"calcolatori JS = Python = ricalcolo con decimali esatti in {n_casi} casi.")


# ---------------------------------------------------------------- 6b. ricerche misurate -> titoli, h1, descrizioni
# ---------------------------------------------------------------- 6d. public holidays (13/12/2026)
PH_GIORNI = "Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday"
PH_DATA = re.compile(r"(?:\b(" + PH_GIORNI + r") )?\b(\d{1,2}) (" + LSL_MESI + r") (20\d\d)\b")
# giorno della settimana atteso per nome (0 = lunedì); i nomi con una data fissa stanno in PH_FISSE
PH_ATTESO = {"Good Friday": 4, "Easter Saturday": 5, "Saturday before Easter Sunday": 5, "The day after Good Friday (Easter Saturday)": 5, "Easter Sunday": 6, "Easter Monday": 0,
             "Labour Day": 0, "Eight Hours Day (Labour Day)": 0, "King's Birthday": 0, "King's Birthday (Birthday of the Sovereign)": 0, "Western Australia Day": 0, "Canberra Day": 0,
             "Reconciliation Day": 0, "Bank Holiday": 0, "Melbourne Cup Day": 1, "Friday before the AFL grand final": 4, "Royal Hobart Regatta": 0, "Recreation Day": 0,
             "King Island Show": 1, "Agfest": 4, "Burnie Show": 4, "Royal Launceston Show": 3, "Flinders Island Show": 4, "Royal Hobart Show": 3, "Devonport Show": 4}
PH_FISSE = {"New Year's Day": (1, 1), "Australia Day": (1, 26), "Anzac Day": (4, 25), "Christmas Day": (12, 25), "Boxing Day": (12, 26), "Christmas Eve, 6pm to midnight": (12, 24)}


def ph_principale(html):
    """Il <main> di una pagina delle festività senza l'elenco delle fonti, gli script e la griglia delle guide (testi di altre sezioni)."""
    m = re.search(r"<main\b.*?</main>", html, re.S)
    t = m.group(0) if m else html
    for pat in (r"<script\b.*?</script>", r'<section class="fonti-box".*?</section>', r'<h2>Guides</h2>\s*<ul class="griglia">.*?</ul>'):
        t = re.sub(pat, " ", t, flags=re.S)
    return t


def controlla_festivi():
    PH = G.PH
    D = PH.DATI
    esiti = G.ESITI
    oggi = date.today()

    def trovate(fid):
        return {c for c in G.FONTI[fid].get("cerca", []) if esiti.get(fid, {}).get("trovate", {}).get(c)}

    righe = D["righe"]
    letture = {e["letto_il"] for i, e in esiti.items() if i.startswith("ph_")} | {D["letto_il"], G.OGGI.isoformat()}
    # 1. ogni riga: fonte letta, indirizzo, data di lettura, frase trovata nella fonte, giorno della settimana coerente
    chiavi = set()
    venerdi = {int(a): date.fromisoformat(v) for a, v in D["venerdi_santo"].items()}
    calcolate = {("qld", a): PH.righe_qld(a, venerdi[a]) for a in D["anni"]}
    calcolate.update({("tas", a): PH.righe_tas(a, venerdi[a]) for a in D["anni"]})
    for r in righe:
        nome = f"public holidays {r['stato']} {r['data']} «{r['nome']}»"
        d = date.fromisoformat(r["data"])
        fid = r.get("fonte")
        if fid not in G.FONTI or G.FONTI[fid].get("non_letta") or esiti.get(fid, {}).get("http") != 200:
            errore(f"{nome}: fonte {fid} assente o non letta con HTTP 200")
            continue
        if not str(r.get("url", "")).startswith("https://") or r["url"] != G.FONTI[fid]["url"]:
            errore(f"{nome}: indirizzo della fonte assente o diverso da quello di {fid}")
        try:
            letta = date.fromisoformat(r.get("checked_on") or "")
            if not date(2026, 12, 13) <= letta <= oggi:
                errore(f"{nome}: data di lettura {letta} fuori dall'intervallo")
        except ValueError:
            errore(f"{nome}: checked_on assente o non valido")
        if r["frase"] not in trovate(fid):
            errore(f"{nome}: la frase della riga non è tra le frasi controllate e trovate di {fid}")
        if r["anno"] != d.year or d.year not in D["anni"] or r["stato"] not in PH.LETTI:
            errore(f"{nome}: anno o Stato non coerenti")
        if r["ambito"] not in PH.AMBITI or r["origine"] not in PH.ORIGINI:
            errore(f"{nome}: ambito o origine sconosciuti")
        if r.get("giorno_fonte") and r["giorno_fonte"] != PH.giorno(d):
            errore(f"{nome}: la fonte scrive {r['giorno_fonte']}, il calendario dice {PH.giorno(d)}")
        k = (r["stato"], r["data"], r["nome"])
        if k in chiavi:
            errore(f"{nome}: riga doppia")
        chiavi.add(k)
        # la data deve stare nella frase (listed) oppure uscire di nuovo dalla regola della legge (rule, easter)
        if r["origine"] == "listed":
            forme = [f"{PH.giorno(d)} {d.day} {PH.MESI[d.month - 1]}", f"{d.day}/{d.month:02d}/{d.year}", r["data"]]
            if not any(x in r["frase"] for x in forme):
                errore(f"{nome}: la data non si legge nella frase della fonte «{r['frase']}»")
        else:
            attese = calcolate.get((r["stato"], r["anno"]), [])
            if not any(x["data"] == r["data"] and x["nome"] == r["nome"] and x["ambito"] == r["ambito"] and x["frase"] == r["frase"] for x in attese):
                errore(f"{nome}: la riga non esce dalla regola della legge in festivi.py")
            if r["origine"] == "easter" and set(r.get("fonte_data", [])) != {"ph_nsw", "ph_wa"}:
                errore(f"{nome}: giorno di Pasqua senza le fonti della data")
        # giorno atteso per nome, o data fissa (anche per gli additional/substitute: entro 3 giorni dopo un fine settimana)
        base = r.get("per") or r["nome"]
        if r["ambito"] in ("additional", "substitute") and (r.get("per") or r["nome"] in PH_FISSE or "Additional" in r["nome"]):
            if d.weekday() not in (0, 1):
                errore(f"{nome}: giorno aggiunto o spostato che non è lunedì o martedì")
            fisse = [date(d.year, *PH_FISSE[n]) for n in PH_FISSE if n in r["nome"] or n == base]
            if fisse and not any(f.weekday() >= 5 and 0 < (d - f).days <= 3 for f in fisse):
                errore(f"{nome}: giorno aggiunto o spostato senza una festa di sabato o domenica nei 3 giorni prima")
        elif r["nome"] in PH_ATTESO:
            if d.weekday() != PH_ATTESO[r["nome"]]:
                errore(f"{nome}: cade di {PH.giorno(d)}, atteso {PH.GIORNI[PH_ATTESO[r['nome']]]}")
        elif r["nome"] in PH_FISSE:
            if (d.month, d.day) != PH_FISSE[r["nome"]]:
                errore(f"{nome}: data diversa da quella fissa")
        else:
            errore(f"{nome}: nome senza regola di controllo del giorno (aggiungerlo a PH_ATTESO o PH_FISSE)")
    for anno in D["anni"]:
        gf = {r["data"] for r in righe if r["nome"] == "Good Friday" and r["anno"] == anno}
        if gf != {venerdi[anno].isoformat()} or len([r for r in righe if r["nome"] == "Good Friday" and r["anno"] == anno]) != len(PH.LETTI):
            errore(f"public holidays: Good Friday {anno} non uguale in tutti gli Stati letti: {gf}")
        if PH.pasqua_calcolata(anno) - venerdi[anno] != date(2000, 1, 3) - date(2000, 1, 1):
            errore(f"public holidays: Good Friday {anno} delle fonti diverso dal calcolo della Pasqua (controllo incrociato)")
    for x in D["non_controllate"]:
        if not x["url"].startswith("https://") or x["fonte"] not in G.FONTI or not x.get("checked_on") or x["stato"] not in D["ordine"]:
            errore(f"public holidays: riga non controllata incompleta: {x['cosa'][:60]}")
    # tutte le frasi delle regole delle due leggi devono essere ancora nel testo
    for fid, frasi in (("ph_qld", list(PH.QLD_ACT.values())), ("ph_tas", list(PH.TAS_ACT.values()) + [x[0] for x in PH.TAS_LOCALI])):
        for f in frasi:
            if f not in trovate(fid):
                errore(f"public holidays: frase della legge non trovata in {fid}: {f[:70]}")
    # 2. pagine: Stati letti e non letti, <time>, date scritte nei testi, riquadro «next public holiday»
    tutte_le_date = {r["data"] for r in righe}
    altre = set(PH.ALTRE_DATE) | letture
    nt = 0
    for s in D["ordine"] + [""]:
        f = SITO / "public-holidays" / s / "index.html" if s else SITO / "public-holidays" / "index.html"
        nome = f"public-holidays/{s}"
        if not f.exists():
            errore(f"{nome}: pagina mancante")
            continue
        html = f.read_text(encoding="utf-8")
        t = ph_principale(html)
        st = D["stati"].get(s, {})
        dello_stato = [r for r in righe if r["stato"] == s]
        date_stato = {r["data"] for r in dello_stato} if s else tutte_le_date
        non_festivi = set(re.findall(r'data-non-festivo="([\d-]+)"', t))
        non_controllate = set(re.findall(r'data-non-controllata="([\d-]+)"', t))
        nel_file = {x["data_nel_file"] for x in D["non_controllate"] if x.get("data_nel_file") and x["stato"] == s}
        tempi = re.findall(r'<time datetime="([\d-]+)">(.*?)</time>', t)
        if s and "fonte" not in st:
            fid = st["non_letta"]
            if not G.FONTI[fid].get("non_letta"):
                errore(f"{nome}: fonte {fid} non segnata come non letta")
            if dello_stato or tempi or "data-ph-tabella" in t or "data-prossima" in t:
                errore(f"{nome}: Stato senza fonte letta ma con righe, date o riquadri")
            if "Not checked by us" not in t or f'href="{unescape(G.FONTI[fid]["url"])}"' not in unescape(t):
                errore(f"{nome}: manca la riga «Not checked by us» con il link ufficiale")
            date_stato = set()
        elif s:
            fid = st["fonte"]
            if G.FONTI[fid].get("non_letta") or esiti.get(fid, {}).get("http") != 200 or not dello_stato:
                errore(f"{nome}: fonte {fid} non letta o Stato senza righe")
            for r in dello_stato:  # ogni riga è nella tabella dell'anno con la fonte e la data di lettura
                if not re.search(r'<td data-l="Date"><time datetime="' + r["data"] + r'">[^<]*</time></td><td data-l="Holiday">' + re.escape(G.h(r["nome"])) + "</td>", t):
                    errore(f"{nome}: la riga {r['data']} «{r['nome']}» non è nella tabella")
            n_righe = len(re.findall(r'<tr data-ambito="', t))
            if n_righe != len(dello_stato):
                errore(f"{nome}: {n_righe} righe nelle tabelle, {len(dello_stato)} nei dati")
            # fonte e data di lettura scritte una volta sopra ogni tabella; tutte le righe dello Stato hanno proprio quella fonte e quella data
            for anno in D["anni"]:
                sopra = re.search(rf'<p class="small" data-ph-fonte="{s}-{anno}">(.*?)</p>', t, re.S)
                if not sopra or f'href="{unescape(G.FONTI[fid]["url"])}"' not in unescape(sopra.group(1)) or f"read on {G.data_lunga(D['letto_il'])}" not in sopra.group(1):
                    errore(f"{nome}: sopra la tabella {anno} mancano la fonte o la data di lettura")
            if any(r["url"] != G.FONTI[fid]["url"] or r["checked_on"] != D["letto_il"] for r in dello_stato):
                errore(f"{nome}: righe con fonte o data di lettura diverse da quelle scritte sopra la tabella")
            # date in dubbio prima della quarta festa del riquadro: il riquadro deve nominarle
            future = [r["data"] for r in PH.righe_stato(s, ambiti=PH.GIORNO_INTERO) if date.fromisoformat(r["data"]) >= G.OGGI][:4]
            box = re.search(r'<div class="esempio" data-prossima=.*?</div>', t, re.S)
            for x in D["non_controllate"]:
                if x["stato"] == s and x.get("dubbia") and future and G.OGGI.isoformat() <= x["dubbia"] <= future[-1] and (not box or f'data-non-controllata="{x["dubbia"]}"' not in box.group(0)):
                    errore(f"{nome}: il riquadro «next public holiday» tace la data non controllata {x['dubbia']}")
            pr = PH.prossima(s, G.OGGI)
            m = re.search(r'data-prossima="([\d-]+)" data-calcolata="([\d-]+)"', t)
            if (pr is None) != (m is None) or (m and (m.group(1) != pr["data"] or m.group(2) != G.OGGI.isoformat())):
                errore(f"{nome}: riquadro «next public holiday» diverso dal calcolo sui dati")
            if pr and (date.fromisoformat(pr["data"]) < G.OGGI or pr["ambito"] not in PH.GIORNO_INTERO):
                errore(f"{nome}: la prossima festività è nel passato o non è una giornata intera")
        # conteggi: numero uguale ai dati; dove l'anno ha voci non controllate o righe «unclear» il numero non può sembrare un totale
        conte = re.findall(r'<span data-ph-conta="([a-z]+)-(\d{4})-(\d+)"( data-incompleta)?>([^<]*)</span>', html)
        if (s == "" and len(conte) < 2 * 2 * len(PH.LETTI)) or (s and len(conte) < 2 * (len(PH.LETTI) - (s in PH.LETTI))):
            errore(f"{nome}: conteggi dei giorni per Stato mancanti ({len(conte)})")
        for cs, ca, cn, inc, scritto in conte:
            incompleto = G.ph_incompleto(cs, int(ca))
            if int(cn) != G.ph_conta(cs, int(ca)) or cn not in scritto:
                errore(f"{nome}: conteggio {cs} {ca} diverso dai dati")
            if incompleto != bool(inc) or incompleto != ("list incomplete" in scritto and "dated by us" in scritto):
                errore(f"{nome}: conteggio {cs} {ca}: elenco incompleto non dichiarato (o dichiarato a torto)")
        if re.search(r"\d+ days in 20\d\d", re.sub(r'<span data-ph-conta=.*?</span>', " ", html)):
            errore(f"{nome}: un conteggio di giorni scritto fuori dai segni controllati")
        for iso, scritto in tempi:
            nt += 1
            if scritto != PH.lunga(iso):
                errore(f"{nome}: <time {iso}> scritto «{scritto}», il calendario dice «{PH.lunga(iso)}»")
            if iso not in date_stato:
                errore(f"{nome}: <time {iso}> non è una riga di questo Stato")
        for iso in non_festivi:
            if any(r["data"] == iso and r["ambito"] in PH.GIORNO_INTERO for r in dello_stato):
                errore(f"{nome}: {iso} è detto giorno normale ma nei dati è festa")
        dubbie = {x["dubbia"] for x in D["non_controllate"] if x.get("dubbia") and x["stato"] == s}
        if non_controllate - dubbie:
            errore(f"{nome}: date dette non controllate ma non previste nei dati: {sorted(non_controllate - dubbie)}")
        for g, n, mese, a in PH_DATA.findall(testo(t)):
            d = date(int(a), PH.MESI.index(mese) + 1, int(n))
            if g and g != PH.giorno(d):
                errore(f"{nome}: «{g} {n} {mese} {a}» ma quel giorno è {PH.giorno(d)}")
            if d.isoformat() not in date_stato | non_festivi | non_controllate | nel_file | altre:
                errore(f"{nome}: data scritta nel testo senza riga nei dati: {n} {mese} {a}")
    # 3. tabella di confronto dell'indice: SA e NT senza date; ogni cella piena ha la sua riga
    ind = (SITO / "public-holidays" / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<table class=\"dati\" data-ph-confronto>.*?</table>", ind, re.S)
    if not m:
        errore("public-holidays/: manca la tabella di confronto")
    else:
        for iso, resto in re.findall(r'<tr><th scope="row"><time datetime="([\d-]+)">[^<]*</time></th>(.*?)</tr>', m.group(0), re.S):
            celle = re.findall(r"<td([^>]*)>(.*?)</td>", resto, re.S)
            if len(celle) != len(D["ordine"]):
                errore(f"public-holidays/: riga {iso} della tabella di confronto con {len(celle)} celle")
            for s, (attr, contenuto) in zip(D["ordine"], celle):
                ha = any(r["stato"] == s and r["data"] == iso and r["ambito"] != "restricted" for r in righe)
                if s in PH.NON_LETTI and contenuto != "not checked":
                    errore(f"public-holidays/: {s} {iso}: Stato non letto con una cella diversa da «not checked»")
                if s in PH.LETTI and ha != ("data-stato" in attr):
                    errore(f"public-holidays/: {s} {iso}: cella della tabella di confronto diversa dai dati")
    # 4. collegamenti: home, pagine Stato e long service leave verso la sezione
    for p in [""] + [f"{s}/" for s in D["ordine"]] + ["long-service-leave/"] + [f"long-service-leave/{s}/" for s in G.LSL.LETTI]:
        if 'href="/public-holidays/' not in ph_principale((SITO / p / "index.html").read_text(encoding="utf-8")):
            errore(f"/{p}: manca il collegamento a /public-holidays/")
    per_stato = ", ".join(f"{s.upper()} {sum(1 for r in righe if r['stato'] == s)}" for s in PH.LETTI)
    print(f"6d. Public holidays: {len(righe)} righe ({per_stato}), ognuna con fonte letta, indirizzo, data di lettura e frase trovata; giorni della settimana coerenti; "
          f"Good Friday uguale in {len(PH.LETTI)} Stati e al calcolo; {nt} date <time> e le date dei testi tutte nei dati; {', '.join(x.upper() for x in PH.NON_LETTI)} senza date; "
          f"riquadro «next public holiday» = calcolo del {G.data_lunga(G.OGGI)}.")


def parole(t):
    return set(re.findall(r"[a-z0-9]+", unescape(t).lower()))


def controlla_ricerche():
    for fv in FILE_VOLUMI_TUTTI:
        grezzo = fv.read_text(encoding="utf-8")
        if re.search("".join(["sd", "_live|Bearer|Authorization"]), grezzo):  # prefisso spezzato (anche nel .pyc, niente costante unita): il grep resta vuoto
            errore(f"{fv.name}: contiene una chiave o un'intestazione di autorizzazione")
    misurate = volumi_au()
    titoli, descrizioni = {}, {}
    for f in pagine():
        t = f.read_text(encoding="utf-8")
        if '<link rel="canonical"' not in t:
            continue
        p = percorso_di(f)
        tit = unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        des = unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        titoli.setdefault(tit, []).append(p)
        descrizioni.setdefault(des, []).append(p)
        if len(des) > 160:
            errore(f"/{p}: descrizione di {len(des)} caratteri (massimo 160)")
    for k, v in list(titoli.items()) + list(descrizioni.items()):
        if len(v) > 1:
            errore(f"titolo o descrizione ripetuti in {v}: {k}")
    n = 0
    for p, ricerche in G.RICERCHE_PAGINA.items():
        f = SITO / p / "index.html"
        if not f.exists():
            errore(f"RICERCHE_PAGINA: pagina /{p} inesistente")
            continue
        t = f.read_text(encoding="utf-8")
        tit = re.search(r"<title>(.*?)</title>", t).group(1)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)
        des = re.search(r'<meta name="description" content="([^"]*)"', t).group(1)
        pid = p.strip("/") or "home"
        faq = " ".join(x["q"] + " " + x["a"] for x in G.FAQ if x["pagina"] == pid)
        insieme = parole(tit) | parole(re.sub(r"<[^>]+>", " ", h1)) | parole(des) | parole(faq)
        for i, r in enumerate(ricerche):
            n += 1
            if r not in misurate:
                errore(f"/{p}: la ricerca «{r}» non ha volume misurato in {', '.join(f.name for f in FILE_VOLUMI_TUTTI)}")
            manca = parole(r) - (parole(tit) if i == 0 else insieme)
            if manca:
                errore(f"/{p}: «{r}» non coperta ({'titolo' if i == 0 else 'titolo, h1, descrizione, FAQ'}): mancano {sorted(manca)}")
    print(f"6b. Ricerche misurate: {n} ricerche (volume > 0, Australia, {', '.join(f.name for f in FILE_VOLUMI_TUTTI)}) coperte da {len(G.RICERCHE_PAGINA)} pagine "
          f"(la prima nel titolo); titoli e descrizioni unici, descrizioni ≤ 160.")


# ---------------------------------------------------------------- 7. struttura
SENZA_FONTI = {"about/", "privacy/", "contact/", "404.html"}
CONTEGGI = {}
PAGINE_900 = {"payday-super/", "regional-rates/", "what-changed-2026-27/", "how-we-check/"}


def parole_uniche(html):
    """Parole del contenuto proprio della pagina: solo <main>, senza il calcolatore (uguale in più pagine), l'elenco delle fonti,
    le griglie delle guide e degli Stati e l'avviso finale (blocchi ripetuti)."""
    m = re.search(r"<main\b.*?</main>", html, re.S)
    t = m.group(0) if m else html
    t = re.sub(r'<section class="card calc[^"]*".*?</section>', " ", t, flags=re.S)
    t = re.sub(r'<section class="fonti-box".*?</section>', " ", t, flags=re.S)
    t = re.sub(r'<h2>(Guides|Other states and territories)</h2>\s*<ul class="griglia[^"]*">.*?</ul>', " ", t, flags=re.S)
    t = re.sub(r'<p class="disclaimer">.*?</p>', " ", t, flags=re.S)
    return len(testo(t).split())


def controlla_struttura():
    esistenti = {percorso_di(f) for f in pagine()}
    canonici = set()
    for f in pagine():
        t = f.read_text(encoding="utf-8")
        nome = str(f.relative_to(SITO))
        p = percorso_di(f)
        m = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        if m:
            canonici.add(m.group(1))
            if m.group(1) != f"{G.URL_SITO}/{p}":
                errore(f"{nome}: canonical {m.group(1)} diverso dall'indirizzo")
        elif p in NOINDEX_AMMESSE:
            # 29/12/2026 (revisione indipendente): pagine festività senza date (elenco ufficiale non letto): noindex,follow, fuori dalla sitemap
            if '<meta name="robots" content="noindex, follow">' not in t or "adsbygoogle" in t:
                errore(f"{nome}: deve essere noindex,follow e senza AdSense")
        elif f.name != "404.html":
            errore(f"{nome}: né canonical né 404")
        if f.name != "404.html" and p not in NOINDEX_AMMESSE:
            for blocco in re.findall(r'<nav class="menu".*?</nav>|<details class="nav-m">.*?</details>|<footer>.*?</footer>', t, re.S):
                for href in re.findall(r'href="/([^"#?]*)"', blocco):
                    if href in NOINDEX_AMMESSE:
                        errore(f"{nome}: il menu o il piè di pagina porta a /{href} (pagina noindex)")
        tit = re.search(r"<title>(.*?)</title>", t)
        if not tit or len(unescape(tit.group(1))) > 65:
            errore(f"{nome}: titolo assente o oltre 65 caratteri ({unescape(tit.group(1)) if tit else ''})")
        des = re.search(r'<meta name="description" content="([^"]*)"', t)
        if m and (not des or not 70 <= len(unescape(des.group(1))) <= 165):
            errore(f"{nome}: descrizione assente o di lunghezza strana ({len(unescape(des.group(1))) if des else 0})")
        if t.count("<h1") != 1:
            errore(f"{nome}: {t.count('<h1')} titoli h1")
        if G.GOATCOUNTER_URL not in t:
            errore(f"{nome}: manca il contatore GoatCounter")
        if 'lang="en-AU"' not in t:
            errore(f"{nome}: lingua della pagina non en-AU")
        if m and p not in SENZA_FONTI:
            if 'class="fonti-box"' not in t or not re.search(r"checked \d{1,2} [A-Z][a-z]+ 20\d\d", testo(t)):
                errore(f"{nome}: pagina di contenuto senza elenco delle fonti con data di controllo")
        if p.startswith("public-holidays/") or p in G.FW.PERCORSI + G.PG.PERCORSI:  # hanno il loro avviso; quello sul payroll tax lì non deve comparire
            if "General information, not legal or workplace advice" not in t or "General information, not tax advice" in t:
                errore(f"{nome}: avviso delle festività mancante, o avviso del payroll tax presente")
        elif "General information, not tax advice" not in t:
            errore(f"{nome}: manca l'avviso «General information, not tax advice»")
        for href in re.findall(r'href="([^"]+)"', t):
            href = unescape(href)
            if href.startswith(("http", "mailto:", "//")):
                continue
            if href.startswith("#"):
                if f'id="{href[1:]}"' not in t:
                    errore(f"{nome}: ancora {href} inesistente")
                continue
            if not href.startswith("/"):
                errore(f"{nome}: link relativo {href}")
                continue
            path, _, anc = href[1:].partition("#")
            path = path.split("?")[0]
            if path.startswith("assets/"):
                if not (SITO / path.split("#")[0]).exists():
                    errore(f"{nome}: risorsa mancante {href}")
                continue
            if path not in esistenti:
                errore(f"{nome}: link interno rotto {href}")
            elif anc:
                dest = SITO / (path + "index.html" if path.endswith("/") or path == "" else path)
                if f'id="{anc}"' not in dest.read_text(encoding="utf-8"):
                    errore(f"{nome}: ancora #{anc} inesistente in {path}")
    sm = set(re.findall(r"<loc>([^<]+)</loc>", (SITO / "sitemap.xml").read_text(encoding="utf-8")))
    if sm != canonici:
        errore(f"sitemap ≠ pagine con canonical: in più {sorted(sm - canonici)[:5]}, mancano {sorted(canonici - sm)[:5]}")
    attese = ["", "calculator/"] + [f"{s}/" for s in motore.ORDINE] + ["interstate-wages/", "grouping/", "regional-rates/", "thresholds-history/", "due-dates/",
                                                                       "what-changed-2026-27/", "payday-super/", "over-the-threshold/", "about/", "how-we-check/", "privacy/"]
    attese += ["public-holidays/"] + [f"public-holidays/{s}/" for s in G.PH.ORDINE if f"public-holidays/{s}/" not in NOINDEX_AMMESSE]  # 13/12/2026
    attese += list(G.FW.PERCORSI)  # 13/12/2026: redundancy pay, annual leave loading, casual loading
    attese += list(G.PG.PERCORSI)  # 14/12/2026: minimum wage, Parental Leave Pay
    for p in attese:
        if f"{G.URL_SITO}/{p}" not in canonici:
            errore(f"pagina richiesta dal piano mancante: /{p}")
    for nome in ("robots.txt", "netlify.toml", "404.html", f"{G.CHIAVE_INDEXNOW}.txt", "assets/og.png", "sitemap.xml"):
        if not (SITO / nome).exists():
            errore(f"manca {nome}")
    if (SITO / f"{G.CHIAVE_INDEXNOW}.txt").read_text(encoding="utf-8") != G.CHIAVE_INDEXNOW:
        errore("file della chiave IndexNow diverso dalla chiave")
    hw = (SITO / "how-we-check" / "index.html").read_text(encoding="utf-8")
    for pezzo in ('name="corrections"', 'data-netlify="true"', 'netlify-honeypot="bot-field"', 'name="bot-field"', 'name="form-name" value="corrections"',
                  'name="consent"', 'id="corrections"'):
        if pezzo not in hw:
            errore(f"modulo correzioni: manca {pezzo}")
    if 'name="email" maxlength="200" autocomplete="email">' not in hw or 'type="email" name="email" maxlength="200" autocomplete="email" required' in hw:
        errore("modulo correzioni: l'email deve esserci ed essere facoltativa")
    if 'href="/how-we-check/#corrections"' not in (SITO / "privacy" / "index.html").read_text(encoding="utf-8"):
        errore("privacy: non spiega il modulo correzioni")
    for f in pagine():
        t = f.read_text(encoding="utf-8")
        i, j = t.find('class="ad-slot"'), t.find('id="calculator"')
        if i >= 0 and j >= 0 and i < j:
            errore(f"{f.relative_to(SITO)}: spazio pubblicitario prima del calcolatore")
    robots = (SITO / "robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {G.URL_SITO}/sitemap.xml" not in robots:
        errore("robots.txt senza la sitemap")
    conteggi = {percorso_di(f): parole_uniche(f.read_text(encoding="utf-8")) for f in pagine() if f.name != "404.html" and percorso_di(f) not in SENZA_FONTI}
    # minimo 500 parole proprie per ogni pagina di contenuto; 900 per le guide segnalate dalla revisione del 11/11/2026
    piccole = {p: n for p, n in conteggi.items() if n < (900 if p in PAGINE_900 else 500)}
    if piccole:
        errore(f"pagine con poco contenuto proprio (solo <main>, senza calcolatore, fonti, guide, avviso): {piccole}")
    global CONTEGGI
    CONTEGGI = conteggi
    minimo = min(CONTEGGI.items(), key=lambda x: x[1]) if CONTEGGI else ("", 0)
    print(f"7. Struttura: {len(esistenti)} pagine, {len(canonici)} con canonical = sitemap; tutte le 21 pagine del piano; link e ancore validi; fonti datate e avviso in ogni pagina; "
          f"contenuto proprio (solo <main>, senza blocchi ripetuti) minimo {minimo[1]} parole (/{minimo[0]}), ≥ 900 per {', '.join(sorted(PAGINE_900))}.")


# ---------------------------------------------------------------- 8. monetizzazione
def controlla_monetizzazione():
    err, info = MON.controlla_sito(G.SITO_ID, SITO)
    for e in err:
        errore("monetizzazione: " + e)
    if not G.ci_sono_affiliati() and info["link_affiliati"]:
        errore(f"affiliati spenti ma {info['link_affiliati']} link di affiliazione nel sito")
    for k, v in G.AFF.items():
        if k.startswith("_"):
            continue
        u = (v.get("url") or "").strip()
        if u and not u.startswith("https://"):
            errore(f"affiliati.json {k}: url non valido")
        if v.get("attivo") and u and not MON.dominio_ammesso(u):
            errore(f"affiliati.json {k}: dominio non ammesso in monetizzazione.json ({u})")
    finto = {"employment_hero": {**G.AFF["employment_hero"], "attivo": True, "url": "https://example.partnerstack.test/eh"},
             "myob": {**G.AFF["myob"], "attivo": True, "url": "https://example.myob.test/aff"}}
    box = G.box_affiliati("payday-super", aff=finto)
    if 'rel="sponsored noopener"' not in box or MON.RIGA_EN not in box or box.count("<li>") != 2:
        errore("riquadro affiliati (prova con programmi accesi): rel, riga di trasparenza o voci mancanti")
    if G.box_affiliati("payday-super") != "":
        errore("riquadro affiliati presente ma i programmi sono spenti")
    # cancello della pubblicità (5/12/2026): script AdSense solo nelle pagine in indice con almeno 200 parole proprie, mai su privacy e 404
    tag = MON.tag_adsense(G.SITO_ID)
    registro = json.loads((RADICE / "dati" / "cancello_pubblicita.json").read_text(encoding="utf-8"))["pagine"]
    con = 0
    for f, n in G.parole_proprie_sito().items():
        nome = f.relative_to(SITO).as_posix()
        h_ = f.read_text(encoding="utf-8")
        ha = bool(tag) and tag in h_
        con += ha
        if registro.get(nome, {}).get("parole_proprie") != n:
            errore(f"cancello pubblicità: {nome} misura {n}, nel registro {registro.get(nome)}")
        if ha and (n < G.MIN_PAROLE_PROPRIE_ADSENSE or "noindex" in h_ or nome in ("privacy/index.html", "contact/index.html", "404.html")):
            errore(f"cancello pubblicità: {nome} ha lo script AdSense con {n} parole proprie (o è privacy, contact, 404, noindex)")
        if tag and not ha and n >= G.MIN_PAROLE_PROPRIE_ADSENSE and nome not in ("privacy/index.html", "contact/index.html", "404.html") and "noindex" not in h_:
            errore(f"cancello pubblicità: {nome} è senza script con {n} parole proprie")
    if re.search(r"network of|our other sites", (SITO / "index.html").read_text(encoding="utf-8").split("<footer>")[-1], re.I):
        errore("piè di pagina: blocco della rete di siti")
    print(f"   cancello pubblicità: script AdSense su {con} pagine con almeno {G.MIN_PAROLE_PROPRIE_ADSENSE} parole proprie; privacy, contact e 404 senza.")
    print(MON.riepilogo(G.SITO_ID, info, err) + f"; riquadri affiliati {'accesi' if G.ci_sono_affiliati() else 'preparati e spenti (prova di resa superata)'}.")


# ---------------------------------------------------------------- 8 bis. pagina Contact (6/12/2026)
def controlla_contatti():
    """Pagina «Contact» (revisione AdSense del 6/12/2026): in indice e in sitemap, senza script AdSense; modulo Netlify «contact» con
    data-netlify, campo trappola, metodo POST, form-name e i soli campi previsti (email facoltativa, consenso obbligatorio); nessun
    indirizzo email, telefono o nome; dice a cosa serve, che la risposta non è garantita e che non è consulenza; link alla privacy.
    Ogni pagina ha nel piè di pagina il link «Contact». La privacy spiega il modulo e per quanto teniamo i dati."""
    f = SITO / "contact" / "index.html"
    if not f.exists():
        errore("contact/index.html: la pagina non esiste")
        return
    t = f.read_text(encoding="utf-8")
    testa = t[:t.find("</head>")]
    if '<meta name="robots" content="noindex' in testa or f'<link rel="canonical" href="{G.URL_SITO}/contact/">' not in testa:
        errore("contact/: noindex o canonical sbagliato")
    if f"<loc>{G.URL_SITO}/contact/</loc>" not in (SITO / "sitemap.xml").read_text(encoding="utf-8"):
        errore("contact/: assente dalla sitemap")
    if "adsbygoogle" in t or "googlesyndication.com" in t or MON.SEGNO_SENZA_ADSENSE not in testa:
        errore("contact/: script AdSense presente o segno «senza pubblicità» assente")
    m = re.search(r'<form\b[^>]*\bname="contact"[^>]*>.*?</form>', t, re.S)
    if not m:
        errore("contact/: modulo «contact» assente")
    else:
        modulo = m.group(0)
        apertura = modulo[:modulo.index(">")]
        if 'data-netlify="true"' not in apertura or 'netlify-honeypot="bot-field"' not in apertura or 'method="POST"' not in apertura or "action=" in apertura:
            errore("modulo «contact»: manca data-netlify, il campo trappola o il metodo POST, o ha un action")
        if '<input type="hidden" name="form-name" value="contact">' not in modulo or '<input name="bot-field"' not in modulo:
            errore("modulo «contact»: manca il campo form-name o il campo trappola")
        campi = set(re.findall(r'<(?:input|select|textarea)\b[^>]*\bname="([^"]+)"', modulo))
        if campi != {"form-name", "bot-field", "topic", "message", "page", "email", "consent"}:
            errore(f"modulo «contact»: campi {sorted(campi)} diversi da quelli previsti")
        if re.search(r'name="email"[^>]*required', modulo) or '<input type="checkbox" name="consent" value="yes" required>' not in modulo:
            errore("modulo «contact»: email obbligatoria o consenso non obbligatorio")
    if re.search(r"[\w.+-]+@[\w-]+\.\w+|mailto:|tel:|\+61|\b0[2-478] ?\d{4} ?\d{4}\b", t):
        errore("contact/: indirizzo email o telefono nella pagina (i nomi li cerca controlla_parole)")
    v = testo(t)
    for frase in ("What you can write to us about", "we cannot promise a reply", "It is not legal, tax or payroll advice"):
        if frase not in v:
            errore(f"contact/: manca la frase «{frase}»")
    if 'href="/privacy/#contact"' not in t:
        errore("contact/: manca il link alla privacy")
    priv = (SITO / "privacy" / "index.html").read_text(encoding="utf-8")
    if 'id="contact"' not in priv or "in any case within 12 months of sending" not in testo(priv) or 'href="/contact/"' not in priv:
        errore("privacy: manca la sezione sul modulo Contact con il tempo di conservazione")
    n = 0
    for p in pagine():
        if re.fullmatch(r"google[0-9a-f]+\.html", p.name):
            continue
        piede = re.search(r"<footer>(.*?)</footer>", p.read_text(encoding="utf-8"), re.S)
        if not piede or '<a href="/contact/">Contact</a>' not in piede.group(1):
            errore(f"{p.relative_to(SITO)}: nel piè di pagina manca il link «Contact»")
        n += 1
    print(f"8 bis. Contact: pagina in sitemap senza AdSense, modulo Netlify «contact» con campo trappola, nessun dato personale, privacy con i tempi; link nel piè di {n} pagine.")


# ---------------------------------------------------------------- 9. parole vietate
def controlla_parole():
    vietate = re.compile(r"Massimiliano|\bCori\b|@[a-z0-9-]+\.(it|com|fr|es|au)\b|\+39|Cl[a]ude|Anthr[o]pic|\bOp[u]s\b|\bSonn[e]t\b|\bG[P]T\b|Chat[G]PT|Gem[i]ni", re.I)
    file = list(pagine()) + [SITO / "sitemap.xml", SITO / "robots.txt"] + list(RADICE.glob("*.py")) + list((RADICE / "raccolta").glob("*.py")) \
        + list((RADICE / "dati").glob("*.json")) + [RADICE / "verifica_browser.js"] + ([RADICE / "NOTE.md"] if (RADICE / "NOTE.md").exists() else [])
    for f in file:
        t = f.read_text(encoding="utf-8")
        if f.name == "verifica.py":
            t = re.sub(r"vietate = re\.compile\(.*", "", t)
        if f.name in ("fonti.json", "fonti.py"):
            t = t.replace("payrolltax.feedback@treasury.tas.gov.au", "")
        for m in vietate.finditer(t):
            errore(f"{f.name}: parola vietata «{m.group(0)}»")
    print("9. Nessun dato personale, nessun nome di modello AI nei file del sito, nei dati e nel codice.")


# ---------------------------------------------------------------- browser
def browser():
    def euro(x):
        return "$" + f"{math.floor(x + 0.5):,}"
    casi = []
    for pagina, sal, giorni, rv, rq in [("/calculator/", {"nsw": 1500000}, 365, False, False),
                                        ("/calculator/", {"nsw": 2400000, "vic": 1100000, "qld": 900000, "wa": 650000}, 365, True, False),
                                        ("/calculator/", {"sa": 1600000, "tas": 2400000, "nt": 9000000}, 200, False, False),
                                        ("/calculator/", {"qld": 112000000, "vic": 30000000}, 365, False, True),
                                        ("/act/", {"act": 1000000}, 200, False, False),
                                        ("/vic/", {"vic": 4200000, "altro": 800000}, 300, True, False),
                                        ("/vic/", {"vic": 2900000}, 183, False, False),
                                        ("/calculator/", {"act": 1000000, "nsw": 400000}, 200, False, False),
                                        ("/qld/", {"qld": 3000000}, 365, False, True)]:
        res = motore.calcola(G.P, sal, giorni, 365, rv, rq)
        casi.append({"pagina": pagina, "salari": sal, "giorni": giorni, "rv": rv, "rq": rq, "atteso": euro(res["complessivo"]),
                     "non_calcolato": bool(res["non_calcolati"])})
    import os
    FW = G.FW
    casi_fw = []
    for anni, mesi, paga, eta, piccola in [(5, 0, 1200, 40, False), (9, 11, 1543.21, 46, False), (10, 0, 2000, 45, False), (0, 11, 900, 50, False), (3, 1, 1000, 60, True), (1, 0, 800, 30, False)]:
        r = FW.redundancy(anni * 12 + mesi, paga, eta, piccola)
        casi_fw.append({"pagina": "/redundancy-pay/", "form": "[data-fw-red]", "campi": {"anni": anni, "mesi": mesi, "paga": paga, "eta": eta},
                        "scelte": {"dimensione": "piccola" if piccola else "grande"},
                        "attesi": [FW.soldi(r["importo"]), FW.sett_parola(r["settimane"]), FW.sett_parola(r["preavviso"])]})
    for paga, sett, pct in [(1200, 4, 17.5), (987.65, 2.5, 17.5), (1500, 5, 0), (2000, 1, 20)]:
        r = FW.ferie(paga, sett, pct)
        casi_fw.append({"pagina": "/annual-leave-loading/", "form": "[data-fw-all]", "campi": {"paga": paga, "settimane": sett, "pct": pct}, "scelte": {},
                        "attesi": [FW.soldi(r["totale"]), FW.soldi(r["base"]), FW.soldi(r["loading"])]})
    for base, pct, ore in [(30, 25, 20), (26.55, 25, 7.5), (41.1, 17.5, 38), (25, 0, 1)]:
        r = FW.casual(base, pct, ore)
        casi_fw.append({"pagina": "/casual-loading/", "form": "[data-fw-cas]", "campi": {"base": base, "pct": pct, "ore": ore}, "scelte": {},
                        "attesi": [FW.soldi(r["orario"]), FW.soldi(r["extra"]), FW.soldi(r["totale"])]})
    PG = G.PG  # 14/12/2026: calcolatori delle pagine minimum wage e Parental Leave Pay, numeri attesi da paga.py
    for orario, ore, pct in [(26.44, 38, 0), (26.44, 20, 25), (31.5, 37.5, 0), (26.44, 7.6, 0), (20, 38, 0)]:
        r = PG.paga_minima(orario, ore, pct)
        casi_fw.append({"pagina": "/minimum-wage/", "form": "[data-pg-mw]", "campi": {"ore": ore, "orario": orario, "pct": pct}, "scelte": {},
                        "attesi": [FW.soldi(r["settimana"]), FW.soldi(r["orario"]), FW.soldi(r["anno"])]})
    for sett, orario in [(26, 26.44), (22, 26.44), (8, 26.44), (0.2, 26.44), (26, 27.5)]:
        r = PG.plp(sett, orario)
        casi_fw.append({"pagina": "/parental-leave-pay/", "form": "[data-pg-plp]", "campi": {"settimane": sett, "orario": orario}, "scelte": {},
                        "attesi": [FW.soldi(r["importo"]), PG.giorni_parola(r["giorni"]), FW.soldi(r["giorno"])]})
    env = dict(os.environ, CASI_CALC=json.dumps(casi), CASI_FW=json.dumps(casi_fw))
    r = subprocess.run(["node", str(RADICE / "verifica_browser.js")], capture_output=True, text=True, timeout=1500, env=env)
    print(r.stdout.strip())
    if r.returncode:
        errore("browser: " + (r.stderr.strip() or r.stdout.strip())[-2500:])


def controlla_scadenze():
    """29/12/2026: calendario dei prossimi ritorni mensili in /due-dates/, rifatto qui da zero (non con le funzioni di genera.py).
    Ogni cella: data ufficiale (QLD; NSW dove la frase del calendario è ritrovata nell'ultima lettura) oppure la regola del 7 del mese dopo
    (NT: il 21) spostata al primo giorno lavorativo, con le festività di giornata intera di public_holidays.json; SA e NT senza elenco: solo
    sabato e domenica, segnati ‡. Nessuna cella passata senza la scritta «passed»; la prima riga ha almeno una scadenza da oggi in poi."""
    html_ = (SITO / "due-dates" / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<h2 id="next">.*?</table>', html_, re.S)
    if not m:
        errore("due-dates: manca il calendario dei prossimi ritorni")
        return
    if "prossime" in (RADICE / "genera.py").read_text(encoding="utf-8").split("def scadenze():")[1].split("def ")[0]:
        errore("due-dates: tabella scritta a mano ancora nel codice")
    ph = json.loads((RADICE / "dati" / "public_holidays.json").read_text(encoding="utf-8"))
    fonti = json.loads((RADICE / "dati" / "fonti.json").read_text(encoding="utf-8"))["fonti"]
    mesi_en = {mm: i + 1 for i, mm in enumerate(G.MESI)}
    uff = {"qld": {}, "nsw": {}}
    for frase, ok in fonti["qld_due"]["trovate"].items():
        x = re.match(r"^(\d+) (\w+) (\d{4}) (\w+) (\d{4})( monthly periodic)?$", frase)
        if ok and x:
            uff["qld"][(int(x.group(5)), mesi_en[x.group(4)])] = date(int(x.group(3)), mesi_en[x.group(2)], int(x.group(1)))
    for frase, ok in fonti["nsw_keydates"]["trovate"].items():
        x = re.match(r"^(\w+) monthly return (\d+) (\w+) (\d{4})$", frase)
        if ok and x:
            mm, d_ = mesi_en[x.group(1)], date(int(x.group(4)), mesi_en[x.group(3)], int(x.group(2)))
            uff["nsw"][(d_.year if mm < d_.month else d_.year - 1, mm)] = d_
    oggi = G.OGGI
    righe = re.findall(r'<tr><th scope="row">(\w+) (\d{4})</th>(.*?)</tr>', m.group(0), re.S)
    if len(righe) != 6:
        errore(f"due-dates: {len(righe)} mesi nel calendario, attesi 6")
    n = 0
    for i, (mese, anno, celle) in enumerate(righe):
        am = (int(anno), mesi_en[mese])
        tds = re.findall(r'<td data-l="(\w+)" data-scadenza="([\d-]+)">(.*?)</td>', celle, re.S)
        if [x[0] for x in tds] != [G.J[s_]["breve"] for s_ in motore.ORDINE]:
            errore(f"due-dates: {mese} {anno}: Stati mancanti o in altro ordine")
            continue
        if i == 0 and not any(date.fromisoformat(x[1]) >= oggi for x in tds):
            errore(f"due-dates: la prima riga ({mese} {anno}) ha solo scadenze passate")
        for s_, (_, iso, cella) in zip(motore.ORDINE, tds):
            n += 1
            d_ = date.fromisoformat(iso)
            if s_ in uff and am in uff[s_]:
                attesa, segno = uff[s_][am], None
            else:
                giorno = 21 if s_ == "nt" else 7
                a2, m2 = (am[0] + 1, 1) if am[1] == 12 else (am[0], am[1] + 1)
                attesa = date(a2, m2, giorno)
                lista = None if ph["stati"][s_].get("non_letta") else {r["data"] for r in ph["righe"] if r["stato"] == s_ and r["ambito"] in ("statewide", "additional", "substitute")}
                while attesa.weekday() >= 5 or (lista and attesa.isoformat() in lista):
                    attesa = date.fromordinal(attesa.toordinal() + 1)
                segno = "‡" if lista is None else "*"
            if d_ != attesa:
                errore(f"due-dates: {s_.upper()} {mese} {anno}: {iso} nella pagina, {attesa} rifatta qui")
            if segno and f'<span class="etich">{segno}</span>' not in cella:
                errore(f"due-dates: {s_.upper()} {mese} {anno}: data calcolata da noi senza il segno {segno}")
            if not segno and ('<span class="etich">' in cella or 'class="ref"' not in cella):
                errore(f"due-dates: {s_.upper()} {mese} {anno}: data del calendario ufficiale senza il rimando alla fonte")
            if (d_ < oggi) != ("passed" in cella):
                errore(f"due-dates: {s_.upper()} {mese} {anno}: data passata senza «passed» (o il contrario)")
            gg = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][d_.weekday()]
            if f"{gg} {d_.day} {G.MESI[d_.month - 1]} {d_.year}" not in unescape(re.sub(r"<[^>]+>", "", cella)):
                errore(f"due-dates: {s_.upper()} {mese} {anno}: giorno della settimana o data scritti male")
    # la regola, applicata ai mesi del calendario QLD, dà le date stampate tranne dicembre (14 gennaio): controllo della regola stessa
    for (a_, m_), d_ in uff["qld"].items():
        a2, m2 = (a_ + 1, 1) if m_ == 12 else (a_, m_ + 1)
        r_ = date(a2, m2, 7)
        lista = {r["data"] for r in ph["righe"] if r["stato"] == "qld" and r["ambito"] in ("statewide", "additional", "substitute")}
        while r_.weekday() >= 5 or r_.isoformat() in lista:
            r_ = date.fromordinal(r_.toordinal() + 1)
        if r_ != d_ and m_ != 12:
            errore(f"due-dates: la regola dà {r_} per il ritorno QLD {m_}/{a_}, il calendario ufficiale {d_}")
    print(f"Due dates: {len(righe)} mesi, {n} scadenze rifatte da zero (calendario QLD/NSW o regola + festività), regola confermata sul calendario QLD")


def _impronta_verifica(t):
    """Impronta del contenuto rifatta qui, senza usare genera.impronta_pagina: titolo, descrizione, JSON-LD e testo visibile del <main>,
    senza il riquadro «Next public holiday», la frase «counted from <data>» e le impronte dei file in /assets/."""
    import hashlib
    t = re.sub(r'<div class="esempio" data-prossima="[^"]*"[^>]*>.*?</div>', "", t, flags=re.S)
    t = re.sub(r"[Cc]ounted from \d{1,2} [A-Z][a-z]+ \d{4}", "counted from {data}", t)
    t = re.sub(r"\b([Cc]hecked|[Rr]ead)( on)? \d{1,2} [A-Z][a-z]+ \d{4}", r"\1 {data}", t)  # date di controllo delle fonti, come PagaCCNL
    t = re.sub(r"(/assets/[a-z]+)\.[0-9a-f]{10}\.", r"\1.", t)
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    de = re.search(r'<meta name="description" content="(.*?)">', t, re.S)
    mn = re.search(r'<main id="main">(.*?)</main>', t, re.S)
    pezzi = [ti.group(1) if ti else "", de.group(1) if de else ""] + re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    pezzi.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", mn.group(1) if mn else "")))
    return hashlib.sha256("\n".join(pezzi).encode("utf-8")).hexdigest()[:20]


def controlla_lastmod():
    """29/12/2026 (revisione indipendente): il lastmod segue il contenuto, come PagaCCNL. Registro dati/lastmod.json = sitemap =
    impronta rifatta qui; e, confrontando con l'ultima versione salvata nel repository (git show, sola lettura): una pagina con il
    testo cambiato deve avere un lastmod più recente di quello che aveva, una pagina con il testo uguale deve tenere il suo."""
    sm = (SITO / "sitemap.xml").read_text(encoding="utf-8")
    voci = dict(re.findall(r"<url><loc>https://payrolltaxbystate\.com/([^<]*)</loc><lastmod>(\d{4}-\d{2}-\d{2})</lastmod></url>", sm))
    if sm.count("<url>") != len(voci):
        errore("sitemap: una voce senza lastmod")
    oggi = G.OGGI.isoformat()
    for u, d_ in voci.items():
        if not "2026-11-01" <= d_ <= oggi:
            errore(f"sitemap: /{u} ha una data impossibile ({d_})")
        if d_ < max(G.CONTROLLO.isoformat(), G.MODIFICATE_IL.get(u, "")):
            errore(f"sitemap: /{u} ha lastmod {d_}, prima della data minima di MODIFICATE_IL")
        t = (SITO / u / "index.html").read_text(encoding="utf-8")
        if _impronta_verifica(t) != _impronta_verifica(re.sub(r"checked (on )?\d{1,2} [A-Z][a-z]+ \d{4}", r"checked \g<1>3 March 2031", t)):
            errore(f"/{u}: le date di lettura delle fonti entrano nell'impronta del lastmod")
    f = G.DATI / "lastmod.json"
    if not f.exists():
        errore("manca dati/lastmod.json")
        return
    reg = json.loads(f.read_text(encoding="utf-8"))["pagine"]
    if set(reg) != set(voci):
        errore(f"lastmod.json: pagine diverse dalla sitemap ({sorted(set(reg) ^ set(voci))[:5]})")
    for u, (d_, imp) in reg.items():
        if voci.get(u) != d_:
            errore(f"/{u}: lastmod {voci.get(u)} nella sitemap, {d_} nel registro")
        if (SITO / u / "index.html").exists() and _impronta_verifica((SITO / u / "index.html").read_text(encoding="utf-8")) != imp:
            errore(f"/{u}: l'impronta del registro non è quella della pagina (rigenerare)")
    # confronto con l'ultima versione salvata (sola lettura)
    radice = RADICE.parent
    r = subprocess.run(["git", "-C", str(radice), "show", "HEAD:paytax/sito/sitemap.xml"], capture_output=True, text=True)
    if r.returncode != 0:
        AVVISI.append("lastmod: ultima versione salvata non leggibile con git, confronto saltato")
        return
    prima = dict(re.findall(r"<loc>https://payrolltaxbystate\.com/([^<]*)</loc><lastmod>(\d{4}-\d{2}-\d{2})</lastmod>", r.stdout))
    cambiate = 0
    for u, d_ in voci.items():
        if u not in prima:
            continue
        h_ = subprocess.run(["git", "-C", str(radice), "show", f"HEAD:paytax/sito/{u}index.html"], capture_output=True, text=True)
        if h_.returncode != 0:
            continue
        diversa = _impronta_verifica(h_.stdout) != _impronta_verifica((SITO / u / "index.html").read_text(encoding="utf-8"))
        cambiate += diversa
        if diversa and d_ <= prima[u]:
            errore(f"/{u}: testo cambiato rispetto all'ultima versione salvata ma lastmod fermo a {d_}")
        if not diversa and d_ != prima[u] and d_ != max(prima[u], G.MODIFICATE_IL.get(u, "")):
            errore(f"/{u}: testo uguale all'ultima versione salvata ma lastmod spostato da {prima[u]} a {d_}")
    print(f"Lastmod: {len(voci)} pagine, registro = sitemap = impronta ricalcolata; {cambiate} con il testo cambiato dall'ultima versione salvata, tutte con data nuova")


def main():
    rete = "--rete" in sys.argv
    controlla_fonti(rete)
    controlla_parametri()
    controlla_esempi()
    controlla_js_python()
    controlla_stampati()
    controlla_faq()
    controlla_ricerche()
    controlla_lsl()
    controlla_festivi()
    controlla_lavoro()
    controlla_paga()
    controlla_struttura()
    controlla_scadenze()
    controlla_lastmod()
    controlla_monetizzazione()
    controlla_contatti()
    controlla_parole()
    if "--browser" in sys.argv:
        browser()
    for a in AVVISI:
        print("   avviso:", a)
    if ERRORI:
        print(f"\n{len(ERRORI)} ERRORI:")
        for e in ERRORI[:80]:
            print(" -", e)
        sys.exit(1)
    print(f"\nTutti i controlli superati ({len(AVVISI)} avvisi).")


if __name__ == "__main__":
    main()
