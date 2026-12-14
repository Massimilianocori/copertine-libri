# Payroll Tax by State (Australia) – note di lavoro

Costruito l'11/11/2026 dal piano della sez. 8 di `studio-business/intelaiatura/verifica-2026-11-09-payroll-tax-australia.md`.
Sito statico in inglese (en-AU) generato da `genera.py` in `sito/`: payroll tax delle 8 giurisdizioni australiane per l'anno
fiscale **2026-27** (1/7/2026 – 30/6/2027) e un calcolatore multi-Stato che gira solo nel browser.
Indirizzo: `https://payrolltaxbystate.com` (dal 13/11; costante `URL_SITO` in `genera.py`, unico punto da cambiare).
**Il sito Netlify NON è stato creato e niente è stato pubblicato** (passi in fondo). Nessun commit fatto.

## Pagine (21 indicizzabili + 404)

| Pagina | Contenuto |
|---|---|
| `/` | calcolatore 8 Stati in alto (con un esempio NSW+VIC+QLD), tabella 2026-27 con fonte e data, grafici soglie/aliquote, novità, guide, 5 FAQ |
| `/calculator/` | calcolatore, metodo (formula di ogni Stato con la fonte), cosa non fa, 3 FAQ, JSON-LD WebApplication |
| `/nsw/ … /nt/` (8) | cifre chiave, come si calcola (testo + formula), **esempi ufficiali ricalcolati dal nostro motore** (ACT e NT: esempio nostro dichiarato come tale), calcolatore dello Stato (Stato + "altri Stati"), soglia mensile e registrazione, scadenze, novità 2026-27, storico dal 2021-22, grouping, strumenti ufficiali, 2-4 FAQ, fonti |
| `/interstate-wages/` | regola, 8 esempi ufficiali ricalcolati, un caso a 4 Stati, regole nexus |
| `/grouping/` | come si viene raggruppati, DGE, esclusione, link alle 6 pagine ufficiali + Acts ACT/NT; nessun calcolo |
| `/regional-rates/` | VIC 1,2125 % (regola 85 %), QLD −1 % fino al 30/6/2030, aree, amnistia QLD, esempi nostri |
| `/thresholds-history/` | tabella 2021-22 → 2026-27 per Stato (celle vuote dove la fonte ufficiale non è leggibile) |
| `/due-dates/` | scadenze mensili e annuali per Stato, calendario 2026-27 NSW/QLD (e SA) |
| `/what-changed-2026-27/` | ACT (soglia 1,75 mln e 5 aliquote), NT 6,5 %, altri invariati, tabella ACT 2025-26 vs 2026-27 (nostro calcolo) |
| `/payday-super/` | dal testo della legge (C2025A00057): 7 giorni lavorativi, 20 giorni, 12 %, maggiorazione 60 %, abrogazione "approved clearing house" |
| `/over-the-threshold/` | passi, soglie di registrazione per Stato, sanzioni (portale congiunto) |
| `/about/`, `/how-we-check/`, `/privacy/`, `404.html` | |

FAQ: 53 domande (48 dell'11/11 + 5 del 13/11), ognuna nata da un suggerimento vero dell'autocompletamento Google (`gl=au`, `dati/domanda.json`, 66 radici,
628 suggerimenti, 11/11/2026) o da una ricerca con volume misurato in Australia (`dati/volumi-2026-11-13.json`, vedi 13/11); JSON-LD FAQPage identico al testo visibile.

## Fonti (lette con il nostro server l'11/11/2026, nessun blocco aggirato)

`raccolta/fonti.py` legge **69 fonti** e controlla **181 frasi esatte** (cifre ed esempi); scrive `dati/fonti.json` (HTTP, SHA-256, data
"Last updated" della pagina, esito di ogni frase). 66 lette con HTTP 200; 3 **non lette** (403 Cloudflare, mai aggirate): ATO (Payday
Super), ACT Revenue Office, NT Treasury. Le cifre ACT e NT vengono dal portale congiunto `payrolltax.gov.au/resources` e dai testi di legge.

Principali: portale congiunto (Last updated 28/10/2026); Revenue NSW (rates, interstate, key dates, registration, grouping, calculator);
SRO Victoria (current rates + CSV, threshold and phase-out, regional, surcharges, historical rates, grouping, lodgement) e **Payroll Tax Act 2007 (Vic)**
versione autorizzata 041, sch 1 cl 1, 1A, 5, 7A; QRO (rates,
deductions + immagine dell'esempio, regional discount, mental health levy, calculators, due dates, register, grouping, amnistia, panoramica
dell'Home Ownership and Other Legislation Amendment Act 2026) e
**Payroll Tax Act 1971 (Qld)** s 10, 10A, 29; WA Payroll Tax Employer Guide (calculation, interstate, local, returns, registration,
grouping) e **Pay-roll Tax Assessment Act 2002 (WA)** ss 8, 10, 13, 14; RevenueSA (rates, how calculated, rate table PDF, returns, register,
grouping, nexus) e **Payroll Tax Act 2009 (SA)** sch 1; SRO Tasmania (rates, Annual Adjustment Return Guideline PDF con 5 esempi,
lodge, registration, grouping) e **Payroll Tax Act 2008 (Tas)** sch 1 (formule in immagine, lette); ACT: **Determination 2026
DI2026-151** + explanatory statement, Determinations 2025/2024/2016 (storico), **Payroll Tax Act 2011** sch 1, s 9; NT: **Payroll Tax Act
2009** "as in force at 1 July 2026" (s 7A, s 87, sch 1 – formula AD letta dall'immagine della pagina 67 del PDF); Payday Super:
**Treasury Laws Amendment (Payday Superannuation) Act 2025** (Federal Register of Legislation).

## Formule: confermate sui testi ufficiali (nessuna stimata)

Tutte le formule del calcolatore sono in `motore.py` (riferimento Python) e identiche in `stile.MOTORE_JS`.

| Stato | Formula (W = salari australiani, q = quota dello Stato, f = giorni/365) | Confermata su |
|---|---|---|
| NSW | soglia 1,2 mln × q × f; 5,45 % | pagina Revenue NSW con 5 esempi |
| VIC | Act 2007 sch 1 cl 5 (cl 7A gruppi): ND = minore tra (b) D1 = 1 mln × q × f e (a) D1 − (w − 3 mln × q × f) × 50 %, (a) negativo = 0; **nessun limite su W** (con anno parziale la riduzione parte da 3 mln × f e la soglia è nulla da 5 mln × f); 4,85 % / 1,2125 %; **sovrattasse calcolate** 1 % sopra STA1 = 10 mln × f e +1 % sopra 100 mln × f (× q) | Act (versione autorizzata 041) + pagina SRO (2 esempi 2024-25 con 900k/45 %) + pagina surcharges; 2 casi calcolati dalla legge: 2,9 mln in 183 giorni → soglia 0, imposta 140.650,00; in 329 giorni → soglia 803.424,66, imposta 101.683,90 |
| QLD | AD = q × (K f − (W − K f)/7), K = 1,3 mln (Act s 29: **prima si riduce la soglia per i giorni, poi il taglio 1/7**, non "× f alla fine" come nel piano); 4,75 % / 4,95 % sopra 6,5 mln; −1 % regionale (non sopra 350 mln); **levy calcolata** 0,25 % sopra 10 mln e 0,5 % sopra 100 mln (soglie × q × f) | Act + esempio QRO 932.460 + 3 esempi levy (315.000, 3.750, 48.750) |
| WA | AAT = 1 mln × f, AUT = 7,5 mln × f; D = (AAT − (W − AAT) × 2/13) × q (Act ss 10, 13: anche qui **soglie ridotte per i giorni prima del taglio**) | Act + 3 esempi (969.231; 134.616/47.596,12; 6.600) |
| SA | nulla se W ≤ 1,5 mln × f; R = (W/f − 1,5 mln)/200.000 × 4,95 % fino a 1,7 mln annualizzati, poi 4,95 %; deduzione 600.000 × q × f | **Act sch 1 (formula esatta)**; la tabella RevenueSA è "indicativa": le 200 righe stanno entro 0,01 punti dalla formula |
| TAS | **marginale**: 4 % sulla fascia tra le due soglie ripartite, 6,1 % sopra la seconda | Act sch 1 (immagini delle formule) + 7 esempi della Guideline (54.400, 77.589, 72.800, 112.523, 44.741, 76.466, 116.153) |
| ACT | **non marginale**: un'unica aliquota R scelta dallo scaglione di W, applicata a tutti i salari ACT sopra la soglia ripartita | Act sch 1 + DI2026-151 (+ schedule 2A 2025-26 che faceva lo stesso) |
| NT | AD = ETA − (W − ETA)/2 ≥ 0, ETA = 2,5 mln × f; imposta (w − q AD) × R; 6,5 % se W ≥ 100 mln | Act s 7A e sch 1 |

**Rimandato all'ufficio (non calcolato):** un solo caso. ACT con anno parziale e salari totali ≤ 1,75 mln ma sopra la soglia
ridotta: si è tenuti a pagare, ma la tabella della determinazione parte "more than $1.75 million" e non dà un'aliquota per quel
livello. Il calcolatore scrive "not calculated" e rimanda all'ACT Revenue Office.

Differenze rispetto al piano (sez. 8.4), tutte per seguire il testo ufficiale: sovrattasse VIC e levy QLD sono **calcolate** (le pagine
ufficiali danno formula ed esempi) invece che solo segnalate; QLD e WA applicano i giorni alla soglia prima del taglio (Acts).
Non modellati (detto nelle pagine): esenzioni, contractor, apprendisti, indennità, ripartizione dell'imposta tra i membri del gruppo
(il risultato è il totale del gruppo), dichiarazioni mensili (la cifra mensile è annuale/12).

## File

| File | A cosa serve |
|---|---|
| `genera.py` | genera tutte le pagine (testi per Stato in `STATI`, FAQ da `dati/faq.json`) |
| `motore.py` | motore di calcolo di riferimento in Python |
| `stile.py` | CSS, icone, marchio, `MOTORE_JS` (copia del motore) e interfaccia del calcolatore |
| `verifica.py` | controlli (sotto); `--rete` rilegge le fonti, `--browser` lancia `verifica_browser.js` |
| `verifica_browser.js` | Playwright: 22 pagine × 375/1280 px × chiaro/scuro, niente scorrimento orizzontale, errori JS, testo < 11 px; 7 casi del calcolatore (anche ACT "not calculated" e link condiviso); pulsante del tema. Screenshot in `cache/screenshot/` (fuori da git) |
| `raccolta/fonti.py` | rilegge le 67 fonti e le frasi -> `dati/fonti.json` |
| `raccolta/domanda.py` | autocompletamento Google gl=au -> `dati/domanda.json` |
| `dati/giurisdizioni.json` | parametri 2026-27 (`parametri`) e fatti per Stato con gli id delle fonti |
| `dati/storico.json` | soglie e aliquote 2021-22 → 2026-27 (null = nessuna fonte ufficiale leggibile: NSW 2021-22, NT fino al 2024-25) |
| `dati/payday_super.json` | contenuto della pagina /payday-super/ (sezioni con fonti, esempio di un giorno di paga di luglio 2026 costruito solo con le regole della legge) |
| `dati/esempi_ufficiali.json` | 28 esempi numerici ufficiali + 2 casi calcolati dalla legge VIC (`legge: true`, non mostrati come ufficiali) + tabella SA (200 righe) + scaglioni ACT + regole NT + soglie mensili NSW + soglie sovrattasse VIC |
| `dati/faq.json` | 48 FAQ con la ricerca d'origine e le fonti |
| `dati/affiliati.json` | Employment Hero e MYOB: **preparati, spenti** |
| `grafica/` | font OFL (Public Sans, Source Serif 4), `og.html` + `og.js` -> `og.png` |

## Controlli (`python3 paytax/verifica.py --browser`, risultato dell'11/11/2026 dopo la revisione: 0 errori, 0 avvisi)

1. Fonti: 66 con HTTP 200, impronta, 181 frasi trovate; 3 non lette con motivo. Con `--rete` rilettura oggi; se la data "Last updated" di una pagina cambia o supera il nostro controllo: avviso.
2. Parametri: ogni soglia, aliquota, rapporto del JSON è scritto in una frase trovata nella sua fonte; aliquote 0-10 %; anno fiscale non scaduto (errore dopo il 30/6/2027).
3. Esempi: 28 ufficiali + 2 dalla legge VIC (35 cifre) entro tolleranza (1-3 $ dove l'ufficio arrotonda i passi), anche col JS; tabella SA; limiti ACT; regole NT; soglie mensili NSW; soglie sovrattasse VIC.
4. JS pubblicato = Python su 5.038 casi (5.000 casuali + 38 limite), nessuna imposta negativa, soglia ripartita ≤ piena, aliquote 0-10 %.
5. Numeri stampati (home) = motore; parametri nei calcolatori = JSON; nessun segnaposto.
6. FAQ da ricerche vere (autocompletamento o volume misurato > 0); JSON-LD = testo.
6b. (13/11) Ricerche misurate `RICERCHE_PAGINA` di `genera.py`: volume > 0 in `dati/volumi-2026-11-13.json`, la prima tutta nel titolo, le altre in titolo + h1 + descrizione + FAQ; titoli e descrizioni unici, descrizioni ≤ 160; nessuna chiave nel file misurato.
7. Canonical, titoli ≤ 65, descrizioni 70-165, un h1, link e ancore, sitemap = canonical, le 21 pagine del piano, robots, netlify.toml, chiave IndexNow, og.png, GoatCounter in ogni pagina (404 compresa), fonti con data e avviso "not tax advice" in ogni pagina di contenuto; modulo `corrections` (honeypot, consenso, email facoltativa) e privacy che lo spiega; spazio pubblicitario sempre dopo il calcolatore; parole del **contenuto proprio** (solo `<main>`, senza calcolatore, fonti, griglie delle guide, avviso): almeno 500 per ogni pagina di contenuto (oggi il minimo è /over-the-threshold/ con 515) e almeno 900 per /payday-super/, /regional-rates/, /what-changed-2026-27/, /how-we-check/.
8. Monetizzazione: `monetizzazione.controlla_sito` + nessun link affiliato a programmi spenti + prova di resa del riquadro acceso (rel="sponsored noopener", riga di trasparenza).
9. Nessun dato personale, nessun nome di modello AI (sito, codice, dati, questa nota).

Anche: `python3 studio-business/strumenti/monetizzazione.py verifica paytax` (0 errori).

## Aggiornamento ogni 1° luglio (e dopo i bilanci statali di maggio-giugno)

1. `python3 paytax/raccolta/fonti.py` – le frasi che spariscono indicano le cifre cambiate. Rileggere a mano le pagine segnalate, ACT
   (nuova determinazione "Taxation Administration (Amounts and Rates—Payroll Tax) Determination AAAA" sul registro ACT) e NT (Act aggiornato).
2. Aggiornare `dati/giurisdizioni.json`: `anno_fiscale`, `inizio`, `fine`, `giorni_anno` (**2027-28 ha 366 giorni**, 29/2/2028),
   `controllato_il`, `parametri`, testi per Stato; aggiornare le frasi `cerca` in `raccolta/fonti.py` con le cifre nuove.
3. Aggiungere la colonna del nuovo anno in `dati/storico.json`; aggiornare i testi "what changed" (pagina `what-changed-2026-27/`:
   crearne una per il nuovo anno e tenere la vecchia), le date delle scadenze (`scadenze()` e `STATI[...]["scadenze"]`) e le FAQ con anni.
4. `python3 paytax/raccolta/domanda.py` (nuove ricerche) e controllare che ogni FAQ abbia ancora la sua ricerca.
5. `python3 paytax/genera.py && python3 paytax/verifica.py --rete --browser` → 0 errori. Poi IndexNow.
Ogni mese basta `python3 paytax/verifica.py --rete` (pagine ufficiali cambiate = avviso/errore).

## Monetizzazione

- **AdSense acceso** come gli altri siti: `paytax` aggiunto a `SITI` in `studio-business/strumenti/monetizzazione.py` e a
  `adsense_siti` e `_siti_della_rete` in `monetizzazione.json`; `ads.txt` scritto da `genera.py`; privacy con la sezione AdSense.
  Gli annunci sono automatici: è Google a decidere dove compaiono, quindi non si promette che non finiscano sopra il calcolatore;
  lo spazio `ad-slot` riservato da noi è sempre dopo il calcolatore (controllato da `verifica.py`).
- **Affiliazioni preparate ma spente** (regola: domande ai programmi solo a 1.000 visite al mese). Per accenderle: in
  `dati/affiliati.json` mettere `attivo: true` e l'`url` del link tracciato; aggiungere il dominio del link (es. quello di PartnerStack
  per Employment Hero) a `domini_affiliazione` in `monetizzazione.json`; rigenerare e verificare. I riquadri compaiono: sotto il risultato
  del calcolatore quando l'imposta è > 0, in `/payday-super/`, `/over-the-threshold/`, nelle 8 pagine Stato (Employment Hero e MYOB),
  in `/due-dates/` e `/thresholds-history/` (MYOB). Nessun premio o incentivo per prenotare una demo (termini Employment Hero).
- IndexNow: aggiunto in `studio-business/strumenti/indexnow.py` (`SITI`) e in `NON_ONLINE` finché il sito non è su Netlify.

## Da fare per pubblicare (passi del titolare)

1. Netlify: nuovo sito dal repository, Base directory `paytax/sito`, Build command vuoto, Publish directory `.`; nome
   `payroll-tax-by-state` (se diverso, cambiare `URL_SITO` e rigenerare).
2. Search Console: proprietà `https://payrolltaxbystate.com/` (meta di verifica già nelle pagine), inviare la sitemap.
3. Togliere l'host da `NON_ONLINE` in `indexnow.py` e lanciare l'invio.

## Limiti noti

- Storico: NSW 2021-22 e NT fino al 2024-25 non sono in fonti ufficiali leggibili dal server (celle "not on a source we can read").
- Payday Super: la pagina ATO risponde 403; scriviamo solo ciò che è nella legge e rimandiamo all'ATO per la clearing house.
- Correzioni: modulo Netlify `corrections` in /how-we-check/#corrections (pagina, messaggio, fonte facoltativa, email facoltativa,
  consenso obbligatorio, honeypot). Si attiva da solo quando il sito è su Netlify (Forms: controllare che il rilevamento dei moduli
  sia acceso e impostare la notifica email nel pannello Netlify). La privacy spiega cosa si riceve e perché.
- Media mensile: con l'anno intero è l'imposta annua ÷ 12; con un anno parziale è divisa per i mesi di impiego (giorni ÷ 365 × 12).
- ACT non calcolato: il totale dice "total excludes ACT (not calculated)" e rimanda all'ACT Revenue Office.
- QLD tetto dei 350 mln per lo sconto regionale: QRO parla di salari australiani, l'Act s 10A(4) dei salari imponibili del datore nel periodo;
  il calcolatore applica il tetto ai salari australiani e lo dice (nessuna differenza sotto i 350 mln).

## Domanda misurata e titoli dalle ricerche (13/11/2026, NON pubblicato: revisione indipendente, poi pubblicazione)

**Attenzione al mandato.** La richiesta parlava di domanda **USA** (SUTA, FUTA, withholding per Stato). Il sito è sulla payroll tax
**australiana** (en-AU, 8 giurisdizioni): titoli e FAQ si sono rifatti sulle ricerche **australiane** (`country=au`); quelle USA sono
misurate e scritte sotto solo come informazione (nessuna pagina USA costruita).

**Misura.** `api.seodata.dev /v1/keyword` il 13/11/2026: 305 richieste andate a buon fine (193 Australia, 110 USA, 2 di prova; un primo
giro da Python senza curl è stato respinto con 403 prima di arrivare ai dati ed è stato rifatto con curl). File `dati/volumi-2026-11-13.json`
(volume, cpc, frasi simili; `errore: 404` = frase non nel database). Chiave mai scritta: il grep del prefisso della chiave su `paytax/` è vuoto, e
`verifica.py` (6b) lo ricontrolla.

**Ricerche australiane più cercate (al mese).** payroll tax 8.100 · payroll tax nsw 6.600 (cpc 11 $) · payroll tax queensland 4.400 ·
payroll tax qld 3.600 · payroll tax victoria 2.900 · payroll tax wa = western australia 2.400 · payday super 1.900 (cpc 17 $) = payday
superannuation 1.900 · payroll tax calculator 1.600 (cpc 15,6 $) · payroll tax thresholds 1.600 (cpc 23 $) · nsw payroll tax threshold 1.600 ·
payroll tax vic 1.600 · current super rate australia 1.600 · payroll tax sa = south australia 1.300 · payroll tax act 1.300 · what is payroll
tax 1.300 · nsw / qld payroll tax rate 1.000 · qld payroll tax threshold 880 · payroll tax rates 880 · vic payroll tax threshold 720 ·
payroll tax tasmania 590 (cpc 29,7 $) · superannuation rate 2026 590 · victoria payroll tax rate 480 · payroll tax due dates 480 ·
how is payroll tax calculated 390 · payroll tax nt = northern territory 320 · payroll tax registration / register for payroll tax 320 ·
payroll tax grouping 320 · payroll tax exemptions 320 · payroll tax contractors 320. Nel database ma senza volume o assenti:
"payroll tax new south wales", "payroll tax interstate wages", "regional payroll tax", "payroll tax changes 2026", "payday super 2026".

**Cosa è cambiato (tutto da `genera.py`; `NOMI_RICERCA` sceglie il nome più cercato per ogni Stato, `RICERCHE_PAGINA` lega pagina e ricerche):**

| Pagina | Titolo prima | Titolo dopo | h1 dopo | Ricerca guida (vol.) |
|---|---|---|---|---|
| `/` | Payroll Tax by State 2026-27: Rates, Thresholds, Calculator | Payroll Tax Australia 2026-27: Rates and Thresholds by State | Payroll tax in Australia by state: 2026-27 rates, thresholds and calculator | payroll tax 8.100, payroll tax australia 480, payroll tax rates 880, payroll tax thresholds 1.600 |
| `/calculator/` | Payroll Tax Calculator 2026-27: All Australian States | Payroll Tax Calculator Australia 2026-27: All 8 States | Payroll tax calculator 2026-27: all Australian states in one | payroll tax calculator 1.600, … australia 320 |
| `/vic/` | VIC Payroll Tax 2026-27: … | Victoria Payroll Tax 2026-27: Threshold, Rate, Calculator | invariato + ": threshold, rate and calculator" | payroll tax victoria 2.900 > vic 1.600 |
| `/qld/` | QLD Payroll Tax 2026-27: … | Queensland Payroll Tax 2026-27: Threshold, Rate, Calculator | idem | payroll tax queensland 4.400 > qld 3.600 |
| `/tas/` | TAS Payroll Tax 2026-27: … | Tasmania Payroll Tax 2026-27: Threshold, Rate, Calculator | idem | payroll tax tasmania 590 > tas 170 |
| `/nsw/`, `/act/` | titolo invariato | invariato | **NSW** / **ACT** payroll tax 2026-27: threshold, rate and calculator (prima il nome intero, che nessuno cerca) | payroll tax nsw 6.600, payroll tax act 1.300 |
| `/wa/`, `/sa/`, `/nt/` | invariato (sigla) | invariato | nome intero + ": threshold, rate and calculator" (le due forme pareggiano: sigla nel titolo, nome nell'h1) | 2.400 / 1.300 / 320 per forma |
| 8 Stati, descrizioni | "{nome} payroll tax 2026-27: …" | "{sigla o nome} payroll tax ({l'altra forma}) 2026-27: …" | | |
| `/over-the-threshold/` | Over the Payroll Tax Threshold? Registering, State by State | Payroll Tax Registration: When to Register in Each State | Payroll tax registration: when you must register, state by state (briciole, piede e guide: "Registration") | payroll tax registration 320, register for payroll tax 320 |
| `/thresholds-history/` | Payroll Tax Thresholds History by State, 2021-2027 | Payroll Tax Thresholds by State and Year, 2021-22 to 2026-27 | invariato | payroll tax thresholds 1.600, payroll tax threshold vic 2025 140 |
| `/payday-super/` | invariato | invariato; descrizione con "12% superannuation guarantee" | invariato | payday super 1.900, superannuation rate 2026 590 |
| `/interstate-wages/` | | invariato; descrizione 161 → 156 caratteri | | |

URL invariati (nessun rinvio). Negli h1 gli anni "2026-27" non vanno più a capo sul trattino (`<span class="nw">`, `.nw{white-space:nowrap}` in `stile.py`).

**FAQ nuove (5, ognuna da una ricerca misurata, risposte solo con cifre già nei dati e fonti già controllate; JSON-LD = testo):**
home "What is payroll tax?" (what is payroll tax 1.300; fonte nuova `portal_about` = home di payrolltax.gov.au, 3 frasi, HTTP 200) ·
NSW "What is the NSW payroll tax rate?" (nsw payroll tax rate 1.000) · VIC "What is the payroll tax rate in Victoria?" (victoria payroll tax
rate 480) · storico "What were the payroll tax thresholds in 2025-26?" (payroll tax threshold vic 2025 140; dai dati di `storico.json`) ·
Payday Super "What is the super guarantee rate in 2026-27?" (superannuation rate 2026 590; "charge percentage means 12" del Payday Super Act).
Fonti: 70 (67 lette con 200, 3 non lette), 184 frasi.

**Domanda non coperta (nessuna pagina nuova costruita oggi):**

| Tema | Volume AU | Fonte ufficiale leggibile (curl, nessun blocco aggirato) | Giudizio |
|---|---|---|---|
| Esenzioni (payroll tax exemptions, nsw … exemptions) | 320 + 140 | Revenue NSW exemptions 200; QRO exemptions 200; SRO Vic: indirizzo da trovare (404 su due tentativi) | candidata n. 1: pagina "Payroll tax exemptions by state" solo con l'elenco ufficiale di ogni Stato; serve revisore (molte eccezioni) |
| Contractor (payroll tax contractors, contractors payroll tax) | 320 + 70 NSW + 50 QLD | Revenue NSW contractors 200; SRO Vic contractors 200; QRO contractor 200; RevenueSA contractors 200; WA: indirizzo da trovare | candidata n. 2, ma tema da consulenza (relevant contracts, medici): solo testo ufficiale citato, niente casi nostri |
| Aliquota del super (current super rate australia, super rate 2026) | 1.600 + 590 + 590 | ATO 403 (non letta); il 12 % è nel Payday Super Act (letto) | coperta in parte con la FAQ nuova di /payday-super/ |
| PAYGW / "is payroll tax deductible" | 9.900 / 140 + 70 | ATO 403 | non coperte: fonte non leggibile |
| GP / medical centres (gp payroll tax victoria 170, patient tax qld 90) | piccole | QRO amnistia già letta (qld_amnesty) | da rivalutare con le esenzioni |

**USA (solo misura, il sito non tratta gli USA):** payroll taxes 18.100 (cpc 32 $) · payroll tax calculator 18.100 · suta 5.400 ·
employer payroll taxes 4.400 (cpc 33 $) · futa tax rate 3.600 · california payroll tax 2.400 · california withholding 2.400 · state withholding
tax 1.900 · texas payroll tax 1.300 · florida / new jersey payroll tax 1.000 · payroll tax by state 590 (in Australia 140) · "<state> unemployment
tax rate" 30-390 · "<state> suta rate 2026" e "<state> new employer rate": non nel database · social security wage base 2026 50.
Fonti: IRS Pub 15 e Topic 759 200; California EDD 200; SSA 403; Texas TWC 202 vuota (pagina in JS). Un sito o una sezione USA sarebbe un
progetto a parte (su un dominio diverso: payrolltaxbystate.com è già il dominio di questo sito australiano; pubblico, valuta e fonti diversi): da proporre alla sessione principale, non fatto qui.

**Controlli del 13/11:** `python3 paytax/genera.py` → `python3 paytax/verifica.py` 0 errori, 0 avvisi (nuova sezione 6b: 49 ricerche su 15
pagine); `python3 studio-business/strumenti/monetizzazione.py verifica paytax` 0 errori; Playwright 375/1280 su `/`, `/qld/`,
`/over-the-threshold/` con tutte le richieste esterne bloccate: niente scorrimento orizzontale, nessun errore JS, titoli e h1 nuovi.

**Revisione indipendente del 13/11 (prima della pubblicazione).** Rilette oggi con curl (UA normale, nessun blocco aggirato) 14 fonti:
portale congiunto (home e resources, "Last updated on: 28/10/2026"), Revenue NSW, SRO Victoria (current rates, regional, surcharges), QRO,
WA Employer Guide, RevenueSA, SRO Tasmania, determinazioni ACT DI2025-161 e DI2026-151, Payroll Tax Act 2009 (NT) in vigore all'1/7/2026,
Payday Super Act C2025A00057; ACT Revenue Office e NT Treasury rispondono 403 (non aggirato). Soglie e aliquote 2026-27 e 2025-26 degli
8 Stati, storico NSW dal 2022-23, sovrattasse e tasso regionale VIC, 12 % ("charge percentage means 12"): tutte uguali alle fonti.
Correzioni: la FAQ "What is payroll tax?" era una parafrasi delle frasi del portale → ora cita parola per parola le 3 frasi
di `portal_about`, e `verifica.py` (6) controlla che ogni citazione “…” di una FAQ sia dentro una frase controllata e trovata delle sue
fonti; descrizione di /payday-super/ senza la frase spezzata finale; indirizzo del sito in questa nota allineato a `URL_SITO`.

## Pulizia per AdSense e pagina delle scadenze (5/12/2026, NON pubblicato, nessun commit)

Metodo di `studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md` applicato a questo sito.

- **Misura (sitemap online, 21 pagine):** parole proprie fuori dalle citazioni da 326 (`/about/`) a 1.118; somiglianza massima 0,30; nessuna pagina sotto 200 parole proprie; 0 link di affiliazione; nessun blocco «rete di siti» nel piè di pagina; About, How we check (con modulo correzioni) e Privacy presenti. **Nessuna pagina tolta**: le 10 mai visitate hanno contenuto proprio.
- **Visite (GoatCounter, 12/11–5/12; il sito è online dal 12/11):** 135 in tutto; ultima settimana 74, quella prima 12. La crescita è una pagina sola: `/due-dates/` (57 delle 86 visite degli ultimi 14 giorni, 47 da Google, 3 da Bing, 2 da Yahoo), dal 30/11, cioè a ridosso della scadenza del 7 dicembre. Da lì 14 clic verso le pagine degli Stati (9 Victoria, 3 WA, 1 Tasmania, 1 ACT).
- **`/due-dates/` rinforzata:** nuova sezione «Next due dates» con le dichiarazioni di novembre e dicembre 2026 Stato per Stato e da dove viene ogni data. NSW, QLD e SA: calendario ufficiale (14 gennaio 2027 per dicembre). VIC, WA, TAS: solo la regola generale, nessuna data di dicembre diversa nelle pagine lette il 5/12 → 7 gennaio 2027 (giovedì). ACT e NT: dal testo di legge (7 e 21 giorni). Stessa frase nelle pagine `/vic/`, `/wa/`, `/tas/`. Il generatore controlla che nessuna di queste date cada di sabato o domenica.
- **Fonti rilette il 5/12 con il client semplice:** `portal_lodging`, `vic_monthly`, `vic_annual`, `qld_due`, `wa_returns`, `tas_lodge` (200, frasi nuove aggiunte in `raccolta/fonti.py`). **Revenue NSW e RevenueSA il 5/12 rispondono 403**: non rilette, le loro cifre restano quelle lette l'11/11 (la pagina lo dice nella data di ogni fonte). Al prossimo `verifica.py --rete` vanno riprovate; se il 403 resta, vanno segnate `non_letta` con il motivo.
- **Cancello della pubblicità** (`cancello_pubblicita()` in `genera.py`, registro `dati/cancello_pubblicita.json`, controllo in `verifica.py`): script AdSense solo nelle pagine in indice con almeno 200 parole proprie fuori dalle citazioni; mai su privacy e 404 (prima lo avevano). Oggi: 20 pagine con lo script.
- **lastmod:** resta la data del controllo delle fonti (11/11), tranne le 4 pagine cambiate oggi (`MODIFICATE_IL` in `genera.py`).
- **Avviso aperto:** payrolltax.gov.au/lodging dice «Last updated on: 29/11/2026»; riletta il 5/12, tutte le frasi ci sono.
- **Da fare:** rifare il blocco delle prossime scadenze dopo il 14 gennaio 2027 (gennaio e febbraio 2027: attenzione alle feste di marzo, il calendario SA dà 9 marzo).

## Aliquota del super guarantee e scadenze del super (7/12/2026, NON pubblicato, nessun commit)

**Perché.** Domanda misurata oggi in Australia (`api.seodata.dev /v1/keyword`, `country=au`, 24 frasi, file nuovo `dati/volumi-2026-12-07.json`,
chiave mai scritta): superannuation rate 2025 9.900 · super guarantee percentage 6.600 · super guarantee rate = rates = superannuation
guarantee rate 5.400 (cpc 2,6 $) · super due dates = superannuation due dates 3.600 · super guarantee rate 2025 2.900 · super payments due
dates 1.300 · sgc rate = super guarantee charge rate 1.300 · sgc rate 2025 1.000 · super guarantee rate history 590 · superannuation rate 2026
590 · super guarantee rate increase 320 · when are super payments due 260 · super quarterly due dates 210 · what is the super guarantee rate 210 ·
super guarantee rate 2026 110. Senza dati (0): current super guarantee rate, super rate history, super due dates 2026, super guarantee 12%.
`verifica.py` ora legge tutti i file `dati/volumi-*.json` (6 e 6b) e cerca la chiave in ognuno.

**Fonti nuove (lette il 7/12/2026 con `raccolta/fonti.py`, client semplice urllib, HTTP 200, tutte le frasi trovate).** Il testo della
legge sul Federal Register of Legislation, in quattro versioni (la pagina `latest/text` è solo l'indice: il testo sta nel file
`…/text/original/epub/OEBPS/document_1/document_1.html` della versione):
- `super_rate_now`: Superannuation Guarantee (Administration) Act 1992, **Compilation No. 78**, 1/7/2026 (C2026C00272): s 17A «charge percentage
  means 12.», qualifying earnings (s 10A), maximum contributions base. **Dal 1/7/2026 la legge non ha più la tabella per anno**: 12 senza data di fine.
- `super_rate_table`: **Compilation No. 77**, in vigore 27/3/2026–30/6/2026 (C2026C00146), ultima con la tabella della s 19(2):
  2013-14 9,25 · 2014-15→2020-21 9,5 · 2021-22 10 · 2022-23 10,5 · 2023-24 11 · 2024-25 11,5 · dal 1/7/2025 12; e la s 23(6) «within the period
  of 28 days after the end of the quarter» (vecchia scadenza trimestrale).
- `super_rate_2012`: compilazione dell'1/8/2012 (C2012C00615): «(2) The charge percentage is 9.» e, nelle note,
  l'Amendment Act 2012 (No. 22, 2012) non ancora in vigore che portava al 12 dal 1/7/2019.
- `super_rate_1992`: testo originale del 1992 (s 20): due scale per la payroll nazionale 1991-92 sopra/sotto 1 mln, da 3 % e 4-5 % nel 1992-93 a 9 dal 2002-03.
  Il 5 di gennaio-giugno 1993 per le payroll grandi dipendeva da un regolamento (s 20(4)), altrimenti 4: non sappiamo se la condizione si è avverata e la pagina lo dice in modo neutro.
- `payday_act` (riletto, 200, stessa impronta): 4 frasi nuove dalle regole di passaggio (Sch 1 item 182 e 186): la legge nuova vale per i QE day
  dal 1/7/2026; contributi versati «between 1 July 2026 and 28 July 2026» vanno prima al trimestre «ending on 30 June 2026»; niente late payment
  offset per quel trimestre. **La data 28 luglio 2026 è scritta nella legge**, quindi compare nel sito.
- `ato_payday`: riprovata oggi, **403** (non aggirata). Non scritto per questo: l'importo in dollari del maximum contributions base 2026-27,
  la clearing house, le indicazioni pratiche dell'ATO. Revenue NSW oggi risponde 403 (non riletta: la frase «super = taxable wages» resta quella dell'11/11).
Fonti: 71 lette con 200 + 3 non lette; 217 frasi controllate.

**Pagine.**
- **Nuova `/super-guarantee-rate/`** («Super Guarantee Rate 2026-27: 12% (History Since 1992)»): tabella 2013-14→2026-27 con la sezione della legge,
  tabella 1992→2002 a due scale, il 9 fisso fino al 2012-13, il calendario del 2012 (12 nel 2019) arrivato sei anni dopo, cosa cambia dal 1/7/2026
  (qualifying earnings, QE day, maximum contributions base) con rimando a `/payday-super/` senza ripeterla, esempio **nostro** dichiarato
  (85.000 $ ogni due settimane: 392,31 $ a giorno di paga, 10.200,06 $ l'anno; +425,10 $ rispetto all'11,5 %, +2.124,98 $ rispetto al 9,5 %),
  differenza tra aliquota e charge, 8 FAQ (7 nuove + «What is the super guarantee rate in 2026-27?» spostata da /payday-super/).
  Ogni citazione della legge è in `<q>`: **`verifica.py` (6) controlla che ogni `<q>` del sito sia parola per parola dentro una frase controllata
  e trovata** (23 citazioni oggi). Parole proprie 1.665 (le `<q>` non contano), somiglianza massima 0,14 (con /payday-super/).
- **`/payday-super/`** (stessa pagina, niente pagina /super-due-dates/): titolo «Payday Super and Super Due Dates 2026-27: 7 Business Days», h1 e
  descrizione nuovi; sezione `#due-dates` «Super due dates 2026-27: every payday, not every quarter» con tabella (ultimo trimestre aprile-giugno 2026:
  entro 28 giorni, cioè entro il 28/7/2026; ogni giorno di paga: 7° giorno lavorativo; 20° nei casi previsti; trimestri dal luglio 2026: nessuna data);
  2 FAQ nuove (super due dates, super quarterly due dates); la FAQ «When is super due…» diventa «When are super payments due under Payday Super?».
  Parole proprie 1.411, somiglianza 0,17.
- Collegamenti: home (voce Payday Super in «What changed»), `/due-dates/` (sezione `#super` «Looking for super due dates?»), griglia Guide e
  piè di pagina «Guides» di tutte le pagine, sitemap (lastmod 7/12 per home, due-dates, payday-super, super-guarantee-rate, how-we-check),
  how-we-check (fonti per giurisdizione: «Super guarantee rate (Commonwealth)»). `RICERCHE_PAGINA`: 11 ricerche sulla pagina nuova, 6 su /payday-super/.
- AdSense: cancello rispettato (24 pagine, script su 21; pagina nuova sopra 200 parole proprie e sotto 0,6 di somiglianza).
- Pulizia: in `verifica.py` il prefisso della chiave è spezzato con `"".join(...)` perché `"sd_" + "live…"` veniva unito nel `.pyc` e il grep lo trovava.

**Controlli del 7/12:** `genera.py` → 23 pagine in indice + 404; `verifica.py` 0 errori (1 avviso vecchio: portal_lodging «Last updated 29/11/2026»);
`monetizzazione.py verifica paytax` 0 errori; grep del prefisso della chiave su `paytax/` vuoto. Playwright non lanciato (controllo a 375 px da fare con
`verifica.py --browser` prima di pubblicare: le tabelle nuove stanno in `.tab` con scorrimento interno).

**Da fare:** al 1° luglio 2027 rileggere `super_rate_now` (se il Parlamento cambia il 12 la frase sparisce e `verifica.py` dà errore);
riprovare l'ATO per il maximum contributions base; rimisurare «super due dates» dopo la pubblicazione.

**Correzioni dopo la revisione indipendente (7/12/2026, 8/10, nessun bloccante):** (1) «no quarterly super due dates in 2026-27» era inesatto
(la finestra aprile-giugno 2026 chiude il 28/7/2026, dentro il 2026-27): ora «for wages paid from 1 July 2026» in /payday-super/ (testo, descrizione),
FAQ «super due dates» e /due-dates/#super. (2) Tolta l'affermazione «employer super contributions are taxable wages» da /super-guarantee-rate/ e
da /payday-super/ (citava nsw_register senza frase controllata; Revenue NSW e il Payroll Tax Act 2007 NSW su legislation.nsw.gov.au oggi danno 403,
non aggirati): ora si rimanda all'ufficio di ogni Stato. Resta da rivedere la FAQ della home «Does payroll tax include superannuation?» (stessa
fonte, scritta l'11/11). (3) s 20(4) del 1992 detta in modo neutro. (4) Titolo della fonte 2012 senza «to 10 December 2012». (5) «half a point a
year from 2015-16» (nel 2014-15 l'aumento era 0,25). (6) Cifre della tabella 1992 allineate a destra.

## Sezione «Long service leave by state» (11/12/2026, NON pubblicato, nessun commit)

**Perché.** Domanda misurata l'11/12 in Australia (`api.seodata.dev /v1/keyword`, `country=au`, 18 chiamate, file `dati/volumi-2026-12-11.json`, chiave mai scritta):
long service leave 18.100 · nsw 14.800 (cpc 6,46 $) · calculator 9.900 · vic 8.100 · qld 6.600 · victoria 5.400 · wa = western australia 3.600 · act 3.600 · sa 2.900 ·
pro rata long service leave 1.600 · how long is long service leave 1.300 · how much long service leave after 7 years 880 · tasmania 720 · nt 390 · queensland 390 ·
long service leave after 7 years 170 · tas 70.

**Fonti (lette l'11/12/2026 con `raccolta/fonti.py`, client semplice, nessun blocco aggirato; id `lsl_*` in `dati/fonti.json`).**
- NSW `lsl_nsw`: pagina di NSW Industrial Relations su nsw.gov.au (guida e 55 FAQ sul Long Service Leave Act 1955), 200. legislation.nsw.gov.au dà 403: non usato.
- VIC `lsl_vic`: Long Service Leave Act 2018, versione autorizzata 006 (PDF, modifiche al 12/12/2025), 200.
- QLD `lsl_qld`: Industrial Relations Act 2016, testo intero in vigore (ss 93-110; s 95 è la regola), 200.
- WA `lsl_wa`: Long Service Leave Act 1958, versione 04-n0-00 (in vigore dal 1/12/2026). L'indirizzo dato nel mandato (`main_mrtitle_558`) porta a un'altra legge:
  quello giusto è `law_a468.html`, il testo è `RedirectURL?OpenAgent&query=mrdoc_50043.htm`. **Alla prossima versione il numero mrdoc cambia**: ripartire da `law_a468.html`.
- TAS `lsl_tas`: Long Service Leave Act 1976, `view/whole/html/inforce/current/act-1976-095`, 200.
- **Non lette (403, segnate `non_letta`): SA** (safework.sa.gov.au, legislation.sa.gov.au, sa.gov.au), **ACT** (worksafe.act.gov.au; legislation.act.gov.au 999), **NT** (nt.gov.au, legislation.nt.gov.au).
  Per questi tre: nessuna cifra, nessuna pagina, solo la riga «Not checked by us: read the official source» con il link. Fair Work e ATO non usati.
Fonti in tutto: 76 lette con 200 + 6 non lette; 319 frasi controllate.

**Pagine (6 nuove, 29 in indice).** `/long-service-leave/` (tabella per Stato con fonte e data per riga, risposta in alto, calcolatore in settimane, «after 7 years», fine rapporto,
cashing out, award/accordi/regole portatili, continuità e registri, Stati non letti, 6 FAQ) e `/long-service-leave/nsw|vic|qld|wa|tas/` (regola, pro rata, licenziamento/dimissioni/morte,
pagamento a fine rapporto, come si prende il congedo, continuità, chi non è coperto, 2 FAQ ciascuna). Collegamenti: home (sezione prima delle Guide), griglia Guide, piè di pagina,
una riga in ognuna delle 8 pagine Stato (SA, ACT, NT verso l'indice, con «Not checked by us»), how-we-check. `lastmod` 11/12 per le pagine nuove e per quelle toccate (`MODIFICATE_IL`).
Nessuna affiliazione nuova.

**File.** `lsl.py` (calcolo di riferimento, copia JS `CALC_JS`, testi delle pagine), `dati/long_service_leave.json` (regole, note per fascia, celle della tabella, `cifre`:
ogni numero mostrato con la frase della fonte, esempi ufficiali), funzioni `lsl_*` in `genera.py`, 16 FAQ in `dati/faq.json`.

**Calcolatore.** Stato + anni e mesi → settimane, solo per i 5 Stati letti. NSW, WA, TAS: 8 2/3 settimane a 10 anni, 4 1/3 ogni 5 anni in più; pro rata 8 2/3 × anni ÷ 10
(NSW da 5 anni, WA e TAS da 7). QLD: 8,6667 a 10 anni, poi in proporzione solo dopo altri 5 anni compiuti (s 95(2) alla lettera); pagamento proporzionale da 7 anni.
VIC: 1/60 del periodo da 7 anni; **la conversione anni → settimane (52 l'anno, 8,67 a 10 anni e 6,07 a 7) è nostra** e la pagina lo dice. Non toglie il congedo già preso, non calcola la paga.

**Controlli nuovi (`verifica.py` 6c).** Stati letti/non letti coerenti (nessuna pagina, regola o cifra per SA, ACT, NT); ogni voce di `cifre` ha la frase tra quelle trovate nella fonte
e il numero sta nella frase; **ogni numero scritto da noi** nelle 6 pagine (fuori dalle `<q>`, dall'elenco fonti, dal calcolatore e dai blocchi `data-nostro` con i calcoli nostri),
nella tabella, nelle note del calcolatore e nelle regole deve stare in `cifre`; le date devono essere la data di lettura o stare in una frase controllata; 4 esempi ufficiali ricalcolati
(NSW Dean 4,76 settimane, 20 anni 17,33, 10 anni 8,67; QLD 8,6667); risultato stampato = `lsl.calcola`; JS della pagina = Python in 920 casi. Le 142 citazioni `<q>` del sito restano
controllate dal punto 6. `verifica_browser.js` ora visita anche le pagine di secondo livello.

**Esito dell'11/12.** `genera.py` → 29 pagine + 404; `verifica.py` 0 errori (4 avvisi vecchi sulle date delle pagine payroll tax); `monetizzazione.py verifica paytax` 0 errori.
Playwright a 390 e 1280 px sulle 6 pagine nuove, `/nsw/`, `/sa/` e home (server locale, richieste esterne bloccate): nessuno scorrimento orizzontale dopo aver tolto il «nowrap» dalle
intestazioni delle tabelle «our calculation», nessun errore JS, calcolatore provato (VIC 7 anni 6,07 dopo la revisione; QLD 8 anni e 6 mesi 0 / 7,37; WA 17 anni 13,00 / 14,73).
Parole proprie (misura del cancello AdSense, citazioni escluse): indice 2.193, NSW 1.050, VIC 963, WA 860, QLD 815, TAS 812.

**Limiti e da fare.** (1) Le righe SA, ACT, NT restano senza cifre finché le fonti non si leggono: riprovare a ogni `verifica.py --rete`. (2) La pagina NSW cita la guida dell'ufficio,
non il testo della legge. (3) QLD: la legge non dice entro quanti giorni va pagato il saldo a fine rapporto, e la pagina lo dichiara. (4) Regimi portatili, award e accordi non letti:
le pagine rimandano. (5) Il piè di pagina e l'avviso generale parlano ancora solo di payroll tax («not tax advice»): le pagine nuove hanno in più la loro nota «not legal or workplace advice».
(6) Serve una revisione indipendente prima di pubblicare (tema di diritto del lavoro, molte eccezioni).

**Dopo la revisione indipendente (11/12, voto 8,8, 7 punti minori corretti).** (1) Victoria: 52 settimane l'anno in calcolatore, tabelle e testo (8,67 a 10 anni, 6,07 a 7), con la frase «our conversion, not a figure in the Act»; non citiamo calcolatori ufficiali perché non li abbiamo letti. (2) Fasce condizionate (`cond` in `fasce`: NSW 5-10, QLD/WA/TAS 7-10): l'etichetta diventa «Paid out only if the conditions below are met». (3) NSW: riga «months are counted as twelfths» (`note_calcolo`). (4) «1 year» / «1 month»; con `?state=sa|act|nt` il calcolatore mostra «not checked by us» con il link alla fonte. (5) QLD, redundancy: «As we read section 95(4)(c)(ii) … usually». (6) Tabella QLD: aggiunto il caso «passing of time» di s 95(4)(d). (7) Note NSW/WA/TAS: «Leave already taken is not subtracted here». `verifica.py`: la tabella passa ora dallo stesso filtro dei numeri di articolo usato per le pagine. Esito: 0 errori, monetizzazione 0 errori, indice a 390 px senza scorrimento.

## Sezione «Public holidays by state» 2026 e 2027 (13/12/2026, NON pubblicato, nessun commit)

**Domanda (misurata il 13/12 dalla sessione principale, ricerche al mese in Australia, trascritta in `dati/volumi-2026-12-13.json` senza nuove chiamate).** «victoria public holidays» 74.000,
«public holidays nsw» 60.500, «public holidays qld» 60.500, «public holidays wa» 49.500, «public holiday pay rates» 1.900, «public holiday pay» 1.000, «working on a public holiday» 320.

**Fonti lette il 13/12 (client semplice, stesso User-Agent di `raccolta/fonti.py`, nessun blocco aggirato).** Tutte 200, tutte le frasi trovate:
`ph_nsw` nsw.gov.au (tabella 2026-2027); `ph_wa` wa.gov.au (tabella); `ph_vic` file «Important Dates» del governo del Victoria su discover.data.vic.gov.au (righe `PUBLIC_HOLIDAY`);
`ph_act` file del governo dell'ACT su data.act.gov.au (festivi e trimestri scolastici); `ph_qld` Holidays Act 1983 su legislation.qld.gov.au; `ph_tas` Statutory Holidays Act 2000
su legislation.tas.gov.au; `ph_fwa` Fair Work Act 2009 (ss 114-116) su legislation.gov.au.
**Rifiutate (registrate come `non_letta`).** business.vic.gov.au 403; vic.gov.au/public-holidays 404; qld.gov.au 403; safework.sa.gov.au, sa.gov.au, legislation.sa.gov.au, cbs.sa.gov.au 403;
worksafe.tas.gov.au e tas.gov.au 403; cmtedd.act.gov.au e act.gov.au 403, legislation.act.gov.au 999; nt.gov.au 403, legislation.nt.gov.au solo pagina di manutenzione;
fairwork.gov.au e oir.qld.gov.au nessuna risposta. Il dataset dei festivi su data.gov.au si legge, ma è del Commonwealth e non è stato usato.

**Dati (`dati/public_holidays.json`, scritto da `raccolta/festivi.py`, grezzi in `raccolta/grezzi/festivi/`).** 174 righe: NSW 29, VIC 28, QLD 27, WA 27, TAS 38, ACT 25, SA 0, NT 0.
Ogni riga: Stato, anno, data, nome, ambito (statewide, additional, substitute, part-day, regional, restricted, unclear), origine, fonte, indirizzo, `checked_on`, frase della fonte.
Tre origini: `listed` (data stampata dalla fonte: NSW, WA, VIC, ACT), `rule` (data calcolata dal codice con la regola della legge: QLD, TAS), `easter` (la legge nomina il giorno; la data
del Venerdì santo viene dalle pagine NSW e WA, 3/4/2026 e 26/3/2027, e il calcolo della Pasqua la conferma). Il giorno della settimana lo calcola sempre il codice.
`non_controllate`: tutto SA e NT; elenco del governo QLD, show holidays e sostituzioni ministeriali; elenco del governo TAS; festivi locali NSW; venerdì della finale AFL 2027 (assente dal file);
scambi comunali della Melbourne Cup; ACT: tre righe 2026 del file (Reconciliation Day, King's Birthday, Labour Day) cadono di martedì contro la loro stessa descrizione e non sono mostrate come
date; il file non elenca un giorno aggiuntivo per Boxing Day 2026 (lunedì 28/12 «not checked»); 25 e 26/12/2027 hanno ambito `unclear` (il file li dice osservati lunedì e martedì).

**Pagine (9 nuove, 38 in indice).** `/public-holidays/` (confronto tra Stati dal 24/12/2026 al 29/3/2027, regole di paga, elenco Stati, 5 FAQ) e `/public-holidays/nsw|vic|qld|wa|sa|tas|act|nt/`
(riquadro «next public holiday» calcolato alla data di generazione, tabelle 2026 e 2027, giorni sostitutivi spiegati, note regionali e di mezza giornata, parte per il datore di lavoro, 4-5 FAQ).
SA e NT: nessuna data, riga «Not checked by us» con il collegamento ufficiale e le regole federali. Paga: solo le regole del Fair Work Act (assenza pagata alla paga base per le ore ordinarie,
richiesta ragionevole di lavorare, rifiuto ragionevole); nessuna maggiorazione scritta, si rimanda all'award o all'accordo. Collegamenti: menu (sesta voce), piè di pagina, griglia Guide, home,
una riga in ogni pagina Stato, indice e pagine Stato del long service leave, how-we-check. Nessuna affiliazione nuova; AdSense come nel resto del sito.

**File.** Nuovi: `festivi.py` (regole QLD e TAS, testi, segni `{d:}` data con riga, `{n:}` giorno dichiarato non festivo, `{x:}` data non controllata), `raccolta/festivi.py`,
`dati/public_holidays.json`, `dati/volumi-2026-12-13.json`, `raccolta/grezzi/festivi/` (6 file, circa 970 KB; il testo del Fair Work Act, 2 MB, non è conservato).
Modificati: `raccolta/fonti.py` e `dati/fonti.json` (13 fonti `ph_*`), `dati/faq.json` (41 FAQ nuove, 118 in tutto), `genera.py` (funzioni `ph_*`, menu, home, collegamenti), `verifica.py` (6d).

**Controllo nuovo (`verifica.py` 6d).** Ogni riga ha indirizzo uguale a quello della fonte registrata, `checked_on` valido, frase tra quelle trovate; anno e Stato coerenti; giorno della
settimana scritto dalla fonte uguale al calendario; date fisse al loro giorno; righe `rule` ricalcolate; ogni `<time>` delle pagine corrisponde a una riga dello Stato e ogni data scritta
nel testo ha la sua riga; SA e NT senza righe, date o riquadri. Provato guastando i dati quattro volte (data spostata, indirizzo e `checked_on` vuoti, riga aggiunta a SA, giorno della fonte
sbagliato): ogni volta la generazione o il controllo si fermano con l'errore giusto.

**Esito del 13/12.** `genera.py` → 38 pagine + 404, nessuna sotto la soglia AdSense; `verifica.py` 0 errori (4 avvisi vecchi sulle date delle pagine payroll tax); `monetizzazione.py verifica paytax`
0 errori; `verifica.py --browser` 156 viste, pagine nuove a posto a 375 e 1280 px, chiaro e scuro. Parole proprie (misura del cancello): indice 1.853, NSW 1.101, VIC 1.042, QLD 1.510,
WA 1.020, TAS 1.923, ACT 1.491, SA 909, NT 868.

**Limiti e da fare.** (1) QLD e TAS: date calcolate dalle leggi, non lette dagli elenchi dei governi (rifiutati); una sostituzione decisa dal ministro non la vediamo. (2) VIC e ACT vengono da file
di dati dei governi, non dalle pagine dei festivi; l'ACT ha i buchi detti sopra. (3) NSW: la tabella elenca il lunedì aggiuntivo per Anzac Day nei due anni, mentre una risposta della stessa
pagina dice altro; seguiamo la tabella. (4) TAS: la regola del Devonport Show è una nostra lettura dello Schedule. (5) Il riquadro «next public holiday» vale alla data di generazione, che la pagina
scrive. (6) Il piè di pagina dice ancora «fonti controllate l'11 November 2026» (data globale del payroll tax). (7) Serve una revisione indipendente prima di pubblicare.

**Dopo la revisione indipendente (13/12, voto 7,5, 1 punto bloccante e 12 minori corretti).** (1) Conteggi: dove un anno ha voci non controllate o righe `unclear` (VIC 2027, ACT 2026 e 2027) la griglia e la
tabella dell'indice scrivono «N dated by us (list incomplete)» (`ph_incompleto`, `ph_conta_html`); `verifica.py` 6d controlla numero e dichiarazione, provato guastando la pagina. (2) Il riquadro «next public holiday»
nomina le date non controllate dentro l'intervallo (ACT: lunedì 28/12/2026). (3) ACT: etichetta `unclear` neutra; il lunedì 26/4/2027 ha `etichetta` «Public holiday» e la nota «Listed by the source…». (4) Piè di pagina:
«Payroll tax sources checked on…; other pages show their own dates». (5) Le pagine delle festività non portano più l'avviso «not tax advice» né la frase sul ricontrollo delle cifre. (6) NSW Anzac Day: il testo dice
chiaro che la tabella aggiunge il lunedì nei due anni; la FAQ comincia con «Yes.». (7) «Christmas 2026» al posto di «this Christmas»; H1 dell'indice «how public holiday pay works»; niente «;» prima del punto nelle
citazioni; «unofficial calendars» al posto di «from memory». (8) Fonte e data di lettura una volta sopra ogni tabella (le righe restano con fonte e `checked_on` nei dati; il controllo pretende che coincidano).
(9) Tabella di confronto: prima colonna fissa e invito a scorrere sotto gli 820 px. Esito: `genera.py` 38 pagine, `verifica.py --browser` 0 errori (4 avvisi vecchi), `monetizzazione.py verifica paytax` 0 errori.
Parole proprie dopo le correzioni: indice 1.906, NSW 1.130, VIC 1.042, QLD 1.355, WA 1.019, TAS 1.721, ACT 1.480, SA 909, NT 864.

## Pagine «Redundancy pay», «Annual leave loading», «Casual loading» (13/12/2026, NON pubblicato, nessun commit)

**Domanda (misurata il 13/12 dalla sessione principale, ricerche al mese in Australia, trascritta in `dati/volumi-2026-12-13.json` senza nuove chiamate).** «redundancy pay» / «redundancy payments» 12.100
(date insieme nel mandato: la cifra è scritta per tutte e due), «redundancy payment table australia» 590, «annual leave loading» 4.400, «what is annual leave loading» 1.300,
«who is entitled to annual leave loading» 390, «casual loading» 2.400, «what is casual loading» 1.600.

**Fonti lette il 13/12 (client semplice, User-Agent di `raccolta/fonti.py`, nessun blocco aggirato; id `fw_*`).** Tutte 200, tutte le frasi trovate (104 frasi nuove):
- `fw_act_term`, `fw_act_leave`, `fw_act_casual`: Fair Work Act 2009, Compilation No. 73 (7 luglio 2026), volume 1 su legislation.gov.au. È l'ultima in vigore: l'elenco delle versioni
  (`/C2009A00028/latest/versions`, 200) la dà come `isLatest`, con fine il 1/1/2027: **dal 1° gennaio 2027 c'è una compilazione nuova, rileggere le sezioni citate**.
  Sezioni: 12 (regular casual employee), 15A, 16, 18, 22, 23, 55, 61, 66A-66MA, 86-94, 117-123, 139.
- `fw_act_wages`: stesso atto, volume 2 (`document_2`), sezione 294 (il national minimum wage order fissa il casual loading per chi non ha award né accordo).
- Sei modern award su **awards.fairwork.gov.au** (sito degli award del Fair Work Ombudsman, 200): `fw_award_retail` MA000004, `fw_award_clerks` MA000002, `fw_award_fastfood` MA000003,
  `fw_award_hospitality` MA000009, `fw_award_misc` MA000104, `fw_award_manufacturing` MA000010. Da qui, e solo da qui, vengono 17.5% (5 award) e 25% (6 award).
- **Rifiutate (registrate `non_letta`)**: `fw_ato_redundancy` ato.gov.au 403 (anche la pagina iniziale); `fw_fwo` www.fairwork.gov.au chiude la connessione senza rispondere; `fw_fwc` fwc.gov.au 403.
  Quindi: nessuna cifra fiscale sui redundancy payment (solo la frase «How a redundancy payment is taxed is set by the ATO; we could not read its page…» con il collegamento «the address we have for the ATO page, which we could not open») e nessuna cifra del national minimum wage order.

**Pagine (3 nuove, 41 in indice).**
- `/redundancy-pay/`: tabella della sezione 119(2) con le parole della legge (10 righe, 16 settimane a 9 anni e **12 da 10 anni**, come è stampato), quando è dovuta (s 119(1)), base rate (s 16),
  esclusi **come li scrive la legge**: s 121 (meno di 12 mesi, small business employer), s 123(1) (tempo determinato, serious misconduct, **casual**, training arrangement, regolamenti),
  s 123(4) (apprendisti, schemi di settore), s 122 (trasferimento); conteggio dei 15 dipendenti (s 23: tutti i dipendenti, casual solo se regular casual, entità associate insieme,
  i licenziati contati) e l'eccezione dell'insolvenza (s 121(4)); s 120 senza esiti inventati; tabella del preavviso s 117(3) e settimana in più oltre i 45 anni con 2 anni di servizio;
  servizio continuo (s 22, con la differenza tra preavviso e redundancy); award, accordi e contratti possono dare di più (nessuna cifra di award); imposte: solo rimando all'ATO.
  Nota: il mandato metteva i casual sotto la s 121; nella legge stanno nella s 123(1)(c) e la pagina lo scrive così.
- `/annual-leave-loading/`: i NES (ss 86-94) danno 4 settimane (5 per alcuni turnisti) alla paga base e **non nominano il loading**; il loading viene da award (s 139: «leave, leave loadings»),
  accordi o contratti (s 55(4), nota 2); tabella con la clausola di 5 award (17.5%, in tre «the greater of» con le maggiorazioni); chi ne ha diritto; fine rapporto (s 90(2), «as we read»;
  l'award hospitality lo dice espressamente); cashing out (s 93).
- `/casual-loading/`: a che cosa serve (nota dell'award retail), tabella con la clausola di 6 award (25%; eccezione 17.5% con ferie pro rata nell'award manufacturing, clausola 48.1),
  s 294 per chi non ha award (cifra non letta), definizione s 15A, «employee choice» ss 66AAB-66AAD, 66L, 66M (6 mesi, 12 nelle small business, risposta scritta entro 21 giorni, motivi di rifiuto).
Collegamenti: home (sezione nuova), indice long service leave («Long service leave in a final pay»), indice public holidays, griglia Guide, piè di pagina, menu del telefono, how-we-check
(riga nuova e prefisso `fw` nella tabella). **Non nel menu del computer**: provata la settima voce, tra 921 e 1040 px la barra usciva dallo schermo. `lastmod` 13/12.

**Calcolatori.** Redundancy: anni e mesi di servizio, paga base settimanale, età, dimensione (15 o più / meno di 15) → settimane e importo (s 119, 0 se s 121), preavviso (s 117).
Il preavviso è in settimane: il pagamento sostitutivo va alla «full rate of pay», che non calcoliamo. Il campo chiede l'età all'ultimo compleanno e la settimana in più si aggiunge da 45 (chi ha compiuto 45 anni è «over 45 years old»); una riga avverte che solo nel giorno del 45° compleanno il punto è discutibile.
Leave loading: paga settimanale × settimane × percentuale (17.5% iniziale perché sta nelle 5 clausole lette; modificabile). Casual: paga oraria + percentuale (25% iniziale dalle 6 clausole) × ore.
Gli esempi in dollari sono nostri, in blocchi `data-nostro` (1.200 $ la settimana, 30 $ l'ora: scelti per fare conti tondi, non sono paghe di award).

**File.** Nuovi: `lavoro.py` (calcoli di riferimento, tre copie JS, testi), `dati/fair_work.json` (tabelle e soglie, ognuna con la frase della legge; clausole degli award).
Modificati: `raccolta/fonti.py` e `dati/fonti.json` (13 fonti `fw_*`), `dati/faq.json` (15 FAQ, 133 in tutto), `dati/volumi-2026-12-13.json` (8 frasi), `genera.py` (funzioni `fw_*`, `Rimandi.elenco(lavoro=True)`,
collegamenti), `verifica.py` (6e, avviso e pagine attese nel punto 7, casi nel browser), `verifica_browser.js` (`CASI_FW`).

**Controllo nuovo (`verifica.py` 6e).** Le tabelle delle sezioni 117 e 119, i 12 mesi, i 15 dipendenti, i 45 anni e le 4 settimane sono **riletti con un'espressione regolare dentro la frase della legge**
e confrontati con `dati/fair_work.json`; le due tabelle stampate devono essere, parola per parola, la coda della frase; ogni clausola di award contiene la sua percentuale; ogni numero dei testi
(fuori da `<q>`, calcolatore, `data-nostro`, numeri di sezioni e clausole) sta in una frase letta; nessun «$» fuori dai calcolatori; le percentuali solo 17.5% e 25% e solo se in una clausola di un award
citato nella pagina; la sezione «tax» senza cifre e con il collegamento all'ATO; risultati stampati = `lavoro.py`; JS = `lavoro.py` = ricalcolo indipendente dalle righe lette nella frase
(24.040 casi per redundancy, 504 per ciascuno degli altri due); importi scritti dal JS = Python = decimali esatti. Provato guastando i dati quattro volte (16 → 18 settimane, 17.5 → 15, 15 → 20 dipendenti, «4 and 20 weeks» nel testo):
ogni volta errore. Nel browser: 14 casi sui tre calcolatori a 375 px.

**Esito del 13/12.** `genera.py` → 41 pagine + 404; `verifica.py --browser` 0 errori (4 avvisi vecchi sulle date delle pagine payroll tax), 168 viste; `monetizzazione.py verifica paytax` 0 errori.
A 390 px nessuno scorrimento orizzontale, tabelle comprese (quelle degli award si impilano). Parole proprie (misura del cancello, citazioni escluse): redundancy pay 2.342, annual leave loading 1.675, casual loading 1.597.

**Limiti e da fare.** (1) Indirizzo della pagina ATO non verificabile (403): è quello noto della pagina «Redundancy payments»; se l'ATO lo cambia il collegamento si rompe senza che ce ne accorgiamo.
(2) Regolamenti (Fair Work Regulations) non letti: le classi escluse «prescribed by the regulations» non sono elencate. (3) Sei award soltanto, tra tutti i modern award: le percentuali valgono per quelli, e la pagina lo dice.
(4) «As we read» sulla s 90(2) (loading sulle ferie non godute) e sul fatto che senza determinazione della FWC vale la tabella: letture nostre del testo. (5) Età 45: la settimana in più si conta da 45 anni compiuti (correzione della revisione); resta discutibile solo il giorno del compleanno, e la pagina lo scrive.
(6) Il calo da 16 a 12 settimane a 10 anni: la pagina non ne dà la ragione (la legge non la scrive) e rimanda solo al long service leave. (7) Serve una revisione indipendente prima di pubblicare.

**Dopo la revisione indipendente (13/12, voto 8,5, 1 punto bloccante e 9 minori corretti).** (1) Età: `eta >= 45` in `lavoro.py` e nel JS, campo «Age at last birthday», nota sul giorno del compleanno; 6e ricalcola con la stessa regola
e prova anche 44 anni. (2) Riga nel modulo: «If service is even one day over 1, 3 or 5 years, enter 1 extra month». (3) Importi in **centesimi interi**: paga, base, loading e paga oraria arrotondati a centesimi (a metà in su) prima di
moltiplicare o sommare, in Python (`tondo`, `cent`) e nel JS (`fwTondo`, `fwCent`); 1,005 dà 1,01; 6e confronta JS, `lavoro.py` e un ricalcolo con `Decimal`, uguali al centesimo. (4) Frase sulle imposte e testo del collegamento ATO riscritti.
(5) s 121(4)(d): «within 6 months before the insolvency, or… due to the insolvency of the employer», con due frasi nuove della legge. (6) FAQ sui casual e le ferie: «Not under the Fair Work Act…» e la clausola 48.1 dell'award manufacturing.
(7)-(9) Tolti «usually», «many modern awards», «many contracts»: solo ciò che è stato letto; «as we read it» sulle due frasi finali della pagina leave loading. (10) Cashing out per chi non ha award né accordo: s 94 citata (tre frasi nuove).

## Pagine «Minimum wage» e «Parental Leave Pay» (14/12/2026, NON pubblicato, nessun commit)

**Domanda (misurata il 13-14/12 dalla sessione principale, ricerche al mese in Australia, trascritta in `dati/volumi-2026-12-14.json` senza nuove chiamate).** «minimum wage australia» 60.500,
«what is minimum wage in australia» 9.900, «parental leave pay» / «parental leave payment» 18.100 (date insieme), «maternity leave pay australia» 6.600.

**Fonti lette il 14/12 (client semplice, User-Agent di `raccolta/fonti.py`, nessun blocco aggirato; id `mw_*` e `plp_*`).** Tutte 200, tutte le frasi trovate (55 frasi nuove):
- `mw_bga_news` business.gov.au, notizia «Changes for businesses from 1 July 2026» (pubblicata il 9 giugno 2026): «the new National Minimum Wage will be $26.44 per hour, or $1,005 per week» dal 1° luglio 2026;
  primo periodo di paga intero dal 1° luglio; «Paid Parental Leave will increase to 26 weeks from 1 July 2026». **È la sola frase letta che lega la cifra oraria alla data del 1° luglio 2026.**
- `mw_bga_pay` business.gov.au, «Employees' pay, leave and entitlements»: «$1004.90 per week (for a 38-hour week) or $26.44 per hour»; award, juniors (under 21), apprentices e trainees, disabilità. La pagina non ha
  una data nel testo (il suo `dcterms.date` dice 15 April 2026): per questo la data viene dalla notizia e `raccolta/paga.py` si ferma se le due pagine danno paghe orarie diverse.
- `mw_act` Fair Work Act 2009, Compilation No. 73, volume 2 (stesso indirizzo di `fw_act_wages`): sezioni 284, 285, 287 (ordine in vigore il 1° luglio, primo periodo di paga intero), 293, 294 (a chi si applica, minimi speciali, casual loading), 295.
- `plp_act` Paid Parental Leave Act 2010 (C2010A00104), Compilation No. 50 del 27 novembre 2026 (l'ultima nell'elenco delle versioni): sezioni 3, 4, 11D, 31AA, 31ABA (100/110/120/130 giorni; 90/100/105/110 con partner),
  32 (295 giorni, 330 ore), guida della Divisione 4 ($150,000 e $350,000 di partenza, poi indicizzati), 42, 64, 65 (7,6 × paga oraria minima), 68, 72, 80, 81 (7 anni), 82, 101 (40 giorni feriali, 12 mesi, ABN), 103 (14 giorni), 104, 109, 115A, 115E (super pagato dal Commissioner of Taxation).

**Non lette e non aggirate.** `fw_fwc` (fwc.gov.au, 403: il national minimum wage order non è stato letto), `fw_fwo` (www.fairwork.gov.au chiude la connessione), `plp_sa` (servicesaustralia.gov.au) e `plp_dss` (dss.gov.au): chiudono la connessione
secondo il mandato del 14/12; queste ultime due hanno `non_richiesta: true`, cioè `raccolta/fonti.py` **non manda nemmeno la richiesta**. Provati il 14/12 e tenuti fuori: la ricerca per titolo su legislation.gov.au
(«national minimum wage order», «minimum wage», «wage review»: 0 titoli, l'ordine non è nel Federal Register of Legislation); `business.gov.au/news` (403, non usata: la notizia è stata trovata dalla sitemap, 200).
Un primo tentativo con guides.dss.gov.au, dewr.gov.au e awards.fairwork.gov.au nella stessa chiamata è stato rifiutato dai permessi dell'ambiente e non è stato ripetuto.

**Che cosa NON c'è e perché.** Nessun minimo speciale (junior, apprendisti, tirocinanti, disabilità) e nessun casual loading dell'order: stanno nell'order, non letto; la pagina dice solo che esistono (sezione 294) e rimanda a
`/casual-loading/` per il 25 % dei sei award. Nessun limite di reddito corrente del Parental Leave Pay: la legge dà le cifre di partenza e l'indicizzazione al 1° luglio; le cifre correnti stanno su Services Australia, non letta.
Nessun importo giornaliero «pubblicato»: $200.94 è 7,6 × $26.44 = $200.944 calcolato da noi (blocco `data-nostro`), la legge letta non dà la regola di arrotondamento. **La percentuale dell'aumento (4.75 %) scritta nella notizia non è stampata**
(verifica 6f la vieta): è dentro la frase controllata ma non serve alla pagina e non è stata confrontata con la cifra dell'anno prima, che non abbiamo letto. Le sezioni del Fair Work Act sull'unpaid parental leave e le PPL rules non sono state lette: nessuna cifra.

**File.** `raccolta/paga.py` (nuovo: scarica le 4 fonti, salva i grezzi in `raccolta/grezzi/paga/`, estrae ogni cifra con la sua frase, si ferma se la cifra oraria con la data non si legge o se le pagine non sono coerenti; scrive `dati/paga.json`);
`paga.py` (nuovo: calcoli Python, copie JS, testi delle due pagine); `dati/paga.json`, `dati/volumi-2026-12-14.json` (nuovi); `raccolta/fonti.py` (6 fonti nuove, campo `non_richiesta`); `dati/fonti.json`; `dati/faq.json` (10 domande nuove, 143 in tutto);
`genera.py` (pagine, menu del telefono, piè di pagina, griglia delle guide, RICERCHE_PAGINA, riga nella home e in how-we-check, MODIFICATE_IL); `lavoro.py` (una frase con il collegamento a `/minimum-wage/` nella pagina casual loading);
`verifica.py` (6f, casi del browser, struttura). Ordine per rifare: `python3 paytax/raccolta/paga.py`, poi `python3 paytax/raccolta/fonti.py mw_bga_pay mw_bga_news mw_act plp_act plp_sa plp_dss`, poi `genera.py` e `verifica.py --browser`.

**Calcolatori.** `/minimum-wage/`: paga oraria (a centesimi) + eventuale loading, × ore = settimana, × 52 = anno. Con $26.44, 38 ore e loading 0 la settimana è la cifra pubblicata $1,004.90 e non 38 × $26.44 = $1,004.72
(18 centesimi in meno): la pagina lo spiega e dice di pagare almeno la cifra pubblicata. `/parental-leave-pay/`: settimane di cinque giorni (130 giorni della legge / 26 settimane di business.gov.au) → giorni, non oltre 130;
giorni × 7,6 × paga oraria, arrotondato una volta; contributo super = importo × 12 % (`super_rate_now`), senza la componente di interesse. Default: 26 settimane → 130 giorni → $26,122.72, super $3,134.73.

**Aggiornamento ogni 1° luglio.** Rilanciare `raccolta/paga.py`: se business.gov.au pubblica la notizia dell'anno nuovo con un altro indirizzo, cambiare l'url di `mw_bga_news` e la data attesa (`2026-07-01`) nello script e in verifica 6f.
Rileggere l'elenco delle versioni del Paid Parental Leave Act (una compilazione nuova cambia l'indirizzo di `plp_act`).

**Limiti noti.** (1) La cifra viene dal sito del governo per le imprese, non dall'order: se le due cose divergono vale l'order. (2) «Settimana» del Parental Leave Pay = 5 giorni pagabili: è una convenzione dedotta da 130 giorni e 26 settimane, non una frase della legge.
(3) L'arrotondamento dell'importo giornaliero non è nella legge letta. (4) Serve una revisione indipendente prima di pubblicare.

**Dopo la revisione indipendente (14/12, voto 8,5, nessun punto bloccante, 10 minori corretti).** (0) Fonte di conferma `mw_award_c13`: Manufacturing Award [MA000010] sul sito degli award (200), testo consolidato «up to and including 1 July 2026»,
riga «C13 / V2 1004.90 26.44»; `raccolta/paga.py` salva il file grezzo e si ferma se le due cifre o la data non coincidono; la pagina dice che è un riscontro delle cifre e **non** che l'order sia legato a quella classificazione. Il 4.75 % resta non stampato.
(1)-(2) Tolta la frase «is safe at the published weekly amount»; aggiunto $1,004.90 ÷ 38 = $26.4447 (conto nostro). (3) Arrotondamento del Parental Leave Pay: 5 × $200.94 = $1,004.70, 130 × $200.94 = $26,122.20 contro $26,122.72 senza arrotondare il giorno (52 centesimi);
la nota del calcolatore dice «up to about 50 cents over 130 days». (4) «rounded to the nearest whole day»; il JS limita le settimane a 26 come il campo. (5) Riga nel calcolatore del minimum wage: le altre ore sono paga oraria × ore.
(6) e (9) Tabella: la frase «first full pay period starting on or after 1 July 2026» sta nella colonna della cifra; «Next order comes into operation». (7) «subject to exceptions in the Act (section 31AB)». (8) Super: solo per le nascite dal 1° luglio 2026, la compilazione letta non stampa la data di inizio.

