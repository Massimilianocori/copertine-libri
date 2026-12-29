"""Controlli prima di pubblicare Visa Income Checker.

Uso (dalla radice del repository, dopo python3 visaincome/genera.py):
    python3 visaincome/verifica.py

1. Esempi calcolati a mano (TEST.md): il motore Python deve dare esattamente il risultato atteso
   (cambi fissi BCE del 9 ottobre 2026, così il test non cambia ogni giorno).
2. Il motore JS (lo stesso testo che va nelle pagine) deve dare gli stessi importi, conversioni ed esiti del Python,
   sugli esempi e su 3.000 casi casuali, anche con valori fuori scala (serve node).
3. Nessun link interno rotto in sito/.
4. Ogni pagina di programma mostra la fonte ufficiale (URL) e la data del controllo sotto la cifra.
5. Nessun nome di modelli o servizi di intelligenza artificiale nei file del sito.
6. Le correzioni della revisione indipendente del 10/10/2026 sono presenti nelle pagine.
7. Sezione "Visa refusal rates": ogni tabella e ogni cifra principale hanno sotto la fonte ufficiale (URL) e la data;
   le percentuali principali ricalcolate qui da dati/rifiuti.json coincidono con le pagine; avviso, dicitura di affiliazione,
   niente EKTA/Travelpayouts; i link esterni della sezione rispondono (HTTP 200 o 206; si salta con --offline).
8. Sezione "Easiest Schengen visa" e visti UK di studio e lavoro.
9. Dal 5/12/2026 nessun blocco "Other useful tools" e nessun link agli altri siti della rete nel piè di pagina: i link di
   genera.ALTRI_SITI stanno solo in una frase della pagina About, rel="noopener" e senza nofollow o sponsored.
10. File chiave IndexNow.
11. Australia, Nuova Zelanda e Canada (26/10/2026): pagine di riepilogo in sitemap con licenza, fonte, avviso e JSON-LD Dataset;
    righe della tabella australiana = nazionalità con almeno 500 decisioni; cifre di India, Pakistan, Nigeria e Filippine ricalcolate
    da dati/rifiuti_altri.json; le pagine Schengen di Australia e Canada rimandano alle pagine delle destinazioni.
12. "Who moved where" (28/10/2026): pagine nazionalità × Paese = quelle con almeno 500 nel 2025 ricalcolate qui da dati/trasferimenti.json,
    tutte in sitemap e nessuna in più; titoli entro 70 caratteri con l'anno; numero principale, serie per anno e tabella per Paese
    uguali ai dati; fonte con data sotto ogni tabella; riquadro "what this number is"; JSON-LD; nessun link interno rotto nella sezione.
13. Sitemap: ogni URL ha un lastmod vero (data valida, non nel futuro, uguale al registro dati/lastmod.json), nessun URL doppio.
15. Visti Schengen a ingressi multipli (30/10/2026): pagina /visa-refusal-rates/multiple-entry-schengen-visa/ in sitemap, titolo entro 70
    caratteri con l'anno, prima frase con numero, fonte e data; tabelle per Stato e per Paese e riquadro di ogni pagina per Paese
    ricalcolati da dati/rifiuti.json (visti uniformi rilasciati e MEV), soglia 500 visti; link dall'indice e dalle pagine per Paese.
16. Test di inglese per i visti UK (SELT, 30/10/2026): ricalcolo da dati/selt.json (impronta, centri per città e per Paese, totali), pagine attese
    = indice + luoghi con domanda (tutte in sitemap, nessuna in più), titoli entro 70 caratteri, prima frase con numero, fonte e data,
    data del B2 solo con la fonte HC 1691 letta, nessun prezzo, link di affiliazione solo italki (ammesso, sponsored noopener, trasparenza).
17. Irlanda, PPS assegnati per nazionalità (30/10/2026): ricalcolo da dati/ppsn.json (impronta, pagine attese, numeri del primo paragrafo,
    tabelle mese per mese e anno per anno, confronto con gli stessi mesi, riquadro "what this number is", link dall'hub e colonna dell'indice);
    10 valori a caso ricontrollati sui CSV ufficiali con un lettore proprio.
18. Thailand DTV visa (30/10/2026): ricalcolo da dati/dtv.json (impronta, pagine attese = indice + sedi con domanda e dati, titoli ≤ 70,
    prima frase con data, righe della tabella = sedi lette con costo, regola e link ufficiale, frammenti citati, avviso, nessuna promessa,
    SafetyWing solo dopo le informazioni ufficiali e con la frase che l'assicurazione non è richiesta, link dal resto del sito);
    online, 10 frammenti a caso ricontrollati sulle pagine ufficiali riscaricate.
19. US OPT e STEM OPT (30/10/2026): ricalcolo da dati/opt.json (impronta), pagine attese (indice + 5) tutte in sitemap e nessuna in più,
    titoli ≤ 70, prima frase con fonte e data di lettura, cifre ufficiali presenti (tariffe I-765, premium processing, 90/60/30 giorni,
    90/150 giorni di disoccupazione), la proposta da 70.000 $ sempre come proposta, la regola dei 30 giorni come annullata dal tribunale (16/11/2026; fino al 25/11/2026: rinviata), link alle fonti,
    calcolatori presenti con le costanti dei dati, motore JS dei calcolatori uguale a un calcolo Python indipendente (casi fissi + 400 a caso),
    nessun link sponsorizzato; online: documenti del Federal Register e pagina I-765 di USCIS riletti (tipo, date, frammenti).
20. UK Graduate visa (30/10/2026): ricalcolo da dati/graduate.json (impronta), pagine attese (indice + 3), titoli ≤ 70, prima frase con fonte
    e data, durate (2 anni fino al 31/12/2026, 18 mesi dal 1/1/2027, 3 anni PhD), tariffa e IHS, tabelle dei costi ricalcolate, calcolatore,
    stesso confronto JS/Python, OGL; online: guida GOV.UK e Appendix Graduate rilette e frammenti ricontrollati.
21. Mexico residency (31/10/2026): ricalcolo da dati/mexico.json (impronta), pagine attese (indice + reddito + costi + una per consolato) tutte in
    sitemap e nessuna in più, titoli ≤ 70, prima frase con fonte e data di lettura, costi 2026 (Anexo 4 = LFD), calcolo UMA (giorni × UMA),
    tabella dei consolati e pagine per consolato con le cifre e i frammenti ufficiali, data della pagina del consolato, consolati esclusi,
    SafetyWing solo dopo le informazioni ufficiali e con la frase che non è un requisito, nessuna promessa, link dal resto del sito,
    costanti del calcolatore = dati e motore JS = calcolo Python indipendente (casi fissi + 400 a caso); online: 10 frammenti a caso
    riletti su LFD, Anexo 4, INEGI e Lineamientos (le pagine dei consolati non si rileggono qui: il sito SRE ha una verifica anti-bot).
22. Study in Italy (31/10/2026): ricalcolo da dati/studio_italia.json (impronta), pagine attese (indice + 5 pagine tematiche + una per ente DSU)
    tutte in sitemap e nessuna in più, titoli ≤ 70, prima frase con fonte e data di lettura, cifre nazionali (mezzi per il visto, borse minime,
    limiti ISEE/ISPE, costi del permesso ricalcolati, SSN), tabella degli enti e pagine per ente con limiti, importi, scadenze e frammenti dei
    bandi, elenco dei Paesi particolarmente poveri completo, tabella delle valute ricalcolata, esempio ISEE ricalcolato, enti non letti elencati,
    tutte le fonti citate, SafetyWing solo nella pagina dell'assicurazione e dopo le informazioni ufficiali, link dal resto del sito, costanti
    del calcolatore = dati e motore JS = calcolo Python indipendente (casi fissi + 400 a caso); online: 12 frammenti a caso riletti sulle fonti.
23. Italy 7% flat tax for foreign pensioners (31/10/2026): ricalcolo da dati/flat7.json (impronta), pagine attese (indice + regions) in sitemap
    e nessuna in più, titoli ≤ 70, prima frase con la fonte (Normattiva) prima della data di lettura, avviso fiscale e frase "decide l'Agenzia",
    nessuna promessa né elenco di Comuni consigliati, nessun link sponsorizzato, regole (30.000, 20.000 fino al 6/4/2026, 7%, 5 e 10 anni,
    1° gennaio dell'anno prima, art. 247 dal 1/1/2027), tabella delle regioni e Comuni vicini alla soglia ricalcolati da un calcolo indipendente,
    elenchi del sisma (Lazio, Marche, Umbria) con le cifre ISTAT, towns.json dello strumento = dati, motore JS dello strumento (preso dalla pagina)
    = Python su tutti i Comuni per i due anni e ricerca per nome esatto di ogni Comune, tutte le fonti citate, link dal resto del sito;
    online: 8 frammenti a caso riletti su Normattiva e Agenzia delle Entrate.
24. Schengen visa from the UK / from Dubai (31/10/2026): ricalcolo indipendente da dati/rifiuti.json (file della Commissione), dati/cambi.json
    e dati/schengen_residenti.json (impronta): pagine attese (2 hub + Stati con almeno 1.000 domande nel Paese) in sitemap e nessuna in più,
    titoli ≤ 70, prima frase con cifra ricalcolata, fonte (Commissione) e data; tabella dell'hub = tutti gli Stati del file nel Paese
    (tasso, anno prima, domande, non rilasciati, quota MEV) nell'ordine giusto; in ogni pagina di Stato cifre della prima frase, riquadro e righe
    dei consolati = ricalcolo; tassa e copertura in sterline (BCE) e dirham (BCE EUR/USD × 3,6725) ricalcolate; importi di riferimento dello
    Stato convertiti; fornitori dei servizi visti solo dove letti; riquadro AXA spento (e acceso con un URL di prova: rel sponsored e dicitura);
    link da home, piè di pagina, pagine dei rifiuti (Regno Unito, Emirati, easiest, Stati Schengen) e panoramica; titoli delle pagine dei rifiuti
    di Regno Unito ed Emirati con "Schengen visa from".
25. Esperimento "pagine più facili da citare" (31/10/2026, dati/esperimento_citazioni.json): coppie e gruppi ricalcolati dal seme e dalla
    linea di base salvata (stesso risultato), coppie = pagine Paese meno le escluse, una trattata per coppia; ogni pagina trattata ha la data
    "Updated on" sotto il titolo uguale al lastmod del registro, dateModified uguale nel JSON-LD (WebPage e Dataset), niente datePublished
    (non c'era), riquadro "Key figures" prima del riepilogo con numeri = ricalcolo indipendente da dati/rifiuti.json, fonte con link e data,
    licenza e link al CSV; data.csv valido (intestazione, campi, numeri interi, tassi) e uguale al ricalcolo, riga del totale = riquadro;
    pagine di controllo senza nessun elemento del trattamento, senza data.csv e con l'impronta del contenuto uguale a quella salvata prima.
    Dal 5/12/2026 l'esperimento è CHIUSO (chiuso_il, chiusura): gli stessi controlli delle trattate valgono per tutte le 72 pagine (le ex
    controllo hanno il formato con lo stesso codice), i conti della chiusura (totali, differenza, rapporto, coppie vinte/pari/perse) si
    rifanno dalle visite per pagina salvate, e la chiusura deve essere scritta in studio-business/intelaiatura/esperimento-citazioni-2026-10-31.md.
26. Australian citizenship ceremony wait times (31/10/2026, dati/cerimonie.json): righe del JSON = risposta grezza di Home Affairs (lista
    citizenshipCeremony); pagine attese (indice, council con 3+ suggerimenti, tempi) in sitemap con titoli ≤ 70; prima frase con cifra, fonte e
    data; tabelle e quote ponderate ricalcolate; storico, percentili, avviso, licenza CC BY 3.0 AU, link.
27. Sezioni in spagnolo (/es/) e portoghese (/pt/) "¿Cuánto dinero necesito para entrar a Europa?" (31/10/2026, dati/entrar_europa.json e
    dati/schengen_residenti.json): 11 + 11 pagine attese in sitemap, lang, canonical, titoli ≤ 70, FAQPage, "la policía de fronteras decide",
    prima frase con fonte e data; hreflang es/pt reciproci e selettore di lingua; importi = JSON (formattazione indipendente), esempi = calcolo
    indipendente, dati del calcolatore = JSON, motore JS = Python; citazioni = frammenti ufficiali; visti = allegati del Reg. 2018/1806; ETIAS
    senza date inventate; SafetyWing solo sull'assicurazione e onesto; link da home e How it works; piè di pagina comune invariato.
    Il controllo 9 accetta dal 31/10/2026 il titolo tradotto del blocco "Other useful tools" nelle pagine es/pt (stessi link).
28. Visti di lunga durata per nazionalità in spagnolo (/es/visados/) e portoghese (/pt/vistos/) (4/11/2026, dati/visados.json): impronta del JSON,
    fonti lette (HTTP 200) e PDF-immagine di San Paolo con lo SHA-256 atteso; pagine attese (2 indici + visto × nazionalità) in sitemap e nessuna in
    più, lang, canonical, titoli ≤ 70, FAQPage, BreadcrumbList, "el consulado decide"/"o consulado decide"; hreflang: indici es/pt reciproci,
    pagine di dettaglio autoreferenziali, ogni alternato esiste e rimanda indietro; ogni importo della prima frase e delle tabelle = ricalcolo
    indipendente (IPREM, SMI, RMMG di programmi.json, percentuali e tasse dei frammenti, cambi EUR/USD BCE × valuta/USD della fonte del Paese);
    ogni tassa = numero scritto nel frammento ufficiale; data del listino in pagina; ogni <q> = frammento ufficiale; link esterni solo verso
    le fonti del JSON; nessun link sponsorizzato; FAQ da ricerche vere dell'autocompletamento; link da home, How it works, menu es/pt;
    piè di pagina comune invariato. Online: 8 frammenti a caso riletti sulle fonti. Dall'11/11/2026, se una fonte risponde non-200 o con una
    pagina di blocco o anti-robot (es. il "Voight-Kampff Browser Test" di exteriores.gob.es) il frammento non si ricontrolla: AVVISO con la data
    dell'ultima lettura buona (elencato in fondo, non è un errore); resta un errore solo HTTP 200 con la fonte vera e il frammento assente.
29. Infermieri formati all'estero (/nurses-abroad/) e UK Ancestry visa (/uk-ancestry-visa/) (5/11/2026, dati/infermieri.json e dati/ancestry.json):
    impronte dei JSON, fonti lette (HTTP 200), file del Home Office = quello di dati/rifiuti.json; valori del JSON = file grezzi NMC e JQ06 riletti
    con un lettore proprio; pagine attese (indice, 12 Paesi ricalcolati con la soglia di 1.000 sul registro, UK, Irlanda, lista rossa, costi, Ancestry)
    in sitemap e nessuna in più, titoli ≤ 70, canonical, FAQPage, BreadcrumbList, avviso, nessun riquadro di affiliazione; prima frase con numero,
    fonte e data; tabelle (registro, nuovi iscritti, Irlanda, Health and Care Worker, 20 Paesi UK, Paesi irlandesi, rossi e ambra, costi NMC,
    conversioni BCE, Ancestry per nazionalità e per anno) = ricalcolo indipendente; grado del codice e lista OMS 2023 (55 Paesi, Kenya assente);
    lista OMS 2026 dichiarata non pubblicata e nessuna cifra della lista provvisoria; nessun "£1,170"; ogni citazione = frammento ufficiale; ogni
    domanda della FAQ legata a un suggerimento salvato dell'autocompletamento; link da home, How it works e /visa-refusal-rates/uk/; piè di pagina invariato.
30. Liste delle università per i visti dei laureati (/top-university-visas/, 5/11/2026, dati/top_university.json): impronta del JSON, fonti lette
    (HTTP 200, SHA-256, data); righe delle liste HPI 2021-2026 = tabelle GOV.UK rilette con un lettore proprio, righe TTPS = PDF riletto con
    pdftotext -raw (stesso numero, stesso ordine, asterischi delle nuove), nomi giapponesi J-Find presenti nel PDF; frammenti trovati nei file grezzi;
    valori numerici scritti nei frammenti; università = righe delle liste; pagine attese (indice, 6 HPI, TTPS, J-Find, 39 università: anni HPI misti e britanniche, una
    per Paese + India e Nigeria) in sitemap e nessuna in più, titoli ≤ 70 con l'anno, canonical, FAQPage, BreadcrumbList, avviso, nessuna
    promessa né affiliazione; prima frase con risposta, fonte e data; tabelle ricalcolate (liste per università, righe delle liste, entrate e uscite
    HPI, conteggi per Paese, confronto dei visti); citazioni = frammenti; FAQ da ricerche salvate; link da home e How it works; piè di pagina e
    pagine di controllo dell'esperimento senza la sezione.
31. H-1B wage level and weighted lottery odds (/h1b-wage-level/, 7/11/2026, dati/h1b.json e dati/h1b_salari.json): impronte, fonti (HTTP 200,
    SHA-256, data), documenti del Federal Register attesi (tipo, citazione, data, PDF letto); stime DHS ricalcolate da 94.900 selezioni e dai conteggi;
    estratto dei salari = ALC_Export.csv dello zip ufficiale riletto (se lo zip in _grezzi ha la stessa impronta), aree e contee = Geography.csv, valori
    nazionali = file BLS; occupazioni con pagina e coppie occupazione × area ricalcolate con la regola dichiarata; pagine attese in sitemap e nessuna in
    più, titoli ≤ 70 con l'anno, canonical, FAQPage, BreadcrumbList, avviso con il rimando all'avvocato, nessuna affiliazione né promessa; prima frase con
    la risposta e la data; tabelle dei livelli, delle altre aree e delle 60 aree ricalcolate; confronto con la media nazionale; stato delle regole
    (proposte mai in vigore); citazioni = frammenti; FAQ da ricerche salvate e JSON-LD = testo; calcolatore: file di dati, motore JS = Python e = tabelle
    statiche su un campione di 40 pagine + 400 casi a caso, probabilità JS = stime DHS; link da home, How it works e /us-opt/; piè di pagina invariato.
32. Health insurance for visas (/visa-health-insurance/) e Schengen visa insurance (/schengen-visa-insurance/), 7/11/2026, dati/assicurazione.json:
    impronta, fonti (HTTP 200, SHA-256, data), valori = numeri dei frammenti (30.000 euro), pagine per visto solo dove la ricerca salvata ha
    suggerimenti, titoli ≤ 70 con l'anno, sitemap, canonical, FAQPage, BreadcrumbList, avviso, citazioni = frammenti ufficiali, riga "Health
    insurance" nelle pagine dei programmi, link dall'indice dei rifiuti; HelloSafe: con l'interruttore spento nessun hellosafe.com nel sito, acceso
    link con ref=wzxn7mck, utm_campaign vic-, rel="sponsored noopener", riga di trasparenza, nessuna promessa sul visto, countryResidence e intent solo
    sulla pagina Schengen, solo nelle pagine previste; mai HelloSafe e SafetyWing nella stessa pagina; nessun HelloSafe né link alla sezione nelle
    pagine dell'esperimento /visa-refusal-rates/<paese>/; online: 6 frammenti a caso riletti.
33. Pagine aggiunte l'11/11/2026 (rifiniture della revisione): 7 cerimonie per Stato, 35 council con 2 suggerimenti (CER_NUOVI_11_11),
    4 test di inglese per livello, hub e coppie delle 10 nazionalità nuove di Who moved where (NAZ_TR_11_11): 210 pagine in sitemap, titolo
    ≤ 65 e meta description ≤ 160 caratteri, nessun taglio (niente "…", descrizione chiusa dal punto), tutti diversi.
34. Pagine fuori indice (12/11/2026, richiesta AdSense; regola in genera.py, visite in dati/noindex.json): elenco ricalcolato qui dai dati
    (visite misurate, prime 3 destinazioni per nazionalità, occupazioni H-1B delle ricerche salvate, India e Nigeria, Stati nominati nei
    suggerimenti generali) e uguale a quello di genera.py; ogni pagina fuori indice ha "noindex, follow", nessun canonical, nessuno script
    AdSense (c'è il segno di monetizzazione.py), non è in sitemap ed è linkata da almeno una pagina in indice; ogni altra pagina (tranne la
    404) è in sitemap con il suo canonical e senza noindex; AdSense manca solo sotto le 200 parole proprie (110 fino al 6/12/2026) (26/11/2026: gruppi di 5 parole che non stanno in 3 o più pagine) e su privacy.html e contact/;
    la misura è rifatta da cancello_indipendente() con codice proprio (non con le funzioni di genera.py): errore se lo script sta su una
    pagina sotto le 200 parole uniche, se una pagina in indice sotto la soglia ha un link di affiliazione o sponsorizzato, se lo script
    sta su privacy o contact, se la home è senza script; il blocco «Most used pages» della home non linka pagine sotto il cancello (42); nessuna pagina dell'esperimento A/B,
    nessun indice, hub o pagina con visite è fuori indice; About dice chi gestisce il sito e come si paga, Contact spiega cosa scrivere.
    Dal 5/12/2026: nessuna pagina fuori indice resta online (una pagina «in scala» che la regola terrebbe fuori o è tolta dal sito, o è
    tra le rientrate di dati/rimozione.json: in indice, senza pubblicità); le parole dentro <blockquote> e <q> non contano tra le proprie;
    niente script nemmeno con somiglianza ≥ 0,6 (gruppi di 5 parole, indice di Jaccard) con un'altra pagina in indice della sezione.
35. Riquadro AnchorLess «Get your codice fiscale from abroad» (12/11/2026, interruttore _anchorless in dati/affiliati.json): pagine
    ricalcolate (programma e pagina Paese dell'Italia, Study in Italy, flat tax del 7%, nessuna fuori indice) = genera.pagine_al();
    riquadro solo lì, una volta, link = dati (anchorless.io, ?via=massimiliano), rel="sponsored noopener", etichetta Affiliate, riga di
    trasparenza, vie ufficiali con il link all'Agenzia delle Entrate e la data, codice MASSIMILIANO come «5% off», niente prezzi né promesse,
    privacy coerente; con l'interruttore spento nessuna traccia; online: frammenti dell'Agenzia e di AnchorLess riletti.
36. Riquadro Wise «Moving money for your visa?» (13/11/2026, interruttore _wise in dati/affiliati.json, Partnerize): pagine ricalcolate
    (17 calcolatori, tabella dei nomadi, DTV indice + proof of funds + requirements, Mexico residency tranne fees, Who moved where in indice,
    Study in Italy student-visa-funds) = genera.in_wise(); riquadro solo lì, una volta, link = dati (wise.prf.hn/click/camref:…),
    rel="sponsored nofollow noopener", Affiliate, riga di trasparenza, rimando a Wise per commissioni e cambi, nessuna cifra né promessa,
    mai in pagine fuori indice, A/B o es/pt; privacy coerente; con l'interruttore spento nessuna traccia; online: 302 verso wise.com.
37. Grow by Mediavine (13/11/2026, interruttore GROW_ATTIVO in genera.py; requisito di Journey by Mediavine): genera.GROW_TAG = tag
    ufficiale copiato qui (TAG_GROW), ID del sito = GROW_ID_ATTESO (base64 di "Site:<uuid>"); in OGNI pagina HTML di sito/ (in indice e
    noindex, en/es/pt, 404) il tag compare una volta sola, dentro <head>, con l'ID giusto; nessun altro riferimento a grow.me fuori dal tag;
    la privacy nomina Grow by Mediavine, la funzione di salvataggio e linka l'informativa di Mediavine; con l'interruttore spento nessuna
    traccia; online: main.js risponde e la configurazione pubblica del sito si chiama "Visa Income Checker" con visaincomechecker.com.
39. Riquadro Genki «What one insurer says about this visa» (16/11/2026, interruttore _genki in dati/affiliati.json): link di prodotto =
    https://genki.world/products/<traveler|native>?with=<codice>, genki.world tra i domini ammessi; riquadro SOLO nelle pagine di
    _genki.pagine, che devono stare nell'elenco chiuso PAGINE_GK_AMMESSE (Portogallo D8, Italia nomadi, Croazia, Ungheria): mai Spagna,
    Germania (comprese le pagine /germany-health-insurance/), Schengen, Thailandia LTR, Portogallo D7, pagine A/B, es/pt o fuori indice;
    una volta per pagina, dopo la regola ufficiale; dentro il riquadro: prima le parole ufficiali (citazioni = frammenti di
    dati/assicurazione.json, con la fonte), poi la frase di Genki (ogni <q class="cit-gk"> = lettura salvata), l'avvertenza di Genki,
    «check with the consulate», etichetta Affiliate, riga di trasparenza; link solo ai prodotti dei dati e alla guida citata, tutti
    rel="sponsored nofollow noopener" e target _blank; nessun prezzo, compenso o promessa, nessun widget o script di Genki; mai insieme a
    un altro riquadro assicurativo; fuori dai riquadri il nome compare solo nella colonna «What one insurer says» dell'indice (pezzi
    delle letture, nessun link a Genki) e nella privacy; con l'interruttore spento nessuna traccia; online: letture rilette sulla guida
    di Genki e link di prodotto che rispondono.
42. Recupero dopo il cambio di dominio (25/11/2026, studio-business/STRATEGIA-RECUPERO.md azioni 3 e 5): sitemap.xml è un indice
    (sitemapindex) di file sitemap-*.xml che esistono, XML valido, ogni URL in un solo file, lastmod di ogni file = data più recente
    dei suoi URL; l'insieme degli URL = pagine in indice (controllo 34); sitemap-vecchi-indirizzi.xml esiste, non è nell'indice né in
    robots.txt, contiene solo indirizzi del vecchio host presi da dati/vecchi_indirizzi.json la cui pagina esiste, senza doppioni;
    blocco «Most used» in home (12 link, 24 fino al 5/12/2026) e negli indici di sezione attesi (5–8 link), una volta sola, mai altrove; ogni link porta a
    una pagina in sitemap, il testo è l'H1 della pagina di arrivo (o la sua prima parte) e l'ordine è quello delle visite di
    dati/piu_usate.json; la home non ha link a pagine noindex; l'impronta del lastmod non cambia togliendo il blocco.
43. (27/11/2026) Riga «More about <Paese>» e date del lastmod: ognuna delle pagine Paese dei rifiuti ha un solo blocco
    <!--stessa-naz-->…<!--/stessa-naz--> (vuoto o con 1–3 link), solo verso pagine in sitemap di moved-to/, uk-english-test/ o
    nurses-abroad/, mai verso una pagina già linkata fuori dal blocco, e l'impronta non cambia togliendolo; nessun blocco altrove.
    L'impronta non cambia se si cambiano le date di lettura/scaricamento («downloaded on …», «read on …», «leído el …»).
    Con git: ogni URL il cui lastmod è diverso da quello del commit HEAD deve avere una pagina diversa da quella di HEAD anche dopo
    aver tolto (con codice proprio) date di lettura/scaricamento, data «Updated on» dell'esperimento e blocchi di link.
44. (5/12/2026) Rimozione delle pagine fuori indice (studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md, V1-V4 e V6; elenco congelato
    dati/rimozione.json scritto da raccolta/rimozione.py). Sostituisce lo sfoltimento del 4/12 (pagine noindex ancora online, tetti del
    30 % e del 60 %, eccezioni): quelle pagine non esistono più. Rifatto con codice proprio: nessun file per un indirizzo tolto; nessun
    link interno e nessun indirizzo scritto (JSON-LD, sitemap, CSV, mappe dei calcolatori) verso un indirizzo tolto; ogni indirizzo tolto
    ha un 301 in sito/_redirects (due righe: vecchio host netlify.app in un salto, e dominio) verso una pagina che esiste ed è in indice,
    con l'ancora presente, oppure nessuna regola (404: Netlify non ha il 410 nelle regole di rinvio), e la scelta è rifatta qui (301 se
    1+ visite dal 17/10, o vecchio indirizzo noto, o in indice fino al 4/12, o pagina unita a un indice); sitemap = pagine in indice =
    tutte le pagine tranne la 404; sitemap dei vecchi indirizzi solo con pagine che esistono; nessuno script AdSense sotto 200 parole
    proprie fuori dalle citazioni, o con somiglianza ≥ 0,6 con un'altra pagina della sezione, o sulle pagine rientrate in indice;
    esperimento delle citazioni chiuso, con il formato sulle 72 pagine.
    I controlli delle sezioni tolgono le pagine dell'elenco dalle pagine attese (TOLTE_V, tolta()) e non chiedono i link verso di loro.
45. (5/12/2026) Formato «facile da citare» fuori dall'esperimento (studio-business/PIANO-CHATGPT-2026-11-29.md, sez. 3.2, azioni V2 e V3;
    genera.py, blocco "Formato esteso"). Elenco delle pagine rifatto qui. V2 (pagine «easiest Schengen visa», 4 hub, i 2 Paesi esclusi
    dall'esperimento, indice dei rifiuti e visti a ingressi multipli): riga «Updated on» subito sotto l'H1 con la data del registro
    lastmod, un nodo WebPage con lo stesso dateModified, nessun datePublished, riquadro «Key figures» in cima con 3-5 frasi complete
    con l'anno, fonte con link e data di scaricamento, e NESSUNA cifra che la pagina non mostri già altrove; Paesi esclusi e classifiche
    ricalcolati da dati/rifiuti.json. V3: /uk-english-test/ riga e dateModified = lastmod, senza riquadro; cerimonie: riga con la data di
    pubblicazione della lista di Home Affairs, uguale al dateModified che avevano già. Mai sulle pagine fuori indice di questi gruppi.
    Esperimento: finché è aperto, le 36 pagine di controllo non hanno nessun elemento del formato e sono uguali byte per byte
    all'impronta salvata, e le 36 trattate (index.html e data.csv) a impronte_trattate di dati/esperimento_citazioni.json. Dal 5/12/2026
    l'esperimento è chiuso (chiuso_il): il formato è su tutte le 72 pagine (controllo 25) e le impronte non si confrontano più.
Il controllo 16 comprende dall'11/11/2026, sulle 4 pagine per livello: voto minimo = elenco ufficiale con i separatori uniformi e ripetuto
sotto il nome del test (visibile solo sotto i 480 px, dove la colonna si nasconde), avviso con "aged 65 or over", tutti i fornitori dei test
del livello in "How to book", frase del livello nel riquadro italki, Appendix FM E-ILRP.1.6 e Appendix KoLL 2.2(c)(ii) per il partner
(frasi lette da raccolta/selt.py) e le citazioni della FAQ del B2 uguali alle frasi lette.
Il controllo 8 comprende dal 28/10/2026 anche i visti UK di famiglia e del partner (coniuge).
Monetizzazione (30/10/2026, controllo comune di studio-business/strumenti/monetizzazione.py): i link di affiliazione sono
ammessi solo verso i domini di monetizzazione.json, con rel="sponsored noopener" e la riga di trasparenza nella pagina;
domini bloccati e link sponsorizzati verso altri domini sono errori; script AdSense, ads.txt e sezione privacy ci sono
solo se AdSense è acceso per questo sito in monetizzazione.json.
Esce con codice 1 se qualcosa non va.
46. (5/12/2026) Affiliazioni solo dove il prodotto serve la pagina (studio AdSense, azione V5 e criterio 5 della sez. 8): nessun riquadro
    fuori tema (SafetyWing su rifiuti, DTV e Messico; Wise su «Who moved where»; italki sugli elenchi dei centri) o su una pagina con meno
    di 200 parole proprie; link rel="sponsored" solo nei riquadri aff-r; pagine con affiliazioni entro il 30 % delle pagine in indice.
47. (13/12/2026) Cifre 2027. 'prossimo' in un indice di dati/programmi.json (valore ufficiale già pubblicato, in vigore da 'dal'): il motore
    usa il valore di oggi fino al giorno prima e quello nuovo da 'dal' (per data di generazione); la pagina del programma mostra la tabella
    «Until … / From …» con le due colonne ricalcolate qui in modo indipendente (valore × fattore, × mensilità, / 12), la fonte con la
    data di lettura e i frammenti del decreto coerenti con il valore (1 286, 18 004 = 1.286 × 14, 1/1/2027); titolo con l'anno giusto.
    'proposta' (indice o programma): la cifra compare solo nel riquadro «not yet official», con fonte e data, mai nella cifra principale,
    nel titolo, nella descrizione o nei dati del calcolatore. Gli esempi a mano del 2026 (controlli 1 e 2) si calcolano sempre con gli
    indici di prima del cambio; quelli del 2027 (ESEMPI_DOPO) con quelli di dopo, da subito.
48. (15/12/2026) Pagine sottili fuori indice. Regola fissa di genera.py (MIN_PROPRIE_INDICE): una pagina che starebbe in indice con meno di
    300 parole proprie dentro <main> (gruppi di 5 parole presenti in almeno 3 pagine della sitemap non contano) resta online e linkata,
    ma con «noindex, follow», senza canonical, fuori dalla sitemap (anche da quella dei vecchi indirizzi), senza script AdSense e senza
    riquadri di affiliazione. Unica eccezione alla regola del controllo 44 («nessuna pagina noindex online oltre alla 404»). Errori: una
    pagina in sitemap sotto le 300 parole proprie (misura rifatta qui); una pagina noindex con AdSense; elenco diverso da
    dati/sottili.json; una pagina obbligatoria (home, About, contatti, privacy, How it works) fuori indice; una pagina sottile non
    linkata dal suo indice o linkata dalla home.
49. (20/12/2026) Pagine quasi doppie. Per ogni pagina in sitemap di cerimonie, moved-to e nurses-abroad: somiglianza massima con ogni
    altra pagina in sitemap, sulle parole dentro <main> (script, stili e tag tolti): 2·|parole in comune, con le ripetizioni| / (somma
    delle parole). Errore oltre 0,70 (obiettivo 0,60), salvo le pagine con un tetto in dati/quasi_doppie.json (file scritto a mano il
    20/12/2026, solo da accorciare): errore se superano il tetto, se sono scese sotto 0,70 (tetto da togliere) o se sono più di 0,04
    sotto il tetto (tetto da abbassare) o se il tetto è di un indirizzo non più in sitemap. Stampa le 10 coppie peggiori e il massimo
    per sezione. Le pagine di dati/adsense_in_attesa.json (scritto a mano) restano senza AdSense nei controlli 34 e 44.
50. (26/12/2026) Frasi e sezioni rimaste monche dopo i link tolti (revisione del secondo sfoltimento). Codice proprio, sul sito scritto,
    dentro <main> di ogni pagina tranne la 404: a) nessuna sezione h2/h3 con solo il titolo o titolo + paragrafo «lead» (niente
    tabella, elenco, schede o altro testo); b) nessun pezzo di frase: testo che comincia con la minuscola subito dopo un tag in linea
    e dopo un «?» o un punto di fine frase nello stesso blocco (citazioni <q> e indirizzi esclusi), nessun blocco che finisce con
    «Details», «See», «Read», «More» da soli; c) negli indici, nessuna frase «own page», «page of its/their own», «the <Nome> page»
    se nessuna riga di tabella linka una pagina del sito.
51. (28/12/2026) Prova HelloSafe sulle pagine Paese dei rifiuti (dati/affiliati.json, _hellosafe.prova_rifiuti, letto qui e non da
    genera.py): 20 pagine diverse in ordine di visite, date 29/12/2026-11/1/2027 e soglie del piano; esattamente le pagine dell'elenco
    hanno il riquadro aff-hsr-h (in indice, una volta, un solo link HelloSafe, dentro il riquadro) con ref e utm_source del link
    verificato, utm_campaign vic-refusal, intent schengenArea, countryResidence solo se nei dati, rel="sponsored noopener", target
    _blank, evento <dominio>/clic/aff-hellosafe-refusal-<slug> diverso per pagina, etichetta Affiliate, riga di trasparenza, frase sul
    visto, frase della Commissione con link e data, nessuna promessa; nessun HelloSafe sulle altre pagine Paese; con _hellosafe.attivo
    o prova_rifiuti.attiva a false nessuna pagina; il riquadro non entra nell'impronta del lastmod; privacy coerente.
"""
import html
import json
import math
import random
import re
import subprocess
import sys
import time
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import genera as G  # noqa: E402

SITO = G.SITO
# 4/12/2026, sfoltimento (controllo 44): pagine uscite da Google con l'elenco congelato (dati/sfoltimento.json, scritto da genera.py; vuoto
# con la regola spenta). Sono noindex, follow, senza canonical, fuori dalla sitemap, senza AdSense e senza riquadri di affiliazione: i
# controlli delle sezioni non chiedono loro sitemap, canonical e riquadri; il controllo 44 chiede che non li abbiano.
# 15/12/2026: pagine sottili fuori indice (regola in genera.py, MIN_PROPRIE_INDICE): online e linkate, con «noindex, follow», senza
# canonical, fuori dalla sitemap, senza AdSense né affiliazioni. Sono l'unica eccezione alla regola del 5/12 («nessuna pagina noindex
# online oltre alla 404»). L'elenco si legge QUI dai file del sito (non da genera.py); il controllo 48 lo confronta con dati/sottili.json
# e rifà la misura delle parole proprie sulle pagine in sitemap.
ROBOTS_SOTTILI_V = '<meta name="robots" content="noindex, follow">'
SOGLIA_INDICE_V = 300
MARGINE_RIENTRO_V = 30
SOTTILI_V = set()
for _f in SITO.rglob("*.html"):
    if _f.name != "404.html" and not _f.name.startswith("google"):
        _t = _f.read_text(encoding="utf-8")
        if ROBOTS_SOTTILI_V in _t[:_t.find("</head>")]:
            _r = _f.relative_to(SITO).as_posix()
            SOTTILI_V.add(_r[:-len("index.html")] if _r.endswith("index.html") else _r)
SFOLTITE_V = SOTTILI_V   # nome di prima (sfoltimento del 4/12, pagine poi tolte il 5/12): i controlli delle sezioni non chiedono loro sitemap, canonical e riquadri
# 5/12/2026, rimozione (controllo 44, STUDIO-ADSENSE-RECUPERO-2026-12-05.md V1-V4): le pagine fuori indice non si generano più e 64 pagine
# deboli sono unite all'indice della loro sezione. L'elenco congelato è dati/rimozione.json, letto qui senza passare da genera.py.
# I controlli delle sezioni tolgono queste pagine dalle pagine attese (TOLTE_V) e non chiedono i link verso di loro; il controllo 44
# chiede che non esistano, che nessun link interno le raggiunga e che il loro vecchio indirizzo abbia il 301 scritto nell'elenco.
# 26/12/2026, secondo sfoltimento (controllo 44, parte «26/12»): chiave nuova "sfoltimento_2026_12_26" dello stesso file, pagine in indice
# senza visite da Google e da assistenti di chat dal 1/11 al 25/12 (TOLTE_2_V). Per i controlli delle sezioni sono pagine tolte come le altre (tolta()).
# Una pagina rientrata il 5/12 e tolta il 26/12 non è più tra le rientrate da controllare (RIENTRATE_V).
RIMOZIONE_V = json.loads((SITO.parent / "dati" / "rimozione.json").read_text(encoding="utf-8"))
TOLTE_2_V = set(RIMOZIONE_V.get("sfoltimento_2026_12_26", {}).get("tolte", {}))
# 29/12/2026, unione (controllo 44, parte «29/12»): chiave "unione_2026_12_29", 57 pagine figlie unite alla pagina madre (TOLTE_3_V).
TOLTE_3_V = set(RIMOZIONE_V.get("unione_2026_12_29", {}).get("tolte", {}))
TOLTE_V = set(RIMOZIONE_V["rimosse"]) | set(RIMOZIONE_V["unite"]) | TOLTE_2_V | TOLTE_3_V
UNITE_V = set(RIMOZIONE_V["unite"])
RIENTRATE_V = set(RIMOZIONE_V["rientrate"]) - TOLTE_2_V - TOLTE_3_V
# 20/12/2026: pagine tenute senza script AdSense finché non sono rilette (file scritto a mano; ogni pagina deve esistere ed essere in indice)
ATTESA_ADS_V = set(json.loads((G.SITO.parent / "dati" / "adsense_in_attesa.json").read_text(encoding="utf-8"))["pagine"])


def fuori_indice(p):
    """Dal 5/12/2026 le pagine che la regola delle pagine in scala terrebbe fuori sono state tolte (TOLTE_V). Dal 15/12/2026 sono fuori
    indice solo le pagine sottili (SOTTILI_V, controllo 48)."""
    return p in SOTTILI_V


# 26/12/2026: la riga di una tabella d'indice che linkava una pagina tolta il 26/12 ha l'id dell'ancora del 301 («r-…», controllo 44)
RE_TR_V = r'<tr(?: id="r-[a-z0-9-]+")?>(.*?)</tr>'


def tolta(p):
    """La pagina (percorso come in genera.py) è nell'elenco congelato delle pagine tolte o unite (dati/rimozione.json)."""
    return p in TOLTE_V
P = {p["slug"]: p for p in G.PROG}

# ---------------------------------------------------------------- avvisi sulle fonti rilette online (11/11/2026, come beforeyoufly/verifica.py)
# Quando una fonte riletta online (controllo 28) risponde con un codice diverso da 200, o con una pagina di blocco o anti-robot, il blocco
# non si aggira: il frammento non si ricontrolla e si stampa un AVVISO (contato ed elencato in fondo, non è un errore) con la data
# dell'ultima lettura buona scritta nei dati. Resta un ERRORE solo il caso HTTP 200 con la fonte vera e il frammento assente.
def controlla_tf(online=True):
    """41 (19/11/2026): sezione "Teach English abroad" (/teach-english-abroad/): indice + una pagina per Paese; riquadro del partner TEFL
    (interruttore _tefl in dati/affiliati.json). Impronta e fonti di dati/tefl.json (solo domini ufficiali, https, HTTP 200); elenchi =
    frammento; valori = numeri scritti nei frammenti; pagine attese, nessuna in più; titoli ≤ 65 con l'anno, che cominciano con la frase
    misurata; descrizioni 90–160, tutti diversi; sitemap, canonical, FAQPage, BreadcrumbList, avviso "Information, not immigration advice",
    data di lettura, fonte con link sotto le citazioni; ogni <q class="cit-tf"> = frammento o pezzo di elenco; ogni frase tra virgolette
    di almeno 25 caratteri = pezzo di un frammento; ogni importo (¥, £, euro, $) delle pagine è scritto in un frammento o è una conversione
    BCE ricalcolata qui; ogni pagina di un Paese cita solo letture di quel Paese; FAQ legate a frasi con volume; nessuna classifica e nessun
    nome di venditore di corsi; collegamenti (home, indice, Paesi). Riquadro: spento = nessuna traccia (né riquadro, né link sponsorizzato,
    né nome, né privacy); acceso = solo nelle pagine previste, una volta, prima delle FAQ, link = dati, rel="sponsored nofollow noopener",
    etichetta Affiliate, trasparenza, nessun prezzo né promessa. Online: 8 frammenti a caso riletti. Ritorna (errori, pagine, note)."""
    import hashlib
    import importlib.util
    import urllib.parse as up
    errori, note = [], []
    D = json.loads((SITO.parent / "dati" / "tefl.json").read_text(encoding="utf-8"))
    A = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    errori += [f"41: {e}" for e in G.controlli_tf()]
    cont = {"url": {k: f["url"] for k, f in D["fonti"].items()}, "letture": D["letture"], "domanda": D["domanda"]}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("41: impronta di dati/tefl.json diversa dal contenuto")
    ufficiali = ("jetprogramusa.org", "educacionfpydeportes.gob.es", "visa.go.kr", "thaiembassy.org", "law.moj.gov.tw", "china-embassy.gov.cn")
    for k, f in D["fonti"].items():
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256_testo") or "") or f.get("letto_il") != D["letto_il"]:
            errori.append(f"41: fonte {k} senza HTTP 200, impronta o data di lettura")
        host = up.urlsplit(f["url"]).netloc
        if not f["url"].startswith("https://") or not host.endswith(ufficiali):
            errori.append(f"41: fonte {k} senza https o su un dominio non ufficiale ({host})")
    L = D["letture"]

    def numeri(fr):
        return {int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", fr)}
    for k, v in L.items():
        if "elenco" in v and " ".join(v["elenco"]) != v["frammento"]:
            errori.append(f"41: elenco di {k} diverso dal frammento")
        for n in v.get("valori", []):
            if n not in numeri(v["frammento"]):
                errori.append(f"41: valore di {k} ({n}) non scritto nel frammento")
        if v["fonte"] not in D["fonti"]:
            errori.append(f"41: lettura {k} su una fonte inesistente")

    def volume(frase):
        return sum((D["domanda"]["query"].get(f"{p}|{frase}") or {}).get("volume") or 0 for p in D["domanda"]["paesi"])
    attese = {G.SEZ_TF} | {f"{G.SEZ_TF}{v['id']}/" for v in G.PAG_TF}
    tolte_tf = {p for p in attese if tolta(p)}   # 5/12/2026: la pagina fuori indice (Corea del Sud) è stata tolta dal sito
    attese -= tolte_tf
    trovate = {str(f.parent.relative_to(SITO)) + "/" for f in (SITO / G.SEZ_TF).rglob("index.html")}
    if trovate != attese or len(attese) + len(tolte_tf) != 7:
        errori.append(f"41: pagine diverse dalle 7 attese: in più {sorted(trovate - attese)}, mancanti {sorted(attese - trovate)}")
    mappa = sitemap_completa()
    pezzi = set()
    for v in L.values():
        pezzi.add(v["frammento"])
        pezzi.update(v.get("elenco", []))
    tutto_fr = " ¶ ".join(sorted(pezzi))
    numeri_ok = set()
    for v in L.values():
        numeri_ok |= numeri(v["frammento"])
    y1 = L["jp_stipendio"]["valori"][0]
    e_min, e_max = L["es_stipendio"]["valori"]
    tassi = G.CAMBI["tassi"]
    conv_ok = {round(G.converti(y1, "JPY", "USD", tassi)), round(G.converti(y1, "JPY", "GBP", tassi)), round(G.converti(e_min, "EUR", "USD", tassi)),
               round(G.converti(e_max, "EUR", "USD", tassi))}
    # ricalcolo a mano delle conversioni (1 EUR = tassi[X] X)
    if abs(round(y1 / tassi["JPY"] * tassi["USD"]) - round(G.converti(y1, "JPY", "USD", tassi))) > 1 or abs(round(e_min * tassi["USD"]) - round(G.converti(e_min, "EUR", "USD", tassi))) > 1:
        errori.append("41: conversioni BCE diverse dal ricalcolo a mano")
    frasi_titolo = {G.SEZ_TF: G.SEZ_TF_FRASE, **{f"{G.SEZ_TF}{v['id']}/": v["frase"] for v in G.PAG_TF}}
    per_id = {f"{G.SEZ_TF}{v['id']}/": v for v in G.PAG_TF}
    venditori = ("international tefl academy", "bridge tefl", "bridgetefl", "the tefl academy", "i-to-i", "tefl.org", "premier tefl", "ciee", "oxford seminars", "itttt", "ittt")
    titoli, descr = {}, {}
    acceso = G.TFA_ATTIVO
    con_box = set()
    for p in sorted(attese & trovate):
        t = leggi(p + "index.html")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        de = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        fr_t = frasi_titolo[p]
        if len(tit) > 65 or str(G.ANNO) not in tit:
            errori.append(f"41: {p}: titolo oltre 65 caratteri o senza l'anno ({tit})")
        if volume(fr_t) <= 0 or not tit.lower().startswith(fr_t):
            errori.append(f"41: {p}: il titolo non comincia con la frase misurata «{fr_t}»")
        if len(de) > 160 or len(de) < 90 or de.endswith("…"):
            errori.append(f"41: {p}: descrizione fuori da 90–160 caratteri ({len(de)})")
        if not de.lower().startswith(fr_t):
            errori.append(f"41: {p}: la descrizione non comincia con la frase misurata")
        titoli[p], descr[p] = tit, de
        if p in G.FUORI_INDICE_FISSE:   # Corea: pagina sottile, noindex follow, fuori dalla sitemap, senza canonical, linkata dall'indice
            if '<meta name="robots" content="noindex, follow">' not in t or 'rel="canonical"' in t or f"<loc>{G.URL_SITO}/{p}</loc>" in mappa:
                errori.append(f"41: {p}: deve essere noindex, follow, senza canonical e fuori dalla sitemap")
            if "choose E-2-1 in the list" not in t or "choose E-2-2 in the list" not in t:
                errori.append(f"41: {p}: manca l'indicazione della scheda da scegliere sul portale")
        else:
            if f"<loc>{G.URL_SITO}/{p}</loc>" not in mappa or f'<link rel="canonical" href="{G.URL_SITO}/{p}">' not in t:
                errori.append(f"41: {p}: manca nella sitemap o senza canonical")
            if 'name="robots" content="noindex' in t:
                errori.append(f"41: {p}: pagina fuori indice")
        if '"@type": "FAQPage"' in t or '"@type": "BreadcrumbList"' not in t:   # 29/12/2026: niente FAQPage
            errori.append(f"41: {p}: FAQPage presente o BreadcrumbList mancante")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if len(re.findall(r"<h1[ >]", main)) != 1:
            errori.append(f"41: {p}: non c'è un solo h1")
        if "Information, not immigration advice." not in main or "We are not immigration advisers or lawyers" not in main:
            errori.append(f"41: {p}: manca l'avviso «Information, not immigration advice»")
        if f"read on {G.data_lunga(D['letto_il'])}" not in main:
            errori.append(f"41: {p}: manca la data di lettura delle fonti")
        box = re.search(r'<section class="card aff-r" aria-labelledby="aff-tf-h">.*?</section>', main, flags=re.S)
        senza_box = main.replace(box.group(0), "") if box else main
        piano = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)\b.*?</\1>", " ", senza_box, flags=re.S)))
        piano = re.sub(r"\s+", " ", piano)
        # citazioni
        citate = [html.unescape(x) for x in re.findall(r'<q class="cit-tf">(.*?)</q>', main, flags=re.S)]
        if not citate:
            errori.append(f"41: {p}: nessuna citazione ufficiale")
        for c in citate:
            if c not in pezzi:
                errori.append(f"41: {p}: citazione che non è un frammento ufficiale: {c[:70]}…")
        for c in re.findall(r"“([^”]{25,})”", piano):
            if c not in tutto_fr:
                errori.append(f"41: {p}: frase tra virgolette che non è in un frammento: {c[:70]}…")
        # ogni blocco di citazioni ha la fonte con il link e la data
        n_fonte = len(re.findall(r'<p class="fonte">Sources?: <a href="https://', main))
        if p in per_id:
            v = per_id[p]
            if n_fonte < len(v["blocchi"]) + 1:
                errori.append(f"41: {p}: {n_fonte} righe di fonte per {len(v['blocchi'])} gruppi di citazioni")
            for _, _, chiavi, _ in v["blocchi"]:
                for k in chiavi:
                    if D["fonti"][L[k]["fonte"]]["paese"] != v["id"]:
                        errori.append(f"41: {p}: lettura {k} di un altro Paese")
                    for x in (L[k].get("elenco") or [L[k]["frammento"]]):
                        if x not in citate:
                            errori.append(f"41: {p}: la lettura {k} non è citata in pagina")
            for u in {D["fonti"][L[k]["fonte"]]["url"] for _, _, ch, _ in v["blocchi"] for k in ch}:
                if f'href="{html.escape(u)}"' not in main:
                    errori.append(f"41: {p}: manca il link alla fonte {u}")
            if f'href="../../{G.SEZ_TF}"' not in main:
                errori.append(f"41: {p}: manca il link all'indice della sezione")
        else:
            for v in G.PAG_TF:
                if f'href="{v["id"]}/"' not in main and f"{G.SEZ_TF}{v['id']}/" not in tolte_tf:
                    errori.append(f"41: indice: manca il link a {v['id']}")
            if "Countries and programmes we could not cover" not in main or len(re.findall(r"<li><strong>", main)) < len(G.OMESSI_TF):
                errori.append("41: indice: manca l'elenco dei Paesi non coperti")
            if "We do not rank TEFL courses" not in main:
                errori.append("41: indice: manca la frase «We do not rank TEFL courses»")
        # importi: ogni cifra con una valuta è scritta in un frammento, oppure è una conversione ricalcolata
        for sim, x in re.findall(r"([¥£$€])\s?(\d{1,3}(?:,\d{3})+|\d+)", piano):
            n = int(x.replace(",", ""))
            if n not in numeri_ok and n not in conv_ok and n != y1 // 12:
                errori.append(f"41: {p}: importo {sim}{x} che non è scritto in un frammento né è una conversione ricalcolata")
        for x in re.findall(r"(\d{1,3}(?:,\d{3})+|\d+) (?:to \d+ )?euros", piano):
            if int(x.replace(",", "")) not in numeri_ok:
                errori.append(f"41: {p}: importo in euro {x} non scritto in un frammento")
        if any(n in conv_ok for n in [int(x.replace(",", "")) for _, x in re.findall(r"([£$])\s?(\d{1,3}(?:,\d{3})+)", piano)]) and "European Central Bank reference rates" not in piano:
            errori.append(f"41: {p}: conversione senza la nota sui cambi BCE")
        # FAQ
        frasi = G.FAQ_TF.get(p, [])
        n_faq = domande_visibili(t)   # 29/12/2026: domande del blocco visibile (niente FAQPage)
        if n_faq != len(frasi) or n_faq < 3:
            errori.append(f"41: {p}: {n_faq} domande nella FAQ, attese {len(frasi)} (almeno 3)")
        for f in frasi:
            if volume(f) <= 0:
                errori.append(f"41: {p}: FAQ sulla frase «{f}» senza volume misurato")
        # nessuna classifica, nessun venditore di corsi, nessuna promessa
        basso = piano.lower()
        for w in venditori:
            if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", basso):
                errori.append(f"41: {p}: nomina un venditore di corsi TEFL ({w})")
        if re.search(r"\b(best tefl|top tefl|cheapest|guarantee[ds]? (a|your) (job|visa)|we recommend)\b", basso):
            errori.append(f"41: {p}: classifica o promessa nel testo")
        # riquadro
        pid = "indice" if p == G.SEZ_TF else p[len(G.SEZ_TF):-1]
        n_spons = len(re.findall(r'rel="[^"]*sponsored', main))
        if not acceso:
            if box or "aff-tf-h" in t or n_spons or (G.NOME_TFA and G.NOME_TFA.lower() in t.lower()):
                errori.append(f"41: {p}: interruttore spento ma c'è traccia del riquadro, di un link sponsorizzato o del nome del partner")
        else:
            previsto = pid in G.PAGINE_TFA
            if bool(box) != previsto:
                errori.append(f"41: {p}: riquadro {'mancante' if previsto else 'fuori dalle pagine previste'}")
            if box:
                con_box.add(p)
                b = box.group(0)
                link = re.findall(r'<a class="btn" href="([^"]+)" rel="([^"]+)" target="_blank"', b)
                if main.count('aria-labelledby="aff-tf-h"') != 1 or len(link) != 1 or html.unescape(link[0][0]) != A["_tefl"]["url"] or link[0][1] != "sponsored nofollow noopener":
                    errori.append(f"41: {p}: riquadro doppio o link diverso dai dati o senza rel sponsored nofollow noopener")
                if '<span class="aff-tag">Affiliate</span>' not in b or G.MON.RIGA_EN not in html.unescape(b) or "The official rule comes first" not in b:
                    errori.append(f"41: {p}: riquadro senza etichetta Affiliate, riga di trasparenza o regola ufficiale prima")
                if main.index('aria-labelledby="aff-tf-h"') > main.index("<h2>Questions people ask</h2>"):
                    errori.append(f"41: {p}: il riquadro non è prima delle FAQ")
                if re.search(r"[$£€¥]\s?\d|\bbest\b|\bguarantee|\bdiscount|% off", re.sub(r"<[^>]+>", " ", b), flags=re.I):
                    errori.append(f"41: {p}: prezzo o promessa nel riquadro")
    if len(set(titoli.values())) != len(titoli) or len(set(descr.values())) != len(descr):
        errori.append("41: titoli o descrizioni doppi")
    priv = leggi("privacy.html")
    if not acceso and G.NOME_TFA and G.NOME_TFA.lower() in priv.lower():
        errori.append("41: interruttore spento ma la privacy nomina il partner TEFL")
    if A["_tefl"].get("attivo") is False and A["_tefl"].get("url"):
        errori.append("41: interruttore spento ma con un link scritto: il link va messo solo quando esiste ed è deciso")
    casa = leggi("index.html")
    # dal 25/11/2026 la home collega solo le pagine in indice (controllo 42): la pagina fuori indice resta linkata dall'indice della sezione
    # dal 5/12/2026 (studio AdSense, V7) la home ha 4 blocchi: collega l'indice della sezione, che elenca i Paesi; mai una pagina fuori indice
    if f'href="{G.SEZ_TF}"' not in casa or any(f'href="{p}"' in casa for p in G.FUORI_INDICE_FISSE):
        errori.append("41: la home non collega l'indice della sezione, o collega una pagina fuori indice")
    if acceso and con_box != {(G.SEZ_TF if x == "indice" else f"{G.SEZ_TF}{x}/") for x in G.PAGINE_TFA} - tolte_tf:
        errori.append("41: riquadro acceso ma non in tutte le pagine previste")
    if G.FUORI_INDICE_FISSE != {f"{G.SEZ_TF}south-korea/"}:
        errori.append("41: le pagine fisse fuori indice non sono più solo la Corea")
    tw = "" if tolta(G.SEZ_TF + "taiwan/") else leggi(G.SEZ_TF + "taiwan/index.html")   # 26/12/2026: pagina tolta (controllo 44)
    for x in ("且應具備下列資格", "The English translation is misleading here", "all the listed qualifications", L["tw_zh_cert"]["frammento"]) if tw else ():
        if x not in html.unescape(tw):
            errori.append(f"41: Taiwan: manca la nota sul testo cinese dell'art. 5-1 ({x[:30]})")
    if "one of the listed qualifications" in tw or "or a certificate" in leggi(G.SEZ_TF + "index.html"):
        errori.append("41: Taiwan: la laurea è di nuovo presentata come alternativa al certificato")
    note.append(f"{len(L)} letture, {len(D['fonti'])} fonti, domanda del {D['domanda']['data']} ({'+'.join(D['domanda']['paesi'])})")
    if online:
        spec = importlib.util.spec_from_file_location("tefl_racc", SITO.parent / "raccolta" / "tefl.py")
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        random.seed()
        scelte = random.sample(sorted(L), 8)
        cache = {}

        def testo_fonte(fk):
            if fk not in cache:
                f = R.FONTI[fk]
                st, b = R.get_kvp(f["kvp"]) if f.get("kvp") else R.get(f["url"], tentativi=2)
                cache[fk] = R.testo(b) if st == 200 and b else None
            return cache[fk]
        riletti = 0
        for k in scelte:
            x = testo_fonte(L[k]["fonte"])
            if x is None:
                avviso(41, f"{k}: fonte {L[k]['fonte']} non raggiungibile ora")
            elif L[k]["frammento"] not in x:
                errori.append(f"41: frammento {k} non più presente in {L[k]['fonte']}: rileggere la fonte")
            else:
                riletti += 1
        note.append(f"riletti online: {riletti} frammenti su {len(scelte)}")
    return errori, len(trovate), note


AVVISI = []
_RE_BLOCCO = re.compile(r"accesso negato|access denied|access to this page has been denied|just a moment|attention required|"
                        r"quick security check|are you a robot|verify you are (a )?human|request (was )?(blocked|rejected)|captcha|"
                        r"voight-kampff|browser test|\b40[13] forbidden\b|^forbidden$|acceso denegado|acc[eè]s refus[ée]", re.I)


def avviso(punto, testo):
    AVVISI.append((str(punto), testo))


def pagina_di_blocco(raw, formato=None):
    """True se la risposta è una pagina di blocco o anti-robot: si guarda solo il <title> (un testo normale può nominare i controlli);
    per una fonte PDF anche una risposta che non è un PDF."""
    if isinstance(raw, bytes):
        if raw[:5] == b"%PDF-":
            return False
        if formato == "pdf":
            return True
        raw = raw.decode("utf-8", errors="replace")
    m = re.search(r"<title[^>]*>(.*?)</title>", raw[:200000], re.I | re.S)
    return bool(m and _RE_BLOCCO.search(re.sub(r"\s+", " ", m.group(1)).strip()))
# Cambi BCE del 9 ottobre 2026 (1 EUR = ...), quelli usati negli esempi di TEST.md
T = {"USD": 1.1206, "GBP": 0.84763, "CAD": 1.5942, "AUD": 1.6052, "PHP": 70.397, "INR": 108.3965, "SEK": 11.1675,
     "DKK": 7.4751, "JPY": 177.34}

# (descrizione, programma, variante, adulti, figli, campo, valuta di arrivo o None, atteso calcolato a mano)
# campo: "mensile" (importo mensile della regola, per mensilità), "annuale", "mensile12" (annuale / 12).
# Con una valuta di arrivo si usa converti_importi: si converte l'importo del periodo della regola e si ricava l'altro.
ESEMPI = [
    ("ES nomadi, 1 adulto: 200% × 1.221 = 2.442 al mese (× 14)", "spain-digital-nomad-visa", "std", 1, 0, "mensile", None, 2442.00),
    ("ES nomadi, 1 adulto, annuo: 2.442 × 14", "spain-digital-nomad-visa", "std", 1, 0, "annuale", None, 34188.00),
    ("ES nomadi, 1 adulto, su 12 mesi: 34.188 / 12", "spain-digital-nomad-visa", "std", 1, 0, "mensile12", None, 2849.00),
    ("ES nomadi, coppia: (2.442 + 75% × 1.221 = 915,75) × 14 = 47.008,50 / 12 = 3.917,375", "spain-digital-nomad-visa", "std", 2, 0, "mensile12", None, 3917.38),
    ("ES nomadi, coppia + 2 figli: 2.442 + 915,75 + 2 × 305,25", "spain-digital-nomad-visa", "std", 2, 2, "mensile", None, 3968.25),
    ("ES nomadi, coppia + 2 figli, annuo: 3.968,25 × 14", "spain-digital-nomad-visa", "std", 2, 2, "annuale", None, 55555.50),
    ("ES non lucrativo, coppia + 2 figli: 4 × 600 + 3 × 600", "spain-non-lucrative-visa", "std", 2, 2, "mensile", None, 4200.00),
    ("PT D8, 1 adulto: 4 × 920", "portugal-d8-digital-nomad-visa", "std", 1, 0, "mensile", None, 3680.00),
    ("PT D8, coppia + 1 figlio: nessun importo familiare ufficiale, resta 3.680", "portugal-d8-digital-nomad-visa", "std", 2, 1, "mensile", None, 3680.00),
    ("PT D7, coppia + 2 figli, annuo: (920 + 460 + 2 × 276) × 12", "portugal-d7-visa", "std", 2, 2, "annuale", None, 23184.00),
    ("HR nomadi, 2 adulti + 1 figlio: 2,5 × 1.449 + 2 × 10% × 1.449", "croatia-digital-nomad-visa", "std", 2, 1, "mensile", None, 3912.30),
    ("HU White Card, coppia: i familiari non contano, 3.000", "hungary-white-card", "std", 2, 0, "mensile", None, 3000.00),
    ("IT nomadi, mensile: 3 × 8.263,31 = 24.789,93 / 12 = 2.065,8275", "italy-digital-nomad-visa", "std", 1, 0, "mensile", None, 2065.83),
    ("DE Blue Card ridotta, mensile: 45.934,20 / 12", "germany-eu-blue-card", "red", 1, 0, "mensile", None, 3827.85),
    ("NL kennismigrant 30+, annuo: 5.942 × 12", "netherlands-highly-skilled-migrant", "30plus", 1, 0, "annuale", None, 71304.00),
    ("UK Skilled Worker, dottorato non STEM: soglia minima 37.500", "uk-skilled-worker-visa", "phd", 1, 0, "annuale", None, 37500.00),
    ("UK coniuge (proroga regole pre-2024), 3 figli: 18.600 + 3.800 + 2 × 2.400", "uk-spouse-visa", "legacy", 2, 3, "annuale", None, 27200.00),
    ("UK coniuge (proroga), 4 figli: 18.600 + 3.800 + 3 × 2.400 = 29.600 → tetto 29.000", "uk-spouse-visa", "legacy", 2, 4, "annuale", None, 29000.00),
    ("Valori fuori scala: 0 adulti e -3 figli diventano 1 e 0 (ES nomadi = 2.442)", "spain-digital-nomad-visa", "std", 0, -3, "mensile", None, 2442.00),
    ("Valori fuori scala: 50 adulti diventano 20 (HR: 3.622,50 + 19 × 144,90)", "croatia-digital-nomad-visa", "std", 50, 0, "mensile", None, 6375.60),
    ("ES nomadi in USD per mensilità: 2.442 × 1,1206 = 2.736,5052", "spain-digital-nomad-visa", "std", 1, 0, "mensile", "USD", 2736.51),
    ("ES nomadi in USD all'anno: 2.736,51 × 14 (coerente col mese)", "spain-digital-nomad-visa", "std", 1, 0, "annuale", "USD", 38311.14),
    ("ES nomadi in PHP su 12 mesi: 2.442 × 70,397 = 171.909,47 × 14 = 2.406.732,58 / 12", "spain-digital-nomad-visa", "std", 1, 0, "mensile12", "PHP", 200561.05),
    ("ES nomadi famiglia di 4 in USD per mensilità: 3.968,25 × 1,1206 = 4.446,82", "spain-digital-nomad-visa", "std", 2, 2, "mensile", "USD", 4446.82),
    ("PT D8 in INR: 3.680 × 108,3965", "portugal-d8-digital-nomad-visa", "std", 1, 0, "mensile", "INR", 398899.12),
    ("HR nomadi in GBP: 3.622,50 × 0,84763 = 3.070,5397", "croatia-digital-nomad-visa", "std", 1, 0, "mensile", "GBP", 3070.54),
    ("HR nomadi in GBP all'anno: 3.070,54 × 12 (non 3.622,50 × 12 convertito a parte)", "croatia-digital-nomad-visa", "std", 1, 0, "annuale", "GBP", 36846.48),
    ("UK Skilled Worker da GBP a INR: 41.700 / 0,84763 × 108,3965", "uk-skilled-worker-visa", "std", 1, 0, "annuale", "INR", 5332673.51),
    ("SE Blue Card da SEK a USD: 53.625 / 11,1675 × 1,1206", "sweden-eu-blue-card", "std", 1, 0, "mensile", "USD", 5380.99),
    ("DK pay limit da DKK a USD: 552.000 / 7,4751 × 1,1206", "denmark-pay-limit-scheme", "std", 1, 0, "annuale", "USD", 82750.89),
    ("DE Blue Card in JPY (0 decimali): 50.700 × 177,34", "germany-eu-blue-card", "std", 1, 0, "annuale", "JPY", 8991138),
    ("ES non lucrativo famiglia di 4 in AUD: 4.200 × 1,6052", "spain-non-lucrative-visa", "std", 2, 2, "mensile", "AUD", 6741.84),
]

# Confronto con il reddito: (descrizione, programma, variante, reddito al mese, mensilità, valuta, esito atteso)
ESITI = [
    ("AT Blue Card: 3.977 × 14 = 55.678 = soglia → sì", "austria-eu-blue-card", "std", 3977, 14, "EUR", "si"),
    ("AT Blue Card: 3.977 × 12 = 47.724 → no", "austria-eu-blue-card", "std", 3977, 12, "EUR", "no"),
    ("ES nomadi: 2.442 × 14 = 34.188 → sì", "spain-digital-nomad-visa", "std", 2442, 14, "EUR", "si"),
    ("ES nomadi: 2.849 × 12 = 34.188 → sì", "spain-digital-nomad-visa", "std", 2849, 12, "EUR", "si"),
    ("ES nomadi: 2.500 × 12 = 30.000 (mese sì, anno no) → parziale", "spain-digital-nomad-visa", "std", 2500, 12, "EUR", "parziale"),
    ("ES nomadi: 2.400 × 14 → no", "spain-digital-nomad-visa", "std", 2400, 14, "EUR", "no"),
    ("ES nomadi in USD: 2.736,51 USD × 14 → 2.442,00 € × 14 → sì", "spain-digital-nomad-visa", "std", 2736.51, 14, "USD", "si"),
    ("HU White Card, regola mensile: 2.600 × 14 = 36.400 > 36.000 ma 2.600 < 3.000 → no", "hungary-white-card", "std", 2600, 14, "EUR", "no"),
    ("HU White Card: 3.000 × 12 → sì", "hungary-white-card", "std", 3000, 12, "EUR", "si"),
    ("DE Blue Card: 4.225 × 12 = 50.700 → sì", "germany-eu-blue-card", "std", 4225, 12, "EUR", "si"),
    ("DE Blue Card: 4.224 × 12 → no", "germany-eu-blue-card", "std", 4224, 12, "EUR", "no"),
    ("IT nomadi: 2.100 × 12 = 25.200 ≥ 24.789,93 → sì", "italy-digital-nomad-visa", "std", 2100, 12, "EUR", "si"),
    ("UK Skilled Worker standard: nessun verdetto (conta anche il going rate)", "uk-skilled-worker-visa", "std", 5000, 12, "GBP", "nd"),
    ("UK Skilled Worker ridotto: nessun verdetto", "uk-skilled-worker-visa", "lower", 2800, 12, "GBP", "nd"),
    ("UK coniuge: nessun verdetto", "uk-spouse-visa", "std", 3000, 12, "GBP", "nd"),
]


def valore(o, campo, a):
    return o[campo] if a is None else G.converti_importi(o, a, T)[campo]


# 13/12/2026: esempi a mano con lo SMI 2027 (Real Decreto 1013/2026: 1.286 € × 14), calcolati con gli indici di dopo il cambio.
ESEMPI_DOPO = [
    ("ES nomadi 2027, 1 adulto: 200% × 1.286 = 2.572 al mese (× 14)", "spain-digital-nomad-visa", "std", 1, 0, "mensile", None, 2572.00),
    ("ES nomadi 2027, 1 adulto, annuo: 2.572 × 14", "spain-digital-nomad-visa", "std", 1, 0, "annuale", None, 36008.00),
    ("ES nomadi 2027, 1 adulto, su 12 mesi: 36.008 / 12 = 3.000,666…", "spain-digital-nomad-visa", "std", 1, 0, "mensile12", None, 3000.67),
    ("ES nomadi 2027, coppia: 2.572 + 75% × 1.286 = 964,50", "spain-digital-nomad-visa", "std", 2, 0, "mensile", None, 3536.50),
    ("ES nomadi 2027, coppia + 2 figli: 2.572 + 964,50 + 2 × 321,50", "spain-digital-nomad-visa", "std", 2, 2, "mensile", None, 4179.50),
    ("ES nomadi 2027, coppia + 2 figli, annuo: 4.179,50 × 14", "spain-digital-nomad-visa", "std", 2, 2, "annuale", None, 58513.00),
    ("ES non lucrativo 2027: IPREM senza valore nuovo, resta 4 × 600", "spain-non-lucrative-visa", "std", 1, 0, "mensile", None, 2400.00),
    ("PT D7 2027: la proposta (970) non entra nel calcolo, resta 920", "portugal-d7-visa", "std", 1, 0, "mensile", None, 920.00),
]

# 28/12/2026: cifre 2027 ufficiali scritte nelle varianti (campo 'nuovo' di programmi.json: Germania BGBl. 2026 I Nr. 387, Olanda IND 16/12/2026).
# Fino al 31/12 valgono gli esempi 2026 sopra; dal giorno del cambio (G.NUOVI_CAMBIATI) quelli di questi programmi si sostituiscono con questi.
ESEMPI_NUOVI = [
    ("DE Blue Card 2027: 50% × 106.200 = 53.100", "germany-eu-blue-card", "std", 1, 0, "annuale", None, 53100.00),
    ("DE Blue Card ridotta 2027, mensile: 45,3% × 106.200 = 48.108,60 / 12", "germany-eu-blue-card", "red", 1, 0, "mensile", None, 4009.05),
    ("DE Blue Card 2027 in JPY (0 decimali): 53.100 × 177,34", "germany-eu-blue-card", "std", 1, 0, "annuale", "JPY", 9416754),
    ("NL kennismigrant 30+ 2027, annuo: 6.168 × 12", "netherlands-highly-skilled-migrant", "30plus", 1, 0, "annuale", None, 74016.00),
    ("NL Blue Card ridotta 2027, mensile: 4.935", "netherlands-eu-blue-card", "reduced", 1, 0, "mensile", None, 4935.00),
]
ESITI_NUOVI = [
    ("DE Blue Card 2027: 4.425 × 12 = 53.100 → sì", "germany-eu-blue-card", "std", 4425, 12, "EUR", "si"),
    ("DE Blue Card 2027: 4.424 × 12 → no", "germany-eu-blue-card", "std", 4424, 12, "EUR", "no"),
]
ESEMPI = [e for e in ESEMPI if e[1] not in G.NUOVI_CAMBIATI] + [e for e in ESEMPI_NUOVI if e[1] in G.NUOVI_CAMBIATI]
ESITI = [e for e in ESITI if e[1] not in G.NUOVI_CAMBIATI] + [e for e in ESITI_NUOVI if e[1] in G.NUOVI_CAMBIATI]


def controlla_esempi():
    errori = []
    # gli esempi del 2026 valgono per gli indici di prima del cambio, quelli di ESEMPI_DOPO per gli indici di dopo: sempre, qualunque sia la data
    for elenco, quale in ((ESEMPI, "prima"), (ESEMPI_DOPO, "dopo")):
        for descr, slug, vid, ad, fi, campo, a, atteso in elenco:
            v = valore(G.calcola(P[slug], vid, ad, fi, quale), campo, a)
            if abs(v - atteso) > 0.001:
                errori.append(f"ESEMPIO SBAGLIATO: {descr}: atteso {atteso}, calcolato {v}")
    for descr, slug, vid, x, k, cur, atteso in ESITI:
        e = G.esito(P[slug], G.calcola(P[slug], vid, 1, 0, "prima"), x, k, cur, T)
        if e != atteso:
            errori.append(f"ESITO SBAGLIATO: {descr}: atteso {atteso}, calcolato {e}")
    return errori


def casi_casuali(n=3000, seme=11):
    rnd = random.Random(seme)
    valute = ["EUR"] + sorted(G.CAMBI["tassi"])
    casi = []
    for _ in range(n):
        p = rnd.choice(G.PROG)
        casi.append([p["slug"], rnd.choice(p["varianti"])["id"], rnd.randint(-2, 25), rnd.randint(-3, 25), rnd.choice(valute),
                     round(rnd.uniform(0, 3000000), 2), rnd.choice([12, 13, 14, 11, 15]), rnd.choice(valute)])
    return casi


def controlla_js(casi):
    """Esegue il motore JS con node sugli stessi casi e confronta i risultati con il Python."""
    dati = {"programmi": G.PROG, "indici": G.IND}
    script = ("var D=" + json.dumps(dati) + ";var D0=" + json.dumps({"programmi": G.PROG, "indici": G.IND_PRIMA}) +
              ";var D1=" + json.dumps({"programmi": G.PROG, "indici": G.IND_DOPO}) + ";var es1=" +
              json.dumps([[e[1], e[2], e[3], e[4], e[5], e[6]] for e in ESEMPI_DOPO]) + ";var T=" + json.dumps(G.CAMBI["tassi"]) + ";var TT=" + json.dumps(T) + ";\n" + G.MOTORE_JS +
              "\nvar casi=" + json.dumps(casi) + ";var es=" + json.dumps([[e[1], e[2], e[3], e[4], e[5], e[6]] for e in ESEMPI]) +
              ";var esiti=" + json.dumps([[e[1], e[2], e[3], e[4], e[5]] for e in ESITI]) + ";\n"
              "function trova(s){for(var i=0;i<D.programmi.length;i++)if(D.programmi[i].slug===s)return D.programmi[i];}\n"
              "var out={casi:casi.map(function(c){var P=trova(c[0]);var o=calcola(D,P,c[1],c[2],c[3]);var cv=convertiImporti(o,c[4],T);"
              "return [o.mensile,o.annuale,o.mensile12,cv.mensile,cv.annuale,cv.mensile12,esito(P,o,c[5],c[6],c[7],T)];}),"
              "es:es.map(function(e){var o=calcola(D0,trova(e[0]),e[1],e[2],e[3]);return e[5]?convertiImporti(o,e[5],TT)[e[4]]:o[e[4]];}),"
              "es1:es1.map(function(e){var o=calcola(D1,trova(e[0]),e[1],e[2],e[3]);return e[5]?convertiImporti(o,e[5],TT)[e[4]]:o[e[4]];}),"
              "esiti:esiti.map(function(e){var P=trova(e[0]);return esito(P,calcola(D0,P,e[1],1,0),e[2],e[3],e[4],TT);})};"
              "console.log(JSON.stringify(out));")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
        fh.write(script)
        nome = fh.name
    try:
        r = subprocess.run(["node", nome], capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        return ["node non trovato: confronto JS saltato"]
    if r.returncode != 0:
        return ["Errore JS: " + r.stderr[:500]]
    js = json.loads(r.stdout)
    errori = []
    for c, j in zip(casi, js["casi"]):
        o = G.calcola(P[c[0]], c[1], c[2], c[3])
        cv = G.converti_importi(o, c[4], G.CAMBI["tassi"])
        py = [o["mensile"], o["annuale"], o["mensile12"], cv["mensile"], cv["annuale"], cv["mensile12"]]
        if any(abs(a - b) > 0.001 for a, b in zip(py, j[:6])) or G.esito(P[c[0]], o, c[5], c[6], c[7], G.CAMBI["tassi"]) != j[6]:
            errori.append(f"JS diverso dal Python per {c}: py {py} js {j}")
    for e, j in list(zip(ESEMPI, js["es"])) + list(zip(ESEMPI_DOPO, js["es1"])):
        if abs(j - e[7]) > 0.001:
            errori.append(f"JS sbaglia l'esempio {e[0]}: {j}")
    for e, j in zip(ESITI, js["esiti"]):
        if j != e[6]:
            errori.append(f"JS sbaglia l'esito {e[0]}: {j}")
    return errori[:20]


# ---------------------------------------------------------------- 47. Cifre 2027: ufficiali ('prossimo') e proposte ('proposta') (13/12/2026)
def _eur47(v):
    t = f"{round(v + 1e-9, 2):,.2f}"
    return "€" + (t[:-3] if t.endswith(".00") else t)


def _corta47(iso):
    from datetime import date
    d = date.fromisoformat(iso)
    return f"{d.day} {G.MESI[d.month - 1][:3]} {d.year}"


def _data47(iso):
    from datetime import date
    d = date.fromisoformat(iso)
    return f"{d.day} {G.MESI[d.month - 1]} {d.year}"


def controlla_2027(online=True):
    """47. Cifre ufficiali che cambiano a una data e cifre solo proposte: ricalcolo indipendente da dati/programmi.json.
    Online: i frammenti del testo ufficiale del valore successivo si rileggono alla fonte (client semplice); se la fonte non risponde
    200 è un avviso, se risponde e un frammento manca è un errore."""
    from datetime import date, timedelta
    errori = []
    D = json.loads((G.DATI / "programmi.json").read_text(encoding="utf-8"))
    giorno = G.GIORNO_INDICI.isoformat()
    n_uff = n_prop = 0
    come = leggi("how-it-works/index.html")
    for k, I in D["indici"].items():
        N = I.get("prossimo")
        if N and I.get("proposta"):
            errori.append(f"47: indice {k} con 'prossimo' e 'proposta' insieme")
        if not N:
            continue
        np_ = I.get("pagamenti", 12)
        fo = N["fonti"][0]
        fr = fo.get("frammenti", {})
        cifre = lambda t: [float(x.replace(" ", "").replace(".", "").replace(",", ".")) for x in re.findall(r"\d[\d .]*(?:,\d+)?", t)]
        if fo.get("http") != 200 or not fo["url"].startswith("https://") or not fo.get("controllato_il"):
            errori.append(f"47: {k}: fonte del valore successivo senza http 200, URL o data di lettura")
        if N["valore"] not in cifre(fr.get("art1", "")) or N["annuo"] not in cifre(fr.get("art3", "")):
            errori.append(f"47: {k}: valore o importo annuo diversi dai frammenti del decreto")
        if abs(N["valore"] * np_ - N["annuo"]) > 0.001:
            errori.append(f"47: {k}: importo annuo diverso da valore × {np_}")
        d_dal = date.fromisoformat(N["dal"])
        if f"{d_dal.day} de enero de {d_dal.year}" not in fr.get("vigore", "") or d_dal.month != 1 or N["anno"] != d_dal.year:
            errori.append(f"47: {k}: data di entrata in vigore diversa dal frammento")
        if N["valore"] == I["valore"] or fo["controllato_il"] > date.today().isoformat():
            errori.append(f"47: {k}: valore successivo uguale a quello di oggi o data di lettura nel futuro")
        if online and fr:
            try:
                raw = urllib.request.urlopen(urllib.request.Request(fo["url"], headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}),
                                             timeout=60).read().decode("utf-8", "replace")
                testo_f = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw)))
                for nome_fr, x in fr.items():
                    if x not in testo_f:
                        errori.append(f"47: {k}: frammento '{nome_fr}' non più presente nella fonte ufficiale {fo['url']}")
            except Exception as e:  # noqa: BLE001
                avviso(47, f"{fo['url']}: non riletta ({e})")
        dopo = giorno >= N["dal"]
        if (k in G.CAMBIATI) != dopo or G.IND[k]["valore"] != (N["valore"] if dopo else I["valore"]):
            errori.append(f"47: {k}: il motore non usa il valore giusto per la data {giorno}")
        fino, da = _data47((d_dal - timedelta(days=1)).isoformat()), _data47(N["dal"])
        fino_c, da_c = _corta47((d_dal - timedelta(days=1)).isoformat()), _corta47(N["dal"])
        attesa_cf = (f"<strong>Until {fino}:</strong> {_eur47(I['valore'])}" if dopo else f"<strong>From {da}:</strong> {_eur47(N['valore'])}")
        if attesa_cf not in come or fo["url"].replace("&", "&amp;") not in come:
            errori.append(f"47: How it works senza il valore {'precedente' if dopo else 'successivo'} di {k} o senza la fonte")
        for Pj in D["programmi"]:
            V = Pj["varianti"][0]
            if V["base"].get("indice") != k:
                continue
            n_uff += 1
            t = leggi(f"{Pj['slug']}/index.html")
            m = re.search(rf'<h2 id="from-{N["anno"]}">(.*?)</h2>(.*?)<p class="fonte">Both columns', t, re.S)
            if not m:
                errori.append(f"47: {Pj['slug']}: manca il blocco «Until / From»")
                continue
            tit_b, blocco = m.group(1), m.group(2)
            righe = []
            for val in (I["valore"], N["valore"]):
                main = round(val * V["fattore"] + 1e-9, 2)
                anno = round(main * np_ + 1e-9, 2)
                r = [val, main, anno, round(anno / 12 + 1e-9, 2)] if np_ != 12 else [val, main, anno]
                fam = V["famiglia"]
                r += [round(val * fam[c] + 1e-9, 2) for c in (("primo", "altri") if fam["tipo"] == "tutti" else ("adulto", "figlio") if fam["tipo"] == "per_eta" else ())]
                righe.append(r)
            for a, b in zip(*righe):
                if f'<td class="n">{_eur47(a)}</td><td class="n">{_eur47(b)}</td>' not in blocco:
                    errori.append(f"47: {Pj['slug']}: riga {_eur47(a)} / {_eur47(b)} assente dalla tabella «Until / From»")
            if blocco.count('<tr><th scope="row"') != len(righe[0]):
                errori.append(f"47: {Pj['slug']}: righe della tabella diverse dalle attese ({len(righe[0])})")
            if f"Until {fino_c}</th>" not in blocco or f"From {da_c}</th>" not in blocco:
                errori.append(f"47: {Pj['slug']}: intestazioni della tabella senza le due date in forma corta")
            # 13/12/2026 (revisione): a 390 px la colonna del 2027 usciva dallo schermo: tabella compatta, intestazioni corte e celle che vanno a capo
            if '<div class="tab compatta"><table id="t-cambio">' not in blocco or blocco.count('style="white-space:normal') != 3 + len(righe[0]):
                errori.append(f"47: {Pj['slug']}: la tabella «Until / From» non è compatta o ha celle che non vanno a capo")
            if max(len(x) for x in re.findall(r'<th scope="col"[^>]*>([^<]*)</th>', blocco)) > 17:
                errori.append(f"47: {Pj['slug']}: intestazione della tabella «Until / From» oltre 17 caratteri")
            # nessuna promessa di un cambio automatico: la pagina dice solo fino a quando vale la cifra
            if re.search(r"switch(es)? to", blocco) or re.search(r"switch(es)? to", come):
                errori.append(f"47: {Pj['slug']} o How it works: promessa di un cambio automatico («switches to»)")
            sup = re.search(r'<section class="card summary".*?</section>', t, re.S).group(0)
            riga_hero = f'<a href="#from-{N["anno"]}">From {da}: {_eur47(righe[1][1])} '
            if (riga_hero in sup) == dopo:
                errori.append(f"47: {Pj['slug']}: riga «From {da}» nel riquadro in alto {'ancora presente dopo il cambio' if dopo else 'assente'}")
            if fo["url"].replace("&", "&amp;") not in blocco or f"read on {_data47(fo['controllato_il'])}" not in blocco:
                errori.append(f"47: {Pj['slug']}: fonte o data di lettura assenti dal blocco")
            if ("what changed on" in tit_b) != dopo or (f"from {da}" in tit_b) == dopo:
                errori.append(f"47: {Pj['slug']}: titolo del blocco non coerente con la data {giorno}")
            ora, altra = (righe[1], righe[0]) if dopo else (righe[0], righe[1])
            cifra = re.search(r'<p class="cifra">.*?</p>', t, re.S).group(0)
            titolo = re.search(r"<title>(.*?)</title>", t, re.S).group(1)
            descr = re.search(r'<meta name="description" content="(.*?)">', t, re.S).group(1)
            if f"<strong>{_eur47(ora[1])}</strong>" not in cifra or _eur47(altra[1]) in cifra:
                errori.append(f"47: {Pj['slug']}: la cifra principale non è quella in vigore alla data {giorno}")
            anno_tit = N["anno"] if dopo else G.ANNO
            if str(anno_tit) not in titolo or _eur47(ora[2]) not in titolo + descr or _eur47(altra[2]) in titolo + descr:
                errori.append(f"47: {Pj['slug']}: titolo o descrizione senza l'anno {anno_tit} e la cifra in vigore")
            dv = json.loads(re.search(r'<script type="application/json" id="dati-visti">(.*?)</script>', t, re.S).group(1).replace("<\\/", "</"))
            if dv["indici"][k]["valore"] != (N["valore"] if dopo else I["valore"]):
                errori.append(f"47: {Pj['slug']}: il calcolatore non usa il valore in vigore alla data {giorno}")
    # proposte: solo nel riquadro «not yet official»
    for Pj in D["programmi"]:
        X = Pj.get("proposta")
        attesi = []
        if X:
            attesi = [round(X["base"]["valore"] * X["fattori"][V["id"]] + 1e-9, 2) for V in Pj["varianti"] if V["id"] in X["fattori"]]
            if len(attesi) != len(Pj["varianti"]):
                errori.append(f"47: {Pj['slug']}: proposta senza un fattore per ogni categoria")
        else:
            for V in Pj["varianti"]:
                k = V["base"].get("indice")
                if k and D["indici"][k].get("proposta"):
                    X = D["indici"][k]["proposta"]
                    attesi.append(round(X["valore"] * V["fattore"] + 1e-9, 2))
                    fam = V["famiglia"]
                    if fam["tipo"] == "per_eta":
                        attesi += [round(X["valore"] * fam["adulto"] + 1e-9, 2), round(X["valore"] * fam["figlio"] + 1e-9, 2)]
        t = leggi(f"{Pj['slug']}/index.html")
        if not X:
            if 'id="proposed-' in t:
                errori.append(f"47: {Pj['slug']}: riquadro di una proposta senza dati")
            continue
        n_prop += 1
        m = re.search(rf'<h2 id="proposed-{X["anno"]}">.*?</h2><div class="indice">.*?</div>', t, re.S)
        if not m:
            errori.append(f"47: {Pj['slug']}: manca il riquadro della proposta")
            continue
        b = m.group(0)
        passato = giorno >= X["dal"]
        frase = (f"we have not yet read the official {X['anno']} text" if passato else
                 "Until an official text is published, the only official amount is the one on this page")
        if "not yet official" not in b or frase not in b or ("would be from" in b) or (passato and "Status when we last read the sources:" not in b):
            errori.append(f"47: {Pj['slug']}: il riquadro non dice che la cifra non è ufficiale (o usa il tempo sbagliato per la data {giorno})")
        if f"<strong>{X.get('etichetta', 'Proposed')}, not yet official</strong>" not in b and not passato:
            errori.append(f"47: {Pj['slug']}: etichetta del riquadro diversa da «{X.get('etichetta', 'Proposed')}, not yet official»")
        if re.search(r": [^.<]*: <strong>", b):
            errori.append(f"47: {Pj['slug']}: doppi due punti nell'elenco degli importi proposti")
        for f_ in X["fonti"]:
            if f_.get("http") != 200 or f_["url"].replace("&", "&amp;") not in b or f"read on {_data47(f_['controllato_il'])}" not in b:
                errori.append(f"47: {Pj['slug']}: fonte della proposta assente, non letta o senza data: {f_['url']}")
        fuori = re.sub(r"<script\b.*?</script>", "", t.replace(b, ""), flags=re.S)
        for v in attesi:
            if f"<strong>{_eur47(v)}</strong>" not in b:
                errori.append(f"47: {Pj['slug']}: importo proposto {_eur47(v)} assente dal riquadro")
            if re.search(re.escape(_eur47(v)) + r"(?![\d.,]*\d)", fuori):
                errori.append(f"47: {Pj['slug']}: l'importo proposto {_eur47(v)} compare fuori dal riquadro «not yet official»")
        dv = re.search(r'<script type="application/json" id="dati-visti">(.*?)</script>', t, re.S).group(1)
        if '"proposta"' in dv or '"prossimo"' in dv:
            errori.append(f"47: {Pj['slug']}: proposta o valore successivo dentro i dati del calcolatore")
    # pagine in spagnolo e portoghese sul visto spagnolo per nomadi digitali: riga datata con lo SMI successivo (200%, 75%, 25% ricalcolati
    # qui) e, accanto, le cifre dell'altro periodo; il tempo della frase segue la data di generazione come la pagina inglese
    S_ = D["indici"]["es_smi"]
    N_ = S_.get("prossimo")
    if N_:
        dopo_ = G.GIORNO_INDICI.isoformat() >= N_["dal"]
        for rel in sorted(str(p.relative_to(SITO)) for l_ in ("es/visados", "pt/vistos") for p in (SITO / l_).rglob("index.html")):
            t = (SITO / rel).read_text(encoding="utf-8")
            spagna_nd = rel.count("/") == 2 or "nomad" in rel and "espan" in rel
            m_ = re.search(rf'<p class="small" id="smi-{N_["anno"]}">(.*?)</p>', t, re.S)
            if not spagna_nd:
                if m_:
                    errori.append(f"47: {rel}: riga sullo SMI {N_['anno']} in una pagina che non riguarda il visto spagnolo per nomadi")
                continue
            l_ = rel.split("/")[0]
            cifre = [_soldi_v(x, "EUR", l_) for v in (N_["valore"], S_["valore"]) for x in (v * 2, v * 0.75, v * 0.25)] + [_soldi_v(N_["valore"], "EUR", l_)]
            if not m_ or any(c not in html.unescape(m_.group(1)) for c in cifre) or N_["fonti"][0]["url"] not in html.unescape(m_.group(1)) \
                    or N_["decreto_es"] not in m_.group(1):
                errori.append(f"47: {rel}: riga datata sullo SMI {N_['anno']} assente, senza fonte o con cifre diverse dal ricalcolo")
            elif (("serán" in m_.group(1) or "serão" in m_.group(1) or "será" in m_.group(1)) == dopo_):
                errori.append(f"47: {rel}: riga sullo SMI {N_['anno']} con il tempo sbagliato per la data di generazione")
    # 28/12/2026: cifre nuove ufficiali scritte nelle varianti (campo 'nuovo'): riquadro con tutte le cifre e le fonti lette,
    # calcolatore con la cifra in vigore alla data di generazione, nessuna riga «not yet official»
    for Pj in D["programmi"]:
        N = Pj.get("nuovo")
        t = leggi(f"{Pj['slug']}/index.html")
        if not N:
            if 'id="new-' in t:
                errori.append(f"47: {Pj['slug']}: riquadro delle cifre nuove senza dati")
            continue
        m = re.search(rf'<h2 id="new-{N["anno"]}">.*?</h2><div class="indice">.*?</table></div>.*?</div>', t, re.S)
        if not m:
            errori.append(f"47: {Pj['slug']}: manca il riquadro delle cifre {N['anno']}")
            continue
        b = m.group(0)
        dopo = giorno >= N["dal"]
        if set(N["varianti"]) != {V["id"] for V in Pj["varianti"]}:
            errori.append(f"47: {Pj['slug']}: cifre nuove senza una cifra per ogni categoria")
        for V in Pj["varianti"]:
            if f'<td class="n">{_eur47(N["varianti"][V["id"]]["valore"])}</td>' not in b:
                errori.append(f"47: {Pj['slug']}: cifra {N['anno']} di «{V['id']}» assente dal riquadro")
        if ("Since " if dopo else "From ") not in b or "not yet official" in b or "proposed" in b.lower():
            errori.append(f"47: {Pj['slug']}: riquadro delle cifre {N['anno']} con il tempo sbagliato per la data {giorno} o detto come proposta")
        for f_ in N["fonti"]:
            if f_.get("http") != 200 or f_["url"].replace("&", "&amp;") not in b or f"read on {_data47(f_['controllato_il'])}" not in b:
                errori.append(f"47: {Pj['slug']}: fonte delle cifre {N['anno']} assente, non letta o senza data: {f_['url']}")
        tit = re.search(r"<title>(.*?)</title>", t, re.S).group(1)
        if str(N["anno"] if dopo else N["anno"] - 1) not in tit or (dopo and str(N["anno"] - 1) in tit) or (not dopo and str(N["anno"]) in tit):
            errori.append(f"47: {Pj['slug']}: titolo con l'anno sbagliato per la data {giorno}: {tit}")
        vecchie = [_eur47(V["base"]["valore"]) for V in Pj["varianti"]]
        if dopo:
            for altra in ("how-it-works/index.html", "work-visa-salary-thresholds/index.html", "index.html"):
                tx = re.sub(r"<script\b.*?</script>", "", leggi(altra), flags=re.S)
                for v_ in vecchie:
                    if re.search(re.escape(v_) + r"(?![\d.,]*\d)", tx):
                        errori.append(f"47: {altra}: cifra {N['anno'] - 1} {v_} di {Pj['slug']} ancora presente dopo il cambio")
        dv = json.loads(re.search(r'<script type="application/json" id="dati-visti">(.*?)</script>', t, re.S).group(1).replace("<\\/", "</"))
        pj = next((x for x in dv["programmi"] if x["slug"] == Pj["slug"]), None) if isinstance(dv.get("programmi"), list) else None
        if pj:
            for V in pj["varianti"]:
                atteso = N["varianti"][V["id"]]["valore"] if dopo else Pj["varianti"][[x["id"] for x in Pj["varianti"]].index(V["id"])]["base"]["valore"]
                if V["base"]["valore"] != atteso:
                    errori.append(f"47: {Pj['slug']}: il calcolatore non usa la cifra in vigore alla data {giorno} per «{V['id']}»")
    if not n_uff or not n_prop:
        errori.append("47: nessun programma con cifre 2027 ufficiali o proposte (atteso almeno uno dal 13/12/2026)")
    return errori, n_uff, n_prop


def leggi(rel):
    return (SITO / rel).read_text(encoding="utf-8")


_RE_FAQ_V = re.compile(r'<h2>(?:Questions people ask|Preguntas frecuentes|Perguntas frequentes)</h2>\s*<div class="testo">((?:(?!</div>).)*)</div>', re.S)


def domande_visibili(t):
    """29/12/2026: il FAQPage non si scrive più; le domande si contano nel blocco visibile (un <h3> per domanda)."""
    m = _RE_FAQ_V.search(t)
    return len(re.findall(r"<h3>", m.group(1))) if m else 0


def senza_aff(testo):
    """26/11/2026 (audit AdSense, criterio 5): pagina in indice rimasta senza lo script AdSense (poche parole proprie o pagina di
    servizio). genera.py le toglie anche i riquadri di affiliazione: i controlli dei riquadri qui non li chiedono (il controllo 34
    chiede che non ci siano)."""
    if G.MON.SEGNO_SENZA_ADSENSE in testo and 'content="noindex' not in testo:
        return True
    m = re.search(r'<meta property="og:url" content="([^"]*)"', testo)   # 4/12/2026: anche le pagine uscite con lo sfoltimento
    return bool(m) and m.group(1)[len(G.URL_SITO) + 1:] in SFOLTITE_V


# 5/12/2026 (studio AdSense, V5 e criterio 5 della sez. 8), regola riscritta qui e non letta da genera.py: un riquadro di affiliazione
# resta solo se la pagina ha almeno SOGLIA_AFF parole proprie (misura indipendente del cancello) e il prodotto serve la pagina.
SOGLIA_AFF, TETTO_PAGINE_AFF = 200, 0.30
AFF_SOLO_INDICE_E_LIVELLI = re.compile(r"uk-english-test/(?:[abc][12]-[a-z0-9-]+/)?")


def prova_hs_v():
    """28/12/2026: pagine della prova HelloSafe sulle pagine Paese dei rifiuti, lette qui da dati/affiliati.json (non da genera.py):
    {"visa-refusal-rates/<slug>/": countryResidence o None}; vuoto se _hellosafe.attivo o prova_rifiuti.attiva sono spenti."""
    hs = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8")).get("_hellosafe", {})
    pr = hs.get("prova_rifiuti", {})
    if not (hs.get("attivo") and hs.get("ref") and pr.get("attiva")):
        return {}
    return {f"visa-refusal-rates/{x['slug']}/": x.get("countryResidence") for x in pr.get("pagine", [])}


def aff_tolto(rel_p, id_box):
    """True se la pagina rel_p non deve avere il riquadro id_box (V5): fuori tema, o pagina sotto SOGLIA_AFF parole proprie."""
    if cancello_indipendente()[1].get(rel_p, 0) < SOGLIA_AFF:
        return True
    if id_box == "aff-hsr-h":                          # 28/12/2026: HelloSafe sui rifiuti solo nelle pagine della prova (controllo 51)
        return rel_p not in prova_hs_v()
    if id_box in ("aff-r-h", "aff-d-h", "aff-m-h"):   # SafetyWing su rifiuti, DTV e Messico: l'assicurazione non è l'argomento (o non è richiesta)
        return True
    if id_box == "aff-wise-h":                         # Wise: non sulle statistiche «Who moved where»
        return rel_p.startswith("moved-to/")
    if id_box == "aff-i-h" and rel_p.startswith("uk-english-test/"):   # italki: solo indice e pagine dei livelli
        return not AFF_SOLO_INDICE_E_LIVELLI.fullmatch(rel_p)
    if id_box == "aff-al-h":                           # 29/12/2026: codice fiscale non sull'elenco dei Paesi poveri (tetto del 30% dopo l'unione dei council)
        return rel_p == "study-in-italy/particularly-poor-countries/"
    return False


def controlla_affiliazioni_v5():
    """46. Affiliazioni solo dove il prodotto serve la pagina: nessun riquadro fuori tema o sotto SOGLIA_AFF parole proprie, ogni link
    rel="sponsored" dentro un riquadro aff-r con l'etichetta Affiliate, pagine con affiliazioni entro TETTO_PAGINE_AFF delle pagine in
    indice (ma non zero: i riquadri in tema devono esserci), costanti di genera.py uguali a queste, privacy coerente."""
    errori, con, per_id = [], set(), {}
    if (G.MIN_PAROLE_PROPRIE_AFF, G.MAX_QUOTA_PAGINE_AFF) != (SOGLIA_AFF, TETTO_PAGINE_AFF) or set(G.AFF_FUORI_TEMA) != {"aff-r-h", "aff-d-h", "aff-m-h", "aff-wise-h", "aff-i-h", "aff-al-h"}:
        errori.append("46: soglia, tetto o famiglie fuori tema di genera.py diversi da quelli del controllo")
    pagine = 0
    for f in sorted(SITO.rglob("*.html")):
        if re.fullmatch(r"google[0-9a-f]+\.html", f.name):
            continue
        r = f.relative_to(SITO).as_posix()
        p = r[:-len("index.html")] if r.endswith("index.html") else r
        t = f.read_text(encoding="utf-8")
        pagine += 'content="noindex' not in t
        box = re.findall(r'<section class="card aff-r"(?: aria-labelledby="([a-z0-9-]+)")?>(.*?)</section>', t, re.S)
        fuori = re.sub(r'<section class="card aff-r".*?</section>', "", t, flags=re.S)
        if re.search(r'rel="[^"]*sponsored', fuori):
            errori.append(f"46: {p}: link di affiliazione fuori da un riquadro aff-r")
        for i, b in box:
            if 'rel="' in b and "sponsored" in b:
                con.add(p)
                per_id[i] = per_id.get(i, 0) + 1
                if '<span class="aff-tag">' not in b:   # Affiliate (en), Afiliado (es, pt)
                    errori.append(f"46: {p}: riquadro {i} senza l'etichetta Affiliate")
            if aff_tolto(p, i):
                errori.append(f"46: {p}: riquadro {i or 'senza id'} fuori tema o su una pagina con meno di {SOGLIA_AFF} parole proprie")
    if not 30 <= len(con) <= TETTO_PAGINE_AFF * pagine:
        errori.append(f"46: {len(con)} pagine con affiliazioni su {pagine} in indice (attese tra 30 e il {TETTO_PAGINE_AFF:.0%})")
    if any(p.startswith(("visa-refusal-rates/", "moved-to/", "australian-citizenship-ceremony-wait-times/")) and p not in prova_hs_v() for p in con):
        errori.append("46: affiliazioni su pagine di statistiche (rifiuti, trasferimenti, cerimonie)")
    priv = (SITO / "privacy.html").read_text(encoding="utf-8")
    if "on the visa refusal" in priv or "Who moved where and" in priv or "Mexico residency pages. Buying" in priv:
        errori.append("46: la privacy dice ancora che ci sono affiliazioni sulle pagine dei rifiuti, dei trasferimenti o del Messico (SafetyWing)")
    return errori, {"pagine": len(con), "in_indice": pagine, "per_id": per_id}


def senza_aff_p(rel_p):
    f = SITO / (rel_p if rel_p.endswith(".html") else rel_p + "index.html")
    return f.is_file() and senza_aff(f.read_text(encoding="utf-8"))


def sitemap_completa():
    """Testo di tutte le sitemap elencate nell'indice sitemap.xml, una dopo l'altra (dal 25/11/2026 sitemap.xml è un indice).
    I controlli cercano <loc>URL</loc> qui dentro; la sitemap dei vecchi indirizzi non è nell'indice e non entra."""
    indice = (SITO / "sitemap.xml").read_text(encoding="utf-8")
    if "<sitemapindex" not in indice:
        return indice
    return "".join((SITO / u.rsplit("/", 1)[1]).read_text(encoding="utf-8") for u in re.findall(r"<sitemap><loc>([^<]+)</loc>", indice))


def controlla_recupero():
    """42. Sitemap a indice, sitemap dei vecchi indirizzi, blocchi «Most used», nessun link dalla home a pagine noindex tranne le pagine
    uscite con lo sfoltimento del 4/12 (contate e stampate)."""
    import xml.etree.ElementTree as ET
    from datetime import date
    errori = []
    NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    # --- indice e file per sezione
    radice = ET.parse(SITO / "sitemap.xml").getroot()
    if radice.tag != NS + "sitemapindex":
        errori.append("42: sitemap.xml non è un indice")
    visti, n_file = {}, 0
    for s in radice.findall(NS + "sitemap"):
        loc, lm = s.find(NS + "loc").text, s.find(NS + "lastmod").text
        nome = loc.rsplit("/", 1)[1]
        n_file += 1
        if not loc.startswith(G.URL_SITO + "/sitemap-") or not (SITO / nome).is_file() or nome == G.SITEMAP_VECCHI:
            errori.append(f"42: voce dell'indice non valida: {loc}")
            continue
        figlio = ET.parse(SITO / nome).getroot()
        voci = [(u.find(NS + "loc").text, u.find(NS + "lastmod").text) for u in figlio.findall(NS + "url")]
        if figlio.tag != NS + "urlset" or not voci or max(d for _, d in voci) != lm:
            errori.append(f"42: {nome}: vuota, non urlset o lastmod dell'indice diverso dalla data più recente")
        for u, _ in voci:
            if u in visti:
                errori.append(f"42: {u} in due sitemap ({visti[u]} e {nome})")
            visti[u] = nome
            sez = u[len(G.URL_SITO) + 1:].split("/")[0] if "/" in u[len(G.URL_SITO) + 1:] else ""
            if nome != G.SITEMAP_ALTRE and nome != f"sitemap-{sez}.xml":
                errori.append(f"42: {u} nel file sbagliato ({nome})")
    in_indice = set()
    for f in SITO.rglob("*.html"):
        r = f.relative_to(SITO).as_posix()
        if r != "404.html" and 'name="robots" content="noindex' not in f.read_text(encoding="utf-8"):
            in_indice.add(G.URL_SITO + "/" + (r[:-len("index.html")] if r.endswith("index.html") else r))
    in_indice -= {G.URL_SITO + "/" + p.name for p in SITO.glob("google*.html")}
    if set(visti) != in_indice:
        errori.append(f"42: URL delle sitemap diversi dalle pagine in indice ({len(set(visti) ^ in_indice)} differenze, es. {sorted(set(visti) ^ in_indice)[:3]})")
    robots = (SITO / "robots.txt").read_text(encoding="utf-8")
    if robots.count("Sitemap:") != 1 or f"Sitemap: {G.URL_SITO}/sitemap.xml" not in robots:
        errori.append("42: robots.txt deve indicare solo sitemap.xml")
    # --- vecchi indirizzi
    V = json.loads((G.DATI / "vecchi_indirizzi.json").read_text(encoding="utf-8"))
    vecchi = [u.find(NS + "loc").text for u in ET.parse(SITO / G.SITEMAP_VECCHI).getroot().findall(NS + "url")]
    attesi = [f'{V["host"]}/{p}' for p in V["percorsi"] if (SITO / (p if p.endswith(".html") else p + "index.html")).is_file() and p not in SOTTILI_V]
    if vecchi != attesi or len(vecchi) != len(set(vecchi)) or not vecchi:
        errori.append(f"42: {G.SITEMAP_VECCHI}: {len(vecchi)} indirizzi, attesi {len(attesi)}")
    if any(not u.startswith("https://visa-income-checker.netlify.app/") for u in vecchi):
        errori.append(f"42: {G.SITEMAP_VECCHI} contiene indirizzi che non sono del vecchio host")
    if date.today() > date(2027, 2, 28):   # file temporaneo: promemoria, non errore
        avviso(42, f"{G.SITEMAP_VECCHI} è online da più di tre mesi: se la proprietà vecchia in Search Console è a circa 0 pagine indicizzate, toglierla (NOTE.md, 25/11/2026)")
    if G.SITEMAP_VECCHI in robots or G.SITEMAP_VECCHI in (SITO / "sitemap.xml").read_text(encoding="utf-8"):
        errori.append(f"42: {G.SITEMAP_VECCHI} non deve stare in robots.txt né nell'indice")
    # --- blocchi «Most used»
    P = json.loads((G.DATI / "piu_usate.json").read_text(encoding="utf-8"))["visite"]
    sez = {}
    for p, n in P.items():
        if p.count("/") >= 2 and n >= 2 and p not in SOTTILI_V and not tolta(p):   # 29/12/2026: senza le pagine tolte; 15/12/2026: le pagine sottili fuori indice non contano e non sono nel blocco
            sez.setdefault(p.split("/")[0] + "/", []).append(p)
    attese = {""} | {s for s, l in sez.items() if len([p for p in l if p != s]) >= 5}
    if attese != {""} | G.indici_piu_usate():
        errori.append(f"42: indici con il blocco diversi da quelli ricalcolati: {sorted(attese ^ ({''} | G.indici_piu_usate()))}")

    def h1_testi(p):
        t = leggi(p + "index.html" if not p.endswith(".html") else p)
        h = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)
        a = re.search(r'<span class="h1-a">(.*?)</span>', h, re.S)
        pulisci = lambda x: " ".join(html.unescape(re.sub(r"<[^>]+>", "", x)).split())
        return {pulisci(h), pulisci(a.group(1)) if a else pulisci(h)}

    n_blocchi = n_link = 0
    for f in SITO.rglob("*.html"):
        r = f.relative_to(SITO).as_posix()
        p = r[:-len("index.html")] if r.endswith("index.html") else r
        t = f.read_text(encoding="utf-8")
        blocchi = re.findall(r"<!--piu-usate-->(.*?)<!--/piu-usate-->", t, re.S)
        if p not in attese:
            if blocchi or 'class="piu"' in t:
                errori.append(f"42: blocco «Most used» in una pagina non attesa: {p}")
            continue
        if len(blocchi) != 1 or t.count('class="piu"') != 1 or not blocchi[0]:
            errori.append(f"42: {p or 'home'}: blocco «Most used» mancante, vuoto o doppio")
            continue
        n_blocchi += 1
        link = re.findall(r'<li><a href="([^"]+)"[^>]*>(.*?)</a></li>', blocchi[0])
        if not (len(link) == G.N_PIU_HOME if p == "" else 5 <= len(link) <= 8) or len(link) != blocchi[0].count("<li>"):
            errori.append(f"42: {p or 'home'}: {len(link)} link nel blocco")
        base = "../" * p.count("/")
        arrivi = []
        for h, testo in link:
            n_link += 1
            d = h[len(base):] if base and h.startswith(base) else h
            arrivi.append(d)
            if f"{G.URL_SITO}/{d}" not in visti or d == p:
                errori.append(f"42: {p or 'home'}: link del blocco a una pagina fuori sitemap: {h}")
            elif " ".join(html.unescape(testo).split()) not in h1_testi(d):
                errori.append(f"42: {p or 'home'}: testo del link diverso dall'H1 di {d}: {testo}")
            if p and not d.startswith(p):
                errori.append(f"42: {p}: link a un'altra sezione: {d}")
        # 26/11/2026: la home elenca solo pagine che passano il cancello della pubblicità (misura rifatta da cancello_indipendente)
        sotto_cancello = cancello_indipendente()[2]
        if p == "":
            for d in arrivi:
                if d in sotto_cancello:
                    errori.append(f"42: home: «Most used pages» linka una pagina sotto il cancello della pubblicità: {d}")
        ordine = sorted((x for x in P if x and x.startswith(p) and x != p and f"{G.URL_SITO}/{x}" in visti and (p == "" or P[x] >= 2)
                         and not (p == "" and x in sotto_cancello)), key=lambda x: (-P[x], x))[:len(arrivi)]
        if arrivi != ordine:
            errori.append(f"42: {p or 'home'}: i link non sono le pagine più visitate, nell'ordine di dati/piu_usate.json")
        # l'impronta del lastmod non deve dipendere dal blocco
        if G.impronta_contenuto(t) != G.impronta_contenuto(t.replace(blocchi[0], "")):
            errori.append(f"42: {p or 'home'}: il blocco entra nell'impronta del lastmod")
    if n_blocchi != len(attese):
        errori.append(f"42: {n_blocchi} blocchi «Most used», attesi {len(attese)}")
    # --- la home non linka pagine noindex
    home = leggi("index.html")
    n_sf = 0   # link della home ammessi verso pagine uscite con lo sfoltimento (stampati nel riepilogo)
    for h in sorted(set(re.findall(r'<a\b[^>]*\bhref="([^"#?:]*)"', home))):
        d = SITO / h / "index.html" if (h.endswith("/") or h == "") else SITO / h
        # 4/12/2026: i link verso le pagine uscite con lo sfoltimento restano (regola dello sfoltimento: nessun link interno tolto)
        if d.is_file() and 'name="robots" content="noindex' in d.read_text(encoding="utf-8") and h not in SFOLTITE_V:
            errori.append(f"42: la home linka una pagina noindex: {h}")
        n_sf += d.is_file() and h in SFOLTITE_V
    return errori, n_file, len(visti), len(vecchi), n_blocchi, n_link, n_sf


def controlla_contenuti():
    """Correzioni della revisione indipendente del 10/10/2026: devono restare."""
    errori = []
    tutto = "\n".join(f.read_text(encoding="utf-8") for f in SITO.rglob("*.html"))
    def deve(cond, msg):
        if not cond:
            errori.append(msg)
    es = leggi("spain-digital-nomad-visa/index.html")
    # 13/12/2026: dal giorno del cambio (SMI 2027) la cifra principale è quella nuova; l'altra resta nella tabella «Until / From» (controllo 48)
    m_es, m12_es, smi_es = ("€2,572", "€3,000.67", "€1,286") if "es_smi" in G.CAMBIATI else ("€2,442", "€2,849", "€1,221")
    cifra_es = re.search(r'<p class="cifra">.*?</p>', es, re.S)
    deve(cifra_es and f"{m_es}</strong> a month × 14 payments" in cifra_es.group(0) and f"{m12_es} a month if spread over 12 payments" in cifra_es.group(0),
         f"ES: manca la forma ufficiale {m_es} × 14 con l'equivalente su 12 nella cifra principale")
    deve("consulados/buenosaires" in es.lower() and "HANOI" in es, "ES: mancano le fonti dei consolati (Buenos Aires, Hanoi)")
    deve(f"{smi_es} a month × 14 payments" in es, f"ES: SMI non indicato come {smi_es} × 14")
    # dal 30/10/2026 le pagine dei centri SELT (uk-english-test/chile/) nominano Santiago come città dell'elenco ufficiale: esclusa
    # dal 30/10/2026 anche l'elenco delle sedi thailandesi (thailand-dtv-visa/) nomina l'ambasciata a Santiago del Cile: esclusa
    # dal 4/11/2026 anche i visti di lunga durata per nazionalità (es/visados/, pt/vistos/) citano il listino del Consolato di Spagna a Santiago del Cile: esclusi
    senza_selt = "\n".join(f.read_text(encoding="utf-8") for f in SITO.rglob("*.html")
                            if "uk-english-test" not in f.parts and "thailand-dtv-visa" not in f.parts and "visados" not in f.parts and "vistos" not in f.parts)
    deve("Santiago" not in senza_selt, "Attribuzione a Santiago del Cile ancora presente")
    deve("not €2,762" not in tutto and "not €3,295" not in tutto, "Frase 'not €…' ancora in home")
    # 29/12/2026 (audit, punto 7): nessun FAQPage sul sito; domande visibili solo negli indici di sezione (primo livello, es/visados/, pt/vistos/),
    # per ora anche nelle pagine con visite da Google dopo dicembre (G.FAQ_VISITATE: decisione nel lotto dopo)
    con_faq_ld = sorted(str(f.relative_to(SITO)) for f in SITO.rglob("*.html") if '"FAQPage"' in f.read_text(encoding="utf-8"))
    deve(not con_faq_ld, f"FAQPage ancora presente: {con_faq_ld[:5]}")
    for f in SITO.rglob("index.html"):
        rel_ = str(f.parent.relative_to(SITO)) + "/"
        if rel_.count("/") >= 2 and rel_ not in ("es/visados/", "pt/vistos/") and not G.faq_visitata(rel_):
            tf = f.read_text(encoding="utf-8")
            if 'content="noindex' not in tf and domande_visibili(tf):
                deve(False, f"domande visibili in una pagina sotto l'indice di sezione: {rel_}")
    it = leggi("italy-digital-nomad-visa/index.html")
    # 29/12/2026: la pagina del consolato di Boston che escludeva il reddito passivo risponde 404; la pagina nuova non lo dice più: la frase
    # non deve tornare, la fonte nuova sì (e mai l'indirizzo morto)
    deve("passive income such as social security, rents or stocks is not considered" not in it
         and "consboston.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/visti/digital-nomads-visa-self-employment/" in it
         and "digital-nomad-remote-worker" not in tutto, "IT: regola sul reddito passivo ancora presente, fonte nuova di Boston assente o indirizzo morto ancora linkato")
    pt = leggi("portugal-d8-digital-nomad-visa/index.html")
    deve("How much for a family" not in pt and "does not say how this combines" in pt, "PT D8: righe familiari ancora presenti o nota mancante")
    uk = leggi("uk-skilled-worker-visa/index.html")
    deve("£37,500" in uk and "70% to 90% of the going rate" in uk and "100% of the going rate" in uk and "We do not give a yes/no" in uk, "UK SW: condizioni del going rate mancanti")
    sp = leggi("uk-spouse-visa/index.html")
    deve("There is no income requirement" not in sp and "without relying on additional public funds" in sp, "UK coniuge: frase sui sussidi non corretta")
    deve("Couple (combined income)" in sp and "pre-settled status" in sp, "UK coniuge: etichetta di coppia o pre-settled mancanti")
    nf = leggi("404.html")
    hrefs = re.findall(r'href="([^"]+)"', nf)
    rel_rotti = [h for h in hrefs if not h.startswith(("/", "http", "data:", "#", "mailto:"))]
    deve(not rel_rotti, f"404: link relativi {rel_rotti[:3]}")
    deve('rel="canonical"' not in nf, "404: canonical da togliere (pagina noindex)")
    wk = leggi("work-visa-salary-thresholds/index.html")
    tb = re.search(r"<tbody>.*?</tbody>", wk, re.S).group(0)
    deve("spouse" not in tb.lower(), "Lavoro: righe del visto coniuge ancora nella tabella")
    deve("8% holiday allowance" in wk, "Lavoro: nota olandese mancante")
    deve("latest European Central Bank reference rates" in leggi("index.html") and "today's European Central Bank" not in tutto, "Home: 'today's ECB rates' da correggere")
    deve("IT specialists" in leggi("germany-eu-blue-card/index.html"), "DE: specialisti IT mancanti nella soglia ridotta")
    deve("at least one year earlier" in es, "ES: regola dell'azienda con almeno un anno mancante")
    deve("child born in Hungary" in leggi("hungary-white-card/index.html"), "HU: eccezione del figlio nato in Ungheria mancante")
    deve("podaci.dzs.hr" in leggi("croatia-digital-nomad-visa/index.html"), "HR: fonte DZS mancante")
    for s in ("netherlands-highly-skilled-migrant", "netherlands-eu-blue-card"):
        deve("8% holiday allowance" in leggi(f"{s}/index.html"), f"{s}: nota sull'indennità di ferie mancante")
    zeri = re.findall(r"(?:[€£]|\b[A-Z]{3} )\d[\d,]*\.00\b", tutto)
    deve(not zeri, f"Importi interi ancora con '.00': {sorted(set(zeri))[:5]}")
    deve('function soldi(v,c){var t=grp(v,DEC[c]===0?0:2);if(t.slice(-3)===\'.00\')t=t.slice(0,-3);' in es, "JS: soldi() non toglie '.00' dagli importi interi")
    deve('name="pagamenti"' in es, "Calcolatore: scelta 12/13/14 mensilità mancante")
    # 5/12/2026: i cambi dal vivo stanno su questo sito (sito/cambi-bce.json), non più su GitHub nella cartella di Italy Strikes (sito chiuso)
    deve('"url_cambi":"/cambi-bce.json"' in es, "URL dei cambi dal vivo non aggiornato")
    deve("raw.githubusercontent.com" not in tutto and "italystrikes" not in tutto, "Le pagine leggono ancora un file da GitHub o di Italy Strikes")
    try:
        cl = json.loads((SITO / "cambi-bce.json").read_text(encoding="utf-8"))
        cr = json.loads((SITO.parent / "dati" / "cambi.json").read_text(encoding="utf-8"))
        deve(cl.get("base") == "EUR" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", cl.get("data", "")) and cl["data"] >= cr["data"]
             and all(isinstance(cl["tassi"].get(x), float) and cl["tassi"][x] > 0 for x in ("USD", "GBP", "CAD", "AUD", "PHP", "INR"))
             and set(cr["tassi"]) <= set(cl["tassi"]), "sito/cambi-bce.json: data più vecchia della riserva o valute mancanti")
    except (OSError, ValueError, KeyError) as e:
        deve(False, f"sito/cambi-bce.json mancante o illeggibile: {e}")
    return errori


class Link(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.href.append(v)


def controlla_link():
    errori = []
    pagine = list(SITO.rglob("*.html"))
    for f in pagine:
        p = Link()
        p.feed(f.read_text(encoding="utf-8"))
        for h in p.href:
            if h.startswith(("http://", "https://", "mailto:", "data:", "#", "javascript:")):
                continue
            h = h.split("#")[0].split("?")[0]
            if not h:
                continue
            dest = (SITO / h.lstrip("/")) if h.startswith("/") else (f.parent / h)
            dest = dest.resolve()
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.exists():
                errori.append(f"LINK ROTTO in {f.relative_to(SITO)}: {h}")
    return errori, len(pagine)


def controlla_fonti():
    errori = []
    for p in G.PROG:
        t = (SITO / p["slug"] / "index.html").read_text(encoding="utf-8")
        f = p["fonti"][0]
        blocco = re.search(r'<p class="cifra">.*?</section>', t, re.S)
        if not blocco or f["url"].replace("&", "&amp;") not in blocco.group(0) or "checked on " + G.data_lunga(f["controllato_il"]) not in blocco.group(0):
            errori.append(f"{p['slug']}: fonte o data mancanti sotto la cifra principale")
        if t.count("checked on") < 2:
            errori.append(f"{p['slug']}: date dei controlli mancanti")
    return errori


# Parole vietate scritte al contrario, così questo file non le contiene in chiaro.
_AL_CONTRARIO = ["edualc", "ciporhtna", "ianepo", "tpgtahc", "inimeg", "tolipoc", "amall", "lartsim", "supo", "tennos", "ukiah"]
VIETATE = re.compile(r"\b(" + "|".join(w[::-1] for w in _AL_CONTRARIO) + r"|gpt-\d)\b", re.I)
# Nomi di Comuni italiani veri (elenco ISTAT, dati della flat tax del 7% dal 31/10/2026) che contengono una parola della lista:
# si tolgono prima del controllo, solo come stringa JSON intera tra virgolette ("San ..."), case-sensitive: nel testo delle pagine restano vietati.
TOPONIMI_AMMESSI = re.compile(r'"San (?:Giovanni )?' + _AL_CONTRARIO[4][::-1].capitalize() + r'"')


def controlla_parole():
    errori = []
    for f in list(SITO.rglob("*")) + list((SITO.parent / "dati").glob("*.json")):
        if f.is_file() and f.suffix in (".html", ".xml", ".txt", ".toml", ".json"):
            m = VIETATE.search(TOPONIMI_AMMESSI.sub(" ", f.read_text(encoding="utf-8")))
            if m:
                errori.append(f"Parola vietata '{m.group(0)}' in {f}")
    return errori


# ---------------------------------------------------------------- 7. Visa refusal rates
RE_DATA = re.compile(r"\b\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d\b")
URL_UFFICIALI = ("https://home-affairs.ec.europa.eu/", "https://assets.publishing.service.gov.uk/", "https://www.gov.uk/",
                 # Australia, Nuova Zelanda, Canada (26/10/2026)
                 "https://data.gov.au/", "https://www.homeaffairs.gov.au/", "https://www.immigration.govt.nz/", "https://www.ircc.canada.ca/",
                 "https://open.canada.ca/")


def pagine_rifiuti():
    return sorted((SITO / "visa-refusal-rates").rglob("index.html"))


def controlla_rifiuti(online=True):
    errori = []
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    anni = sorted(R["schengen"], key=int)
    a1 = anni[-1]
    pagine = pagine_rifiuti()
    if len(pagine) < 60:
        errori.append(f"Rifiuti: solo {len(pagine)} pagine")
    esterni = set()
    for f in pagine:
        t = f.read_text(encoding="utf-8")
        nome = str(f.relative_to(SITO))
        corpo = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        # ogni tabella deve avere sotto (prima della tabella dopo) una riga di fonte con URL ufficiale e data
        pezzi = corpo.split("<table")
        for i, dopo in enumerate(pezzi[1:], 1):
            m = re.match(r'.*?</table></div>\s*<p class="fonte">(.*?)</p>', dopo, re.S)  # subito sotto la tabella
            if not m or not any(u in m.group(1) for u in URL_UFFICIALI) or not RE_DATA.search(m.group(1)):
                errori.append(f"Rifiuti: tabella {i} di {nome} senza fonte ufficiale e data sotto")
        # la cifra principale (riquadro di sintesi) ha la fonte con data
        for m in re.finditer(r'<p class="cifra[^"]*">.*?</p>\s*(?:<div class="kpi">.*?</div></div>\s*)?(?:<p class="lead"[^>]*>.*?</p>\s*)?(<p class="fonte">.*?</p>|<p class="cifra)', corpo, re.S):
            blocco = m.group(1)
            if blocco.startswith('<p class="cifra'):
                continue
            if not any(u in blocco for u in URL_UFFICIALI) or not RE_DATA.search(blocco):
                errori.append(f"Rifiuti: cifra principale di {nome} senza fonte e data")
        if "Statistics, not advice." not in corpo:
            errori.append(f"Rifiuti: avviso mancante in {nome}")
        if "safetywing.com" in corpo:
            if 'rel="sponsored noopener"' not in corpo or "Affiliate" not in corpo or "affiliate link" not in corpo:
                errori.append(f"Rifiuti: link SafetyWing senza rel sponsored o dicitura in {nome}")
        if re.search(r"ekta|travelpayouts|tp\.media", t, re.I):
            errori.append(f"Rifiuti: EKTA/Travelpayouts presente in {nome}")
        esterni.update(h for h in re.findall(r'href="(https://[^"]+)"', corpo))
    # ricalcolo indipendente delle percentuali principali
    def tot(filtro):
        v = [0, 0, 0, 0]
        for r in R["schengen"][a1]:
            if filtro(r):
                for i in range(4):
                    v[i] += r[3 + i]
        d = v[1] + v[2] + v[3]
        return v, (v[3] / d if d else None)
    v, tx = tot(lambda r: True)
    p = (SITO / "visa-refusal-rates" / "index.html").read_text(encoding="utf-8")
    if f"<strong>{tx * 100:.1f}%</strong> of decisions were visas not issued" not in p or f"{v[0]:,}" not in p:
        errori.append("Rifiuti: totale Schengen della panoramica diverso dal ricalcolo")
    for paese, slug in (("INDIA", "india"), ("NIGERIA", "nigeria"), ("PAKISTAN", "pakistan"), ("TÜRKIYE", "turkiye"), ("MOROCCO", "morocco")):
        v, tx = tot(lambda r: r[1] == paese)
        p = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        if f"<strong>{tx * 100:.1f}%</strong> not issued ({v[3]:,} of {v[1] + v[2] + v[3]:,} decisions)" not in p:
            errori.append(f"Rifiuti: cifra principale di {slug} diversa dal ricalcolo")
    for stato in ("France", "Germany", "Spain", "Italy", "Netherlands"):
        if tolta(f"visa-refusal-rates/schengen/{stato.lower()}/"):   # 26/12/2026: pagina tolta (secondo sfoltimento, controllo 44)
            continue
        v, tx = tot(lambda r: r[0] == stato)
        p = (SITO / "visa-refusal-rates" / "schengen" / stato.lower() / "index.html").read_text(encoding="utf-8")
        if f"<strong>{tx * 100:.1f}%</strong> of decisions were visas not issued" not in p:
            errori.append(f"Rifiuti: cifra principale di {stato} diversa dal ricalcolo")
    q4 = R["uk"]["trimestri"][-4:]
    for naz, slug in (("India", "india"), ("Nigeria", "nigeria"), ("Pakistan", "pakistan"), ("Ghana", "ghana")):
        c = sum(R["uk"]["naz"][naz]["Visitor"].get(q, [0, 0])[0] for q in q4)
        r = sum(R["uk"]["naz"][naz]["Visitor"].get(q, [0, 0])[1] for q in q4)
        p = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        if f"<strong>{r / (c + r) * 100:.1f}%</strong> of visitor visa decisions" not in p or f"({r:,} refused out of {c + r:,})" not in p:
            errori.append(f"Rifiuti: cifra UK di {slug} diversa dal ricalcolo")
    # link esterni della sezione
    controllati = 0
    if online:
        import urllib.request
        for u in sorted(esterni):
            u2 = u.replace("&amp;", "&")
            for _tentativo in range(4):  # ircc.canada.ca e immigration.govt.nz a volte chiudono la connessione: si riprova
                try:
                    req = urllib.request.Request(u2, headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)", "Range": "bytes=0-2047"})
                    with urllib.request.urlopen(req, timeout=60) as r:
                        st = r.status
                except Exception as e:  # noqa: BLE001
                    st = getattr(e, "code", str(e))
                if isinstance(st, int):
                    break
                time.sleep(3)
            controllati += 1
            if st in (429, 503) or (isinstance(st, str) and "reset by peer" in st):  # server occupato o limite di richieste: il link non è rotto
                avviso(7, f"link esterno {u2} risponde {st} ora (non riletto)")
            elif st not in (200, 206):
                errori.append(f"Rifiuti: link esterno {u2} risponde {st}")
    return errori, len(pagine), controllati


# ---------------------------------------------------------------- 8. "Easiest Schengen visa" e visti UK di studio e lavoro (21/10/2026)
def controlla_facile():
    """29/12/2026: le 20 pagine «easiest-schengen-visa» rimaste sono unite alla pagina Paese (controllo 44, unione del 29/12): la classifica
    è la sezione #easiest di ogni pagina Paese. Qui: nessuna pagina «easiest» online o linkata, la sezione #easiest dove ci sono almeno due
    Stati con 500+ decisioni, e per Pakistan, India e Nigeria lo Stato più basso e più alto ricalcolati dal file della Commissione."""
    errori = []
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    anni = sorted(R["schengen"], key=int)
    a1 = anni[-1]
    pagine = sorted((SITO / "visa-refusal-rates").glob("*/easiest-schengen-visa/index.html"))
    if pagine:
        errori.append(f"Facile: {len(pagine)} pagine «easiest-schengen-visa» ancora generate (unite il 29/12/2026)")
    tutte_f = {p for p in TOLTE_V if re.fullmatch(r"visa-refusal-rates/[^/]+/easiest-schengen-visa/", p)}
    if len(tutte_f) < 30:
        errori.append(f"Facile: solo {len(tutte_f)} pagine «easiest» tra le tolte (attese tutte)")
    indice = (SITO / "visa-refusal-rates" / "index.html").read_text(encoding="utf-8")
    if 'id="easiest"' not in indice or "easiest-schengen-visa/" in indice:
        errori.append("Facile: l'indice dei rifiuti senza la sezione #easiest o con link a pagine «easiest» tolte")
    per_paese = {}
    for r in R["schengen"][a1]:
        v = per_paese.setdefault(r[1], {}).setdefault(r[0], [0, 0, 0, 0])
        for i in range(4):
            v[i] += r[3 + i]
    n_sez = 0
    for f in sorted((SITO / "visa-refusal-rates").glob("*/index.html")):
        t = f.read_text(encoding="utf-8")
        if "easiest-schengen-visa/" in t:
            errori.append(f"Facile: {f.parent.name} linka ancora una pagina «easiest» tolta")
        n_sez += 'id="easiest"' in t
        if 'id="easiest"' in t:   # 29/12/2026 (revisione): pagina Paese, titolo con la frase misurata, ≤ 65, un solo anno
            tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
            if ("Schengen visa rejection rate" not in tit and not re.match(r"Schengen visa from .*: rejection rate", tit)) or len(tit) > 65 \
                    or len(re.findall(r"\b20\d\d\b", tit)) != 1:
                errori.append(f"Facile: titolo di {f.parent.name} senza «Schengen visa rejection rate», oltre 65 caratteri o con più anni: {tit!r}")
    # ricalcolo per Pakistan, India e Nigeria: Stato con il tasso più basso e più alto tra quelli con almeno 500 decisioni
    for paese, slug in (("PAKISTAN", "pakistan"), ("INDIA", "india"), ("NIGERIA", "nigeria")):
        ok = sorted(((v[3] / (v[1] + v[2] + v[3]), s, v) for s, v in per_paese[paese].items() if v[1] + v[2] + v[3] >= 500))
        t = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        m = re.search(r'<h2 id="easiest">.*?<h3>Lowest refusal rates</h3><ol class="classifica">(.*?)</ol>.*?<h3>Highest refusal rates</h3><ol class="classifica">(.*?)</ol>', t, re.S)
        if not m:
            errori.append(f"Facile: sezione #easiest di {slug} mancante")
            continue
        tb, sb = ok[0][0], ok[0][1]
        ta, sa = ok[-1][0], ok[-1][1]
        b0, a0 = m.group(1).split("</li>")[0], m.group(2).split("</li>")[0]
        if f"<span>{sb}<small>" not in b0 or f'<span class="v">{tb * 100:.1f}%</span>' not in b0:
            errori.append(f"Facile: Stato più basso di {slug} diverso dal ricalcolo ({sb} {tb * 100:.1f}%)")
        if f"<span>{sa}<small>" not in a0 or f'<span class="v">{ta * 100:.1f}%</span>' not in a0:
            errori.append(f"Facile: Stato più alto di {slug} diverso dal ricalcolo ({sa} {ta * 100:.1f}%)")
        if f"({len(ok)} countries)" not in t:
            errori.append(f"Facile: numero di Stati con 500+ decisioni di {slug} diverso dal ricalcolo ({len(ok)})")
    if n_sez < 50:
        errori.append(f"Facile: solo {n_sez} pagine Paese con la sezione #easiest")
    pagine = [None] * n_sez
    # UK: tassi di studio e lavoro nel riquadro delle pagine per nazionalità e nella pagina /uk/
    q4 = R["uk"]["trimestri"][-4:]
    uk_pag = (SITO / "visa-refusal-rates" / "uk" / "index.html").read_text(encoding="utf-8")
    for naz, slug in (("Pakistan", "pakistan"), ("India", "india"), ("Nigeria", "nigeria"), ("Japan", "japan")):
        p = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        for g, nome in (("Study", "study"), ("Work", "work")):
            c = sum(R["uk"]["naz"][naz][g].get(q, [0, 0])[0] for q in q4)
            r = sum(R["uk"]["naz"][naz][g].get(q, [0, 0])[1] for q in q4)
            tx = f"{r / (c + r) * 100:.1f}%"
            if f"<b>{tx}</b><span>{nome} visas refused · {c + r:,} decisions</span>" not in p and f"<strong>{tx}</strong> of {nome} visa decisions" not in p:
                errori.append(f"Rifiuti UK: tasso {nome} di {slug} ({tx}) non trovato nel riquadro")
            if f"<td>{nome.capitalize()} visas</td>" not in p or f'<td class="n">{c + r:,}</td><td class="n">{c:,}</td><td class="n">{r:,}</td>' not in p:
                errori.append(f"Rifiuti UK: riga {nome} di {slug} diversa dal ricalcolo")
            riga = re.search(rf'<tr><td>(?:<a [^>]+>)?{naz}(?:</a>)?</td>.*?</tr>', uk_pag, re.S)
            if not riga or f'<td class="n" data-v="{c + r}">{c + r:,}</td>' not in riga.group(0) or f'data-v="{r / (c + r):.6f}"' not in riga.group(0):
                errori.append(f"Rifiuti UK: pagina /uk/, riga {naz}: {nome} {tx} o {c + r} decisioni non trovati")
    if "Study visas refused" not in uk_pag or "Work visas refused" not in uk_pag:
        errori.append("Rifiuti UK: colonne studio/lavoro mancanti nella pagina /uk/")
    # famiglia e partner (28/10/2026): riquadro, riga della tabella "Visa type" e riga del partner nelle pagine per nazionalità
    def somma_uk(naz, g, qq):
        c = sum(R["uk"]["naz"].get(naz, {}).get(g, {}).get(q, [0, 0])[0] for q in qq)
        r = sum(R["uk"]["naz"].get(naz, {}).get(g, {}).get(q, [0, 0])[1] for q in qq)
        return c, r
    for naz, slug in (("Pakistan", "pakistan"), ("India", "india"), ("Nigeria", "nigeria"), ("Bangladesh", "bangladesh")):
        p = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        c, r = somma_uk(naz, "Family", q4)
        if c + r >= 500 and f"<b>{r / (c + r) * 100:.1f}%</b><span>family visas refused · {c + r:,} decisions</span>" not in p:
            errori.append(f"Rifiuti UK: tasso famiglia di {slug} non trovato nel riquadro")
        if f'<td>Family visas</td>' not in p or f'<td class="n">{c + r:,}</td><td class="n">{c:,}</td><td class="n">{r:,}</td>' not in p:
            errori.append(f"Rifiuti UK: riga famiglia di {slug} diversa dal ricalcolo")
        pc, pr = somma_uk(naz, "Family: Partner", q4)
        if pc + pr >= 100 and (f'<td>of which partner (spouse) visas</td>' not in p or f'<td class="n">{pc + pr:,}</td><td class="n">{pc:,}</td><td class="n">{pr:,}</td>' not in p
                               or f'<span class="tv">{pr / (pc + pr) * 100:.1f}%</span>' not in p):   # 29/12/2026: la frase è uscita, resta la riga della tabella
            errori.append(f"Rifiuti UK: riga o frase del partner di {slug} diversa dal ricalcolo")
        if pc > c or pr > r:
            errori.append(f"Rifiuti UK: partner oltre la famiglia per {naz}")
    fam = (SITO / "visa-refusal-rates" / "uk" / "family-visas" / "index.html")
    if not fam.exists():
        errori.append("Rifiuti UK: manca la pagina uk/family-visas/")
    else:
        ft = fam.read_text(encoding="utf-8")
        tot_p = [0, 0]
        tot_f = [0, 0]
        for naz in R["uk"]["naz"]:
            a, b = somma_uk(naz, "Family: Partner", q4)
            tot_p[0] += a; tot_p[1] += b
            a, b = somma_uk(naz, "Family", q4)
            tot_f[0] += a; tot_f[1] += b
        if f"<strong>{tot_p[1] / sum(tot_p) * 100:.1f}%</strong> refused ({tot_p[1]:,} of {sum(tot_p):,} decisions)" not in ft:
            errori.append("Rifiuti UK: tasso del partner (tutte le nazionalità) diverso dal ricalcolo")
        if f"<b>{tot_f[1] / sum(tot_f) * 100:.1f}%</b><span>all family visas refused · {sum(tot_f):,} decisions</span>" not in ft:
            errori.append("Rifiuti UK: tasso della famiglia (tutte le nazionalità) diverso dal ricalcolo")
        riga = re.search(r'<tr><td>(?:<a [^>]+>)?Pakistan(?:</a>)?</td>.*?</tr>', ft, re.S)
        c, r = somma_uk("Pakistan", "Family", q4)
        if not riga or f'data-v="{r / (c + r):.6f}"' not in riga.group(0) or f'data-v="{c + r}">{c + r:,}<' not in riga.group(0):
            errori.append("Rifiuti UK: riga Pakistan della pagina family-visas diversa dal ricalcolo")
        if "/visa-refusal-rates/uk/family-visas/</loc>" not in sitemap_completa():
            errori.append("Rifiuti UK: family-visas non in sitemap")
        if len(re.search(r"<title>(.*?)</title>", ft).group(1)) > 65 or "FAQPage" in ft:   # 29/12/2026: niente FAQPage, titolo ≤ 65
            errori.append("Rifiuti UK: titolo oltre 65 caratteri o FAQPage in family-visas")
    if 'href="family-visas/"' not in uk_pag or "partner (spouse) visas refused" not in uk_pag:
        errori.append("Rifiuti UK: la pagina /uk/ non mostra famiglia e partner o non rimanda a family-visas")
    return errori, len(pagine)


def controlla_altri_siti():
    """9. Dal 5/12/2026 (studio AdSense, V9): nessun blocco "Other useful tools" e nessun link agli altri siti della rete nel piè di
    pagina o altrove; i link di genera.ALTRI_SITI stanno solo in una frase della pagina About (una volta ciascuno, rel="noopener",
    senza nofollow o sponsored, mai a questo sito)."""
    errori = []
    n = 0
    host = [re.sub(r"^https?://", "", u).strip("/") for u, _, _ in G.ALTRI_SITI]
    for f in sorted(SITO.rglob("*.html")):
        rel = f.relative_to(SITO).as_posix()
        if f.name.startswith("google"):
            continue
        n += 1
        t = f.read_text(encoding="utf-8")
        if "f-altri" in t or "Other useful tools" in t:
            errori.append(f"blocco altri siti ancora presente in {rel}")
        trovati = [a for a in re.findall(r"<a ([^>]*)>", t) if any(h in a for h in host)]
        if rel != "about/index.html":
            if trovati:
                errori.append(f"link a un altro sito della rete fuori dalla pagina About in {rel}: {trovati[:2]}")
            continue
        url = [re.search(r'href="([^"]+)"', a).group(1) for a in trovati]
        if url != [u for u, _, _ in G.ALTRI_SITI]:
            errori.append(f"About: i link agli altri siti non sono quelli di genera.py, una volta ciascuno: {url}")
        par = [p for p in re.findall(r"<p>.*?</p>", t, re.S) if any(h in p for h in host)]
        if len(par) != 1:
            errori.append(f"About: i link agli altri siti devono stare in un solo paragrafo ({len(par)})")
        for a, u in zip(trovati, url):
            if u.startswith(G.URL_SITO) or 'rel="noopener"' not in a or "nofollow" in a or "sponsored" in a:
                errori.append(f"About: link sbagliato a un altro sito: {a}")
    return errori, n


def controlla_indexnow():
    """File chiave IndexNow in sito/: presente, con dentro solo la chiave, fuori dalla sitemap (scritto da genera.py accanto a robots.txt)."""
    errori = []
    f = SITO / f"{G.CHIAVE_INDEXNOW}.txt"
    if not f.exists():
        errori.append(f"file chiave IndexNow mancante: {f.name}")
    elif f.read_text(encoding="utf-8").strip() != G.CHIAVE_INDEXNOW:
        errori.append(f"file chiave IndexNow con contenuto sbagliato: {f.name}")
    if f.name in sitemap_completa():
        errori.append("file chiave IndexNow citato nella sitemap")
    return errori



# ---------------------------------------------------------------- 11. Australia, Nuova Zelanda, Canada (26/10/2026)
PAGINE_ALTRI = {"australia-visas": ("CC BY 2.5 AU", "data.gov.au"), "new-zealand-visas": ("CC BY 3.0 NZ", "immigration.govt.nz"),
                "canada-visas": ("Open Government Licence – Canada", "ircc.canada.ca")}


def controlla_altri():
    """Pagine di riepilogo e sezioni nelle pagine per Paese: fonte, licenza, soglia e cifre ricalcolate qui da dati/rifiuti_altri.json
    (con un codice separato da genera.py)."""
    errori = []
    R = json.loads((SITO.parent / "dati" / "rifiuti_altri.json").read_text(encoding="utf-8"))
    mappa = sitemap_completa()
    soglia = 500
    for slug, (lic, dominio) in PAGINE_ALTRI.items():
        f = SITO / "visa-refusal-rates" / slug / "index.html"
        if not f.exists():
            errori.append(f"Altri: manca la pagina {slug}")
            continue
        t = f.read_text(encoding="utf-8")
        if f"/visa-refusal-rates/{slug}/</loc>" not in mappa:
            errori.append(f"Altri: {slug} non in sitemap")
        if lic not in t or dominio not in t or "Statistics, not advice." not in t:
            errori.append(f"Altri: {slug} senza licenza, fonte o avviso")
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        if not any(x.get("@type") == "Dataset" and x.get("license", "").startswith("https://") for x in ld) or not any(x.get("@type") == "BreadcrumbList" for x in ld):
            errori.append(f"Altri: {slug} senza JSON-LD Dataset con licenza o breadcrumb")
    # Australia: tasso dei richiedenti principali fuori dall'Australia, ultimo anno fiscale completo
    au = R["au"]
    pieni = [a for a in au["anni"] if re.fullmatch(r"\d{4}-\d{2}", a)]
    a1 = pieni[-1]
    def au_po(n, a):
        c = au["naz"].get(n, {}).get("y", {}).get(a)
        return c[0] if c else [0, 0]
    escl = {"Not Specified", "Stateless Person", "UN Convention Refugee", "Refugee", "UNMIK Travel Document", "United Nations Organisation",
            "Yugoslavia, Fed Republic of", "Serbia and Montenegro"}
    attese = {n for n in au["naz"] if n not in escl and sum(au_po(n, a1)) >= soglia}
    t = (SITO / "visa-refusal-rates" / "australia-visas" / "index.html").read_text(encoding="utf-8")
    tab = re.search(r'<table class="ord[^"]*" id="t-au">.*?<tbody>(.*?)</tbody>', t, re.S)
    righe = re.findall(RE_TR_V, tab.group(1), re.S) if tab else []
    if len(righe) != len(attese):
        errori.append(f"Altri: tabella australiana con {len(righe)} righe, attese {len(attese)} (soglia {soglia})")
    for r in righe:
        dec = re.findall(r'<td class="n" data-v="(\d+)">', r)
        if dec and int(dec[0]) < soglia:
            errori.append(f"Altri: riga australiana sotto la soglia: {re.sub('<[^>]+>', '', r)[:60]}")
    tot = [sum(au_po(n, a1)[0] for n in au["naz"]), sum(au_po(n, a1)[1] for n in au["naz"])]
    if f"<strong>{tot[1] / sum(tot) * 100:.1f}%</strong> refused ({tot[1]:,} of {sum(tot):,} decisions)" not in t:
        errori.append("Altri: cifra principale australiana diversa dal ricalcolo")
    # Nuova Zelanda: ultimo anno completo = penultimo se l'ultimo è in corso
    nz = R["nz"]
    anni_nz = nz["info"]["visitor"]["anni"]
    nz1 = anni_nz[-2] if not nz["info"]["visitor"]["periodo"][1].startswith("30 June") else anni_nz[-1]
    # Canada: ultimo anno con 12 mesi
    ca = R["ca"]
    mesi = ca["tr_processed"]["mesi"]
    ca1 = max(a for a in {m[:4] for m in mesi} if sum(1 for m in mesi if m.startswith(a)) == 12)
    def ca_sum(k, n):
        t = ca[k].get("totali", {}).get(n, {}).get(ca1)
        return t if t is not None else sum(x for m, x in ca[k]["paesi"].get(n, {}).items() if m.startswith(ca1) and x is not None)
    for slug, n_au, n_nz, n_ca in (("india", "India", "India", "India"), ("pakistan", "Pakistan", "Pakistan", "Pakistan"),
                                   ("nigeria", "Nigeria", "Nigeria", "Nigeria"), ("philippines", "Philippines", "Philippines", "Philippines")):
        t = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        v = au_po(n_au, a1)
        if sum(v) >= soglia:
            if (f"refused <strong>{v[1] / sum(v) * 100:.1f}%</strong> of student visa decisions for primary applicants" not in t
                    or f"({v[1]:,} refused out of {sum(v):,})" not in t or 'id="australia"' not in t):
                errori.append(f"Altri: cifra australiana di {slug} diversa dal ricalcolo")
            if "Australia</title>" in t:   # 29/12/2026 (audit, punto 8): niente Paesi accatastati nel titolo
                errori.append(f"Altri: titolo di {slug} con Australia accatastata")
        elif "of student visa decisions for primary applicants" in t:
            errori.append(f"Altri: {slug} mostra un tasso australiano sotto la soglia")
        vz = nz["tipi"]["visitor"].get(n_nz, {}).get(nz1, [0, 0])
        if sum(vz) >= soglia and (f"declined <strong>{vz[1] / sum(vz) * 100:.1f}%</strong> of visitor visa applications" not in t or 'id="new-zealand"' not in t):
            errori.append(f"Altri: cifra neozelandese di {slug} diversa dal ricalcolo")
        ap, es = ca_sum("tr_approved", n_ca), ca_sum("tr_processed", n_ca)
        if es >= soglia and (f"approved <strong>{ap / es * 100:.1f}%</strong> of the temporary resident applications" not in t
                             or f"({ap:,} approved out of {es:,} people)" not in t or "cannot be calculated" not in t):
            errori.append(f"Altri: cifra canadese di {slug} diversa dal ricalcolo")
        for lic in ("CC BY 2.5 AU", "CC BY 3.0 NZ", "Open Government Licence – Canada"):
            if lic not in t:
                errori.append(f"Altri: {slug} senza la licenza {lic}")
    # le pagine Schengen "domande fatte in Australia / in Canada" rimandano alle pagine delle destinazioni, e non hanno la sezione su sé stesse
    for slug, dest, ancora in (("australia", "australia-visas", 'id="australia"'), ("canada", "canada-visas", 'id="canada"')):
        t = (SITO / "visa-refusal-rates" / slug / "index.html").read_text(encoding="utf-8")
        if f'href="../{dest}/"' not in t or ancora in t:
            errori.append(f"Altri: pagina {slug}: manca il rimando a {dest} o c'è la sezione su sé stessa")
    return errori

# ---------------------------------------------------------------- 12. "Who moved where" (28/10/2026)
URL_UFFICIALI_TR = ("https://ec.europa.eu/eurostat/", "https://www.ircc.canada.ca/", "https://open.canada.ca/", "https://assets.publishing.service.gov.uk/",
                    "https://www.gov.ie/", "https://assets.gov.ie/")  # gov.ie: PPS (Irlanda), dal 30/10/2026


def controlla_trasferimenti():
    """Ricalcolo indipendente da dati/trasferimenti.json (senza le funzioni di genera.py): pagine attese, numeri, titoli, fonti, link."""
    errori = []
    D = json.loads((SITO.parent / "dati" / "trasferimenti.json").read_text(encoding="utf-8"))
    y1, y0 = D["anni"][-1], D["anni"][-2]
    eu = D["eurostat"]["dati"]
    nomi = D["eurostat"]["nomi_destinazioni"]
    slug_naz = {c: v[0] for c, v in G.NAZ_TR.items()}  # solo gli slug (configurazione), i numeri si ricalcolano qui
    def slug(n):
        import unicodedata
        n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    attese = {}
    for c, s in slug_naz.items():
        for g, nome in nomi.items():
            if g == "EU27_2020":
                continue
            v = eu.get(c, {}).get(g, {}).get(y1)
            if v and v[0] is not None and v[0] >= 500:
                attese[f"{s}/{slug(nome)}"] = ("eu", c, g, v)
        ca = D["canada"]["cittadinanze"].get(c)
        if ca and ca["anni"][y1] >= 500:
            attese[f"{s}/canada"] = ("ca", c, None, ca)
        uk = D["uk"]["cittadinanze"].get(c)
        if uk and sum(uk["anni"][y1]) >= 500:
            attese[f"{s}/uk"] = ("uk", c, None, uk)
    # Irlanda (30/10/2026): pagina anche con almeno 500 PPS nell'ultimo anno intero; queste pagine si controllano nel punto 17
    PP = json.loads((SITO.parent / "dati" / "ppsn.json").read_text(encoding="utf-8"))
    ult = PP["mesi"][-1]
    pieno = ult[:4] if ult.endswith("-12") else str(int(ult[:4]) - 1)
    for c, s in slug_naz.items():
        x = PP["nazionalita"].get(c)
        if (x and (x["anni"].get(pieno) or 0) >= 500) or f"{s}/ireland" in attese:
            attese[f"{s}/ireland"] = ("ie", c, "IE", None)
    base = SITO / "moved-to"
    trovate = {f.parent.relative_to(base).as_posix() for f in base.glob("*/*/index.html")}
    attese = {k: v for k, v in attese.items() if not tolta(f"moved-to/{k}/")}   # 5/12/2026: le pagine tolte (controllo 44) non sono attese
    if trovate != set(attese):
        errori.append(f"Trasferimenti: pagine in più {sorted(trovate - set(attese))[:5]}, mancanti {sorted(set(attese) - trovate)[:5]}")
    mappa = sitemap_completa()
    pagine = sorted(base.rglob("index.html"))
    for f in pagine:
        rel = f.parent.relative_to(SITO).as_posix() + "/"
        t = f.read_text(encoding="utf-8")
        if f"<loc>{G.URL_SITO}/{rel}</loc>" not in mappa and not fuori_indice(rel):   # pagine fuori indice: controllo 34
            errori.append(f"Trasferimenti: {rel} non in sitemap")
        titolo = re.search(r"<title>(.*?)</title>", t).group(1)
        anno_t = ult[:4] if rel.endswith("/ireland/") else y1   # pagine Irlanda: anno dei PPS
        if len(titolo.replace("&amp;", "&")) > 70 or anno_t not in titolo:
            errori.append(f"Trasferimenti: titolo di {rel} oltre 70 caratteri o senza {anno_t}: {titolo}")
        corpo = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        for i, dopo in enumerate(corpo.split("<table")[1:], 1):
            m = re.match(r'.*?</table></div>\s*<p class="fonte">(.*?)</p>', dopo, re.S)
            if not m or not any(u in m.group(1) for u in URL_UFFICIALI_TR) or not RE_DATA.search(m.group(1)):
                errori.append(f"Trasferimenti: tabella {i} di {rel} senza fonte ufficiale e data sotto")
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        tipi = {x.get("@type") for x in ld}
        if "Dataset" not in tipi or "BreadcrumbList" not in tipi or "FAQPage" in tipi:   # 29/12/2026: niente FAQPage
            errori.append(f"Trasferimenti: JSON-LD mancante in {rel}: {tipi}")
        if rel != "moved-to/" and "What this number is, and what it is not" not in corpo:
            errori.append(f"Trasferimenti: riquadro 'what this number is' mancante in {rel}")
        # link di affiliazione (dal 30/10/2026): ammessi solo come nel controllo comune 14 (domini di monetizzazione.json,
        # rel="sponsored noopener", riga di trasparenza); qui restano vietati EKTA e Travelpayouts, che non sono in elenco
        if re.search(r'ekta|travelpayouts|tp\.media', corpo, re.I):
            errori.append(f"Trasferimenti: link a una rete di affiliazione non ammessa in {rel}")
    def num(n):
        return f"{n:,}"
    # pagine nazionalità × Paese: numero principale, anno prima e serie per anno
    for k, (tipo, c, g, v) in sorted(attese.items()):
        f = base / k / "index.html"
        if not f.exists() or tipo == "ie":
            continue
        t = f.read_text(encoding="utf-8")
        lead = re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)
        if tipo == "eu":
            serie = eu[c][g]
            tot = serie[y1][0]
            if f"<strong>{num(tot)}</strong> first residence permits to" not in lead or "data updated on " + G.data_lunga(D["fonti"]["eurostat"]["aggiornato_il"]) not in lead:
                errori.append(f"Trasferimenti: numero principale o data di {k} diversi dai dati")
            for a, r in serie.items():
                if c == "UK" and a < "2021":
                    continue
                m = re.search(rf'<tr><td>{a}</td><td class="n" data-v="(\d+)">', t)
                if r[0] is not None and (not m or int(m.group(1)) != r[0]):
                    errori.append(f"Trasferimenti: serie {k} {a} diversa dai dati ({r[0]})")
            p0 = serie.get(y0)
            if p0 and p0[0] is not None and f"than in {y0} ({num(p0[0])})" not in lead:
                errori.append(f"Trasferimenti: confronto con {y0} di {k} diverso dai dati")
            mot = re.findall(r'<tr><td>(Family|Education|Work|Other)</td><td class="n" data-v="(\d*)">', t)
            if [int(x) if x else None for _, x in mot] != serie[y1][1:5]:
                errori.append(f"Trasferimenti: motivi {y1} di {k} diversi dai dati")
        elif tipo == "ca":
            if f"<strong>{num(v['anni'][y1])}</strong> " not in lead or f"({num(v['anni'][y0])})" not in lead:
                errori.append(f"Trasferimenti: numero canadese di {k} diverso dai dati")
            for a in D["anni"]:
                if not re.search(rf'<tr><td>{a}</td><td class="n" data-v="{v["anni"][a]}">', t):
                    errori.append(f"Trasferimenti: serie canadese {k} {a} diversa dai dati")
        else:
            tot1, tot0 = sum(v["anni"][y1]), sum(v["anni"][y0])
            if f"<strong>{num(tot1)}</strong> work, study and family visas" not in lead or f"({num(tot0)})" not in lead:
                errori.append(f"Trasferimenti: numero britannico di {k} diverso dai dati")
            for a in D["anni"]:
                x = v["anni"][a]
                if not re.search(rf'<tr><td>{a}</td><td class="n" data-v="{sum(x)}">[^<]*</td><td class="n" data-v="{x[0]}">[^<]*</td><td class="n" data-v="{x[1]}">[^<]*</td><td class="n" data-v="{x[2]}">', t):
                    errori.append(f"Trasferimenti: serie britannica {k} {a} diversa dai dati")
    # pagine della nazionalità: totale UE, righe dei Paesi
    for c, s in slug_naz.items():
        f = base / s / "index.html"
        if tolta(f"moved-to/{s}/"):   # 26/12/2026: pagina della nazionalità tolta (controllo 44)
            continue
        if not f.exists():
            errori.append(f"Trasferimenti: manca la pagina {s}")
            continue
        t = f.read_text(encoding="utf-8")
        ue = eu[c]["EU27_2020"]
        if f"<strong>{num(ue[y1][0])}</strong> " not in re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1) or f"({num(ue[y0][0])})" not in t:
            errori.append(f"Trasferimenti: totale UE di {s} diverso dai dati")
        tab = re.search(r'id="t-tr"[^>]*>.*?<tbody>(.*?)</tbody>', t, re.S).group(1)
        righe = re.findall(r'<tr(?: id="r-[a-z0-9-]+")?><td>(?:<a href="([^"]+)">)?([^<]+)(?:</a>)?</td><td class="n" data-v="(\d+)">', tab)   # 26/12: righe «r-»
        for href, nome, x in righe:
            g = next((k for k, n in nomi.items() if n == nome), None)
            if g is None or eu[c][g][y1][0] != int(x):
                errori.append(f"Trasferimenti: riga {nome} di {s} diversa dai dati")
            if (href != "") != (f"{s}/{slug(nome)}" in attese):
                errori.append(f"Trasferimenti: link della riga {nome} di {s} non coerente con la soglia")
        attesi_ue = sum(1 for g in nomi if g != "EU27_2020" and g not in ("IS", "LI", "NO", "CH") and eu[c].get(g, {}).get(y1) and eu[c][g][y1][0] is not None)
        if len(righe) != attesi_ue:
            errori.append(f"Trasferimenti: {s} ha {len(righe)} righe UE, attese {attesi_ue}")
    # link interni della sezione (oltre al controllo 3, che copre tutto il sito)
    rotti = 0
    for f in pagine:
        pz = Link()
        pz.feed(f.read_text(encoding="utf-8"))
        for h in pz.href:
            if h.startswith(("http", "mailto:", "data:", "#", "javascript:")):
                continue
            h = h.split("#")[0].split("?")[0]
            dest = ((SITO / h.lstrip("/")) if h.startswith("/") else (f.parent / h)).resolve()
            if dest.is_dir():
                dest = dest / "index.html"
            if h and not dest.exists():
                rotti += 1
                errori.append(f"Trasferimenti: link rotto in {f.relative_to(SITO)}: {h}")
    # collegamenti dalla home e dalle pagine Paese
    if 'href="moved-to/"' not in leggi("index.html") or 'href="moved-to/americans/"' not in leggi("index.html"):
        errori.append("Trasferimenti: la home non rimanda alla sezione")
    for paese, d in (("spain", "spain"), ("germany", "germany"), ("united-kingdom", "uk")):
        if tolta(f"country/{paese}/") or tolta(f"moved-to/americans/{d}/"):   # 5/12/2026: pagina Paese o pagina di arrivo tolta (controllo 44)
            continue
        if f'moved-to/americans/{d}/"' not in leggi(f"country/{paese}/index.html"):
            errori.append(f"Trasferimenti: la pagina Paese {paese} non rimanda a moved-to/americans/{d}/")
    return errori, len(pagine), len(attese)


def controlla_lastmod():
    """13. Ogni URL della sitemap ha un lastmod vero: data valida, non nel futuro, uguale al registro di genera.py; nessun doppione."""
    from datetime import date
    errori = []
    mappa = sitemap_completa()
    voci = re.findall(r"<url><loc>([^<]+)</loc>(?:<lastmod>([^<]*)</lastmod>)?</url>", mappa)
    reg = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    if len(voci) != len({u for u, _ in voci}):
        errori.append("Sitemap: URL doppi")
    if len(voci) != len(re.findall(r"<url>", mappa)):
        errori.append("Sitemap: voci non lette")
    for u, d in voci:
        try:
            ok = date.fromisoformat(d) <= date.today()
        except ValueError:
            ok = False
        p = u[len(G.URL_SITO) + 1:]
        if not ok or reg.get(p, [None])[0] != d:
            errori.append(f"Sitemap: lastmod {d!r} non valido o diverso dal registro per {u}")
    return errori, len(voci), len({d for _, d in voci})


# ---------------------------------------------------------------- 15. Visti Schengen a ingressi multipli (30/10/2026)
def controlla_mev():
    """15. Ricalcolo indipendente da dati/rifiuti.json (colonne 4 = visti uniformi rilasciati, 7 = di cui MEV): pagina riassuntiva
    in sitemap con titolo ≤ 70 e anno, prima frase con numero, fonte e data, tabelle per Stato e per Paese uguali ai dati,
    riquadro in ogni pagina per Paese (cifra e righe degli Stati con almeno 500 visti), link dall'indice e dalle pagine per Paese."""
    errori = []
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    anni = sorted(R["schengen"], key=int)
    a1, a0 = anni[-1], anni[-2]
    soglia = 500
    righe = {a: R["schengen"][a] for a in (a1, a0)}
    if any(len(r) != 8 for a in righe for r in righe[a]):
        return ["MEV: righe di dati/rifiuti.json senza la colonna dei visti a ingressi multipli"], 0

    def somma(a, filtro):
        v = [0, 0]
        for r in righe[a]:
            if filtro(r):
                v[0] += r[4]
                v[1] += r[7]
        return v

    def pc(v):
        return f"{v[1] / v[0] * 100:.1f}%" if v[0] else "–"

    def leggi_righe(tabella):
        """[(nome, quota data-v, visti rilasciati, MEV)] dalle righe di una tabella MEV."""
        out = []
        for tr in re.findall(r"<tr><td>(.*?)</tr>", tabella, re.S):
            nome = re.sub(r"<[^>]+>", "", tr.split("</td>", 1)[0])
            dv = re.findall(r'data-v="([^"]*)"', tr)
            out.append((html.unescape(nome), dv[0], int(dv[3]), int(dv[4])))
        return out

    percorso = "visa-refusal-rates/multiple-entry-schengen-visa/"
    f = SITO / percorso / "index.html"
    if not f.exists():
        return [f"MEV: manca {percorso}"], 0
    t = f.read_text(encoding="utf-8")
    sitemap = sitemap_completa()
    if f"{G.URL_SITO}/{percorso}</loc>" not in sitemap:
        errori.append("MEV: pagina riassuntiva non in sitemap")
    titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
    if len(titolo) > 70 or a1 not in titolo:
        errori.append(f"MEV: titolo oltre 70 caratteri o senza l'anno: {titolo!r} ({len(titolo)})")
    tot1, tot0 = somma(a1, lambda r: True), somma(a0, lambda r: True)
    corpo = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
    prima = re.search(r'<p class="lead">(.*?)</p>', corpo, re.S).group(1)
    if (f"<strong>{pc(tot1)}</strong> of the {tot1[0]:,} uniform Schengen visas issued were multiple-entry visas ({tot1[1]:,})" not in prima
            or "European Commission" not in prima or "home-affairs.ec.europa.eu" not in prima or not RE_DATA.search(prima)):
        errori.append("MEV: prima frase senza numero ricalcolato, fonte (Commissione) o data")
    if f"<b>{pc(tot0)}</b><span>in {a0} ({tot0[1]:,} of {tot0[0]:,})</span>" not in corpo:
        errori.append(f"MEV: totale {a0} diverso dal ricalcolo")
    tabelle = re.findall(r"<table.*?</table>", corpo, re.S)
    if len(tabelle) != 2:
        errori.append(f"MEV: {len(tabelle)} tabelle nella pagina riassuntiva (attese 2)")
        return errori, 1
    # per Stato Schengen: tutti, valori uguali, ordine dalla quota più alta
    stati = sorted({r[0] for r in righe[a1]})
    lette = leggi_righe(tabelle[0])
    if sorted(x[0] for x in lette) != stati:
        errori.append(f"MEV: righe della tabella per Stato ({len(lette)}) diverse dai {len(stati)} Stati dei dati")
    for nome, dv, ril, mev in lette:
        v = somma(a1, lambda r, s=nome: r[0] == s)
        if [ril, mev] != v or abs(float(dv) - v[1] / v[0]) > 1e-6:
            errori.append(f"MEV: riga {nome} della tabella per Stato diversa dal ricalcolo ({v})")
    if [float(x[1]) for x in lette] != sorted((float(x[1]) for x in lette), reverse=True):
        errori.append("MEV: tabella per Stato non ordinata dalla quota più alta")
    # per Paese di domanda: i Paesi con almeno 10.000 domande (esclusi gli Stati Schengen), valori uguali
    dom = {}
    for r in righe[a1]:
        dom[r[1]] = dom.get(r[1], 0) + r[3]
    maiusc = {s.upper() for s in stati}
    paesi = {p for p, n in dom.items() if n >= G.SOGLIA_PAGINA and p not in maiusc}
    lette_p = leggi_righe(tabelle[1])
    if len(lette_p) != len(paesi):
        errori.append(f"MEV: {len(lette_p)} righe nella tabella per Paese, attese {len(paesi)}")
    per_nome = {html.unescape(G.nome_paese(p)): p for p in paesi}  # solo i nomi visibili (configurazione), i numeri si ricalcolano qui
    for nome, dv, ril, mev in lette_p:
        p = per_nome.get(nome)
        if not p:
            errori.append(f"MEV: Paese {nome} nella tabella ma non tra quelli con {G.SOGLIA_PAGINA:,}+ domande")
            continue
        v = somma(a1, lambda r, p=p: r[1] == p)
        if [ril, mev] != v or abs(float(dv) - v[1] / v[0]) > 1e-6:
            errori.append(f"MEV: riga {nome} della tabella per Paese diversa dal ricalcolo ({v})")
    for frase in ('"@type": "Dataset"', "does not say how long", "not a long-stay visa", "Statistics, not advice."):
        if frase not in t:
            errori.append(f"MEV: manca {frase!r} nella pagina riassuntiva")
    if re.search(r"you will (get|receive|be given) a multiple|guarantee[ds]? a multiple", t, re.I):
        errori.append("MEV: promessa sul visto nella pagina riassuntiva")
    # riquadro nelle pagine per Paese
    n = 1
    for p in sorted(paesi):
        slug = G.SLUG_RIF[p]
        if tolta(f"visa-refusal-rates/{slug}/"):   # 26/12/2026: pagina tolta (controllo 44)
            continue
        fp = SITO / "visa-refusal-rates" / slug / "index.html"
        tp = fp.read_text(encoding="utf-8")
        n += 1
        if 'id="multiple-entry"' not in tp or 'href="../multiple-entry-schengen-visa/"' not in tp:
            errori.append(f"MEV: riquadro o link alla pagina riassuntiva mancanti in {slug}")
            continue
        sez = tp.split('id="multiple-entry"', 1)[1].split("<h2>By consulate</h2>", 1)[0]
        v = somma(a1, lambda r, p=p: r[1] == p)
        if f"<strong>{pc(v)}</strong> were multiple-entry visas ({v[1]:,} of {v[0]:,} uniform visas issued" not in sez:   # 29/12/2026: frase compatta
            errori.append(f"MEV: cifra del riquadro di {slug} diversa dal ricalcolo ({pc(v)}, {v})")
        if "does not say how long" not in sez:
            errori.append(f"MEV: frase sulla durata mancante in {slug}")
        attesi = {}
        for r in righe[a1]:
            if r[1] == p:
                x = attesi.setdefault(r[0], [0, 0])
                x[0] += r[4]
                x[1] += r[7]
        attesi = {s: x for s, x in attesi.items() if x[0] >= soglia}
        tab = re.search(r"<table.*?</table>", sez, re.S)
        lette_s = leggi_righe(tab.group(0)) if tab else []
        if {x[0] for x in lette_s} != set(attesi):
            errori.append(f"MEV: Stati nella tabella di {slug} diversi da quelli con {soglia}+ visti rilasciati")
        for nome, dv, ril, mev in lette_s:
            if attesi.get(nome) != [ril, mev]:
                errori.append(f"MEV: riga {nome} di {slug} diversa dal ricalcolo ({attesi.get(nome)})")
        if [float(x[1]) for x in lette_s] != sorted((float(x[1]) for x in lette_s), reverse=True):
            errori.append(f"MEV: tabella di {slug} non ordinata dalla quota più alta")
    indice = (SITO / "visa-refusal-rates" / "index.html").read_text(encoding="utf-8")
    if 'href="multiple-entry-schengen-visa/"' not in indice or f"In {a1}, {pc(tot1)} of the {tot1[0]:,} uniform visas issued were multiple-entry visas" not in indice:
        errori.append("MEV: l'indice della sezione non rimanda alla pagina riassuntiva o ha un totale diverso")
    return errori, n


# ---------------------------------------------------------------- 16. Test di inglese per i visti UK (SELT), 30/10/2026
def controlla_selt():
    """16. Ricalcolo indipendente da dati/selt.json: impronta dei dati; pagine attese (indice + città e Paesi con domanda) tutte in
    sitemap e nessuna in più; titoli ≤ 70; prima frase con numero, fonte e data; righe delle tabelle = centri dell'elenco (nome e
    indirizzo); data del B2 solo se letta nella fonte ufficiale (HC 1691); nessun prezzo; avviso; JSON-LD; link di affiliazione
    solo italki (dominio ammesso, rel="sponsored noopener", riga di trasparenza) e solo se attivo in dati/affiliati.json."""
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "selt.json").read_text(encoding="utf-8"))
    aff = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8")).get("_italki_selt", {})
    contenuto = {"centri": D["centri"], "test": D["test"]}
    if hashlib.sha256(json.dumps(contenuto, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("SELT: impronta di dati/selt.json diversa dal contenuto (file modificato a mano?)")
    uk, est = D["centri"]["uk"], D["centri"]["estero"]
    if len(uk) != D["fonti"]["centri_uk"]["righe"] or len(est) != D["fonti"]["centri_estero"]["righe"]:
        errori.append("SELT: numero di centri diverso dalle righe del file ufficiale")
    soglia = D["domanda"]["soglia"]
    citta = sorted({r[2] for r in uk})
    paesi = sorted({r[2] for r in est})
    citta_pag = [c for c in citta if len(D["domanda"]["citta"].get(c, [])) >= soglia]
    paesi_pag = [p for p in paesi if len(D["domanda"]["paesi"].get(p, [])) >= soglia]
    sitemap = sitemap_completa()
    sez = SITO / "uk-english-test"
    attese = {"": None}
    attese.update({G.SLUG_SELT[c]: ("uk", c) for c in citta_pag})
    attese.update({G.SLUG_SELT[p]: ("estero", p) for p in paesi_pag})  # slug: configurazione del generatore; i numeri si ricalcolano qui
    # pagine per livello (11/11/2026): slug e livello scritti qui; i test elencati si ricalcolano da selt.json
    b2_tipo = "4-facet" if not any(r[0] == "B2" and r[1] == "2-facet" for w in ("uk", "estero") for r in D["test"][w]) else "2-facet"
    livelli = {"a1-english-test-spouse-visa": ("A1", "2-facet"), "a2-english-test-spouse-visa-extension": ("A2", "2-facet"),
               "b1-english-test-citizenship": ("B1", "2-facet"), "b2-english-test-ilr": ("B2", b2_tipo)}
    if set(livelli) & set(attese):
        errori.append("SELT: slug di una pagina per livello uguale a quello di un luogo")
    attese.update({k: ("livello", v) for k, v in livelli.items()})
    # 5/12/2026: le pagine tolte non si generano; quelle unite all'indice (UNITE_V) diventano un blocco dell'indice con la sua ancora
    unite_selt = {s_: v for s_, v in attese.items() if s_ and tolta(f"uk-english-test/{s_}/") and f"uk-english-test/{s_}/" in UNITE_V}
    attese = {s_: v for s_, v in attese.items() if not s_ or not tolta(f"uk-english-test/{s_}/")}
    trovate = {f.parent.relative_to(sez).as_posix().replace(".", "") for f in sez.rglob("index.html")}
    if trovate != set(attese):
        errori.append(f"SELT: pagine diverse da quelle attese (in più: {sorted(trovate - set(attese))[:5]}, mancanti: {sorted(set(attese) - trovate)[:5]})")
    hc = D["fonti"]["hc1691"]
    b2_ok = hc.get("in_vigore") == "2027-03-26" and any("come into force on 26 March 2027" in f for f in hc.get("frasi_memorandum", []))
    data_el = G.data_lunga(D["fonti"]["centri_uk"]["data_elenco"])
    url_it = aff.get("url", "")
    n = 0
    for slug, chi in attese.items():
        f = sez / slug / "index.html" if slug else sez / "index.html"
        if not f.exists():
            continue
        n += 1
        percorso = f"uk-english-test/{slug + '/' if slug else ''}"
        t = f.read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if f"{G.URL_SITO}/{percorso}</loc>" not in sitemap and percorso not in SFOLTITE_V:
            errori.append(f"SELT: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70:
            errori.append(f"SELT: titolo oltre 70 caratteri in {percorso}: {titolo!r} ({len(titolo)})")
        prima = re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)
        if data_el not in prima or not RE_DATA.search(prima):
            errori.append(f"SELT: prima frase senza la data dell'elenco in {percorso}")
        for frase in ("Not immigration or legal advice.", "Open Government Licence v3.0", "list dated"):
            if frase not in t:
                errori.append(f"SELT: manca {frase!r} in {percorso}")
        if re.search(r"[£$€₹]\s?\d|\bRs\.?\s?\d|\bPKR\s?\d|\bINR\s?\d|\bGBP\s?\d", re.sub(r"<[^>]+>", " ", main)):
            errori.append(f"SELT: prezzo nella pagina {percorso} (nessuna fonte ufficiale del fornitore letta)")
        if "26 March 2027" in t and not b2_ok:
            errori.append(f"SELT: data del B2 in {percorso} senza la fonte ufficiale in dati/selt.json")
        # link di affiliazione
        sponsor = re.findall(r'<a [^>]*rel="([^"]*sponsored[^"]*)"[^>]*>', main) + re.findall(r'<a [^>]*href="([^"]*italki[^"]*)"', main)
        link_it = re.findall(r'<a [^>]*href="(https?://[^"]*italki\.com[^"]*)"[^>]*rel="([^"]*)"', main)
        if url_it and not senza_aff(t) and not aff_tolto(percorso, "aff-i-h"):
            if len(link_it) != 1 or link_it[0][0] != html.escape(url_it) and link_it[0][0] != url_it or link_it[0][1] != "sponsored noopener":
                errori.append(f"SELT: riquadro italki assente, doppio o con rel sbagliato in {percorso}")
            if G.MON.RIGA_EN not in main:
                errori.append(f"SELT: riga di trasparenza mancante in {percorso}")
            if not G.MON.dominio_ammesso(url_it):
                errori.append("SELT: dominio del link italki non tra quelli ammessi in monetizzazione.json")
            if main.find("aff-i-h") < main.find(">How to book") or main.find(">How to book") < 0:
                errori.append(f"SELT: riquadro italki prima delle informazioni ufficiali in {percorso}")
        elif link_it or sponsor:
            errori.append(f"SELT: link di affiliazione in {percorso} ma _italki_selt non è attivo")
        for h, r in re.findall(r'<a [^>]*href="(https?://[^"]+)"[^>]*rel="([^"]*sponsored[^"]*)"', main):
            if "italki.com" not in h:
                errori.append(f"SELT: link sponsorizzato non ammesso in {percorso}: {h}")
        if chi is None:
            tot = f"<strong>{len(uk):,} approved centres in the UK</strong> or <strong>{len(est):,} outside the UK</strong>"
            if tot not in prima:
                errori.append("SELT: totali della prima frase dell'indice diversi dal ricalcolo")
            for tid, attesi in (("t-uk-c", {c: sum(1 for r in uk if r[2] == c) for c in citta}), ("t-est", {p: sum(1 for r in est if r[2] == p) for p in paesi})):
                tab = re.search(r'<table[^>]*id="%s".*?</table>' % tid, main, re.S)
                righe = re.findall(r'<tr(?: id="r-[a-z0-9-]+")?><td>(.*?)</td><td class="n" data-v="(\d+)"', tab.group(0)) if tab else []   # 26/12: righe «r-»
                if len(righe) != len(attesi) or sorted(int(x[1]) for x in righe) != sorted(attesi.values()) or sum(int(x[1]) for x in righe) != sum(attesi.values()):
                    errori.append(f"SELT: tabella {tid} dell'indice diversa dal ricalcolo ({len(righe)} righe, attese {len(attesi)})")
            if b2_ok and "B2 for settlement applications made on or after 26 March 2027" not in prima:
                errori.append("SELT: prima frase dell'indice senza il cambio B2 del 26 March 2027")
            # 5/12/2026: i luoghi uniti all'indice hanno un blocco con l'ancora del vecchio indirizzo e TUTTI i loro centri (nome e indirizzo)
            for s_, (dv, lg) in unite_selt.items():
                bl = re.search(r'<h3 id="centres-%s">.*?</table>' % re.escape(s_), main, re.S)
                suoi = [r for r in (uk if dv == "uk" else est) if r[2] == lg]
                if not bl:
                    errori.append(f"SELT: l'indice non ha il blocco #centres-{s_} della pagina unita")
                    continue
                corpo = html.unescape(bl.group(0))
                if len(re.findall(r"<tr><td>", bl.group(0))) != len(suoi) or any(r[1] not in corpo or (r[3] if dv == "uk" else r[4]) not in corpo for r in suoi):
                    errori.append(f"SELT: blocco #centres-{s_} dell'indice diverso dai centri dell'elenco ufficiale ({len(suoi)})")
            for a_ in ('id="levels"', 'id="how-to-book"', 'id="b2-2027"'):
                if a_ not in main:
                    errori.append(f"SELT: l'indice non ha l'ancora {a_} a cui rimandano le pagine dei luoghi")
            continue
        dove, luogo = chi
        if dove == "livello":
            liv, tipo = luogo
            att = [(w, r) for w in ("uk", "estero") for r in D["test"][w] if r[0] == liv and r[1] == tipo]
            tab = re.search(r'<table[^>]*id="t-test-liv".*?<tbody>(.*?)</tbody>', main, re.S)
            tr_ = re.findall(r"<tr>.*?</tr>", tab.group(1), re.S) if tab else []
            # rifiniture dell'11/11/2026: voto anche sotto il nome del test (visibile solo sotto i 480 px), uguale alla colonna "Minimum grade"
            sotto = [html.unescape(m.group(1)) if (m := re.search(r'<span class="voto-m">Minimum grade: (.*?)</span>', x)) else None for x in tr_]
            rr = [_celle(re.sub(r' ?<span class="voto-m">.*?</span>', "", x)) for x in tr_]
            if len(rr) != len(att) or not att:
                errori.append(f"SELT: {len(rr)} test nella tabella di {percorso}, attesi {len(att)}")
            for (w, r), c, v in zip(att, rr, sotto):
                if c[0] != ("In the UK" if w == "uk" else "Outside the UK") or c[3] != _voto16(r[4]) or c[2] != G.nome_test(r[2]) or v != c[3]:
                    errori.append(f"SELT: riga {c} di {percorso} diversa dall'elenco ufficiale ({r[2]}) o voto sotto il nome diverso ({v!r})")
                    break
            if ".voto-m{display:none}" not in t or "@media (max-width:480px){#t-test-liv th:nth-child(4),#t-test-liv td:nth-child(4){display:none}" not in t:
                errori.append(f"SELT: {percorso} senza lo stile che sotto i 480 px porta il voto sotto il nome del test")
            # avviso con l'età come nelle regole; prenotazione con tutti i fornitori dei test del livello; riquadro italki con la frase del livello
            avv = re.search(r'<p class="avviso">(.*?)</p>', main, re.S)
            if not avv or "people aged 65 or over" not in avv.group(1):
                errori.append(f"SELT: avviso di {percorso} senza \"aged 65 or over\"")
            book = main.split('id="how-to-book"', 1)[1].split("</ul>", 1)[0] if 'id="how-to-book"' in main else ""
            nomi_f = {"IELTS SELT Consortium": "IELTS SELT Consortium", "LanguageCert": "LanguageCert", "Pearson": "Pearson (PTE)",
                      "Trinity College London": "Trinity College London"}
            for r in {r[3] for _, r in att}:
                nf = "PSI Services (Skills for English)" if r.startswith("PSI") else nomi_f.get(r, r)
                if f">{html.escape(nf)}</a>" not in book:
                    errori.append(f"SELT: {percorso}: fornitore {nf} dei test del livello assente da How to book")
            box = re.search(r'<section class="card aff-r".*?</section>', main, re.S)
            if box and tipo == "4-facet" and "also assesses reading and writing" not in box.group(0):
                errori.append(f"SELT: riquadro italki di {percorso} senza la frase del livello (i test {liv} valutano 4 abilità)")
            if box and tipo == "2-facet" and f"The approved {liv} tests for this application assess speaking and listening only" not in box.group(0):
                errori.append(f"SELT: riquadro italki di {percorso} senza la frase del livello")
            # percorso del partner a 5 anni: Appendix FM E-ILRP.1.6 -> Appendix KoLL 2.2(c)(ii) (frasi lette da raccolta/selt.py)
            K, F_ = D["fonti"].get("koll", {}), D["fonti"].get("fm", {})
            koll_ok = K.get("http") == 200 and F_.get("http") == 200 and "at a minimum level B2" in K.get("frasi", {}).get("b2", "") \
                and "in accordance with the requirements of Appendix KoLL" in F_.get("frasi", {}).get("ilr_partner", "")
            vis_l = html.unescape(re.sub(r"<[^>]+>", "", main))
            if liv in ("A1", "A2", "B2"):
                if not koll_ok:
                    errori.append(f"SELT: {percorso} cita Appendix KoLL e Appendix FM ma le frasi non sono lette in dati/selt.json")
                if "Appendix KoLL, paragraph 2.2(c)(ii)" not in vis_l and "Appendix KoLL paragraph 2.2(c)(ii)" not in vis_l or "E-ILRP.1.6" not in vis_l:
                    errori.append(f"SELT: {percorso} senza Appendix KoLL 2.2(c)(ii) / Appendix FM E-ILRP.1.6 per il percorso del partner")
                if "Settlement Family Life" in vis_l.split("What comes next", 1)[1].split("Where to take it", 1)[0]:
                    errori.append(f"SELT: {percorso}: \"What comes next\" rimanda ancora a Settlement Family Life per il partner")
            if liv == "B2":
                for x in ('"in accordance with the requirements of Appendix KoLL"', '"in speaking and listening, at a minimum level B2"'):
                    if html.unescape(x) not in vis_l:
                        errori.append(f"SELT: FAQ del B2 per il coniuge senza la frase {x}")
                    elif x.strip('"') not in K.get("frasi", {}).get("b2", "") + F_.get("frasi", {}).get("ilr_partner", ""):
                        errori.append(f"SELT: citazione {x} non uguale alle frasi lette")
            n_uk = sum(1 for w, _ in att if w == "uk")
            if (f"{len(att)} approved {liv} tests" not in html.unescape(re.sub(r"<[^>]+>", "", prima)) and f"approves {len(att)} tests at this level" not in html.unescape(re.sub(r"<[^>]+>", "", prima))) \
                    or f"{n_uk} taken in the UK and {len(att) - n_uk}" not in prima:
                errori.append(f"SELT: numero dei test nella prima frase di {percorso} diverso dal ricalcolo ({len(att)})")
            if liv == "B2" and (not b2_ok or "26 March 2027" not in prima):
                errori.append(f"SELT: {percorso} senza la data del B2 letta in HC 1691")
            if "FAQPage" in t:   # 29/12/2026: il FAQPage non si scrive più
                errori.append(f"SELT: FAQPage in {percorso}")
                ld_q = [x for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S) if "FAQPage" in x]
                vis = html.unescape(re.sub(r"<[^>]+>", "", main))
                for q in (json.loads(ld_q[0])["mainEntity"] if ld_q else []):
                    if q["name"] not in vis or html.unescape(re.sub(r"<[^>]+>", "", q["acceptedAnswer"]["text"])) not in vis:
                        errori.append(f"SELT: domanda del JSON-LD non uguale al testo visibile in {percorso}: {q['name']!r}")
                        break
            continue
        qui = [r for r in uk if r[2] == luogo] if dove == "uk" else [r for r in est if r[2] == luogo]
        m = len(qui)
        # 5/12/2026 (studio, V3): le pagine dei luoghi non ripetono la tabella dei livelli e la guida alla prenotazione: rimandano all'indice
        if 'id="t-test-liv"' in main or "Which level you need" in main or 'href="../#levels"' not in main or 'href="../#how-to-book"' not in main:
            errori.append(f"SELT: {percorso} ripete il blocco dei livelli o non rimanda a ../#levels e ../#how-to-book")
        if f"<strong>{m:,} approved centre{'s' if m != 1 else ''}</strong>" not in prima:
            errori.append(f"SELT: numero di centri nella prima frase di {percorso} diverso da {m}")
        tab = re.search(r'<table[^>]*id="t-centri".*?</table>', main, re.S)
        righe = re.findall(r"<tr><td>", tab.group(0)) if tab else []
        if len(righe) != m:
            errori.append(f"SELT: {len(righe)} righe nella tabella di {percorso}, attesi {m} centri")
        corpo_tab = html.unescape(tab.group(0)) if tab else ""
        for r in qui:
            nome, ind = (r[1], r[3]) if dove == "uk" else (r[1], r[4])
            if nome not in corpo_tab or ind not in corpo_tab:
                errori.append(f"SELT: centro {nome!r} o indirizzo mancante in {percorso}")
                break
        if dove == "estero":
            for c in {r[3] for r in qui}:
                if f"<td>{html.escape(c)}</td>" not in tab.group(0):
                    errori.append(f"SELT: città {c} mancante in {percorso}")
    # collegamenti dal resto del sito
    for f, link in (("index.html", 'href="uk-english-test/"'), ("uk-spouse-visa/index.html", 'href="../uk-english-test/"')):
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"SELT: {f} non rimanda alla sezione")
    return errori, n



def _voto16(m):
    """Voto minimo dell'elenco ufficiale con i separatori uniformi (11/11/2026: "Reading: 33/50: Writing" -> "Reading: 33/50; Writing")."""
    m = re.sub(r"\s+", " ", m).strip()
    return re.sub(r"(\d|Pass)(?:: |; )(Listening|Speaking|Reading|Writing):", r"\1; \2:", m)


# ---------------------------------------------------------------- 17. Irlanda: PPS assegnati per nazionalità (30/10/2026)
def _sorgente(url, nome_locale):
    """File ufficiale grezzo: da raccolta/_grezzi/ se c'è, altrimenti scaricato (None se offline o non raggiungibile)."""
    import urllib.request
    f = SITO.parent / "raccolta" / "_grezzi" / nome_locale
    if f.exists():
        return f.read_bytes()
    if "--offline" in sys.argv:
        return None
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}), timeout=60).read()
    except Exception:  # noqa: BLE001
        return None


def controlla_ppsn():
    """17. Ricalcolo indipendente da dati/ppsn.json: impronta; pagine 'nazionalità × Irlanda' attese (PPS ≥ 500 nell'ultimo anno intero
    o primi permessi Eurostat ≥ 500) tutte in sitemap; titoli ≤ 70 con l'anno; prima frase con il numero dell'anno in corso, quello
    dell'anno intero e la data della pagina gov.ie; tabella mese per mese e tabella anno per anno uguali ai dati; confronto con gli
    stessi mesi dell'anno prima; riquadro "what this number is" con le frasi di gov.ie; cifra Eurostat uguale a trasferimenti.json;
    blocco e link dalla pagina della nazionalità; colonna dell'indice. Più 10 valori a caso ricontrollati sui CSV ufficiali (letti qui
    con un lettore proprio, non con raccolta/ppsn.py)."""
    import csv
    import hashlib
    import io
    errori = []
    D = json.loads((SITO.parent / "dati" / "ppsn.json").read_text(encoding="utf-8"))
    TR = json.loads((SITO.parent / "dati" / "trasferimenti.json").read_text(encoding="utf-8"))
    cont = {"anni": D["anni"], "mesi": D["mesi"], "nazionalita": D["nazionalita"], "tutte": D["tutte"], "righe_sommate": D["righe_sommate"]}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("PPS: impronta di dati/ppsn.json diversa dal contenuto (file modificato a mano?)")
    mesi = D["mesi"]
    ult = mesi[-1]
    ytd = ult[:4] if not ult.endswith("-12") else None
    pieno = str(int(ult[:4]) - 1) if ytd else ult[:4]
    mm = int(ult[5:])
    nomi_mesi = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    def num(n):
        return f"{n:,}"
    def var(a, b):
        x = (a - b) / b * 100
        return f"{'+' if x > 0 else '−'}{abs(x):.{2 if abs(x) < 0.05 else 1}f}%"
    sitemap = sitemap_completa()
    agg = G.data_lunga(D["fonti"]["pagina"]["aggiornata"])
    eu = TR["eurostat"]["dati"]
    y1 = TR["anni"][-1]
    n = 0
    for c, x in D["nazionalita"].items():
        s = G.NAZ_TR[c][0]
        atteso = (x["anni"].get(pieno) or 0) >= 500 or ((eu.get(c, {}).get("IE", {}).get(y1) or [0])[0] or 0) >= 500
        f = SITO / "moved-to" / s / "ireland" / "index.html"
        atteso = atteso and not tolta(f"moved-to/{s}/ireland/")   # 5/12/2026: pagina tolta (controllo 44): il blocco dell'hub resta, senza link
        if f.exists() != atteso:
            errori.append(f"PPS: pagina {s}/ireland {'mancante' if atteso else 'in più'}")
        if tolta(f"moved-to/{s}/"):   # 26/12/2026: pagina della nazionalità tolta (controllo 44); i numeri restano nell'indice della sezione
            continue
        hub = (SITO / "moved-to" / s / "index.html").read_text(encoding="utf-8")
        if 'id="ireland-pps"' not in hub or (atteso and 'href="ireland/"' not in hub):
            errori.append(f"PPS: blocco o link all'Irlanda mancante nella pagina della nazionalità {s}")
        if not f.exists():
            continue
        n += 1
        percorso = f"moved-to/{s}/ireland/"
        t = f.read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and not fuori_indice(percorso):   # pagine fuori indice: controllo 34
            errori.append(f"PPS: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70 or (ytd or pieno) not in titolo:
            errori.append(f"PPS: titolo di {percorso} oltre 70 caratteri o senza l'anno: {titolo!r}")
        lead = re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)
        n_ytd = sum(x["mesi"][f"{ytd}-{m:02d}"] for m in range(1, mm + 1)) if ytd else None
        n_ytd0 = sum(x["mesi"][f"{pieno}-{m:02d}"] for m in range(1, mm + 1)) if ytd else None
        if ytd and (f"<strong>{num(n_ytd)}</strong> PPS numbers to" not in lead or f"to {nomi_mesi[mm - 1]} {ytd}" not in lead):
            errori.append(f"PPS: numero dell'anno in corso di {percorso} diverso dai dati ({n_ytd})")
        if f"<strong>{num(x['anni'][pieno])}</strong> in {pieno}" not in lead or f"file updated on {agg}" not in lead:
            errori.append(f"PPS: numero {pieno} o data della fonte di {percorso} diversi dai dati")
        if ytd and (f"was {num(n_ytd0)}" not in lead or var(n_ytd, n_ytd0) not in lead):
            errori.append(f"PPS: confronto con gli stessi mesi del {pieno} di {percorso} diverso dai dati")
        piano = html.unescape(re.sub(r"<[^>]+>", "", main))
        if "It is not a count of people who arrived" not in piano or D["fonti"]["servizio"]["frasi"][1] not in piano:
            errori.append(f"PPS: riquadro 'what this number is' incompleto in {percorso}")
        # tabella mese per mese
        tab = re.search(r'id="t-pps-mesi"[^>]*>.*?<tbody>(.*?)</tbody>', main, re.S).group(1)
        anni_m = sorted({m[:4] for m in mesi})
        for i, riga in enumerate(re.findall(r'<tr><th scope="row">(\w+)</th>(.*?)</tr>', tab)):
            if riga[0] not in nomi_mesi:
                continue
            celle = re.findall(r'data-v="(\d*)"', riga[1])
            for a, v in zip(anni_m, celle):
                atteso_v = x["mesi"].get(f"{a}-{nomi_mesi.index(riga[0]) + 1:02d}")
                if (int(v) if v else None) != atteso_v:
                    errori.append(f"PPS: {percorso} {riga[0]} {a} = {v}, atteso {atteso_v}")
        # tabella anno per anno
        tab = re.search(r'id="t-pps-anni"[^>]*>.*?<tbody>(.*?)</tbody>', main, re.S).group(1)
        righe = re.findall(r'<tr><td>(\d{4})[^<]*</td><td class="n" data-v="(\d*)">', tab)
        if len(righe) != len(D["anni"]) or any(int(v) != x["anni"][a] for a, v in righe):
            errori.append(f"PPS: tabella anno per anno di {percorso} diversa dai dati")
        r1 = eu.get(c, {}).get("IE", {}).get(y1)
        if r1 and r1[0] and r1[0] >= 100 and f"<strong>{num(r1[0])}</strong> first residence permits" not in main:
            errori.append(f"PPS: cifra Eurostat {y1} di {percorso} diversa da trasferimenti.json")
        for frase in ("Dataset", "BreadcrumbList", "CC BY 4.0", "What this number is, and what it is not"):
            if frase not in t:
                errori.append(f"PPS: manca {frase!r} in {percorso}")
    idx = (SITO / "moved-to" / "index.html").read_text(encoding="utf-8")
    if f"Ireland PPS {pieno}" not in idx or 'id="ireland"' not in idx:
        errori.append("PPS: colonna o sezione Irlanda mancanti nell'indice moved-to")
    # 10 valori a caso ricontrollati sui CSV ufficiali (lettore indipendente)
    rng = random.Random(20261030)
    grezzi = {}
    for k in ("mensile", "annuale"):
        b = _sorgente(D["fonti"][k]["url"], f"ppsn-{k}.csv")
        if b is not None and hashlib.sha256(b).hexdigest() != D["fonti"][k]["sha256"]:
            errori.append(f"PPS: il file {k} in raccolta/_grezzi/ non è quello usato per i dati (SHA-256 diverso)")
        grezzi[k] = list(csv.reader(io.StringIO(b.decode("utf-8-sig")))) if b else None
    ricontrollati = []
    if grezzi["mensile"] and grezzi["annuale"]:
        campioni = [("m", c, m) for c in D["nazionalita"] for m in mesi] + [("a", c, a) for c in D["nazionalita"] for a in D["anni"]]
        for tipo, c, k in rng.sample(campioni, 10):
            nome = D["nazionalita"][c]["nome"]
            if tipo == "m":
                etich = f"{k[:4]} {nomi_mesi[int(k[5:]) - 1]}"
                v = sum(int(r[4]) for r in grezzi["mensile"][1:] if r[2] == nome and r[1] == etich and r[4].strip().isdigit())
                dj = D["nazionalita"][c]["mesi"][k]
                pag = SITO / "moved-to" / G.NAZ_TR[c][0] / "ireland" / "index.html"
                ok_pag = True
                if pag.exists():
                    tab = re.search(r'id="t-pps-mesi"[^>]*>.*?<tbody>(.*?)</tbody>', pag.read_text(encoding="utf-8"), re.S).group(1)
                    riga = re.search(rf'<th scope="row">{nomi_mesi[int(k[5:]) - 1]}</th>(.*?)</tr>', tab).group(1)
                    ok_pag = re.findall(r'data-v="(\d*)"', riga)[sorted({m[:4] for m in mesi}).index(k[:4])] == str(v)
            else:
                v = sum(int(r[4]) for r in grezzi["annuale"][1:] if r[2] == nome and r[0] == k)
                dj = D["nazionalita"][c]["anni"][k]
                pag = SITO / "moved-to" / G.NAZ_TR[c][0] / "ireland" / "index.html"
                ok_pag = (not pag.exists()) or bool(re.search(rf'<tr><td>{k}[^<]*</td><td class="n" data-v="{v}">', pag.read_text(encoding="utf-8")))
            ricontrollati.append(f"{c} {k}: file {v}, dati {dj}, pagina {'ok' if ok_pag else 'DIVERSA'}")
            if v != dj or not ok_pag:
                errori.append(f"PPS: valore ricontrollato diverso dal file ufficiale: {c} {k} (file {v}, dati {dj})")
    return errori, n, ricontrollati


# ---------------------------------------------------------------- 18. Thailand DTV visa, ambasciata per ambasciata (30/10/2026)
def controlla_dtv(online=True):
    """18. Ricalcolo indipendente da dati/dtv.json: impronta; pagine attese (indice + sedi con domanda e con costo o regola sulla
    residenza) tutte in sitemap e nessuna in più; titoli ≤ 70; prima frase con risposta, fonte e data; righe della tabella = sedi lette,
    con costo e regola uguali ai dati; frammenti citati presenti; avviso "Not legal or immigration advice"; nessuna promessa
    sull'approvazione; link di affiliazione solo SafetyWing (sponsored noopener, riga di trasparenza, dopo le informazioni ufficiali,
    con la frase che l'assicurazione non è richiesta); collegamenti dal resto del sito. Online: 10 frammenti a caso ricontrollati
    sulle pagine ufficiali riscaricate (con --offline si salta)."""
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "dtv.json").read_text(encoding="utf-8"))
    aff = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8")).get("_safetywing_dtv", {})
    cont = {"sedi": D["sedi"], "letture": D["letture"], "generale": D["generale"], "temi": D.get("temi", {})}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("DTV: impronta di dati/dtv.json diversa dal contenuto (file modificato a mano?)")
    L = D["letture"]
    con_pag = [x["id"] for x in L if x["domanda"] and ("costo" in x or "residenza" in x)]
    sez = SITO / "thailand-dtv-visa"
    trovate = {f.parent.relative_to(sez).as_posix().replace(".", "") for f in sez.rglob("index.html")}
    attese = {a for a in set([""] + con_pag + (TEMI_DTV_SLUG if D.get("temi") else [])) if not tolta(f"thailand-dtv-visa/{a}/")}
    if trovate != attese:
        errori.append(f"DTV: pagine diverse da quelle attese (in più {sorted(trovate - attese)}, mancanti {sorted(attese - trovate)})")
    sitemap = sitemap_completa()
    letto = G.data_lunga(D["letto_il"])
    def costo(c):
        pre, post = {"GBP": ("£", ""), "USD": ("US$", ""), "EUR": ("€", ""), "THB": ("", " baht (THB)"), "MYR": ("RM", ""), "SGD": ("S$", ""),
                     "EGP": ("", " Egyptian pounds (EGP)"), "PLN": ("", " złoty (PLN)"), "INR": ("₹", ""), "CNY": ("", " yuan (CNY)")}[c["valuta"]]
        return f"{pre}{c['importo']:,}{post}"
    n = 0
    for slug in [""] + con_pag:
        f = sez / slug / "index.html" if slug else sez / "index.html"
        if not f.exists():
            continue
        n += 1
        percorso = f"thailand-dtv-visa/{slug + '/' if slug else ''}"
        t = f.read_text(encoding="utf-8")
        main = togli_wise(t.split('<main id="main">', 1)[1].split("</main>", 1)[0])  # riquadro Wise: controllo 36
        testo_main = html.unescape(re.sub(r"<[^>]+>", " ", main))
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and percorso not in SFOLTITE_V:
            errori.append(f"DTV: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70:
            errori.append(f"DTV: titolo oltre 70 caratteri in {percorso}: {titolo!r} ({len(titolo)})")
        lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)))
        if letto not in lead:
            errori.append(f"DTV: prima frase senza la data di lettura in {percorso}")
        for frase in ("Not legal or immigration advice.", "BreadcrumbList", "31 August 2026"):
            if frase not in t:
                errori.append(f"DTV: manca {frase!r} in {percorso}")
        if re.search(r"\b(guarantee[sd]?|will be approved|will get (?:a|the|your) visa|100% approval|easy approval)\b", testo_main, re.I):
            errori.append(f"DTV: promessa sull'approvazione in {percorso}")
        # affiliazione
        sw = re.findall(r'<a [^>]*href="([^"]*safetywing[^"]*)"[^>]*rel="([^"]*)"', main)
        altri_sp = [h for h in re.findall(r'<a [^>]*href="([^"]+)"[^>]*rel="[^"]*sponsored', main) if "safetywing.com" not in h]
        if altri_sp:
            errori.append(f"DTV: link sponsorizzati non ammessi in {percorso}: {altri_sp[:2]}")
        if aff.get("url") and not senza_aff(t) and not aff_tolto(percorso, "aff-d-h"):
            if len(sw) != 1 or html.unescape(sw[0][0]) != aff["url"] or sw[0][1] != "sponsored noopener":
                errori.append(f"DTV: riquadro SafetyWing assente, doppio o con rel sbagliato in {percorso}")
            if G.MON.RIGA_EN not in main or "Insurance is not a DTV requirement" not in main or "does not change the decision on your visa" not in main:
                errori.append(f"DTV: riga di trasparenza o frase 'assicurazione non richiesta' mancanti in {percorso}")
            if main.find("safetywing") < main.find("What the official page says" if slug else 'id="table"'):
                errori.append(f"DTV: SafetyWing prima delle informazioni ufficiali in {percorso}")
        elif sw:
            errori.append(f"DTV: link SafetyWing in {percorso} ma voce spenta in dati/affiliati.json")
        if slug:
            x = next(y for y in L if y["id"] == slug)
            if "costo" in x and costo(x["costo"]) not in lead:
                errori.append(f"DTV: costo di {slug} nella prima frase diverso dai dati ({costo(x['costo'])})")
            for campo in ("costo", "residenza", "saldo"):
                if campo in x and html.escape(x[campo]["frammento"].rstrip("."), quote=False) not in main:
                    errori.append(f"DTV: frammento {campo} di {slug} non citato nella pagina")
            agg = G.data_lunga(max(p["modificata"] for p in x["pagine"]))
            if agg not in lead:
                errori.append(f"DTV: data di modifica della pagina ufficiale mancante nella prima frase di {slug}")
        else:
            tab = re.search(r'id="t-dtv">.*?<tbody>(.*?)</tbody>', main, re.S).group(1)
            righe = re.findall(RE_TR_V, tab, re.S)
            if len(righe) != len(L):
                errori.append(f"DTV: la tabella dell'indice ha {len(righe)} righe, attese {len(L)}")
            for x in L:
                riga = next((r for r in righe if re.search(rf'>{re.escape(html.escape(x["sede"], quote=False))}<', r)), None)
                if not riga:
                    errori.append(f"DTV: riga di {x['sede']} mancante nell'indice")
                    continue
                if ("costo" in x and costo(x["costo"]) not in html.unescape(riga)) or ("costo" not in x and "Not written on the page" not in riga):
                    errori.append(f"DTV: costo di {x['sede']} nell'indice diverso dai dati")
                if "residenza" in x and html.escape(x["residenza"]["frammento"].rstrip("."), quote=False) not in riga:
                    errori.append(f"DTV: regola sulla residenza di {x['sede']} nell'indice diversa dai dati")
                if html.escape(x["pagine"][0]["url"]) not in riga and x["pagine"][0]["url"] not in riga:
                    errori.append(f"DTV: link ufficiale di {x['sede']} mancante nell'indice")
            altre = re.search(r'id="t-altre">.*?<tbody>(.*?)</tbody>', main, re.S).group(1)
            if len(re.findall(r"<tr>", altre)) + len(L) != len(D["sedi"]):
                errori.append("DTV: sedi lette + altre sedi diverso dall'elenco ufficiale")
            for v in ("vientiane", "london", "washington-dc"):
                x = next(y for y in L if y["id"] == v)
                if costo(x["costo"]) not in lead:
                    errori.append(f"DTV: costo di {v} mancante nella prima frase dell'indice")
            if "60 countries and territories" not in main or "15 September 2026" not in main:
                errori.append("DTV: sezione sull'esenzione di 30 giorni mancante o incompleta")
    for f, link in (("index.html", 'href="thailand-dtv-visa/"'), ("digital-nomad-visa-income-requirements/index.html", 'href="../thailand-dtv-visa/"'),
                    ("how-it-works/index.html", 'href="../thailand-dtv-visa/"')):
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"DTV: {f} non rimanda alla sezione")
    if "Thailand (DTV)," in (SITO / "digital-nomad-visa-income-requirements" / "index.html").read_text(encoding="utf-8"):
        errori.append("DTV: la pagina dei nomadi elenca ancora la Thailandia tra i visti non coperti")
    if D.get("temi"):
        e_t, n_t = _controlla_dtv_temi(D, aff, sitemap, letto, costo)
        errori += e_t
        n += n_t
    # 10 frammenti a caso ricontrollati sulle pagine ufficiali riscaricate (dal 7/11/2026 anche quelli delle pagine per tema: 6 + 6)
    ricontrollati = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import dtv as R  # solo per scaricare e normalizzare il testo nello stesso modo
        rng = random.Random(20261030)
        campioni = [(x["id"], campo, v) for x in L for campo in ("costo", "residenza", "saldo") if campo in x for v in [x[campo]]]
        campioni += [(x["id"], "altre", a) for x in L for a in x.get("altre", [])]
        da_leggere = [(f"{sid} {campo}", next(y for y in L if y["id"] == sid)["pagine"][v["p"]]["url"], v["frammento"], False)
                      for sid, campo, v in rng.sample(campioni, 6 if D.get("temi") else 10)]
        temi = [(f"tema {k}.{nome}", t["url"], f, "thaiembassy.org" not in t["url"]) for k, t in D.get("temi", {}).items() for nome, f in t["frammenti"].items()]
        da_leggere += rng.sample(temi, min(6, len(temi)))
        for etichetta, u, fr, generico in da_leggere:
            letta = R.leggi_generico(u) if generico else R.leggi(u)
            ok = letta["ok"] and fr in letta["_testo"]
            ricontrollati.append(f"{etichetta}: {'presente' if ok else 'ASSENTE'} ({fr[:50]}…)")
            if not ok:
                errori.append(f"DTV: frammento non più nella pagina ufficiale: {etichetta} ({u})")
    return errori, n, ricontrollati


# pagine per tema della sezione DTV (7/11/2026): slug scritti qui, non presi da genera.py
TEMI_DTV_SLUG = ["fee", "requirements", "duration-and-extension", "soft-power-activities", "proof-of-funds", "dtv-vs-ltr-elite-retirement"]


def _controlla_dtv_temi(D, aff, sitemap, letto, costo):
    """18 (dal 7/11/2026): le 6 pagine per tema. Sitemap, titolo ≤ 70 con l'anno, prima frase con la data, avviso, nessuna promessa;
    citazioni “…” = frammenti ufficiali salvati; FAQ = ricerche salvate (domanda/domanda_temi) e JSON-LD = testo; SafetyWing dopo la prima
    tabella e solo lui; tabelle ricalcolate con i cambi di dati/cambi.json (costo in valuta, euro, dollari; 500.000 baht; conteggio delle
    attività; tariffe di Londra e Thailand Privilege); tabella per nazionalità = elenco delle sedi; collegamenti da indice, sedi e home."""
    errori = []
    n = 0
    L = D["letture"]
    T = D["temi"]
    anno = D["letto_il"][:4]
    C = json.loads((SITO.parent / "dati" / "cambi.json").read_text(encoding="utf-8"))["tassi"]
    def eur(v, x):
        return x if v == "EUR" else (x / C[v] if v in C else None)
    frammenti = ([f for t in T.values() for f in t["frammenti"].values()] + [g for x in D["generale"].values() for g in x["frammenti"]]
                 + [x[c]["frammento"] for x in L for c in ("costo", "residenza", "saldo") if c in x] + [a["frammento"] for x in L for a in x.get("altre", [])])
    salvati = {f: (D.get(f) or {}).get("query", {}) for f in ("domanda", "domanda_temi")}
    if [s_ for s_, _ in G.PAG_TEMI_DTV] != TEMI_DTV_SLUG:
        errori.append("DTV temi: elenco delle pagine in genera.py diverso da quello atteso")
    # FAQ registrate: si rigenerano le pagine DTV senza scriverle
    orig = G.pagina
    G.pagina = lambda *a, **k: None
    try:
        G.FAQ_DTV.clear()
        G.genera_dtv()
    finally:
        G.pagina = orig
    def faq_ok(percorso, t, main, uguali=True):
        reg = G.FAQ_DTV.get(percorso, [])
        parte = main.split("Questions people ask", 1)[-1]
        h3 = [html.unescape(x) for x in re.findall(r"<h3>(.*?)</h3>", parte)]
        dom = [d for *_, d in reg]
        if not reg or (uguali and h3 != dom) or (not uguali and not set(dom) <= set(h3)):
            errori.append(f"DTV {percorso}: domande della FAQ diverse da quelle legate a ricerche salvate")
        for fonte, k, sug, d in reg:
            if sug not in (salvati[fonte].get(k) or []):
                errori.append(f"DTV {percorso}: la domanda {d!r} non viene da una ricerca salvata ({fonte} {k} -> {sug!r})")
        risposte = [_testo29(x) for x in re.findall(r"</h3><p>(.*?)</p>", parte, re.S)]
        ld = next((json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S) if '"FAQPage"' in x), None)
        if ld is not None:   # 29/12/2026: il FAQPage non si scrive più (le domande restano visibili, da ricerche salvate)
            errori.append(f"DTV {percorso}: FAQPage nel JSON-LD (tolto il 29/12/2026)")
    pagine = {}
    for slug in TEMI_DTV_SLUG:
        percorso = f"thailand-dtv-visa/{slug}/"
        f = SITO / percorso / "index.html"
        if tolta(percorso):   # 26/12/2026: pagina tolta (controllo 44)
            continue
        if not f.exists():
            errori.append(f"DTV temi: {percorso} mancante")
            continue
        n += 1
        t = f.read_text(encoding="utf-8")
        main = togli_wise(t.split('<main id="main">', 1)[1].split("</main>", 1)[0])  # riquadro Wise: controllo 36
        pagine[slug] = main
        testo_main = html.unescape(re.sub(r"<[^>]+>", " ", main))
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap:
            errori.append(f"DTV temi: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70 or anno not in titolo:
            errori.append(f"DTV temi: titolo oltre 70 caratteri o senza l'anno in {percorso}: {titolo!r}")
        lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)))
        if letto not in lead:
            errori.append(f"DTV temi: prima frase senza la data di lettura in {percorso}")
        for frase in ("Not legal or immigration advice.", "BreadcrumbList"):
            if frase not in t:
                errori.append(f"DTV temi: manca {frase!r} in {percorso}")
        if re.search(r"\b(guarantee[sd]?|will be approved|will get (?:a|the|your) visa|100% approval|easy approval)\b", testo_main, re.I):
            errori.append(f"DTV temi: promessa sull'approvazione in {percorso}")
        for q in re.findall(r"“([^”]+)”", html.unescape(main)):
            if not any(q.rstrip(".").strip() in fr for fr in frammenti):
                errori.append(f"DTV temi {percorso}: citazione non presente nei frammenti ufficiali: {q[:80]!r}")
        sw = re.findall(r'<a [^>]*href="([^"]*safetywing[^"]*)"[^>]*rel="([^"]*)"', main)
        altri_sp = [h for h in re.findall(r'<a [^>]*href="([^"]+)"[^>]*rel="[^"]*sponsored', main) if "safetywing.com" not in h]
        if altri_sp:
            errori.append(f"DTV temi: link sponsorizzati non ammessi in {percorso}: {altri_sp[:2]}")
        if aff.get("url") and not senza_aff(t) and not aff_tolto(percorso, "aff-d-h"):
            if len(sw) != 1 or html.unescape(sw[0][0]) != aff["url"] or sw[0][1] != "sponsored noopener":
                errori.append(f"DTV temi: riquadro SafetyWing assente, doppio o con rel sbagliato in {percorso}")
            if G.MON.RIGA_EN not in main or "Insurance is not a DTV requirement" not in main:
                errori.append(f"DTV temi: riga di trasparenza o frase 'assicurazione non richiesta' mancanti in {percorso}")
            if main.find("safetywing") < main.find("<table"):
                errori.append(f"DTV temi: SafetyWing prima delle informazioni ufficiali in {percorso}")
        elif sw:
            errori.append(f"DTV temi: link SafetyWing in {percorso} ma voce spenta")
        if 'href="../"' not in main or any(f'href="../{x}/"' not in main for x in TEMI_DTV_SLUG if x != slug and not tolta(f"thailand-dtv-visa/{x}/")):
            errori.append(f"DTV temi: {percorso} non rimanda all'indice o alle altre pagine per tema")
        faq_ok(percorso, t, main)
    def righe(main, id_tab):
        m = re.search(rf'id="{id_tab}">.*?<tbody>(.*?)</tbody>', main, re.S)
        return re.findall(RE_TR_V, m.group(1), re.S) if m else []
    # costo
    if "fee" in pagine:
        main = pagine["fee"]
        cc = [x for x in L if "costo" in x]
        rr = righe(main, "t-costo")
        if len(rr) != len(cc):
            errori.append(f"DTV fee: {len(rr)} righe, attese {len(cc)}")
        ordine = sorted(cc, key=lambda x: (eur(x["costo"]["valuta"], x["costo"]["importo"]) is None, eur(x["costo"]["valuta"], x["costo"]["importo"]) or 0, x["sede"]))
        for x, r in zip(ordine, rr):
            r_ = html.unescape(r)
            c = x["costo"]
            e = eur(c["valuta"], c["importo"])
            u = c["importo"] if c["valuta"] == "USD" else (e * C["USD"] if e else None)
            if x["sede"] not in r_ or costo(c) not in r_:
                errori.append(f"DTV fee: riga fuori ordine o costo diverso per {x['sede']}")
            if e and f"€{round(e):,}<" not in r_:
                errori.append(f"DTV fee: euro di {x['sede']} diverso dal ricalcolo ({round(e):,})")
            if u and f"US${round(u):,}<" not in r_:
                errori.append(f"DTV fee: dollari di {x['sede']} diversi dal ricalcolo ({round(u):,})")
            if x["pagine"][c["p"]]["url"] not in r_:
                errori.append(f"DTV fee: link ufficiale di {x['sede']} mancante")
        con_e = [x for x in ordine if eur(x["costo"]["valuta"], x["costo"]["importo"])]
        kpi = html.unescape(re.search(r'<div class="kpi">(.*?)</div></div>', main, re.S).group(1))
        for x, cosa in ((con_e[0], "lowest"), (con_e[-1], "highest")):
            e = eur(x["costo"]["valuta"], x["costo"]["importo"])
            if f"<b>€{round(e):,}</b><span>{cosa}: {x['sede']}, {costo(x['costo'])}" not in kpi:
                errori.append(f"DTV fee: riquadro, costo {cosa} diverso dal ricalcolo ({x['sede']}, €{round(e):,})")
        lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)))
        for v, imp in (("GBP", 300), ("USD", 400), ("EUR", 350), ("INR", 30000), ("THB", 10000)):
            gr = [x for x in cc if (x["costo"]["valuta"], x["costo"]["importo"]) == (v, imp)]
            if gr and (costo(gr[0]["costo"]) not in lead or any(x["sede"].replace(", DC", " DC") not in lead for x in gr)):
                errori.append(f"DTV fee: gruppo {v} {imp} incompleto nella prima frase")
    # requisiti: tabella per nazionalità
    if "requirements" in pagine:
        rr = righe(pagine["requirements"], "t-nazionalita")
        if len(rr) != len(G.NAZ_DTV):
            errori.append("DTV requirements: righe per nazionalità diverse da NAZ_DTV")
        alias = {"United States": "United States of America", "Russia": "Russian Federation"}
        for (chi, paese, sug), r in zip(G.NAZ_DTV, rr):
            if not any(sug in (v or []) for q in salvati.values() for v in q.values()):
                errori.append(f"DTV requirements: la riga {chi} non viene da una ricerca salvata ({sug!r})")
            sedi = [s_ for s_ in D["sedi"] if s_["paese"] in (paese, alias.get(paese))]
            celle = re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)
            if len(celle) < 2 or len(re.split(r"<br>", celle[1])) != len(sedi) or any(html.escape(s_["sede"], quote=False) not in celle[1] for s_ in sedi):
                errori.append(f"DTV requirements: sedi di {paese} diverse dall'elenco ufficiale")
            per_host = {x["sito"].split("//")[1]: x for x in L}
            for s_, voce in zip(sorted(sedi, key=lambda s_: (s_["tipo"] != "Embassy", s_["sede"])), re.split(r"<br>", celle[1]) if len(celle) > 1 else []):
                x = per_host.get(re.match(r"https?://([^/]+)", s_["sito"]).group(1).replace("www.", ""))
                attesa = ("fee " + costo(x["costo"])) if x and "costo" in x else ("DTV page read, fee not written in its text" if x else None)
                if not re.sub(r"<[^>]+>", "", html.unescape(voce)).startswith((x["sede"] if x else s_["sede"]) + ": ") or (attesa and attesa not in html.unescape(voce)):
                    errori.append(f"DTV requirements: voce di {s_['sede']} nella tabella per nazionalità diversa dai dati")
    # attività soft power: conteggi ricalcolati
    if "soft-power-activities" in pagine:
        fonti = [("londra_dtv_sp", "dtv2"), ("washington_dtv", "dtv2"), ("budapest_dtv", "attivita"), ("phnompenh_dtv", "attivita"),
                 ("telaviv_dtv", "attivita"), ("canberra_dtv", "attivita"), ("hcm_dtv", "attivita"), ("savannakhet_dtv", "attivita")]
        testi = [T[k]["frammenti"][nm].lower() for k, nm in fonti]
        for nome, pat in (("Muay Thai", r"muay ?thai"), ("Thai cooking or culinary training", r"cooking|culinary"), ("Medical treatment", r"medical"),
                          ("Sports training", r"sport"), ("Seminars", r"seminar"), ("Music festivals", r"music festival")):
            k_ = sum(1 for x in testi if re.search(pat, x))
            if f">{nome}</th><td class=\"n\" data-v=\"{k_}\">{k_} of {len(fonti)}<" not in pagine["soft-power-activities"]:
                errori.append(f"DTV soft power: conteggio di {nome} diverso dal ricalcolo ({k_})")
    # prova dei fondi
    if "proof-of-funds" in pagine:
        main = pagine["proof-of-funds"]
        cs = [x for x in L if "saldo" in x]
        rr = righe(main, "t-fondi")
        if len(rr) != len(cs):
            errori.append(f"DTV proof of funds: {len(rr)} righe, attese {len(cs)}")
        e500 = 500000 / C["THB"]
        if f"€{round(e500):,}" not in html.unescape(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)):
            errori.append("DTV proof of funds: 500.000 baht in euro diverso dal ricalcolo nella prima frase")
        for x in cs:
            r_ = next((html.unescape(r) for r in rr if f'>{html.escape(x["sede"], quote=False)}<' in r), None)
            if not r_ or x["saldo"]["frammento"].rstrip(".") not in r_:
                errori.append(f"DTV proof of funds: riga di {x['sede']} mancante o senza il frammento")
                continue
            loc = G.SALDO_LOCALE_DTV.get(x["id"])
            if loc and f"{loc[1]:,}" not in x["saldo"]["frammento"]:
                errori.append(f"DTV proof of funds: importo locale di {x['sede']} non nel frammento ufficiale")
            e = eur(*loc) if loc else e500
            if e and f"€{round(e):,}<" not in r_:
                errori.append(f"DTV proof of funds: euro di {x['sede']} diverso dal ricalcolo ({round(e):,})")
    # confronto con gli altri visti: tariffe di Londra e Thailand Privilege dai frammenti
    if "dtv-vs-ltr-elite-retirement" in pagine:
        tab = html.unescape("".join(righe(pagine["dtv-vs-ltr-elite-retirement"], "t-confronto")))
        tar = T["londra_tariffe"]["frammenti"]
        for k in ("ltr", "oa", "ox", "non_imm"):
            v = int(re.search(r"\| ([\d,]+) \|$", tar[k]).group(1).replace(",", ""))
            if f"£{v:,}" not in tab:
                errori.append(f"DTV confronto: tariffa {k} (£{v:,}) assente dalla tabella")
        pv = re.search(r"THB ([\d,]+)", T["privilege"]["frammenti"]["bronze"]).group(1)
        lon = next(x for x in L if x["id"] == "london")
        if f"THB {pv}" not in tab or costo(lon["costo"]) not in tab:
            errori.append("DTV confronto: Thailand Privilege o costo DTV di Londra diversi dai frammenti")
        bt = int(re.search(r"([\d,]+) Baht per person", T["boi_ltr"]["frammenti"]["tassa_thai"]).group(1).replace(",", ""))
        if f"about €{round(bt / C['THB']):,})" not in tab or T["boi_ltr"]["frammenti"]["tassa_estero"] not in tab:
            errori.append("DTV confronto: tassa LTR del BOI (in Thailandia, in euro, all'estero) assente o diversa dal ricalcolo")
    if "requirements" in pagine:
        m_r = html.unescape(pagine["requirements"])
        for k, nm in (("londra_dtv", "non_cittadini"), ("washington_dtv", "green_card")):
            if T[k]["frammenti"][nm] not in m_r:
                errori.append(f"DTV requirements: manca il documento per i non cittadini {k}.{nm}")
        if "Your passport does not change" in m_r or "not limited by nationality" in m_r:
            errori.append("DTV requirements: frase sulla nazionalità corretta dalla revisione ancora presente")
    f_la = SITO / "thailand-dtv-visa" / "los-angeles" / "index.html"
    if f_la.exists():
        la = next(x for x in L if x["id"] == "los-angeles")
        lead_la = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', f_la.read_text(encoding="utf-8"), re.S).group(1)))
        if (f"fee table updated on {G.data_lunga(la['pagine'][la['costo']['p']]['modificata'])}" not in lead_la
                or f"DTV page updated on {G.data_lunga(la['pagine'][0]['modificata'])}" not in lead_la):
            errori.append("DTV: Los Angeles, la prima frase non distingue la data della pagina DTV e quella della tabella delle tariffe")
    # durata: le tre frasi di Londra nella tabella
    if "duration-and-extension" in pagine:
        for nm in ("validita", "soggiorno", "estensione"):   # "uscita" tolta il 18/11/2026: Londra non lo scrive più
            if html.escape(T["londra_dtv"]["frammenti"][nm], quote=False) not in pagine["duration-and-extension"].replace("&#x27;", "'"):
                errori.append(f"DTV durata: frase {nm} di Londra assente")
    # indice e sedi: FAQ legate alle ricerche, link alle pagine per tema
    t_i = (SITO / "thailand-dtv-visa" / "index.html").read_text(encoding="utf-8")
    m_i = t_i.split('<main id="main">', 1)[1].split("</main>", 1)[0]
    faq_ok("thailand-dtv-visa/", t_i, m_i)
    if any(f'href="{x}/"' not in m_i for x in TEMI_DTV_SLUG if not tolta(f"thailand-dtv-visa/{x}/")):
        errori.append("DTV: l'indice non rimanda a tutte le pagine per tema")
    for percorso in [p_ for p_ in G.FAQ_DTV if p_ != "thailand-dtv-visa/" and p_.count("/") == 2 and p_.split("/")[1] not in TEMI_DTV_SLUG and not tolta(p_)]:
        t_s = (SITO / percorso / "index.html").read_text(encoding="utf-8")
        faq_ok(percorso, t_s, t_s.split('<main id="main">', 1)[1].split("</main>", 1)[0], uguali=False)
    home = (SITO / "index.html").read_text(encoding="utf-8")
    # 5/12/2026 (studio AdSense, V7): la home ha 4 blocchi e collega l'indice della sezione; le pagine per tema stanno nell'indice (sopra)
    if 'href="thailand-dtv-visa/"' not in home:
        errori.append("DTV: la home non rimanda all'indice della sezione")
    return errori, n

# ---------------------------------------------------------------- 19-20. Sezioni per studenti: US OPT e UK Graduate visa (30/10/2026)
from datetime import date as _date, timedelta as _td
import calendar as _cal


def _d(s):
    try:
        return _date.fromisoformat(s) if s else None
    except ValueError:
        return None


def _am(d, n):
    """Aggiunge n mesi; se il giorno non esiste nel mese di arrivo, ultimo giorno del mese."""
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    return _date(y, m + 1, min(d.day, _cal.monthrange(y, m + 1)[1]))


def py_finestra(fine, dso, k):
    e = _d(fine)
    if not e:
        return None
    r = {"apre": (e - _td(k["prima"])).isoformat(), "chiude": (e + _td(k["dopo"])).isoformat(), "limite": "fine",
         "inizio_max": (e + _td(k["inizio"])).isoformat(), "chiude_30": (e + _td(k["nuova"])).isoformat()}
    d = _d(dso)
    if d:
        l = (d + _td(k["dso"])).isoformat()
        r["dso_entro"] = l
        if l < r["chiude"]:
            r["chiude"], r["limite"] = l, "dso"
        r["chiude_30"] = min(r["chiude_30"], l)
        if d.isoformat() > r["apre"]:
            r["apre"], r["apre_dso"] = d.isoformat(), True
    r["impossibile"] = r["apre"] > r["chiude"]
    return r


def py_disoccupazione(inizio, limite, usati, oggi):
    s = _d(inizio)
    if not s:
        return None
    r = {"limite": limite, "ultimo": (s + _td(limite - 1)).isoformat(), "oltre": (s + _td(limite)).isoformat()}
    if usati is not None:
        u = max(0, int(usati))
        r["usati"], r["rimasti"] = u, max(0, limite - u)
        if r["rimasti"] > 0:
            r["ultimo_da_oggi"] = (_d(oggi) + _td(r["rimasti"] - 1)).isoformat()
    return r


def py_stem(scad, dso, k):
    e = _d(scad)
    if not e:
        return None
    r = {"apre": (e - _td(k["prima"])).isoformat(), "scade": e.isoformat(), "proroga_fino": (e + _td(k["proroga"])).isoformat()}
    d = _d(dso)
    if d:
        r["dso_entro"] = (d + _td(k["dso"])).isoformat()
        if d.isoformat() > r["apre"]:
            r["apre"], r["apre_dso"] = d.isoformat(), True
    r["impossibile"] = r["apre"] >= r["scade"] or bool(r.get("dso_entro") and r["dso_entro"] < r["apre"])
    return r


def py_graduate(dom, tipo, dec, scad, k):
    a = _d(dom)
    if not a:
        return None
    m = k["m_phd"] if tipo == "phd" else (k["m_prima"] if dom < k["cambio"] else k["m_dopo"])
    d8 = a + _td(k["sett"] * 7)
    r = {"mesi": m, "prima_del_cambio": dom < k["cambio"], "giorni_al_cambio": (_d(k["cambio"]) - a).days, "fine_subito": _am(a, m).isoformat(),
         "decisione_8": d8.isoformat(), "fine_8": _am(d8, m).isoformat()}
    d = _d(dec)
    if d:
        if d.isoformat() < dom:
            r["dec_errore"] = True
        else:
            r["decisione"], r["fine"] = d.isoformat(), _am(d, m).isoformat()
    s = _d(scad)
    if s:
        r["scad"], r["tardi"] = s.isoformat(), dom >= s.isoformat()
    return r


def py_costo(mesi, adulti, figli, k):
    ia, im = k["ihs_a"] * mesi / 12, k["ihs_m"] * mesi / 12
    t, i = (adulti + figli) * k["tassa"], adulti * ia + figli * im
    return {"tasse": t, "ihs": i, "totale": t + i, "ihs_adulto": ia, "ihs_figlio": im, "persone": adulti + figli}


def casi_studio(seme=30, n=400):
    rng = random.Random(seme)
    def gd(a="2026-01-01", b="2028-12-31"):
        x, y = _date.fromisoformat(a), _date.fromisoformat(b)
        return (x + _td(rng.randint(0, (y - x).days))).isoformat()
    fissi = [("finestra", ["2026-12-18", "", None]), ("finestra", ["2027-05-15", "2027-06-01", None]), ("finestra", ["2027-08-31", "2027-05-20", None]),
             ("disoccupazione", ["2026-06-01", 90, 20, "2026-10-30"]), ("disoccupazione", ["2027-01-10", 150, None, "2026-10-30"]),
             ("stem", ["2027-03-31", "", None]), ("stem", ["2026-11-15", "2026-11-20", None]),
             ("graduate", ["2026-12-31", "altro", "", "", None]), ("graduate", ["2027-01-01", "altro", "2027-02-20", "", None]),
             ("graduate", ["2028-08-31", "altro", "", "", None]), ("graduate", ["2027-03-10", "phd", "", "2027-02-01", None]),
             ("costo", [18, 2, 1, None]), ("costo", [24, 1, 0, None]), ("costo", [36, 3, 2, None])]
    casuali = []
    for _ in range(n):
        tipo = rng.choice(["finestra", "disoccupazione", "stem", "graduate", "costo"])
        if tipo == "finestra":
            f = gd()
            casuali.append((tipo, [f, rng.choice(["", (_d(f) + _td(rng.randint(-120, 90))).isoformat()]), None]))
        elif tipo == "disoccupazione":
            casuali.append((tipo, [gd(), rng.choice([90, 150]), rng.choice([None, rng.randint(0, 160)]), gd("2026-10-01", "2027-12-31")]))
        elif tipo == "stem":
            f = gd()
            casuali.append((tipo, [f, rng.choice(["", (_d(f) + _td(rng.randint(-150, 30))).isoformat()]), None]))
        elif tipo == "graduate":
            a = gd("2026-06-01", "2028-06-30")
            casuali.append((tipo, [a, rng.choice(["altro", "phd"]), rng.choice(["", (_d(a) + _td(rng.randint(-10, 200))).isoformat()]),
                                   rng.choice(["", gd("2026-06-01", "2028-06-30")]), None]))
        else:
            casuali.append((tipo, [rng.choice([18, 24, 36]), rng.randint(1, 4), rng.randint(0, 4), None]))
    return fissi + casuali


def confronta_js_studio(file_pagina, k_tutti):
    """Esegue con node il JS dei calcolatori preso dalla pagina pubblicata e lo confronta con le funzioni Python qui sopra."""
    t = (SITO / file_pagina).read_text(encoding="utf-8")
    js = next(s for s in re.findall(r"<script>(.*?)</script>", t, re.S) if "window.CALC_STUDIO=C" in s)
    casi = casi_studio()
    prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js +
            "\nvar K=" + json.dumps(k_tutti) + ";var CASI=" + json.dumps(casi) + ";var C=window.CALC_STUDIO;var out=CASI.map(function(c){var a=c[1];"
            "if(c[0]==='finestra')return C.finestra(a[0],a[1],K.finestra);if(c[0]==='disoccupazione')return C.disoccupazione(a[0],a[1],a[2]===null?'':a[2],a[3]);"
            "if(c[0]==='stem')return C.stem(a[0],a[1],K.stem);if(c[0]==='graduate')return C.graduate(a[0],a[1],a[2],a[3],K.graduate);"
            "return C.costo(a[0],a[1],a[2],K.graduate);});console.log(JSON.stringify(out));")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(prog)
    r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return [f"JS dei calcolatori non eseguibile: {r.stderr[-300:]}"], 0
    ris = json.loads(r.stdout)
    errori = []
    for (tipo, a), j in zip(casi, ris):
        if tipo == "finestra":
            p = py_finestra(a[0], a[1], k_tutti["finestra"])
        elif tipo == "disoccupazione":
            p = py_disoccupazione(a[0], a[1], a[2], a[3])
        elif tipo == "stem":
            p = py_stem(a[0], a[1], k_tutti["stem"])
        elif tipo == "graduate":
            p = py_graduate(a[0], a[1], a[2], a[3], k_tutti["graduate"])
        else:
            p = py_costo(a[0], a[1], a[2], k_tutti["graduate"])
        if p != j:
            errori.append(f"calcolatore {tipo} {a}: JS {j} ≠ Python {p}")
    return errori[:10], len(casi)


def _pagine_sezione(sez, attese, errori, nome, affiliati=False):
    attese = type(attese)(a for a in attese if not a or not tolta(f"{sez}{a}/"))  # 5/12/2026: le pagine tolte non si generano
    cart = SITO / sez.rstrip("/")
    trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")}
    if trovate != set(attese):
        errori.append(f"{nome}: pagine diverse da quelle attese (in più {sorted(trovate - set(attese))}, mancanti {sorted(set(attese) - trovate)})")
    sitemap = sitemap_completa()
    out = {}
    for s in attese:
        f = cart / s / "index.html" if s else cart / "index.html"
        if not f.exists():
            continue
        percorso = f"{sez}{s + '/' if s else ''}"
        t = f.read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and not fuori_indice(percorso):   # pagine fuori indice: controllo 34
            errori.append(f"{nome}: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70:
            errori.append(f"{nome}: titolo oltre 70 caratteri in {percorso} ({len(titolo)})")
        for x in ("BreadcrumbList", "Not legal or immigration advice.", 'rel="canonical"'):
            if x not in t and not (x == 'rel="canonical"' and fuori_indice(percorso)):
                errori.append(f"{nome}: manca {x!r} in {percorso}")
        if not affiliati and re.search(r'rel="[^"]*sponsored', main):
            errori.append(f"{nome}: link sponsorizzato in {percorso} (nessuna affiliazione prevista in questa sezione)")
        lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)))
        out[s] = (t, main, html.unescape(re.sub(r"<[^>]+>", " ", main)), lead, percorso)
    return out


def controlla_opt(online=True):
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "opt.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "federal_register", "ecfr")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("OPT: impronta di dati/opt.json diversa dal contenuto")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    fr = D["federal_register"]
    letto = G.data_lunga(D["letto_il"])
    attese = ["", "opt-application-deadline-calculator", "opt-unemployment-days", "stem-opt-extension-fee", "opt-fee-proposal", "opt-grace-period"]
    P = _pagine_sezione("us-opt/", attese, errori, "OPT")
    usd = lambda n: f"${n:,}"  # noqa: E731
    k_fin = {"prima": L["finestra"]["prima"], "dopo": L["finestra"]["dopo"], "dso": L["finestra"]["dso"], "inizio": L["inizio_max"], "nuova": L["regola_30"]}
    k_stem = {"prima": L["finestra_stem"]["prima"], "dso": L["finestra_stem"]["dso"], "proroga": L["proroga_stem"]}
    k_dis = {"opt": L["disoccupazione"], "stem": L["disoccupazione_stem"]}
    if L["finestra"] != L["finestra_opt"] or L["disoccupazione_uscis"] != k_dis or L["mesi_opt"] != L["mesi_opt_uscis"] or L["finestra_stem_i765"] != L["finestra_stem"]["prima"]:
        errori.append("OPT: due fonti ufficiali danno valori diversi per la stessa regola (letture)")
    calcolatori = {"": ("finestra", "disoccupazione"), "opt-application-deadline-calculator": ("finestra",), "opt-unemployment-days": ("disoccupazione",),
                   "stem-opt-extension-fee": ("stem",), "opt-grace-period": ("finestra",), "opt-fee-proposal": ()}
    costanti = {"finestra": k_fin, "disoccupazione": k_dis, "stem": k_stem}
    for s, (t, main, testo, lead, percorso) in P.items():
        if letto not in lead or re.search(r"\. [A-Z]", lead.split(letto)[0]):
            errori.append(f"OPT: data di lettura non nella prima frase in {percorso}")
        primo = lead.split(f"{letto}")[0]
        if not re.search(r"USCIS|SEVP|Federal Register", primo):
            errori.append(f"OPT: prima frase senza la fonte prima della data in {percorso}")
        for tipo in calcolatori[s]:
            m = re.search(rf'data-studio="{tipo}" data-k=\'(.*?)\'', main)
            if not m or json.loads(m.group(1)) != costanti[tipo]:
                errori.append(f"OPT: calcolatore {tipo} assente o con costanti diverse dai dati in {percorso}")
        if calcolatori[s] and "window.CALC_STUDIO=C" not in t:
            errori.append(f"OPT: script dei calcolatori mancante in {percorso}")
        if usd(L["proposta_importi"]["iniziale"]) in testo:
            pezzi = re.split(r"[.:|]\s", html.unescape(re.sub(r"<[^>]+>", " | ", main)))
            for frase in [x for x in pezzi if "$70,000" in x]:
                if re.search(r"\b(is|are) (now )?in force|takes effect on|must pay \$70", frase) and "not in force" not in frase and "Is the" not in frase:
                    errori.append(f"OPT: frase che presenta la proposta come regola in {percorso}: {frase.strip()[:120]}")
    if "" in P:
        t, main, testo, lead, _ = P[""]
        for x in (usd(L["tassa_online"]), usd(L["tassa_carta"]), usd(L["premium"]), f'{L["finestra"]["prima"]} days', f'{L["finestra"]["dopo"]} days',
                  f'{k_dis["opt"]} days', f'{k_dis["stem"]} days', f'{L["mesi_stem"]} months', "Proposal", "Final rule vacated", "In force"):
            if x not in testo:
                errori.append(f"OPT: indice senza {x!r}")
        for u in [v["url"] for v in D["fonti"].values()] + [v["html_url"] for v in fr.values()]:
            if html.escape(u) not in main and u not in main:
                errori.append(f"OPT: fonte non citata nell'indice: {u}")
    if "stem-opt-extension-fee" in P:
        testo = P["stem-opt-extension-fee"][2]
        for x in (usd(L["tassa_online"]), usd(L["tassa_carta"]), usd(L["premium"]), f'{L["proroga_stem"]} days', usd(L["proposta_importi"]["successiva"])):
            if x not in testo:
                errori.append(f"OPT: pagina STEM senza {x!r}")
    if "opt-fee-proposal" in P:
        testo = P["opt-fee-proposal"][2]
        for x in ("$70,000", "$30,000", "not in force", G.data_lunga(fr["tasse_opt"]["comments_close_on"]), fr["tasse_opt"]["citation"], "ICEB-2026-0100", "school"):
            if x not in testo:
                errori.append(f"OPT: pagina della proposta senza {x!r}")
        if fr["tasse_opt"]["type"] != "Proposed Rule" or L["proposta_importi"] != {"iniziale": 70000, "successiva": 30000}:
            errori.append("OPT: la proposta non è più una proposta da 70.000/30.000 $: rivedere i testi (anche le domande scritte a mano)")
    if "opt-grace-period" in P:
        testo = P["opt-grace-period"][2]
        for x in ("vacated", "60 days", f'{L["regola_30"]} days', G.data_lunga(L["annullamento_regola"]), "contemplating next steps", L["edizione_moduli"], D["ecfr"]["precedente"]["url"]):
            if x not in testo and html.escape(x) not in P["opt-grace-period"][1]:
                errori.append(f"OPT: pagina del periodo di grazia senza {x!r}")
    if "opt-unemployment-days" in P:
        if "Count each day without employer information" not in D["letture"]["conteggio_giorni"]["frammento"] or "each day without employer information" not in P["opt-unemployment-days"][2]:
            errori.append("OPT: regola di conteggio dei giorni di disoccupazione mancante")
    for f, link in (("index.html", 'href="us-opt/"'), ("how-it-works/index.html", 'href="../us-opt/"'), ("about/index.html", 'href="../us-opt/"')):
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"OPT: {f} non rimanda alla sezione")
    e_js, n_js = confronta_js_studio("us-opt/index.html", {"finestra": k_fin, "stem": k_stem, "graduate": json.loads(re.search(
        r'data-studio="graduate" data-k=\'(.*?)\'', (SITO / "uk-graduate-visa/index.html").read_text(encoding="utf-8")).group(1))})
    errori += e_js
    riletti = []
    if online:
        for k, d in fr.items():
            try:
                x = json.loads(urllib.request.urlopen(f"https://www.federalregister.gov/api/v1/documents/{d['document_number']}.json", timeout=60).read())
                ok = all(x.get(c) == d.get(c) for c in ("type", "publication_date", "effective_on", "comments_close_on", "citation"))
            except Exception as e:  # noqa: BLE001
                ok, x = False, {"errore": str(e)[:80]}
            riletti.append(f"Federal Register {d['citation']}: {'uguale' if ok else 'CAMBIATO'}")
            if not ok:
                errori.append(f"OPT: documento del Federal Register cambiato o non leggibile: {d['citation']}")
        r = subprocess.run(["node", str(SITO.parent / "raccolta" / "browser.js"), D["fonti"]["i765"]["url"]], capture_output=True, text=True, timeout=300)
        try:
            tx = json.loads(r.stdout)[D["fonti"]["i765"]["url"]]["testo"]
        except (ValueError, KeyError):
            tx = ""
        for k in ("finestra", "finestra_stem_i765", "annullamento_regola", "dhs_prossimi_passi", "edizione_moduli"):
            ok = D["letture"][k]["frammento"] in tx
            riletti.append(f"USCIS I-765 {k}: {'presente' if ok else 'ASSENTE'}")
            if not ok:
                errori.append(f"OPT: frammento {k} non più nella pagina I-765 di USCIS")
    return errori, len(P), n_js, riletti


def controlla_graduate(online=True):
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "graduate.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "tariffa_ods")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("Graduate: impronta di dati/graduate.json diversa dal contenuto")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    letto = G.data_lunga(D["letto_il"])
    k = {"cambio": L["durata_18_mesi"]["dal"], "m_prima": L["durata_2_anni"]["mesi"], "m_dopo": L["durata_18_mesi"]["mesi"], "m_phd": L["durata_phd"]["mesi"],
         "sett": L["decisione_settimane"], "tassa": L["tassa"], "ihs_a": L["ihs_adulti"], "ihs_m": L["ihs_minori"]}
    if (k["cambio"], k["m_prima"], k["m_dopo"], k["m_phd"], L["durata_2_anni"]["fino_al"]) != ("2027-01-01", 24, 18, 36, "2026-12-31"):
        errori.append("Graduate: durate o date diverse da quelle scritte nei testi delle pagine: rivedere i testi")
    if L["ihs_anno"] != L["ihs_adulti"] or abs(L["ihs_18"] - 1.5 * L["ihs_adulti"]) > 0.001 or L["ihs_24"] != 2 * L["ihs_adulti"] or L["ihs_36"] != 3 * L["ihs_adulti"]:
        errori.append("Graduate: importi della guida e della pagina IHS non coerenti")
    if D["tariffa_ods"]["riga"][2] != f"£{L['tassa']:,}":
        errori.append("Graduate: tariffa della tabella ODS diversa dalla guida")
    P = _pagine_sezione("uk-graduate-visa/", ["", "18-months", "cost", "phd"], errori, "Graduate")
    gbp = lambda x: "£" + (f"{x:,.2f}"[:-3] if f"{x:,.2f}".endswith(".00") else f"{x:,.2f}")  # noqa: E731
    for s, (t, main, testo, lead, percorso) in P.items():
        if letto not in lead or re.search(r"\. [A-Z]", lead.split(letto)[0]):
            errori.append(f"Graduate: data di lettura non nella prima frase in {percorso}")
        if not re.search(r"GOV\.UK|Immigration Rules", lead.split(letto)[0]):
            errori.append(f"Graduate: prima frase senza fonte in {percorso}")
        m = re.search(r'data-studio="graduate" data-k=\'(.*?)\'', main)
        if not m or json.loads(m.group(1)) != k:
            errori.append(f"Graduate: calcolatore assente o con costanti diverse dai dati in {percorso}")
        if "Open Government Licence v3.0" not in testo:
            errori.append(f"Graduate: manca l'attribuzione OGL in {percorso}")
        for x in ("1 January 2027", "18 months", "3 years", gbp(L["tassa"])):
            if x not in testo:
                errori.append(f"Graduate: manca {x!r} in {percorso}")
    if "" in P:
        testo, main = P[""][2], P[""][1]
        for x in ("31 December 2026", gbp(L["ihs_adulti"]), gbp(L["ihs_minori"]), gbp(L["ihs_18"]), gbp(L["ihs_24"]), gbp(L["ihs_36"]), "8 weeks", "before your Student visa expires"):
            if x not in testo:
                errori.append(f"Graduate: indice senza {x!r}")
        for u in [v["url"] for v in D["fonti"].values()]:
            if html.escape(u) not in main and u not in main:
                errori.append(f"Graduate: fonte non citata nell'indice: {u}")
        if html.escape(D["letture"]["regola_18"]["frammento"], quote=False) not in main:
            errori.append("Graduate: citazione di GR 8.1 mancante")
    if "cost" in P:
        tab = re.search(r'id="t-famiglie-grad".*?<tbody>(.*?)</tbody>', P["cost"][1], re.S).group(1)
        for (a, f), riga in zip(((1, 0), (2, 0), (2, 1), (2, 2)), re.findall(RE_TR_V, tab, re.S)):
            for mesi in (24, 18, 36):
                v = gbp(py_costo(mesi, a, f, k)["totale"])
                if v not in riga:
                    errori.append(f"Graduate: tabella famiglie, {a} adulti {f} figli {mesi} mesi: atteso {v}")
    for f, link in (("index.html", 'href="uk-graduate-visa/"'), ("how-it-works/index.html", 'href="../uk-graduate-visa/"'),
                    ("uk-skilled-worker-visa/index.html", 'href="../uk-graduate-visa/"')):
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"Graduate: {f} non rimanda alla sezione")
    e_js, n_js = confronta_js_studio("uk-graduate-visa/index.html", {"finestra": {"prima": 90, "dopo": 60, "dso": 30, "inizio": 60, "nuova": 30},
                                                                     "stem": {"prima": 90, "dso": 60, "proroga": 180}, "graduate": k})
    errori += e_js
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import graduate as RG
        for fonte in ("guida", "appendice", "ihs"):
            r = RG.leggi_pagina(RG.PAGINE[fonte][0])
            tx = r[1] if len(r) == 3 else ""
            for key, v in D["letture"].items():
                if v["fonte"] == fonte:
                    ok = v["frammento"] in tx
                    riletti.append(f"GOV.UK {fonte} {key}: {'presente' if ok else 'ASSENTE'}")
                    if not ok:
                        errori.append(f"Graduate: frammento {key} non più nella pagina GOV.UK ({fonte})")
    return errori, len(P), n_js, riletti


# ---------------------------------------------------------------- 21. Mexico residency (31/10/2026)
import math as _math


def _r2(x):
    return _math.floor(x * 100 + 0.5) / 100


def py_mx(importo, val, cosa, tipo, k):
    """Stesso risultato di CALC_MX.mx (MX_JS), scritto qui senza le funzioni di genera.py."""
    if importo in ("", None):
        return None
    x = float(importo)
    if not x >= 0:
        return None
    i = 1 if cosa == "saldo" else 0
    t = k["tassi"]
    righe, nok, n = [], 0, 0
    for c in k["cons"]:
        s = c[tipo]
        if not s:
            righe.append({"id": c["id"], "assente": True})
            continue
        soglia = s[i]
        tuo = x if c["val"] == val else _r2(x / t[val] * t[c["val"]])
        ok = tuo >= soglia
        n += 1
        nok += ok
        righe.append({"id": c["id"], "soglia": soglia, "val": c["val"], "tuo": tuo, "stessa": c["val"] == val, "ok": ok, "appr": c["appr"]})
    su = k["uma"][tipo][i]
    tu = x if val == "MXN" else _r2(x / t[val] * t["MXN"])
    return {"righe": righe, "uma": {"soglia": su, "tuo": tu, "ok": (tu >= su) if i == 1 else (tu > su)}, "nok": nok, "n": n}   # saldo "equivalente a", reddito "mayores al"


def casi_mx(k, seme=31, n=400):
    rng = random.Random(seme)
    casi = [[None, "USD", "reddito", "tr"], ["", "USD", "saldo", "pr"], [0, "MXN", "reddito", "tr"]]
    for c in k["cons"]:   # esattamente sulla soglia, un centesimo sotto, nella valuta del consolato
        casi += [[c["tr"][0], c["val"], "reddito", "tr"], [round(c["tr"][0] - 0.01, 2), c["val"], "reddito", "tr"], [c["tr"][1], c["val"], "saldo", "tr"]]
        if c["pr"]:
            casi += [[c["pr"][0], c["val"], "reddito", "pr"], [c["pr"][1], c["val"], "saldo", "pr"]]
    casi += [[k["uma"]["tr"][0], "MXN", "reddito", "tr"], [k["uma"]["pr"][1], "MXN", "saldo", "pr"], [k["uma"]["tr"][1], "MXN", "saldo", "tr"]]
    for _ in range(n):
        val = rng.choice(["USD", "CAD", "GBP", "EUR", "MXN"])
        cosa, tipo = rng.choice(["reddito", "saldo"]), rng.choice(["tr", "pr"])
        base = {"USD": 1, "CAD": 1.4, "GBP": 0.75, "EUR": 0.86, "MXN": 18}[val] * (4500 if cosa == "reddito" else 75000) * (1.7 if tipo == "pr" else 1) * (4 if cosa == "saldo" and tipo == "pr" else 1)
        casi.append([round(rng.uniform(0.5, 1.5) * base, rng.choice([0, 2])), val, cosa, tipo])
    return casi


def controlla_mx(online=True):
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "mexico.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "consolati", "esclusi")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("Messico: impronta di dati/mexico.json diversa dal contenuto")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    letto = G.data_lunga(D["letto_il"])
    cons = D["consolati"]
    uma = L["uma_diaria"]

    def mx(x):
        return "MXN " + (f"{x:,.0f}" if float(x).is_integer() else f"{x:,.2f}")

    def imp(x, v):
        return {"USD": "US$", "CAD": "C$", "GBP": "£", "EUR": "€", "MXN": "MXN "}[v] + (f"{x:,.0f}" if float(x).is_integer() else f"{x:,.2f}")
    # costi: Anexo 4 = LFD, importo da pagare = arrotondamento
    for n_ in "1234":
        if L["a4_rt"][n_][0] != L[f"rt_{n_}"] or L["a4_rt"][n_][1] != round(L[f"rt_{n_}"]):
            errori.append(f"Messico: costo della residenza temporanea di {n_} anni diverso tra Anexo 4 e LFD")
    if L["a4_rp"] != [L["rp"], round(L["rp"])] or L["a4_visa"][0] != L["visa"] or L["a4_cambio"][0] != L["cambio"]:
        errori.append("Messico: costi della residenza permanente, del cambio o del visto diversi tra Anexo 4 e LFD")
    giorni = {"tr": (L["rt_reddito_giorni"], L["rt_saldo_giorni"]), "pr": (L["rp_reddito_giorni"], L["rp_saldo_giorni"])}
    if giorni != {"tr": (680, 11460), "pr": (1140, 45850)} or L["familiare_giorni"] != 220:
        errori.append("Messico: giorni di UMA diversi da quelli scritti nei testi (680/11.460, 1.140/45.850, 220): rivedere i testi")
    pesos = {t: [round(g * uma, 2) for g in giorni[t]] for t in giorni}
    attese = ["", "income-requirements", "fees"] + [c["id"] for c in cons]
    P = _pagine_sezione("mexico-residency/", attese, errori, "Messico", affiliati=True)
    for s, (t, main, testo, lead, percorso) in P.items():
        main = togli_wise(main)  # il riquadro Wise si controlla al punto 36
        prima = re.split(r"(?<=[a-z0-9)])\.\s+(?=[A-Z])", lead)[0]
        if letto not in prima:
            errori.append(f"Messico: data di lettura non nella prima frase in {percorso}")
        elif not re.search(r"Annex 4|guidelines|Diario Oficial|official", prima.split(letto)[0]):
            errori.append(f"Messico: prima frase senza la fonte prima della data in {percorso}")
        if re.search(r"(?i)you will get (the|a|your) visa|guarantee[sd]? (the|a|your) visa|will be approved", testo):
            errori.append(f"Messico: promessa sul visto in {percorso}")
        m = main.find('class="card aff-r"')
        if m >= 0:
            pezzo = main[m:main.find("</section>", m)]
            if 'rel="sponsored noopener"' not in pezzo or "safetywing.com" not in pezzo or "Insurance is not a requirement" not in html.unescape(pezzo):
                errori.append(f"Messico: riquadro SafetyWing senza sponsored noopener o senza la frase sul requisito in {percorso}")
            if m < main.find("Not legal or immigration advice."):
                errori.append(f"Messico: riquadro SafetyWing prima delle informazioni ufficiali in {percorso}")
        for a in re.findall(r'<a [^>]*rel="[^"]*sponsored[^"]*"[^>]*>', main):
            if "safetywing.com" not in a:
                errori.append(f"Messico: link sponsorizzato non previsto in {percorso}")
        # calcolatore: costanti = dati
        km = re.search(r"data-mx data-rel=\"[^\"]*\" data-k='(.*?)'", main)
        if s in ("", "income-requirements") or s in [c["id"] for c in cons]:
            if not km:
                errori.append(f"Messico: calcolatore assente in {percorso}")
            else:
                k = json.loads(km.group(1))
                attesi = {"cons": [{"id": c["id"], "sede": c["sede"], "val": c["valuta"], "tr": [c["tr"]["reddito"]["importo"], c["tr"]["saldo"]["importo"]],
                                    "pr": ([c["pr"]["reddito"]["importo"], c["pr"]["saldo"]["importo"]] if "pr" in c else None), "appr": bool(c.get("approssimato"))}
                                   for c in sorted(cons, key=lambda c: c["sede"])],
                          "uma": pesos, "tassi": {v: (1 if v == "EUR" else G.CAMBI["tassi"][v]) for v in ("EUR", "USD", "GBP", "CAD", "MXN")}, "data_cambi": G.data_lunga(G.CAMBI["data"])}
                # 5/12/2026: "senza" = consolati senza più la loro pagina (il JS ne scrive il nome senza link; controllo 44)
                senza_k = k.pop("senza", [])
                if senza_k != sorted(c["id"] for c in cons if tolta(f"mexico-residency/{c['id']}/")):
                    errori.append(f"Messico: elenco «senza» del calcolatore diverso dai consolati senza pagina in {percorso}")
                if k != attesi:
                    errori.append(f"Messico: costanti del calcolatore diverse dai dati in {percorso}")
            if "window.CALC_MX=C" not in t:
                errori.append(f"Messico: script del calcolatore mancante in {percorso}")
    if "" in P:
        t, main, testo, lead, _ = P[""]
        for x in (mx(L["a4_rt"]["1"][1]), mx(L["a4_rp"][1]), mx(pesos["tr"][0]), mx(pesos["tr"][1]), mx(pesos["pr"][0]), mx(pesos["pr"][1]), f"MXN {uma}"):
            if x not in testo:
                errori.append(f"Messico: indice senza {x!r}")
        tab = re.search(r'id="t-cons-mx".*?<tbody>(.*?)</tbody>', main, re.S)
        righe = re.findall(RE_TR_V, tab.group(1), re.S) if tab else []
        if len(righe) != len(cons):
            errori.append(f"Messico: righe della tabella dei consolati {len(righe)} invece di {len(cons)}")
        for c in cons:
            # la riga di un consolato senza più la sua pagina (tolta il 5/12/2026) si riconosce dal link ufficiale
            riga = next((r for r in righe if f'href="{c["id"]}/"' in r), "") or next((r for r in righe if html.escape(c["pagine"][0]["url"]) in r), "")
            for tipo in ("tr", "pr"):
                for cosa in ("reddito", "saldo"):
                    if tipo in c and imp(c[tipo][cosa]["importo"], c["valuta"]) not in riga:
                        errori.append(f"Messico: tabella, {c['id']} {tipo} {cosa}: manca {imp(c[tipo][cosa]['importo'], c['valuta'])}")
            if html.escape(c["pagine"][0]["url"]) not in riga:
                errori.append(f"Messico: tabella senza il link ufficiale di {c['id']}")
        for e in D["esclusi"]:
            if html.escape(e["url"]) not in main:
                errori.append(f"Messico: consolato escluso non elencato: {e['sede']}")
        for u in [f["url"] for f in D["fonti"].values()]:
            if html.escape(u) not in main:
                errori.append(f"Messico: fonte non citata nell'indice: {u}")
    if "fees" in P:
        testo = P["fees"][2]
        for x in [mx(L["a4_rt"][n_][1]) for n_ in "1234"] + [mx(L["a4_rp"][1]), mx(L["a4_cambio"][1]), mx(L["a4_repos"][1]), mx(L["a4_visa"][1]), "50%"]:
            if x not in testo:
                errori.append(f"Messico: pagina dei costi senza {x!r}")
        tab = re.search(r'id="t-esempi-mx".*?<tbody>(.*?)</tbody>', P["fees"][1], re.S).group(1)
        for (n_, c), riga in zip(((1, L["a4_rt"]["1"][1]), (2, L["a4_rt"]["1"][1]), (1, L["a4_rp"][1]), (2, L["a4_rp"][1])), re.findall(RE_TR_V, tab, re.S)):
            if mx(n_ * c) not in riga or imp(n_ * 56, "USD") not in riga:
                errori.append(f"Messico: esempio dei costi sbagliato: {n_} × {c}")
    if "income-requirements" in P:
        testo = P["income-requirements"][2]
        for x in (mx(pesos["tr"][0]), mx(pesos["tr"][1]), mx(pesos["pr"][0]), mx(pesos["pr"][1]), mx(round(220 * uma, 2))):
            if x not in testo:
                errori.append(f"Messico: pagina del reddito senza {x!r}")
    for c in cons:
        if c["id"] not in P:
            continue
        t, main, testo, lead, percorso = P[c["id"]]
        for x in (imp(c["tr"]["reddito"]["importo"], c["valuta"]), imp(c["tr"]["saldo"]["importo"], c["valuta"])):
            if x not in lead:
                errori.append(f"Messico: prima frase di {c['id']} senza {x}")
        d = c["data_pagina"]
        if d and G.data_lunga(d) not in lead:
            errori.append(f"Messico: data della pagina del consolato non nella prima frase di {c['id']}")
        if d and d < "2026-01-01":
            errori.append(f"Messico: pagina di {c['id']} prima del 2026")
        voci = [c[tp][cs] for tp in ("tr", "pr") if tp in c for cs in ("reddito", "saldo")] + ([c["tassa"]] if "tassa" in c else []) + c.get("altre", [])
        for v in voci:
            if html.escape(v["frammento"], quote=False) not in main and html.escape(v["frammento"]) not in main:
                errori.append(f"Messico: frammento ufficiale non citato nella pagina di {c['id']}: {v['frammento'][:60]}")
        for p in c["pagine"]:
            if html.escape(p["url"]) not in main:
                errori.append(f"Messico: link ufficiale mancante nella pagina di {c['id']}")
    for f, link in (("index.html", 'href="mexico-residency/"'), ("how-it-works/index.html", 'href="../mexico-residency/"'),
                    ("digital-nomad-visa-income-requirements/index.html", 'href="../mexico-residency/"'), ("about/index.html", 'href="../mexico-residency/"')):
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"Messico: {f} non rimanda alla sezione")
    # motore JS del calcolatore (preso dalla pagina pubblicata) = calcolo Python
    n_js = 0
    if "" in P:
        t = P[""][0]
        js = next(x for x in re.findall(r"<script>(.*?)</script>", t, re.S) if "window.CALC_MX=C" in x)
        k = json.loads(re.search(r"data-mx data-rel=\"[^\"]*\" data-k='(.*?)'", P[""][1]).group(1))
        casi = casi_mx(k)
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js + "\nvar K=" + json.dumps(k) + ";var CASI=" + json.dumps(casi)
                + ";console.log(JSON.stringify(CASI.map(function(c){return window.CALC_MX.mx(c[0],c[1],c[2],c[3],K);})));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errori.append(f"Messico: JS del calcolatore non eseguibile: {r.stderr[-300:]}")
        else:
            diff = [(c_, j) for c_, j in zip(casi, json.loads(r.stdout)) if py_mx(*c_, k) != j]
            n_js = len(casi)
            errori += [f"Messico: calcolatore {c_}: JS {str(j)[:120]} ≠ Python {str(py_mx(*c_, k))[:120]}" for c_, j in diff[:5]]
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import mexico as RM
        testi = {}
        for k_, f in RM.FONTI.items():
            meta, tx = RM.leggi(f["url"], oggi=_date.today().isoformat())
            testi[k_] = tx if meta else ""
        rng = random.Random(20261031)
        for key in rng.sample(sorted(D["letture"]), 10):
            v = D["letture"][key]
            ok = v["frammento"] in testi.get(v["fonte"], "")
            riletti.append(f"{v['fonte']} {key}: {'presente' if ok else 'ASSENTE'}")
            if not ok:
                errori.append(f"Messico: frammento {key} non più in {v['fonte']}")
    return errori, len(P), n_js, riletti


# ---------------------------------------------------------------- 22. Study in Italy (31/10/2026)
def py_it(i, k):
    """Stesso risultato di CALC_IT.isee (ISEE_JS), scritto qui senza le funzioni di genera.py."""
    try:
        n = int(float(i["n"])) if i["n"] not in ("", None) else 0
    except ValueError:
        return None
    if not (1 <= n <= 20) or i["reddito"] in ("", None):
        return None

    def num(v):
        if v in ("", None):
            return 0.0
        x = float(v)
        return x if x >= 0 else None
    red, ris, mq, mut = num(i["reddito"]), num(i["risparmi"]), num(i["mq"]), num(i["mutuo"])
    if None in (red, ris, mq, mut):
        return None
    t = 1 if i["val"] == "EUR" else k["cambi"].get(i["anno"], {}).get(i["val"])
    if not t:
        return None
    isr, mob = _r2(red / t), _r2(ris / t)
    imm = _r2(max(0, mq * k["mq"] - _r2(mut / t)))
    isp = _r2(mob + imm)
    ise = _r2(isr + k["quota"] * isp)
    s = k["scala"]
    sc = s[str(n)] if n <= 5 else _r2(s["5"] + (n - 5) * s["oltre"])
    isee, ispe = _r2(ise / sc), _r2(isp / sc)
    righe = [{"id": e["id"], "ok_isee": isee <= e["isee"], "ok_ispe": ispe <= e["ispe"], "ok": isee <= e["isee"] and ispe <= e["ispe"],
              "top": isee <= e["isee"] and ispe <= e["ispe"] and isee <= e["fs_isee"]} for e in k["enti"]]
    return {"t": t, "isr": isr, "mob": mob, "imm": imm, "isp": isp, "ise": ise, "scala": sc, "isee": isee, "ispe": ispe, "righe": righe,
            "povero": i["paese"] in k["poveri"], "unimi_auto": i["paese"] not in ("", "other") and i["paese"] not in k["unimi"]}


def casi_it(k, seme=22, n=400):
    rng = random.Random(seme)
    base = {"n": 4, "val": "EUR", "anno": "2025", "reddito": 10000, "risparmi": 0, "mq": 0, "mutuo": 0, "paese": ""}
    casi = [dict(base, reddito=""), dict(base, n=0), dict(base, n=21), dict(base, reddito=-5), dict(base, val="XXX"), dict(base, n="2.7"),
            dict(base, paese="Bangladesh"), dict(base, paese="Pakistan"), dict(base, paese="United States"), dict(base, paese="other")]
    for e in k["enti"]:   # esattamente sul limite e un centesimo sopra (ISEE e ISPE), in euro, una persona
        casi += [dict(base, n=1, reddito=e["isee"]), dict(base, n=1, reddito=round(e["isee"] + 0.01, 2)),
                 dict(base, n=1, reddito=0, risparmi=e["ispe"]), dict(base, n=1, reddito=0, risparmi=round(e["ispe"] + 0.01, 2)),
                 dict(base, n=1, reddito=e["fs_isee"]), dict(base, n=1, reddito=round(e["fs_isee"] + 0.01, 2))]
    valute = ["EUR"] + list(k["cambi"]["2025"])
    paesi = ["", "other", "India", "Pakistan", "Nigeria", "Bangladesh", "Nepal", "Iran", "United States", "Japan", "Egypt"]
    for _ in range(n):
        v = rng.choice(valute)
        anno = rng.choice(["2024", "2025"])
        t = 1 if v == "EUR" else k["cambi"][anno][v]
        casi.append({"n": rng.randint(1, 9), "val": v, "anno": anno, "reddito": round(rng.uniform(0, 45000) * t, rng.choice([0, 2])),
                     "risparmi": round(rng.choice([0, rng.uniform(0, 90000)]) * t, 0), "mq": rng.choice([0, 0, 60, 95.5, 120, 240, 400]),
                     "mutuo": round(rng.choice([0, 0, rng.uniform(0, 80000)]) * t, 0), "paese": rng.choice(paesi)})
    return casi


def controlla_it(online=True):
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "studio_italia.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "enti", "non_letti", "poveri", "unimi_allegato1", "cambi_bdi")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("Italia: impronta di dati/studio_italia.json diversa dal contenuto")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    letto = G.data_lunga(D["letto_il"])
    enti = D["enti"]

    def e_(x):
        x = float(x)
        return "€" + (f"{x:,.0f}" if x.is_integer() else f"{x:,.2f}")
    if (L["mezzi"], L["dsu_fs"], L["isee_max"], L["ispe_max"], L["ssn_minimo"]) != (10179.85, 7171.11, 28339.88, 61608.48, 700):
        errori.append("Italia: cifre nazionali diverse da quelle scritte nelle FAQ (10.179,85 / 7.171,11 / 28.339,88 / 61.608,48 / 700): rivedere i testi")
    for E in enti:
        if E["isee"]["valore"] > L["isee_max"] or E["ispe"]["valore"] > L["ispe_max"]:
            errori.append(f"Italia: {E['id']} con limiti sopra il massimo nazionale")
    tema = ["student-visa-funds", "isee-parificato", "dsu-scholarship-deadlines", "particularly-poor-countries", "health-insurance"]
    attese = [""] + tema + [E["id"] for E in enti]
    P = _pagine_sezione("study-in-italy/", attese, errori, "Italia", affiliati=True)
    tutto = ""
    for s_, (t, main, testo, lead, percorso) in P.items():
        main = togli_wise(togli_al(main))  # i riquadri AnchorLess (codice fiscale) e Wise si controllano ai punti 35 e 36
        testo = html.unescape(re.sub(r"<[^>]+>", " ", main))
        tutto += main
        prima = re.split(r"(?<=[a-z0-9)%])\.\s+(?=[A-Z])", lead)[0]
        if letto not in prima:
            errori.append(f"Italia: data di lettura non nella prima frase in {percorso}")
        elif not re.search(r"procedures|call|decree|Normattiva|Ministry", prima.split(letto)[0]):
            errori.append(f"Italia: prima frase senza la fonte prima della data in {percorso}")
        if re.search(r"(?i)you will get (the|a|your) (visa|scholarship)|guarantee[sd]? (the|a|your) (visa|scholarship)|will be approved", testo):
            errori.append(f"Italia: promessa in {percorso}")
        m = main.find('class="card aff-r"')
        if m >= 0:
            pezzo = html.unescape(main[m:main.find("</section>", m)])
            if s_ != "health-insurance":
                errori.append(f"Italia: riquadro affiliato fuori dalla pagina dell'assicurazione ({percorso})")
            if 'rel="sponsored noopener"' not in pezzo or "safetywing.com" not in pezzo or "SSN registration is the official route" not in pezzo:
                errori.append(f"Italia: riquadro SafetyWing senza sponsored noopener o senza la frase sul SSN in {percorso}")
            if m < main.find("Not legal or immigration advice.") or m < main.find("The three options in the procedures"):
                errori.append(f"Italia: riquadro SafetyWing prima delle informazioni ufficiali in {percorso}")
        for a in re.findall(r'<a [^>]*rel="[^"]*sponsored[^"]*"[^>]*>', main):
            if "safetywing.com" not in a or s_ != "health-insurance":
                errori.append(f"Italia: link sponsorizzato non previsto in {percorso}")
        km = re.search(r"data-isee data-rel=\"[^\"]*\" data-primo=\"[^\"]*\" data-v='[^']*' data-k='(.*?)'", main)
        if s_ in ("", "isee-parificato") or s_ in [E["id"] for E in enti]:
            if not km:
                errori.append(f"Italia: calcolatore assente in {percorso}")
            else:
                k = json.loads(html.unescape(km.group(1)))
                attesi = {"enti": [{"id": E["id"], "nome": E["nome"], "isee": E["isee"]["valore"], "ispe": E["ispe"]["valore"], "fs": E["fs"]["valore"],
                                    "fs_isee": E["fs"]["fino_isee"]} for E in enti],
                          "scala": L["scala"], "mq": 500, "quota": 0.2, "cambi": D["cambi_bdi"]["anni"]}
                if {x: k[x] for x in attesi} != attesi:
                    errori.append(f"Italia: costanti del calcolatore diverse dai dati in {percorso}")
                if sorted(k["poveri"]) != sorted(G.NOMI_POVERI_IT.get(p, p) for p in D["poveri"]):
                    errori.append(f"Italia: elenco dei Paesi poveri del calcolatore diverso dal decreto in {percorso}")
                if any(G.PAESI_ALL1_IT[p] not in D["unimi_allegato1"] for p in k["unimi"]):
                    errori.append(f"Italia: Paese del calcolatore non nell'allegato 1 UNIMI in {percorso}")
            if "window.CALC_IT=C" not in t:
                errori.append(f"Italia: script del calcolatore mancante in {percorso}")
    base_ps = L["ps_marca"] + L["ps_poste"] + L["ps_documento"]
    # 6/12/2026: nessuna scadenza già passata presentata come aperta (termine dei visti 2026/27, stato «Open», «have until»)
    from datetime import date as _oggi_d, datetime as _dt
    ora = max(D["letto_il"], _oggi_d.today().isoformat())
    for k_, (t_, main_, testo_, lead_, _) in P.items():
        if L["visto_scadenza"] < ora and f"must reach the consulate by {G.data_lunga(L['visto_scadenza'])}" in testo_:
            errori.append(f"Italia: study-in-italy/{k_}: termine dei visti del {L['visto_scadenza']} già passato presentato come aperto")
        for d_ in re.findall(r"(\d{1,2} [A-Z][a-z]+ 20\d\d)(?:, [^<]*)? <span class=\"stato vigore\">Open</span>", main_):
            if _dt.strptime(d_, "%d %B %Y").date().isoformat() < ora:
                errori.append(f"Italia: study-in-italy/{k_}: scadenza del {d_} già passata segnata «Open»")
        for d_ in re.findall(r"have until (\d{1,2} [A-Z][a-z]+ 20\d\d)", testo_):
            if _dt.strptime(d_, "%d %B %Y").date().isoformat() < ora:
                errori.append(f"Italia: study-in-italy/{k_}: «have until {d_}» con la data già passata")
    if "" in P:
        t, main, testo, lead, _ = P[""]
        for x in (e_(L["mezzi"]), e_(L["dsu_fs"]), e_(L["isee_max"]), e_(L["ispe_max"]), G.data_lunga(L["visto_scadenza"]), e_(round(base_ps + L["ps_contributo_1"], 2))):
            if x not in testo:
                errori.append(f"Italia: indice senza {x!r}")
        tab = re.search(r'id="t-enti-it".*?<tbody>(.*?)</tbody>', main, re.S)
        # 26/12/2026: la riga di un ente senza più la sua pagina ha l'id dell'ancora del 301 (controllo 44) e il nome senza link
        righe = [f'href="{i}/"' * bool(i) + r for i, r in re.findall(r'<tr(?: id="r-([a-z0-9-]+)")?>(.*?)</tr>', tab.group(1), re.S)] if tab else []
        if len(righe) != len(enti):
            errori.append(f"Italia: righe della tabella degli enti {len(righe)} invece di {len(enti)}")
        for E in enti:
            riga = html.unescape(next((r for r in righe if f'href="{E["id"]}/"' in r), ""))
            for x in (e_(E["isee"]["valore"]), e_(E["ispe"]["valore"]), e_(E["fs"]["valore"]), G.data_lunga(E["scadenza"]["valore"])):
                if x not in riga:
                    errori.append(f"Italia: tabella, {E['id']} senza {x}")
            if E["fonti"][0] and D["fonti"][E["fonti"][0]]["url"] not in riga:
                errori.append(f"Italia: tabella senza il bando di {E['id']}")
        for x in D["non_letti"]:
            if html.escape(x["url"]) not in main:
                errori.append(f"Italia: ente non letto non elencato: {x['nome']}")
    if "student-visa-funds" in P:
        t, main, testo, lead, _ = P["student-visa-funds"]
        for x in (e_(round(base_ps + L["ps_contributo_1"], 2)), e_(round(base_ps + L["ps_contributo_2"], 2)), e_(L["ps_documento"]), e_(L["ps_contributo_2"])):
            if x not in testo:
                errori.append(f"Italia: pagina dei mezzi senza {x!r}")
        tab = re.search(r'id="t-mezzi-it".*?<tbody>(.*?)</tbody>', main, re.S)
        for r in re.findall(RE_TR_V, tab.group(1) if tab else "", re.S):
            v = re.search(r'<th[^>]*>([A-Z]{3}) ', r).group(1)
            tasso = G.CAMBI["tassi"][v] if v in G.CAMBI["tassi"] else D["cambi_bdi"]["anni"]["2025"][v]
            if f"{L['mezzi'] * tasso:,.0f}" not in r:
                errori.append(f"Italia: conversione dei mezzi in {v} sbagliata")
    if "isee-parificato" in P:
        testo = P["isee-parificato"][2]
        t_ = D["cambi_bdi"]["anni"]["2025"]["PKR"]
        isr, mob = _r2(1500000 / t_), _r2(600000 / t_)
        isp = _r2(mob + 120 * 500)
        isee = _r2(_r2(isr + 0.2 * isp) / L["scala"]["4"])
        for x in (e_(isee), e_(_r2(isp / L["scala"]["4"])), "1.57", "2.46", "0.35"):
            if x not in testo:
                errori.append(f"Italia: pagina ISEE senza {x!r} (esempio o scala)")
    if "particularly-poor-countries" in P:
        testo = P["particularly-poor-countries"][2]
        if len(D["poveri"]) != 46:
            errori.append(f"Italia: {len(D['poveri'])} Paesi poveri (il decreto ne elenca 46): rivedere i testi")
        for p in D["poveri"]:
            if html.unescape(G.NOMI_POVERI_IT.get(p, p)) not in testo:
                errori.append(f"Italia: Paese povero non elencato: {p}")
        for p in ("India", "Pakistan", "Nigeria"):
            if p in D["poveri"]:
                errori.append(f"Italia: {p} è ora tra i Paesi poveri: rivedere le FAQ")
    if "health-insurance" in P and e_(L["ssn_minimo"]) not in P["health-insurance"][2]:
        errori.append("Italia: pagina dell'assicurazione senza il minimo SSN")
    if "dsu-scholarship-deadlines" in P:
        testo = P["dsu-scholarship-deadlines"][2]
        for E in enti:
            if G.data_lunga(E["scadenza"]["valore"]) not in testo:
                errori.append(f"Italia: pagina delle scadenze senza la scadenza di {E['id']}")
    for E in enti:
        if E["id"] not in P:
            continue
        t, main, testo, lead, percorso = P[E["id"]]
        for x in (e_(E["isee"]["valore"]), e_(E["ispe"]["valore"]), e_(E["fs"]["valore"]), G.data_lunga(E["scadenza"]["valore"])):
            if x not in lead:
                errori.append(f"Italia: prima frase di {E['id']} senza {x}")
        d_ = D["fonti"][E["fonti"][0]].get("data")
        if d_ and G.data_lunga(d_) not in lead:
            errori.append(f"Italia: data del bando non nella prima frase di {E['id']}")
        for c in ("isee", "ispe", "fs", "fs_cifra", "fs_fascia", "fs_base", "servizi", "scadenza", "estero", "estero_cambio", "estero_regola", "estero_scad_fr", "isee_conferma", "poveri"):
            v = E.get(c)
            if v and html.escape(v["frammento"], quote=False) not in main and html.escape(v["frammento"]) not in main:
                errori.append(f"Italia: frammento del bando non citato nella pagina di {E['id']} ({c})")
        for k_ in E["fonti"]:
            if html.escape(D["fonti"][k_]["url"]) not in main:
                errori.append(f"Italia: link al bando mancante nella pagina di {E['id']}")
    for k_, f in D["fonti"].items():
        di_enti = [E_ for E_ in enti if k_ in E_["fonti"]]
        if di_enti and all(tolta(f"study-in-italy/{E_['id']}/") for E_ in di_enti):   # 26/12/2026: fonte solo della pagina tolta (controllo 44)
            continue
        if html.escape(f["url"]) not in tutto:
            errori.append(f"Italia: fonte non citata in nessuna pagina della sezione: {k_}")
    for f, link in (("index.html", 'href="study-in-italy/"'), ("how-it-works/index.html", 'href="../study-in-italy/"'),
                    ("italy-digital-nomad-visa/index.html", 'href="../study-in-italy/"'), ("country/italy/index.html", 'href="../../study-in-italy/"'),
                    ("about/index.html", 'href="../study-in-italy/"')):
        if tolta(f.replace("index.html", "")):
            continue
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"Italia: {f} non rimanda alla sezione")
    # motore JS del calcolatore (preso dalla pagina pubblicata) = calcolo Python
    n_js = 0
    if "" in P:
        t, main = P[""][0], P[""][1]
        js = next(x for x in re.findall(r"<script>(.*?)</script>", t, re.S) if "window.CALC_IT=C" in x)
        k = json.loads(html.unescape(re.search(r"data-isee data-rel=\"[^\"]*\" data-primo=\"[^\"]*\" data-v='[^']*' data-k='(.*?)'", main).group(1)))
        casi = casi_it(k)
        casi_js = [{a: ("" if b is None else (str(b) if a in ("n", "reddito", "risparmi", "mq", "mutuo") else b)) for a, b in c.items()} for c in casi]
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js + "\nvar K=" + json.dumps(k) + ";var CASI=" + json.dumps(casi_js)
                + ";console.log(JSON.stringify(CASI.map(function(c){return window.CALC_IT.isee(c,K);})));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errori.append(f"Italia: JS del calcolatore non eseguibile: {r.stderr[-300:]}")
        else:
            diff = [(c_, j) for c_, j in zip(casi_js, json.loads(r.stdout)) if py_it(c_, k) != j]
            n_js = len(casi)
            errori += [f"Italia: calcolatore {c_}: JS {str(j)[:160]} ≠ Python {str(py_it(c_, k))[:160]}" for c_, j in diff[:5]]
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import studio_italia as RI
        voci = [(k_, v["fonte"], v["frammento"]) for k_, v in D["letture"].items()]
        voci += [(f"{E['id']}.{c}", E[c]["fonte"], E[c]["frammento"]) for E in enti for c in ("isee", "fs", "scadenza", "estero") if E.get(c)]
        rng = random.Random(20261031)
        scelte = rng.sample(voci, 12)
        testi = {}
        for nome, fonte, fr in scelte:
            if fonte not in testi:
                _m, testi[fonte] = RI.leggi(RI.FONTI[fonte])
            if not testi[fonte]:
                avviso("Italia", f"fonte {fonte} non raggiungibile ora (frammento {nome} non riletto)")
                continue
            ok = fr in testi[fonte]
            riletti.append(f"{fonte} {nome}: {'presente' if ok else 'ASSENTE'}")
            if not ok:
                errori.append(f"Italia: frammento {nome} non più in {fonte}")
    return errori, len(P), n_js, riletti


def controlla_f7(online=True):
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "flat7.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "sisma2016", "sisma2009", "comuni", "anni_popolazione", "pagina_istat")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("7%: impronta di dati/flat7.json diversa dal contenuto")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    soglia, regioni = L["soglia"], L["regioni"]
    if (soglia, L["art247"], L["nove_anni"], L["cinque_anni"], L["circ_dieci"]) != (30000, 30000, 9, 5, 10):
        errori.append("7%: regole diverse da quelle scritte nei testi (30.000, 9 + 1 anni, 5 anni): rivedere le pagine")
    letto = G.data_lunga(D["letto_il"])
    # calcolo indipendente delle aree: 8 regioni, allegati 2016-2017 (fuori dalle 8 regioni), Valfornace a parte
    sis = {}
    for x in D["sisma2016"]:
        sis.setdefault(x["codice"], []).append(x)
    def area(c):
        if c[4] in regioni:
            return 1
        if c[0] in sis:
            return 3 if all(x["nota"] for x in sis[c[0]]) and c[1] == "Valfornace" else 2
        return 0
    comuni = D["comuni"]
    # pagine
    sez = "italy-7-percent-flat-tax/"
    cart = SITO / sez.rstrip("/")
    trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")}
    if trovate != {"", "regions"} - ({"regions"} if tolta(sez + "regions/") else set()):   # 26/12/2026: regions/ tolta (controllo 44)
        errori.append(f"7%: pagine diverse da quelle attese: {sorted(trovate)}")
    sitemap = sitemap_completa()
    P = {}
    for s_ in ("", "regions"):
        f = cart / s_ / "index.html" if s_ else cart / "index.html"
        if not f.exists():
            continue
        percorso = sez + (s_ + "/" if s_ else "")
        t = f.read_text(encoding="utf-8")
        main = togli_al(t.split('<main id="main">', 1)[1].split("</main>", 1)[0])  # riquadro AnchorLess: controllo 35
        testo = html.unescape(re.sub(r"<[^>]+>", " ", main))
        testo = re.sub(r"\s+", " ", testo)
        P[s_] = (t, main, testo)
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap:
            errori.append(f"7%: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70:
            errori.append(f"7%: titolo oltre 70 caratteri in {percorso} ({len(titolo)})")
        for x in ("BreadcrumbList", 'rel="canonical"', "Not tax or legal advice.", "Check with an Italian tax adviser (commercialista) or the Agenzia delle Entrate",
                  "the Agenzia delle Entrate decides", "window.F7=C"):
            if x not in t:
                errori.append(f"7%: manca {x!r} in {percorso}")
        lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)))
        prima = re.split(r"(?<=[a-z0-9)%])\.\s+(?=[A-Z])", lead)[0]
        if letto not in prima or "Normattiva" not in prima.split(letto)[0]:
            errori.append(f"7%: prima frase senza fonte e data di lettura in {percorso}")
        if re.search(r'rel="[^"]*sponsored', main):
            errori.append(f"7%: link sponsorizzato in {percorso}")
        if re.search(r"(?i)\b(you will qualify|guarantee[sd]?|qualifying towns?|recommended towns?|best towns?|towns? we recommend|eligible towns? list)\b", testo):
            errori.append(f"7%: promessa o elenco di Comuni consigliati in {percorso}")
        if re.search(r"(?i)\b\w+ (qualifies|is eligible) for the 7", testo):
            errori.append(f"7%: un Comune presentato come ammesso in {percorso}")
        for x in ("30,000", "7%", "1 January 2025", "1 January 2026"):
            if x not in testo:
                errori.append(f"7%: manca {x!r} in {percorso}")
        for k_ in ("art24ter", "istat2025", "istat2026"):
            if html.escape(D["fonti"][k_]["url"]) not in main:
                errori.append(f"7%: fonte {k_} non citata in {percorso}")
    if "" in P:
        t, main, testo = P[""]
        for x in ("20,000", "7 April 2026", "five tax years", "Ten tax years in all", "article 247", "1 January 2027", "Legislative Decree 117",
                  "Law 34 of 11 March 2026", "1 January of the year before", "Circular 21/E", "summary page talks of \"nine tax periods\"",
                  "between 1 January and 6 April 2026"):
            if x not in testo:
                errori.append(f"7%: indice senza {x!r}")
        tutto = main + P.get("regions", ("", "", ""))[1]
        for k_, f in D["fonti"].items():
            if html.escape(f["url"]) not in tutto:
                errori.append(f"7%: fonte non citata nella sezione: {k_}")
        # tabella delle regioni
        tab = re.search(r'id="t-regioni-f7".*?<tbody>(.*?)</tbody>', main, re.S)
        righe = re.findall(RE_TR_V, tab.group(1), re.S) if tab else []
        attese = {}
        for c in comuni:
            a = area(c)
            if a:
                k = c[4]
                v = attese.setdefault(k, [0, 0, 0])
                v[0] += 1
                v[1] += c[5] <= soglia
                v[2] += c[6] <= soglia
        if len(righe) != len(attese) + 1:
            errori.append(f"7%: righe della tabella delle regioni {len(righe)} invece di {len(attese) + 1}")
        nomi = {"Sicilia": "Sicily", "Sardegna": "Sardinia", "Puglia": "Puglia (Apulia)"}
        for r, v in attese.items():
            riga = next((x for x in righe if f">{nomi.get(r, r)}<" in x), "")
            celle = [int(n.replace(",", "")) for n in re.findall(r'<td[^>]*class="n"[^>]*>(?:<b>)?([\d,]+)', riga)]
            if celle != [v[0], v[1], v[2], v[0] - v[1]]:
                errori.append(f"7%: riga {r} della tabella {celle} invece di {[v[0], v[1], v[2], v[0] - v[1]]}")
        tot = [sum(v[i] for v in attese.values()) for i in range(3)]
        if f"{tot[1]:,}" not in testo or tot[1] != 2535:
            errori.append(f"7%: totale entro la soglia {tot[1]} (1/1/2025) non nella pagina o diverso da 2.535 (verifica del 30/10/2026)")
        # Comuni vicini alla soglia
        tab = re.search(r'id="t-vicini-f7".*?<tbody>(.*?)</tbody>', main, re.S)
        righe = re.findall(RE_TR_V, tab.group(1), re.S) if tab else []
        vicini = [c for c in comuni if area(c) and (abs(c[5] - soglia) <= 1000 or abs(c[6] - soglia) <= 1000)]
        if len(righe) != len(vicini):
            errori.append(f"7%: Comuni vicini alla soglia {len(righe)} invece di {len(vicini)}")
        for c in vicini:
            riga = next((x for x in righe if f">{html.escape(c[1])}" in x and f"({c[3]})" in x), "")
            s1 = "Under" if c[5] <= soglia else "Over"
            s2 = "Under" if c[6] <= soglia else "Over"
            if not re.search(rf"{c[5]:,} <span[^>]*>{s1}</span>.*{c[6]:,} <span[^>]*>{s2}</span>", riga):
                errori.append(f"7%: riga dei Comuni vicini sbagliata per {c[1]}")
        for nome, a25, ok26 in (("Grottaglie", "Over", "Under"), ("Oristano", "Over", "Under"), ("Ostuni", "Under", "Under")):
            riga = next((x for x in righe if f">{nome} (" in x), "")
            if re.findall(r">(Under|Over)<", riga) != [a25, ok26]:
                errori.append(f"7%: {nome} non come nella verifica del 30/10/2026 ({a25} per il 2026, {ok26} per il 2027)")
    if "regions" in P:
        t, main, testo = P["regions"]
        for r in ("Lazio", "Marche", "Umbria"):
            cc = [c for c in comuni if c[4] == r and area(c) in (2, 3)]
            tab = re.search(rf'id="t-sisma-{r.lower()}".*?<tbody>(.*?)</tbody>', main, re.S)
            righe = re.findall(RE_TR_V, tab.group(1), re.S) if tab else []
            if len(righe) != len(cc):
                errori.append(f"7%: {r}, {len(righe)} Comuni del sisma invece di {len(cc)}")
            for c in cc:
                riga = next((x for x in righe if f">{html.escape(c[1])} ({c[3]})" in x), "")
                if f"{c[5]:,}" not in riga or f"{c[6]:,}" not in riga:
                    errori.append(f"7%: {r}, cifre ISTAT mancanti per {c[1]}")
        for r in regioni:
            n = sum(1 for c in comuni if c[4] == r and c[5] > soglia)
            if not re.search(rf"{re.escape({'Sicilia': 'Sicily', 'Sardegna': 'Sardinia', 'Puglia': 'Puglia (Apulia)'}.get(r, r))}: {n} towns? over 30,000", testo):
                errori.append(f"7%: {r}, numero di Comuni sopra la soglia diverso da {n}")
        for x in ("Valfornace", "Fabriano", "L'Aquila", "Teramo"):
            if x not in testo:
                errori.append(f"7%: pagina delle regioni senza {x}")
    # towns.json = dati
    tj = cart / "towns.json"
    if not tj.exists():
        errori.append("7%: towns.json mancante")
        return errori, len(P), 0, []
    T = json.loads(tj.read_text(encoding="utf-8"))
    if T["soglia"] != soglia or [a[1] for a in T["anni"]] != ["2025", "2026"] or len(T["c"]) != len(comuni):
        errori.append("7%: towns.json non coerente con i dati (soglia, anni o numero di Comuni)")
    else:
        for r, c in zip(T["c"], comuni):
            if r[:3] != [c[1], c[2], c[3]] or r[4] != area(c) or r[5:] != c[5:7] or T["reg"][r[3]] != {"Sicilia": "Sicily", "Sardegna": "Sardinia", "Puglia": "Puglia (Apulia)", "Toscana": "Tuscany", "Lombardia": "Lombardy", "Piemonte": "Piedmont", "Valle d'Aosta/Vallée d'Aoste": "Aosta Valley", "Trentino-Alto Adige/Südtirol": "Trentino-South Tyrol"}.get(c[4], c[4]):
                errori.append(f"7%: towns.json diverso dai dati per {c[1]}")
                break
    # motore JS dello strumento = Python, su tutti i Comuni e i due anni; ricerca per nome esatto
    n_js = 0
    if "" in P:
        js = next(x for x in re.findall(r"<script>(.*?)</script>", P[""][0], re.S) if "window.F7=C" in x)
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js + "\nvar D=" + json.dumps(T, ensure_ascii=False) +
                ";var st=[];D.c.forEach(function(r){st.push([window.F7.stato(r,0,D),window.F7.stato(r,1,D)]);});"
                "var ce=D.c.map(function(r,i){var x=window.F7.cerca(r[0],D,50);return x.indexOf(i)>=0&&x.length&&(D._k[x[0]][0]===D._k[i][0]||D._k[x[0]][1]===D._k[i][0]);});"
                "var pr=['ostuni','GROTTAGLIE','cefalu','lec','sant','xx'].map(function(q){return window.F7.cerca(q,D,8).map(function(j){return D.c[j][0];});});"
                "var bo=[window.F7.stato(['x','','XX',0,1,D.soglia,D.soglia+1],0,D),window.F7.stato(['x','','XX',0,1,D.soglia,D.soglia+1],1,D),window.F7.stato(['x','','XX',0,0,1,1],0,D)];"
                "console.log(JSON.stringify({st:st,ce:ce,pr:pr,bo:bo}));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errori.append(f"7%: JS dello strumento non eseguibile: {r.stderr[-300:]}")
        else:
            o = json.loads(r.stdout)
            for c, s in zip(comuni, o["st"]):
                attesi = ["area" if not area(c) else ("ok" if c[5 + i] <= soglia else "over") for i in (0, 1)]
                n_js += 2
                if s != attesi:
                    errori.append(f"7%: strumento, {c[1]}: JS {s} ≠ Python {attesi}")
                    break
            sbagliati = [c[1] for c, x in zip(comuni, o["ce"]) if not x]
            if sbagliati:
                errori.append(f"7%: la ricerca per nome esatto non trova per primi {len(sbagliati)} Comuni (es. {sbagliati[:3]})")
            if o["bo"] != ["ok", "over", "area"]:
                errori.append(f"7%: strumento sbagliato sulla soglia esatta (30.000 = sotto, 30.001 = sopra): {o['bo']}")
            if o["pr"][0][:1] != ["Ostuni"] or o["pr"][1][:1] != ["Grottaglie"] or o["pr"][2][:1] != ["Cefalù"] or o["pr"][5]:
                errori.append(f"7%: ricerca di prova inattesa: {o['pr']}")
    for f, link in (("index.html", 'href="italy-7-percent-flat-tax/"'), ("how-it-works/index.html", 'href="../italy-7-percent-flat-tax/"'),
                    ("italy-digital-nomad-visa/index.html", 'href="../italy-7-percent-flat-tax/"'), ("country/italy/index.html", 'href="../../italy-7-percent-flat-tax/"'),
                    ("about/index.html", 'href="../italy-7-percent-flat-tax/"')):
        if tolta(f.replace("index.html", "")):
            continue
        if link not in (SITO / f).read_text(encoding="utf-8"):
            errori.append(f"7%: {f} non rimanda alla sezione")
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import flat7 as R7
        voci = [(k, v["fonte"], v["frammento"]) for k, v in D["letture"].items() if v["fonte"] in ("art24ter", "l34", "ade", "art247", "circ21e")]
        rng = random.Random(20261031)
        testi = {}
        for nome, fonte, fr in rng.sample(voci, 8):
            if fonte not in testi:
                _m, testi[fonte], _b = R7.leggi(R7.FONTI[fonte])
            if not testi[fonte]:
                avviso("7%", f"fonte {fonte} non raggiungibile ora (frammento {nome} non riletto)")
                continue
            ok = fr in testi[fonte]
            riletti.append(f"{fonte} {nome}: {'presente' if ok else 'ASSENTE'}")
            if not ok:
                errori.append(f"7%: frammento {nome} non più in {fonte}")
    return errori, len(P), n_js, riletti


# ---------------------------------------------------------------- 24. Schengen visa from the UK / from Dubai (31/10/2026)
def controlla_sr():
    """24. Ricalcolo indipendente (vedi in cima al file). Restituisce (errori, pagine controllate)."""
    import hashlib
    from decimal import Decimal, ROUND_HALF_UP
    errori = []
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    C = json.loads((SITO.parent / "dati" / "cambi.json").read_text(encoding="utf-8"))
    S = json.loads((SITO.parent / "dati" / "schengen_residenti.json").read_text(encoding="utf-8"))
    cont = {k: S[k] for k in ("fonti", "letture", "riferimento", "fornitori", "ancoraggio_righe")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != S["impronta"]:
        errori.append("SR: impronta di dati/schengen_residenti.json diversa dal contenuto")
    anni = sorted(R["schengen"], key=int)
    a1, a0 = anni[-1], anni[-2]
    peg = S["letture"]["ancoraggio"]["valore"]
    tassa, bimbi, cop = (S["letture"][k]["valore"] for k in ("tassa_adulti", "tassa_bambini", "copertura"))
    if (tassa, bimbi, cop, peg) != (90, 45, 30000, 3.6725):
        errori.append(f"SR: valori ufficiali cambiati ({tassa}, {bimbi}, {cop}, {peg}): ricontrollare i testi delle pagine")

    def r2(x):  # stesso arrotondamento del sito (genera.r2: mezzo in su con margine sui float, es. 118482.19499999998 -> .20)
        return Decimal(repr(math.floor(x * 100 + 0.5 + 1e-9) / 100)).quantize(Decimal("0.01"))

    def fmt(x, val):
        d = r2(x)
        t = f"{d:,.2f}"
        t = t[:-3] if t.endswith(".00") else t
        return {"GBP": "£", "EUR": "€"}.get(val, f"{val} ") + t

    def locale(eur, val):
        return eur * C["tassi"]["GBP"] if val == "GBP" else eur * C["tassi"]["USD"] * peg

    def somma(righe):
        v = [0, 0, 0, 0, 0]
        for r in righe:
            for i in range(5):
                v[i] += r[3 + i]
        return v

    def pc(v):
        d = v[1] + v[2] + v[3]
        return v[3] / d if d else None

    def slug(s):
        return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

    def art(s):
        return ("the " + s) if s in ("Netherlands", "Czech Republic") else s

    sitemap = sitemap_completa()
    n = 0
    paesi = {"UNITED KINGDOM": ("schengen-visa-from-uk/", "GBP", "gb", "from the UK"), "UNITED ARAB EMIRATES": ("schengen-visa-from-dubai/", "AED", "ae", "from Dubai")}
    forn = {(F["paese"], F["stato"]) for F in S["fornitori"]}
    for P, (sez, val, gl, da) in paesi.items():
        righe1 = [r for r in R["schengen"][a1] if r[1] == P]
        righe0 = [r for r in R["schengen"][a0] if r[1] == P]
        stati = {}
        for r in righe1:
            stati.setdefault(r[0], []).append(r)
        st1 = {s: somma(rr) for s, rr in stati.items()}
        st0 = {}
        for r in righe0:
            st0.setdefault(r[0], []).append(r)
        st0 = {s: somma(rr) for s, rr in st0.items()}
        ok = sorted([s for s, v in st1.items() if v[0] >= 1000], key=lambda s: (pc(st1[s]), s))
        sotto = sorted([s for s, v in st1.items() if v[0] < 1000 and (v[0] or v[1] + v[2] + v[3])], key=lambda s: -st1[s][0])
        attese = [""] + [slug(s) for s in ok]
        pag = _pagine_sezione(sez, attese, errori, f"SR {gl}", affiliati=True)
        n += len(pag)
        if "" not in pag:
            continue
        t, main, testo, lead, _ = pag[""]
        tot = somma(righe1)
        if (f"did not issue <strong>{pc(tot) * 100:.1f}%</strong> of the {tot[1] + tot[2] + tot[3]:,} visa applications they decided" not in main
                or "European Commission" not in lead or not RE_DATA.search(lead) or "home-affairs.ec.europa.eu" not in main.split("</p>", 1)[0]):
            errori.append(f"SR {gl}: prima frase dell'hub senza cifra ricalcolata, fonte o data")
        if f"<strong>{html.escape(art(ok[0]))}</strong> had the lowest rate ({pc(st1[ok[0]]) * 100:.1f}%)" not in main or f"<strong>{art(ok[-1])}</strong> the highest" not in main:
            errori.append(f"SR {gl}: Stato più basso o più alto dell'hub diverso dal ricalcolo ({ok[0]}, {ok[-1]})")
        tab = re.search(rf'<table class="ord" id="t-sr-{gl}">.*?</table>', main, re.S)
        lette = []
        for tr in re.findall(r"<tr[^>]*><td>(.*?)</tr>", tab.group(0) if tab else "", re.S):
            nome = html.unescape(re.sub(r"<[^>]+>", "", tr.split("</td>", 1)[0]))
            lette.append((nome, re.findall(r'data-v="([^"]*)"', tr)))
        if [x[0] for x in lette] != ok + sotto:
            errori.append(f"SR {gl}: Stati o ordine della tabella dell'hub diversi dal ricalcolo")
        for nome, dv in lette:
            v, v0 = st1.get(nome), st0.get(nome)
            mev = sum(r[7] for r in stati.get(nome, [])), v[1] if v else 0
            atteso = [f"{pc(v):.6f}", (f"{pc(v0):.6f}" if v0 and v0[1] + v0[2] + v0[3] else ""), str(v[0]), str(v[3]),
                      (f"{mev[0] / mev[1]:.6f}" if mev[1] else "")]
            if dv != atteso:
                errori.append(f"SR {gl}: riga {nome} della tabella dell'hub {dv} diversa dal ricalcolo {atteso}")
        def righe_costi(main):
            return [f'<td class="n">€{a:,}</td><td class="n">{fmt(locale(a, val), val)}</td>' for a in (tassa, bimbi, cop)]
        for x in righe_costi(main):
            if x not in main:
                errori.append(f"SR {gl}: riga dei costi {x} assente o diversa dal ricalcolo nell'hub")
        if 'rel="sponsored noopener"' in main and "safetywing.com" not in main and "tradedoubler.com" not in main and "axa-schengen.com" not in main:
            errori.append(f"SR {gl}: link sponsorizzato non previsto nell'hub")

        def riquadro_sw(main, dove):
            # revisione 31/10/2026: SafetyWing non garantisce l'accettazione per il visto Schengen; il riquadro deve dirlo con le sue parole
            # e non presentare la polizza come adatta alla domanda ("for your application")
            if "safetywing.com" in main:
                box = re.search(r'<section class="card aff-r"[^>]*>.*?</section>', main, re.S)
                b = box.group(0) if box else ""
                if "cannot guarantee" not in b or "safetywing.com/nomad-insurance/faq" not in b or not RE_DATA.search(html.unescape(re.sub(r"<[^>]+>", "", b))):
                    errori.append(f"SR {gl}: riquadro SafetyWing senza la frase 'cannot guarantee', la FAQ o la data in {dove}")
                if re.search(r"for your application|meets? the (visa )?requirements?|accepted by (the )?consulates|valid for (a|the|your) (Schengen )?visa", b, re.I):
                    errori.append(f"SR {gl}: riquadro SafetyWing presenta la polizza come adatta al visto in {dove}")
        riquadro_sw(main, "hub")
        # pagine degli Stati
        for s in ok:
            k = slug(s)
            if k not in pag:
                continue
            t, main, testo, lead, perc = pag[k]
            v = st1[s]
            dec = v[1] + v[2] + v[3]
            if (f"received {v[0]:,} Schengen visa applications made" not in lead or f"did not issue {pc(v) * 100:.1f}% of the {dec:,}" not in lead
                    or "European Commission" not in lead or not RE_DATA.search(lead)):
                errori.append(f"SR {gl}: prima frase di {k} diversa dal ricalcolo o senza fonte e data")
            if f"<strong>{pc(v) * 100:.1f}%</strong> not issued ({v[3]:,} of {dec:,} decisions)" not in main:
                errori.append(f"SR {gl}: riquadro di {k} diverso dal ricalcolo")
            if f"<b>{ok.index(s) + 1} of {len(ok)}</b>" not in main:
                errori.append(f"SR {gl}: posizione di {k} diversa dal ricalcolo")
            tc = re.search(r'<table class="ord" id="t-cons-sr">.*?</table>', main, re.S)
            righe_c = re.findall(r"<tr><td>(.*?)</td>(.*?)</tr>", tc.group(0) if tc else "", re.S)
            attese_c = sorted((r for r in stati[s] if r[3] > 0), key=lambda r: -r[3])
            if len(righe_c) != len(attese_c):
                errori.append(f"SR {gl}: righe dei consolati di {k} ({len(righe_c)}) diverse dal file ({len(attese_c)})")
            for (citta, celle), r in zip(righe_c, attese_c):
                dv = re.findall(r'data-v="([^"]*)"', celle)
                if citta.upper() != r[2] or dv[:4] != [f"{pc(r[3:7]):.6f}", str(r[3]), str(r[4]), str(r[6])]:
                    errori.append(f"SR {gl}: consolato {citta} di {k} diverso dal file")
            for x in righe_costi(main):
                if x not in main:
                    errori.append(f"SR {gl}: riga dei costi {x} assente o diversa dal ricalcolo in {k}")
            for imp, v_, _ in S["riferimento"][s]["importi"]:
                eur = imp if v_ == "EUR" else imp / C["tassi"][v_]
                if f"≈ <strong>{fmt(locale(eur, val), val)}</strong>" not in main:
                    errori.append(f"SR {gl}: importo di riferimento {v_} {imp} di {k} non convertito come atteso ({fmt(locale(eur, val), val)})")
            if html.escape(S["riferimento"][s]["frammento"][len(s):].lstrip("* "), quote=True) not in main:
                errori.append(f"SR {gl}: parole della tabella degli importi di riferimento mancanti in {k}")
            nomi_forn = re.search(r"VFS|TLScontact|BLS International", testo)
            if (P, s) in forn and not nomi_forn:
                errori.append(f"SR {gl}: fornitore letto ma non scritto in {k}")
            if (P, s) not in forn and nomi_forn:
                errori.append(f"SR {gl}: fornitore nominato senza lettura della pagina ufficiale in {k}")
            if re.search(r"you will (get|be granted)|guarantee[ds]? (a|your) visa|easy to get", testo, re.I):
                errori.append(f"SR {gl}: promessa sul visto in {k}")
            if "the consulate decides" not in testo.lower():
                errori.append(f"SR {gl}: manca 'the consulate decides' in {k}")
            riquadro_sw(main, k)
        # link dalle pagine dei rifiuti
        slug_p = "united-kingdom" if P == "UNITED KINGDOM" else "united-arab-emirates"
        rp = (SITO / "visa-refusal-rates" / slug_p / "index.html").read_text(encoding="utf-8")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", rp).group(1))
        if not titolo.startswith(f"Schengen visa {da}") or len(titolo) > 70:
            errori.append(f"SR {gl}: titolo della pagina dei rifiuti {slug_p}: {titolo!r}")
        primo = "".join(re.findall(r'<p class="lead">(.*?)</p>', rp.split('<main id="main">', 1)[1], re.S)[:2])   # 29/12/2026: cifra e rimando in due righe
        if f'href="../../{sez}"' not in primo or f"{pc(tot) * 100:.1f}%" not in primo:
            errori.append(f"SR {gl}: la prima risposta della pagina dei rifiuti {slug_p} non porta all'hub o ha un'altra cifra")
        fpp = SITO / "visa-refusal-rates" / slug_p / "easiest-schengen-visa" / "index.html"
        fp = "" if tolta(f"visa-refusal-rates/{slug_p}/easiest-schengen-visa/") else fpp.read_text(encoding="utf-8")   # 26/12/2026: tolta (controllo 44)
        if fp and f'href="../../../{sez}"' not in fp:
            errori.append(f"SR {gl}: la pagina easiest di {slug_p} non porta all'hub")
        for s in ok:
            if tolta(f"visa-refusal-rates/schengen/{slug(s)}/"):
                continue
            ps = (SITO / "visa-refusal-rates" / "schengen" / slug(s) / "index.html").read_text(encoding="utf-8")
            if f'href="../../../{sez}{slug(s)}/"' not in ps and not tolta(f"{sez}{slug(s)}/"):
                errori.append(f"SR {gl}: la pagina Schengen di {s} non porta a {sez}{slug(s)}/")
    home = (SITO / "index.html").read_text(encoding="utf-8")
    pano = (SITO / "visa-refusal-rates" / "index.html").read_text(encoding="utf-8")
    pie = (SITO / "about" / "index.html").read_text(encoding="utf-8").split("<footer>", 1)[1]
    for sez in ("schengen-visa-from-uk/", "schengen-visa-from-dubai/"):
        if f'href="{sez}"' not in home or f'href="../{sez}"' not in pano or f'href="../{sez}"' not in pie:
            errori.append(f"SR: link a {sez} mancante dalla home, dalla panoramica dei rifiuti o dal piè di pagina")
    # riquadro AXA: spento finché l'URL è vuoto; acceso con un URL di prova ha rel sponsored, etichetta e dicitura
    aff = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    if "_axa_schengen" not in aff:
        errori.append("SR: voce _axa_schengen mancante in dati/affiliati.json")
    elif not aff["_axa_schengen"]["url"]:
        if G.box_axa("../") != "" or any("axa-schengen" in f.read_text(encoding="utf-8").split('<main id="main">', 1)[1].lower()
                                          for f in (SITO / "schengen-visa-from-uk").rglob("index.html")):
            errori.append("SR: riquadro AXA visibile con l'URL vuoto")
        vecchio = G.URL_AXA
        G.URL_AXA = "https://clk.tradedoubler.com/click?p=0&a=0&url=https%3A%2F%2Fwww.axa-schengen.com%2F"
        prova = G.box_axa("../")
        G.URL_AXA = vecchio
        if 'rel="sponsored noopener"' not in prova or "Affiliate" not in prova or G.MON.RIGA_EN not in prova or "does not change the decision" not in prova:
            errori.append("SR: riquadro AXA (prova con URL) senza rel sponsored, etichetta o dicitura")
    return errori, n

# ---------------------------------------------------------------- 25. Esperimento "pagine più facili da citare" (31/10/2026)
def controlla_esperimento():
    import csv
    import hashlib
    import importlib.util
    errori = []
    fj = SITO.parent / "dati" / "esperimento_citazioni.json"
    if not fj.exists():
        return ["Esperimento: dati/esperimento_citazioni.json mancante"], 0, 0, 0
    E = json.loads(fj.read_text(encoding="utf-8"))
    spec = importlib.util.spec_from_file_location("esp_cit", SITO.parent / "raccolta" / "esperimento_citazioni.py")
    X = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(X)
    # 1. gruppi: stesso risultato dal seme e dalla linea di base salvata; coppie = pagine Paese meno le escluse
    pag = [(s, v["nome"], v["domande"]) for s, v in E["pagine"].items()]
    lb = {s: [v["visite"], v["visite_assistente"]] for s, v in E["pagine"].items()}
    if X.coppie_e_gruppi(pag, lb, E["seme"]) != E["coppie"]:
        errori.append("Esperimento: coppie o pagine trattate diverse da quelle ricalcolate con il seme")
    slug_p = {G.SLUG_RIF[p]: p for p in G.PAESI_RIF}
    in_coppia = [s for c in E["coppie"] for s in c["pagine"]]
    if sorted(in_coppia + list(E["escluse"])) != sorted(slug_p) or len(set(in_coppia)) != len(in_coppia):
        errori.append("Esperimento: le coppie non coprono esattamente le pagine Paese meno le escluse")
    tratt = [c["trattata"] for c in E["coppie"]]
    contr = [s for c in E["coppie"] for s in c["pagine"] if s != c["trattata"]]
    # 5/12/2026: esperimento chiuso (chiuso_il): il formato va anche alle pagine di controllo, con lo stesso codice e gli stessi controlli
    chiuso = bool(E.get("chiuso_il"))
    if chiuso:
        K = E.get("chiusura") or {}
        if E["chiuso_il"] != "2026-12-05" or not K.get("motivo") or not K.get("misura_dal") or not K.get("misura_al") \
                or not isinstance(K.get("trattate"), int) or not isinstance(K.get("controllo"), int) \
                or sorted(K.get("per_pagina", {})) != sorted(tratt + contr) \
                or sum(K["per_pagina"][x] for x in tratt) != K["trattate"] or sum(K["per_pagina"][x] for x in contr) != K["controllo"] \
                or K.get("coppie_vinte", 0) + K.get("coppie_pari", 0) + K.get("coppie_perse", 0) != len(E["coppie"]):
            errori.append("Esperimento: chiusura senza motivo, periodo o misura per pagina coerente con i totali (dati/esperimento_citazioni.json)")
        else:   # i conti della chiusura rifatti qui dalle visite per pagina
            v_, p_, pe_ = 0, 0, 0
            for c in E["coppie"]:
                a_ = K["per_pagina"][c["trattata"]]
                b_ = sum(K["per_pagina"][x] for x in c["pagine"] if x != c["trattata"])
                v_, p_, pe_ = v_ + (a_ > b_), p_ + (a_ == b_), pe_ + (a_ < b_)
            if (v_, p_, pe_) != (K["coppie_vinte"], K["coppie_pari"], K["coppie_perse"]) or K.get("differenza") != K["trattate"] - K["controllo"] \
                    or abs(K.get("rapporto", 0) - K["trattate"] / max(K["controllo"], 1)) > 0.006:
                errori.append("Esperimento: coppie vinte/pari/perse, differenza o rapporto della chiusura diversi dal ricalcolo sulle visite per pagina")
        registro = (SITO.parent.parent / "studio-business" / "intelaiatura" / "esperimento-citazioni-2026-10-31.md")
        if not registro.exists() or "5/12/2026" not in registro.read_text(encoding="utf-8") or "chius" not in registro.read_text(encoding="utf-8").lower():
            errori.append("Esperimento: la chiusura del 5/12/2026 non è scritta in studio-business/intelaiatura/esperimento-citazioni-2026-10-31.md")
    if sorted(tratt) != E["trattate"] or sorted(contr) != E["controllo"] or set(tratt) | (set(contr) if chiuso else set()) != G.TRATTATE:
        errori.append("Esperimento: elenchi trattate/controllo incoerenti con le coppie o con genera.TRATTATE")
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    anni = sorted(R["schengen"], key=int)
    a1, a0 = anni[-1], anni[-2]
    reg = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]

    def somme(anno, paese):   # ricalcolo indipendente: Stato -> [domande, uniformi, LTV, non rilasciati, MEV]
        out = {}
        for r in R["schengen"][anno]:
            if r[1] == paese:
                v = out.setdefault(r[0], [0, 0, 0, 0, 0])
                for i in range(5):
                    v[i] += r[3 + i]
        return out

    def pc(n, d):
        return f"{n / d * 100:.1f}" if d else ""

    n_csv = 0
    for s in tratt + (contr if chiuso else []):
        if tolta(f"visa-refusal-rates/{s}/"):   # 26/12/2026: pagina dell'esperimento chiuso tolta con il secondo sfoltimento (controllo 44)
            continue
        p = slug_p[s]
        t = leggi(f"visa-refusal-rates/{s}/index.html")
        perc = f"visa-refusal-rates/{s}/"
        d = reg.get(perc, [None])[0]
        hero = re.search(r'<section class="hero">.*?</section>', t, re.S).group(0)
        if f'<p class="agg">Updated on <time class="agg-t" datetime="{d}">{G.data_lunga(d)}</time>' not in hero:
            errori.append(f"Esperimento {s}: data 'Updated on' assente dal titolo o diversa dal lastmod {d}")
        lds = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        tipi = {x["@type"]: x for x in lds}
        wp, ds = tipi.get("WebPage", {}), tipi.get("Dataset", {})
        if wp.get("dateModified") != d or ds.get("dateModified") != d:
            errori.append(f"Esperimento {s}: dateModified del JSON-LD diverso dal lastmod {d}")
        if any("datePublished" in x for x in lds):
            errori.append(f"Esperimento {s}: datePublished aggiunto (non c'era prima)")
        dist = ds.get("distribution") or [{}]
        if (ds.get("license") != "https://creativecommons.org/licenses/by/4.0/" or dist[0].get("contentUrl") != f"{G.URL_SITO}/{perc}data.csv"
                or dist[0].get("encodingFormat") != "text/csv" or len(ds.get("description", "")) < 50):
            errori.append(f"Esperimento {s}: schema Dataset senza licenza, descrizione o link al CSV")
        # 29/12/2026 (revisione indipendente): niente «Key figures» (ripeteva i 4 numeri del riquadro dei numeri sopra la piega); il link al
        # CSV sta nella riga della fonte sotto la tabella principale, con il file della Commissione, la data di scaricamento e la licenza
        st1, st0 = somme(a1, p), somme(a0, p)
        if 'id="key-figures"' in t:
            errori.append(f"Esperimento {s}: riquadro Key figures ancora in pagina (tolto il 29/12)")
        f1 = R["fonti"][f"schengen_{a1}"]
        fonte = next((x for x in re.findall(r'<p class="fonte">.*?</p>', t, re.S) if 'href="data.csv"' in x), "")
        if (html.escape(f1["url"]) not in fonte or "downloaded on " + G.data_lunga(f1["scaricato_il"]) not in fonte or "CC BY 4.0" not in fonte
                or t.count('href="data.csv"') != 1):
            errori.append(f"Esperimento {s}: riga della fonte con il link al CSV, il file della Commissione, la data o la licenza mancante")
        # data.csv
        fc = SITO / perc / "data.csv"
        if not fc.exists():
            errori.append(f"Esperimento {s}: data.csv mancante")
            continue
        righe = list(csv.reader(fc.read_text(encoding="utf-8").splitlines()))
        n_csv += 1
        if righe[0] != G.COLONNE_CSV or any(len(r) != len(G.COLONNE_CSV) for r in righe):
            errori.append(f"Esperimento {s}: data.csv con intestazione o numero di campi sbagliati")
            continue
        atteso = []
        for anno, st in ((a1, st1), (a0, st0)):
            if not st:
                continue
            tot = [sum(v[i] for v in st.values()) for i in range(5)]
            for nome_s, v in [("All Schengen countries", tot)] + sorted(st.items(), key=lambda x: (-x[1][0], x[0])):
                dd = v[1] + v[2] + v[3]
                if v[0] == 0 and dd == 0:
                    continue
                atteso.append([anno, G.nome_paese(p), nome_s, str(v[0]), str(v[1]), str(v[4]), str(v[2]), str(v[3]), str(dd), pc(v[3], dd)])
        if righe[1:] != atteso:
            errori.append(f"Esperimento {s}: data.csv diverso dal ricalcolo da dati/rifiuti.json")
        for r in righe[1:]:
            if not all(x.isdigit() for x in r[3:9]) or (r[9] and not re.fullmatch(r"\d{1,3}\.\d", r[9])):
                errori.append(f"Esperimento {s}: data.csv con valori non numerici")
                break
    # 3. controllo: identico a prima
    uguali_byte = 0
    for s in ([] if chiuso else contr):
        t = leggi(f"visa-refusal-rates/{s}/index.html")
        segni = [m for m in G.SEGNI_ESPERIMENTO if m in t] + (["Updated on"] if "Updated on" in t else []) + (["Key figures"] if "Key figures" in t else [])
        if segni:
            errori.append(f"Esperimento {s} (controllo): elementi del trattamento {segni}")
        if (SITO / "visa-refusal-rates" / s / "data.csv").exists():
            errori.append(f"Esperimento {s} (controllo): data.csv presente")
        imp = E["impronte_controllo"].get(s, {})
        if G.impronta_contenuto(t) != imp.get("contenuto"):
            errori.append(f"Esperimento {s} (controllo): contenuto cambiato rispetto all'impronta salvata il {E['creato_il']}")
        uguali_byte += hashlib.sha256(t.encode("utf-8")).hexdigest() == imp.get("file_sha256")
    # nessun segno del trattamento fuori dalle pagine trattate e da quelle del formato esteso (controllo 45), nessun segnaposto rimasto
    estese = {(p if p.endswith(".html") else p + "index.html") for p in set(pagine_formato_esteso()[0]) | SOTTILI_V}
    for f in SITO.rglob("index.html"):
        r = f.relative_to(SITO).as_posix()
        tt = f.read_text(encoding="utf-8")
        if G.AGG_ISO in tt or G.AGG_TESTO in tt:
            errori.append(f"Esperimento: segnaposto della data rimasto in {r}")
        if ('id="key-figures"' in tt or 'class="agg-t"' in tt) and r not in {f"visa-refusal-rates/{s}/index.html" for s in tratt + (contr if chiuso else [])} | estese:
            errori.append(f"Esperimento: elementi del trattamento fuori dal gruppo trattato in {r}")
    return errori, len(tratt) + (len(contr) if chiuso else 0), n_csv, uguali_byte


# ---------------------------------------------------------------- 26. Australian citizenship ceremony wait times (31/10/2026)
_PCT = re.compile(r"^\d{1,3}%$")


def _celle(tr):
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]


def _media(righe):
    tot = sum(r[2] or 0 for r in righe)
    return tot, [sum((r[2] or 0) * r[3 + i] for r in righe) / tot for i in range(3)] if tot else [0, 0, 0]


def _ord26(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def controlla_cer():
    """26. Ricalcolo indipendente da dati/cerimonie.json e dalla risposta grezza di Home Affairs (raccolta/_grezzi/cerimonie/, o riscaricata
    con lo stesso POST se online): righe del JSON = risposta ufficiale; pagine attese = indice + council con 3+ suggerimenti e persone in attesa
    + pagina dei tempi, in sitemap, titoli ≤ 70; prima frase con cifra, fonte e data; tabella dell'indice = 539 righe del JSON (nome, Stato,
    numero, 3 quote, data); tabella degli Stati = ricalcolo ponderato; pagine dei council: cifre, posizione nello Stato, confronto, storico,
    council vicini; pagina dei tempi: percentili, domande in lavorazione e ricevute; avviso "Home Affairs and your council decide", licenza
    CC BY 3.0 AU, nessuna data di cerimonia inventata, nessun link sponsorizzato; link da home, pagina Australia, How it works."""
    import hashlib
    errori = []
    D = json.loads((SITO.parent / "dati" / "cerimonie.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("fonti", "lista", "tempi", "storico", "storico_tempi")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("Cerimonie: impronta di dati/cerimonie.json diversa dal contenuto")
    L, T = D["lista"], D["tempi"]
    righe, al, pub = L["righe"], L["al"], L["modificata"]
    per_nome = {r[0]: r for r in righe}
    # 1. risposta ufficiale grezza
    raw = None
    f = SITO.parent / "raccolta" / "_grezzi" / "cerimonie" / f"lista-{al}.json"
    if f.exists():
        raw = f.read_bytes()
    elif "--offline" not in sys.argv:
        try:
            req = urllib.request.Request(D["fonti"]["lista"]["url"], data=json.dumps({"webUrl": "/", "listName": "citizenshipCeremony"}).encode(),
                                         headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "Python-urllib/3 (client semplice, nessun browser)"})
            raw = urllib.request.urlopen(req, timeout=90).read()
        except Exception:  # noqa: BLE001
            raw = None
    n_raw = 0
    if raw is not None:
        uff = json.loads(raw.decode("utf-8"))["d"]["data"]
        if hashlib.sha256(raw).hexdigest() != D["fonti"]["lista"]["sha256"] and {x["Modified"] for x in uff} == {"/".join(reversed(pub.split("-")))}:
            errori.append("Cerimonie: risposta ufficiale con la stessa data ma contenuto diverso da quello salvato")
        if {x["Modified"] for x in uff} == {"/".join(reversed(pub.split("-")))}:
            if len(uff) != len(righe):
                errori.append(f"Cerimonie: {len(uff)} righe ufficiali, {len(righe)} nel JSON")
            for x in uff:
                nome = html.unescape(x["Title"]).replace("​", "").strip()
                r = per_nome.get(nome)
                tot = html.unescape(x["TotalApprovedApplicants"]).strip()
                atteso = [nome, x["State"].strip(), None if tot == "<5" else int(tot.replace(",", "")),
                          int(x["LessThanThreeMonths"].strip("% ")), int(x["WaitTime3To6Months"].strip("% ")), int(x["Wait_x0020_time_x0020_more_x0020"].strip("% "))]
                if r != atteso:
                    errori.append(f"Cerimonie: riga di {nome} diversa dalla risposta ufficiale ({r} invece di {atteso})")
                n_raw += 1
    # 2. pagine attese
    soglia = 2   # dall'11/11/2026 (prima 3)
    if G.SOGLIA_DOMANDA_CER != soglia:
        errori.append("Cerimonie: soglia della domanda cambiata in genera.py senza aggiornare il controllo 26")
    con_pagina = [r for r in righe if len(D["domanda"]["council"].get(r[0], [])) >= soglia and r[2]]
    slug = G.SLUG_CER
    if len(set(slug.values())) != len(slug):
        errori.append("Cerimonie: slug ripetuti")
    stati_slug = {"NSW": "new-south-wales", "VIC": "victoria", "QLD": "queensland", "WA": "western-australia", "SA": "south-australia",
                  "TAS": "tasmania", "NT": "northern-territory"}   # pagine per Stato dall'11/11/2026 (l'ACT ha un solo council)
    if G.SLUG_STATI_CER != stati_slug:
        errori.append("Cerimonie: pagine degli Stati in genera.py diverse da quelle del controllo 26")
    pag = _pagine_sezione(G.SEZ_CER, [""] + [slug[r[0]] for r in con_pagina] + list(stati_slug.values()), errori, "Cerimonie")
    pag.update({"tempi": x for x in _pagine_sezione(G.SEZ_TEMPI_CER, [""], errori, "Cerimonie tempi").values()})
    tot, med = _media(righe)
    dl = G.data_lunga
    for k, (t, main, testo, lead, perc) in pag.items():
        if "Home Affairs and your council decide" not in main:
            errori.append(f"Cerimonie: avviso 'Home Affairs and your council decide' mancante in {perc}")
        if "https://creativecommons.org/licenses/by/3.0/au/" not in main or "Australian Government Department of Home Affairs" not in main:
            errori.append(f"Cerimonie: licenza CC BY 3.0 AU o attribuzione mancante in {perc}")
        if "Department of Home Affairs" not in lead:
            errori.append(f"Cerimonie: la prima frase di {perc} non nomina la fonte")
        if re.search(r"ceremon[a-z]* (on|is on|will be on) \d{1,2} (" + "|".join(G.MESI) + ")", testo, re.I):
            errori.append(f"Cerimonie: data di cerimonia scritta in {perc} (Home Affairs non le pubblica)")
    # indice
    if "" in pag:
        t, main, testo, lead, perc = pag[""]
        if f"On {dl(al)}, {tot:,} people approved for Australian citizenship were waiting for a ceremony in {len(righe)} council areas" not in lead or dl(pub) not in lead:
            errori.append("Cerimonie: prima frase dell'indice senza cifra, numero di council o date ricalcolati")
        tb = re.search(r'<table class="ord" id="t-cer">.*?<tbody>(.*?)</tbody>', main, re.S)
        # 5/12/2026: la riga di un council senza più la sua pagina porta l'ancora id="c-<slug>" a cui arriva il 301 del vecchio indirizzo
        trs3 = re.findall(r'<tr(?: id="(c-[a-z0-9-]+)")? data-stato="(\w+)">(.*?)</tr>', tb.group(1), re.S) if tb else []
        trs = [(b_, c_) for _, b_, c_ in trs3]
        ancore = {a_ for a_, _, _ in trs3 if a_}
        attese_anc = {"c-" + slug[r[0]] for r in con_pagina if tolta(f"{G.SEZ_CER}{slug[r[0]]}/")}
        if ancore != attese_anc:
            errori.append(f"Cerimonie: ancore delle righe dei council senza pagina diverse dalle attese ({len(ancore)} contro {len(attese_anc)}): {sorted(ancore ^ attese_anc)[:5]}")
        for a_, _, c_ in trs3:
            if a_ and per_nome.get(_celle("<tr>" + c_ + "</tr>")[0]) not in [r for r in con_pagina if "c-" + slug[r[0]] == a_]:
                errori.append(f"Cerimonie: l'ancora {a_} non è sulla riga del suo council")
        if len(trs) != len(righe):
            errori.append(f"Cerimonie: tabella dell'indice con {len(trs)} righe invece di {len(righe)}")
        corto = f"{int(al[8:])} {G.MESI[int(al[5:7]) - 1][:3]} {al[:4]}"
        for st, tr in trs:
            c = _celle("<tr>" + tr + "</tr>")
            r = per_nome.get(c[0])
            if not r:
                errori.append(f"Cerimonie: council {c[0]!r} nella tabella ma non nel JSON")
                continue
            q = ["–"] * 3 if r[2] == 0 else [f"{x}%" for x in r[3:]]
            if c != [r[0], r[1], "<5" if r[2] is None else f"{r[2]:,}", *q, corto] or st != r[1]:
                errori.append(f"Cerimonie: riga di {r[0]} nell'indice diversa dal JSON ({c})")
            if ('href="' in tr) != (r in con_pagina and not tolta(f"{G.SEZ_CER}{slug[r[0]]}/")):
                errori.append(f"Cerimonie: link della riga di {r[0]} incoerente con la pagina")
        for s in G.STATI_CER:
            rr = [r for r in righe if r[1] == s]
            n_s, m_s = _media(rr)
            riga = f"<tr><td>{G.STATI_CER[s]}</td>"
            i = main.find(riga)
            c = _celle(main[i:main.find("</tr>", i) + 5]) if i >= 0 else []
            if c != [G.STATI_CER[s], str(len(rr)), f"{n_s:,}"] + [f"{x:.0f}%" for x in m_s]:
                errori.append(f"Cerimonie: riga dello Stato {s} diversa dal ricalcolo ({c})")
        kpi = re.findall(r"<b>([^<]+)</b>", main.split('class="kpi"', 1)[1].split("</div></div>", 1)[0]) if 'class="kpi"' in main else []
        if kpi[:3] != [f"{x:.0f}%" for x in med] or kpi[3] != f"{T['novanta']['cerimonia_mesi']} months":
            errori.append(f"Cerimonie: riquadro dell'indice {kpi} diverso dal ricalcolo")
    # council
    for r in con_pagina:
        s = slug[r[0]]
        if s not in pag:
            continue
        t, main, testo, lead, perc = pag[s]
        nome = "the ACT Government (Canberra)" if r[1] == "ACT" else r[0]
        frase = (f"On {dl(al)}, {r[2]:,} people approved for Australian citizenship were waiting for a ceremony with {nome} ({r[1]}): {r[3]}% had been waiting "
                 f"less than 3 months since approval, {r[4]}% between 3 and 6 months and {r[5]}% more than 6 months (Department of Home Affairs, "
                 f"ceremony wait times published on {dl(pub)}).")
        if lead.strip() != frase:
            errori.append(f"Cerimonie {s}: prima frase diversa dal ricalcolo")
        st = sorted([x for x in righe if x[1] == r[1] and x[2]], key=lambda x: (-x[2], x[0]))
        posto = [x[0] for x in st].index(r[0]) + 1
        n_st = sum(1 for x in righe if x[1] == r[1])
        if not re.search(rf"<strong>{r[2]:,}</strong> \({posto}(st|nd|rd|th) of {n_st} councils in {G.STATI_CER[r[1]]}\)", main):
            errori.append(f"Cerimonie {s}: numero o posizione nello Stato ({posto} di {n_st}) diversi")
        cmp_ = re.search(r"<h2>Compared with .*?<tbody>(.*?)</tbody>", main, re.S)
        rr = [_celle(x) for x in re.findall(r"<tr>.*?</tr>", cmp_.group(1), re.S)] if cmp_ else []
        m_s = _media([x for x in righe if x[1] == r[1]])[1]
        attese = [[f"{x}%" for x in r[3:]], [f"{x:.0f}%" for x in m_s], [f"{x:.0f}%" for x in med]]
        if [x[1:] for x in rr] != attese:
            errori.append(f"Cerimonie {s}: confronto con Stato e Australia diverso dal ricalcolo ({rr})")
        sto = re.search(r"<h2>History</h2>.*?<tbody>(.*?)</tbody>", main, re.S)
        rs = [_celle(x) for x in re.findall(r"<tr>.*?</tr>", sto.group(1), re.S)] if sto else []
        att = [[dl(d), "<5" if S["righe"][r[0]][0] is None else f"{S['righe'][r[0]][0]:,}"] + [f"{x}%" for x in S["righe"][r[0]][1:]]
               for d, S in sorted(D["storico"].items(), reverse=True) if r[0] in S["righe"]]
        if [x[:5] for x in rs] != att:
            errori.append(f"Cerimonie {s}: storico diverso dal JSON")
        # 20/12/2026: lo storico ha anche variazione, posto nello Stato (non per l'ACT) e posto in Australia di ogni uscita, ricalcolati qui
        nomi_st = {x[0] for x in righe if x[1] == r[1]}
        extra, prima = [], None
        for d, S in sorted(D["storico"].items()):
            v = S["righe"].get(r[0])
            if v is None:
                continue
            if v[0]:
                cl = sorted([(k, x[0]) for k, x in S["righe"].items() if x[0]], key=lambda x: (-x[1], x[0]))
                pn = [k for k, _ in cl].index(r[0]) + 1
                ps = [k for k, _ in cl if k in nomi_st].index(r[0]) + 1
            var = "–" if prima is None or v[0] is None else ("no change" if v[0] == prima else f"{'+' if v[0] > prima else '−'}{abs(v[0] - prima):,}")
            extra.append([var] + ([] if r[1] == "ACT" else [_ord26(ps) if v[0] else "–"]) + [f"{_ord26(pn)} of {len(cl)}" if v[0] else "–"])
            prima = v[0]
        if [x[5:] for x in rs] != extra[::-1]:
            errori.append(f"Cerimonie {s}: variazioni o posizioni dello storico diverse dal ricalcolo ({[x[5:] for x in rs]})")
        # 20/12/2026 (revisione): persone per fascia di attesa = persone × quota, arrotondate una volta (per eccesso da ,5) a due cifre
        # significative e alla decina; le quote fino al 2% restano quote. Ricalcolo con frazioni esatte.
        us_ = [S["righe"][r[0]] for d, S in sorted(D["storico"].items()) if S["righe"].get(r[0])]
        if len(us_) >= 2 and all(v[0] for v in us_) and min(v[0] for v in us_) >= 50:
            from fractions import Fraction
            import math as _m

            def _pers(n, q):
                if q <= 2:
                    return f"{q}%"
                x = Fraction(n * q, 100)
                if x < 10:
                    return "fewer than 10"
                k = 10 ** max(1, len(str(_m.floor(x))) - 2)
                return f"about {_m.floor(x / k + Fraction(1, 2)) * k:,}"
            ser = [", then ".join(_pers(v[0], v[1 + i]) for v in us_) for i in range(3)]
            att_p = f"under 3 months since approval {ser[0]}; 3 to 6 months {ser[1]}; over 6 months {ser[2]}."
            piano = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", main)))
            if att_p not in piano:
                errori.append(f"Cerimonie {s}: persone per fascia di attesa diverse dal ricalcolo (atteso «{att_p}»)")
        # i council dello Stato più vicini per numero (due sopra e due sotto) nella frase «Nearest in size within …»
        st_n = sorted([x for x in righe if x[1] == r[1] and x[2]], key=lambda x: (-x[2], x[0]))
        i_ = [x[0] for x in st_n].index(r[0])
        sopra, sotto = st_n[max(0, i_ - 2):i_], st_n[i_ + 1:i_ + 3]
        if r[1] != "ACT" and sopra and sotto:
            vic = ", ".join(f"{x[0]} ({x[2]:,}, {x[4] + x[5]}% over 3 months)" for x in sopra + sotto)
            vic_t = re.search(r"Nearest in size within [^:]+: (.*?)\.</p>", main)
            nomi_v = [G.nome_cer(x, True) for x in sopra + sotto]
            if not vic_t or [re.sub(r" \(.*", "", y) for y in re.split(r"\), ", vic_t.group(1) + ")")] != nomi_v or \
                    [x for x in re.findall(r"\(([\d,]+), (\d+)% over 3 months\)", vic_t.group(1))] != [(f"{x[2]:,}", str(x[4] + x[5])) for x in sopra + sotto]:
                errori.append(f"Cerimonie {s}: council vicini per numero diversi dal ricalcolo ({vic_t.group(1) if vic_t else None} invece di {vic})")
    # Stati (11/11/2026): prima frase, riquadro, tabella di tutti i council dello Stato, confronto con l'Australia, storico ricalcolati
    for st, sl in stati_slug.items():
        if sl not in pag:
            continue
        t, main, testo, lead, perc = pag[sl]
        rr = [r for r in righe if r[1] == st]
        n_s, m_s = _media(rr)
        frase = (f"On {dl(al)}, {n_s:,} people approved for Australian citizenship were waiting for a ceremony in {G.STATI_CER[st]}, in {len(rr)} council areas: "
                 f"{m_s[0]:.0f}% had been waiting less than 3 months since approval, {m_s[1]:.0f}% between 3 and 6 months and {m_s[2]:.0f}% more than 6 months "
                 f"(our weighted calculation from the Department of Home Affairs ceremony wait times published on {dl(pub)}).")
        if lead.strip() != frase:
            errori.append(f"Cerimonie {sl}: prima frase diversa dal ricalcolo")
        tb = re.search(r'<table class="ord" id="t-cer-s">.*?<tbody>(.*?)</tbody>', main, re.S)
        trs = re.findall(r"<tr[^>]*>.*?</tr>", tb.group(1), re.S) if tb else []
        corto = f"{int(al[8:])} {G.MESI[int(al[5:7]) - 1][:3]} {al[:4]}"
        if len(trs) != len(rr):
            errori.append(f"Cerimonie {sl}: {len(trs)} council nella tabella invece di {len(rr)}")
        for tr in trs:
            c = _celle(tr)
            r = per_nome.get(c[0])
            q = ["–"] * 3 if r and r[2] == 0 else [f"{x}%" for x in r[3:]] if r else []
            if not r or r[1] != st or c != [r[0], "<5" if r[2] is None else f"{r[2]:,}", *q, corto]:
                errori.append(f"Cerimonie {sl}: riga {c[:2]} diversa dal JSON")
                break
            if ('href="' in tr) != (r in con_pagina and not tolta(f"{G.SEZ_CER}{slug[r[0]]}/")):
                errori.append(f"Cerimonie {sl}: link della riga di {r[0]} incoerente con la pagina")
                break
        cmp_ = re.search(r'<table id="t-cmp">.*?<tbody>(.*?)</tbody>', main, re.S)
        rc = [_celle(x)[1:] for x in re.findall(r"<tr>.*?</tr>", cmp_.group(1), re.S)] if cmp_ else []
        if rc != [[f"{n_s:,}"] + [f"{x:.0f}%" for x in m_s], [f"{tot:,}"] + [f"{x:.0f}%" for x in med]]:
            errori.append(f"Cerimonie {sl}: confronto con l'Australia diverso dal ricalcolo ({rc})")
        sto = re.search(r'<table id="t-storico">.*?<tbody>(.*?)</tbody>', main, re.S)
        rs = [_celle(x) for x in re.findall(r"<tr>.*?</tr>", sto.group(1), re.S)] if sto else []
        att = []
        for d, S in sorted(D["storico"].items(), reverse=True):
            xs = [[k, st, *v] for k, v in S["righe"].items() if k in per_nome and per_nome[k][1] == st]
            if xs:
                n_d, m_d = _media(xs)
                att.append([dl(d), str(len(xs)), f"{n_d:,}"] + [f"{x:.0f}%" for x in m_d])
        if rs != att:
            errori.append(f"Cerimonie {sl}: storico dello Stato diverso dal ricalcolo")
        if f'href="../{sl}/"' not in leggi(f"{G.SEZ_CER}index.html").replace(f'href="{sl}/"', f'href="../{sl}/"'):
            errori.append(f"Cerimonie: l'indice non rimanda alla pagina dello Stato {sl}")
    # tempi
    if "tempi" in pag:
        t, main, testo, lead, perc = pag["tempi"]
        nov, P = T["novanta"], T["percentili"]
        if (f"90% of applications for Australian citizenship by conferral are processed within {nov['conferimento_mesi']} months" not in lead
                or f"within {nov['cerimonia_mesi']} months of approval" not in lead or dl(T["aggiornata"]) not in lead):
            errori.append("Cerimonie tempi: prima frase diversa dalle frasi ufficiali o senza data")
        for fr in ("conferimento", "cerimonia"):
            if T["frasi"][fr].replace(" ", " ") not in json.dumps(T["frasi"]):
                errori.append("Cerimonie tempi: frase ufficiale mancante nel JSON")
        tb = re.search(r"<h2>Processing times by percentile</h2>.*?<tbody>(.*?)</tbody>", main, re.S)
        rr = [_celle(x)[2:] for x in re.findall(r"<tr>.*?</tr>", tb.group(1), re.S)] if tb else []
        if rr != [P["conferimento"]["decisione"], P["conferimento"]["approvazione_cerimonia"], P["conferimento"]["domanda_cerimonia"],
                  P["discendenza"]["decisione"], P["prova"]["decisione"]]:
            errori.append(f"Cerimonie tempi: tabella dei percentili diversa dal JSON ({rr})")
        tb = re.search(r"<h2>Applications on hand and received</h2>.*?<tbody>(.*?)</tbody>", main, re.S)
        rr = [_celle(x)[1:] for x in re.findall(r"<tr>.*?</tr>", tb.group(1), re.S)] if tb else []
        if rr != [[f"{T['in_lavorazione'][k]:,}", f"{T['ricevute'][k]:,}"] for k in ("conferimento", "discendenza", "prova")]:
            errori.append("Cerimonie tempi: domande in lavorazione o ricevute diverse dal JSON")
    # collegamenti
    for f_, cosa in (("index.html", G.SEZ_CER), ("visa-refusal-rates/australia-visas/index.html", G.SEZ_CER), ("how-it-works/index.html", G.SEZ_CER),
                     ("index.html", G.SEZ_TEMPI_CER)):
        if f'href="{"" if f_ == "index.html" else "../../" if f_.count("/") == 2 else "../"}{cosa}"' not in leggi(f_):
            errori.append(f"Cerimonie: manca il link a {cosa} in {f_}")
    return errori, len(pag), n_raw


# ---------------------------------------------------------------- 27. Sezioni in spagnolo e portoghese: denaro per entrare in Europa (31/10/2026)
PAGINE_EE = {
    "es": ["", "requisitos-para-entrar-a-europa", "carta-de-invitacion-espana", "seguro-de-viaje-obligatorio-europa", "etias",
           "cuanto-dinero-para-entrar-a-espana", "cuanto-dinero-para-entrar-a-italia", "cuanto-dinero-para-entrar-a-francia",
           "cuanto-dinero-para-entrar-a-alemania", "cuanto-dinero-para-entrar-a-suiza", "cuanto-dinero-para-entrar-a-portugal"],
    "pt": ["", "requisitos-para-entrar-na-europa", "carta-convite-espanha", "seguro-viagem-obrigatorio-europa", "etias",
           "quanto-dinheiro-para-entrar-na-espanha", "quanto-dinheiro-para-entrar-na-italia", "quanto-dinheiro-para-entrar-na-franca",
           "quanto-dinheiro-para-entrar-na-alemanha", "quanto-dinheiro-para-entrar-na-suica", "quanto-dinheiro-para-entrar-em-portugal"],
}
STATI_PAG_EE = {"Spain": 5, "Italy": 6, "France": 7, "Germany": 8, "Switzerland": 9, "Portugal": 10}   # indice nella lista sopra
MESI_V = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
          "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]}


def _soldi_v(x, val, l):
    """Formattazione indipendente da genera.py: separatore delle migliaia '.', decimali ',', interi senza ',00'."""
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(repr(x)).quantize(Decimal("1") if val == "ISK" else Decimal("0.01"), rounding=ROUND_HALF_UP)
    intero, _, dec = f"{d:f}".partition(".")
    gruppi = []
    while len(intero) > 3:
        gruppi.insert(0, intero[-3:])
        intero = intero[:-3]
    t = ".".join([intero] + gruppi) + ("," + dec if dec and dec != "00" else "")
    if val == "EUR":
        return f"{t} €" if l == "es" else f"€ {t}"
    pre = {"USD": "US$ ", "MXN": "MX$ ", "BRL": "R$ "}.get(val)
    return pre + t if pre else f"{t} {val}"


def py_ee(v, dias, personas):
    """Calcolo indipendente dell'importo minimo (stesse regole lette nella tabella, scritte di nuovo qui)."""
    def r2(x):
        return math.floor(x * 100 + 0.5 + 1e-9) / 100
    def intero_js(x, predefinito):  # parseInt del browser: cifre iniziali, altrimenti il valore predefinito
        if isinstance(x, (int, float)):
            return int(x)
        m = re.match(r"\s*([-+]?\d+)", str(x))
        return int(m.group(1)) if m else predefinito
    d = min(90, max(1, intero_js(dias, 15)))
    p = min(10, max(1, intero_js(personas, 1)))
    t = v["t"]
    if t in ("dia", "dia_hasta"):
        x = v["a"] * d if (t == "dia" or d <= v["n"]) else None
    elif t == "dia_min":
        x = max(v["a"] * d, v["m"])
    elif t == "dia_min_desde":
        x = max(v["a"] * d, v["m"]) if d > v["n"] else v["a"] * d
    elif t == "entrada_dia":
        x = v["e"] + v["a"] * d
    elif t == "fijo_hasta":
        x = v["f"] if d <= v["n"] else v["a"] * d
    elif t == "fijo_hasta_solo":
        x = v["f"] if d <= v["n"] else None
    else:
        x = None
    if x is None or (v.get("solo1") and p > 1):
        return None
    return r2(x * p)


def controlla_ee(online=True):
    """27. Pagine /es/ e /pt/: impronta di dati/entrar_europa.json; pagine attese (11 + 11) in sitemap, lang, canonical, titoli ≤ 70, FAQPage,
    "la policía de fronteras decide" / "a polícia de fronteiras decide", prima frase con fonte e data; hreflang es/pt reciproci (e autoreferenziali) e
    selettore di lingua con gli stessi indirizzi; importi della tabella dell'hub = dati/schengen_residenti.json (formattazione indipendente) ed esempi a
    7/15/30 giorni = calcolo indipendente; dati del calcolatore (data-k) = importi del JSON; motore JS (preso dalla pagina) = calcolo Python su casi
    fissi e casuali; ogni citazione <q> = frammento ufficiale del JSON; tabella dei visti = allegati del Reg. 2018/1806; ETIAS senza date inventate;
    SafetyWing solo nelle due pagine sull'assicurazione, con "no puede garantizar"/"não pode garantir", FAQ, riga di trasparenza; link da home e How it works.
    Online: 10 frammenti a caso riletti sulle fonti (non le pagine ETIAS, lette con il browser)."""
    import hashlib
    errori = []
    E = json.loads((SITO.parent / "dati" / "entrar_europa.json").read_text(encoding="utf-8"))
    S = json.loads((SITO.parent / "dati" / "schengen_residenti.json").read_text(encoding="utf-8"))
    C = json.loads((SITO.parent / "dati" / "cambi.json").read_text(encoding="utf-8"))
    cont = {k: E[k] for k in ("fonti", "letture", "assenti", "paesi")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != E["impronta"]:
        errori.append("ES/PT: impronta di dati/entrar_europa.json diversa dal contenuto")
    RIF = S["riferimento"]
    # 13/12/2026 — SMI 2027: dal giorno del cambio (per data di generazione) le due cifre della Spagna nelle pagine es/pt sono il 10% e il
    # 90% dello SMI in vigore (Orden PRE/1282/2007), ricalcolate qui da dati/programmi.json; fino al giorno prima sono quelle della tabella.
    _smi_dati = json.loads((SITO.parent / "dati" / "programmi.json").read_text(encoding="utf-8"))["indici"]["es_smi"]
    _poi = _smi_dati.get("prossimo")
    _smi_cambiato = bool(_poi) and G.GIORNO_INDICI.isoformat() >= _poi["dal"]
    sp_tabella = [RIF["Spain"]["importi"][0][0], RIF["Spain"]["importi"][1][0]]
    smi_ee = _poi["valore"] if _smi_cambiato else _smi_dati["valore"]
    if _smi_cambiato:
        RIF["Spain"]["importi"][0][0], RIF["Spain"]["importi"][1][0] = round(smi_ee * 0.10 + 1e-9, 2), round(smi_ee * 0.90 + 1e-9, 2)
    frammenti = {html.escape(L["frammento"], quote=False) for L in E["letture"].values()}
    sitemap = sitemap_completa()
    pagine = {}
    for l, slugs in PAGINE_EE.items():
        cart = SITO / l
        # dal 4/11/2026 le cartelle es/visados/ e pt/vistos/ (visti di lunga durata per nazionalità) hanno il loro controllo (28)
        trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")
                   if f.relative_to(cart).parts[0] not in ("visados", "vistos")}
        slugs = [s for s in slugs if not tolta(f"{l}/{s + '/' if s else ''}")]   # 29/12/2026: unite a /es/ e /pt/ (controllo 44)
        if trovate != set(slugs):
            errori.append(f"ES/PT {l}: pagine diverse da quelle attese (in più {sorted(trovate - set(slugs))}, mancanti {sorted(set(slugs) - trovate)})")
        for i, sl in enumerate(slugs):
            perc = f"{l}/{sl + '/' if sl else ''}"
            f = SITO / perc / "index.html"
            if not f.exists():
                continue
            t = f.read_text(encoding="utf-8")
            pagine[(l, i)] = (perc, t)
            main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
            testo = html.unescape(re.sub(r"<[^>]+>", " ", main))
            if f"<loc>{G.URL_SITO}/{perc}</loc>" not in sitemap and perc not in SFOLTITE_V:
                errori.append(f"ES/PT: {perc} non in sitemap")
            if f'<html lang="{l}">' not in t:
                errori.append(f"ES/PT: {perc} senza lang=\"{l}\"")
            if f'<link rel="canonical" href="{G.URL_SITO}/{perc}">' not in t and perc not in SFOLTITE_V:
                errori.append(f"ES/PT: canonical sbagliato in {perc}")
            tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
            if len(tit) > 70:
                errori.append(f"ES/PT: titolo oltre 70 caratteri in {perc} ({len(tit)})")
            if "FAQPage" in t or (sl and "BreadcrumbList" not in t):   # 29/12/2026: niente FAQPage
                errori.append(f"ES/PT: FAQPage presente o BreadcrumbList mancante in {perc}")
            decide = "la policía de fronteras decide" if l == "es" else "a polícia de fronteiras decide"
            if decide not in testo:
                errori.append(f"ES/PT: manca «{decide}» in {perc}")
            lead = re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1)
            lead_t = html.unescape(re.sub(r"<[^>]+>", "", lead))
            if (not re.search(r"\b\d{1,2} de (" + "|".join(MESI_V[l]) + r") de 20\d\d\b", lead_t) or 'href="http' not in lead
                    or not re.search(r"Comisión Europea|Comissão Europeia|Código|Orden PRE|ETIAS", lead_t)):
                errori.append(f"ES/PT: prima frase di {perc} senza fonte, link o data")
            ammessi = {_soldi_v(x, val, l) for St in RIF.values() for x, val, _ in St["importi"]}
            for St in RIF.values():
                for x, val, _ in St["importi"]:
                    ammessi |= {_soldi_v(round(x * d_, 2), val, l) for d_ in range(1, 91)} | {_soldi_v(round(x * d_ / C["tassi"][val], 2), "EUR", l) for d_ in range(1, 91) if val != "EUR"}
            ammessi |= {_soldi_v(round(RIF["Portugal"]["importi"][0][0] + RIF["Portugal"]["importi"][1][0] * d_, 2), "EUR", l) for d_ in range(1, 91)}
            ammessi |= {_soldi_v(E["letture"]["es_seguro_30000"]["valore"], "EUR", l)}
            if _smi_cambiato:  # la prima frase della Spagna cita lo SMI in vigore e le due cifre che la tabella indica ancora
                ammessi |= {_soldi_v(smi_ee, "EUR", l)} | {_soldi_v(x, "EUR", l) for x in sp_tabella}
            for cifra in re.findall(r"(?:€\u00a0[\d.,]*\d|[\d.,]*\d\u00a0(?:€|CHF|CZK|DKK|NOK|PLN|SEK|ISK))", lead_t):
                if cifra not in ammessi:
                    errori.append(f"ES/PT: cifra della prima frase di {perc} non nei dati né ricalcolabile: {cifra}")
            for q in re.findall(r"<q>(.*?)</q>", main, re.S):
                if q not in frammenti:
                    errori.append(f"ES/PT: citazione non uguale al frammento ufficiale in {perc}: {q[:70]}")
            if re.search(r'rel="[^"]*sponsored', main) and "seguro" not in sl:
                errori.append(f"ES/PT: link sponsorizzato fuori dalle pagine sull'assicurazione ({perc})")
            for x in ("Some links are affiliate links", "Algunos enlaces" if l == "es" else "Alguns links"):
                if re.search(r'rel="[^"]*sponsored', main) and x not in testo:
                    errori.append(f"ES/PT: riga di trasparenza «{x}» mancante in {perc}")
            # parole vietate in spagnolo (controllo 5): "llama" è anche una parola spagnola; nessuna nelle pagine
    # hreflang reciproci e selettore di lingua
    LINGUE_NOMI_EE = {"es": "Español", "pt": "Português"}
    for (l, i), (perc, t) in pagine.items():
        alt = dict(re.findall(r'<link rel="alternate" hreflang="(es|pt)" href="([^"]+)">', t))
        altro = "pt" if l == "es" else "es"
        if perc in SOTTILI_V or (pagine.get((altro, i)) and pagine[(altro, i)][0] in SOTTILI_V):
            continue   # 15/12/2026: coppia con una pagina sottile fuori indice: nessun hreflang tra le due (controllo 48)
        if not pagine.get((altro, i)):   # 29/12/2026: l'altra pagina della coppia è unita all'indice: nessun hreflang
            sel = re.search(r'<nav class="lingue".*?</nav>', t, re.S)
            if alt or not sel or f'lang="{altro}"' in sel.group(0) or LINGUE_NOMI_EE[altro] in sel.group(0):
                errori.append(f"ES/PT: hreflang o selettore verso la pagina gemella tolta in {perc}: {alt}")
            continue
        if alt.get(l) != f"{G.URL_SITO}/{perc}":
            errori.append(f"ES/PT: hreflang {l} non autoreferenziale in {perc}")
        cop = pagine.get((altro, i))
        if not cop or alt.get(altro) != f"{G.URL_SITO}/{cop[0]}":
            errori.append(f"ES/PT: hreflang {altro} sbagliato in {perc}")
        elif dict(re.findall(r'<link rel="alternate" hreflang="(es|pt)" href="([^"]+)">', cop[1])).get(l) != f"{G.URL_SITO}/{perc}":
            errori.append(f"ES/PT: hreflang non reciproco tra {perc} e {cop[0]}")
        sel = re.search(r'<nav class="lingue".*?</nav>', t, re.S)
        rel = "../" * perc.count("/")
        if not sel or (cop and f'href="{rel}{cop[0]}" lang="{altro}"' not in sel.group(0)) or f'href="{rel}" lang="en"' not in sel.group(0):
            errori.append(f"ES/PT: selettore di lingua mancante o diverso dagli hreflang in {perc}")
    # tabella dell'hub e dati del calcolatore
    n_js = 0
    for l in ("es", "pt"):
        if (l, 0) not in pagine:
            continue
        t = pagine[(l, 0)][1]
        tab = re.search(r'<table class="pila" id="t-ee">.*?</table>', t, re.S)
        corpo_t = re.search(r"<tbody>(.*?)</tbody>", tab.group(0), re.S).group(1) if tab else ""
        righe = re.findall(r"<tr><th[^>]*>(.*?)</th><td[^>]*>(.*?)</td>(.*?)</tr>", corpo_t, re.S)
        if len(righe) != len(RIF):
            errori.append(f"ES/PT {l}: {len(righe)} righe nella tabella dell'hub, {len(RIF)} Stati nel JSON")
        kraw = re.search(r"data-ee data-k='(.*?)'", t)
        K = json.loads(html.unescape(kraw.group(1))) if kraw else {"stati": {}}
        if set(K["stati"]) != set(RIF):
            errori.append(f"ES/PT {l}: Stati del calcolatore diversi dalla tabella della Commissione")
        nomi = {s: K["stati"][s]["nome"] for s in K["stati"]}
        per_nome = {v: s for s, v in nomi.items()}
        for th, td, resto in righe:
            nome = html.unescape(re.sub(r"<[^>]+>", "", th)).strip()
            s = per_nome.get(nome)
            if not s:
                errori.append(f"ES/PT {l}: Stato sconosciuto nella tabella: {nome}")
                continue
            celle = html.unescape(td)
            for x, val, _ in RIF[s]["importi"]:
                if _soldi_v(x, val, l) not in celle:
                    errori.append(f"ES/PT {l}: importo {x} {val} di {s} mancante nella tabella dell'hub")
            if html.escape(G.rif_testo_sr(s)) not in td:
                errori.append(f"ES/PT {l}: testo originale della tabella mancante per {s}")
            celle_g = re.findall(r'<td[^>]*\bdata-g="(\d+)"[^>]*>(.*?)</td>', resto)
            if len(celle_g) != 3:
                errori.append(f"ES/PT {l}: esempi a 7/15/30 giorni mancanti per {s}")
            for g, cel in celle_g:
                v = K["stati"][s]["var"][0] if K["stati"][s]["var"] else None
                x = py_ee(v, int(g), 1) if v else None
                atteso = "—" if x is None else _soldi_v(x, v["val"], l)
                if atteso not in html.unescape(cel):
                    errori.append(f"ES/PT {l}: esempio {g} giorni di {s} diverso dal calcolo ({html.unescape(cel)} invece di {atteso})")
        # numeri del calcolatore = importi del JSON (stessa valuta)
        for s, St in K["stati"].items():
            imp = {(x, v) for x, v, _ in RIF[s]["importi"]}
            for v in St["var"]:
                for c in ("a", "m", "e", "f"):
                    if c in v and (v[c], v["val"]) not in imp:
                        errori.append(f"ES/PT {l}: valore {c}={v[c]} {v['val']} del calcolatore non negli importi di {s}")
            if not St["var"] and RIF[s]["importi"]:
                errori.append(f"ES/PT {l}: {s} senza cifra nel calcolatore ma con importi nella tabella")
        if any(abs(K["tassi"][v] - C["tassi"][v]) > 1e-12 for v in K["tassi"]):
            errori.append(f"ES/PT {l}: cambi del calcolatore diversi da dati/cambi.json")
        # motore JS = Python
        js = next((x for x in re.findall(r"<script>(.*?)</script>", t, re.S) if "window.CALC_EE=C" in x), None)
        if not js:
            errori.append(f"ES/PT {l}: motore JS del calcolatore mancante")
            continue
        rng = random.Random(27 + (l == "pt"))
        casi = []
        for s in sorted(K["stati"]):
            for i, v in enumerate(K["stati"][s]["var"]):
                for d in (1, 4, 5, 6, 9, 10, 29, 30, 31, 90, 0, -3, 200, "", "x", "7.9"):
                    casi.append([s, i, d, rng.choice([1, 2, 3, 0, 11])])
        stati_v = [(s, i) for s in sorted(K["stati"]) for i in range(len(K["stati"][s]["var"]))]
        for _ in range(600):
            s, i = rng.choice(stati_v)
            casi.append([s, i, rng.randint(-5, 120), rng.randint(-2, 14)])
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js + "\nvar K=" + json.dumps(K) + ";var CASI=" + json.dumps(casi) +
                ";console.log(JSON.stringify(CASI.map(function(c){var v=K.stati[c[0]].var[c[1]];var x=window.CALC_EE.calc(v,c[2],c[3]);"
                "if(x===null)return null;var e=window.CALC_EE.eur(x,v.val,K);return [x,e,K.valute.map(function(a){return window.CALC_EE.conv(e,a,K);})];})));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errori.append(f"ES/PT {l}: JS del calcolatore non eseguibile: {r.stderr[-300:]}")
            continue

        def r2(x):
            return math.floor(x * 100 + 0.5 + 1e-9) / 100
        diff = []
        for c, j in zip(casi, json.loads(r.stdout)):
            v = K["stati"][c[0]]["var"][c[1]]
            x = py_ee(v, c[2], c[3])
            if x is None:
                py = None
            else:
                e = x if v["val"] == "EUR" else r2(x / C["tassi"][v["val"]])
                py = [x, e, [e if a == "EUR" else r2(e * C["tassi"][a]) for a in K["valute"]]]
            if py != j:
                diff.append((c, j, py))
        n_js += len(casi)
        errori += [f"ES/PT {l}: calcolatore {c}: JS {j} ≠ Python {py}" for c, j, py in diff[:5]]
    # Spagna: 10% e 90% dello SMI 2026 = cifre della tabella
    smi = _smi_dati["valore"]   # valore del file (quello a cui si riferisce la tabella della Commissione)
    if round(smi * 0.10, 2) != sp_tabella[0] or round(smi * 0.90, 2) != sp_tabella[1]:
        errori.append("ES/PT: Spagna, 10%/90% dello SMI diversi dalla tabella della Commissione")
    # riga datata sullo SMI successivo (o appena entrato in vigore) nell'hub e nella pagina della Spagna, con le cifre ricalcolate qui
    if _poi:
        for l in ("es", "pt"):
            for p_ in ("", G.SLUG_EE[l]["Spain"]):
                t_ = leggi(f"{l}/{p_}index.html")
                m_ = re.search(rf'<p class="small" id="smi-{_poi["anno"]}">(.*?)</p>', t_, re.S)
                attese = [_soldi_v(_poi["valore"], "EUR", l), _soldi_v(round(_poi["valore"] * 0.10 + 1e-9, 2), "EUR", l),
                          _soldi_v(round(_poi["valore"] * 0.90 + 1e-9, 2), "EUR", l)] + [_soldi_v(x, "EUR", l) for x in sp_tabella]
                if not m_ or any(html.escape(x, quote=False) not in m_.group(1) and x not in html.unescape(m_.group(1)) for x in attese) \
                        or _poi["fonti"][0]["url"] not in html.unescape(m_.group(1)) or _poi["decreto_es"] not in m_.group(1):
                    errori.append(f"ES/PT {l}: riga datata sullo SMI {_poi['anno']} assente o con cifre diverse dal ricalcolo in {l}/{p_}")
                elif (("serán" in m_.group(1) or "serão" in m_.group(1)) == _smi_cambiato):
                    errori.append(f"ES/PT {l}: riga sullo SMI {_poi['anno']} con il tempo sbagliato per la data in {l}/{p_}")
        if "todavía no está publicado" in leggi(f"es/{G.SLUG_EE['es']['Spain']}index.html") or "ainda não foi publicado" in leggi(f"pt/{G.SLUG_EE['pt']['Spain']}index.html"):
            errori.append("ES/PT: la pagina della Spagna dice ancora che il nuovo salario minimo non è pubblicato")
    # tabella dei visti = allegati
    for l, i in (("es", 1), ("pt", 1)):
        if (l, i) not in pagine:
            continue
        t = pagine[(l, i)][1]
        for P in E["paesi"]:
            m = re.search(rf'<th[^>]*\bid="{P["id"]}"[^>]*>([^<]*)</th><td[^>]*\bclass="(si-v|no-v)"[^>]*>\s*(Sí|No|Sim|Não)\b', t)
            atteso = ("Sí" if l == "es" else "Sim") if P["allegato"] == 1 else ("No" if l == "es" else "Não")
            if not m or html.unescape(m.group(1)) != G.nome_paese_ee(P, l) or m.group(3) != atteso:
                errori.append(f"ES/PT {l}: riga del visto di {P[l]} diversa dall'allegato {P['allegato']}")
    # ETIAS: frase ufficiale e nessuna data di avvio
    for l, i, k in (("es", 4, "etias_es_estado"), ("pt", 4, "etias_pt_estado")):
        if (l, i) not in pagine:
            continue
        t = pagine[(l, i)][1]
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        testo = html.unescape(re.sub(r"<[^>]+>", " ", main))
        if html.escape(E["letture"][k]["frammento"], quote=False) not in main:
            errori.append(f"ES/PT {l}: frase ufficiale sullo stato dell'ETIAS mancante")
        ammessi = [G.data_ee(E["fonti"][f"etias_{l}"]["letto_il"], l), G.data_ee(E["fonti"][f"vis_{l}"]["letto_il"], l), "2018/1806", "30/12/2025",
                   f"{MESI_V[l][int(E['fonti'][f'etias_{l}']['letto_il'][5:7]) - 1]} de {E['fonti'][f'etias_{l}']['letto_il'][:4]}"]
        resto = testo
        for a in ammessi:
            resto = resto.replace(a, " ")
        if re.search(r"\b20[2-3]\d\b", resto):
            errori.append(f"ES/PT {l}: anno nella pagina ETIAS fuori dalle date di lettura (data di avvio inventata?): {re.findall(r'.{30}20[2-3]\d.{10}', resto)[:2]}")
    # SafetyWing solo nelle pagine sull'assicurazione
    for l, i in (("es", 3), ("pt", 3)):
        if (l, i) not in pagine or not G.URL_SW_EE:
            continue
        t = pagine[(l, i)][1]
        box = re.search(r'<section class="card aff-r".*?</section>', t, re.S)
        b = box.group(0) if box else ""
        for x in ("no puede garantizar" if l == "es" else "não pode garantir", G.URL_SW_FAQ, G.MON.RIGA_EN, 'rel="sponsored noopener"',
                  G.data_ee(G.DATA_SW_FAQ, l)):
            if x not in b:
                errori.append(f"ES/PT {l}: riquadro SafetyWing senza «{x}»")
        if b and t.index(b) < t.index("Código de"):
            errori.append(f"ES/PT {l}: riquadro SafetyWing prima delle regole ufficiali")
    # collegamenti dal resto del sito (home e How it works; il piè di pagina comune NON cambia)
    for f_, pre in (("index.html", ""), ("how-it-works/index.html", "../")):
        for l in ("es", "pt"):
            if f'href="{pre}{l}/"' not in leggi(f_):
                errori.append(f"ES/PT: manca il link a /{l}/ in {f_}")
    if 'href="../es/"' in G.piede_en("../") or "/es/" in G.piede_en(""):
        errori.append("ES/PT: il piè di pagina comune non deve cambiare (esperimento A/B)")
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import entrar_europa as RE_
        rng = random.Random(20261031)
        chiavi = rng.sample(sorted(k for k, L in E["letture"].items() if E["fonti"][L["fonte"]]["formato"] != "browser"), 10)
        testi = {}
        for k in chiavi:
            fo = E["letture"][k]["fonte"]
            if fo not in testi:
                F = E["fonti"][fo]
                st, b, _ = RE_.scarica(F["url"], "application/xhtml+xml" if "celex" in F else None, RE_.LINGUE_UE[F["lingua"]][0] if "celex" in F else None)
                testi[fo] = RE_.testo_di(b, F["formato"]) if st == 200 else ""
            ok = RE_.norm(E["letture"][k]["frammento"]) in testi[fo]
            riletti.append(f"{fo} {k}: {'presente' if ok else 'ASSENTE'}")
            if not ok:
                errori.append(f"ES/PT: frammento {k} non più in {fo}")
    return errori, len(pagine), n_js, riletti


# ---------------------------------------------------------------- 28. Visti di lunga durata per nazionalità, es/pt (4/11/2026)
def _fmt_vl(x, val, l, dec):
    """Formattazione indipendente: migliaia '.', decimali ',', interi senza ',00'; EUR '2.400 €' (es) / '€ 2.400' (pt), BRL 'R$ x', altre 'x COD'."""
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(repr(float(x))).quantize(Decimal("1") if dec == 0 else Decimal("0.01"), rounding=ROUND_HALF_UP)
    intero, _, dc = f"{d:f}".partition(".")
    gruppi = []
    while len(intero) > 3:
        gruppi.insert(0, intero[-3:])
        intero = intero[:-3]
    t = ".".join([intero] + gruppi) + ("," + dc if dc and dc != "00" else "")
    if val == "EUR":
        return f"{t} €" if l == "es" else f"€ {t}"
    if val == "BRL":
        return f"R$ {t}"
    return f"{t} {val}"


def _numeri_fr(fr):
    """Numeri scritti in un frammento ufficiale, letti in tutti i formati usati dalle fonti (152.000 / 352,10 / 1,902 / $47,400 / 1.902,00)."""
    out = set()
    for t in re.findall(r"\d[\d.,]*\d|\d", fr):
        cand = {t.replace(".", "").replace(",", "."), t.replace(",", ""), t.replace(".", "").replace(",", "")} | set(t.split(","))   # celle CSV (Bogotá)
        for c in cand:
            try:
                out.add(round(float(c), 4))
            except ValueError:
                pass
    return out


def controlla_vl(online=True):
    errori = []
    import hashlib
    V = json.loads((SITO.parent / "dati" / "visados.json").read_text(encoding="utf-8"))
    F, L, C = V["fonti"], V["letture"], V["cambi"]
    cont = {k: V[k] for k in ("fonti", "letture", "valute", "cambi")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != V["impronta"]:
        errori.append("VL: impronta di dati/visados.json diversa dal contenuto")
    for k, f in F.items():
        if f.get("http") != 200:
            errori.append(f"VL: fonte {k} non letta")
        if f["formato"] == "immagine" and f["sha256"] != f.get("sha256_atteso"):
            errori.append(f"VL: il PDF-immagine {k} è cambiato rispetto alla lettura a vista")
    # ogni tassa o valore numerico delle letture è scritto nel frammento ufficiale
    for k, x in L.items():
        vals = x.get("valore")
        if isinstance(vals, bool) or vals is None:
            continue
        vals = vals if isinstance(vals, list) else [vals]
        nums = _numeri_fr(x["frammento"])
        for v in vals:
            if v == 0 and "Gratuit" in x["frammento"]:
                continue
            ok = round(float(v), 4) in nums or (v <= 10 and round(v * 100, 4) in nums)   # percentuali (4.0 = 400 %, 0.75 = 75 %)
            if not ok and k == "pt_d8_4" and "quatro" in x["frammento"]:
                ok = v == 4
            if not ok and k in ("nl_un_ano",) and "un año" in x["frammento"]:
                ok = v == 1
            if not ok and k == "pt_escala":
                ok = round(v * 100, 4) in nums
            if not ok:
                errori.append(f"VL: valore {v} di {k} non scritto nel frammento ufficiale")
    # indici
    # 13/12/2026: SMI in vigore alla data di generazione, letto qui da dati/programmi.json (valore successivo dal giorno 'dal')
    _ind_vl = json.loads((SITO.parent / "dati" / "programmi.json").read_text(encoding="utf-8"))["indici"]
    _poi_vl = _ind_vl["es_smi"].get("prossimo")
    _smi_vl = _poi_vl["valore"] if _poi_vl and G.GIORNO_INDICI.isoformat() >= _poi_vl["dal"] else _ind_vl["es_smi"]["valore"]
    iprem, smi, rmmg = _ind_vl["es_iprem"]["valore"], _smi_vl, _ind_vl["pt_rmmg"]["valore"]
    if L["nl_ba_2400"]["valore"] != [4 * iprem, 48 * iprem, iprem] or L["pt_rmmg"]["valore"] != rmmg:
        errori.append("VL: IPREM o RMMG di programmi.json diversi dalle fonti della sezione")
    # cambi ricalcolati
    tassi = {"MXN": C["bce"]["MXN"], "BRL": C["bce"]["BRL"]}
    for v, x in C["per_usd"].items():
        tassi[v] = round(C["bce"]["USD"] * x, 4)
    for v, x in tassi.items():
        if abs(C["tassi"][v] - x) > 1e-9:
            errori.append(f"VL: cambio {v} diverso dal ricalcolo")
    domanda = {s_ for v in V["domanda"]["query"].values() for s_ in (v or [])}
    sitemap = sitemap_completa()
    attese = {"es/visados/": "es", "pt/vistos/": "pt"}
    for v, n, l, p in G.pagine_vl():
        attese[p] = l
    for l, cart in (("es", "visados"), ("pt", "vistos")):
        trovate = {f"{l}/{f.parent.relative_to(SITO / l).as_posix()}/" for f in (SITO / l / cart).rglob("index.html")}
        previste = {p for p, ll in attese.items() if ll == l and not tolta(p)}
        if trovate != previste:
            errori.append(f"VL {l}: pagine diverse da quelle attese (in più {sorted(trovate - previste)}, mancanti {sorted(previste - trovate)})")
    if len(attese) < 40:
        errori.append(f"VL: solo {len(attese)} pagine")
    url_ok = {f["url"] for f in F.values()} | {x["url"] for x in C["fonti"].values()} | {G.F_CIRC_VL["url"]}
    # 13/12/2026: riga datata sullo SMI successivo (decreto nel BOE, da dati/programmi.json → indici.es_smi.prossimo)
    _smi_poi = json.loads((SITO.parent / "dati" / "programmi.json").read_text(encoding="utf-8"))["indici"]["es_smi"].get("prossimo")
    if _smi_poi:
        url_ok |= {f_["url"] for f_ in _smi_poi["fonti"]}
    frammenti = {html.escape(x["frammento"], quote=q) for x in L.values() for q in (False, True)} | {
        html.escape(G.SI["letture"]["mezzi"]["frammento"], quote=q) for q in (False, True)}
    # le FAQ registrate da genera.py: si rigenerano in memoria senza scrivere file (pagina() sostituita per un momento)
    orig = G.pagina
    G.pagina = lambda *a, **k: None
    try:
        G.genera_vl()
    finally:
        G.pagina = orig
    alt_di = {}
    pagine = {}
    for p, l in attese.items():
        f = SITO / p / "index.html"
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        pagine[p] = t
        if f"<loc>{G.URL_SITO}/{p}</loc>" not in sitemap and p not in SFOLTITE_V:
            errori.append(f"VL: {p} non in sitemap")
        if f'<html lang="{l}">' not in t:
            errori.append(f"VL: {p} senza lang={l}")
        if f'<link rel="canonical" href="{G.URL_SITO}/{p}">' not in t and p not in SFOLTITE_V:
            errori.append(f"VL: {p} canonical errato")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t, re.S).group(1))
        if len(tit) > 70:
            errori.append(f"VL: titolo oltre 70 caratteri ({len(tit)}) in {p}")
        for x in ('"@type": "BreadcrumbList"', "el consulado decide" if l == "es" else "o consulado decide"):
            if x not in t:
                errori.append(f"VL: {p} senza {x}")
        if re.search(r'rel="[^"]*sponsored', t.split('<main id="main">')[1].split("</main>")[0]):
            errori.append(f"VL: link sponsorizzato in {p} (nessun affiliato in questa sezione)")
        alt_di[p] = dict(re.findall(r'<link rel="alternate" hreflang="(\w+)" href="' + re.escape(G.URL_SITO) + r'/([^"]*)">', t))
        main = t.split('<main id="main">')[1].split("</main>")[0]
        for q in re.findall(r"<q(?: [^>]*)?>(.*?)</q>", main, re.S):
            if q not in frammenti:
                errori.append(f"VL: citazione non uguale al frammento ufficiale in {p}: {q[:60]!r}")
        for u in re.findall(r'href="(https?://[^"]+)"', main):
            if html.unescape(u) not in url_ok and not u.startswith(G.URL_SITO):
                errori.append(f"VL: link esterno non tra le fonti in {p}: {u[:80]}")
        # FAQ da ricerche vere
        for r_, q_, _a in G.FAQ_VL.get(p, []):
            if r_ not in domanda:
                errori.append(f"VL: FAQ senza ricerca vera in {p}: {r_!r}")
            if (f"<h3>{html.escape(q_)}</h3>" in main) != G.faq_ammessa(p):   # 29/12/2026: FAQ visibili solo negli indici
                errori.append(f"VL: FAQ {'non in pagina' if G.faq_ammessa(p) else 'in una pagina sotto l indice'} {p}: {q_!r}")
        if not G.FAQ_VL.get(p):
            errori.append(f"VL: {p} senza FAQ registrate")
    # hreflang: indici reciproci, dettaglio autoreferenziale, ogni alternato rimanda indietro
    for p, alts in alt_di.items():
        if p in SOTTILI_V or (p in ("es/visados/", "pt/vistos/") and {"es/visados/", "pt/vistos/"} & SOTTILI_V):
            continue   # 15/12/2026: le pagine sottili fuori indice non hanno hreflang (controllo 48)
        if p in ("es/visados/", "pt/vistos/"):
            if alts != {"es": "es/visados/", "pt": "pt/vistos/"}:
                errori.append(f"VL: hreflang dell'indice {p} non reciproci: {alts}")
        elif alts != {attese[p]: p}:
            errori.append(f"VL: hreflang di {p} non autoreferenziale: {alts}")
        for h, q in alts.items():
            if q not in alt_di or alt_di[q].get(attese[p]) != p:
                errori.append(f"VL: hreflang {p} -> {q} senza ritorno")
    # importi ricalcolati: ogni importo della prima frase deve essere tra quelli attesi per la pagina
    rx = re.compile(r"(?:€ |R\$ )\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d{1,3}(?:\.\d{3})*(?:,\d+)? (?:€|COP|MXN|ARS|CLP|PEN)")
    def conv(x, val):
        return x * tassi[val]
    for v, n, l, p in G.pagine_vl():
        t = pagine.get(p)
        if not t:
            continue
        val = G.NAZ_VL[n]["val"] if n else None
        lead = re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)
        att = set()
        def add(x, dec_eur=2):
            att.add(_fmt_vl(x, "EUR", l, dec_eur))
            if val:
                att.add(_fmt_vl(conv(x, val), val, l, 0))
        if v == "es_nl":
            m = L["nl_400"]["valore"] * iprem
            add(m); add(12 * m)
        elif v == "es_nd":
            add(L["nd_200"]["valore"] * smi)
        elif v == "es_est":
            add(L["est_100"]["valore"] * iprem)
        elif v == "pt_d7":
            add(rmmg)
        elif v == "pt_d8":
            add(L["pt_d8_4"]["valore"] * rmmg); att.add(_fmt_vl(rmmg, "EUR", l, 2))
        elif v == "pt_est":
            add(12 * rmmg)
        elif v == "pt_cplp":
            pass
        elif v == "it_est":
            add(G.SI["letture"]["mezzi"]["valore"])
        if v.startswith("pt_"):
            att.add(_fmt_vl(L["pt_110"]["valore"], "EUR", l, 2))
            att.add(_fmt_vl(rmmg, "EUR", l, 2))
        if v.startswith("es_"):
            T = G.TASAS_ES_VL[n]
            x = L[T["v"]]
            if x["valore"]:
                att.add(_fmt_vl(x["valore"], x["valuta"], l, 0 if x["valuta"] in ("ARS", "CLP", "COP") else 2))
            if F[T["f"]]["data_listino"] and G.data_ee(F[T["f"]]["data_listino"], l) not in t:
                errori.append(f"VL: data del listino mancante in {p}")
            if not x["valore"] and "gratuit" not in lead:
                errori.append(f"VL: {p}: visto gratuito non detto nella prima frase")
        if v == "it_est":
            if n in G.TASAS_IT_VL:
                x = L[G.TASAS_IT_VL[n][0]]
                att.add(_fmt_vl(x["valore"], x["valuta"], l, 0 if x["valuta"] in ("ARS", "CLP", "COP") else 2))
            else:
                att.add(_fmt_vl(50, "EUR", l, 2))
        trovati = set(rx.findall(html.unescape(re.sub(r"<[^>]+>", "", lead))))
        if not trovati and v != "pt_proc":
            errori.append(f"VL: nessun importo nella prima frase di {p}")
        for x in trovati - att:
            errori.append(f"VL: importo non ricalcolabile nella prima frase di {p}: {x!r}")
        if v != "pt_proc" and not re.search(r"(leíd[oa] el|lid[oa] em|listado del|tabela de) \d", html.unescape(lead)):
            errori.append(f"VL: prima frase senza data di lettura o del listino in {p}")
        if v != "pt_proc" and "href=" not in lead and v not in ("es_nl", "es_nd", "es_est", "pt_d7", "pt_d8", "pt_est", "pt_cplp"):
            errori.append(f"VL: prima frase senza link alla fonte in {p}")
        # tabella della famiglia ricalcolata
        tab = re.search(r'<table[^>]*\bid="t-vl-fam"[^>]*>(.*?)</table>', t, re.S)
        if v in ("es_nl", "es_nd", "es_est") and tab:
            p1, a1 = (L["nd_familia"]["valore"] if v == "es_nd" else L["est_familia"]["valore"] if v == "es_est" else (L["nl_100"]["valore"],) * 2)
            base = (L["nd_200"]["valore"] * smi if v == "es_nd" else L["est_100"]["valore"] * iprem if v == "es_est" else L["nl_400"]["valore"] * iprem)
            ind = smi if v == "es_nd" else iprem
            righe = re.findall(r'<tr><th[^>]*scope="row"[^>]*>.*?</tr>', tab.group(1), re.S)
            for i, r_ in enumerate(righe, start=1):
                m = base + (p1 * ind if i >= 2 else 0) + max(0, i - 2) * a1 * ind
                celle = [html.unescape(c) for c in re.findall(r'<td[^>]*class="n"[^>]*>(.*?)</td>', r_)]
                exp = [_fmt_vl(m, "EUR", l, 2), "≈ " + _fmt_vl(conv(m, val), val, l, 0)]
                if v != "es_nd":
                    exp += [_fmt_vl(12 * m, "EUR", l, 2), "≈ " + _fmt_vl(conv(12 * m, val), val, l, 0)]
                if celle != exp:
                    errori.append(f"VL: tabella della famiglia di {p}, riga {i}: {celle} ≠ {exp}")
        if v in ("es_nl", "es_nd", "es_est", "pt_d7") and not tab:
            errori.append(f"VL: tabella della famiglia mancante in {p}")
        if val and v != "pt_proc" and G.data_ee(C["data"], l) not in t:
            errori.append(f"VL: data del cambio mancante in {p}")
    # collegamenti dal resto del sito; il piè di pagina comune (inglese) non cambia
    for f_, pre in (("index.html", ""), ("how-it-works/index.html", "../")):
        for x in ("es/visados/", "pt/vistos/"):
            if f'href="{pre}{x}"' not in leggi(f_):
                errori.append(f"VL: manca il link a /{x} in {f_}")
    for x in ("es/index.html", "pt/index.html"):
        if "visados/" not in leggi(x) and "vistos/" not in leggi(x):
            errori.append(f"VL: manca il link alla sezione nel menu o nel piè di pagina di {x}")
    if "visados" in G.piede_en("") or "vistos" in G.piede_en(""):
        errori.append("VL: il piè di pagina comune non deve cambiare (esperimento A/B)")
    riletti = []
    if online:
        sys.path.insert(0, str(SITO.parent / "raccolta"))
        import visados as RV
        rng = random.Random(20261104)
        chiavi = rng.sample(sorted(k for k, x in L.items() if not x.get("visiva")), 8)
        testi = {}
        for k in chiavi:
            fo = L[k]["fonte"]
            if fo not in testi:
                st, b = RV.scarica(F[fo]["url"])
                if st != 200:
                    testi[fo] = (None, f"HTTP {st}" if st else "nessuna risposta")
                elif pagina_di_blocco(b, F[fo]["formato"]):
                    testi[fo] = (None, "HTTP 200 con una pagina di blocco o anti-robot")
                else:
                    testi[fo] = (RV.testo_di(b, F[fo]["formato"]), None)
            testo_fo, motivo = testi[fo]
            if testo_fo is None:   # blocco o errore della fonte: avviso, non errore (11/11/2026)
                riletti.append(f"{fo} {k}: non riletto ({motivo})")
                avviso(28, f"VL: frammento {k} non riletto: {fo} ({F[fo]['url'][:90]}) risponde {motivo}; il blocco non si aggira, "
                           f"restano i dati dell'ultima lettura buona del {F[fo].get('letto_il', '?')}")
                continue
            ok = RV.norm(L[k]["frammento"]) in testo_fo
            riletti.append(f"{fo} {k}: {'presente' if ok else 'ASSENTE'}")
            if not ok:   # HTTP 200, fonte vera, frammento assente: errore
                errori.append(f"VL: frammento {k} non più in {fo} (HTTP 200; ultima lettura buona del {F[fo].get('letto_il', '?')})")
    return errori, len(pagine), riletti


# ---------------------------------------------------------------- 29. Infermieri formati all'estero e UK Ancestry visa (5/11/2026)
def _n29(x):
    return f"{x:,}"


def _testo29(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _righe29(main, id_tab):
    m = re.search(r'<table[^>]*id="' + id_tab + r'".*?<tbody>(.*?)</tbody>', main, re.S)
    if not m:
        return None
    return [[_testo29(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)] for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S)]


def _hcw29(I, naz, anno):
    x = I["hcw"]["naz"].get(naz, {}).get(anno)
    if not x:
        return None
    m, d = x["M"], x["D"]
    return m[0], d[0], m[0] + d[0], m[1] + d[1]


def _pc29(r, i):
    return "–" if i + r == 0 else f"{r / (i + r) * 100:.1f}%"


def controlla_infermieri():
    import hashlib
    errori = []
    note = []
    I = json.loads((SITO.parent / "dati" / "infermieri.json").read_text(encoding="utf-8"))
    A = json.loads((SITO.parent / "dati" / "ancestry.json").read_text(encoding="utf-8"))
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    for nome, D, chiavi in (("infermieri", I, ("letture", "fonti", "nmc", "irlanda", "codice", "oms", "hcw", "scartati")),
                            ("ancestry", A, ("letture", "fonti", "trimestri", "primo_trimestre_familiari", "controlli_work", "naz"))):
        cont = {k: D[k] for k in chiavi}
        if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
            errori.append(f"29 {nome}: impronta del JSON diversa dal contenuto")
        if any(f.get("http") not in (200, None) for f in D["fonti"].values() if isinstance(f, dict)):
            errori.append(f"29 {nome}: fonte non letta (HTTP diverso da 200)")
    if I["hcw"]["fonte"]["sha256"] != R["fonti"]["uk"]["sha256"] or A["fonti"]["ho"]["sha256"] != R["fonti"]["uk"]["sha256"]:
        errori.append("29: file del Home Office diverso da quello di dati/rifiuti.json")
    L = {k: v["valore"] for k, v in I["letture"].items()}
    LA = {k: v["valore"] for k, v in A["letture"].items()}
    nmc, ie, cod = I["nmc"], I["irlanda"], I["codice"]
    date_ = nmc["date"]
    # 1. ricalcolo indipendente dai file grezzi (NMC e JQ06), se ci sono
    gr = SITO.parent / "raccolta" / "_grezzi" / "infermieri"
    f_nmc = gr / I["fonti"]["nmc_xlsx"]["file"]
    if f_nmc.exists() and hashlib.sha256(f_nmc.read_bytes()).hexdigest() == I["fonti"]["nmc_xlsx"]["sha256"]:
        import openpyxl
        wb = openpyxl.load_workbook(f_nmc, read_only=True, data_only=True)
        for foglio, campo in (("Training Country ALL", "registro"), ("Training Country Joiners", "nuovi")):
            righe = {}
            for r in wb[foglio].iter_rows(values_only=True):   # la prima occorrenza: sotto ci sono le stesse righe in percentuale
                if r[2] and r[2] != "Country of Training" and str(r[2]).strip() not in righe:
                    righe[str(r[2]).strip()] = [int(x or 0) for x in r[3:15]]
            for p in list(G.PAESI_INF) + ["Total"]:
                atteso = righe.get(p)
                v = (nmc["totale"] if campo == "registro" else nmc["totale_nuovi"]) if p == "Total" else nmc["paesi"][p][campo]
                if atteso != v:
                    errori.append(f"29 NMC: {foglio} {p} nel JSON {v} diverso dal file {atteso}")
    else:
        note.append("file NMC grezzo assente: ricalcolo dal file saltato")
    f_ie = gr / "jq06.csv"
    if f_ie.exists() and hashlib.sha256(f_ie.read_bytes()).hexdigest() == I["fonti"]["jq06_csv"]["sha256"]:
        import csv
        import io
        for r in csv.DictReader(io.StringIO(f_ie.read_bytes().decode("cp1252"))):
            c = r["QUALCOU"].strip()
            if r["TRNGTYPE"] == "FOREIGN" and c in ie["paesi"]:
                v = int(r["VALUE"]) if r["VALUE"].strip().isdigit() else None
                if ie["paesi"][c]["v"].get(r["YEAR"]) != v:
                    errori.append(f"29 JQ06: {c} {r['YEAR']} nel JSON {ie['paesi'][c]['v'].get(r['YEAR'])} diverso dal CSV {v}")
            elif r["TRNGTYPE"] == "TOTAL" and int(r["VALUE"]) != ie["totale"][r["YEAR"]]:
                errori.append(f"29 JQ06: totale {r['YEAR']} diverso dal CSV")
    else:
        note.append("CSV JQ06 grezzo assente: ricalcolo dal file saltato")
    # 2. pagine attese, sitemap, titoli, JSON-LD, avvisi, niente affiliazioni
    sez = G.SEZ_INF
    attese = [""] + [G.PAESI_INF[p][0] for p in G.PAG_INF] + ["uk", "ireland", "red-list", "nmc-registration-cost"]
    attese = type(attese)(a for a in attese if not a or not tolta(f"{sez}{a}/"))  # 5/12/2026: le pagine tolte non si generano
    cart = SITO / sez.rstrip("/")
    trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")}
    if trovate != set(attese):
        errori.append(f"29: pagine diverse da quelle attese (in più {sorted(trovate - set(attese))}, mancanti {sorted(set(attese) - trovate)})")
    sel = sorted([(v["registro"][-1], k) for k, v in nmc["paesi"].items() if v["area"] == "Rest of the World" and v["registro"][-1] >= 1000 and k not in ("Unknown", "Australia")], reverse=True)
    if [k for _, k in sel] != G.PAG_INF or len(G.PAG_INF) != 12:
        errori.append(f"29: Paesi con pagina {G.PAG_INF} diversi dal ricalcolo (soglia 1.000, fuori da UK e UE/SEE) {[k for _, k in sel]}")
    sitemap = sitemap_completa()
    pagine = {}
    for s in attese + ["@anc"]:
        percorso = G.PERC_ANC if s == "@anc" else f"{sez}{s + '/' if s else ''}"
        f = SITO / percorso / "index.html"
        if not f.exists():
            errori.append(f"29: manca {percorso}")
            continue
        t = f.read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and percorso not in SFOLTITE_V:
            errori.append(f"29: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70:
            errori.append(f"29: titolo oltre 70 caratteri in {percorso} ({len(titolo)})")
        for x in ("BreadcrumbList", f'<link rel="canonical" href="{G.URL_SITO}/{percorso}">'):
            if x not in t and not ("canonical" in x and percorso in SFOLTITE_V):
                errori.append(f"29: manca {x!r} in {percorso}")
        if "not advice.</strong>" not in main and "Not immigration or legal advice.</strong>" not in main:
            errori.append(f"29: avviso mancante in {percorso}")
        if re.search(r'rel="[^"]*sponsored', main) or "Affiliate" in main:
            errori.append(f"29: link di affiliazione in {percorso} (nessun riquadro previsto)")
        for x in ("C.L.25.2026", "36 countries", "£1,170"):
            if x in main:
                errori.append(f"29: {x!r} in {percorso} (lista provvisoria o totale NMC che non torna)")
        lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        pagine[s] = (t, main, lead, percorso)
    d1 = G.data_lunga(date_[-1])
    agg_ie = G.data_lunga(I["fonti"]["jq06_scheda"]["aggiornata"])
    # 3. pagine Paese: prima frase, tabelle e FAQ ricalcolate
    for p in G.PAG_INF:
        slug, X, agg, iso, naz = G.PAESI_INF[p]
        if slug not in pagine:
            continue
        t, main, lead, perc = pagine[slug]
        v = nmc["paesi"][p]
        ie1 = ie["paesi"][iso]["v"].get(ie["anni"][-1])
        attesi_lead = [f"{_n29(v['registro'][-1])} people on the UK's nursing and midwifery register trained in {X} on {d1}", "NMC register data", f"JQ06, updated {agg_ie}",
                       f"{_n29(v['nuovi'][-1])} nurses, midwives or nursing associates trained in {X} joined"]
        attesi_lead.append(f"{_n29(ie1)} nurses and midwives practising in Ireland at the end of {ie['anni'][-1]}" if ie1 is not None else "under 25")
        for x in attesi_lead:
            if x not in lead:
                errori.append(f"29 {slug}: prima frase senza {x!r}")
        if lead.index("NMC") > 400:
            errori.append(f"29 {slug}: fonte troppo lontana dall'inizio della prima frase")
        # 20/12/2026: una sola tabella con tutta la serie NMC (registro e nuovi iscritti nei 6 mesi), dalla data più recente
        reg = _righe29(main, "t-reg-inf")
        att = [[G.data_lunga(date_[i]), _n29(v["registro"][i]), _n29(v["nuovi"][i])] for i in range(len(date_) - 1, -1, -1)]
        if reg != att:
            errori.append(f"29 {slug}: tabella del registro {reg} diversa dal ricalcolo {att}")
        ir = _righe29(main, "t-ie-inf")
        if ir != [[f"End of {a}", _n29(ie["paesi"][iso]["v"][a]) if ie["paesi"][iso]["v"].get(a) is not None else "under 25",
                   _n29(ie["totale"][a] - ie["irlanda"][a] - ie["sconosciuto"][a])] for a in ie["anni"]]:
            errori.append(f"29 {slug}: tabella dell'Irlanda diversa dal ricalcolo")
        hr = _righe29(main, "t-hcw-inf")
        att_h = []
        for a in sorted({a for x in I["hcw"]["naz"].values() for a in x}):
            h = _hcw29(I, naz, a)
            att_h.append(None if not h else [_n29(h[0]), _n29(h[1]), _n29(h[2]), _n29(h[3]), _pc29(h[3], h[2])])
        if hr is None or [r[1:] if len(r) == 6 else None for r in hr] != att_h:
            errori.append(f"29 {slug}: tabella dei visti Health and Care Worker diversa dal ricalcolo")
        grado = "red" if p in cod["rosso"] else "amber" if p in cod["ambra"] else "green"
        frase = {"red": "is on the red list", "amber": "is on the amber list", "green": "not on the red"}[grado]
        if frase not in _testo29(main):
            errori.append(f"29 {slug}: grado del codice ({grado}) non scritto")
        oms = (cod["nomi_oms"].get(p, p) in I["oms"]["lista_2023"])
        if (f"{X} is on the WHO health workforce support and safeguards list 2023".lower() in _testo29(main).lower()) != oms:
            errori.append(f"29 {slug}: appartenenza alla lista OMS 2023 sbagliata")
        if not re.search(r"<title>Nurses trained in ", t):
            errori.append(f"29 {slug}: il titolo non dice 'Nurses trained in' (i dati sono per Paese di formazione)")
        # 20/12/2026: la frase del codice sul Paese di residenza sta una volta sola nella pagina della lista rossa (controllata sotto);
        # la pagina Paese ci rimanda dalla sezione sulla lista rossa
        sez_rossa = main.split('id="red-list"', 1)[1] if 'id="red-list"' in main else ""
        if 'href="../red-list/"' not in sez_rossa:
            errori.append(f"29 {slug}: la sezione sulla lista rossa non rimanda a red-list/ (dove sta la frase del codice sul Paese di residenza)")
        if "Kenya" == p and oms:
            errori.append("29: il Kenya risulta nella lista OMS 2023")
    # 4. indice, Regno Unito, Irlanda
    if "" in pagine:
        _, main, lead, _ = pagine[""]
        intl, tot = nmc["subtotali"]["International sub-total"][-1], nmc["totale"][-1]
        for x in (f"{_n29(intl)} of the {_n29(tot)} people on the UK's NMC register ({intl / tot * 100:.1f}%) trained outside the UK", "NMC register data", "JQ06",
                  f"{_n29(ie['totale'][ie['anni'][-1]] - ie['irlanda'][ie['anni'][-1]] - ie['sconosciuto'][ie['anni'][-1]])} of {_n29(ie['totale'][ie['anni'][-1]])} practising nurses"):
            if x not in lead:
                errori.append(f"29 indice: prima frase senza {x!r}")
        righe = _righe29(main, "t-inf")
        if not righe or [r[0] for r in righe] != G.PAG_INF:
            errori.append("29 indice: righe della tabella diverse dai Paesi con pagina")
        else:
            for r in righe:
                p = r[0]
                v = nmc["paesi"][p]
                h = _hcw29(I, G.PAESI_INF[p][4], G.HCW_A1)
                ie1 = ie["paesi"][G.PAESI_INF[p][3]]["v"].get(ie["anni"][-1])
                att = [_n29(v["registro"][-1]), _n29(v["registro"][-3]), _n29(v["nuovi"][-1]), _n29(v["nuovi"][-3]), _n29(ie1) if ie1 is not None else "under 25", _n29(h[2])]
                if r[1:7] != att:
                    errori.append(f"29 indice: riga {p} {r[1:7]} diversa dal ricalcolo {att}")
    if "uk" in pagine:
        _, main, lead, _ = pagine["uk"]
        top = sorted(((v["registro"][-1], k) for k, v in nmc["paesi"].items() if v["area"] != "UK" and k != "Unknown"), reverse=True)[:10]
        righe = _righe29(main, "t-top-inf")
        if not righe or [[r[0], r[2], r[3], r[4]] for r in righe] != [[k, _n29(x), _n29(nmc["paesi"][k]["registro"][-3]), _n29(nmc["paesi"][k]["nuovi"][-1])] for x, k in top]:
            errori.append("29 uk: tabella dei 10 Paesi diversa dal ricalcolo")
        serie = _righe29(main, "t-serie-inf")
        if serie != [[f"6 months to {G.data_lunga(date_[i])}", _n29(nmc["subtotali_nuovi"]["International sub-total"][i]), _n29(nmc["totale_nuovi"][i])] for i in range(len(date_) - 4, len(date_))]:
            errori.append("29 uk: serie dei nuovi iscritti (ultimi 4 semestri) diversa dal ricalcolo")
        si = nmc["subtotali_nuovi"]["International sub-total"]
        if f"The highest figure in the NMC series was {_n29(max(si))}" not in _testo29(main) or f"including {_n29(nmc['paesi']['Unknown']['registro'][-1])} with unknown training country" not in lead:
            errori.append("29 uk: picco della serie o nota sugli 'Unknown' mancanti")
    if "ireland" in pagine:
        _, main, lead, _ = pagine["ireland"]
        a1, a0 = ie["anni"][-1], ie["anni"][-2]
        pubb = [c for _, c in sorted(((v["v"][a1], c) for c, v in ie["paesi"].items() if v["v"].get(a1)), reverse=True)]
        sopp = sorted((c for c, v in ie["paesi"].items() if v["v"].get(a1) is None), key=lambda c: ie["paesi"][c]["nome"])
        righe = _righe29(main, "t-ie-paesi")
        cel = lambda x: _n29(x) if x is not None else "under 25"  # noqa: E731
        if not righe or [r[:3] for r in righe] != [[ie["paesi"][c]["nome"], cel(ie["paesi"][c]["v"].get(a1)), cel(ie["paesi"][c]["v"].get(a0))] for c in pubb + sopp]:
            errori.append("29 ireland: tabella dei Paesi diversa dal ricalcolo (valori > 0, poi 'under 25', nessuno zero)")
        if any(r[1] == "0" for r in righe or []):
            errori.append("29 ireland: Paesi con 0 in tabella")
        if "CC BY 4.0" not in main or "creativecommons.org/licenses/by/4.0" not in main:
            errori.append("29 ireland: licenza CC BY 4.0 non citata")
    # 5. lista rossa
    if "red-list" in pagine:
        _, main, lead, _ = pagine["red-list"]
        righe = _righe29(main, "t-rossa")
        att = []
        for p in cod["rosso"] + cod["ambra"]:
            h = _hcw29(I, cod["nomi_ho"].get(p, p), G.HCW_A1)
            att.append([p, "red" if p in cod["rosso"] else "amber", "yes" if cod["nomi_oms"].get(p, p) in I["oms"]["lista_2023"] else "no"] + ([_n29(h[2]), _n29(h[3])] if h else ["–", "–"]))
        if righe != att:
            errori.append("29 red-list: tabella dei Paesi rossi e ambra diversa dal ricalcolo")
        if I["letture"]["codice_residenza"]["frammento"] not in html.unescape(main) or "employers in England" not in lead:
            errori.append("29 red-list: frase sul Paese di residenza o 'employers in England' mancanti")
        if len(cod["rosso"]) != 54 or cod["ambra"] != ["Kenya", "Nepal"] or len(I["oms"]["lista_2023"]) != 55 or "Nepal" not in I["oms"]["lista_2023"]:
            errori.append("29 red-list: liste del codice o dell'OMS cambiate")
        for x in ("not published the final 2026 list", "WHO health workforce support and safeguards list 2023", f"{L['oms_2023_55']} countries",
                  G.data_lunga(I["fonti"]["codice"]["aggiornata"])):
            if x not in lead:
                errori.append(f"29 red-list: prima frase senza {x!r}")
        if I["oms"]["lista_2026"] != "non pubblicata":
            errori.append("29 red-list: la lista OMS 2026 risulta pubblicata: riscrivere la pagina")
    # 6. costi NMC
    if "nmc-registration-cost" in pagine:
        _, main, lead, _ = pagine["nmc-registration-cost"]
        voci = [L["costo_valutazione"], L["costo_cbt"], L["costo_osce"], L["costo_iscrizione"]]
        if sum(voci) != L["costo_totale"]:
            errori.append("29 costi: le voci non sommano al totale")
        righe = _righe29(main, "t-costi-inf")
        if not righe or [r[1] for r in righe] != [f"£{x:,}" for x in voci + [sum(voci)]]:
            errori.append("29 costi: tabella dei costi diversa dalle letture")
        if f"£{L['costo_totale']:,} in fees and tests" not in lead or "NMC" not in lead or "1 October 2026" not in lead:
            errori.append("29 costi: prima frase senza totale, fonte o data")
        C = G.CAMBI["tassi"]
        val = _righe29(main, "t-valute-inf")
        att = []
        for v in ("INR", "PHP", "ZAR", "USD", "EUR"):
            k = (1 if v == "EUR" else C[v]) / C["GBP"]
            att.append([f"≈ {round(x * k):,}" for x in (L["costo_totale"], L["costo_cbt"], L["costo_osce"])])
        if not val or [r[1:] for r in val] != att:
            errori.append("29 costi: conversioni diverse dal ricalcolo con i cambi BCE")
    # 7. UK Ancestry
    if "@anc" in pagine:
        _, main, lead, _ = pagine["@anc"]
        trim = A["trimestri"]
        a1 = str(int(trim[-1][:4]) - 1) if not trim[-1].endswith("Q4") else trim[-1][:4]

        def tot(n, a):
            x = A["naz"].get(n, {}).get(a)
            return [0] * 4 if not x else [x["M"][i] + x["D"][i] for i in range(4)]
        T = [sum(tot(n, a1)[i] for n in A["naz"]) for i in range(4)]
        for x in (f"In {a1} the Home Office issued {_n29(T[0])} UK Ancestry visas and refused {_n29(T[1])} ({_pc29(T[1], T[0])} of decisions)",
                  f"South Africa ({_n29(tot('South Africa', a1)[0])} issued, {_n29(tot('South Africa', a1)[1])} refused)", "published " + A["fonti"]["ho"]["pubblicato"]):
            if x not in lead:
                errori.append(f"29 ancestry: prima frase senza {x!r}")
        righe = _righe29(main, "t-anc")
        naz = sorted([n for n in A["naz"] if sum(tot(n, a1)) > 0], key=lambda n: (-tot(n, a1)[0], n))
        att = [[n, _n29(tot(n, a1)[0]), _n29(tot(n, a1)[1]), _pc29(tot(n, a1)[1], tot(n, a1)[0])] for n in naz]
        if not righe or [[r[0], r[3], r[4], r[6]] for r in righe[:-1]] != att:
            errori.append("29 ancestry: tabella per nazionalità diversa dal ricalcolo")
        anni = _righe29(main, "t-anc-anni")
        anni_att = sorted({a for v in A["naz"].values() for a in v})
        mp = lambda n, a: A["naz"].get(n, {}).get(a, {"M": [0] * 4})["M"]  # noqa: E731
        att_a = [[_n29(sum(mp(n, a)[0] for n in A["naz"])), _n29(sum(mp(n, a)[1] for n in A["naz"])),
                  _n29(sum(A["naz"][n][a]["D"][0] for n in A["naz"] if a in A["naz"][n])) if a >= "2020" else "–"] for a in anni_att]
        if not anni or [[r[1], r[2], r[6]] for r in anni] != att_a:
            errori.append("29 ancestry: tabella anno per anno (principali, familiari dal 2020) diversa dal ricalcolo")
        if A["primo_trimestre_familiari"] != "2020 Q3" or any(sum(x["D"]) for v in A["naz"].values() for a, x in v.items() if a < "2020"):
            errori.append("29 ancestry: familiari prima del 2020 Q3 (le serie lunghe devono usare i soli principali)")
        if "The counts include family members" in lead or "family members, whom the file counts only from 2020 Q3" not in lead:
            errori.append("29 ancestry: prima frase senza la nota sui familiari dal 2020 Q3")
        if main.count("appear in the Home Office file only from 2020 Q3") < 3:
            errori.append("29 ancestry: nota sui familiari mancante sotto le tre tabelle")
        if anni_att[0] != "2005" or len(anni_att) < 20:
            errori.append("29 ancestry: anni disponibili inattesi")
        if f"£{LA['tassa']}" not in main or "grandparents" not in main:
            errori.append("29 ancestry: tassa o regola del nonno mancanti")
    # 8. citazioni = frammenti ufficiali; FAQ da ricerche vere (le FAQ si registrano rigenerando le pagine senza scriverle)
    orig = G.pagina
    G.pagina = lambda *a, **k: None
    try:
        G.genera_inf()
        G.pagina_anc()
    finally:
        G.pagina = orig
    frammenti = [v["frammento"] for v in I["letture"].values()] + [v["frammento"] for v in A["letture"].values()]
    for s, (t, main, lead, perc) in pagine.items():
        for q in re.findall(r"“([^”]+)”", html.unescape(main)):
            q = q.rstrip(".").strip()
            if not any(q in f for f in frammenti):
                errori.append(f"29 {perc}: citazione non presente nei frammenti ufficiali: {q[:80]!r}")
        faq = G.FAQ_ANC if s == "@anc" else G.FAQ_INF.get(perc, [])
        h3 = re.findall(r"<h3>(.*?)</h3>", main.split("Questions people ask", 1)[-1])
        if not G.faq_ammessa(perc):   # 29/12/2026: FAQ visibili solo negli indici e nelle pagine con visite
            sbagliata = "Questions people ask" in main
        else:
            sbagliata = not faq or [html.unescape(x) for x in h3] != [d for _, _, d in faq]
        if sbagliata:
            errori.append(f"29 {perc}: domande della FAQ diverse da quelle legate a ricerche dell'autocompletamento")
        dom = (A if s == "@anc" else I)["domanda"]["query"]
        for k, sug, d in faq:
            if sug not in (dom.get(k) or []):
                errori.append(f"29 {perc}: la domanda {d!r} non viene da una ricerca salvata ({k} -> {sug!r})")
    # 9. collegamenti dal resto del sito; piè di pagina comune invariato
    for f, x in (("index.html", f'href="{sez}"'), ("index.html", f'href="{G.PERC_ANC}"'), ("how-it-works/index.html", f'href="../{sez}"'),
                 ("visa-refusal-rates/uk/index.html", f'href="../../{G.PERC_ANC}"'), ("visa-refusal-rates/uk/index.html", f'href="../../{sez}"')):
        if x not in leggi(f):
            errori.append(f"29: manca il link {x} in {f}")
    if "nurses-abroad" in G.piede_en("") or "ancestry" in G.piede_en(""):
        errori.append("29: il piè di pagina comune è cambiato (vincolo dell'esperimento A/B)")
    return errori, len(pagine), note


def _norm30(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)).replace("\xa0", " ")).strip()


def _testo_html30(b):
    t = b.decode("utf-8", "replace") if isinstance(b, bytes) else b
    return _norm30(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)))


def _hpi30(body):
    """Lettore proprio delle tabelle GOV.UK: righe (università, Paese) con HTMLParser."""
    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.righe, self.cella, self.riga, self.in_td, self.in_body = [], [], None, False, False

        def handle_starttag(self, tag, a):
            if tag == "tbody":
                self.in_body = True
            elif tag == "tr" and self.in_body:
                self.riga = []
            elif tag == "td" and self.riga is not None:
                self.in_td, self.cella = True, []

        def handle_endtag(self, tag):
            if tag == "td" and self.in_td:
                self.riga.append(re.sub(r"\s+", " ", "".join(self.cella)).strip())
                self.in_td = False
            elif tag == "tr" and self.riga is not None:
                self.righe.append(tuple(self.riga))
                self.riga = None

        def handle_data(self, d):
            if self.in_td:
                self.cella.append(d)
    p = P()
    p.feed(body)
    return p.righe


def controlla_tu():
    import hashlib
    errori = []
    note = []
    T = json.loads((SITO.parent / "dati" / "top_university.json").read_text(encoding="utf-8"))
    cont = {k: T[k] for k in ("letture", "fonti", "liste", "universita")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != T["impronta"]:
        errori.append("30: impronta del JSON diversa dal contenuto")
    for k, f in T["fonti"].items():
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256_file", "")) or f.get("letto_il") != T["letto_il"]:
            errori.append(f"30: fonte {k} senza HTTP 200, impronta o data di lettura")
    L, U = T["liste"], T["universita"]
    LT = {k: v["valore"] for k, v in T["letture"].items()}
    anni = sorted(int(k[4:]) for k in L if k.startswith("hpi-"))
    if anni != list(range(2021, 2027)) or set(L) != {f"hpi-{a}" for a in anni} | {"ttps", "j-find"}:
        errori.append(f"30: liste inattese {sorted(L)}")
    # 1. ricalcolo indipendente dai file grezzi, se ci sono (stessa impronta)
    gr = SITO.parent / "raccolta" / "_grezzi" / "top_university"
    grezzi_ok = 0
    for a in anni:
        f = gr / f"hpi-{a}.json"
        if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == T["fonti"][f"hpi-{a}"]["sha256_file"]:
            grezzi_ok += 1
            body = json.loads(f.read_bytes())["details"]["body"]
            righe = [(html.unescape(x), html.unescape(c)) for x, c in _hpi30(body)]
            if righe != [(x["nome"], x["paese_lista"]) for x in L[f"hpi-{a}"]["voci"]]:
                errori.append(f"30 HPI {a}: righe del JSON diverse dalla tabella GOV.UK")
            if f"between 1 November {a} " not in _testo_html30(body) or f"31 October {a + 1}" not in _testo_html30(body):
                errori.append(f"30 HPI {a}: periodo dei titoli non trovato nella pagina")
    f = gr / "aggregate_list.pdf"
    if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == T["fonti"]["ttps_pdf"]["sha256_file"]:
        grezzi_ok += 1
        t = subprocess.run(["pdftotext", "-raw", str(f), "-"], capture_output=True, text=True).stdout
        paesi_cn = ("阿根廷|澳洲|奧地利|比利時|巴西|加拿大|智利|中國內地|丹麥|芬蘭|法國|德國|香港|愛爾蘭|以色列|意大利|日本|馬來西亞|墨西哥|荷蘭|紐西蘭|挪威|俄羅斯|沙特阿拉伯|"
                    "新加坡|韓國|西班牙|瑞典|瑞士|台灣|英國|美國")
        righe = [r for r in t.split("\n") if re.search(r"(?:" + paesi_cn + r")\s*$", r) and not re.search(r"國家|Country", r)]
        if len(righe) != len(L["ttps"]["voci"]):
            errori.append(f"30 TTPS: {len(righe)} righe con il Paese nel PDF (lettura -raw), {len(L['ttps']['voci'])} nel JSON")
        for x, r in zip(L["ttps"]["voci"], righe):
            if not r.startswith(x["nome_lista"].split(" / ")[0]):
                errori.append(f"30 TTPS: riga {r[:60]!r} diversa da {x['nome_lista'][:60]!r}")
                break
        if sum(1 for x in L["ttps"]["voci"] if x["nuova"]) != t.count("*") - 2:   # due asterischi nella nota in cinese e in inglese
            errori.append("30 TTPS: numero di università nuove (*) diverso dal PDF")
    f = gr / "jfind.pdf"
    if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == T["fonti"]["jf_pdf"]["sha256_file"]:
        grezzi_ok += 1
        t = re.sub(r"\s+", "", subprocess.run(["pdftotext", "-raw", str(f), "-"], capture_output=True, text=True).stdout)
        for x in L["j-find"]["voci"]:
            if re.sub(r"\s+", "", x["nome_ja"]) not in t:
                errori.append(f"30 J-Find: nome giapponese {x['nome_ja']!r} non trovato nel PDF")
        if len({x["nome_ja"] for x in L["j-find"]["voci"]}) != len(L["j-find"]["voci"]):
            errori.append("30 J-Find: nomi giapponesi doppi")
    for k, f_ in (("hpi_guida", "hpi-guida.json"), ("ttps_pagina", "ttps_pagina.html"), ("ttps_tariffe", "ttps_tariffe.html"), ("jf_pagina", "jfind.html")):
        f = gr / f_
        if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == T["fonti"][k]["sha256_file"]:
            grezzi_ok += 1
            b = f.read_bytes()
            testo = (" ".join(f'{x["title"]}. {_testo_html30(x["body"])}' for x in json.loads(b)["details"]["parts"]) if f_.endswith(".json") else _testo_html30(b))
            for c, v in T["letture"].items():
                if v["fonte"] == k and v["frammento"] not in testo:
                    errori.append(f"30: frammento {c} non trovato nel file grezzo {f_}")
    if grezzi_ok < 12:
        note.append(f"file grezzi presenti e uguali all'impronta: {grezzi_ok} su 12 (ricalcolo parziale)")
    # ogni valore numerico delle letture è scritto nel frammento
    for c, v in T["letture"].items():
        x = v["valore"]
        if isinstance(x, int) and not isinstance(x, bool) and x > 9:
            forme = {str(x), f"{x:,}", f"{x / 1e6:g} million", f"{x:,}".replace(",", "")}
            if c.startswith("jf_") and x == 200000:
                forme |= {"２０万円", "200,000 yen"}
            if not any(fm in v["frammento"] for fm in forme):
                errori.append(f"30: valore {x} di {c} non scritto nel frammento")
    # 2. università: ogni riga ha la sua università e viceversa; Paesi; India e Nigeria assenti
    ids = {x["id"] for l in L.values() for x in l["voci"]}
    if ids != set(U):
        errori.append(f"30: università del JSON diverse dalle righe delle liste ({len(ids)} contro {len(U)})")
    for i, u in U.items():
        attese = {k: x["nome"] for k, l in L.items() for x in l["voci"] if x["id"] == i}
        if u["liste"] != attese:
            errori.append(f"30: {i}: liste {sorted(u['liste'])} diverse da {sorted(attese)}")
    if any(u["paese"] in ("India", "Nigeria") for u in U.values()):
        errori.append("30: università in India o Nigeria: le pagine dei Paesi senza università non valgono più")
    if L["hpi-2026"]["dal"] != "2026-11-01" or L["hpi-2026"]["al"] != "2027-10-31":
        errori.append("30: la lista HPI 2026 non è per i titoli dal 1/11/2026 al 31/10/2027")
    # 3. pagine attese, sitemap, titoli, JSON-LD, avviso, niente affiliazioni
    sez = G.SEZ_TU
    paesi = sorted({u["paese"] for u in U.values()}) + ["India", "Nigeria"]
    # pagine università solo per gli anni HPI misti e le britanniche presenti a Hong Kong e in Giappone (decisione sul contenuto sottile, 5/11/2026)
    con_pag = {i for i, u in U.items() if 0 < sum(f"hpi-{a}" in u["liste"] for a in anni) < len(anni)
               or (u["paese"] == "United Kingdom" and "ttps" in u["liste"] and "j-find" in u["liste"])}
    if con_pag != set(G.PAG_UNI_TU) or len(con_pag) != 39:
        errori.append(f"30: università con pagina {len(G.PAG_UNI_TU)} diverse dal ricalcolo ({len(con_pag)}, attese 28 + 11)")
    attese = {""} | {f"hpi-{a}" for a in anni} | {"ttps", "j-find"} | {f"universities/{i}" for i in con_pag} | {f"countries/{G.slug_testo(p)}" for p in paesi}
    attese = type(attese)(a for a in attese if not a or not tolta(f"{sez}{a}/"))  # 5/12/2026: le pagine tolte non si generano
    cart = SITO / sez.rstrip("/")
    trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")}
    if trovate != attese:
        errori.append(f"30: pagine diverse da quelle attese (in più {sorted(trovate - attese)[:5]}, mancanti {sorted(attese - trovate)[:5]})")
    sitemap = sitemap_completa()
    letto = G.data_lunga(T["letto_il"])
    pagine = {}
    for s in sorted(attese & trovate):
        percorso = f"{sez}{s + '/' if s else ''}"
        t = (SITO / percorso / "index.html").read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and not fuori_indice(percorso):   # pagine fuori indice: controllo 34
            errori.append(f"30: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70 or not re.search(r"\b20\d\d\b", titolo):
            errori.append(f"30: titolo oltre 70 caratteri o senza anno in {percorso} ({titolo!r})")
        for x in ("BreadcrumbList", f'<link rel="canonical" href="{G.URL_SITO}/{percorso}">', "Not immigration or legal advice.</strong>"):
            if x not in t and not ("canonical" in x and fuori_indice(percorso)):
                errori.append(f"30: manca {x!r} in {percorso}")
        if re.search(r'rel="[^"]*sponsored', main) or "Affiliate" in main or "wise.com" in main:
            errori.append(f"30: link di affiliazione in {percorso} (nessun riquadro previsto: Wise non ha un link attivo)")
        for x in ("in force from 1 january 2026", "updated 21 october 2024", "graduated from a university ranked in the”", "possession of 200,000 yen for living”"):
            if x in html.unescape(main).lower():
                errori.append(f"30: frase corretta dalla revisione ancora presente ({x!r}) in {percorso}")
        for x in ("guarantee", "you will get", "you qualify", "you are eligible"):
            if x in main.lower():
                errori.append(f"30: promessa ({x!r}) in {percorso}")
        lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        if f"read on {letto}" not in lead or not any(x in lead for x in ("GOV.UK", "Immigration")):
            errori.append(f"30: prima frase senza fonte o data di lettura in {percorso}")
        pagine[s] = (t, main, lead, percorso, titolo)
    # 4. pagine delle università: risposta nella prima frase e tabella ricalcolate
    ordine = [f"hpi-{a}" for a in reversed(anni)] + ["ttps", "j-find"]
    for i, u in U.items():
        s = f"universities/{i}"
        if s not in pagine:
            continue
        t, main, lead, perc, titolo = pagine[s]
        correnti = [k for k in ("hpi-2026", "ttps", "j-find") if k in u["liste"]]
        brevi = {"hpi-2026": "the UK's HPI list 2026", "ttps": "Hong Kong's TTPS list", "j-find": "Japan's J-Find list"}
        testa = {3: "On all three lists:", 2: "On two of the three lists:", 1: f"Only on {brevi[correnti[0]] if correnti else ''}:", 0: "On none of the current lists:"}[len(correnti)]
        na = ("the " + u["nome"]) if u["nome"].startswith("University of ") else u["nome"]
        if not lead.startswith(f"{testa} {na} ({u['paese']}) is ") or lead.startswith("Yes"):
            errori.append(f"30 {i}: la prima frase non comincia con la risposta attesa ({testa!r})")
        if lead.count("but not") > 0:
            errori.append(f"30 {i}: 'but not' nella prima frase")
        su = {"hpi-2026": "High Potential Individual (HPI) list 2026", "ttps": "Top Talent Pass Scheme (TTPS) list of December 2025", "j-find": "J-Find list of October 2026"}
        for k, frase in su.items():
            if (k in u["liste"]) != (frase in lead):
                errori.append(f"30 {i}: prima frase sbagliata per {k}")
        vecchi = [a for a in anni if f"hpi-{a}" in u["liste"] and a != 2026]
        if vecchi and len(vecchi) + ("hpi-2026" in u["liste"]) < len(anni) and f"It was on the HPI list" not in lead:
            errori.append(f"30 {i}: manca la frase sulla storia HPI")
        righe = _righe29(main, "t-uni-tu")
        att = []
        for k in ordine:
            if k.startswith("hpi-"):
                va = f"qualifications awarded from {G.data_lunga(L[k]['dal'])} to {G.data_lunga(L[k]['al'])}"
                nl = f"HPI list {k[4:]}"
            else:
                va = "list of December 2025" if k == "ttps" else "as of October 2026"
                nl = "TTPS list" if k == "ttps" else "J-Find list"
            att.append([nl, va, "Yes" if k in u["liste"] else "No", u["liste"].get(k, "–")])
        if righe != att:
            errori.append(f"30 {i}: tabella delle liste diversa dal ricalcolo")
        if u["paese"] == "United Kingdom" and "UK universities are not eligible." not in main:
            errori.append(f"30 {i}: manca la regola delle università britanniche")
    # 5. pagine delle liste: righe = liste ufficiali, nell'ordine
    for k, id_tab in [(f"hpi-{a}", "t-hpi") for a in anni] + [("ttps", "t-ttps"), ("j-find", "t-jf")]:
        if k not in pagine:
            continue
        t, main, lead, perc, titolo = pagine[k]
        righe = _righe29(main, id_tab)
        voci = L[k]["voci"]
        if righe is None or len(righe) != len(voci):
            errori.append(f"30 {k}: {len(righe or [])} righe in tabella, {len(voci)} nella lista")
            continue
        for r, x in zip(righe, voci):
            nome = x["nome"] + (" *" if x.get("nuova") else "")
            att_r = [nome, x["nome_ja"], x["paese"]] if k == "j-find" else [nome, x["paese_lista"]]
            if r[:len(att_r)] != att_r:
                errori.append(f"30 {k}: riga {r[:3]} diversa dalla lista {att_r}")
                break
        if f"<strong>{len(voci)}</strong>" not in main or str(len(voci)) not in titolo:
            errori.append(f"30 {k}: numero di università assente dalla prima frase o dal titolo")
        if k.startswith("hpi-"):
            a = int(k[4:])
            if f"{G.data_lunga(L[k]['dal'])} to {G.data_lunga(L[k]['al'])}" not in lead:
                errori.append(f"30 {k}: periodo dei titoli assente dalla prima frase")
            if f"hpi-{a - 1}" in L:
                prima = {x["id"] for x in L[f"hpi-{a - 1}"]["voci"]}
                ora = {x["id"] for x in voci}
                if f"{len(ora - prima)} added:" not in _testo29(main) or f"{len(prima - ora)} not on the {a} list:" not in _testo29(main):
                    errori.append(f"30 {k}: università entrate e uscite diverse dal ricalcolo")
    # 6. indice e Paesi: conteggi e confronto dei visti
    if "" in pagine:
        t, main, lead, perc, titolo = pagine[""]
        tre = sum(1 for u in U.values() if all(k in u["liste"] for k in ("hpi-2026", "ttps", "j-find")))
        for x in (f"{len(U)} universities", f"{len(L['hpi-2026']['voci'])} on the UK's", f"{len(L['ttps']['voci'])} on Hong Kong's", f"{len(L['j-find']['voci'])} on Japan's", f"{tre} are on all three"):
            if x not in lead:
                errori.append(f"30 indice: prima frase senza {x!r}")
        if len(_righe29(main, "t-tu") or []) != len(U):
            errori.append("30 indice: la tabella delle università non ha tutte le università")
        linkate = set(re.findall(r'href="universities/([^/"]+)/"', re.search(r'<table class="ord" id="t-tu".*?</table>', main, re.S).group(0)))
        if linkate != {i for i in con_pag if not tolta(f"{sez}universities/{i}/")}:
            errori.append(f"30 indice: link alle pagine università diversi dalle pagine generate ({len(linkate)} contro {len(con_pag)})")
        h26 = {x["id"] for x in L["hpi-2026"]["voci"]}
        jf = {x["id"] for x in L["j-find"]["voci"]}
        if h26 <= jf and {U[i]["paese"] for i in jf - h26} == {"United Kingdom"}:
            if f"Every university on the HPI list 2026 ({len(h26)}) is also on the J-Find list; the other {len(jf - h26)} J-Find universities are all in the United Kingdom" not in _testo29(main):
                errori.append("30 indice: frase sul confronto HPI 2026 / J-Find assente o con numeri diversi")
        elif "is also on the J-Find list; the other" in main:
            errori.append("30 indice: frase sul confronto HPI 2026 / J-Find non più vera")
        conf = _testo29(re.search(r'<table id="t-confronto".*?</table>', main, re.S).group(0))
        for x in (f"£{LT['hpi_tassa']}", f"£{LT['hpi_ihs']:,}", f"£{LT['hpi_ecctis']}", f"£{LT['hpi_fondi']:,}", f"HK${LT['ttps_tassa_domanda']}", f"HK${LT['ttps_tassa_visto']:,}",
                  f"¥{LT['jf_fondi']:,}", "36 months", "24 months", f"May be granted a stay of up to {LT['jf_durata']} years", "does not list a fee",
                  "Category B: no limit on the year of the degree, but at least three years of work experience in the past five"):
            if x not in conf:
                errori.append(f"30 indice: confronto senza {x!r}")
    for p in paesi:
        s = f"countries/{G.slug_testo(p)}"
        if s not in pagine:
            continue
        t, main, lead, perc, titolo = pagine[s]
        ids_p = [i for i, u in U.items() if u["paese"] == p]
        if ids_p:
            h = sum(1 for i in ids_p if "hpi-2026" in U[i]["liste"])
            tt = sum(1 for i in ids_p if "ttps" in U[i]["liste"])
            j = sum(1 for i in ids_p if "j-find" in U[i]["liste"])
            if not re.search(rf"^{len(ids_p)} universit(y|ies) in ", lead) or f"{h} on the UK's HPI list" not in lead or f"{tt} on Hong Kong's" not in lead or f"{j} on Japan's" not in lead:
                errori.append(f"30 {s}: conteggi della prima frase diversi dal ricalcolo")
            if len(_righe29(main, "t-tu") or []) != len(ids_p):
                errori.append(f"30 {s}: righe della tabella diverse dalle università del Paese")
        elif not lead.startswith(f"No university in {p} is on any of the three official lists"):
            errori.append(f"30 {s}: la prima frase non dice che non ci sono università")
    # 7. citazioni = frammenti ufficiali (o frase della lista HPI); FAQ da ricerche vere
    orig = G.pagina
    G.pagina = lambda *a, **k: None
    try:
        G.FAQ_TU.clear()
        G.genera_tu()
    finally:
        G.pagina = orig
    frammenti = [v["frammento"] for v in T["letture"].values()] + [l["frase"] for l in L.values() if "frase" in l]
    dom = T["domanda"]["query"]
    for s, (t, main, lead, perc, titolo) in pagine.items():
        for q in re.findall(r"“([^”]+)”", html.unescape(main)):
            q = q.rstrip(".").strip()
            if not any(q in f for f in frammenti):
                errori.append(f"30 {perc}: citazione non presente nei frammenti ufficiali: {q[:80]!r}")
        faq = G.FAQ_TU.get(perc, [])
        h3 = re.findall(r"<h3>(.*?)</h3>", main.split("Questions people ask", 1)[-1])
        if not faq or [html.unescape(x) for x in h3] != [d for _, _, d in faq]:
            errori.append(f"30 {perc}: domande della FAQ diverse da quelle legate a ricerche dell'autocompletamento")
        for k, sug, d in faq:
            if sug not in (dom.get(k) or []):
                errori.append(f"30 {perc}: la domanda {d!r} non viene da una ricerca salvata ({k} -> {sug!r})")
    # 8. collegamenti dal resto del sito; piè di pagina comune invariato (vincolo dell'esperimento A/B)
    for f, x in (("index.html", f'href="{sez}"'), ("how-it-works/index.html", f'href="../{sez}"')):
        if x not in leggi(f):
            errori.append(f"30: manca il link {x} in {f}")
    if "top-university" in G.piede_en("") or any("top-university" in leggi(f"visa-refusal-rates/{c}/index.html") for c in G.ESP.get("controllo", []) if not tolta(f"visa-refusal-rates/{c}/")):
        errori.append("30: il piè di pagina comune o una pagina di controllo dell'esperimento è cambiata")
    return errori, len(pagine), note


# ---------------------------------------------------------------- 31. H-1B wage level and weighted lottery odds (7/11/2026)
def _annuo31(c, et=""):
    """Calcolo indipendente: centesimi orari × 2080 arrotondati al dollaro (Decimal), o valore già annuale con l'etichetta Annual Wage."""
    from decimal import Decimal, ROUND_HALF_UP
    if c is None:
        return None
    x = Decimal(c) / 100 if et == "a" else Decimal(c) * 2080 / 100
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _righe31(main, id_tab):
    m = re.search(rf'<table[^>]*id="{id_tab}".*?<tbody>(.*?)</tbody>', main, re.S)
    if not m:
        return None
    return [[_testo29(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)] for tr in re.findall(RE_TR_V, m.group(1), re.S)]


def _usd31(x):
    return f"${x:,}"


def controlla_h1b(online=True):
    import csv
    import hashlib
    import io
    import zipfile
    from decimal import Decimal, ROUND_HALF_UP
    errori, note = [], []
    D = json.loads((SITO.parent / "dati" / "h1b.json").read_text(encoding="utf-8"))
    S = json.loads((SITO.parent / "dati" / "h1b_salari.json").read_text(encoding="utf-8"))
    cont = {k: D[k] for k in ("letture", "fonti", "federal_register", "aree", "contee", "occupazioni", "nazionale", "impieghi", "salari", "controllo_medie")}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("31: impronta di dati/h1b.json diversa dal contenuto")
    if hashlib.sha256(json.dumps(S, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest() != D["salari"]["sha256"]:
        errori.append("31: dati/h1b_salari.json diverso da quello registrato in dati/h1b.json")
    for k, f in D["fonti"].items():
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256", "")) or f.get("letto_il") != D["letto_il"]:
            errori.append(f"31: fonte {k} senza HTTP 200, impronta o data di lettura")
    attesi = {"regola": ("Rule", "90 FR 60864", "2025-12-29"), "proclamazione": ("Presidential Document", "91 FR 60497", "2026-09-23"),
              "tassa": ("Proposed Rule", "91 FR 54817", "2026-08-25"), "salari_dol": ("Proposed Rule", "91 FR 15454", "2026-03-27")}
    FR = D["federal_register"]
    for k, (tipo, cit, data_) in attesi.items():
        d = FR.get(k, {})
        if (d.get("type"), d.get("citation"), d.get("publication_date")) != (tipo, cit, data_) or not d.get("sha256_pdf"):
            errori.append(f"31: documento del Federal Register {k} diverso dall'atteso o senza PDF letto")
    if FR["regola"].get("effective_on") != "2026-02-27":
        errori.append("31: la regola sulla selezione pesata non è in vigore dal 27/2/2026 secondo i dati")
    L = {k: v["valore"] for k, v in D["letture"].items()}
    if L["pesi"] != {"I": 1, "II": 2, "III": 3, "IV": 4} or L["ore_anno"] != 2080:
        errori.append("31: pesi o ore annue letti diversi da 1-4 e 2080")
    # le stime DHS: ricalcolo dai conteggi e dalle selezioni scritti nella regola
    c = L["conteggi_dhs"]
    den = sum(c[l] * L["pesi"][l] for l in c)
    if round(L["selezioni_dhs"] / den * 100, 2) != L["stima_dhs"]["I"] or any(round(L["stima_dhs"]["I"] * L["pesi"][l], 2) != L["stima_dhs"][l] for l in c):
        errori.append("31: stime DHS non ricalcolabili da 94.900 selezioni e dai conteggi per livello")
    # 1. ricalcolo dai file grezzi (stessa impronta dello zip)
    gr = SITO.parent / "raccolta" / "_grezzi" / "h1b"
    z = gr / "OFLC_Wages_2026-27.zip"
    pos = {a: i for i, a in enumerate(S["aree"])}
    grezzi = False
    if z.exists() and hashlib.sha256(z.read_bytes()).hexdigest() == D["fonti"]["oflc_zip"]["sha256"]:
        grezzi = True
        zz = zipfile.ZipFile(z)
        alc = list(csv.reader(io.StringIO(zz.read("ALC_Export.csv").decode("utf-8-sig"))))
        h = alc[0]
        i_ = {n: h.index(n) for n in ("Area", "SocCode", "GeoLvl", "Level1", "Level2", "Level3", "Level4", "Average", "Label")}
        def cc(x):
            x = x.strip()
            return None if not x else int(x.replace(".", "")) * (100 if "." not in x else (10 if len(x.split(".")[1]) == 1 else 1))
        visti = 0
        for r in alc[1:]:
            s = r[i_["SocCode"]]
            if s not in S["soc"]:
                continue
            v = S["soc"][s][pos[r[i_["Area"]]]]
            atteso = [cc(r[i_[n]]) for n in ("Level1", "Level2", "Level3", "Level4", "Average")] + [int(r[i_["GeoLvl"]])]
            if v != atteso:
                errori.append(f"31: {s} {r[i_['Area']]}: estratto {v} diverso dal CSV ufficiale {atteso}")
            et = {"Annual Wage": "a", "High Wage": "h", "No Leveled Wage": "n"}.get(r[i_["Label"]], "")
            if S["etichette"].get(s, {}).get(r[i_["Area"]], "") != et:
                errori.append(f"31: {s} {r[i_['Area']]}: etichetta diversa dal CSV ufficiale")
            visti += 1
        pieni = sum(1 for s in S["soc"] for v in S["soc"][s] if v)
        if visti != pieni:
            errori.append(f"31: l'estratto ha {pieni} righe, il CSV ufficiale {visti} per le stesse occupazioni")
        geo = list(csv.DictReader(io.StringIO(zz.read("Geography.csv").decode("utf-8-sig"))))
        if {r["Area"] for r in geo} != set(D["aree"]) or sum(len(v["voci"]) for v in D["contee"].values()) != len(geo):
            errori.append("31: aree o contee diverse da Geography.csv")
        note.append(f"estratto = ALC_Export.csv ufficiale su {visti} righe; aree e contee = Geography.csv")
    else:
        note.append("file grezzi assenti o diversi: ricalcolo dal CSV ufficiale saltato")
    if (gr / "oesm25nat.zip").exists() and hashlib.sha256((gr / "oesm25nat.zip").read_bytes()).hexdigest() == D["fonti"]["bls_nazionale"]["sha256"]:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(gr / "oesm25nat.zip").read("oesm25nat/national_M2025_dl.xlsx")), read_only=True)
        it = wb.worksheets[0].iter_rows(values_only=True)
        h = next(it)
        naz = {r[h.index("OCC_CODE")]: (r[h.index("TOT_EMP")], r[h.index("A_MEAN")], r[h.index("A_MEDIAN")]) for r in it if r[h.index("O_GROUP")] in ("detailed", "broad")}
        for s in G.OCC_H1:
            n = D["nazionale"][s]
            if naz.get(s) != (n["tot_emp"], n["a_mean"], n["a_median"]):
                errori.append(f"31: {s}: valori nazionali BLS diversi dal file ufficiale")
        note.append("valori nazionali BLS = file oesm25nat")
    # 2. selezione ricalcolata (indipendente dalle funzioni di genera)
    def soglie(s, a):
        v = S["soc"][s][pos[a]]
        et = S["etichette"].get(s, {}).get(a, "")
        if not v or et in ("h", "n") or any(x is None for x in v[:4]):
            return None
        return [_annuo31(x, et) for x in v[:4]]
    occ = sorted(s for s in D["impieghi"] if (s.startswith("15-") or s == "17-1011" or s.startswith("17-2")) and D["occupazioni"][s]["istruzione"] and len(D["impieghi"][s]) >= 20)
    if occ != G.OCC_H1:
        errori.append(f"31: occupazioni con pagina {len(G.OCC_H1)} diverse dal ricalcolo ({len(occ)})")
    top = {s: [a for a, _ in sorted(D["impieghi"][s].items(), key=lambda x: (-x[1], x[0]))][:60] for s in occ}
    cop = {s: [a for a in top[s] if D["impieghi"][s][a] >= 5000 and (S["soc"][s][pos[a]] or [None] * 6)[5] == 1 and soglie(s, a)][:10] for s in occ}
    if cop != G.COPPIE_H1:
        errori.append("31: coppie occupazione × area diverse dal ricalcolo")
    # 3. pagine attese, sitemap, titoli, JSON-LD, avviso, niente affiliazioni
    sez = G.SEZ_H1
    attese = {"", "lottery-odds"} | {G.SLUG_OCC_H1[s] for s in occ} | {f"{G.SLUG_OCC_H1[s]}/{G.SLUG_AREA_H1[a]}" for s in occ for a in cop[s]}
    attese = type(attese)(a for a in attese if not a or not tolta(f"{sez}{a}/"))  # 5/12/2026: le pagine tolte non si generano
    cart = SITO / sez.rstrip("/")
    trovate = {f.parent.relative_to(cart).as_posix().replace(".", "") for f in cart.rglob("index.html")}
    if trovate != attese:
        errori.append(f"31: pagine diverse da quelle attese (in più {sorted(trovate - attese)[:5]}, mancanti {sorted(attese - trovate)[:5]})")
    sitemap = sitemap_completa()
    letto = G.data_lunga(D["letto_il"])
    frammenti = [v["frammento"] for v in D["letture"].values()]
    dom = D["domanda"]["query"]
    orig = G.pagina
    G.pagina = lambda *a, **k: None
    try:
        G.FAQ_H1.clear()
        G.pagina_h1_indice()   # solo le pagine (non genera_h1b, che riscriverebbe i file di dati del calcolatore)
        G.pagina_h1_odds()
        for s in G.OCC_H1:
            G.pagina_h1_occ(s)
            for a in G.COPPIE_H1[s]:
                G.pagina_h1_coppia(s, a)
    finally:
        G.pagina = orig
    pagine = {}
    for s_ in sorted(attese & trovate):
        percorso = f"{sez}{s_ + '/' if s_ else ''}"
        t = (SITO / percorso / "index.html").read_text(encoding="utf-8")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        pagine[s_] = (t, main)
        if f"<loc>{G.URL_SITO}/{percorso}</loc>" not in sitemap and not fuori_indice(percorso):   # pagine fuori indice: controllo 34
            errori.append(f"31: {percorso} non in sitemap")
        titolo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        if len(titolo) > 70 or not re.search(r"\b20\d\d\b", titolo):
            errori.append(f"31: titolo oltre 70 caratteri o senza anno in {percorso} ({titolo!r})")
        for x in ("BreadcrumbList", f'<link rel="canonical" href="{G.URL_SITO}/{percorso}">', "Not legal or immigration advice.</strong>", "ask an immigration lawyer"):
            if x not in t and not ("canonical" in x and fuori_indice(percorso)):
                errori.append(f"31: manca {x!r} in {percorso}")
        if re.search(r'rel="[^"]*sponsored', main) or "Affiliate" in main:
            errori.append(f"31: link di affiliazione in {percorso}")
        for x in ("guarantee", "you will be selected", "you qualify", "you are eligible"):
            if x in main.lower():
                errori.append(f"31: promessa ({x!r}) in {percorso}")
        lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        if f"read on {letto}" not in lead:
            errori.append(f"31: prima frase senza la data di lettura in {percorso}")
        # citazioni = frammenti ufficiali
        for q in re.findall(r"“([^”]+)”", html.unescape(main)):
            if not any(q.rstrip(".").strip() in f for f in frammenti):
                errori.append(f"31 {percorso}: citazione non presente nei frammenti ufficiali: {q[:80]!r}")
        # FAQ visibili = registrate, da ricerche salvate; JSON-LD = testo
        faq = G.FAQ_H1.get(percorso, [])
        parte = main.split("Questions people ask", 1)[-1]
        h3 = [html.unescape(x) for x in re.findall(r"<h3>(.*?)</h3>", parte)]
        if not faq or h3 != [d for _, _, d in faq]:
            errori.append(f"31 {percorso}: domande della FAQ diverse da quelle legate a ricerche dell'autocompletamento")
        for k, sug, d in faq:
            if sug not in (dom.get(k) or []):
                errori.append(f"31 {percorso}: la domanda {d!r} non viene da una ricerca salvata ({k} -> {sug!r})")
        risposte = [_testo29(x) for x in re.findall(r"</h3><p>(.*?)</p>", parte, re.S)]
        ld = next((json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S) if '"FAQPage"' in x), None)
        if ld is not None:   # 29/12/2026: il FAQPage non si scrive più (le domande restano visibili, da ricerche salvate)
            errori.append(f"31 {percorso}: FAQPage nel JSON-LD (tolto il 29/12/2026)")
        if "data-h1b" in main and "window.CALC_H1B=" not in t:
            errori.append(f"31 {percorso}: calcolatore senza il suo script")
    # 4. pagine occupazione × area: prima frase, tabella dei livelli, confronto, altre aree
    naz = D["nazionale"]
    for s in occ:
        for a in cop[s]:
            s_ = f"{G.SLUG_OCC_H1[s]}/{G.SLUG_AREA_H1[a]}"
            if s_ not in pagine:
                continue
            t, main = pagine[s_]
            sg = soglie(s, a)
            lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
            if not lead.startswith(f"For {D['occupazioni'][s]['titolo']} (SOC {s}) in {D['aree'][a]['nome']}") or any(_usd31(x) not in lead for x in sg):
                errori.append(f"31 {s_}: prima frase senza la risposta ricalcolata")
            righe = _righe31(main, "t-livelli")
            v = S["soc"][s][pos[a]]
            attese_r = [[f"Level {l}", _usd31(sg[i]), (f"up to {_usd31(sg[i + 1] - 1)}" if i < 3 else "and above"), f"${v[i] / 100:.2f}", str(i + 1),
                         G.pct_h1(L["stima_dhs"][l])] for i, l in enumerate(("I", "II", "III", "IV"))]
            if not righe or righe[:4] != attese_r:
                errori.append(f"31 {s_}: tabella dei livelli diversa dal ricalcolo")
            altre = _righe31(main, "t-altre")
            att = [[D["aree"][x]["nome"], _n29(D["impieghi"][s][x])] + [_usd31(y) for y in soglie(s, x)] + [str(S["soc"][s][pos[x]][5])] for x in [a] + [y for y in cop[s] if y != a]]
            if altre != att:
                errori.append(f"31 {s_}: tabella delle altre aree diversa dal ricalcolo")
            n = naz[s]
            if n["a_mean"]:
                d1 = round((sg[0] - n["a_mean"]) / n["a_mean"] * 100)
                atteso = "the same as" if d1 == 0 else (f"{d1}% above" if d1 > 0 else f"{-d1}% below")
                if f"mean wage of {_usd31(n['a_mean'])}" not in _testo29(main) or f"{_usd31(sg[0])}, {atteso} the US mean" not in _testo29(main):
                    errori.append(f"31 {s_}: confronto con la media nazionale diverso dal ricalcolo")
    # 5. pagine delle occupazioni: 60 aree nell'ordine dei posti, valori
    for s in occ:
        s_ = G.SLUG_OCC_H1[s]
        if s_ not in pagine:
            continue
        t, main = pagine[s_]
        righe = _righe31(main, "t-aree")
        att = []
        for a in top[s]:
            sg = soglie(s, a)
            att.append([D["aree"][a]["nome"], _n29(D["impieghi"][s][a])] + ([_usd31(x) for x in sg] if sg else ["no levels published"]) + [str(S["soc"][s][pos[a]][5]) if S["soc"][s][pos[a]] else "–"])
        if righe != att:
            errori.append(f"31 {s_}: tabella delle aree diversa dal ricalcolo")
        con = [a for a in top[s] if soglie(s, a)]
        l2 = [soglie(s, a)[1] for a in con]
        lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        if f"from {_usd31(min(l2))}" not in lead or f"to {_usd31(max(l2))}" not in lead:
            errori.append(f"31 {s_}: prima frase (Level II più basso e più alto) diversa dal ricalcolo")
    # 6. indice e pagina delle probabilità
    if "" in pagine:
        t, main = pagine[""]
        lead = _testo29(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        if _usd31(soglie("15-1252", "41940")[1]) not in lead or _usd31(soglie("15-1252", "19100")[1]) not in lead or "90 FR 60864" not in lead:
            errori.append("31: prima frase dell'indice diversa dal ricalcolo")
        righe = _righe31(main, "t-pesi")
        if righe != [[f"Level {l}", str(L["pesi"][l]), _n29(c[l]), G.pct_h1(L["stima_casuale"]), G.pct_h1(L["stima_dhs"][l])] for l in ("I", "II", "III", "IV")]:
            errori.append("31: tabella dei pesi dell'indice diversa dai dati")
        stato = _righe31(main, "t-stato-h1b")
        if (not stato or [r[1] for r in stato] != ["In force", "In force", "Proposal", "Proposal"] or "103,265" not in stato[2][0] or "17th to the 34th" not in stato[3][2]
                or "Proclamation 10973" not in stato[1][2] or "outside the United States" not in stato[1][2] or "national interest" not in stato[1][2]):
            errori.append("31: tabella dello stato delle regole: proposta presentata come in vigore o dati mancanti")
        for x in ("lottery-odds/", f"../{G.SEZ_OPT}"):
            if f'href="{x}"' not in main and not tolta(f"{sez}lottery-odds/" if x == "lottery-odds/" else G.SEZ_OPT):   # 26/12/2026 (controllo 44)
                errori.append(f"31: manca il link {x} nell'indice")
    if "lottery-odds" in pagine:
        t, main = pagine["lottery-odds"]
        tt = _testo29(main)
        for x in ("46.3%", "17.8%", "15.29%", "61.16%", "29.59%", "620,755"):
            if x not in tt:
                errori.append(f"31: manca {x} nella pagina delle probabilità")
    # 7. calcolatore: file di dati, motore JS = Python (campione di pagine statiche e casi a caso), calcolo delle probabilità
    cd = SITO / sez / "data"
    socs = sorted(S["soc"])
    mancano = [s for s in socs if not (cd / "soc" / f"{s}.json").exists()]
    if mancano or not (cd / "areas.json").exists():
        errori.append(f"31: file di dati del calcolatore mancanti ({mancano[:3]})")
    for s in socs:   # ogni file del calcolatore = estratto (e quindi = tabelle delle pagine statiche)
        f = cd / "soc" / f"{s}.json"
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            atteso = {a: v for a, v in zip(S["aree"], S["soc"][s]) if v}
            if d.get("r") != atteso or d.get("e", {}) != S["etichette"].get(s, {}) or d.get("t") != D["occupazioni"][s]["titolo"]:
                errori.append(f"31: file del calcolatore {s}.json diverso dall'estratto dei salari")
    ar = json.loads((cd / "areas.json").read_text(encoding="utf-8")) if (cd / "areas.json").exists() else {"aree": {}, "contee": {}}
    if set(ar["aree"]) != set(D["aree"]) or any(x[1] not in ar["aree"] for v in ar["contee"].values() for x in v[1]):
        errori.append("31: areas.json del calcolatore diverso dalle aree del file OFLC")
    rng = random.Random(31)
    casi = []
    for s_ in rng.sample(sorted(x for x in pagine if "/" in x), min(40, sum(1 for x in pagine if "/" in x))):
        s = next(k for k, v in G.SLUG_OCC_H1.items() if v == s_.split("/")[0])
        a = next(k for k, v in G.SLUG_AREA_H1.items() if v == s_.split("/")[1])
        sg = [int(r[1].replace("$", "").replace(",", "")) for r in _righe31(pagine[s_][1], "t-livelli")[:4]]
        for sal in (sg[0] - 1, sg[0], sg[1] - 1, sg[1], sg[2], sg[3] - 1, sg[3], sg[3] + 50000):
            casi.append((s, a, sal, "anno", sg))
    for _ in range(400):
        s = rng.choice(socs)
        a = rng.choice(S["aree"])
        casi.append((s, a, rng.choice([rng.randint(30000, 300000), round(rng.uniform(15, 150), 2)]), rng.choice(["anno", "ora"]), None))
    if "" in pagine:
        js = next(x for x in re.findall(r"<script>(.*?)</script>", pagine[""][0], re.S) if "window.CALC_H1B=" in x)
        dati = {}
        for s, a, *_ in casi:
            dati.setdefault(s, json.loads((cd / "soc" / f"{s}.json").read_text(encoding="utf-8")))
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js +
                "\nvar D=" + json.dumps(dati) + ";var CASI=" + json.dumps([[s, a, sal, per] for s, a, sal, per, _ in casi]) +
                ";var C=window.CALC_H1B;console.log(JSON.stringify(CASI.map(function(c){var d=D[c[0]],r=d.r[c[1]],et=(d.e||{})[c[1]]||'';"
                "var s=C.soglie(r,et,2080);return [s,C.livelloPer(r,et,2080,c[2],c[3])];})));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            errori.append(f"31: JS del calcolatore non eseguibile: {r.stderr[-300:]}")
        else:
            for (s, a, sal, per, sg_pag), (sj, lj) in zip(casi, json.loads(r.stdout)):
                sp = soglie(s, a)
                v = S["soc"][s][pos[a]]
                et = S["etichette"].get(s, {}).get(a, "")
                if not sp:
                    lp = None
                elif per == "ora" and et != "a":   # salario orario: confronto con i livelli orari del file, in centesimi
                    cent = int((Decimal(str(sal)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
                    lp = max([i + 1 for i in range(4) if cent >= v[i]] or [0])
                else:                              # salario annuale: confronto con le soglie annuali (orario × 2080 arrotondato)
                    x = Decimal(str(sal)) * (2080 if per == "ora" else 1)
                    lp = max([i + 1 for i, y in enumerate(sp) if x >= y] or [0])
                if sj != sp or lj != lp:
                    errori.append(f"31: calcolatore JS {s} {a} {sal}/{per}: {sj} {lj} contro Python {sp} {lp}")
                if sg_pag and sj != sg_pag:
                    errori.append(f"31: calcolatore e pagina statica diversi per {s} {a}: {sj} contro {sg_pag}")
    if "lottery-odds" in pagine:
        js = next(x for x in re.findall(r"<script>(.*?)</script>", pagine["lottery-odds"][0], re.S) if "window.CALC_ODDS=" in x)
        prog = ("var window={};var document={querySelectorAll:function(){return [];}};\n" + js +
                f"\nconsole.log(JSON.stringify(window.CALC_ODDS.prob({json.dumps([c[l] for l in ('I', 'II', 'III', 'IV')])},{L['selezioni_dhs']})));")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(prog)
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=60)
        p = json.loads(r.stdout) if r.returncode == 0 else None
        if not p or any(abs(p[i] * 100 - L["stima_dhs"][l]) > 0.011 for i, l in enumerate(("I", "II", "III", "IV"))):
            errori.append(f"31: calcolo delle probabilità diverso dalle stime DHS ({p})")
    # 8. collegamenti dal resto del sito; piè di pagina comune invariato
    for f, x in (("index.html", f'href="{sez}"'), ("how-it-works/index.html", f'href="../{sez}"'), (f"{G.SEZ_OPT}index.html", f'href="../{sez}"')):
        if x not in leggi(f):
            errori.append(f"31: manca il link {x} in {f}")
    if "h1b" in G.piede_en("") or any("h1b-wage-level" in leggi(f"visa-refusal-rates/{c}/index.html") for c in G.ESP.get("controllo", []) if not tolta(f"visa-refusal-rates/{c}/")):
        errori.append("31: il piè di pagina comune o una pagina di controllo dell'esperimento è cambiata")
    # 9. online: documenti del Federal Register riletti (tipo, citazione, data)
    if online:
        for k, (tipo, cit, data_) in attesi.items():
            try:
                d = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://www.federalregister.gov/api/v1/documents/{FR[k]['document_number']}.json",
                                                                             headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}), timeout=60).read())
                if (d.get("type"), d.get("citation"), d.get("publication_date")) != (tipo, cit, data_):
                    errori.append(f"31: Federal Register {k} cambiato online")
                else:
                    note.append(f"Federal Register {cit} riletto")
            except Exception as e:  # noqa: BLE001
                note.append(f"Federal Register {k} non letto online ({e.__class__.__name__})")
    return errori, len(pagine), len(casi), note


# ---------------------------------------------------------------- 32. Health insurance for visas + Schengen visa insurance (7/11/2026)
def controlla_ass(online=True):
    """Sezione assicurazione sanitaria per visto e pagina dell'assicurazione Schengen; interruttore HelloSafe (acceso o spento)."""
    import hashlib
    import importlib.util
    import urllib.parse as up
    errori, note = [], []
    D = json.loads((SITO.parent / "dati" / "assicurazione.json").read_text(encoding="utf-8"))
    A = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    errori += [f"32: {e}" for e in G.controlli_ass()]
    cont = {"url": {k: f["url"] for k, f in D["fonti"].items()}, "letture": D["letture"], "domanda": D["domanda"]}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("32: impronta di dati/assicurazione.json diversa dal contenuto")
    for k, f in D["fonti"].items():
        # 29/12/2026: una fonte riletta da sola dopo la raccolta (it_boston, nuovo indirizzo) ha la sua data, non prima della raccolta né dopo oggi
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256") or "") \
                or not (D["letto_il"] <= str(f.get("letto_il")) <= G.OGGI.isoformat() and re.fullmatch(r"\d{4}-\d\d-\d\d", str(f.get("letto_il")))):
            errori.append(f"32: fonte {k} senza HTTP 200, impronta o data di lettura")
    L = D["letture"]
    # valori numerici = numeri scritti nei frammenti (lettore indipendente)
    def numero(fr):
        m = re.search(r"(?:EUR|USD|£)\s?([\d][\d ,]*\d)|([\d][\d,]*) Euro", fr)
        return int(re.sub(r"[ ,]", "", m.group(1) or m.group(2))) if m else None
    for k, v in L.items():
        if "valore" in v and numero(v["frammento"]) != v["valore"]:
            errori.append(f"32: valore di {k} ({v['valore']}) diverso dal numero del frammento")
    if L["ue_15_3_minimo"]["valore"] != 30000:
        errori.append("32: copertura minima Schengen diversa da 30.000 euro")
    # pagine attese
    dom = D["domanda"]["query"]
    attese = {G.SEZ_ASS, G.PERC_SCH_ASS}
    for v in G.VISTI_ASS:
        if v["query"]:
            sugg = dom.get(v["query"]) or []
            q = v["query"].split("|", 1)[1]
            if not sugg or not any(q in s or s in q for s in sugg):
                errori.append(f"32: {v['id']}: ricerca {q!r} senza suggerimenti salvati, ma con pagina" if v in G.PAG_ASS else f"32: {v['id']}: niente domanda")
            else:
                attese.add(G.perc_ass(v))
    attese = {p for p in attese if not tolta(p)}   # 5/12/2026: le pagine tolte non si generano
    mappa = sitemap_completa()
    trovate = {str(f.parent.relative_to(SITO)) + "/" for f in (SITO / G.SEZ_ASS).rglob("index.html")} | ({G.PERC_SCH_ASS} if (SITO / G.PERC_SCH_ASS / "index.html").exists() else set())
    if trovate != attese:
        errori.append(f"32: pagine diverse dalle attese: in più {sorted(trovate - attese)}, mancanti {sorted(attese - trovate)}")
    frammenti = {html.unescape(v["frammento"]) for v in L.values()}
    for p in sorted(attese & trovate):
        t = leggi(p + "index.html")
        tit = re.search(r"<title>(.*?)</title>", t).group(1)
        if len(html.unescape(tit)) > 70 or str(G.ANNO) not in tit:
            errori.append(f"32: {p}: titolo oltre 70 caratteri o senza l'anno ({tit})")
        if (f"<loc>{G.URL_SITO}/{p}</loc>" not in mappa or f'rel="canonical" href="{G.URL_SITO}/{p}"' not in t) and p not in SFOLTITE_V:
            errori.append(f"32: {p}: fuori dalla sitemap o senza canonical")
        if '"FAQPage"' in t or '"BreadcrumbList"' not in t or "Not immigration or insurance advice." not in t:   # 29/12/2026: niente FAQPage
            errori.append(f"32: {p}: FAQPage presente, BreadcrumbList o avviso mancanti")
        for q in re.findall(r'<q[^>]*class="cit-ass"[^>]*>(.*?)</q>', t, re.S):
            if html.unescape(q) not in frammenti:
                errori.append(f"32: {p}: citazione che non è un frammento ufficiale: {html.unescape(q)[:60]}")
        if "read on " not in t:
            errori.append(f"32: {p}: nessuna data di lettura della fonte")
        for q in G.FAQ_ASS.get(p, []):
            if not dom.get(q):
                errori.append(f"32: {p}: FAQ legata a una ricerca senza suggerimenti salvati ({q})")
    # la pagina di ogni visto cita tutte le sue letture
    for v in G.PAG_ASS:
        if tolta(G.perc_ass(v)):
            continue
        t = html.unescape(leggi(G.perc_ass(v) + "index.html"))
        for k in v["chiavi"]:
            if L[k]["frammento"] not in t:
                errori.append(f"32: {v['id']}: lettura {k} non citata nella pagina")
    sch = html.unescape(leggi(G.PERC_SCH_ASS + "index.html"))
    for k in ("ue_15_1", "ue_15_2", "ue_15_2_dich", "ue_15_3", "ue_15_3_minimo", "ue_15_3_ltv", "ue_15_4", "ue_15_4_terzi", "ue_15_5", "ue_15_6", "ue_15_7", "ue_commissione"):
        if L[k]["frammento"] not in sch:
            errori.append(f"32: pagina Schengen senza la lettura {k}")
    if "€30,000" not in sch or "Article 15" not in sch:
        errori.append("32: pagina Schengen senza €30,000 o senza Article 15")
    # riga "Health insurance" accanto al reddito nelle pagine dei programmi
    for slug, v in G.PROG_ASS.items():
        t = leggi(f"{slug}/index.html")
        # 5/12/2026: se la pagina del visto nella sezione è stata tolta, la riga resta senza link
        if "<strong>Health insurance:</strong>" not in t or (G.SEZ_ASS not in t and not tolta(G.perc_ass(v) if isinstance(v, dict) else f"{G.SEZ_ASS}{slug}/")):
            errori.append(f"32: {slug}: manca la riga Health insurance con il link alla sezione")
    if "schengen-visa-insurance/" not in leggi(G.SEZ + "index.html"):
        errori.append("32: manca il link dalla pagina indice dei rifiuti")
    for v in G.VISTI_ASS:
        if v["viaggio"].startswith("No") and v["box"]:
            errori.append(f"32: {v['id']}: riquadro assicurativo dove la fonte esclude l'assicurazione di viaggio")
    ltr = "" if tolta(G.perc_ass(G.V_ASS["thailand-ltr-visa"])) else html.unescape(leggi(G.perc_ass(G.V_ASS["thailand-ltr-visa"]) + "index.html"))
    if ltr and "travel insurance are not accepted" not in ltr or "hellosafe" in ltr.lower() or "safetywing.com/nomad-insurance?" in ltr:
        errori.append("32: Thailandia LTR: manca la frase del BOI sull'assicurazione di viaggio o c'è un riquadro assicurativo")
    pst = "" if tolta(G.perc_ass(G.V_ASS["portugal-student-visa"])) else leggi(G.perc_ass(G.V_ASS["portugal-student-visa"]) + "index.html")
    if 'id="aff-hs-h"' in pst and pst.index('id="aff-hs-h"') < pst.index("Questions people ask"):
        errori.append("32: Portogallo studio: riquadro HelloSafe prima delle FAQ")
    # HelloSafe: interruttore, link, rel, trasparenza, testo, pagine ammesse; mai nelle pagine dell'esperimento
    hs = A.get("_hellosafe", {})
    acceso = bool(hs.get("attivo"))
    if acceso != G.HS_ATTIVO:
        errori.append("32: interruttore _hellosafe e genera.HS_ATTIVO non coincidono")
    vietate = ("guarantee your visa", "guaranteed visa", "will be accepted", "accepted by every", "approved by the consulate", "embassy-approved",
               "visa-approved", "get your visa", "100% accepted")
    ammesse = {G.SEZ_ASS, G.PERC_SCH_ASS} | {G.perc_ass(v) for v in G.PAG_ASS if v["box"] == "hs"}
    prova = set(prova_hs_v())   # 28/12/2026: pagine Paese dei rifiuti della prova HelloSafe (controllo 51 per link, evento e testo)
    iso_ok = {iso for _, iso in G.RESIDENZE_HS}
    n_link = 0
    for f in SITO.rglob("*.html"):
        rel_p = str(f.parent.relative_to(SITO)) + "/" if f.name == "index.html" else str(f.relative_to(SITO))
        rel_p = "" if rel_p == "./" else rel_p
        t = f.read_text(encoding="utf-8")
        parti = f.relative_to(SITO).parts
        if parti[0] == "visa-refusal-rates" and len(parti) == 3 and rel_p not in prova and ("hellosafe" in t.lower() or "schengen-visa-insurance/" in t or G.SEZ_ASS in t):
            errori.append(f"32: pagina Paese dei rifiuti {rel_p} fuori dalla prova HelloSafe con HelloSafe o link alla sezione")
        if "hellosafe.com" not in t:
            continue
        if not acceso:
            errori.append(f"32: HelloSafe spento ma {rel_p} contiene hellosafe.com")
            continue
        if rel_p not in ammesse | prova:
            errori.append(f"32: link HelloSafe in una pagina non prevista: {rel_p}")
        if "safetywing.com/nomad-insurance?" in t:
            errori.append(f"32: {rel_p}: due riquadri assicurativi (HelloSafe e SafetyWing) nella stessa pagina")
        if G.MON.RIGA_EN not in t or "does not guarantee a visa" not in t:
            errori.append(f"32: {rel_p}: riga di trasparenza o frase sul visto mancante")
        basso = html.unescape(re.sub(r"<[^>]+>", " ", t)).lower()
        for x in vietate:
            if x in basso:
                errori.append(f"32: {rel_p}: promessa vietata ({x})")
        for a in re.finditer(r'<a [^>]*href="(https://hellosafe\.com[^"]*)"[^>]*>', t):
            n_link += 1
            tag, url = a.group(0), html.unescape(a.group(1))
            u = up.urlsplit(url)
            qs = dict(up.parse_qsl(u.query))
            if u.netloc != "hellosafe.com" or not qs.get("ref", "").startswith("wzxn7mck") or qs.get("utm_medium") != "affiliate" or not qs.get("utm_campaign", "").startswith("vic-"):
                errori.append(f"32: {rel_p}: link HelloSafe senza ref=wzxn7mck, utm_medium o utm_campaign vic-: {url}")
            if not re.search(r'rel="sponsored noopener"', tag):
                errori.append(f"32: {rel_p}: link HelloSafe senza rel=\"sponsored noopener\"")
            if rel_p in prova:   # parametri della prova: controllo 51
                continue
            if "countryResidence" in qs and (rel_p != G.PERC_SCH_ASS or qs["countryResidence"] not in iso_ok):
                errori.append(f"32: {rel_p}: countryResidence dove la pagina non sa il Paese del lettore ({qs['countryResidence']})")
            if ("intent" in qs) != (rel_p == G.PERC_SCH_ASS):
                errori.append(f"32: {rel_p}: intent=schengenArea solo sulla pagina Schengen")
    if acceso and n_link < len(G.RESIDENZE_HS) + 2:
        errori.append(f"32: HelloSafe acceso ma solo {n_link} link nel sito")
    note.append(f"HelloSafe {'acceso' if acceso else 'spento'}: {n_link} link")
    # online: 6 frammenti a caso riletti sulle fonti
    if online:
        spec = importlib.util.spec_from_file_location("ass_racc", SITO.parent / "raccolta" / "assicurazione.py")
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        scelte = random.sample(sorted(L), 6)
        cache = {}
        for k in scelte:
            fk = L[k]["fonte"]
            if fk not in cache:
                st, b = R.get(D["fonti"][fk]["url"], tentativi=2)
                cache[fk] = R.testo(b) if st == 200 else None
            if cache[fk] is None:
                note.append(f"{k}: fonte {fk} non raggiungibile ora")
            elif L[k]["frammento"] not in cache[fk]:
                errori.append(f"32: frammento {k} non più presente in {fk}: rileggere la fonte")
        note.append(f"riletti online: {len(scelte)} frammenti")
    return errori, len(trovate), note


# ---------------------------------------------------------------- 39. Riquadro Genki (16/11/2026)
_RE_BOX_GK = re.compile(r'\n?<section class="card aff-r" aria-labelledby="aff-gk-h">.*?</section>', re.S)
# Elenco chiuso: aggiungere una pagina qui solo dopo aver letto che Genki dichiara l'idoneità per quel visto E che la regola ufficiale è
# tra le letture di dati/assicurazione.json. Mai Spagna, Germania, Schengen, Thailandia LTR.
PAGINE_GK_AMMESSE = {"visa-health-insurance/portugal-d8-digital-nomad-visa/": "portugal-d8-digital-nomad-visa", "italy-digital-nomad-visa/": "italy-digital-nomad-visa",
                     "croatia-digital-nomad-visa/": "croatia-digital-nomad-visa", "hungary-white-card/": "hungary-white-card"}
VIETATE_GK = ("germany", "spain", "schengen", "thailand", "portugal-d7", "visa-refusal-rates", "es/", "pt/")


def togli_gk(main):
    """Il <main> senza il riquadro Genki (si controlla al punto 39)."""
    return _RE_BOX_GK.sub("", main)


def controlla_gk(online=True):
    import urllib.parse as up
    import importlib.util
    errori, note = [], []
    A = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    DA = json.loads((SITO.parent / "dati" / "assicurazione.json").read_text(encoding="utf-8"))
    gk = A.get("_genki", {})
    acceso = bool(gk.get("attivo"))
    if acceso != G.GK_ATTIVO:
        errori.append("39: interruttore _genki e genera.GK_ATTIVO non coincidono (link di prodotto non validi?)")
    codice = gk.get("codice", "")
    attesi = {k: f"https://genki.world/products/{k}?with={codice}" for k in ("traveler", "native")}
    if gk and (not re.fullmatch(r"[a-z0-9]{4,30}", codice) or gk.get("url_traveler") != attesi["traveler"] or gk.get("url_native") != attesi["native"]
               or gk.get("url") != f"https://genki.world/with/{codice}"):
        errori.append("39: link Genki dei dati non validi (attesi https://genki.world/with/<codice> e /products/<prodotto>?with=<codice>)")
    if not G.MON.dominio_ammesso("https://genki.world/") or not G.MON.dominio_ammesso("https://guide.genki.world/"):
        errori.append("39: genki.world non è tra i domini ammessi di monetizzazione.json")
    L = gk.get("letture", {})
    pagine = gk.get("pagine", {}) if acceso else {}
    uff = {html.unescape(v["frammento"]) for v in DA["letture"].values()}
    for pp, x in pagine.items():
        if PAGINE_GK_AMMESSE.get(pp) != x.get("visto") or any(pp.startswith(v) or v in pp for v in VIETATE_GK):
            errori.append(f"39: _genki.pagine contiene una pagina fuori dall'elenco chiuso o vietata: {pp}")
        if x.get("lettura") not in L or not x.get("prodotti") or not set(x["prodotti"]) <= {"traveler", "native"}:
            errori.append(f"39: _genki.pagine, {pp}: lettura o prodotti non validi")
        elif not all(("Genki " + p.capitalize()) in L[x["lettura"]]["frammento"] for p in x["prodotti"]):
            errori.append(f"39: {pp}: un prodotto linkato non è nominato nella frase di Genki per quel visto")
        if G.fuori_indice(pp):   # le pagine uscite con lo sfoltimento restano nell'elenco chiuso ma non hanno il riquadro (senza_aff_p, controllo 44)
            errori.append(f"39: {pp} è fuori indice: niente riquadro")
    guida = gk.get("fonti", {}).get("guida", {}).get("url", "")
    vietate = ("per month", "a month", "per year", "from €", "from only", "cheapest", "cheaper", "best ", "recommend", "will be accepted", "accepted by every",
               "approved by", "visa-approved", "official partner", "get your visa", "commission of", "discount", "%", "free ")
    sitemap = sitemap_completa()
    con_box, n_link = set(), 0
    for f in SITO.rglob("*.html"):
        rel_p = str(f.parent.relative_to(SITO)) + "/" if f.name == "index.html" else str(f.relative_to(SITO))
        rel_p = "" if rel_p == "./" else rel_p
        t = f.read_text(encoding="utf-8")
        if "genki" not in t.lower() and 'id="aff-gk-h"' not in t and "cit-gk" not in t:
            continue
        if not acceso:
            errori.append(f"39: Genki spento ma {rel_p} ne contiene il nome, il riquadro o un link")
            continue
        if "widgets.genki.world" in t or re.search(r"<(script|iframe|img)\b[^>]*genki", t, re.I):
            errori.append(f"39: {rel_p}: widget, script, iframe o immagine di Genki (ammessi solo link semplici)")
        if rel_p == "privacy.html":
            if "genki.world" in t:
                errori.append("39: la privacy non deve linkare genki.world")
            continue
        if rel_p == G.SEZ_ASS:   # tabella indice: parole di Genki senza link
            if "genki.world" in t or 'id="aff-gk-h"' in t:
                errori.append("39: la pagina indice non deve avere link a Genki né il riquadro")
            if '<th scope="col">What one insurer says</th>' not in t or "not an official rule, and not our judgement" not in t:
                errori.append("39: pagina indice senza la colonna «What one insurer says» o senza la nota che la spiega")
            celle = re.findall(r'<q class="cit-gk">(.*?)</q>', t, re.S)
            if len(celle) != len(G.BREVE_GK):
                errori.append(f"39: pagina indice: {len(celle)} citazioni di Genki invece di {len(G.BREVE_GK)}")
            for q in celle:
                if not any(html.unescape(q) in v["frammento"] for v in L.values()):
                    errori.append(f"39: pagina indice: citazione di Genki che non è parte di una lettura: {html.unescape(q)[:60]}")
            for vid, (lett, pezzo, _) in G.BREVE_GK.items():
                riga = re.search(rf'<tr id="{vid}-r">.*?</tr>', t, re.S)
                if not riga or html.escape(pezzo) not in riga.group(0) and pezzo not in html.unescape(riga.group(0)):
                    errori.append(f"39: pagina indice: riga {vid} senza le parole di Genki")
            continue
        if rel_p not in pagine:
            errori.append(f"39: Genki nominato o linkato in una pagina non prevista: {rel_p}")
            continue
        con_box.add(rel_p)
        x = pagine[rel_p]
        if f"<loc>{G.URL_SITO}/{rel_p}</loc>" not in sitemap or 'content="noindex' in t:
            errori.append(f"39: {rel_p}: pagina con il riquadro fuori dalla sitemap o noindex")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        box = _RE_BOX_GK.findall(main)
        fuori = _RE_BOX_GK.sub("", main) + t.split('<main id="main">', 1)[0] + t.split("</main>", 1)[1]
        if len(box) != 1 or "genki" in fuori.lower():
            errori.append(f"39: {rel_p}: riquadro assente o doppio, o Genki nominato fuori dal riquadro")
            continue
        if "hellosafe.com" in t or "safetywing.com/nomad-insurance?" in t or 'id="aff-ot-h"' in t or 'id="aff-sw-h"' in t or 'id="aff-hs-h"' in t:
            errori.append(f"39: {rel_p}: due riquadri assicurativi nella stessa pagina")
        b = box[0]
        tag = re.findall(r"<a\b[^>]*>", b)
        link = [html.unescape(re.search(r'href="([^"]*)"', a).group(1)) for a in tag]
        gk_link = [(u, a) for u, a in zip(link, tag) if "genki" in u]
        n_link += len(gk_link)
        attesi_p = [guida] + [attesi[p] for p in x["prodotti"]]
        if sorted(u for u, _ in gk_link) != sorted(attesi_p):
            errori.append(f"39: {rel_p}: link a Genki diversi dagli attesi (guida citata + prodotti dei dati): {[u for u, _ in gk_link]}")
        for u, a in gk_link:
            if 'rel="sponsored nofollow noopener"' not in a or 'target="_blank"' not in a:
                errori.append(f"39: {rel_p}: link Genki senza rel=\"sponsored nofollow noopener\" o target ({u})")
        for u, a in zip(link, tag):
            if "genki" not in u and ("sponsored" in a or up.urlsplit(u).netloc not in {up.urlsplit(v["url"]).netloc for v in DA["fonti"].values()} | {up.urlsplit(v.get("pubblico") or v["url"]).netloc for v in DA["fonti"].values()}):
                errori.append(f"39: {rel_p}: nel riquadro un link che non è né di Genki né una fonte ufficiale ({u})")
        tb = html.unescape(re.sub(r"<[^>]+>", " ", b))
        tb1 = re.sub(r"\s+", " ", tb)
        if '<span class="aff-tag">Affiliate</span>' not in b or G.MON.RIGA_EN not in tb1:
            errori.append(f"39: {rel_p}: riquadro senza etichetta Affiliate o riga di trasparenza")
        for frase in ("The official rule comes first.", "What the insurer says.", "We have not checked any Genki policy against a consulate's requirements",
                      "check with the consulate or immigration office where you apply before you buy", "Buying insurance does not guarantee a visa: the consulate decides.",
                      "Prices and conditions are on Genki's website.", "read on "):
            if frase not in tb1:
                errori.append(f"39: {rel_p}: riquadro senza la frase «{frase}»")
        cit = [html.unescape(q) for q in re.findall(r'<q class="cit-gk">(.*?)</q>', b, re.S)]
        for q in cit:
            if q not in {v["frammento"] for v in L.values()}:
                errori.append(f"39: {rel_p}: citazione di Genki che non è una lettura salvata: {q[:60]}")
        for k in (x["lettura"], "avvertenza", "native_limiti"):
            if L.get(k, {}).get("frammento") not in cit:
                errori.append(f"39: {rel_p}: il riquadro non riporta la lettura {k}")
        cit_uff = [html.unescape(q) for q in re.findall(r'<q[^>]*class="cit-ass"[^>]*>(.*?)</q>', b, re.S)]
        attese_uff = [DA["letture"][k]["frammento"] for k in G.V_ASS[x["visto"]]["chiavi"]]
        if not cit_uff or any(q not in uff for q in cit_uff) or cit_uff[0] not in attese_uff or '<p class="fonte">Source' not in b:
            errori.append(f"39: {rel_p}: il riquadro non riporta le parole ufficiali del visto (frammenti di assicurazione.json) con la fonte")
        elif b.index('class="cit-ass"') > b.index("What the insurer says.") or b.index('<p class="fonte">Source') > b.index("What the insurer says.") \
                or b.index("What the insurer says.") > b.index('class="btn"'):
            errori.append(f"39: {rel_p}: nel riquadro la regola ufficiale deve venire prima della frase di Genki e del pulsante")
        senza_cit = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<q\b.*?</q>", " ", b, flags=re.S))).lower()
        for v in vietate:
            if v in senza_cit:
                errori.append(f"39: {rel_p}: parola vietata nel riquadro ({v.strip()})")
        if re.search(r"[€$£]\s?\d[\d.,]*\s*(?:per|a|/|each)\s*(?:month|year|week|day)", tb1, re.I) or re.search(r"\b(?:costs?|price[sd]?|from)\s+[€$£]\s?\d", tb1, re.I):
            errori.append(f"39: {rel_p}: prezzo nel riquadro")
        i_box = main.index('id="aff-gk-h"')
        if rel_p.startswith(G.SEZ_ASS):
            if not main.index("What the official source says") < i_box < main.index("Questions people ask"):
                errori.append(f"39: {rel_p}: il riquadro non è tra le parole ufficiali e le FAQ")
        elif not main.index("<strong>Health insurance:</strong>") < i_box < main.index("<h2>Official sources</h2>"):
            errori.append(f"39: {rel_p}: il riquadro non è dopo la riga Health insurance e prima delle fonti ufficiali")
    if acceso and con_box != {p for p in pagine if not tolta(p) and not senza_aff_p(p)}:
        errori.append(f"39: Genki acceso ma riquadro in {sorted(con_box)} invece di {sorted(pagine)}")
    # pagine vietate: box_gk() vuoto qualunque cosa dicano i dati
    for p in ("spain-digital-nomad-visa/", "spain-non-lucrative-visa/", "germany-eu-blue-card/", "portugal-d7-visa/", "portugal-d8-digital-nomad-visa/",
              f"{G.SEZ_ASS}portugal-d7-visa/", f"{G.SEZ_ASS}thailand-ltr-visa/", f"{G.SEZ_ASS}germany-eu-blue-card/", G.PERC_SCH_ASS, G.SEZ_ASS, G.SEZ_ASS_DE,
              f"{G.SEZ_ASS_DE}private-or-public/"):
        if G.box_gk(p):
            errori.append(f"39: box_gk() non vuoto per una pagina vietata o non prevista ({p})")
    priv = leggi("privacy.html")
    if ("Genki" in priv) != acceso or (acceso and "Affiliate links to Genki" not in priv):
        errori.append("39: privacy non coerente con l'interruttore Genki")
    note.append(f"Genki {'acceso' if acceso else 'spento'}: {len(con_box)} pagine con il riquadro, {n_link} link")
    if online and acceso:
        spec = importlib.util.spec_from_file_location("ass_racc_gk", SITO.parent / "raccolta" / "assicurazione.py")
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        cache = {}
        riletti = 0
        for k, v in L.items():
            fk = v["fonte"]
            if fk not in cache:
                st, body = R.get(gk["fonti"][fk]["url"], tentativi=2)
                cache[fk] = R.testo(body) if st == 200 else None
            if cache[fk] is None:
                AVVISI.append(("39", f"fonte Genki {fk} non raggiungibile ora: lettura {k} non riletta"))
            elif R.norm(v["frammento"]) not in cache[fk]:
                errori.append(f"39: la frase di Genki {k} non è più nella pagina {gk['fonti'][fk]['url']}: rileggere la guida e aggiornare o spegnere il riquadro")
            else:
                riletti += 1
        note.append(f"frasi di Genki rilette online: {riletti} su {len(L)}")
        for k, u in attesi.items():
            st, _ = R.get(u, tentativi=2)
            if st != 200:
                AVVISI.append(("39", f"link Genki {k} risponde {st}"))
        note.append("link di prodotto provati online")
    return errori, len(con_box), note


# ---------------------------------------------------------------- 33. Titoli e descrizioni delle 210 pagine dell'11/11/2026
STATI_CER_33 = ("new-south-wales", "victoria", "queensland", "western-australia", "south-australia", "tasmania", "northern-territory")
LIVELLI_SELT_33 = ("a1-english-test-spouse-visa", "a2-english-test-spouse-visa-extension", "b1-english-test-citizenship", "b2-english-test-ilr")


def controlla_meta_nuove():
    """33 (rifiniture della revisione dell'11/11/2026): le pagine aggiunte l'11/11/2026 nelle sezioni cerimonie australiane (7 per Stato e
    i 35 council con 2 suggerimenti), UK visa English tests (4 per livello) e Who moved where (hub e coppie delle 10 nazionalità nuove):
    210 pagine, tutte in sitemap; <title> ≤ 65 e meta description ≤ 160 caratteri (dopo l'unescape), nessuna parola tagliata (niente "…",
    descrizione chiusa da un punto, titolo senza spazio o segno finale), titoli e descrizioni diversi tra le pagine."""
    errori = []
    sitemap = sitemap_completa()
    pagine = [f"uk-english-test/{k}/" for k in LIVELLI_SELT_33]
    pagine += [f"australian-citizenship-ceremony-wait-times/{k}/" for k in STATI_CER_33]
    pagine += [f"australian-citizenship-ceremony-wait-times/{G.SLUG_CER[c]}/" for c in sorted(G.CER_NUOVI_11_11)]
    for c in G.NAZ_TR_11_11:
        cart = SITO / "moved-to" / G.NAZ_TR[c][0]
        pagine += sorted(f"{f.parent.relative_to(SITO).as_posix()}/" for f in cart.rglob("index.html"))
    # 5/12/2026: le 210 pagine dell'11/11 meno quelle tolte dal sito (dati/rimozione.json); si controllano quelle rimaste
    pagine += sorted(p for p in TOLTE_V if any(p.startswith(f"moved-to/{G.NAZ_TR[c][0]}/") for c in G.NAZ_TR_11_11))
    if len(pagine) != 210 or len(set(pagine)) != 210:
        errori.append(f"33: {len(set(pagine))} pagine dell'11/11/2026 invece di 210")
    pagine = [p for p in pagine if not tolta(p)]
    visti_t, visti_d = {}, {}
    for pp in pagine:
        f = SITO / pp / "index.html"
        if not f.exists():
            errori.append(f"33: {pp} mancante")
            continue
        if f"<loc>{G.URL_SITO}/{pp}</loc>" not in sitemap and not fuori_indice(pp):   # pagine fuori indice: controllo 34
            errori.append(f"33: {pp} non in sitemap")
        t = f.read_text(encoding="utf-8")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t, re.S).group(1))
        d = html.unescape(re.search(r'<meta name="description" content="(.*?)">', t, re.S).group(1))
        if len(tit) > 65:
            errori.append(f"33: titolo oltre 65 caratteri ({len(tit)}) in {pp}: {tit!r}")
        if len(d) > 160:
            errori.append(f"33: descrizione oltre 160 caratteri ({len(d)}) in {pp}: {d!r}")
        if "…" in tit + d or "..." in tit + d or not d.endswith(".") or tit != tit.strip() or re.search(r"[\s,;:(–-]$", tit):
            errori.append(f"33: titolo o descrizione tagliati in {pp}: {tit!r} / {d!r}")
        if len(d) < 70:
            errori.append(f"33: descrizione troppo corta ({len(d)}) in {pp}")
        if tit in visti_t or d in visti_d:
            errori.append(f"33: titolo o descrizione uguali a quelli di {visti_t.get(tit) or visti_d.get(d)} in {pp}")
        visti_t[tit], visti_d[d] = pp, pp
    return errori, len(pagine)


_RE_BOX_AL = re.compile(r'\n?<section class="card aff-r" aria-labelledby="aff-al-h">.*?</section>', re.S)


def togli_al(main):
    """Il <main> senza il riquadro AnchorLess: i controlli delle sezioni (22 Study in Italy, 23 flat tax) restano quelli di prima,
    il riquadro si controlla al punto 35."""
    return _RE_BOX_AL.sub("", main)


def _norm_al(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("’", "'").replace(" ", " ")
    return re.sub(r"\s+", " ", s)


def controlla_al(online=True):
    """35 (12/11/2026): riquadro AnchorLess «Get your codice fiscale from abroad» (interruttore _anchorless in dati/affiliati.json).
    Pagine attese ricalcolate qui (programma e pagina Paese dell'Italia, tutte le pagine di Study in Italy, le 2 della flat tax del 7%,
    nessuna fuori indice) e uguali a genera.pagine_al(); con l'interruttore acceso il riquadro c'è solo lì, una volta, con un solo link
    a anchorless.io = URL dei dati (https, host anchorless.io, ?via=massimiliano e nient'altro), rel="sponsored noopener", etichetta
    Affiliate, riga di trasparenza, vie ufficiali con il link all'Agenzia delle Entrate e la data, codice MASSIMILIANO descritto come
    «5% off», nessun prezzo né promessa; la parola AnchorLess altrove solo nella privacy; mai in pagine fuori indice, dell'esperimento A/B
    o es/pt; dominio in monetizzazione.json. Con l'interruttore spento nessuna traccia di AnchorLess nel sito (e box_al() vuoto).
    Online: frammenti dell'Agenzia delle Entrate e della pagina AnchorLess riletti. Ritorna (errori, pagine con il riquadro, riletti)."""
    import urllib.parse as up
    errori, riletti = [], []
    A = json.loads((G.DATI / "affiliati.json").read_text(encoding="utf-8"))
    al = A.get("_anchorless", {})
    url = al.get("url", "")
    acceso = bool(al.get("attivo"))
    if acceso != G.AL_ATTIVO:
        errori.append("35: interruttore _anchorless e genera.AL_ATTIVO non coincidono (url non valido?)")
    u = up.urlsplit(url)
    if url and (u.scheme != "https" or u.netloc != "anchorless.io" or up.parse_qs(u.query) != {"via": ["massimiliano"]} or u.fragment):
        errori.append(f"35: link AnchorLess dei dati non valido (atteso https://anchorless.io/<pagina>?via=massimiliano): {url}")
    if al.get("codice_sconto") != "MASSIMILIANO" or al.get("sconto_cliente") != "5 %":
        errori.append("35: codice sconto o sconto dei dati diversi da MASSIMILIANO / 5 %")
    if not G.MON.dominio_ammesso(url or "https://anchorless.io/"):
        errori.append("35: anchorless.io non è tra i domini ammessi di monetizzazione.json")
    # pagine attese, ricalcolate qui
    attese = {f"{p['slug']}/" for p in G.PROG if p["paese_slug"] == "italy"} | {"country/italy/"}
    attese |= {f.parent.relative_to(SITO).as_posix() + "/" for f in (SITO / "study-in-italy").rglob("index.html")}
    attese |= {"italy-7-percent-flat-tax/", "italy-7-percent-flat-tax/regions/"}
    attese = {p for p in attese if not G.fuori_indice(p)}
    attese |= {p for p in TOLTE_2_V if p.startswith("study-in-italy/")}   # 26/12/2026: tolte, contano tra le 19 (controllo 44)
    n_base35 = len(attese)
    if attese != set(G.pagine_al()):
        errori.append(f"35: pagine del riquadro diverse da genera.pagine_al(): {sorted(attese ^ set(G.pagine_al()))}")
    attese = {p for p in attese if not tolta(p)}   # 5/12/2026: le pagine tolte dal sito non ci sono più
    if n_base35 != 19:
        errori.append(f"35: attese 19 pagine con il riquadro (1 programma, 1 Paese, 15 Study in Italy, 2 flat tax), trovate {n_base35}")
    sitemap = sitemap_completa()
    vietate = ("guarantee", "will be approved", "you will get", "100%", "official partner", "approved by", "best ", "cheapest", "fastest")
    con_box = set()
    for f in SITO.rglob("*.html"):
        rel_p = str(f.parent.relative_to(SITO)) + "/" if f.name == "index.html" else str(f.relative_to(SITO))
        rel_p = "" if rel_p == "./" else rel_p
        t = f.read_text(encoding="utf-8")
        basso = t.lower()
        if "anchorless" not in basso:
            continue
        if not acceso:
            errori.append(f"35: AnchorLess spento ma {rel_p} lo nomina")
            continue
        if rel_p == "privacy.html":
            if "anchorless.io" in basso:
                errori.append("35: la privacy non deve linkare anchorless.io")
            continue
        if rel_p not in attese:
            errori.append(f"35: AnchorLess in una pagina non prevista: {rel_p}")
            continue
        con_box.add(rel_p)
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        box = _RE_BOX_AL.findall(main)
        if len(box) != 1 or "anchorless" in _RE_BOX_AL.sub("", main).lower() or "anchorless" in (t.split('<main id="main">', 1)[0] + t.split("</main>", 1)[1]).lower():
            errori.append(f"35: {rel_p}: AnchorLess fuori dal riquadro, o riquadro assente o doppio")
            continue
        b = box[0]
        link = re.findall(r'<a [^>]*href="(https?://(?:[\w-]+\.)?anchorless\.io[^"]*)"[^>]*>', b)
        tag = re.findall(r'<a [^>]*href="https?://(?:[\w-]+\.)?anchorless\.io[^"]*"[^>]*>', b)
        if len(link) != 1 or html.unescape(link[0]) != url:
            errori.append(f"35: {rel_p}: link AnchorLess assente, doppio o diverso dai dati ({link})")
        elif 'rel="sponsored noopener"' not in tag[0] or 'target="_blank"' not in tag[0]:
            errori.append(f"35: {rel_p}: link AnchorLess senza rel=\"sponsored noopener\" o target")
        tb = _norm_al(b)
        for x in (G.MON.RIGA_EN, "Affiliate", "AnchorLess is a paid service", "With the code MASSIMILIANO you get 5% off.",
                  "ask the Italian consulate in your country", "police headquarters (Questura)", "by appointment, in person",
                  f"read on {G.data_lunga(G.F_AL['letto_il'])}", "you need a valid passport and a valid Italian visa",
                  "does not change the decision on your visa or permit", "does not make you an Italian tax resident"):
            if x not in tb:
                errori.append(f"35: {rel_p}: manca {x!r} nel riquadro")
        if f'<a href="{html.escape(G.F_AL["url"])}" rel="noopener">' not in b:
            errori.append(f"35: {rel_p}: manca il link alla pagina dell'Agenzia delle Entrate")
        if re.findall(r"\d+\s?%", tb) != ["5%"] or re.search(r"[€$£]|\b(EUR|USD)\b|\d+\s?(euro|dollars?)\b", tb):
            errori.append(f"35: {rel_p}: prezzo o percentuale non prevista nel riquadro")
        for x in vietate:
            if x in tb.lower():
                errori.append(f"35: {rel_p}: parola vietata nel riquadro ({x!r})")
        if fuori_indice(rel_p) or 'name="robots" content="noindex' in t or f"<loc>{G.URL_SITO}/{rel_p}</loc>" not in sitemap:
            errori.append(f"35: {rel_p}: riquadro in una pagina fuori indice o fuori sitemap")
        if main.find('id="aff-al-h"') < main.find("<h2"):
            errori.append(f"35: {rel_p}: riquadro prima delle informazioni della pagina")
    if acceso and con_box != {p for p in attese if not senza_aff_p(p) and not aff_tolto(p, "aff-al-h")}:   # 29/12/2026: aff_tolto (tetto del 30%)
        errori.append(f"35: riquadro mancante in {sorted(attese - con_box)}")
    priv = (SITO / "privacy.html").read_text(encoding="utf-8")
    if acceso != ("Affiliate links to AnchorLess" in priv):
        errori.append("35: paragrafo AnchorLess della privacy non coerente con l'interruttore")
    # interruttore spento: il riquadro sparisce; pagina non prevista: vuoto
    vecchio = G.AL_ATTIVO
    try:
        G.AL_ATTIVO = False
        if any(G.box_al(p) for p in attese):
            errori.append("35: con l'interruttore spento box_al() non è vuoto")
    finally:
        G.AL_ATTIVO = vecchio
    for p in ("", "spain-digital-nomad-visa/", "visa-refusal-rates/schengen/italy/", "schengen-visa-from-uk/italy/", "es/visados/visa-de-estudiante-italia-para-peruanos/"):
        if G.box_al(p):
            errori.append(f"35: box_al() non vuoto per una pagina non prevista ({p})")
    # online: frammenti delle due fonti
    if online and acceso:
        for nome, u_, fr in (("Agenzia delle Entrate", G.F_AL["url"], G.F_AL["frammenti"]),
                             ("AnchorLess", url.split("?")[0], al.get("frammenti_anchorless", []))):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(u_, headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}), timeout=60).read().decode("utf-8", "replace")
            except Exception as e:  # noqa: BLE001
                avviso(35, f"{nome}: {u_} non letto ({e}); ultima lettura buona {al.get('letto_il')}")
                continue
            if pagina_di_blocco(raw):
                avviso(35, f"{nome}: pagina di blocco su {u_}; ultima lettura buona {al.get('letto_il')}")
                continue
            tr = _norm_al(re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S | re.I))
            for x in fr:
                if _norm_al(x) not in tr:
                    errori.append(f"35: {nome}: frammento non più presente ({x[:60]}…)")
                else:
                    riletti.append(x)
    return errori, len(con_box), len(riletti)


_RE_BOX_WISE = re.compile(r'\n?<section class="card aff-r" aria-labelledby="aff-wise-h">.*?</section>', re.S)


def togli_wise(main):
    """Il <main> senza il riquadro Wise: i controlli delle sezioni (18 DTV, 21 Messico, 22 Study in Italy) restano quelli di prima,
    il riquadro si controlla al punto 36."""
    return _RE_BOX_WISE.sub("", main)


def controlla_wise(online=True):
    """36 (13/11/2026): riquadro Wise «Moving money for your visa?» (interruttore _wise in dati/affiliati.json, Partnerize).
    Pagine attese ricalcolate qui dai file del sito e dalla sitemap (17 calcolatori, tabella dei nomadi digitali, DTV indice + proof of
    funds + requirements, Mexico residency tranne fees, Who moved where: pagine delle nazionalità e coppie in indice, Study in Italy
    student-visa-funds), solo pagine inglesi in sitemap e senza noindex, uguali a genera.in_wise(); con l'interruttore acceso il riquadro
    c'è solo lì, una volta, con un solo link = URL dei dati (https://wise.prf.hn/click/camref:<camref>, niente altro), rel="sponsored
    nofollow noopener", target _blank, etichetta Affiliate, riga di trasparenza, rimando a Wise per commissioni e cambi, frase sul
    visto e sugli estratti conto, nessuna cifra, valuta o percentuale, nessuna promessa; prf.hn mai fuori dal riquadro (né in pagine
    fuori indice, dell'esperimento A/B o es/pt); privacy coerente; con l'interruttore spento nessuna traccia. Online: il link risponde
    302 verso wise.com con l'ID partner. Ritorna (errori, pagine con il riquadro, esito online)."""
    import urllib.parse as up
    errori, esito = [], "saltato"
    A = json.loads((G.DATI / "affiliati.json").read_text(encoding="utf-8"))
    w = A.get("_wise", {})
    url, camref = w.get("url", ""), w.get("camref", "")
    acceso = bool(w.get("attivo"))
    if acceso != G.WISE_ATTIVO:
        errori.append("36: interruttore _wise e genera.WISE_ATTIVO non coincidono (url non valido?)")
    u = up.urlsplit(url)
    if url and (u.scheme != "https" or u.netloc != "wise.prf.hn" or u.path != f"/click/camref:{camref}" or not camref or u.query or u.fragment):
        errori.append(f"36: link Wise dei dati non valido (atteso https://wise.prf.hn/click/camref:<camref>): {url}")
    if not G.MON.dominio_ammesso(url or "https://wise.prf.hn/"):
        errori.append("36: wise.prf.hn non è tra i domini ammessi di monetizzazione.json (prf.hn)")
    if G.MON.dominio_ammesso("https://wise.com/"):
        errori.append("36: wise.com è tra i domini di affiliazione: le fonti ufficiali di Wise diventerebbero link affiliati")
    sitemap = sitemap_completa()

    def in_sitemap(p):
        return f"<loc>{G.URL_SITO}/{p}</loc>" in sitemap

    def cartelle(sez, profondita):
        base = SITO / sez
        return {f.parent.relative_to(SITO).as_posix() + "/" for f in base.glob("/".join(["*"] * profondita) + "/index.html")}

    attese = {f"{p['slug']}/" for p in G.PROG} | {"digital-nomad-visa-income-requirements/"}
    attese |= {"thailand-dtv-visa/", "thailand-dtv-visa/proof-of-funds/", "thailand-dtv-visa/requirements/"}
    attese |= ({"mexico-residency/"} | cartelle("mexico-residency", 1)) - {"mexico-residency/fees/"}
    attese |= cartelle("moved-to", 1) | cartelle("moved-to", 2)
    attese |= {"study-in-italy/student-visa-funds/"}
    attese = {p for p in attese if in_sitemap(p) and p not in RIENTRATE_V}   # 5/12/2026: le pagine rientrate in indice non hanno riquadri
    if attese != {p for p in attese if G.in_wise(p)} or any(G.in_wise(p) for p in cartelle("moved-to", 2) - attese - SOTTILI_V):
        errori.append(f"36: pagine del riquadro diverse da genera.in_wise(): {sorted(p for p in attese if not G.in_wise(p))[:5]}")
    n_tr = len({p for p in attese if p.startswith("moved-to/")})
    n_t36 = sum(1 for p in TOLTE_2_V if p.startswith("moved-to/") or p.startswith("mexico-residency/") and p != "mexico-residency/fees/")   # 26/12/2026
    if len(attese) + n_t36 < 100 or n_tr + sum(1 for p in TOLTE_2_V if p.startswith("moved-to/")) < 80:
        errori.append(f"36: troppo poche pagine attese per il riquadro ({len(attese)}, Who moved where {n_tr})")
    attese = {p for p in attese if not aff_tolto(p, "aff-wise-h")}   # 5/12/2026, V5: non su «Who moved where» né sotto 200 parole proprie
    if not 15 <= len(attese) <= 40:
        errori.append(f"36: pagine attese per il riquadro dopo la regola V5: {len(attese)} (attese tra 15 e 40)")
    vietate = ("guarantee", "will be approved", "you will get", "cheapest", "cheaper", "best ", "fastest", "save money", "no fees", "free",
               "real exchange rate", "mid-market", "official partner", "recommended by")
    con_box = set()
    for f in SITO.rglob("*.html"):
        rel_p = str(f.parent.relative_to(SITO)) + "/" if f.name == "index.html" else str(f.relative_to(SITO))
        rel_p = "" if rel_p == "./" else rel_p
        t = f.read_text(encoding="utf-8")
        if "prf.hn" not in t and 'id="aff-wise-h"' not in t:
            continue
        if not acceso:
            errori.append(f"36: Wise spento ma {rel_p} ha il link o il riquadro")
            continue
        if rel_p not in attese:
            errori.append(f"36: riquadro o link Wise in una pagina non prevista: {rel_p}")
            continue
        con_box.add(rel_p)
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        box = _RE_BOX_WISE.findall(main)
        fuori = _RE_BOX_WISE.sub("", main) + t.split('<main id="main">', 1)[0] + t.split("</main>", 1)[1]
        if len(box) != 1 or "prf.hn" in fuori:
            errori.append(f"36: {rel_p}: link Wise fuori dal riquadro, o riquadro assente o doppio")
            continue
        b = box[0]
        tag = re.findall(r'<a [^>]*href="https?://[^"]*prf\.hn[^"]*"[^>]*>', b)
        link = [html.unescape(re.search(r'href="([^"]*)"', x).group(1)) for x in tag]
        if len(link) != 1 or link[0] != url:
            errori.append(f"36: {rel_p}: link Wise assente, doppio o diverso dai dati ({link})")
        elif 'rel="sponsored nofollow noopener"' not in tag[0] or 'target="_blank"' not in tag[0]:
            errori.append(f"36: {rel_p}: link Wise senza rel=\"sponsored nofollow noopener\" o target")
        if len(re.findall(r"<a\b", b)) != 1:
            errori.append(f"36: {rel_p}: altri link nel riquadro Wise")
        tb = _norm_al(b)
        for x in (G.MON.RIGA_EN, "Affiliate", G.TITOLO_WISE, "Wise is a money transfer service",
                  "Its fees and exchange rates are on its own website", "Official fees and exchange rates are on Wise's website.",
                  "Sending money with Wise does not change the decision on your visa",
                  "we have not checked whether a consulate accepts Wise statements as proof of funds",
                  "the consulate or immigration office decides which bank documents it accepts"):
            if x not in tb:
                errori.append(f"36: {rel_p}: manca {x!r} nel riquadro")
        if re.search(r"\d|[€$£%]|\b(EUR|USD|GBP)\b", tb):
            errori.append(f"36: {rel_p}: cifra, valuta o percentuale nel riquadro (niente prezzi né tassi)")
        for x in vietate:
            if x in tb.lower():
                errori.append(f"36: {rel_p}: parola vietata nel riquadro ({x!r})")
        if (fuori_indice(rel_p) or 'name="robots" content="noindex' in t or not in_sitemap(rel_p) or not t.startswith("<!DOCTYPE html>\n<html lang=\"en\"")):
            errori.append(f"36: {rel_p}: riquadro in una pagina fuori indice, fuori sitemap o non inglese")
        if rel_p.startswith(("visa-refusal-rates/", "es/", "pt/")):
            errori.append(f"36: {rel_p}: riquadro in una sezione vietata (esperimento A/B o es/pt)")
        if main.find('id="aff-wise-h"') < main.find("<h2"):
            errori.append(f"36: {rel_p}: riquadro prima delle informazioni della pagina")
    if acceso and con_box != {p for p in attese if not senza_aff_p(p) and not aff_tolto(p, "aff-al-h")}:   # 29/12/2026: aff_tolto (tetto del 30%)
        errori.append(f"36: riquadro mancante in {sorted(attese - con_box)[:5]}")
    priv = (SITO / "privacy.html").read_text(encoding="utf-8")
    if acceso != ("Affiliate links to Wise" in priv):
        errori.append("36: paragrafo Wise della privacy non coerente con l'interruttore")
    # interruttore spento: box_wise() vuoto; pagine non previste: vuoto
    vecchio = G.WISE_ATTIVO
    try:
        G.WISE_ATTIVO = False
        if any(G.box_wise(p) for p in attese):
            errori.append("36: con l'interruttore spento box_wise() non è vuoto")
    finally:
        G.WISE_ATTIVO = vecchio
    fuori_i = sorted(p for p in TOLTE_V | RIENTRATE_V if p.startswith("moved-to/") and p.count("/") == 3)   # 5/12/2026: coppie tolte o rientrate
    for p in ["", "moved-to/", "mexico-residency/fees/", "thailand-dtv-visa/fee/", "thailand-dtv-visa/london/", "visa-refusal-rates/india/",
              "visa-refusal-rates/", "study-in-italy/", "work-visa-salary-thresholds/", "es/visados/visa-de-estudiante-italia-para-peruanos/"] + fuori_i[:3]:
        if G.box_wise(p):
            errori.append(f"36: box_wise() non vuoto per una pagina non prevista ({p})")
    if not fuori_i:
        errori.append("36: nessuna coppia di Who moved where fuori indice trovata per la prova")
    # online: il link risponde 302 verso wise.com con l'ID partner (senza seguire il rinvio)
    if online and acceso:
        class _NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        try:
            r = urllib.request.build_opener(_NoRedirect).open(urllib.request.Request(url, headers={"User-Agent": "Python-urllib/3 (client semplice, nessun browser)"}), timeout=60)
            codice, dove = r.status, r.headers.get("Location", "")
        except urllib.error.HTTPError as e:
            codice, dove = e.code, e.headers.get("Location", "")
        except Exception as e:  # noqa: BLE001
            codice, dove = None, ""
            avviso(36, f"link Wise non letto ({e}); ultima prova buona {w.get('attivo_dal')}")
        if codice is not None:
            h = up.urlsplit(dove)
            if codice not in (301, 302, 303, 307) or not (h.hostname or "").endswith("wise.com") or "partnerID=" not in h.query:
                errori.append(f"36: il link Wise non rimanda a wise.com con l'ID partner (HTTP {codice}, {h.hostname})")
            else:
                esito = f"HTTP {codice} verso {h.hostname}"
    return errori, len(con_box), esito


# 37 (13/11/2026): tag di Grow by Mediavine come dato da publishers.grow.me, copiato qui a mano (non da genera.py) per accorgersi di modifiche.
GROW_ID_ATTESO = "U2l0ZTo2Yjk2NzU3Yi01ODVlLTQ1ZTMtYWYwYi1hMTM2OWJlY2NlNmU="
TAG_GROW = ('<script data-grow-initializer="">!(function(){window.growMe||((window.growMe=function(e){window.growMe._.push(e);}),(window.growMe._=[]));'
            'var e=document.createElement("script");(e.type="text/javascript"),(e.src="https://faves.grow.me/main.js"),(e.defer=!0),'
            'e.setAttribute("data-grow-faves-site-id","U2l0ZTo2Yjk2NzU3Yi01ODVlLTQ1ZTMtYWYwYi1hMTM2OWJlY2NlNmU=");'
            'var t=document.getElementsByTagName("script")[0];t.parentNode.insertBefore(e,t);})();</script>')


def controlla_grow(online=True):
    """37: Grow by Mediavine in ogni pagina. Ritorna (errori, pagine con il tag, conteggi {indice, noindex, en, es, pt}, esito online)."""
    import base64
    errori, n, conti, esito = [], 0, {"indice": 0, "noindex": 0, "en": 0, "es": 0, "pt": 0}, "saltato (--offline)"
    attivo = G.GROW_ATTIVO
    if G.GROW_SITE_ID != GROW_ID_ATTESO:
        errori.append(f"37: GROW_SITE_ID di genera.py ({G.GROW_SITE_ID}) diverso da quello del tag ufficiale")
    if G.GROW_TAG != TAG_GROW:
        errori.append("37: genera.GROW_TAG non è il tag ufficiale di Grow copiato com'è")
    try:
        if not re.fullmatch(r"Site:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", base64.b64decode(GROW_ID_ATTESO).decode()):
            errori.append("37: l'ID del sito Grow non è il base64 di 'Site:<uuid>'")
    except ValueError:
        errori.append("37: l'ID del sito Grow non è base64")
    pagine = sorted(SITO.rglob("*.html"))
    for f in pagine:
        r = f.relative_to(SITO).as_posix()
        t = f.read_text(encoding="utf-8")
        if not attivo:
            if "grow.me" in t or "data-grow" in t:
                errori.append(f"37: {r}: traccia di Grow con GROW_ATTIVO spento")
            continue
        fine = t.find("</head>")
        testa = t[:fine] if fine >= 0 else ""
        if t.count(TAG_GROW) != 1 or testa.count(TAG_GROW) != 1:
            errori.append(f"37: {r}: tag Grow {t.count(TAG_GROW)} volte ({testa.count(TAG_GROW)} nel <head>), atteso 1 nel <head>")
            continue
        resto = t.replace(TAG_GROW, "", 1)
        # la privacy nomina grow.me nel testo; altrove nessun riferimento, e in nessuna pagina un secondo script o un altro ID
        if ("grow.me" in resto and r != "privacy.html") or "faves.grow.me" in resto or "data-grow" in resto or GROW_ID_ATTESO in resto:
            errori.append(f"37: {r}: altri riferimenti a Grow fuori dal tag ufficiale")
        ids = re.findall(r'data-grow-faves-site-id","([^"]*)"', t)
        if ids != [GROW_ID_ATTESO]:
            errori.append(f"37: {r}: ID del sito Grow {ids}")
        if not testa.lstrip().lower().startswith(("<!doctype html", "<html")) or testa.find("<head>") < 0 or testa.find("<head>") > testa.find(TAG_GROW):
            errori.append(f"37: {r}: tag Grow fuori dal <head>")
        n += 1
        conti["noindex" if 'name="robots" content="noindex' in testa else "indice"] += 1
        m = re.search(r'<html lang="(\w+)"', t)
        lingua = m.group(1) if m else "?"
        conti[lingua] = conti.get(lingua, 0) + 1
    if attivo and n != len(pagine):
        errori.append(f"37: tag Grow in {n} pagine su {len(pagine)}")
    priv = (SITO / "privacy.html").read_text(encoding="utf-8")
    vis = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", priv)))
    if attivo:
        for x in ("Grow by Mediavine", "Mediavine, Inc.", "bookmark", "save", "measure our audience", "cookies"):
            if x not in vis:
                errori.append(f"37: privacy senza «{x}» nel paragrafo su Grow")
        if f'href="{G.GROW_PRIVACY_URL}"' not in priv or not G.GROW_PRIVACY_URL.startswith("https://www.mediavine.com/"):
            errori.append(f"37: privacy senza il link all'informativa di Mediavine ({G.GROW_PRIVACY_URL})")
    elif "Grow" in vis or "Mediavine" in vis:
        errori.append("37: privacy cita Grow/Mediavine con GROW_ATTIVO spento")
    if attivo and online:
        try:
            req = urllib.request.Request("https://faves.grow.me/main.js", headers={"User-Agent": "Python-urllib/3 (verifica sito)"})
            with urllib.request.urlopen(req, timeout=30) as risp:
                js = risp.read().decode("utf-8", "replace")
            if "data-grow-faves-site-id" not in js:
                errori.append("37: faves.grow.me/main.js non legge più data-grow-faves-site-id")
            req = urllib.request.Request(f"https://api.grow.me/sites/{GROW_ID_ATTESO}/config", headers={"User-Agent": "Python-urllib/3 (verifica sito)"})
            with urllib.request.urlopen(req, timeout=30) as risp:
                cfg = json.loads(risp.read().decode("utf-8"))
            dom = [d.get("domain") for d in cfg.get("domainObjects") or []]
            if cfg.get("name") != "Visa Income Checker" or "visaincomechecker.com" not in (cfg.get("domains") or []):
                errori.append(f"37: configurazione Grow inattesa: {cfg.get('name')!r}, domini {cfg.get('domains')}")
            verif = {d.get("domain"): d.get("isVerified") for d in cfg.get("domainObjects") or []}
            esito = f"main.js ok, sito «{cfg.get('name')}» su {', '.join(dom)} (dominio verificato in Grow: {verif.get('visaincomechecker.com')})"
        except Exception as e:  # rete assente o Grow giù: avviso, non errore
            AVVISI.append(("37", f"Grow non raggiungibile: {e}"))
            esito = "non raggiungibile"
    return errori, n, conti, esito


# Cancello della pubblicità (26/11/2026, scheda «Visa, cancello AdSense controllato in modo indipendente»): la misura è rifatta qui con
# codice proprio, senza nessuna funzione, espressione regolare o costante di genera.py, come il punto 33 di Before You Fly e
# controlli_cancello() di EsameB1. Soglia, gruppo, pagine di servizio e indirizzo dello script sono scritti qui: se genera.py cambia
# i suoi, i due file non coincidono più e il controllo 34 fallisce.
SOGLIA_PAROLE_UNICHE = 200            # sotto questa soglia: niente script AdSense e niente link di affiliazione (6/12/2026: era 110)
SOGLIA_MINIMA_ADSENSE = 200           # 6/12/2026: la soglia non può più scendere sotto 200 (stessa regola di EsameB1, PagaCCNL e Payroll)
GRUPPO_UNICHE, PAGINE_COMUNI = 5, 3   # un gruppo di 5 parole di fila è «comune» se sta in almeno 3 pagine del sito
SERVIZIO_SENZA_ADS = ("privacy.html", "contact/")
SOGLIA_SOMIGLIANZA = 0.6              # 5/12/2026: da qui in su (con un'altra pagina in indice della sezione) niente script e niente affiliazioni
JS_ADSENSE = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"
_CANCELLO = {}


def _parole_del_main(pagina_html, citazioni=False):
    """Parole (minuscole, divise dagli spazi) del <main> di una pagina: fuori i riquadri di affiliazione, il blocco «più usate» (cambia con
    le visite), script, stili, icone e menu a tendina."""
    i = pagina_html.find("<main")
    j = pagina_html.find("</main>", i)
    if i < 0 or j < 0:
        return []
    corpo = pagina_html[pagina_html.index(">", i) + 1:j]
    while True:   # riquadri di affiliazione: <section class="card aff-r" …> … </section> (non contengono altre <section>)
        a = corpo.find('<section class="card aff-r"')
        if a < 0:
            break
        b = corpo.find("</section>", a)
        corpo = corpo[:a] + " " + (corpo[b + len("</section>"):] if b >= 0 else "")
    while True:
        a = corpo.find("<!--piu-usate-->")
        b = corpo.find("<!--/piu-usate-->", a)
        if a < 0 or b < 0:
            break
        corpo = corpo[:a] + " " + corpo[b + len("<!--/piu-usate-->"):]
    while True:   # 27/11/2026: riga «More about <Paese>» delle pagine Paese dei rifiuti (link interni, come il blocco «più usate»)
        a = corpo.find("<!--stessa-naz-->")
        b = corpo.find("<!--/stessa-naz-->", a)
        if a < 0 or b < 0:
            break
        corpo = corpo[:a] + " " + corpo[b + len("<!--/stessa-naz-->"):]
    for tag in ("script", "style", "svg", "select"):
        corpo = re.sub(rf"(?is)<{tag}\b.*?</{tag}>", " ", corpo)
    if citazioni:   # 5/12/2026: [(parola, True se dentro <blockquote> o <q>)]: le parole citate sono di un governo, non nostre
        corpo = re.sub(r"(?is)<(blockquote|q)\b[^>]*>", " \x01 ", corpo)
        corpo = re.sub(r"(?is)</(blockquote|q)>", " \x02 ", corpo)
        esito, dentro = [], 0
        for w in html.unescape(re.sub(r"(?s)<[^>]+>", " ", corpo)).lower().split():
            if w == "\x01":
                dentro += 1
            elif w == "\x02":
                dentro = max(0, dentro - 1)
            else:
                esito.append((w, dentro > 0))
        return esito
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", corpo)).lower().split()


def cancello_indipendente():
    """Ritorna (errori, {pagina: parole uniche}, pagine in indice sotto il cancello). Fallisce se: lo script AdSense sta su una pagina sotto
    la soglia; una pagina in indice sotto la soglia ha un link di affiliazione o sponsorizzato (o un riquadro); lo script sta su privacy o
    contact; la home è senza script; lo script è fuori dal <head> o ripetuto; soglia e pagine di servizio di genera.py sono diverse da qui."""
    if _CANCELLO:
        return _CANCELLO["esito"]
    from collections import Counter
    errori, testi, parole, citate = [], {}, {}, {}
    for f in sorted(SITO.rglob("*.html")):
        if re.fullmatch(r"google[0-9a-f]+\.html", f.name):   # file di verifica di Google: non sono pagine
            continue
        r = f.relative_to(SITO).as_posix()
        p = r[:-len("index.html")] if r.endswith("index.html") else r
        testi[p] = f.read_text(encoding="utf-8")
        pc = _parole_del_main(testi[p], citazioni=True)
        parole[p] = [w for w, _ in pc]
        citate[p] = [c for _, c in pc]
    n = GRUPPO_UNICHE
    in_quante = Counter()
    for w in parole.values():
        in_quante.update(set(zip(*(w[k:] for k in range(n)))))
    uniche = {}
    for p, w in parole.items():
        libera = [not c for c in citate[p]]   # 5/12/2026: le parole dentro una citazione non contano
        for i, g in enumerate(zip(*(w[k:] for k in range(n)))):
            if in_quante[g] >= PAGINE_COMUNI:
                for k in range(i, i + n):
                    libera[k] = False
        uniche[p] = sum(libera)
    # 5/12/2026: somiglianza con un'altra pagina in indice della stessa sezione (quota di gruppi di 5 parole in comune, indice di Jaccard):
    # da SOGLIA_SOMIGLIANZA in su la pagina non ha lo script, come sotto la soglia delle parole
    noindex_p = {p for p, t in testi.items() if re.search(r'<meta\s+name="robots"\s+content="noindex', t[:t.find("</head>")])}
    gr, per_sez = {}, {}
    for p, w in parole.items():
        if p not in noindex_p and "/" in p.rstrip("/"):
            gr[p] = set(zip(*(w[k:] for k in range(n))))
            per_sez.setdefault(p.split("/")[0], []).append(p)
    simili = {}
    for p, a in gr.items():
        meglio = 0.0
        for q in per_sez[p.split("/")[0]] if a else ():
            if q != p:
                c = len(a & gr[q])
                if c:
                    meglio = max(meglio, c / (len(a) + len(gr[q]) - c))
        if meglio >= SOGLIA_SOMIGLIANZA:
            simili[p] = meglio
    _CANCELLO["simili"] = simili
    sotto = set()
    for p, t in testi.items():
        fine_head = t.find("</head>")
        script = JS_ADSENSE in t[:fine_head]
        if JS_ADSENSE in t[fine_head:] or t.count(JS_ADSENSE) > 1 or ("adsbygoogle" in t) != script:
            errori.append(f"34 (cancello): {p or 'home'}: codice AdSense fuori dal <head>, ripetuto o senza lo script")
        noindex = bool(re.search(r'<meta\s+name="robots"\s+content="noindex', t[:fine_head]))
        if p in SERVIZIO_SENZA_ADS:
            if script:
                errori.append(f"34 (cancello): {p}: script AdSense su una pagina di servizio (privacy o contact)")
            if not noindex:
                sotto.add(p)
            continue
        if uniche[p] < SOGLIA_PAROLE_UNICHE or p in simili or p in RIENTRATE_V or p in ATTESA_ADS_V:
            if script:
                errori.append(f"34 (cancello): {p or 'home'}: script AdSense con {uniche[p]} parole uniche (soglia {SOGLIA_PAROLE_UNICHE}), "
                              f"somiglianza {simili.get(p, 0):.2f} (soglia {SOGLIA_SOMIGLIANZA}) o pagina rientrata in indice il 5/12/2026")
            if not noindex:   # le pagine noindex e la 404 restano come sono (fermo fino al 9/12): hanno già zero script
                sotto.add(p)
                link = [h for h in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', t) if h.startswith("http") and G.MON.dominio_ammesso(h)]
                if link or re.search(r'(?i)<a\b[^>]*\brel="[^"]*\bsponsored\b', t) or 'class="card aff-r"' in t or "aff-tag" in t[t.find("<main"):]:
                    errori.append(f"34 (cancello): {p or 'home'}: link o riquadro di affiliazione con {uniche[p]} parole uniche ({link[:1]})")
    # 6/12/2026 (controllo dal vivo prima della revisione AdSense): ogni pagina, anche /es/ e /pt/, ha il link About nel piè di pagina
    for p, t in testi.items():
        pie = t.split("<footer>", 1)
        if len(pie) < 2 or not re.search(r'<a href="(?:\./|/|(?:\.\./)*)about/"', pie[1]):   # «/about/» nella 404
            errori.append(f"34 (cancello): {p or 'home'}: piè di pagina senza il link About")
    if "" not in testi or JS_ADSENSE not in testi[""][:testi[""].find("</head>")]:
        errori.append("34 (cancello): la home non ha lo script AdSense")
    if (G.MIN_PAROLE_PROPRIE_ADSENSE, G.GRUPPO_PAROLE_PROPRIE, G.PAGINE_GRUPPO_COMUNE, tuple(sorted(G.SENZA_PUBBLICITA))) != \
            (SOGLIA_PAROLE_UNICHE, GRUPPO_UNICHE, PAGINE_COMUNI, tuple(sorted(SERVIZIO_SENZA_ADS))) or SOGLIA_PAROLE_UNICHE < SOGLIA_MINIMA_ADSENSE \
            or G.MAX_SOMIGLIANZA_ADSENSE != SOGLIA_SOMIGLIANZA or SOGLIA_SOMIGLIANZA > 0.6:
        errori.append(f"34 (cancello): soglia, gruppo o pagine di servizio di genera.py diversi da quelli scritti in verifica.py (o soglia sotto {SOGLIA_MINIMA_ADSENSE}, o somiglianza sopra 0.6)")
    _CANCELLO["esito"] = (errori, uniche, sotto)
    return _CANCELLO["esito"]


def controlla_fuori_indice():
    """34 (12/11/2026): pagine "in scala" fuori dall'indice e AdSense solo dove c'è contenuto. Ritorna (errori, n fuori indice, n in sitemap,
    conteggio per sezione, n pagine in indice senza AdSense)."""
    errori = []
    N = json.loads((G.DATI / "noindex.json").read_text(encoding="utf-8"))
    sitemap = set(re.findall(r"<loc>(.*?)</loc>", sitemap_completa()))
    SEZ = {"moved-to": r"^moved-to/[^/]+/[^/]+/$", "h1b": r"^h1b-wage-level/[^/]+/[^/]+/$",
           "top-university": r"^top-university-visas/(universities|countries)/[^/]+/$", "schengen-residenti": r"^schengen-visa-from-(uk|dubai)/[^/]+/$"}
    # elenco delle pagine che restano in indice, ricalcolato dai dati
    tieni = {p for p, n in N["visite"].items() if n >= 1}
    for p in tieni:
        if tolta(p):   # 26/12/2026: pagina tolta con il secondo sfoltimento (controllo 44)
            continue
        if not (SITO / p / "index.html").exists() or not any(re.match(r, p) for r in SEZ.values()):
            errori.append(f"34: noindex.json: {p} non è una pagina delle sezioni in scala")
    for c, v in G.NAZ_TR.items():   # prime 3 destinazioni per numero dell'ultimo anno
        val = sorted(((G.val_tr(c, d, G.Y1) or 0, d) for d in G.COPPIE_TR[c]), reverse=True)
        terzo = val[min(2, len(val) - 1)][0]
        prime = [d for n, d in val if n >= terzo]
        if len(prime) > 3:
            errori.append(f"34: {c}: pari merito tra le prime 3 destinazioni ({prime})")
        tieni |= {f"moved-to/{v[0]}/{d}/" for d in prime[:3]}
    occ = {s: n for s, n in ((s, G.nome_occ_h1(s)) for s in G.OCC_H1) if n in ("Software Developers", "Data Scientists")}
    if len(occ) != 2:
        errori.append(f"34: occupazioni H-1B delle ricerche salvate non trovate ({occ})")
    dom_h1 = " | ".join(x for v in G.H1["domanda"]["query"].values() for x in v)
    for parola in ("software engineer", "data scientist"):
        if parola not in dom_h1:
            errori.append(f"34: {parola!r} non è più nelle ricerche salvate di h1b.json")
    tieni |= {f"h1b-wage-level/{G.SLUG_OCC_H1[s]}/{G.SLUG_AREA_H1[a]}/" for s in occ for a in G.COPPIE_H1[s]}
    tieni |= {"top-university-visas/countries/india/", "top-university-visas/countries/nigeria/"}
    for P, R in G.RES.items():
        gl = R["gl"] + "|"
        sugg = [x for k, v in G.SR["domanda"]["query"].items() if k.startswith(gl) and k[len(gl):].split(" ")[0] in ("schengen", "easiest") for x in v]
        tieni |= {f'{R["sez"]}{G.SLUG_STATO[st]}/' for st in G.SR_PAG[P] if any(re.search(rf"\b{re.escape(st.lower())}\b", x) for x in sugg)}
    # pagine
    pagine = {}
    for f in SITO.rglob("*.html"):
        r = f.relative_to(SITO).as_posix()
        pagine[r[:-len("index.html")] if r.endswith("index.html") else r] = f.read_text(encoding="utf-8")
    controllo_ab = {f"visa-refusal-rates/{k}/" for k in json.loads((G.DATI / "esperimento_citazioni.json").read_text(encoding="utf-8"))["pagine"]}
    fuori, per_sez, senza_ads, linkate = set(), {k: [0, 0] for k in SEZ}, [], set()
    # 26/11/2026: misura rifatta da cancello_indipendente() con codice proprio (prima si usava G.parole_proprie: non era indipendente)
    e_cancello, proprie, sotto_cancello = cancello_indipendente()
    errori += e_cancello
    for p, t in pagine.items():
        sez = next((k for k, r in SEZ.items() if re.match(r, p)), None)
        atteso_fuori = (bool(sez) and p not in tieni) or p == "teach-english-abroad/south-korea/"   # 19/11/2026: pagina fissa fuori indice (controllo 41)
        if atteso_fuori != G.fuori_indice(p):
            errori.append(f"34: {p}: genera.py la mette {'fuori' if G.fuori_indice(p) else 'in'} indice, il ricalcolo no")
        # 5/12/2026: nessuna pagina fuori indice resta online. Una pagina che la regola delle pagine in scala terrebbe fuori o è stata
        # tolta (non è qui) o è rientrata in indice per le sue visite (RIENTRATE_V: senza pubblicità); altrimenti è un errore.
        if atteso_fuori and p not in RIENTRATE_V:
            errori.append(f"34: {p} è una pagina in scala fuori indice ma è ancora online (dal 5/12/2026 si toglie, non si mette in noindex)")
        if p in RIENTRATE_V and not atteso_fuori:
            errori.append(f"34: {p} è tra le rientrate di dati/rimozione.json ma non era una pagina fuori indice")
        atteso_fuori = False
        sfoltita = p in SOTTILI_V   # 15/12/2026: pagine sottili fuori indice (controllo 48)
        if sez:
            per_sez[sez][1 if atteso_fuori or sfoltita else 0] += 1
        url = f"{G.URL_SITO}/{p}"
        ads = t.count("pagead2.googlesyndication.com/pagead/js/adsbygoogle.js")
        segno = G.MON.SEGNO_SENZA_ADSENSE in t
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        if atteso_fuori or sfoltita:
            fuori.add(p)
            if ('<meta name="robots" content="noindex, follow">' not in t or 'rel="canonical"' in t or url in sitemap or ads or not segno
                    or 'rel="sponsored' in t or 'class="card aff-r"' in t):
                errori.append(f"34: {p} fuori indice ma con canonical, sitemap, AdSense, un riquadro di affiliazione o senza 'noindex, follow'")
            if p in controllo_ab or atteso_fuori and N["visite"].get(p):
                errori.append(f"34: {p} fuori indice ma è dell'esperimento A/B o ha visite")
        elif p != "404.html":
            if 'content="noindex' in t or f'<link rel="canonical" href="{url}">' not in t or url not in sitemap:
                errori.append(f"34: {p} in indice ma con noindex, senza canonical o fuori dalla sitemap")
            if ads + segno != 1:
                errori.append(f"34: {p}: script AdSense {ads} volte, segno 'senza AdSense' {segno}")
            # 26/11/2026 (audit AdSense): la regola è sulle parole proprie, rimisurate qui sulle pagine scritte (cancello_indipendente)
            parole = proprie[p]
            servizio = p in SERVIZIO_SENZA_ADS
            if segno != (p in sotto_cancello):
                errori.append(f"34: {p}: segno 'senza AdSense' {segno}, ma sotto il cancello rimisurato {p in sotto_cancello}")
            if segno:
                senza_ads.append(p)
                if 'rel="sponsored' in t or 'class="card aff-r"' in t or "aff-tag" in main:   # criterio 5 dell'audit: stessa soglia per le affiliazioni
                    errori.append(f"34: {p} in indice senza AdSense ma con un link o un riquadro di affiliazione")
                if not servizio and parole >= SOGLIA_PAROLE_UNICHE and p not in _CANCELLO["simili"] and p not in RIENTRATE_V and p not in ATTESA_ADS_V:
                    errori.append(f"34: {p} in indice senza AdSense ma con {parole} parole proprie e senza un'altra pagina simile nella sezione")
            elif servizio:
                errori.append(f"34: {p} è una pagina di servizio (SERVIZIO_SENZA_ADS) ma ha AdSense")
            elif parole < SOGLIA_PAROLE_UNICHE or p in _CANCELLO["simili"] or p in RIENTRATE_V:
                errori.append(f"34: {p} con AdSense ma solo {parole} parole proprie, o simile a un'altra pagina, o rientrata in indice")
        else:
            if ads or 'content="noindex"' not in t:
                errori.append("34: la 404 deve essere noindex e senza AdSense")
        if not atteso_fuori and not sfoltita and p != "404.html":   # link verso le pagine fuori indice dalle pagine in indice
            base = p if p.endswith("/") or p == "" else p.rsplit("/", 1)[0] + "/" if "/" in p else ""
            for h in re.findall(r'href="([^"#?]+)', t):
                if h.startswith(("http", "mailto:", "data:", "/")):
                    continue
                parti = [x for x in base.split("/") if x]
                for x in h.split("/"):
                    if x == "..":
                        parti = parti[:-1]
                    elif x and x != ".":
                        parti.append(x)
                linkate.add("/".join(parti) + "/")
    for p in sorted(fuori - linkate):
        errori.append(f"34: {p} fuori indice e senza link da una pagina in indice")
    if "" in senza_ads:
        errori.append("34: la home è rimasta senza AdSense (criterio C14 dell'audit: lo script deve stare sulla home)")
    if len(sitemap) != len(pagine) - len(fuori) - 1:
        errori.append(f"34: sitemap con {len(sitemap)} URL, attesi {len(pagine) - len(fuori) - 1} (pagine meno fuori indice meno la 404)")
    # 4/12/2026: il tetto della metà vale per le pagine in scala; le pagine uscite con lo sfoltimento hanno il loro controllo (44)
    if any(tot[0] == 0 for tot in per_sez.values()) or fuori - SOTTILI_V:   # 15/12/2026: le pagine sottili fuori indice restano online (controllo 48)
        errori.append(f"34: sezioni in scala svuotate o pagine fuori indice ancora online ({per_sez}, {len(fuori)} su {len(pagine)})")
    ab, co = pagine["about/"], pagine["contact/"]
    for x in ("<h2>Who runs it</h2>", "run from Italy by one person", "<h2>How the site is paid for</h2>", "partners never decide what we publish", "privacy.html", "how-it-works/"):
        if x not in ab:
            errori.append(f"34: About senza {x!r}")
    if ("Google AdSense" in ab) != G.MON.adsense_attivo(G.SITO_ID) or ('marked "Affiliate"' in ab) != G.ci_sono_affiliati():
        errori.append("34: About: la frase su pubblicità e link di affiliazione non corrisponde a ciò che è acceso")
    for x in ("<h2>What helps us most</h2>", "<h2>What we cannot do</h2>", "we take no applications or payments", "privacy.html", 'data-netlify="true"'):
        if x not in co:
            errori.append(f"34: Contact senza {x!r}")
    return errori, len(fuori), len(sitemap), per_sez, len(senza_ads)


_RE_BOX_OT = re.compile(r'<section class="card aff-r" aria-labelledby="aff-ot-h">.*?</section>', re.S)


def controlla_de(online=True):
    """38 (14/11/2026): sezione "Health insurance in Germany for visas and residence permits" (/germany-health-insurance/) e riquadro
    del partner ottonova (interruttore _ottonova in dati/affiliati.json, Awin). Impronta e fonti di dati/assicurazione_de.json; valori =
    numeri scritti nei frammenti; pagine attese = indice + una per voce di genera.PAG_DE, nessuna in più; titoli ≤ 65 con l'anno e
    descrizioni ≤ 160, tutti diversi; sitemap, canonical, FAQPage (tante domande quante in pagina), BreadcrumbList, avviso "Information,
    not legal or insurance advice", data di lettura; ogni <q class="cit-de"> e ogni frase tra virgolette lunga è un frammento ufficiale
    (o un suo pezzo); ogni pagina cita tutte le sue letture; ogni FAQ è legata a una frase con un volume misurato; collegamenti dalle
    pagine tedesche del sito; pagine dell'esperimento A/B senza link alla sezione. Riquadro: con l'interruttore spento nessuna traccia
    (né riquadro, né link Awin, né il nome del partner, né la frase nella privacy); acceso: solo nelle pagine previste, una volta, sotto
    le parole ufficiali e prima delle FAQ, un solo link = URL dei dati su awin1.com, rel="sponsored nofollow noopener", etichetta
    Affiliate, riga di trasparenza, nessun prezzo né promessa, mai insieme a un altro riquadro assicurativo, privacy coerente.
    Online: 6 frammenti a caso riletti sulle fonti. Ritorna (errori, pagine, note)."""
    import hashlib
    import importlib.util
    import urllib.parse as up
    errori, note = [], []
    D = json.loads((SITO.parent / "dati" / "assicurazione_de.json").read_text(encoding="utf-8"))
    DA = json.loads((SITO.parent / "dati" / "assicurazione.json").read_text(encoding="utf-8"))
    A = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    errori += [f"38: {e}" for e in G.controlli_de()]
    cont = {"url": {k: f["url"] for k, f in D["fonti"].items()}, "letture": D["letture"], "domanda": D["domanda"]}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("38: impronta di dati/assicurazione_de.json diversa dal contenuto")
    for k, f in D["fonti"].items():
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256") or "") or f.get("letto_il") != D["letto_il"]:
            errori.append(f"38: fonte {k} senza HTTP 200, impronta o data di lettura")
        if not f["url"].startswith("https://"):
            errori.append(f"38: fonte {k} senza https")
    ufficiali = ("auswaertiges-amt.de", "gesetze-im-internet.de", "service.berlin.de", "www.berlin.de")
    for k, f in D["fonti"].items():
        host = up.urlsplit(f["url"]).netloc
        if not f.get("partner") and not host.endswith(ufficiali):
            errori.append(f"38: fonte {k} su un dominio non ufficiale ({host})")
    L = D["letture"]
    parole = {1: "one", 3: "three"}
    for k, v in L.items():
        if "valore" in v and str(v["valore"]) not in re.findall(r"\d+", v["frammento"]) and parole.get(v["valore"], "§") not in v["frammento"]:
            errori.append(f"38: valore di {k} ({v['valore']}) non scritto nel frammento")
        if D["fonti"][v["fonte"]].get("partner") and not k.startswith("otto_"):
            errori.append(f"38: lettura {k} presa dal sito del partner")
    # volumi ricalcolati qui dal JSON (somma dei Paesi misurati)
    def volume(frase):
        return sum((D["domanda"]["query"].get(f"{p}|{frase}") or {}).get("volume") or 0 for p in D["domanda"]["paesi"])
    attese = {G.SEZ_ASS_DE} | {f"{G.SEZ_ASS_DE}{v['id']}/" for v in G.PAG_DE}
    n_tolte_de = len(attese & TOLTE_V)   # 26/12/2026: pagine tolte con il secondo sfoltimento (controllo 44)
    attese -= TOLTE_V
    trovate = {str(f.parent.relative_to(SITO)) + "/" for f in (SITO / G.SEZ_ASS_DE).rglob("index.html")}
    if trovate != attese:
        errori.append(f"38: pagine diverse dalle attese: in più {sorted(trovate - attese)}, mancanti {sorted(attese - trovate)}")
    if len(attese) + n_tolte_de != 8:
        errori.append(f"38: attese 8 pagine (indice + 7), sono {len(attese)}")
    mappa = sitemap_completa()
    frammenti = [v["frammento"] for v in L.values() if not v["fonte"] == "ottonova"] + [v["frammento"] for v in DA["letture"].values()]
    titoli, descr = {}, {}
    per_id = {f"{G.SEZ_ASS_DE}{v['id']}/": v for v in G.PAG_DE}
    for p in sorted(attese & trovate):
        t = leggi(p + "index.html")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        de = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        if len(tit) > 65 or str(G.ANNO) not in tit or "Germany" not in tit:
            errori.append(f"38: {p}: titolo oltre 65 caratteri, senza l'anno o senza Germany ({tit})")
        if len(de) > 160 or len(de) < 90 or de.endswith("…"):
            errori.append(f"38: {p}: descrizione fuori misura ({len(de)})")
        titoli.setdefault(tit, []).append(p)
        descr.setdefault(de, []).append(p)
        if f"<loc>{G.URL_SITO}/{p}</loc>" not in mappa or f'rel="canonical" href="{G.URL_SITO}/{p}"' not in t or 'content="noindex' in t:
            errori.append(f"38: {p}: fuori dalla sitemap, senza canonical o noindex")
        if '"FAQPage"' in t or '"BreadcrumbList"' not in t or "Information, not legal or insurance advice." not in t:   # 29/12/2026: niente FAQPage
            errori.append(f"38: {p}: FAQPage presente, BreadcrumbList o avviso mancanti")
        if f"read on {G.data_lunga(D['letto_il'])}" not in t:
            errori.append(f"38: {p}: nessuna data di lettura della fonte")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        senza_box = _RE_BOX_OT.sub("", main)
        cit = [html.unescape(q) for q in re.findall(r'<q class="cit-de">(.*?)</q>', main, re.S)]
        if len(cit) < 5:
            errori.append(f"38: {p}: meno di 5 citazioni ufficiali ({len(cit)})")
        for q in cit:
            if q not in frammenti:
                errori.append(f"38: {p}: citazione che non è un frammento ufficiale: {q[:60]}")
        testo = html.unescape(re.sub(r"<[^>]+>", " ", senza_box))
        for q in re.findall(r"“([^”]{30,})”", testo):
            q = re.sub(r"\s+", " ", q).strip()
            if not any(q in fr for fr in frammenti):
                errori.append(f"38: {p}: frase tra virgolette che non è nei frammenti ufficiali: {q[:70]}")
        for url in re.findall(r'<a href="(https?://[^"]+)"', senza_box):
            host = up.urlsplit(html.unescape(url)).netloc
            if not host.endswith(ufficiali + ("europa.eu",)):
                errori.append(f"38: {p}: link esterno a un dominio non ufficiale ({host})")
        if 'rel="sponsored' in senza_box or "hellosafe.com" in t or "safetywing.com" in t:
            errori.append(f"38: {p}: link di affiliazione fuori dal riquadro ottonova")
        n_faq = domande_visibili(t)   # 29/12/2026: FAQPage tolto; domande visibili solo dove ammesse (G.faq_ammessa)
        faq_attese = G.FAQ_DE.get(p, []) if G.faq_ammessa(p) else []
        if n_faq != len(faq_attese) or (faq_attese and n_faq < 3):
            errori.append(f"38: {p}: {n_faq} domande visibili, attese {len(faq_attese)}")
        for f in faq_attese:
            if volume(f) <= 0:
                errori.append(f"38: {p}: FAQ legata a una frase senza volume misurato ({f})")
        v = per_id.get(p)
        if v:
            pulito = html.unescape(main)
            for b in v["blocchi"]:
                for k in b[2]:
                    fr = (L.get(k) or DA["letture"].get(k) or {}).get("frammento")
                    if not fr or fr not in pulito:
                        errori.append(f"38: {v['id']}: lettura {k} non citata nella pagina")
            if G.entro(v["titoli"], 65) != tit:
                errori.append(f"38: {p}: titolo diverso dalla prima variante entro 65 caratteri")
            if "The answer in short" not in main or main.index("The answer in short") > main.index("What the official sources say"):
                errori.append(f"38: {p}: la risposta in breve non è prima delle citazioni")
    # 26/12/2026: le parole ufficiali delle pagine tolte (ogni lettura dei loro blocchi) sono nell'indice, con la fonte e la data
    # di lettura; la riga della tabella ha l'id del 301 e porta alla sezione dello scopo
    if not tolta(G.SEZ_ASS_DE):
        idx = leggi(G.SEZ_ASS_DE + "index.html")
        pulito = html.unescape(idx.split('<main id="main">', 1)[1].split("</main>", 1)[0])
        for v in G.PAG_DE:
            if not tolta(f"{G.SEZ_ASS_DE}{v['id']}/"):
                continue
            if f'<h3 id="{v["id"]}">' not in idx or f'<tr id="r-{v["id"]}"><td><a href="#{v["id"]}">' not in idx:
                errori.append(f"38: indice: {v['id']} tolta il 26/12 senza la sua sezione (h3 id) o senza la riga che ci porta")
            for b in v["blocchi"]:
                for k in b[2]:
                    x = L.get(k) or DA["letture"].get(k) or {}
                    fo = D["fonti"].get(x.get("fonte"), {})
                    if not x.get("frammento") or x["frammento"] not in pulito:
                        errori.append(f"38: indice: lettura {k} della pagina tolta {v['id']} non citata")
                    elif fo and f"read on {G.data_lunga(fo['letto_il'])}" not in pulito:
                        errori.append(f"38: indice: fonte di {k} senza la data di lettura")
    for d, nome in ((titoli, "titolo"), (descr, "descrizione")):
        for x, pp in d.items():
            if len(pp) > 1:
                errori.append(f"38: {nome} uguale in {pp}")
    # frasi misurate dei titoli: almeno una frase con volume in ogni titolo delle pagine con domanda
    frasi_titolo = {"": "health insurance germany", "private-or-public/": "private health insurance germany", "students/": "student health insurance germany",
                    "travel-insurance/": "travel insurance germany", "work-visa-eu-blue-card/": "health insurance for expats in germany"}
    for suff, frase in frasi_titolo.items():
        if tolta(G.SEZ_ASS_DE + suff):
            continue
        t = leggi(G.SEZ_ASS_DE + suff + "index.html")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1)).lower()
        if volume(frase) <= 0 or not tit.startswith(frase):
            errori.append(f"38: {G.SEZ_ASS_DE}{suff}: il titolo non comincia con la frase misurata «{frase}» ({volume(frase)} al mese)")
    # collegamenti dalle pagine tedesche; pagine dell'esperimento intatte
    for p in ("germany-eu-blue-card/", "country/germany/", "visa-health-insurance/germany-eu-blue-card/", "visa-health-insurance/"):
        if tolta(p):
            continue
        if G.SEZ_ASS_DE not in leggi(p + "index.html"):
            errori.append(f"38: {p}: manca il link alla sezione")
    n_tr = 0
    for f in (SITO / "moved-to").glob("*/germany/index.html"):
        n_tr += 1
        if G.SEZ_ASS_DE not in f.read_text(encoding="utf-8"):
            errori.append(f"38: {f.parent.relative_to(SITO)}: manca il link alla sezione")
    if n_tr + sum(1 for p in TOLTE_V if re.fullmatch(r"moved-to/[a-z-]+/germany/", p)) < 15:
        errori.append(f"38: solo {n_tr} pagine Who moved where verso la Germania")
    for p in ("france-eu-blue-card/", "country/spain/", "netherlands-eu-blue-card/"):
        if not tolta(p) and G.SEZ_ASS_DE in leggi(p + "index.html"):
            errori.append(f"38: {p}: link alla sezione tedesca in una pagina di un altro Paese")
    # riquadro ottonova
    ot = A.get("_ottonova", {})
    acceso = bool(ot.get("attivo"))
    url = ot.get("url", "")
    if acceso != G.OT_ATTIVO:
        errori.append("38: interruttore _ottonova e genera.OT_ATTIVO non coincidono (link Awin mancante o non valido?)")
    u = up.urlsplit(url)
    qs = dict(up.parse_qsl(u.query))
    if url and (u.scheme != "https" or u.netloc != "www.awin1.com" or qs.get("awinmid") != "15971" or not qs.get("awinaffid", "").isdigit()):
        errori.append(f"38: link ottonova dei dati non valido (atteso il link tracciato Awin con awinmid=15971 e awinaffid numerico): {url}")
    if not G.MON.dominio_ammesso("https://www.awin1.com/"):
        errori.append("38: awin1.com non è tra i domini ammessi di monetizzazione.json")
    ammesse = {f"{G.SEZ_ASS_DE}{x}/" for x in ot.get("pagine", [])}
    if not ammesse <= {f"{G.SEZ_ASS_DE}{x}/" for x in ("private-or-public", "work-visa-eu-blue-card", "freelance-visa")}:
        errori.append(f"38: _ottonova.pagine contiene pagine dove le fonti non parlano di assicurazione privata: {sorted(ammesse)}")
    vietate = ("guarantee", "will be accepted", "accepted by every", "approved by", "visa-approved", "get your visa", "cheapest", "cheaper", "best ", "recommended",
               "official partner", "€", "per month", "from only", "free ")
    con_box = set()
    for f in SITO.rglob("*.html"):
        rel_p = str(f.parent.relative_to(SITO)) + "/" if f.name == "index.html" else str(f.relative_to(SITO))
        rel_p = "" if rel_p == "./" else rel_p
        t = f.read_text(encoding="utf-8")
        parti = f.relative_to(SITO).parts
        if parti[0] == "visa-refusal-rates" and len(parti) == 3 and (G.SEZ_ASS_DE in t or "ottonova" in t.lower()):
            errori.append(f"38: pagina dell'esperimento {rel_p} con link alla sezione o al partner (deve restare identica fino al 28/12)")
        if "ottonova" not in t.lower() and 'id="aff-ot-h"' not in t and "awinmid=15971" not in t:
            continue
        if not acceso:
            errori.append(f"38: ottonova spento ma {rel_p} ne contiene il nome, il riquadro o il link")
            continue
        if rel_p == "privacy.html":
            continue
        if rel_p not in ammesse:
            errori.append(f"38: riquadro o nome del partner in una pagina non prevista: {rel_p}")
            continue
        con_box.add(rel_p)
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        box = _RE_BOX_OT.findall(main)
        fuori = _RE_BOX_OT.sub("", main) + t.split('<main id="main">', 1)[0] + t.split("</main>", 1)[1]
        if len(box) != 1 or "ottonova" in fuori.lower() or "awin1.com" in fuori:
            errori.append(f"38: {rel_p}: riquadro assente o doppio, o partner nominato fuori dal riquadro")
            continue
        b = box[0]
        tag = re.findall(r"<a\b[^>]*>", b)
        link = [html.unescape(re.search(r'href="([^"]*)"', x).group(1)) for x in tag]
        if len(link) != 1 or link[0] != url:
            errori.append(f"38: {rel_p}: nel riquadro ci deve essere un solo link, uguale ai dati ({link})")
        elif 'rel="sponsored nofollow noopener"' not in tag[0] or 'target="_blank"' not in tag[0]:
            errori.append(f"38: {rel_p}: link ottonova senza rel=\"sponsored nofollow noopener\" o target")
        tb = html.unescape(re.sub(r"<[^>]+>", " ", b))
        if '<span class="aff-tag">Affiliate</span>' not in b or G.MON.RIGA_EN not in tb:
            errori.append(f"38: {rel_p}: riquadro senza etichetta Affiliate o riga di trasparenza")
        for x in ("We have not tested its policies", "does not decide your visa or residence permit", "the company's own description", "The official rule comes first"):
            if x not in tb:
                errori.append(f"38: {rel_p}: riquadro senza la frase «{x}»")
        for x in vietate:
            if x in tb.lower():
                errori.append(f"38: {rel_p}: parola vietata nel riquadro ({x.strip()})")
        for k in ("otto_pkv", "otto_expat"):
            if L[k]["frammento"].lower() not in tb.lower():
                errori.append(f"38: {rel_p}: il riquadro non usa le parole del sito del partner ({k})")
        i_box = main.index('id="aff-ot-h"')
        if not main.index("What the official sources say") < i_box < main.index("Questions people ask"):
            errori.append(f"38: {rel_p}: il riquadro non è tra le parole ufficiali e le FAQ")
    if acceso and con_box != ammesse - TOLTE_V:
        errori.append(f"38: ottonova acceso ma riquadro in {sorted(con_box)} invece di {sorted(ammesse)}")
    priv = leggi("privacy.html")
    if ("ottonova" in priv) != acceso:
        errori.append("38: privacy non coerente con l'interruttore ottonova")
    note.append(f"ottonova {'acceso' if acceso else 'spento'}: {len(con_box)} pagine con il riquadro")
    note.append("frasi misurate con volume: " + str(sum(1 for q in {k.split('|', 1)[1] for k in D['domanda']['query']} if volume(q) > 0))
                + f" su {len({k.split('|', 1)[1] for k in D['domanda']['query']})} (misura del {D['domanda']['data']})")
    if online:
        spec = importlib.util.spec_from_file_location("ass_de_racc", SITO.parent / "raccolta" / "assicurazione_de.py")
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        scelte = random.sample(sorted(k for k in L if not k.startswith("otto_")), 6)
        cache = {}
        for k in scelte:
            fk = L[k]["fonte"]
            if fk not in cache:
                st, b = R.get(D["fonti"][fk]["url"], tentativi=2)
                cache[fk] = R.testo(b) if st == 200 else None
            if cache[fk] is None:
                note.append(f"{k}: fonte {fk} non raggiungibile ora")
            elif L[k]["frammento"] not in cache[fk]:
                errori.append(f"38: frammento {k} non più presente in {fk}: rileggere la fonte")
        note.append(f"riletti online: {len(scelte)} frammenti")
    return errori, len(trovate), note


_RE_BOX_ME = re.compile(r'<section class="card aff-r" aria-labelledby="aff-me-h">.*?</section>', re.S)


def controlla_av(online=True):
    """40 (18/11/2026): sezione "Australia visas" (/australia-visas/): calcolatore dei punti (189, 190, 491), tariffe ufficiali (visa
    application charge) e una pagina per visto; riquadro del partner Migration Expert (interruttore _migration_expert in dati/affiliati.json).
    Impronta e fonti di dati/australia_visti.json (solo homeaffairs.gov.au, legislation.gov.au, mara.gov.au; il sito del partner solo per le
    letture me_*); valori = numeri scritti nei frammenti; importi delle tariffe = numeri del frammento della Schedule 1; punti = voce della
    Schedule 6D; 11 pagine attese, nessuna in più; titoli ≤ 65 con l'anno, che cominciano con la frase misurata; descrizioni ≤ 160, tutti
    diversi; sitemap, canonical, FAQPage, BreadcrumbList, avviso "Information, not migration advice" con gli agenti registrati (MARA), data
    di lettura; ogni <q class="cit-av"> e ogni frase tra virgolette lunga è un frammento ufficiale (o un suo pezzo); ogni importo "AUD n"
    delle pagine è scritto in un frammento; ogni pagina cita le sue letture; ogni FAQ è legata a una frase con volume; tabella dei punti
    completa; calcolatore JS = calcola_av di genera.py (node, 400 casi) e dati del calcolatore = dati; collegamenti dalle pagine australiane;
    pagine dell'esperimento A/B senza link. Riquadro: spento = nessuna traccia (né riquadro, né link, né nome, né privacy); acceso = solo
    nelle pagine previste, una volta, prima delle FAQ, link = dati, rel="sponsored nofollow noopener", etichetta Affiliate, trasparenza,
    nessun prezzo né promessa. Online: 6 frammenti a caso riletti e compilazione in vigore. Ritorna (errori, pagine, note)."""
    import hashlib
    import importlib.util
    import os
    import urllib.parse as up
    errori, note = [], []
    D = json.loads((SITO.parent / "dati" / "australia_visti.json").read_text(encoding="utf-8"))
    A = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8"))
    errori += [f"40: {e}" for e in G.controlli_av()]
    cont = {"url": {k: f["url"] for k, f in D["fonti"].items()}, "letture": D["letture"], "punti": D["punti"], "nomina": D["nomina"], "tariffe": D["tariffe"], "domanda": D["domanda"]}
    if hashlib.sha256(json.dumps(cont, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] != D["impronta"]:
        errori.append("40: impronta di dati/australia_visti.json diversa dal contenuto")
    ufficiali = ("homeaffairs.gov.au", "legislation.gov.au", "mara.gov.au")
    for k, f in D["fonti"].items():
        if f.get("http") != 200 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256_testo") or "") or f.get("letto_il") != D["letto_il"]:
            errori.append(f"40: fonte {k} senza HTTP 200, impronta o data di lettura")
        host = up.urlsplit(f["url"]).netloc
        if not f["url"].startswith("https://") or (not f.get("partner") and not host.endswith(ufficiali)):
            errori.append(f"40: fonte {k} senza https o su un dominio non ufficiale ({host})")
    L = D["letture"]
    for k, v in L.items():
        if "valore" in v and str(v["valore"]) not in re.findall(r"\d+", re.sub(r"(?<=\d)[, ](?=\d{3}(?!\d))", "", v["frammento"])):  # «$1 500»: spazio delle migliaia
            errori.append(f"40: valore di {k} ({v['valore']}) non scritto nel frammento")
        if "elenco" in v and " ".join(v["elenco"]) != v["frammento"]:
            errori.append(f"40: elenco di {k} diverso dal frammento")
        if bool(D["fonti"][v["fonte"]].get("partner")) != k.startswith("me_"):
            errori.append(f"40: lettura {k}: solo le letture me_* vengono dal sito del partner")
    for visto, t in D["tariffe"].items():
        for r in t["righe"]:
            letti = [int(re.sub(r"[ ,]", "", x)) for x in re.findall(r"\$(\d{1,3}(?:[ ,]\d{3})*)", r["frammento"])]
            if letti != r["importi"] or not letti or min(letti) < 100 or max(letti) > 20000:
                errori.append(f"40: tariffa {visto}/{r['id']}: importi {r['importi']} diversi dal frammento o fuori misura")
        if not any(r["id"] == "std" and r["dal_1_luglio"] for r in t["righe"]):
            errori.append(f"40: tariffa {visto}: la riga principale non risulta fissata dal regolamento del 1° luglio")
    if len(D["punti"]) != 28 or len(D["nomina"]) != 2 or {r["visto"]: r["punti"] for r in D["nomina"]} != {"190": 5, "491": 15}:
        errori.append("40: righe della tabella dei punti diverse dalle attese (28 + 2 di nomina: 5 e 15)")
    for r in D["punti"] + D["nomina"]:
        if (r["punti"] > 0) != bool(r["legge"]):
            errori.append(f"40: punti {r['id']}: una riga con punti deve avere la voce della Schedule 6D (e una da 0 no)")

    def volume(frase):
        return sum((D["domanda"]["query"].get(f"{p}|{frase}") or {}).get("volume") or 0 for p in D["domanda"]["paesi"])
    attese = {G.SEZ_AV, G.SEZ_AV_CALC, G.SEZ_AV_TAR} | {f"{G.SEZ_AV}{v['id']}/" for v in G.PAG_AV}
    n_tolte_av = len(attese & TOLTE_V)   # 26/12/2026: pagine tolte con il secondo sfoltimento (controllo 44)
    attese -= TOLTE_V
    trovate = {str(f.parent.relative_to(SITO)) + "/" for f in (SITO / G.SEZ_AV).rglob("index.html")}
    if trovate != attese or len(attese) + n_tolte_av != 11:
        errori.append(f"40: pagine diverse dalle 11 attese: in più {sorted(trovate - attese)}, mancanti {sorted(attese - trovate)}")
    mappa = sitemap_completa()
    pezzi = set()
    for k, v in L.items():
        if not k.startswith("me_"):
            pezzi.add(v["frammento"])
            pezzi.update(v.get("elenco", []))
    pezzi |= {r["frammento"] for t in D["tariffe"].values() for r in t["righe"]} | {r["parole"] for r in D["punti"] + D["nomina"]}
    numeri_ok = {n for t in D["tariffe"].values() for r in t["righe"] for n in r["importi"]}
    for v in L.values():
        numeri_ok |= {int(re.sub(r"[, ]", "", x)) for x in re.findall(r"(?:AUD|\$)\s?(\d{1,3}(?:[, ]\d{3})+(?!\d)|\d+)", v["frammento"])}  # «$1 500»: nel regolamento uno spazio separa le migliaia
    frasi_titolo = {G.SEZ_AV: "australia visa", G.SEZ_AV_CALC: "australia pr points calculator", G.SEZ_AV_TAR: "australia visa fees",
                    "189-visa/": "189 visa", "190-visa/": "190 visa", "491-visa/": "491 visa", "482-visa/": "482 visa", "student-visa-500/": "student visa australia",
                    "working-holiday-visa/": "working holiday visa australia", "visitor-visa-600/": "visitor visa australia", "partner-visa/": "partner visa australia"}
    frasi_titolo = {(k if k.startswith(G.SEZ_AV) else G.SEZ_AV + k): f for k, f in frasi_titolo.items()}
    titoli, descr = {}, {}
    per_id = {f"{G.SEZ_AV}{v['id']}/": v for v in G.PAG_AV}
    acceso = G.ME_ATTIVO
    con_box = set()
    for p in sorted(attese & trovate):
        t = leggi(p + "index.html")
        tit = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        de = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        if len(tit) > 65 or str(G.ANNO) not in tit or "Australia" not in tit:
            errori.append(f"40: {p}: titolo oltre 65 caratteri, senza l'anno o senza Australia ({tit})")
        fr_t = frasi_titolo.get(p)
        if not fr_t or volume(fr_t) <= 0 or not tit.lower().startswith(fr_t):
            errori.append(f"40: {p}: il titolo non comincia con la frase misurata «{fr_t}»")
        if len(de) > 160 or len(de) < 90 or de.endswith("…"):
            errori.append(f"40: {p}: descrizione fuori misura ({len(de)})")
        titoli.setdefault(tit, []).append(p)
        descr.setdefault(de, []).append(p)
        if f"<loc>{G.URL_SITO}/{p}</loc>" not in mappa or f'rel="canonical" href="{G.URL_SITO}/{p}"' not in t or 'content="noindex' in t:
            errori.append(f"40: {p}: fuori dalla sitemap, senza canonical o noindex")
        if '"FAQPage"' in t or '"BreadcrumbList"' not in t:   # 29/12/2026: niente FAQPage
            errori.append(f"40: {p}: FAQPage presente o BreadcrumbList mancante")
        if "Information, not migration advice." not in t or "registered migration agent" not in t or "MARA" not in t or "We are not registered migration agents" not in t:
            errori.append(f"40: {p}: avviso «Information, not migration advice» con gli agenti registrati (MARA) mancante")
        if f"read on {G.data_lunga(D['letto_il'])}" not in t:
            errori.append(f"40: {p}: nessuna data di lettura della fonte")
        if t.count("<h1") != 1:
            errori.append(f"40: {p}: {t.count('<h1')} h1")
        main = t.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        box = _RE_BOX_ME.findall(main)
        senza_box = _RE_BOX_ME.sub("", main)
        cit = [html.unescape(q) for q in re.findall(r'<q class="cit-av">(.*?)</q>', main, re.S)]
        if len(cit) < 8:
            errori.append(f"40: {p}: meno di 8 citazioni ufficiali ({len(cit)})")
        for q in cit:
            if q not in pezzi:
                errori.append(f"40: {p}: citazione che non è un frammento ufficiale: {q[:60]}")
        testo = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)\b.*?</\1>", " ", senza_box, flags=re.S)))
        testo_ld = ""
        for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            j = json.loads(b)
            if isinstance(j, dict) and j.get("@type") == "FAQPage":
                testo_ld += html.unescape(" ".join(x["name"] + " " + x["acceptedAnswer"]["text"] for x in j["mainEntity"]))
        for q in re.findall(r"“([^”]{30,})”", testo + " " + testo_ld):
            q = re.sub(r"\s+", " ", q).strip()
            if not any(q in fr for fr in pezzi):
                errori.append(f"40: {p}: frase tra virgolette che non è nei frammenti ufficiali: {q[:70]}")
        for n in re.findall(r"AUD\s?(\d{1,3}(?:,\d{3})+|\d+)", testo + " " + testo_ld + " " + de):
            if int(n.replace(",", "")) not in numeri_ok:
                errori.append(f"40: {p}: importo AUD {n} che non è scritto in nessun frammento ufficiale")
        for url in re.findall(r'<a href="(https?://[^"]+)"', senza_box):
            host = up.urlsplit(html.unescape(url)).netloc
            if not host.endswith(ufficiali):
                errori.append(f"40: {p}: link esterno a un dominio non ufficiale ({host})")
        if 'rel="sponsored' in senza_box:
            errori.append(f"40: {p}: link di affiliazione fuori dal riquadro")
        n_faq = domande_visibili(t)   # 29/12/2026: FAQPage tolto; domande visibili solo dove ammesse (G.faq_ammessa)
        faq_attese = G.FAQ_AV.get(p, []) if G.faq_ammessa(p) else []
        if n_faq != len(faq_attese) or (faq_attese and n_faq < 4):
            errori.append(f"40: {p}: {n_faq} domande visibili, attese {len(faq_attese)}")
        for f in faq_attese:
            if volume(f) <= 0:
                errori.append(f"40: {p}: FAQ legata a una frase senza volume misurato ({f})")
        pulito = html.unescape(main)
        v = per_id.get(p)
        if v:
            for b in v["blocchi"]:
                for k in b[2]:
                    for x in (L[k].get("elenco") or [L[k]["frammento"]]):
                        if x not in pulito:
                            errori.append(f"40: {v['id']}: lettura {k} non citata nella pagina")
            if G.entro(v["titoli"], 65) != tit:
                errori.append(f"40: {p}: titolo diverso dalla prima variante entro 65 caratteri")
            if "The answer in short" not in main or main.index("The answer in short") > main.index("What Home Affairs asks"):
                errori.append(f"40: {p}: la risposta in breve non è prima delle citazioni")
            for x in v["visti"]:
                for r in D["tariffe"][x]["righe"]:
                    if r["frammento"] not in pulito or any(f"AUD {n:,}" not in pulito for n in r["importi"]):
                        errori.append(f"40: {p}: riga di tariffa {x}/{r['id']} senza frammento o senza importi")
        # riquadro
        pid = {G.SEZ_AV: "indice", G.SEZ_AV_CALC: "pr-points-calculator", G.SEZ_AV_TAR: "visa-fees"}.get(p) or p[len(G.SEZ_AV):-1]
        if not acceso:
            if box or "migration expert" in t.lower() or "migrationexpert" in t.lower() or 'id="aff-me-h"' in t:
                errori.append(f"40: {p}: riquadro spento ma la pagina contiene il riquadro, il nome o un link del partner")
        else:
            if (pid in G.PAGINE_ME) != (len(box) == 1) or len(box) > 1:
                errori.append(f"40: {p}: riquadro presente/assente in modo diverso da _migration_expert.pagine")
            if box:
                con_box.add(pid)
                b = box[0]
                link = [html.unescape(u) for u in re.findall(r'<a [^>]*href="(https?://[^"]+)"', b)]
                if link != [G.URL_ME] or 'rel="sponsored nofollow noopener"' not in b or 'target="_blank"' not in b:
                    errori.append(f"40: {p}: link del riquadro diverso dai dati o senza rel=\"sponsored nofollow noopener\"")
                if '<span class="aff-tag">Affiliate</span>' not in b or G.MON.RIGA_EN not in b or "We have not used its service" not in b:
                    errori.append(f"40: {p}: riquadro senza etichetta Affiliate, riga di trasparenza o avvertenza")
                if re.search(r"AUD|\$\s?\d|€|guarantee|best |cheapest|success rate|approved|discount", b, re.I):
                    errori.append(f"40: {p}: prezzo o promessa nel riquadro")
                if main.index('id="aff-me-h"') > main.index("Questions people ask") or main.index('id="aff-me-h"') < main.index("Who can help with an application"):
                    errori.append(f"40: {p}: riquadro fuori posto (deve stare dopo le parole ufficiali e prima delle FAQ)")
                if "migration expert" in (senza_box + t.split('<main id="main">', 1)[0] + t.split("</main>", 1)[1]).lower():
                    errori.append(f"40: {p}: nome del partner fuori dal riquadro")
    for d, nome in ((titoli, "titolo"), (descr, "descrizione")):
        for x, pp in d.items():
            if len(pp) > 1:
                errori.append(f"40: {nome} uguale in {pp}")
    if acceso and con_box != {x for x in G.PAGINE_ME if not tolta(G.SEZ_AV if x == "indice" else f"{G.SEZ_AV}{x}/")}:
        errori.append(f"40: riquadro acceso in {sorted(con_box)} invece di {sorted(G.PAGINE_ME)}")
    me = A.get("_migration_expert", {})
    if bool(me.get("attivo")) != acceso or (acceso and me.get("url") != G.URL_ME):
        errori.append("40: interruttore _migration_expert e genera.ME_ATTIVO non coincidono (link mancante o dominio non ammesso?)")
    priv = leggi("privacy.html")
    if ("Migration Expert" in priv) != acceso:
        errori.append("40: privacy non coerente con l'interruttore _migration_expert")
    if not acceso:
        for f in SITO.rglob("*.html"):
            x = f.read_text(encoding="utf-8").lower()
            if "migrationexpert" in x or 'id="aff-me-h"' in x:
                errori.append(f"40: riquadro spento ma {f.relative_to(SITO)} contiene un link o il riquadro del partner")
    note.append(f"Migration Expert {'acceso' if acceso else 'spento'}: {len(con_box)} pagine con il riquadro")
    # tabella dei punti completa nella pagina del calcolatore; dati del calcolatore = dati
    tc = "" if tolta(G.SEZ_AV_CALC) else leggi(G.SEZ_AV_CALC + "index.html")   # 26/12/2026: calcolatore tolto (controllo 44)
    for r in (D["punti"] + D["nomina"]) if tc else []:
        if f'<q class="cit-av">{html.escape(r["parole"])}</q></td><td class="n"><strong>{r["punti"]}</strong>' not in tc:
            errori.append(f"40: calcolatore: riga {r['id']} ({r['punti']} punti) non in tabella con le parole ufficiali")
        if r["legge"] and f"Schedule 6D, item {r['voce']}" not in tc:
            errori.append(f"40: calcolatore: riga {r['id']} senza la voce della Schedule 6D")
    for f in ("pts189", "pts190", "pts491", "reg3") if tc else ():
        if html.escape(D["fonti"][f].get("pubblico") or D["fonti"][f]["url"]) not in tc:
            errori.append(f"40: calcolatore: manca il link alla fonte {f}")
    m = re.search(r"data-punti-au data-k='([^']*)'", tc)
    K = json.loads(html.unescape(m.group(1))) if m else {}
    if not tc:
        pass
    elif not K or K.get("punti") != {r["id"]: r["punti"] for r in D["punti"]} or K.get("nomina") != {"189": 0, "190": 5, "491": 15} or K.get("soglia") != 65 or K.get("tetto") != 20:
        errori.append("40: calcolatore: i dati scritti nella pagina non sono quelli di dati/australia_visti.json")
    else:
        random.seed(40)
        per_cat = lambda c: [r["id"] for r in D["punti"] if r["categoria"] == c]
        casi = []
        for _ in range(400):
            si = tuple(x for x in ("spec", "studio_au", "anno_prof", "lingua", "regionale") if random.random() < 0.4)
            casi.append({"visto": random.choice(["189", "190", "491"]), "eta": random.choice(per_cat("eta") + ["no"]), "inglese": random.choice(per_cat("inglese") + ["no"]),
                         "estero": random.choice(per_cat("estero")), "australia": random.choice(per_cat("australia")), "titolo": random.choice(per_cat("titolo") + [""]),
                         "partner": random.choice(per_cat("partner") + [""]), **{x: "si" for x in si}})
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write("var window={},document={querySelectorAll:function(){return [];}};\n" + G.PUNTI_AV_JS +
                     f"\nvar K={json.dumps(K)},C={json.dumps(casi)};console.log(JSON.stringify(C.map(function(d){{var x=window.CALC_PUNTI_AU.calcola(K,d);return x.no?null:x.tot;}})));")
        r = subprocess.run(["node", fh.name], capture_output=True, text=True, timeout=120)
        os.unlink(fh.name)
        try:
            js = json.loads(r.stdout)
        except ValueError:
            js = None
            errori.append(f"40: calcolatore: node non ha dato un risultato ({r.stderr[:120]})")
        if js is not None:
            for d, x in zip(casi, js):
                py = G.calcola_av(d["visto"], None if d["eta"] == "no" else d["eta"], None if d["inglese"] == "no" else d["inglese"], d["estero"], d["australia"],
                                  d["titolo"], tuple(k for k in ("spec", "studio_au", "anno_prof", "lingua", "regionale") if d.get(k) == "si"), d["partner"])
                if (py[0] if py else None) != x:
                    errori.append(f"40: calcolatore: JS {x} diverso da Python {py and py[0]} per {d}")
                    break
            note.append(f"calcolatore: {len(casi)} casi JS = Python; massimo {max(x for x in js if x is not None)} punti")
    # pagina delle tariffe: tutte le voci
    tt = "" if tolta(G.SEZ_AV_TAR) else html.unescape(leggi(G.SEZ_AV_TAR + "index.html"))   # 26/12/2026: pagina tolta (controllo 44)
    for visto, t in D["tariffe"].items() if tt else ():
        for r in t["righe"]:
            if r["frammento"] not in tt or any(f"AUD {n:,}" not in tt for n in r["importi"]):
                errori.append(f"40: tariffe: riga {visto}/{r['id']} senza frammento o importi")
    # collegamenti dalle pagine australiane; pagine dell'esperimento intatte
    for p in ("", G.SEZ_AU, G.SEZ_TEMPI_CER) if not tolta(G.SEZ_AV_CALC) else ():   # 26/12/2026: calcolatore tolto
        if G.SEZ_AV_CALC not in leggi(p + "index.html"):
            errori.append(f"40: {p or 'home'}: manca il link alla sezione")
    for f in (SITO / "visa-refusal-rates").glob("*/index.html"):
        if f.parent.name != "australia-visas" and G.SEZ_AV_CALC in f.read_text(encoding="utf-8"):
            errori.append(f"40: {f.parent.relative_to(SITO)}: link alla sezione in una pagina dei rifiuti che non è quella australiana")
    note.append("frasi misurate con volume: " + str(sum(1 for q in {k.split('|', 1)[1] for k in D['domanda']['query']} if volume(q) > 0))
                + f" su {len({k.split('|', 1)[1] for k in D['domanda']['query']})} (misura del {D['domanda']['data']})")
    if online:
        spec = importlib.util.spec_from_file_location("au_visti_racc", SITO.parent / "raccolta" / "australia_visti.py")
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        random.seed()
        scelte = random.sample(sorted(k for k in L if not k.startswith("me_")), 6)
        cache = {}

        def testo_fonte(fk):
            if fk not in cache:
                st, b = R.get(D["fonti"][fk]["url"], tentativi=2)
                cache[fk] = R.testo(b, bool(R.FONTI[fk].get("legge"))) if st == 200 else None
            return cache[fk]
        for k in scelte:
            x = testo_fonte(L[k]["fonte"])
            if x is None:
                avviso(40, f"{k}: fonte {L[k]['fonte']} non raggiungibile ora")
            elif L[k]["frammento"] not in x:
                errori.append(f"40: frammento {k} non più presente in {L[k]['fonte']}: rileggere la fonte")
        x = testo_fonte("reg_ultima")
        if x is not None and D["compilazione"]["id"] not in x:
            errori.append(f"40: la compilazione in vigore delle Migration Regulations non è più la {D['compilazione']['id']}: rilanciare raccolta/australia_visti.py e rileggere")
        note.append(f"riletti online: {len(scelte)} frammenti; compilazione in vigore {'= ' + D['compilazione']['id'] if x and D['compilazione']['id'] in x else 'non controllata'}")
    return errori, len(trovate), note


def controlla_stessa_naz_lastmod():
    """43. Riga «More about <Paese>» e lastmod mosso solo da un cambio di contenuto (non dalle date di lettura)."""
    errori = []
    mesi = "January|February|March|April|May|June|July|August|September|October|November|December"
    r_data = re.compile(r"\b((?:[Dd]ownloaded|[Rr]ead|[Cc]hecked|[Vv]erified)(?: on)? )\d{1,2} (?:" + mesi + r") \d{4}\b")
    r_data_es = re.compile(r"\b((?:[Ll]e[ií]d[oa]s?|[Ll]id[oa]s?|[Cc]onsultad[oa]s?|[Dd]escargad[oa]s?|[Dd]escarregad[oa]s?) (?:el|em) )\d{1,2} de [a-zç]+ de \d{4}\b")
    sitemap = sitemap_completa()
    paesi = {f"visa-refusal-rates/{s}/" for s in G.SLUG_RIF.values()}
    n_righe = n_link = 0
    for f in SITO.rglob("*.html"):
        r = f.relative_to(SITO).as_posix()
        p = r[:-len("index.html")] if r.endswith("index.html") else r
        t = f.read_text(encoding="utf-8")
        blocchi = re.findall(r"<!--stessa-naz-->(.*?)<!--/stessa-naz-->", t, re.S)
        if p not in paesi:
            if blocchi or 'class="small naz"' in t:
                errori.append(f"43: riga «More about» in una pagina che non è una pagina Paese dei rifiuti: {p}")
            continue
        if len(blocchi) != 1:
            errori.append(f"43: {p}: {len(blocchi)} blocchi «More about» (atteso 1)")
            continue
        link = re.findall(r'<a href="\.\./\.\./([^"]+)"', blocchi[0])
        if blocchi[0]:
            n_righe += 1
            n_link += len(link)
            if not 1 <= len(link) <= 3 or len(link) != blocchi[0].count("<a "):
                errori.append(f"43: {p}: {blocchi[0].count('<a ')} link nella riga")
        fuori = re.sub(r"<!--stessa-naz-->.*?<!--/stessa-naz-->", "", t, flags=re.S)
        for d in link:
            if f"{G.URL_SITO}/{d}" not in sitemap and d not in SFOLTITE_V or not d.startswith(("moved-to/", "uk-english-test/", "nurses-abroad/")) or d.count("/") != 2:
                errori.append(f"43: {p}: link della riga non ammesso o fuori sitemap: {d}")
            if f'href="../../{d}"' in fuori:
                errori.append(f"43: {p}: {d} è già linkata fuori dalla riga")
        if G.impronta_contenuto(t) != G.impronta_contenuto(fuori):
            errori.append(f"43: {p}: la riga entra nell'impronta del lastmod")
    n_t43 = sum(1 for p in TOLTE_2_V if p in paesi)   # 26/12/2026: pagine Paese tolte con il secondo sfoltimento
    if n_righe + n_t43 < 20:   # 5/12/2026: erano 30; con le pagine tolte dal sito (controllo 44) le righe con almeno un link sono meno
        errori.append(f"43: solo {n_righe} righe «More about» con link")
    # l'impronta non deve vedere le date di lettura/scaricamento
    provate = 0
    for f in sorted(SITO.rglob("index.html"))[::25]:
        t = f.read_text(encoding="utf-8")
        t2 = r_data_es.sub(r"\g<1>3 de enero de 2001", r_data.sub(r"\g<1>3 January 2001", t))
        if t2 != t:
            provate += 1
            if G.impronta_contenuto(t) != G.impronta_contenuto(t2):
                errori.append(f"43: {f.relative_to(SITO)}: l'impronta cambia con la sola data di lettura/scaricamento")
    if not provate:
        errori.append("43: nessuna pagina con date di lettura da provare")
    # lastmod mosso rispetto al commit HEAD solo dove il contenuto cambia davvero
    def pulisci(t):
        t = re.sub(r"<!--(stessa-naz|piu-usate)-->.*?<!--/\1-->", "", t, flags=re.S)
        t = re.sub(r'<time class="agg-t" datetime="[^"]*">[^<]*</time>', "", t)
        t = re.sub(r'"dateModified":\s*"[^"]*"', "", t)
        t = G.senza_date_lettura(t)   # 6/12/2026: le stesse date di lettura che genera.py toglie dall'impronta (anche la colonna «Source»)
        pezzi = [re.search(r"<title>(.*?)</title>", t, re.S), re.search(r'<meta name="description" content="(.*?)">', t, re.S),
                 re.search(r'<main id="main">(.*?)</main>', t, re.S)]
        return "\n".join(m.group(1) if m else "" for m in pezzi) + "\n".join(re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S))
    radice = str(G.RADICE.parent)
    try:
        prima = json.loads(subprocess.run(["git", "-C", radice, "show", "HEAD:visaincome/dati/lastmod.json"], capture_output=True, text=True,
                                          timeout=60, check=True).stdout)["pagine"]
    except (OSError, subprocess.SubprocessError, ValueError):
        avviso(43, "git non disponibile: confronto del lastmod con il commit HEAD saltato")
        return errori, n_righe, n_link, provate, 0
    ora = json.loads((G.DATI / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    mossi = [u for u in ora if u in prima and ora[u][0] != prima[u][0]]
    for u in mossi:
        file = f"visaincome/sito/{u if u.endswith('.html') else u + 'index.html'}"
        r = subprocess.run(["git", "-C", radice, "show", f"HEAD:{file}"], capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and pulisci(r.stdout) == pulisci((G.RADICE.parent / file).read_text(encoding="utf-8")):
            errori.append(f"43: {u}: lastmod spostato ({prima[u][0]} -> {ora[u][0]}) ma la pagina cambia solo nelle date di lettura o nei blocchi di link")
    return errori, n_righe, n_link, provate, len(mossi)


# ---------------------------------------------------------------- 45. Formato «facile da citare» fuori dall'esperimento (5/12/2026)
def pagine_formato_esteso():
    """Pagine che devono avere il formato esteso (elenco rifatto qui, non letto da genera.PAGINE_FMT): percorso -> gruppo.
    Secondo valore: pagine degli stessi gruppi fuori indice (in scala o uscite con lo sfoltimento), che NON devono averlo."""
    E = json.loads((SITO.parent / "dati" / "esperimento_citazioni.json").read_text(encoding="utf-8"))
    rif = "visa-refusal-rates/"
    attese = {f"{rif}{G.SLUG_RIF[p]}/easiest-schengen-visa/": "facile" for p in G.PAESI_FACILE}
    attese.update({f"{rif}{h}/": "hub" for h in ("uk", "australia-visas", "new-zealand-visas", "canada-visas")})
    attese.update({f"{rif}{s}/": "escluso" for s in E["escluse"]})
    attese.update({rif: "generale", f"{rif}multiple-entry-schengen-visa/": "generale"})
    for sez, g in (("uk-english-test/", "selt"), ("australian-citizenship-ceremony-wait-times/", "cer")):
        for f in (SITO / sez).rglob("index.html"):
            attese[f.relative_to(SITO).as_posix()[:-len("index.html")]] = g
    sitemap = sitemap_completa()
    attese = {p: g for p, g in attese.items() if not tolta(p)}   # 26/12/2026: pagine tolte con il secondo sfoltimento (controllo 44)
    dentro = {p: g for p, g in attese.items() if f"<loc>{G.URL_SITO}/{p}</loc>" in sitemap}
    return dentro, {p: g for p, g in attese.items() if p not in dentro}


def controlla_formato_esteso():
    """45. Formato esteso (PIANO-CHATGPT-2026-11-29, azioni V2 e V3) presente dove deve, assente dal gruppo di controllo, e pagine
    dell'esperimento identiche alle impronte salvate."""
    import hashlib
    errori = []
    E = json.loads((SITO.parent / "dati" / "esperimento_citazioni.json").read_text(encoding="utf-8"))
    reg = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    R = json.loads((SITO.parent / "dati" / "rifiuti.json").read_text(encoding="utf-8"))
    C = json.loads((SITO.parent / "dati" / "cerimonie.json").read_text(encoding="utf-8"))
    anni = sorted(R["schengen"], key=int)
    a1, a0 = anni[-1], anni[-2]
    slug_p = {G.SLUG_RIF[p]: p for p in G.PAESI_RIF}
    dentro, fuori = pagine_formato_esteso()
    conti = {}
    for g in dentro.values():
        conti[g] = conti.get(g, 0) + 1
    # 26/12/2026: le pagine tolte con il secondo sfoltimento contano tra le attese (controllo 44)
    t_fac = sum(1 for p in G.PAESI_FACILE if tolta(f"visa-refusal-rates/{G.SLUG_RIF[p]}/easiest-schengen-visa/"))
    t_esc = sum(1 for s in E["escluse"] if tolta(f"visa-refusal-rates/{s}/"))
    if conti.get("facile", 0) + t_fac < 30 or conti.get("hub") != 4 or conti.get("escluso", 0) + t_esc != len(E["escluse"]) or conti.get("generale") != 2:
        errori.append(f"45: pagine del formato esteso (V2) in indice diverse dalle attese: {conti}")
    sottili_g = {g: sum(1 for p, x in fuori.items() if x == g and p in SOTTILI_V) for g in ("selt", "cer")}   # 15/12/2026: online ma fuori indice
    # 29/12/2026: dopo l'unione dei 26 council restano l'indice e le 6 pagine di Stato (controllo 44, parte «29/12»)
    if conti.get("selt", 0) + sottili_g["selt"] < 20 or conti.get("cer", 0) + sottili_g["cer"] != 1 + sum(1 for s in G.STATI_PAG_CER if not tolta(f"{G.SEZ_CER}{G.SLUG_STATI_CER[s]}/")):
        errori.append(f"45: poche pagine SELT o cerimonie in indice con il formato: {conti}")
    esperimento = {f"visa-refusal-rates/{s}/" for s in E["trattate"] + E["controllo"]}
    if esperimento & (set(dentro) | set(fuori)):
        errori.append("45: una pagina dell'esperimento è nell'elenco del formato esteso")

    def per_stato(anno, paese):   # Stato -> [domande, uniformi, LTV, non rilasciati]
        out = {}
        for r in R["schengen"][anno]:
            if r[1] == paese:
                v = out.setdefault(r[0], [0, 0, 0, 0])
                for i in range(4):
                    v[i] += r[3 + i]
        return out

    def pc(n, d):
        return f"{n / d * 100:.1f}%"

    for p, g in sorted(dentro.items()):
        t = leggi(p + "index.html")
        hero = re.search(r'<section class="hero">.*?</section>', t, re.S)
        riga = re.search(r'<h1[^>]*>.*?</h1>\n<p class="agg">Updated on <time class="agg-t" datetime="(\d{4}-\d{2}-\d{2})">([^<]+)</time> · Data: [^<]{8,}</p>\n',
                         hero.group(0) if hero else "", re.S)
        if not riga or t.count('class="agg"') != 1 or riga.group(2) != G.data_lunga(riga.group(1)):
            errori.append(f"45: {p}: riga «Updated on» mancante, doppia o non subito sotto l'H1")
            continue
        d = riga.group(1)
        lds = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        date_ld = [x["dateModified"] for x in lds if "dateModified" in x]
        if any("datePublished" in x for x in lds):
            errori.append(f"45: {p}: datePublished aggiunto")
        if g == "cer":
            # la data è quella di pubblicazione della lista di Home Affairs (lo stesso dateModified di prima), mai la data di oggi
            if d != C["lista"]["modificata"] or date_ld != [d]:
                errori.append(f"45: {p}: data visibile {d} diversa dalla pubblicazione della lista ({C['lista']['modificata']}) o dal dateModified {date_ld}")
        else:
            wp = [x for x in lds if x.get("@type") == "WebPage"]
            if d != reg.get(p, [None])[0] or len(wp) != 1 or wp[0].get("dateModified") != d or wp[0].get("url") != f"{G.URL_SITO}/{p}" or set(date_ld) != {d}:
                errori.append(f"45: {p}: data visibile {d} o dateModified diversi dal lastmod del registro ({reg.get(p, [None])[0]})")
        kf = re.search(r'<section class="card kf" id="key-figures".*?</section>', t, re.S)
        if g in ("selt", "cer", "escluso"):   # 29/12/2026 (revisione): pagine Paese dei rifiuti senza «Key figures» (ripeteva il riquadro dei numeri)
            if kf:
                errori.append(f"45: {p}: riquadro Key figures non previsto in questa sezione")
            continue
        if not kf or t.count('id="key-figures"') != 1 or t.index('id="key-figures"') > t.index('class="card summary"'):
            errori.append(f"45: {p}: riquadro Key figures mancante, doppio o non in cima")
            continue
        kf = kf.group(0)
        frasi = re.findall(r"<li>(.*?)</li>", kf, re.S)
        if not 3 <= len(frasi) <= 5 or any(not re.search(r"\b20\d\d\b", x) or not x.rstrip().endswith(".") or "<b>" not in x for x in frasi):
            errori.append(f"45: {p}: il riquadro non ha 3-5 frasi complete con l'anno e una cifra")
        fonte = re.search(r'<p class="fonte">Source: .*?</p>', kf, re.S)
        if not fonte or 'href="http' not in fonte.group(0) or "downloaded on " not in fonte.group(0) or "data.csv" in kf:
            errori.append(f"45: {p}: fonte del riquadro senza link o data di scaricamento, o link a un data.csv che non esiste")
        # nessuna cifra nuova: ogni valore in grassetto del riquadro è già nel resto della pagina
        resto = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<main id="main">(.*?)</main>', t, re.S).group(1).replace(kf, "")))
        nuove = [b for b in re.findall(r"<b>([^<]+)</b>", kf) if html.unescape(b) not in resto]
        if nuove:
            errori.append(f"45: {p}: cifre del riquadro che la pagina non mostra altrove: {nuove}")
        # ricalcolo indipendente da dati/rifiuti.json per le pagine Paese e le classifiche
        if g == "escluso":
            st1, st0 = per_stato(a1, slug_p[p.split("/")[1]]), per_stato(a0, slug_p[p.split("/")[1]])
            T1 = [sum(v[i] for v in st1.values()) for i in range(4)]
            T0 = [sum(v[i] for v in st0.values()) for i in range(4)]
            dec1, dec0 = sum(T1[1:]), sum(T0[1:])
            attesi = [f"{T1[0]:,}", pc(T1[3], dec1), f"{T1[3]:,}", f"{dec1:,}", f"{T1[1]:,}"] + ([pc(T0[3], dec0)] if dec0 else [])
            if re.findall(r"<b>([^<]+)</b>", kf) != attesi:
                errori.append(f"45: {p}: numeri del riquadro diversi dal ricalcolo {attesi}")
        elif g == "facile":
            st = {s: v for s, v in per_stato(a1, slug_p[p.split("/")[1]]).items() if sum(v[1:]) >= G.SOGLIA_CLASSIFICA}
            tassi = {s: v[3] / sum(v[1:]) for s, v in st.items()}
            b = [html.unescape(x) for x in re.findall(r"<b>([^<]+)</b>", kf)]
            for i, estremo in ((0, min(tassi.values())), (4, max(tassi.values()))):
                s = b[i] if len(b) > i + 3 else None
                if s not in st or tassi[s] != estremo or b[i + 1:i + 4] != [pc(st[s][3], sum(st[s][1:])), f"{st[s][3]:,}", f"{sum(st[s][1:]):,}"]:
                    errori.append(f"45: {p}: Stato con il tasso {'più basso' if i == 0 else 'più alto'} o sue cifre diversi dal ricalcolo")
            if f"among the {len(st)} Schengen countries" not in kf:
                errori.append(f"45: {p}: numero degli Stati in classifica diverso dal ricalcolo ({len(st)})")
    # pagine degli stessi gruppi fuori indice: senza formato
    for p in sorted(fuori):
        if p in SOTTILI_V:   # 15/12/2026: una pagina sottile fuori indice resta com'è, formato compreso
            continue
        t = leggi(p + "index.html")
        if 'class="agg"' in t or 'id="key-figures"' in t:
            errori.append(f"45: {p}: pagina fuori indice con il formato esteso")
    # esperimento: controllo senza formato e identico byte per byte; trattate identiche byte per byte all'impronta salvata.
    # 5/12/2026: a esperimento chiuso le pagine non sono più ferme (il formato va a tutte: controllo 25) e le impronte non si confrontano più
    chiuso = bool(E.get("chiuso_il"))
    for s in ([] if chiuso else E["controllo"]):
        t = leggi(f"visa-refusal-rates/{s}/index.html")
        if any(m in t for m in ('class="agg"', 'id="key-figures"', '"dateModified"', "Updated on", "Key figures")):
            errori.append(f"45: {s} (controllo): elementi del formato")
        if hashlib.sha256(t.encode("utf-8")).hexdigest() != E["impronte_controllo"].get(s, {}).get("file_sha256"):
            errori.append(f"45: {s} (controllo): file diverso dall'impronta salvata (raccolta/esperimento_citazioni.py impronte, solo dopo un cambio voluto e uguale nei due gruppi)")
    it = E.get("impronte_trattate", {})
    if sorted(it) != sorted(E["trattate"]):
        errori.append("45: impronte delle pagine trattate mancanti in dati/esperimento_citazioni.json (raccolta/esperimento_citazioni.py impronte)")
    for s in ([] if chiuso else E["trattate"]):
        for nome in ("index.html", "data.csv"):
            f = SITO / "visa-refusal-rates" / s / nome
            if s in it and (not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != it[s].get(nome)):
                errori.append(f"45: {s} (trattata): {nome} diverso dall'impronta salvata")
    return errori, conti, len(fuori)


# ---------------------------------------------------------------- 44. Rimozione del 5/12/2026 (STUDIO-ADSENSE-RECUPERO-2026-12-05.md, V1-V4, V6)
# Sostituisce il controllo dello sfoltimento del 4/12 (tetti del 30% e del 60%, eccezioni, pagine noindex ancora online): quelle pagine
# non esistono più. Rifatto qui con codice proprio; regole, soglie e date sono scritte qui: se genera.py o raccolta/rimozione.py cambiano
# le loro, i file non coincidono più e il controllo fallisce.
RM_GIORNO, RM_INIZIO_VISITE, RM_SOGLIA_RIENTRO = "2026-12-05", "2026-10-17", 3
RM_HOST_VECCHIO = "https://visa-income-checker.netlify.app"
RM_HOST_RAMO = "https://ccr-b7fd6b9e-n096cr--visa-income-checker.netlify.app"   # 29/12/2026 (audit, punto 10): anche il ramo in un salto
RM3_CHIAVE, RM3_GIORNO = "unione_2026_12_29", "2026-12-29"
RM_FILE = "_redirects"
# 26/12/2026, secondo sfoltimento (chiave "sfoltimento_2026_12_26" di dati/rimozione.json, regole in raccolta/rimozione.py). Regole, date e
# file scritti qui e ricontrollati con codice proprio (controlla_secondo_giro): pagine in indice al commit con 0 visite nel periodo, tranne
# home, primo livello, menu e piè di pagina, pagine sopra una pagina che resta; 301 verso la pagina più vicina sopra di lei che resta
# (l'indice della sezione per il secondo livello; la home se non resta niente) con l'ancora della riga; i 301 del primo giro verso una pagina tolta qui arrivano all'arrivo finale in un salto.
RM2_CHIAVE, RM2_GIORNO, RM2_PERIODO = "sfoltimento_2026_12_26", "2026-12-26", "2026-11-01 / 2026-12-25"
RM2_VISITE = SITO.parent.parent / "studio-business" / "strumenti" / "visa_visite_nov_dic.json"


def _rm_arrivo_finale(arrivo, rinvii):
    """Arrivo di un 301 dopo aver seguito i 301 delle pagine tolte (catena primo giro -> secondo giro)."""
    for _ in range(5):
        if arrivo is None or arrivo.split("#")[0] not in rinvii:
            return arrivo
        arrivo = rinvii[arrivo.split("#")[0]]
    return "catena troppo lunga"


def _rm_link(percorso, frammento):
    """Percorsi del sito linkati (href relativi) in un frammento della pagina `percorso`."""
    import posixpath
    base = "/" + (percorso if percorso.endswith("/") or not percorso else posixpath.dirname(percorso) + "/" if "/" in percorso else "")
    out = set()
    for h in re.findall(r'href="([^"#?]*)', frammento):
        if not h or re.match(r"[a-z][a-z0-9+.-]*:|//", h):
            continue
        q = posixpath.normpath(posixpath.join(base, h)).lstrip("/")
        out.add("" if q in ("", ".") else q + "/" if h.endswith("/") or "." not in q.rsplit("/", 1)[-1] else q)
    return out


def controlla_secondo_giro(pagine, sitemap):
    """44, parte «26/12» (secondo sfoltimento). pagine = {percorso: html} del sito scritto, sitemap = URL della sitemap. Ricontrolla:
    a) intestazione (giorno, periodo, file delle visite), nessuna pagina in due giri, «visite» = 0 e = file delle visite;
    b) con git: elenco rifatto dal sito del commit scritto nel file (sitemap = in indice prima; 0 visite; eccezioni: home, primo livello,
       link del menu o del piè di pagina, pagine sopra una pagina che resta) = pagine tolte, e motivi delle tenute senza visite uguali;
    c) ogni pagina con almeno 1 visita in indice al commit è ancora in indice (o sottile fuori indice: controllo 48);
    d) arrivo = la pagina più vicina sopra la pagina tolta nel percorso che esiste nel sito scritto (per il secondo livello l'indice
       della sezione; la home se sopra non resta niente); ancora «r-…» = id di una riga <tr> della pagina di arrivo, con il nome
       «r-<percorso sotto l'arrivo>»; ogni altra ancora = id già presente nella pagina di arrivo;
    e) nessuna pagina tolta è sopra una pagina che esiste (briciole) o è linkata dal menu o dal piè di pagina di una pagina online.
    Ritorna (errori, conteggi)."""
    import io
    import tarfile
    errori = []
    G2 = RIMOZIONE_V.get(RM2_CHIAVE)
    if not G2:
        return ["44 (26/12): manca la chiave del secondo sfoltimento in dati/rimozione.json"], {}
    tolte, tenute = G2["tolte"], G2["tenute_senza_visite"]
    vis = json.loads(RM2_VISITE.read_text(encoding="utf-8"))
    visite = lambda p: vis.get(p.strip("/"), 0)   # noqa: E731
    if G2.get("fatto_il") != RM2_GIORNO or G2.get("periodo_visite") != RM2_PERIODO \
            or G2.get("fonte_visite") != RM2_VISITE.relative_to(SITO.parent.parent).as_posix():
        errori.append("44 (26/12): giorno, periodo o file delle visite del secondo sfoltimento diversi da quelli scritti in verifica.py")
    if set(tolte) & (set(RIMOZIONE_V["rimosse"]) | set(RIMOZIONE_V["unite"])) or set(tolte) & set(tenute):
        errori.append("44 (26/12): una pagina è in due elenchi")
    for p, x in tolte.items():
        if x.get("visite") != 0 or visite(p) != 0:
            errori.append(f"44 (26/12): {p}: tolta con visite (scritte {x.get('visite')}, nel file {visite(p)})")
    # b) elenco rifatto dal sito del commit
    ricalcolo = "non ricalcolato (git non disponibile)"
    try:
        tar = subprocess.run(["git", "-C", str(SITO.parent.parent), "archive", G2["commit_pubblicato"], "visaincome/sito"],
                             capture_output=True, check=True, timeout=120).stdout
    except (OSError, subprocess.SubprocessError):
        tar = None
    if tar:
        prima, ind = {}, set()
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            for m in t.getmembers():
                if not m.isfile():
                    continue
                n = m.name[len("visaincome/sito/"):]
                if n.endswith(".html"):
                    prima[n[:-len("index.html")] if n.endswith("index.html") else n] = t.extractfile(m).read().decode("utf-8")
                elif n.startswith("sitemap-") and n.endswith(".xml") and "vecchi" not in n:
                    ind |= {u[len(G.URL_SITO) + 1:] for u in re.findall(r"<loc>(.*?)</loc>", t.extractfile(m).read().decode("utf-8"))}
        nav = set()
        for p in ind:
            for b in re.findall(r'(?s)<nav class="menu".*?</nav>|<footer.*?</footer>', prima[p]):
                nav |= _rm_link(p, b)
        motivi = {p: ("home" if p == "" else "primo livello") if p.count("/") <= 1 else "menu o piè di pagina"
                  for p in ind if not visite(p) and (p.count("/") <= 1 or p in nav)}
        resta = {p for p in ind if visite(p)} | set(motivi)
        cambiato = True
        while cambiato:
            cambiato = False
            for p in sorted(resta):
                for i in range(1, p.rstrip("/").count("/") + 1):
                    a = "/".join(p.split("/")[:i]) + "/"
                    if a in ind and a not in resta:
                        resta.add(a)
                        motivi[a] = "sopra una pagina che resta"
                        cambiato = True
        if ind - resta != set(tolte) or motivi != tenute:
            errori.append(f"44 (26/12): elenco rifatto dal commit {G2['commit_pubblicato']} diverso da dati/rimozione.json: "
                          f"{sorted((ind - resta) ^ set(tolte))[:4]} {sorted(set(motivi.items()) ^ set(tenute.items()))[:2]}")
        if G2.get("in_indice_prima") != len(ind) or G2.get("con_visite") != sum(1 for p in ind if visite(p)):
            errori.append(f"44 (26/12): pagine in indice al commit {len(ind)} o con visite diverse dai conteggi scritti")
        # c) le pagine con visite restano
        ora = {u[len(G.URL_SITO) + 1:] for u in sitemap}
        for p in sorted(ind):
            if visite(p) and p not in ora and p not in SOTTILI_V and p not in TOLTE_3_V:   # 29/12/2026: unite con visite (controlla_terzo_giro)
                errori.append(f"44 (26/12): {p}: {visite(p)} visite nel periodo ma non è più in indice")
        ricalcolo = f"rifatto dal commit {G2['commit_pubblicato']}: {len(ind)} in indice, {len(ind) - len(resta)} tolte"
    # d) arrivi e ancore
    n_ancore = 0
    for p, x in sorted(tolte.items()):
        sopra = ["/".join(p.split("/")[:i]) + "/" for i in range(p.rstrip("/").count("/"), 0, -1)]
        sez = next((a for a in sopra if a in pagine and a not in tolte), "")
        arrivo, _, ancora = x["rinvio"].partition("#")
        if arrivo != sez or (ancora and arrivo == ""):
            errori.append(f"44 (26/12): {p}: il 301 porta a {x['rinvio'] or 'home'}, non alla pagina più vicina sopra di lei {sez or 'home'}")
            continue
        if ancora:
            n_ancore += 1
            t = pagine.get(arrivo, "")
            if ancora.startswith("r-"):
                riga = re.search(r'<tr id="' + re.escape(ancora) + r'"[^>]*>(.*?)</tr>', t, re.S)
                if not riga or ancora != "r-" + p[len(sez):].strip("/").replace("/", "-") and not any(
                        tolte.get(q, {}).get("rinvio") == x["rinvio"] and ancora == "r-" + q[len(sez):].strip("/").replace("/", "-") for q in tolte):
                    errori.append(f"44 (26/12): {p}: ancora #{ancora} senza una riga di tabella nella pagina di arrivo {arrivo}, o con un nome diverso")
            elif f'id="{ancora}"' not in t:
                errori.append(f"44 (26/12): {p}: ancora #{ancora} assente dall'indice {arrivo}")
    # e) briciole, menu, piè di pagina delle pagine online
    for q, t in pagine.items():
        for i in range(1, q.rstrip("/").count("/") + 1):
            if "/".join(q.split("/")[:i]) + "/" in tolte:
                errori.append(f"44 (26/12): {q} esiste ma la pagina sopra di lei nel percorso è stata tolta")
        for b in re.findall(r'(?s)<nav class="menu".*?</nav>|<footer.*?</footer>', t):
            for d in _rm_link(q if q != "404.html" else "", b) & set(tolte):
                errori.append(f"44 (26/12): {q or 'home'}: menu o piè di pagina linka la pagina tolta {d}")
    arrivi = {}
    for x in tolte.values():
        a = x["rinvio"].partition("#")[0]
        k = "home" if a == "" else "indice di sezione" if a.count("/") == 1 else "pagina sotto l'indice"
        arrivi[k] = arrivi.get(k, 0) + 1
    c = {"tolte": len(tolte), "tenute": len(tenute), "ancore": n_ancore, "ricalcolo": ricalcolo,
         "arrivi": ", ".join(f"{k} {v}" for k, v in sorted(arrivi.items())),
         "per_sezione": {}}
    for p in tolte:
        c["per_sezione"][p.split("/")[0]] = c["per_sezione"].get(p.split("/")[0], 0) + 1
    return errori, c


def controlla_rimozione():
    """44 (5/12/2026): le pagine fuori indice non sono più online. Ricontrolla sul sito scritto, da dati/rimozione.json (elenco congelato):
    a) nessun file per un indirizzo tolto (rimosso o unito a un indice);
    b) nessun link interno e nessun indirizzo scritto (JSON-LD, sitemap, CSV, mappe dei calcolatori) verso un indirizzo tolto;
    c) ogni indirizzo tolto ha la sua risposta: 301 in sito/_redirects (due righe: vecchio host netlify.app in un salto solo, e dominio)
       verso una pagina che esiste, è in indice e non è a sua volta tolta, con l'ancora presente nella pagina di arrivo; oppure nessuna
       regola (Netlify risponde 404 con la 404 del sito: nelle regole di rinvio di Netlify il 410 non esiste). La scelta è rifatta qui:
       301 se la pagina ha avuto almeno 1 visita dal 17/10 (dati/visite.json), o era nella sitemap del vecchio indirizzo
       (dati/vecchi_indirizzi.json), o era in indice fino al 4/12 (dati/sfoltimento_congelato.json), o è unita a un indice; altrimenti 404;
    d) sitemap = pagine in indice = tutte le pagine HTML tranne la 404 (nessun'altra pagina noindex); sitemap dei vecchi indirizzi solo
       con pagine che esistono; la regola generale del vecchio host resta in netlify.toml;
    e) nessuno script AdSense su pagine con meno di 200 parole proprie fuori dalle citazioni, o simili (≥ 0,6) a un'altra pagina della
       sezione, o rientrate in indice (misura del cancello indipendente del controllo 34);
    f) pagine rientrate: fuori indice prima, con almeno 3 visite, ora in indice; pagine unite: solo cerimonie australiane e test d'inglese;
    g) esperimento delle citazioni chiuso (il formato su tutte le 72 pagine è nel controllo 25).
    Ritorna (errori, conteggi)."""
    import posixpath
    errori = []
    R = RIMOZIONE_V
    rimosse, unite, rientrate = R["rimosse"], R["unite"], R["rientrate"]
    rinvii = {p: v["rinvio"] for d in (rimosse, unite) for p, v in d.items()}
    # 26/12/2026: pagine del secondo sfoltimento (controlla_secondo_giro) e arrivi finali dei 301 (catena primo giro -> secondo giro)
    tolte2 = R.get(RM2_CHIAVE, {}).get("tolte", {})
    tolte3 = R.get(RM3_CHIAVE, {}).get("tolte", {})   # 29/12/2026: unione alla pagina madre (controlla_terzo_giro)
    rientrate = {p: v for p, v in rientrate.items() if p not in tolte2 and p not in tolte3}
    rinvii_dati = dict(rinvii, **{p: v["rinvio"] for p, v in tolte2.items()}, **{p: v["rinvio"] for p, v in tolte3.items()})
    rinvii_finali = {p: _rm_arrivo_finale(a, rinvii_dati) for p, a in rinvii_dati.items()}
    if R.get("fatto_il") != RM_GIORNO or not str(R.get("periodo_visite", "")).startswith(RM_INIZIO_VISITE) or R.get("soglia_visite") != RM_SOGLIA_RIENTRO:
        errori.append("44: dati/rimozione.json: giorno, periodo delle visite o soglia diversi da quelli scritti in verifica.py")
    if set(rimosse) & set(unite) or (set(rimosse) | set(unite)) & set(R["rientrate"]) or len(rinvii) != len(rimosse) + len(unite):
        errori.append("44: dati/rimozione.json: una pagina è in due elenchi")
    if set(rinvii_dati) != G.TOLTE or set(rientrate) != G.RIENTRATE or G.RINVII != rinvii_finali:
        errori.append("44: l'elenco di genera.py (TOLTE, RIENTRATE, RINVII) è diverso da dati/rimozione.json")
    pagine = {}
    for f in SITO.rglob("*.html"):
        if re.fullmatch(r"google[0-9a-f]+\.html", f.name):
            continue
        r = f.relative_to(SITO).as_posix()
        pagine[r[:-len("index.html")] if r.endswith("index.html") else r] = f.read_text(encoding="utf-8")
    rinvii = rinvii_dati   # da qui: tutte le pagine tolte, dei due giri
    # a) nessun file
    for p in sorted(rinvii):
        if p in pagine or (SITO / p).exists():
            errori.append(f"44: {p} è nell'elenco delle pagine tolte ma esiste ancora in sito/")
    # b) nessun link e nessun indirizzo scritto
    n_link = 0
    for p, t in pagine.items():
        base = "" if p == "404.html" else (p if p.endswith("/") or p == "" else posixpath.dirname(p) + "/" if "/" in p else "")
        for h in set(re.findall(r'(?:href|src|action)="([^"]+)"', t)):
            h0 = h.split("#")[0].split("?")[0]
            if h0.startswith(G.URL_SITO + "/"):
                d = h0[len(G.URL_SITO) + 1:]
            elif h0.startswith("/") and not h0.startswith("//"):
                d = h0[1:]
            elif not h0 or re.match(r"[a-z][a-z0-9+.-]*:", h0) or h0.startswith("//"):
                continue
            else:
                d = posixpath.normpath(posixpath.join("/" + base, h0)).lstrip("/") + ("/" if h0.endswith("/") or h0 in (".", "..") else "")
            n_link += 1
            if d in rinvii or d + "/" in rinvii:
                errori.append(f"44: {p or 'home'}: link interno verso una pagina tolta ({h})")
    assoluti = re.compile(re.escape(G.URL_SITO) + r'/([A-Za-z0-9/_.-]*)')
    n_file = 0
    for f in SITO.rglob("*"):
        if not f.is_file() or f.suffix not in (".html", ".xml", ".json", ".csv", ".txt", ".js") or f.name == RM_FILE:
            continue
        n_file += 1
        t = f.read_text(encoding="utf-8", errors="replace")
        for d in set(assoluti.findall(t)):
            if d in rinvii:
                errori.append(f"44: {f.relative_to(SITO)}: indirizzo di una pagina tolta scritto nel file ({d})")
        if f.suffix == ".html" and "/" in f.relative_to(SITO).as_posix():   # mappe dei calcolatori: "nome":"sezione/pagina/"
            for d in set(re.findall(r'":"((?:[a-z0-9-]+/){2,})"', t)):
                if d in rinvii:
                    errori.append(f"44: {f.relative_to(SITO)}: percorso di una pagina tolta in una mappa di dati ({d})")
    # link scritti dal JS dei calcolatori con gli id dei dati (data-k): Mexico residency (consolati) e Study in Italy (enti)
    n_js = 0
    for p, t in pagine.items():
        for attr, sez_js, lista in ((" data-mx ", "mexico-residency/", "cons"), (" data-isee ", "study-in-italy/", "enti")):
            if attr not in t:
                continue
            m = re.search(re.escape(attr.rstrip()) + r"[^>]*? data-k='([^']*)'", t)
            k = json.loads(html.unescape(m.group(1))) if m else {}
            n_js += 1
            if "+rel+" not in t or not k.get(lista):
                errori.append(f"44: {p}: calcolatore senza i dati o senza i link attesi (controllo da rifare)")
            for x in k.get(lista, []):
                d = f"{sez_js}{x['id']}/"
                if (d in rinvii or d not in pagine) != (x["id"] in k.get("senza", [])):
                    errori.append(f"44: {p}: il calcolatore scrive un link a {d} che non esiste, o lo salta anche se la pagina esiste")
            if k.get("senza") and ("k.senza.indexOf(x.id)>=0?nome(k,x.id):" if lista == "cons" else "k.senza.indexOf(x.id)>=0?e.nome:") not in t:
                errori.append(f"44: {p}: il JS del calcolatore non salta i link dell'elenco «senza»")
    if n_js < 10:
        errori.append(f"44: solo {n_js} calcolatori con link dai dati trovati")
    # c) risposta di ogni indirizzo tolto
    fr = SITO / RM_FILE
    righe = [x for x in fr.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")] if fr.is_file() else []
    regole = {}
    for x in righe:
        parti = x.split()
        if len(parti) != 3 or parti[0] in regole:
            errori.append(f"44: {RM_FILE}: riga non valida o origine ripetuta: {x[:120]}")
            continue
        regole[parti[0]] = (parti[1], parti[2])
    V = json.loads((G.DATI / "visite.json").read_text(encoding="utf-8"))
    vis = V["visite"]
    if not V.get("periodo", "").startswith(RM_INIZIO_VISITE) or V.get("periodo") != R.get("periodo_visite"):
        errori.append(f"44: dati/visite.json è di un altro periodo ({V.get('periodo')}) rispetto all'elenco congelato ({R.get('periodo_visite')})")
    vecchi = set(json.loads((G.DATI / "vecchi_indirizzi.json").read_text(encoding="utf-8"))["percorsi"])
    cong = json.loads((G.DATI / "sfoltimento_congelato.json").read_text(encoding="utf-8"))
    gia_in_indice = set(cong["pagine"]) - set(cong["eccezioni"])
    sitemap = set(re.findall(r"<loc>(.*?)</loc>", sitemap_completa()))
    attese_regole, n301, n404, vis_301, vis_unite, n_catena = {}, 0, 0, 0, 0, 0
    for p, arrivo in sorted(rinvii.items()):
        v = vis.get(p, 0)
        if p in tolte2 or p in tolte3:   # 26/12 e 29/12/2026: regole dei giri in controlla_secondo_giro() e controlla_terzo_giro(); qui solo le righe del 301
            arrivo = rinvii_finali[p]
            attese_regole[f"{RM_HOST_VECCHIO}/{p}"] = (f"{G.URL_SITO}/{arrivo}", "301!")
            attese_regole[f"{RM_HOST_RAMO}/{p}"] = (f"{G.URL_SITO}/{arrivo}", "301!")
            attese_regole[f"/{p}"] = (f"/{arrivo}", "301")
            pag_arrivo, _, ancora = arrivo.partition("#")
            if pag_arrivo in rinvii or pag_arrivo not in pagine or f"{G.URL_SITO}/{pag_arrivo}" not in sitemap:
                errori.append(f"44: {p}: il 301 porta a {pag_arrivo or 'home'}, che non esiste, non è in indice o è a sua volta tolta")
            elif ancora and f'id="{ancora}"' not in pagine[pag_arrivo]:
                errori.append(f"44: {p}: l'ancora #{ancora} non c'è nella pagina di arrivo {pag_arrivo}")
            continue
        if p in rimosse and v != rimosse[p].get("visite"):
            errori.append(f"44: {p}: visite scritte nell'elenco ({rimosse[p].get('visite')}) diverse da dati/visite.json ({v})")
        if p in rimosse and v >= RM_SOGLIA_RIENTRO:
            errori.append(f"44: {p} rimossa con {v} visite: con almeno {RM_SOGLIA_RIENTRO} doveva rientrare in indice")
        vuole_301 = p in unite or v >= 1 or p in vecchi or p in gia_in_indice
        if vuole_301 != (arrivo is not None):
            errori.append(f"44: {p}: {'manca il 301' if vuole_301 else '301 non previsto dalla regola'} (visite {v}, vecchio indirizzo {p in vecchi}, in indice fino al 4/12 {p in gia_in_indice})")
        if arrivo is None:
            n404 += 1
            continue
        if rinvii_finali[p] != arrivo:   # 26/12/2026: arrivo tolto nel secondo giro, il 301 va all'arrivo finale in un salto
            n_catena += 1
            arrivo = rinvii_finali[p]
        n301 += 1
        vis_301 += v if p in rimosse else 0
        vis_unite += v if p in unite else 0
        attese_regole[f"{RM_HOST_VECCHIO}/{p}"] = (f"{G.URL_SITO}/{arrivo}", "301!")
        attese_regole[f"{RM_HOST_RAMO}/{p}"] = (f"{G.URL_SITO}/{arrivo}", "301!")
        attese_regole[f"/{p}"] = (f"/{arrivo}", "301")
        pag_arrivo, _, ancora = arrivo.partition("#")
        if pag_arrivo in rinvii or pag_arrivo not in pagine or f"{G.URL_SITO}/{pag_arrivo}" not in sitemap:
            errori.append(f"44: {p}: il 301 porta a {pag_arrivo or 'home'}, che non esiste, non è in indice o è a sua volta tolta")
        elif ancora and f'id="{ancora}"' not in pagine[pag_arrivo]:
            errori.append(f"44: {p}: l'ancora #{ancora} non c'è nella pagina di arrivo {pag_arrivo}")
        # (la pagina di uno Stato delle cerimonie porta all'indice senza ancora: lì c'è la tabella degli Stati)
        if p in unite and (not ancora and p != "australian-citizenship-ceremony-wait-times/northern-territory/" or not p.startswith(pag_arrivo)
                           or pag_arrivo not in ("australian-citizenship-ceremony-wait-times/", "uk-english-test/")):
            errori.append(f"44: {p}: pagina unita senza ancora nell'indice della sua sezione ({arrivo})")
        if p in rimosse and not (pag_arrivo == "" or p.startswith(pag_arrivo)):
            errori.append(f"44: {p}: il 301 non porta a una pagina sopra di lei nel percorso né alla home ({arrivo})")
    if regole != attese_regole:
        diff = sorted(set(regole.items()) ^ set(attese_regole.items()))
        errori.append(f"44: {RM_FILE}: {len(regole)} regole, attese {len(attese_regole)} (tre per ogni pagina con il 301: vecchio host, ramo, dominio); es. {diff[:2]}")
    ultima_assoluta = max((i for i, x in enumerate(righe) if x.startswith("http")), default=-1)
    prima_relativa = min((i for i, x in enumerate(righe) if x.startswith("/")), default=len(righe))
    if ultima_assoluta > prima_relativa:   # 29/12/2026 (audit, punto 10): una relativa prima di un'assoluta fa due salti sul ramo
        errori.append(f"44: {RM_FILE}: righe assolute dopo la prima riga relativa (riga {prima_relativa + 1})")
    for o in regole:   # una regola non deve coprire una pagina che esiste
        if o.startswith("/") and o[1:] in pagine:
            errori.append(f"44: {RM_FILE}: regola su un indirizzo che esiste ({o})")
    toml = (SITO / "netlify.toml").read_text(encoding="utf-8")
    if f'from = "{RM_HOST_VECCHIO}/*"' not in toml or f'to = "{G.URL_SITO}/:splat"' not in toml or "status = 410" in toml:
        errori.append("44: netlify.toml: manca la regola generale del vecchio indirizzo (301 pagina per pagina)")
    # d) sitemap = pagine in indice = tutte le pagine tranne la 404
    noindex = {p for p, t in pagine.items() if re.search(r'<meta\s+name="robots"\s+content="noindex', t)}
    if noindex - SOTTILI_V != {"404.html"}:   # 15/12/2026: le pagine sottili fuori indice sono ammesse (controllo 48)
        errori.append(f"44: pagine noindex online oltre alla 404 e alle pagine sottili: {sorted(noindex - SOTTILI_V - {'404.html'})[:5]}")
    in_indice = {f"{G.URL_SITO}/{p}" for p in pagine if p not in noindex}
    if sitemap != in_indice:
        errori.append(f"44: sitemap ({len(sitemap)}) diverse dalle pagine in indice ({len(in_indice)}): {sorted(sitemap ^ in_indice)[:3]}")
    for p, t in pagine.items():
        if p not in noindex and f'<link rel="canonical" href="{G.URL_SITO}/{p}">' not in t:
            errori.append(f"44: {p or 'home'}: pagina in indice senza il suo canonical")
    vecchi_sm = re.findall(r"<loc>(.*?)</loc>", (SITO / G.SITEMAP_VECCHI).read_text(encoding="utf-8"))
    for u in vecchi_sm:
        d = u[len(RM_HOST_VECCHIO) + 1:] if u.startswith(RM_HOST_VECCHIO + "/") else None
        if d is None or d in rinvii or d not in pagine or d in noindex:
            errori.append(f"44: {G.SITEMAP_VECCHI}: indirizzo di una pagina tolta, inesistente o fuori indice ({u})")
    # 26/12/2026: in indice = in indice prima del secondo giro − tolte il 26/12 − sottili; e in indice prima del secondo giro = in indice
    # prima del primo − unite + rientrate (il sito non ha avuto pagine nuove tra i due giri)
    G2 = R.get(RM2_CHIAVE, {})
    G3 = R.get(RM3_CHIAVE, {})
    atteso_indice = G2.get("in_indice_prima", 0) - len(tolte2) - len(tolte3) - len(SOTTILI_V)
    if G3.get("in_indice_prima") != G2.get("in_indice_prima", 0) - len(tolte2):
        errori.append(f"44 (29/12): in_indice_prima dell'unione ({G3.get('in_indice_prima')}) diverso da in indice dopo il 26/12")
    if len(in_indice) != atteso_indice or R.get("fuori_indice_prima") != len(rimosse) + len(R["rientrate"]) \
            or R.get("pagine_online_prima") != R.get("in_indice_prima", 0) + R.get("fuori_indice_prima", 0) \
            or G2.get("in_indice_prima") != R.get("in_indice_prima", 0) - len(unite) + len(R["rientrate"]):
        errori.append(f"44: pagine in indice {len(in_indice)}, attese {atteso_indice} (in indice prima del 26/12 − tolte il 26/12 − unite il 29/12 − sottili), "
                      "o conteggi di dati/rimozione.json incoerenti")
    # e) pubblicità solo dove c'è contenuto proprio
    e_c, uniche, sotto = cancello_indipendente()
    errori += [x.replace("34 (cancello)", "44 (cancello)") for x in e_c]
    simili = _CANCELLO["simili"]
    con_ads = [p for p, t in pagine.items() if JS_ADSENSE in t]
    for p in sorted(ATTESA_ADS_V - {u[len(G.URL_SITO) + 1:] for u in in_indice}):
        errori.append(f"44: {p}: in dati/adsense_in_attesa.json ma non è una pagina in indice")
    for p in con_ads:
        if uniche.get(p, 0) < SOGLIA_PAROLE_UNICHE or p in simili or p in rientrate or p in noindex or p in ATTESA_ADS_V:
            errori.append(f"44: {p or 'home'}: script AdSense con {uniche.get(p)} parole proprie, somiglianza {simili.get(p, 0):.2f}, o pagina rientrata")
    # f) rientrate e unite
    for p, v in rientrate.items():
        if v < RM_SOGLIA_RIENTRO or vis.get(p, 0) != v or p not in pagine or p in noindex or f"{G.URL_SITO}/{p}" not in sitemap or not G.fuori_indice(p):
            errori.append(f"44: {p}: pagina rientrata senza le visite scritte, non in indice, o che non era fuori indice")
        t = pagine.get(p, "")
        if JS_ADSENSE in t or 'rel="sponsored' in t or 'class="card aff-r"' in t:
            errori.append(f"44: {p}: pagina rientrata con pubblicità o affiliazioni")
    for p, x in unite.items():
        if not p.startswith(("australian-citizenship-ceremony-wait-times/", "uk-english-test/")) or (x.get("visite", 0) >= RM_SOGLIA_RIENTRO and not x.get("sottile_2026_12_15")) or vis.get(p, 0) != x.get("visite"):   # 15/12/2026: le pagine sottili unite all'indice possono avere visite
            errori.append(f"44: {p}: pagina unita fuori dalle due sezioni previste, o con {RM_SOGLIA_RIENTRO}+ visite, o con visite diverse da dati/visite.json")
    # g) esperimento chiuso
    E = json.loads((G.DATI / "esperimento_citazioni.json").read_text(encoding="utf-8"))
    if not E.get("chiuso_il") or not G.ESP_CHIUSO:
        errori.append("44: l'esperimento delle citazioni non è chiuso (dati/esperimento_citazioni.json, chiuso_il)")
    for s in E["trattate"] + E["controllo"]:
        if f"visa-refusal-rates/{s}/" in tolte2:   # 26/12/2026: tolta con il secondo sfoltimento
            continue
        t = pagine.get(f"visa-refusal-rates/{s}/", "")
        # 29/12/2026: «Key figures» tolto (revisione indipendente), il link al CSV è nella riga della fonte
        if 'id="key-figures"' in t or 'class="agg"' not in t or 'href="data.csv"' not in t or not (SITO / "visa-refusal-rates" / s / "data.csv").is_file():
            errori.append(f"44: visa-refusal-rates/{s}/: pagina dell'esperimento chiuso senza il formato (riga «Updated on», link a data.csv; senza Key figures)")
    c = {"rimosse": len(rimosse), "unite": len(unite), "rientrate": len(rientrate), "con_301": n301, "con_404": n404, "regole": len(regole),
         "in_indice": len(in_indice), "prima": R.get("in_indice_prima"), "online_prima": R.get("pagine_online_prima"), "pagine": len(pagine) - 1,
         "visite_rimosse": sum(x.get("visite", 0) for x in rimosse.values()), "rimosse_con_visite": sum(1 for x in rimosse.values() if x.get("visite")),
         "visite_unite": vis_unite, "ads": len(con_ads), "sotto": len(sotto), "simili": len(simili), "link": n_link, "file": n_file,
         "periodo": V.get("periodo"), "catena": n_catena}
    e2, c["secondo"] = controlla_secondo_giro(pagine, sitemap)
    errori += e2
    e3, c["terzo"] = controlla_terzo_giro(pagine, sitemap, tolte3)
    errori += e3
    return errori, c


def controlla_terzo_giro(pagine, sitemap, tolte3):
    """44, parte «29/12» (unione dell'audit indipendente del 29/12/2026, tabella «Da unire», unioni certe). Ricontrolla:
    a) giorno e fonte scritti; nessuna pagina già in un giro prima; erano tutte in indice dopo il 26/12;
    b) gruppi previsti (ancore dalla revisione del 29/12): pagine «easiest» dei Paesi -> pagina del Paese; schengen/<Stato>/ ->
       indice dei tassi di rifiuto #r-schengen-<Stato>; nurses-abroad/<Paese>/ -> /nurses-abroad/#r-<Paese>; moved-to/<naz>/<Paese UE>/
       -> /moved-to/<naz>/; pagine «cuánto dinero / quanto dinheiro» -> /es/#t-ee e /pt/#t-ee; council -> pagina del suo Stato
       #council-<slug> (riga con nome, cifre e data, senza link); arrivo in sitemap, non tolto, con l'ancora su una riga di tabella;
    c) nessun hreflang verso le pagine tolte (la coppia es/pt esce insieme) e nessun link interno (parte b del controllo 44);
    d) l'indice dei tassi di rifiuto ha la tabella per Stato con tasso, domande e la riga della fonte sotto.
    Ritorna (errori, conteggi)."""
    errori = []
    G3 = RIMOZIONE_V.get(RM3_CHIAVE)
    if not G3:
        return ["44 (29/12): manca la chiave dell'unione in dati/rimozione.json"], {}
    if G3.get("fatto_il") != RM3_GIORNO or "audit" not in G3.get("fonte", ""):
        errori.append("44 (29/12): giorno o fonte dell'unione diversi da quelli scritti in verifica.py")
    prima = set(RIMOZIONE_V["rimosse"]) | set(RIMOZIONE_V["unite"]) | set(RIMOZIONE_V.get(RM2_CHIAVE, {}).get("tolte", {}))
    if set(tolte3) & prima:
        errori.append(f"44 (29/12): pagine già tolte in un giro prima: {sorted(set(tolte3) & prima)[:3]}")
    gruppi = {}
    for p, x in sorted(tolte3.items()):
        a = x["rinvio"]
        if re.fullmatch(r"visa-refusal-rates/[a-z-]+/easiest-schengen-visa/", p):
            atteso, g = p[:-len("easiest-schengen-visa/")], "easiest"
        elif re.fullmatch(r"visa-refusal-rates/schengen/[a-z-]+/", p):
            atteso, g = f"visa-refusal-rates/#r-schengen-{p.split('/')[2]}", "schengen"
        elif re.fullmatch(r"nurses-abroad/[a-z-]+/", p):
            atteso, g = f"nurses-abroad/#r-{p.split('/')[1]}", "nurses"
        elif re.fullmatch(r"moved-to/[a-z-]+/[a-z-]+/", p):
            atteso, g = "/".join(p.split("/")[:2]) + "/", "moved-to"
        elif re.fullmatch(r"es/cuanto-dinero-para-entrar-a-[a-z-]+/", p) and not p.endswith("a-espana/"):
            atteso, g = "es/#t-ee", "es"
        elif re.fullmatch(r"pt/quanto-dinheiro-para-entrar-n[ao]-[a-z-]+/", p):
            atteso, g = "pt/#t-ee", "pt"
        elif re.fullmatch(r"australian-citizenship-ceremony-wait-times/[a-z-]+/", p):
            # council: la pagina di Stato che lo elenca nella sua tabella (rifatto qui dalle righe di RIGHE_CER), riga con id="council-<slug>"
            nome = next((r for r in G.RIGHE_CER if G.SLUG_CER[r[0]] == p.split("/")[1]), None)
            atteso = (f"australian-citizenship-ceremony-wait-times/{G.SLUG_STATI_CER[nome[1]]}/#council-{p.split('/')[1]}" if nome else None)
            g = "council"
        else:
            atteso, g = None, "altro"
        gruppi[g] = gruppi.get(g, 0) + 1
        if a != atteso:
            errori.append(f"44 (29/12): {p}: il 301 porta a {a or 'home'}, atteso {atteso}")
        pa, _, anc = a.partition("#")
        if pa not in pagine or f"{G.URL_SITO}/{pa}" not in sitemap or pa in TOLTE_V:
            errori.append(f"44 (29/12): {p}: la pagina madre {pa} non esiste, non è in indice o è tolta")
        elif anc and (f'id="{anc}"' not in pagine[pa] or (anc.startswith(("r-", "council-")) and not re.search(r'<tr id="' + re.escape(anc) + r'"', pagine[pa]))):
            errori.append(f"44 (29/12): {p}: ancora #{anc} assente dalla pagina madre {pa} (o non su una riga di tabella)")
        elif anc.startswith("council-"):
            riga = re.search(r'<tr id="' + re.escape(anc) + r'"[^>]*>(.*?)</tr>', pagine[pa], re.S).group(1)
            celle = re.findall(r"<td[^>]*>(.*?)</td>", riga, re.S)
            if not nome or html.unescape(re.sub(r"<[^>]+>", "", celle[0])) != nome[0] or len(celle) < 6 or "href=" in riga:
                errori.append(f"44 (29/12): {p}: riga #{anc} senza il nome del council, le cifre e la data, o con un link")
    # c) hreflang
    for q, t in pagine.items():
        for h in re.findall(r'<link rel="alternate" hreflang="[^"]+" href="' + re.escape(G.URL_SITO) + r'/([^"]*)"', t):
            if h in tolte3:
                errori.append(f"44 (29/12): {q}: hreflang verso la pagina unita {h}")
    # d) tabella per Stato nell'indice
    ind = pagine.get("visa-refusal-rates/", "")
    stati = [p.split("/")[2] for p in tolte3 if p.startswith("visa-refusal-rates/schengen/")]
    tab = re.search(r'(?s)<h2>Schengen visa rejection rate by country \(20\d\d\)</h2>.*?</table></div>\s*<p class="fonte">Source: <a href="http', ind)
    righe_t = re.findall(r"(?s)<tr\b[^>]*>(.*?)</tr>", tab.group(0)) if tab else []
    righe_t = [x for x in righe_t if "<td" in x]
    if stati and (len(righe_t) < len(stati) or "Applications" not in tab.group(0) or "Rate 20" not in tab.group(0)):
        errori.append(f"44 (29/12): indice dei tassi di rifiuto senza la tabella per Stato (tasso, domande, almeno {len(stati)} righe, fonte sotto)")
    return errori, {"tolte": len(tolte3), "gruppi": ", ".join(f"{k} {v}" for k, v in sorted(gruppi.items()))}


SEGNALATE_48 = {}   # pagine da valutare (misura severa), per la riga del riepilogo
TESTI_B = {}        # pagina in sitemap -> parole a cifre mascherate (misura del controllo 48, riusata dal 49)


def controlla_sottili():
    """48. Pagine da valutare (29/12/2026; dal 15/12 al 28/12 erano «pagine sottili» tolte dall'indice). L'audit indipendente del 29/12
    (punto 2) ha mostrato che la soglia era diventata una lunghezza da raggiungere: ora la misura è severa (cifre mascherate, parola
    propria solo se nessun gruppo di 5 parole che la contiene è in 3+ pagine) e serve solo a segnalare pagine da unire o togliere a mano.
    Errori: elenco di dati/sottili.json («segnalate») diverso dal ricalcolo fatto qui con codice proprio; una pagina noindex online
    oltre la 404; una pagina noindex con AdSense; link interni verso indirizzi con 301; griglie verso pagine noindex; pagine
    obbligatorie fuori dalla sitemap. Non è un errore che una pagina sia sotto la soglia. Ritorna (errori, pagine segnalate, minimo)."""
    from collections import Counter
    errori = []
    pagine = {}
    for f in SITO.rglob("*.html"):
        if f.name.startswith("google"):
            continue
        r = f.relative_to(SITO).as_posix()
        pagine[r[:-len("index.html")] if r.endswith("index.html") else r] = f.read_text(encoding="utf-8")
    in_sitemap = {u[len(G.URL_SITO) + 1:] for u in re.findall(r"<loc>(.*?)</loc>", sitemap_completa()) if u.startswith(G.URL_SITO + "/")}
    # 29/12/2026: misura severa (audit, misura b), scritta qui a parte: dentro <main>, senza script, stili, riquadri di affiliazione
    # (<section class="card aff-r">), briciole e blocchi di link «Most used» / «More about»; minuscole; ogni numero = «#». Una parola è
    # propria solo se nessun gruppo di 5 parole che la contiene è in 3 o più pagine della sitemap. Serve SOLO a segnalare: l'elenco
    # deve essere quello di dati/sottili.json («segnalate»), nessuna pagina esce dall'indice per questo.
    testi = {}
    for u in in_sitemap:
        if u not in pagine:
            errori.append(f"48: {u}: in sitemap ma senza file")
            continue
        m = re.search(r"(?s)<main.*?</main>", pagine[u])
        x = m.group(0) if m else pagine[u]
        x = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", x)
        x = re.sub(r'(?s)<section class="card aff-r".*?</section>', " ", x)
        x = re.sub(r"(?s)<!--piu-usate-->.*?<!--/piu-usate-->|<!--stessa-naz-->.*?<!--/stessa-naz-->", " ", x)
        x = re.sub(r'(?s)<nav class="briciole".*?</nav>', " ", x)
        x = html.unescape(re.sub(r"<[^>]+>", " ", x))
        testi[u] = re.sub(r"[0-9][0-9,.]*", "#", x).lower().split()
    quante = Counter()
    for w in testi.values():
        quante.update(set(zip(*(w[i:] for i in range(5)))))
    minimo, segnalate = None, {}
    for u, w in testi.items():
        comune = [False] * len(w)
        for i, g in enumerate(zip(*(w[j:] for j in range(5)))):
            if quante[g] >= 3:
                for j in range(i, i + 5):
                    comune[j] = True
        n = len(w) - sum(comune)
        minimo = n if minimo is None else min(minimo, n)
        if n < SOGLIA_INDICE_V:
            segnalate[u] = n
    for u, t in pagine.items():
        testa = t[:t.find("</head>")]
        noindex = bool(re.search(r'<meta\s+name="(?:robots|googlebot)"\s+content="noindex', testa))
        ads = "adsbygoogle" in t or "googlesyndication.com" in t
        if noindex and ads:
            errori.append(f"48: {u}: pagina noindex con il codice AdSense")
        if noindex and u != "404.html":
            errori.append(f"48: {u}: pagina noindex online (dal 29/12/2026 nessuna pagina esce dall'indice per il numero di parole)")
    f = G.DATI / "sottili.json"
    J = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if J.get("pagine") != {} or J.get("soglia_segnalazione") != SOGLIA_INDICE_V or G.MIN_PROPRIE_INDICE != SOGLIA_INDICE_V:
        errori.append(f"48: dati/sottili.json: «pagine» non vuoto o soglia diversa (sottili.json {J.get('soglia_segnalazione')}, genera.py {G.MIN_PROPRIE_INDICE}, qui {SOGLIA_INDICE_V})")
    if set(J.get("segnalate", {})) != set(segnalate) or J.get("segnalate_n") != len(segnalate) or J.get("pagine_in_indice") != len(testi):
        errori.append(f"48: dati/sottili.json: elenco delle pagine da valutare diverso dal ricalcolo ({sorted(set(J.get('segnalate', {})) ^ set(segnalate))[:6]})")
    elif any(J["segnalate"][u] != n for u, n in segnalate.items()):
        errori.append("48: dati/sottili.json: parole proprie diverse dal ricalcolo")
    SEGNALATE_48.clear()
    SEGNALATE_48.update(segnalate)
    TESTI_B.clear()
    TESTI_B.update(testi)
    # lingue: una pagina sottile non dichiara alternati hreflang, e nessuna pagina in indice indica una pagina sottile come alternato
    rx_alt = re.compile(r'<link rel="alternate" hreflang="[^"]*" href="' + re.escape(G.URL_SITO) + r'/([^"]*)">')
    for u, t in pagine.items():
        alt = rx_alt.findall(t)
        if u in SOTTILI_V and alt:
            errori.append(f"48: {u}: pagina sottile fuori indice con alternati hreflang")
        elif set(alt) & SOTTILI_V:
            errori.append(f"48: {u}: hreflang verso una pagina sottile fuori indice: {sorted(set(alt) & SOTTILI_V)}")
    # griglie e blocchi «più usate» delle pagine in indice: nessun link verso una pagina noindex; nessun link interno, da nessuna pagina,
    # verso un indirizzo che ha un 301 in _redirects, e nessuno di quegli indirizzi in sitemap o ancora sul disco
    import posixpath
    def arrivo(da, h):
        h = h.split("#")[0].split("?")[0]
        if not h or re.match(r"[a-z][a-z0-9+.-]*:", h) or h.startswith("//"):
            return None
        base = "/" + da[:da.rfind("/") + 1] if "/" in da else "/"
        x = posixpath.normpath(posixpath.join(base, h)).lstrip("/")
        x = "" if x == "." else x
        return x + "/" if x and (h.endswith("/") or h.endswith("..") or h.endswith(".")) and not x.endswith("/") else x
    noindex_tutte = {u for u, t in pagine.items() if re.search(r'<meta\s+name="(?:robots|googlebot)"\s+content="noindex', t[:t.find("</head>")])}
    fr = SITO / "_redirects"
    sorgenti = set()
    if fr.exists():
        for riga in fr.read_text(encoding="utf-8").splitlines():
            c = riga.split()
            if len(c) >= 3 and c[0].startswith("/") and c[2].startswith("301"):
                sorgenti.add(c[0].lstrip("/"))
    for s in sorted(sorgenti & (in_sitemap | set(pagine))):
        errori.append(f"48: {s}: indirizzo con 301 in _redirects ancora in sitemap o sul disco")
    rx_blocchi = re.compile(r'(?s)<div class="griglia[^"]*">.*?</div>|<!--piu-usate-->.*?<!--/piu-usate-->')
    for u, t in pagine.items():
        for h in set(re.findall(r'<a\b[^>]*?\bhref="([^"]*)"', t)):
            x = arrivo(u, html.unescape(h))
            if x is not None and x in sorgenti:
                errori.append(f"48: {u}: link interno verso {x}, che ha un 301 in _redirects")
        if u not in in_sitemap:
            continue
        for b in rx_blocchi.findall(t):
            for h in set(re.findall(r'<a\b[^>]*?\bhref="([^"]*)"', b)):
                x = arrivo(u, html.unescape(h))
                if x is not None and x in noindex_tutte:
                    errori.append(f"48: {u}: una griglia o il blocco «più usate» linka la pagina noindex {x}")
    obbligatorie = {"", "about/", "contact/", "privacy.html", "how-it-works/"}
    if obbligatorie & SOTTILI_V or not obbligatorie <= in_sitemap or obbligatorie != G.ESENTI_SOTTILI:
        errori.append(f"48: pagine obbligatorie fuori indice o fuori dalla sitemap: {sorted((obbligatorie & SOTTILI_V) | (obbligatorie - in_sitemap))}")
    # nessun vicolo cieco: ogni pagina sottile è linkata dall'indice sopra di lei, che è in sitemap; la home non ne linka nessuna
    for u in sorted(SOTTILI_V):
        su = u.rstrip("/").rsplit("/", 1)[0] + "/"
        while su not in pagine and "/" in su.rstrip("/"):
            su = su.rstrip("/").rsplit("/", 1)[0] + "/"
        if su not in in_sitemap:
            errori.append(f"48: {u}: pagina sottile fuori indice sotto un indice ({su}) che non è in sitemap")
        elif not re.search(r'href="(?:\.\./)*' + re.escape(u[len(su):]) + '"', pagine[su]) and f'/{u}"' not in pagine[su]:
            errori.append(f"48: {u}: pagina sottile fuori indice non linkata dal suo indice {su}")
    for h in set(re.findall(r'<a\b[^>]*?\bhref="([^"#?:]*)', pagine.get("", ""))):
        if h in SOTTILI_V:
            errori.append(f"48: la home linka una pagina sottile fuori indice: {h}")
    return errori, len(SEGNALATE_48), minimo


# ---------------------------------------------------------------- 51. prova HelloSafe sulle pagine Paese dei rifiuti (28/12/2026)
_RE_BOX_HSR = re.compile(r'<section class="card aff-r" aria-labelledby="aff-hsr-h">.*?</section>', re.S)


def controlla_prova_hs():
    """51. Elenco e piano in dati/affiliati.json (_hellosafe.prova_rifiuti) coerenti; ESATTAMENTE le pagine dell'elenco hanno il riquadro,
    una volta, in indice, con un solo link HelloSafe dentro il riquadro: parametri giusti (ref e utm_source del link verificato,
    utm_medium affiliate, utm_campaign vic-refusal, utm_content schengen, intent schengenArea, countryResidence = dati), rel="sponsored
    noopener", target _blank con testo per lo schermo, evento GoatCounter <dominio>/clic/aff-hellosafe-refusal-<slug> (uno per pagina,
    tutti diversi), riga di trasparenza, frase sul visto, frase e link della Commissione con la data, nessuna promessa; nessun HelloSafe
    e nessun riquadro sulle altre pagine Paese dei rifiuti; con l'interruttore spento nessuna pagina. Il riquadro non entra nell'impronta
    del lastmod: la pagina con il riquadro di prima al suo posto ha l'impronta del registro."""
    import urllib.parse as up
    errori = []
    hs = json.loads((SITO.parent / "dati" / "affiliati.json").read_text(encoding="utf-8")).get("_hellosafe", {})
    pr = hs.get("prova_rifiuti", {})
    attese = prova_hs_v()
    reg = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    sitemap = sitemap_completa()
    # dati: 20 pagine diverse, in ordine di visite, piano di 14 giorni con le soglie dello studio
    pag = pr.get("pagine", [])
    slug = [x.get("slug") for x in pag]
    if pr:
        if len(pag) != 20 or len(set(slug)) != 20 or [x["visite"] for x in pag] != sorted((x["visite"] for x in pag), reverse=True):
            errori.append("51: l'elenco della prova non ha 20 pagine diverse in ordine di visite")
        piano = pr.get("piano", {})
        if (pr.get("dal"), pr.get("al"), pr.get("polizze_entro")) != ("2026-12-29", "2027-01-11", "2027-01-25") or \
                (piano.get("clic_minimi"), piano.get("polizze_minime"), piano.get("stop_sotto_clic")) != (5, 1, 2):
            errori.append("51: date o soglie della prova diverse dal piano (29/12-11/1, 5 clic, 1 polizza entro il 25/1, stop sotto 2 clic)")
        sanz = set(pr.get("paesi_esclusi_sanzioni", []))   # elenco nei dati, lo stesso che legge genera.py
        if not {"iran", "russia", "libya", "lebanon"} <= sanz:
            errori.append("51: elenco dei Paesi sotto sanzioni (paesi_esclusi_sanzioni) mancante o senza iran, russia, libya, lebanon")
        if "paesi_esclusi_sanzioni" not in piano.get("successo", ""):
            errori.append("51: il piano non dice che l'estensione esclude i Paesi sotto sanzioni")
        for x in pag:
            iso = x.get("countryResidence")
            if iso is not None and not re.fullmatch(r"[A-Z]{2}", iso):
                errori.append(f"51: {x.get('slug')}: countryResidence non è un codice ISO di 2 lettere ({iso})")
            if x.get("slug") in ("united-kingdom", "united-arab-emirates", "uk", "australia-visas", "canada-visas", "new-zealand-visas", "multiple-entry-schengen-visa"):
                errori.append(f"51: {x.get('slug')}: non è una pagina Paese ammessa nella prova")
            if x.get("slug") in sanz:   # 28/12/2026: niente confronto di assicurazioni per chi vive in un Paese sotto sanzioni
                errori.append(f"51: {x.get('slug')}: Paese sotto sanzioni nell'elenco della prova")
        if "MAI nelle pagine dell'esperimento" in hs.get("nota", ""):
            errori.append("51: la nota di _hellosafe vieta ancora le pagine dell'esperimento")
    dominio = up.urlsplit(G.URL_SITO).netloc
    vietate = ("guarantee your visa", "guaranteed visa", "will be accepted", "accepted by every", "approved by the consulate", "embassy-approved",
               "visa-approved", "get your visa", "100% accepted", "accepted by all")
    eventi, con_box = set(), set()
    for f in sorted((SITO / "visa-refusal-rates").glob("*/index.html")):
        p = f.relative_to(SITO).as_posix()[:-len("index.html")]
        t = f.read_text(encoding="utf-8")
        box = _RE_BOX_HSR.findall(t)
        if p not in attese:
            if box or "hellosafe" in t.lower():
                errori.append(f"51: {p}: HelloSafe su una pagina dei rifiuti fuori dalla prova")
            continue
        if len(box) != 1:
            errori.append(f"51: {p}: {len(box)} riquadri della prova (atteso 1)")
            continue
        con_box.add(p)
        b = box[0]
        if f"<loc>{G.URL_SITO}/{p}</loc>" not in sitemap or 'content="noindex' in t or G.MON.SEGNO_SENZA_ADSENSE in t:
            errori.append(f"51: {p}: pagina della prova fuori indice, fuori sitemap o sotto il cancello della pubblicità")
        if t.count("hellosafe.com") != 1 or "hellosafe.com" not in b or "safetywing" in t.lower():
            errori.append(f"51: {p}: link HelloSafe fuori dal riquadro, più di uno, o SafetyWing nella stessa pagina")
        a = re.search(r'<a [^>]*href="(https://hellosafe\.com[^"]*)"[^>]*>(.*?)</a>', b, re.S)
        if not a:
            errori.append(f"51: {p}: nessun link HelloSafe nel riquadro")
            continue
        tag = a.group(0)[:a.group(0).index(">") + 1]
        u = up.urlsplit(html.unescape(a.group(1)))
        qs = up.parse_qsl(u.query)
        atteso = [("ref", hs["ref"]), ("utm_source", hs["utm_source"]), ("utm_medium", "affiliate"), ("utm_campaign", "vic-refusal"),
                  ("utm_content", "schengen"), ("intent", "schengenArea")] + ([("countryResidence", attese[p])] if attese[p] else [])
        verificato = dict(up.parse_qsl(up.urlsplit(hs["link_verificato"]).query))
        if (u.scheme, u.netloc, u.path) != ("https", "hellosafe.com", up.urlsplit(hs["url_base"]).path) or qs != atteso or \
                (hs["ref"], hs["utm_source"]) != (verificato["ref"], verificato["utm_source"]) or u.fragment:
            errori.append(f"51: {p}: parametri del link diversi da quelli attesi: {qs}")
        if not re.search(r'\brel="sponsored noopener"', tag) or 'target="_blank"' not in tag or "(opens in a new tab)" not in a.group(2):
            errori.append(f"51: {p}: link senza rel=\"sponsored noopener\", target _blank o testo per lo schermo")
        ev = re.findall(r'data-goatcounter-click="([^"]*)"', tag)
        ev_atteso = f"{dominio}/clic/aff-hellosafe-refusal-{p.split('/')[1]}"
        if ev != [ev_atteso] or b.count("data-goatcounter-click=") != 1 or f'data-goatcounter-title="HelloSafe refusal {p.split("/")[1]}"' not in tag:
            errori.append(f"51: {p}: evento di clic {ev} diverso da {ev_atteso} o data-goatcounter-title mancante")
        eventi.update(ev)
        if "gc.zgo.at/count.js" not in t:
            errori.append(f"51: {p}: la pagina non carica il contatore GoatCounter")
        testo = html.unescape(re.sub(r"<[^>]+>", " ", b))
        testo = re.sub(r"\s+", " ", testo)
        if '<span class="aff-tag">Affiliate</span>' not in b or G.MON.RIGA_EN not in testo or "Buying insurance does not guarantee a visa: the consulate decides" not in testo \
                or "minimum cover before you pay" not in testo or "have not checked any policy" not in testo:
            errori.append(f"51: {p}: etichetta, riga di trasparenza, frase sul visto o avvertenza sulla copertura mancante")
        if f'href="{G.URL_COMMISSIONE_DOMANDA}" rel="noopener">European Commission</a>, checked on {G.data_lunga(G.DATA_COMMISSIONE_DOMANDA)}' not in b:
            errori.append(f"51: {p}: frase della Commissione senza il link o la data")
        basso = testo.lower()
        for x in vietate:
            if x in basso:
                errori.append(f"51: {p}: promessa vietata ({x})")
        if (attese[p] is not None) != ("as the country where you live" in testo) or (attese[p] is None) != ("if any" in testo):
            errori.append(f"51: {p}: frase sul Paese di residenza non coerente con countryResidence")
        if "change the decision on your visa" in testo:   # revisione del 28/12: falso, l'assicurazione è obbligatoria (art. 32(1)(a)(vi))
            errori.append(f"51: {p}: il riquadro dice che l'assicurazione non cambia la decisione")
        # posto: subito dopo la prima tabella e la sua fonte, prima della classifica; niente al vecchio posto
        dopo_tab = re.search(r'</table></div>\n<p class="fonte">.*?</p>\n<section class="card aff-r" aria-labelledby="aff-hsr-h">', t, re.S)
        if not dopo_tab or t.index('aria-labelledby="aff-hsr-h"') > t.index('<h2 id="easiest">' if '<h2 id="easiest">' in t else "<h2>By consulate</h2>"):
            errori.append(f"51: {p}: riquadro non subito dopo la prima tabella")
        # il riquadro non sposta il lastmod: la pagina di prima = senza il riquadro in alto, con il riquadro SafetyWing (poi tolto dal filtro V5)
        # al vecchio posto, prima di «How to read these figures» (ricostruzione scritta qui)
        dove = "\n\n<h2>How to read these figures</h2>"
        # 29/12/2026: pagine Paese riscritte senza «How to read these figures» né riquadro SafetyWing: la pagina di prima = senza il riquadro
        prima = (t.replace(b + "\n", "", 1).replace(dove, "\n" + G.box_assicurazione("../../") + dove[1:], 1) if t.count(dove) == 1
                 else t.replace(b + "\n", "", 1) if dove not in t else "")
        if reg.get(p, [None, None])[1] != G.impronta_contenuto(prima):
            errori.append(f"51: {p}: il riquadro entra nell'impronta del lastmod")
    if con_box != set(attese):
        errori.append(f"51: pagine con il riquadro diverse dall'elenco (mancano: {sorted(set(attese) - con_box)[:5]})")
    if len(eventi) != len(con_box):
        errori.append("51: eventi di clic non tutti diversi")
    priv = (SITO / "privacy.html").read_text(encoding="utf-8")
    if bool(attese) != ("Schengen visa refusal rate pages by country" in priv):
        errori.append("51: la privacy non dice (o dice ancora) che HelloSafe è su alcune pagine dei rifiuti")
    return errori, len(con_box), len(eventi), bool(attese)


# ---------------------------------------------------------------- 50. frasi e sezioni monche (26/12/2026)
_BLOCCHI_50 = r"p|li|td|th|dd|dt|h[1-6]|div|section|tr|table|ul|ol|dl|caption|figcaption|blockquote|br|hr|form|label|select|option|summary|details|nav|header|footer|main"
_PAROLE_SOLE_50 = ("Details", "See", "Read", "More", "Full page")


_ABBR_50 = {"e.g.", "i.e.", "etc.", "vs.", "approx.", "no.", "st.", "dr.", "mr.", "ms.", "art.", "para.", "p.", "pp.", "cf.", "ca.", "fig."}


def _fine_frase_50(t):
    """Il testo finisce con «?» o con un punto di fine frase (non un'abbreviazione come e.g., U.S., No.)."""
    t = t.rstrip()
    if t.endswith("?"):
        return True
    if not t.endswith("."):
        return False
    w = t.split()[-1].lower() if t.split() else ""
    return len(w) > 2 and w not in _ABBR_50 and "." not in w[:-1]


_RE_TAG_50 = re.compile(r"""<[^>'"]*(?:(?:"[^"]*"|'[^']*')[^>'"]*)*>""")


def _testo_50(frammento):
    return re.sub(r"\s+", " ", html.unescape(_RE_TAG_50.sub(" ", frammento))).strip()


def controlla_frasi_monche():
    """50 (26/12/2026). Sul sito scritto, codice proprio (non chiama genera.py), dentro <main> di ogni pagina HTML tranne la 404:
    a) ogni sezione h2 (fino al prossimo h2) o h3 (fino al prossimo h2 o h3) ha qualcosa oltre al titolo e a un paragrafo «lead»
       (tolti gli spazi pubblicitari e gli elementi vuoti): una sezione con solo il titolo, o titolo + lead, è un errore;
    b) nessun pezzo di frase rimasto dopo un link tolto: dentro uno stesso blocco (p, li, cella...), un testo che segue un tag in linea
       e comincia con la minuscola dopo un testo che finisce con «?» o con un punto di fine frase; nessun paragrafo, voce o cella
       che finisce con una parola sola come «Details», «See» o «Read» dopo una frase finita (o che è solo quella parola);
    c) negli indici (pagine di primo livello e pagine con pagine sotto di loro, anche tolte) nessuna frase «own page», «page(s) of
       its/their own» o «the <Nome> page» se nessuna riga di tabella ha un link a una pagina del sito.
    Ritorna (errori, pagine lette, sezioni lette)."""
    errori, n_pag, n_sez = [], 0, 0
    pagine = {}
    for f in sorted(SITO.rglob("*.html")):
        rel = f.relative_to(SITO).as_posix()
        if rel == "404.html":
            continue
        rel = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        m = re.search(r'(?s)<main\b.*?</main>', f.read_text(encoding="utf-8"))
        if m:
            pagine[rel] = re.sub(r"(?s)<(script|style|svg|template)\b.*?</\1>", " ", m.group(0))
    sotto = set(pagine) | set(TOLTE_V)
    for rel, main in pagine.items():
        n_pag += 1
        # a) sezioni
        corpo = re.sub(r'<div class="ad-slot"[^>]*>\s*</div>', "", main)
        for _ in range(3):
            corpo = re.sub(r"<(div|ul|ol|p|span|section)\b[^>]*>\s*</\1>", "", corpo)
        tit = list(re.finditer(r"<h([23])\b[^>]*>(.*?)</h\1>", corpo, re.S))
        for i, h in enumerate(tit):
            n_sez += 1
            fine = next((x.start() for x in tit[i + 1:] if x.group(1) <= h.group(1) or h.group(1) == "3"), None)
            if fine is None:
                fine = corpo.find("</main>")
            dentro = corpo[h.end():fine].strip()
            dentro = re.sub(r"(?s)</?(div|section)\b[^>]*>", "", dentro).strip()
            if not dentro or re.fullmatch(r'(?s)<p class="lead"[^>]*>(?:(?!</p>).)*</p>', dentro):
                errori.append(f"50: {rel or 'home'}: la sezione «{_testo_50(h.group(2))[:60]}» ha solo il titolo{' e un paragrafo lead' if dentro else ''}")
        # b) pezzi di frase
        for b in re.finditer(r"<(p|li|td|th|dd|caption|figcaption)\b[^>]*>(.*?)</\1>", main, re.S):
            interno = b.group(2)
            if re.search(r"<(?:" + _BLOCCHI_50 + r")\b", interno):
                continue   # blocco con blocchi dentro: si guardano quelli
            pezzi = re.split(r"(<[^>]+>)", interno)
            prima, tag = "", ""
            for x in pezzi:
                if x.startswith("<"):
                    tag = x
                    continue
                x = html.unescape(x)
                if not x.strip():
                    prima += x
                    continue
                # una citazione (<q>) dopo un'etichetta («Pasaporte.» <q>seguirá…</q>) o un indirizzo (epik.go.kr) non sono pezzi di frase
                if _fine_frase_50(prima) and re.match(r"\s*[a-z]", x) and not tag.startswith("<q") and "." not in x.split()[0]:
                    errori.append(f"50: {rel or 'home'}: pezzo di frase dopo un link tolto? «…{_testo_50(prima)[-40:]} | {_testo_50(x)[:50]}»")
                prima += x
                tag = ""
            t = _testo_50(interno)
            for w in _PAROLE_SOLE_50:
                if t == w or re.search(r"[.?!:)”\"]\s" + re.escape(w) + r"\.?$", t):
                    errori.append(f"50: {rel or 'home'}: «{w}» rimasto da solo alla fine: «…{t[-60:]}»")
        # c) frasi su pagine proprie negli indici senza righe con link
        indice = rel.count("/") == 1 and not rel.endswith(".html") or any(q != rel and q.startswith(rel) and rel for q in sotto)
        if indice and rel:
            righe_link = [r for r in re.findall(r"(?s)<tr\b.*?</tr>", main) if re.search(r'<a\b[^>]*href="(?!#|https?:|mailto:)[^"]+"', r)]
            if not righe_link:
                testo = _testo_50(main)
                # «the <Nome> page»: solo se <Nome> è l'ultimo pezzo di una pagina tolta sotto questo indice (es. the Taiwan page), o «country»
                nomi = {q[len(rel):].strip("/").split("/")[-1] for q in TOLTE_V if q.startswith(rel) and q != rel} | {"country"}
                for fr in re.findall(r"(?:(?<!'s )(?<!\bits )\bown pages?\b|\bpages? of (?:its|their) own\b|\b[Tt]he (?:[A-Z][a-z]+|country) page\b)", testo):
                    if fr.lower().startswith("the ") and fr.split()[1].lower() not in nomi:
                        continue
                    errori.append(f"50: {rel}: «{fr}» ma nessuna riga di tabella ha un link a una pagina del sito")
    return errori, n_pag, n_sez


# ---------------------------------------------------------------- 49. pagine quasi doppie (20/12/2026)
SOGLIA_QUASI_DOPPIE = 0.60   # 29/12/2026: Jaccard dei gruppi di 5 parole a cifre mascherate (prima 0,70 per parole, con tetti per pagina)
SEZIONI_QUASI_DOPPIE = ("australian-citizenship-ceremony-wait-times/", "moved-to/", "nurses-abroad/")
FILE_QUASI_DOPPIE = SITO.parent / "dati" / "quasi_doppie.json"


def _parole_qd(t):
    """Parole del testo dentro <main> (script, stili e tag tolti), divise sugli spazi."""
    m = re.search(r"(?s)<main.*?</main>", t)
    x = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", m.group(0) if m else t)
    return html.unescape(re.sub(r"<[^>]+>", " ", x)).split()


def somiglianze_qd():
    """{pagina: (somiglianza massima, pagina gemella)} per le pagine in indice (= in sitemap) delle tre sezioni, contro ogni altra pagina in
    indice del sito: 2·|parole in comune, con le ripetizioni| / (parole di A + parole di B), come difflib.SequenceMatcher.quick_ratio
    sulle liste di parole. Le coppie che non possono superare il valore già trovato (2·min / somma delle lunghezze) si saltano."""
    from collections import Counter
    pref = G.URL_SITO + "/"
    pag = {}
    for u in re.findall(r"<loc>([^<]+)</loc>", sitemap_completa()):
        rel = u[len(pref):] if u.startswith(pref) else None
        if rel is None:
            continue
        f = SITO / (rel if rel.endswith(".html") else rel + "index.html")
        if f.is_file():
            w = _parole_qd(f.read_text(encoding="utf-8"))
            pag[rel] = (Counter(w), len(w))
    out = {}
    for a, (ca, la) in pag.items():
        if not a.startswith(SEZIONI_QUASI_DOPPIE) or not la:
            continue
        best, gem = 0.0, None
        for b, (cb, lb) in pag.items():
            if b == a or 2 * min(la, lb) / (la + lb) <= best:
                continue
            r = 2 * sum((ca & cb).values()) / (la + lb)
            if r > best:
                best, gem = r, b
        out[a] = (best, gem)
    return out


def controlla_quasi_doppie():
    """49 (29/12/2026; dal 20/12 al 28/12: somiglianza per parole con tetti per pagina). Coppie di pagine in sitemap con somiglianza
    oltre 0,6 a cifre mascherate: Jaccard degli insiemi di gruppi di 5 parole di fila, sullo stesso testo di qualita.py (dentro <main>,
    senza script, stili e <nav>; riquadri di affiliazione compresi; numeri = «#»). È la misura dell'audit del 29/12: due pagine oltre
    0,6 sono lo stesso stampo con cifre diverse. Errore solo se le coppie superano «coppie_massime» di dati/quasi_doppie.json, scritto a
    mano e che si può solo abbassare (unione o riscrittura vera, mai testo aggiunto per scendere). Ritorna (errori, pagine confrontate,
    coppie, per sezione {sezione: coppie}, le 10 coppie più alte)."""
    from collections import Counter
    errori = []
    T = json.loads(FILE_QUASI_DOPPIE.read_text(encoding="utf-8"))
    if T.get("soglia") != SOGLIA_QUASI_DOPPIE:
        errori.append(f"49: soglia di {FILE_QUASI_DOPPIE.name} ({T.get('soglia')}) diversa da quella del controllo ({SOGLIA_QUASI_DOPPIE})")
    # 29/12/2026 (revisione): stesso testo di studio-business/strumenti/qualita.py (dentro <main>, senza script, stili e <nav>, riquadri di
    # affiliazione compresi; numeri «\d[\d.,']*» = «#»), scritto qui a parte: il tetto è il numero vero di coppie della stessa misura
    in_sm = {u[len(G.URL_SITO) + 1:] for u in re.findall(r"<loc>(.*?)</loc>", sitemap_completa()) if u.startswith(G.URL_SITO + "/")}
    gruppi = {}
    for u in in_sm:
        f = SITO / (u if u.endswith(".html") else u + "index.html")
        t = f.read_text(encoding="utf-8")
        corpo = re.sub(r"<(script|style)\b.*?</\1>", " ", t[t.find("<body"):], flags=re.S)
        m = re.search(r"<main\b.*?</main>", corpo, re.S)
        x = re.sub(r"<nav\b.*?</nav>", " ", m.group(0) if m else corpo, flags=re.S)
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
        w = re.findall(r"\S+", re.sub(r"\d[\d.,']*", "#", x.lower()))
        gruppi[u] = {tuple(w[i:i + 5]) for i in range(len(w) - 4)}
    urls = sorted(gruppi)
    coppie = []
    for i, a in enumerate(urls):
        ga = gruppi[a]
        if not ga:
            continue
        for b in urls[i + 1:]:
            gb = gruppi[b]
            if not gb or min(len(ga), len(gb)) / max(len(ga), len(gb)) <= SOGLIA_QUASI_DOPPIE:
                continue   # Jaccard ≤ min/max: la coppia non può superare la soglia
            inter = len(ga & gb)
            j = inter / (len(ga) + len(gb) - inter)
            if j > SOGLIA_QUASI_DOPPIE:
                coppie.append((j, a, b))
    massimo = T.get("coppie_massime")
    if not isinstance(massimo, int) or len(coppie) > massimo:
        errori.append(f"49: {len(coppie)} coppie oltre {SOGLIA_QUASI_DOPPIE} a cifre mascherate, più del massimo di {FILE_QUASI_DOPPIE.name} ({massimo})")
    elif len(coppie) < massimo - 10:
        errori.append(f"49: {len(coppie)} coppie oltre {SOGLIA_QUASI_DOPPIE}: abbassare «coppie_massime» ({massimo}) in {FILE_QUASI_DOPPIE.name}")
    per_sez = Counter((a.split("/")[0] or "(radice)") if "/" in a else "(radice)" for _, a, _ in coppie)
    return errori, len(urls), len(coppie), dict(per_sez), sorted(coppie, reverse=True)[:10]


def main():
    errori = controlla_esempi()
    print(f"1. Esempi a mano: {len(ESEMPI)} importi (più {len(ESEMPI_DOPO)} con gli indici dal 1/1/2027) e {len(ESITI)} confronti con il reddito, {len(errori)} errori")
    e2 = controlla_js(casi_casuali())
    print(f"2. Motore JS contro Python: {len(e2)} differenze")
    e3, n = controlla_link()
    print(f"3. Link interni: {n} pagine, {len(e3)} link rotti")
    e4 = controlla_fonti()
    print(f"4. Fonte e data sotto la cifra: {len(G.PROG)} programmi, {len(e4)} errori")
    e5 = controlla_parole()
    print(f"5. Parole vietate: {len(e5)}")
    e6 = controlla_contenuti()
    print(f"6. Correzioni della revisione presenti nelle pagine: {len(e6)} errori")
    e7, n7, x7 = controlla_rifiuti(online="--offline" not in sys.argv)
    print(f"7. Visa refusal rates: {n7} pagine, {x7} link esterni controllati, {len(e7)} errori")
    e8, n8 = controlla_facile()
    print(f"8. Easiest Schengen visa (sezione #easiest in {n8} pagine Paese) e visti UK di studio, lavoro, famiglia e partner: {len(e8)} errori")
    e9, n9 = controlla_altri_siti()
    print(f"9. Nessun blocco \"Other useful tools\" e nessun link agli altri siti nel piè di pagina ({n9} pagine lette; {len(G.ALTRI_SITI)} link solo in una frase di About): {len(e9)} errori")
    e10 = controlla_indexnow()
    print(f"10. File chiave IndexNow {G.CHIAVE_INDEXNOW}.txt in sito/ (contenuto giusto, fuori dalla sitemap): {len(e10)} errori")
    e11 = controlla_altri()
    print(f"11. Australia, Nuova Zelanda, Canada (3 pagine di riepilogo, sezioni per Paese, soglia e cifre ricalcolate): {len(e11)} errori")
    e12, n12, c12 = controlla_trasferimenti()
    print(f"12. Who moved where: {n12} pagine ({c12} nazionalità × Paese attese con 500+), numeri, titoli, fonti, JSON-LD e link: {len(e12)} errori")
    e13, n13, d13 = controlla_lastmod()
    print(f"13. Sitemap: {n13} URL con lastmod ({d13} date diverse, uguali al registro dati/lastmod.json): {len(e13)} errori")
    e14, i14 = G.MON.controlla_sito(G.SITO_ID, SITO)  # controllo comune di monetizzazione (monetizzazione.py)
    print("14. " + G.MON.riepilogo(G.SITO_ID, i14, e14))
    e15, n15 = controlla_mev()
    print(f"15. Visti Schengen a ingressi multipli: {n15} pagine (riassuntiva + riquadri per Paese), numeri ricalcolati, sitemap, titolo, link: {len(e15)} errori")
    e16, n16 = controlla_selt()
    print(f"16. Test di inglese UK (SELT): {n16} pagine (indice + città e Paesi con domanda), centri ricalcolati, sitemap, titoli, fonte, B2, affiliati: {len(e16)} errori")
    e17, n17, r17 = controlla_ppsn()
    print(f"17. Irlanda, PPS per nazionalità: {n17} pagine, numeri, tabelle, fonte, link dall'hub; 10 valori ricontrollati sui CSV ufficiali: {len(r17)}: {len(e17)} errori")
    for x in r17:
        print("    ·", x)
    e18, n18, r18 = controlla_dtv(online="--offline" not in sys.argv)
    print(f"18. Thailand DTV visa: {n18} pagine (indice + sedi + 6 per tema), costi, regole, frammenti, citazioni, tabelle ricalcolate (euro, dollari, 500.000 baht, attività, tariffe), "
          f"FAQ da ricerche vere = JSON-LD, affiliati, link; frammenti ricontrollati online: {len(r18)}: {len(e18)} errori")
    for x in r18:
        print("    ·", x)
    e19, n19, j19, r19 = controlla_opt(online="--offline" not in sys.argv)
    print(f"19. US OPT e STEM OPT: {n19} pagine, cifre, fonti, proposta e regola annullata, calcolatori (JS = Python su {j19} casi); riletti online: {len(r19)}: {len(e19)} errori")
    for x in r19:
        print("    ·", x)
    e20, n20, j20, r20 = controlla_graduate(online="--offline" not in sys.argv)
    print(f"20. UK Graduate visa: {n20} pagine, durate, tariffa e IHS, tabelle ricalcolate, calcolatore (JS = Python su {j20} casi); frammenti riletti online: {len(r20)}: {len(e20)} errori")
    e21, n21, j21, r21 = controlla_mx(online="--offline" not in sys.argv)
    print(f"21. Mexico residency: {n21} pagine, costi 2026, calcolo UMA, consolati e frammenti, affiliati, link, calcolatore (JS = Python su {j21} casi); riletti online: {len(r21)}: {len(e21)} errori")
    for x in r21:
        print("    ·", x)
    e22, n22, j22, r22 = controlla_it(online="--offline" not in sys.argv)
    print(f"22. Study in Italy: {n22} pagine, cifre nazionali, enti DSU e frammenti dei bandi, Paesi poveri, cambi, esempio ISEE, affiliati, link, calcolatore (JS = Python su {j22} casi); riletti online: {len(r22)}: {len(e22)} errori")
    for x in r22:
        print("    ·", x)
    e23, n23, j23, r23 = controlla_f7(online="--offline" not in sys.argv)
    print(f"23. Italy 7% flat tax: {n23} pagine, regole, tabella delle regioni, Comuni vicini alla soglia, elenchi del sisma, towns.json, strumento (JS = Python su {j23} casi, ricerca di ogni Comune); riletti online: {len(r23)}: {len(e23)} errori")
    for x in r23:
        print("    ·", x)
    e24, n24 = controlla_sr()
    print(f"24. Schengen visa from the UK / from Dubai: {n24} pagine, cifre ricalcolate dal file della Commissione, tabelle, consolati, conversioni GBP/AED, importi di riferimento, fornitori, AXA spento, link: {len(e24)} errori")
    e25, n25, c25, b25 = controlla_esperimento()
    if G.ESP.get("chiuso_il"):
        print(f"25. Esperimento pagine citabili CHIUSO il {G.ESP['chiuso_il']}: formato su tutte le {n25} pagine (trattate + ex controllo: data, dateModified, "
              f"Key figures = dati, Dataset, {c25} CSV validi); misura di chiusura ricalcolata dalle visite per pagina: {len(e25)} errori")
    else:
        print(f"25. Esperimento pagine citabili: {n25} trattate (data, dateModified, Key figures = dati, Dataset, {c25} CSV validi), "
              f"{len(G.ESP.get('controllo', []))} di controllo invariate ({b25} identiche byte per byte all'impronta salvata): {len(e25)} errori")
    e26, n26, r26 = controlla_cer()
    print(f"26. Australian citizenship ceremony wait times: {n26} pagine (indice, council con domanda, tempi), {r26} righe ricontrollate sulla risposta ufficiale di Home Affairs, "
          f"tabelle, quote ponderate, storico, percentili, avviso, licenza, link: {len(e26)} errori")
    e27, n27, j27, r27 = controlla_ee(online="--offline" not in sys.argv)
    print(f"27. Sezioni in spagnolo e portoghese (denaro per entrare in Europa): {n27} pagine, importi = tabella della Commissione, esempi ricalcolati, "
          f"hreflang reciproci e selettore di lingua, citazioni = frammenti ufficiali, visti = Reg. 2018/1806, ETIAS senza date, SafetyWing, link, "
          f"calcolatore (JS = Python su {j27} casi); riletti online: {len(r27)}: {len(e27)} errori")
    for x in r27:
        print("    ·", x)
    e28, n28, r28 = controlla_vl(online="--offline" not in sys.argv)
    print(f"28. Visti di lunga durata per nazionalità (es/pt): {n28} pagine, fonti e impronte, importi e tabelle ricalcolati, tasse = frammenti, date dei listini, "
          f"hreflang, citazioni, link alle fonti, FAQ da ricerche vere, nessun affiliato, link; riletti online: {len(r28)}: {len(e28)} errori")
    for x in r28:
        print("    ·", x)
    e29, n29, r29 = controlla_infermieri()
    print(f"29. Infermieri formati all'estero e UK Ancestry visa: {n29} pagine, ricalcolo dai file NMC e JQ06, prima frase, tabelle (registro, nuovi iscritti, Irlanda, "
          f"Health and Care Worker, lista rossa, costi NMC e cambi, Ancestry per nazionalità e per anno), citazioni = frammenti, FAQ da ricerche vere, link, piè di pagina: {len(e29)} errori")
    for x in r29:
        print("    ·", x)
    e30, n30, r30 = controlla_tu()
    print(f"30. Liste delle università per i visti dei laureati (HPI, TTPS, J-Find): {n30} pagine, impronte e fonti, righe = liste ufficiali (lettore proprio sui file grezzi), "
          f"frammenti, università e Paesi, prima frase con risposta, fonte e data, tabelle ricalcolate, confronto dei visti, citazioni, FAQ da ricerche vere, nessun affiliato, link, piè di pagina: {len(e30)} errori")
    for x in r30:
        print("    ·", x)
    e31, n31, j31, r31 = controlla_h1b(online="--offline" not in sys.argv)
    print(f"31. H-1B wage level e lotteria pesata: {n31} pagine, impronte e fonti, estratto = CSV OFLC (file grezzi), valori BLS, selezione di occupazioni e aree ricalcolata, "
          f"prima frase, tabelle dei livelli e delle aree ricalcolate, confronto nazionale, stime DHS, stato delle regole, citazioni, FAQ da ricerche vere = JSON-LD, "
          f"calcolatore (JS = Python e = pagine statiche su {j31} casi), link, piè di pagina: {len(e31)} errori")
    for x in r31:
        print("    ·", x)
    e32, n32, r32 = controlla_ass(online="--offline" not in sys.argv)
    print(f"32. Health insurance for visas e Schengen visa insurance: {n32} pagine, impronta e fonti, valori = frammenti, pagine per visto solo con domanda salvata, "
          f"titoli, sitemap, FAQ, citazioni = frammenti, riga Health insurance nei programmi, HelloSafe (interruttore, ref, rel, trasparenza, nessuna promessa, "
          f"pagine ammesse), nessun riquadro doppio, nessun HelloSafe sulle pagine Paese dei rifiuti fuori dalla prova (controllo 51): {len(e32)} errori")
    for x in r32:
        print("    ·", x)
    e33, n33 = controlla_meta_nuove()
    print(f"33. Pagine dell'11/11/2026 (cerimonie per Stato e council nuovi, test di inglese per livello, Who moved where delle 10 nazionalità nuove): "
          f"{n33} pagine (in sitemap quelle in indice, controllo 34), titoli ≤ 65 e descrizioni ≤ 160 caratteri senza tagli, tutti diversi: {len(e33)} errori")
    e34, n34, s34, sez34, a34 = controlla_fuori_indice()
    print(f"34. Pagine fuori indice (noindex, follow; senza canonical, sitemap e AdSense; linkate da pagine in indice): {n34} ("
          + ", ".join(f"{k} {v[1]} fuori e {v[0]} in indice" for k, v in sez34.items()) + f"); sitemap {s34} URL; "
          f"in indice senza AdSense (poche parole proprie o pagina di servizio): {a34}; About e Contact: {len(e34)} errori")
    e35, n35, r35 = controlla_al(online="--offline" not in sys.argv)
    print(f"35. Riquadro AnchorLess (codice fiscale, interruttore {'acceso' if G.AL_ATTIVO else 'spento'}): {n35} pagine (attese = programma e Paese Italia, "
          f"Study in Italy, flat tax 7%, nessuna fuori indice), link ?via=massimiliano, rel, trasparenza, vie ufficiali, codice 5%, niente prezzi né promesse, "
          f"privacy; frammenti riletti online: {r35}: {len(e35)} errori")
    e36, n36, r36 = controlla_wise(online="--offline" not in sys.argv)
    print(f"36. Riquadro Wise (Partnerize, interruttore {'acceso' if G.WISE_ATTIVO else 'spento'}): {n36} pagine (attese = calcolatori, tabella nomadi, "
          f"DTV, Mexico residency, Study in Italy fondi; nessuna fuori indice, A/B o es/pt), link = dati, rel sponsored nofollow, "
          f"trasparenza, nessuna cifra né promessa, privacy; link online: {r36}: {len(e36)} errori")
    e37, n37, c37, r37 = controlla_grow(online="--offline" not in sys.argv)
    print(f"37. Grow by Mediavine (interruttore {'acceso' if G.GROW_ATTIVO else 'spento'}): tag ufficiale una volta nel <head> di {n37} pagine HTML "
          f"({c37['indice']} in indice, {c37['noindex']} noindex; en {c37['en']}, es {c37['es']}, pt {c37['pt']}), ID del sito giusto, privacy; online: {r37}: {len(e37)} errori")
    e38, n38, r38 = controlla_de(online="--offline" not in sys.argv)
    print(f"38. Health insurance in Germany for visas (sezione del 14/11/2026) e riquadro ottonova (interruttore {'acceso' if G.OT_ATTIVO else 'spento'}): {n38} pagine, "
          f"impronta e fonti ufficiali, citazioni = frammenti, titoli sulle frasi misurate, FAQ con volume, sitemap, collegamenti dalle pagine tedesche, "
          f"pagine A/B intatte, riquadro (pagine, link Awin, rel, trasparenza, nessun prezzo né promessa, privacy): {len(e38)} errori")
    for x in r38:
        print("    ·", x)
    e39, n39, r39 = controlla_gk(online="--offline" not in sys.argv)
    print(f"39. Riquadro Genki (interruttore {'acceso' if G.GK_ATTIVO else 'spento'}): {n39} pagine (elenco chiuso: Portogallo D8, Italia nomadi, Croazia, Ungheria; mai Spagna, "
          f"Germania, Schengen, LTR, D7, A/B, es/pt), regola ufficiale prima, frasi di Genki = letture, avvertenza, link di prodotto = dati, rel sponsored nofollow, "
          f"trasparenza, nessun prezzo né promessa, nessun widget, nessun riquadro doppio, colonna dell'indice senza link, privacy: {len(e39)} errori")
    for x in r39:
        print("    ·", x)
    e40, n40, r40 = controlla_av(online="--offline" not in sys.argv)
    print(f"40. Australia visas (sezione del 18/11/2026) e riquadro Migration Expert (interruttore {'acceso' if G.ME_ATTIVO else 'spento'}): {n40} pagine, impronta e fonti ufficiali "
          f"(Home Affairs, Federal Register of Legislation), punti = Schedule 6D, importi = frammenti della Schedule 1, citazioni = frammenti, calcolatore JS = Python, "
          f"titoli sulle frasi misurate, FAQ con volume, avviso (MARA), sitemap, collegamenti, riquadro: {len(e40)} errori")
    for x in r40:
        print("    ·", x)
    e41, n41, r41 = controlla_tf(online="--offline" not in sys.argv)
    print(f"41. Teach English abroad (sezione del 19/11/2026) e riquadro del partner TEFL (interruttore {'acceso' if G.TFA_ATTIVO else 'spento'}): {n41} pagine, impronta e fonti "
          f"ufficiali (JET Program USA, Ministerio de Educación, Korea Visa Portal, ambasciata thailandese di Londra, leggi di Taiwan, ambasciata cinese negli USA), "
          f"citazioni = frammenti, importi = frammenti o conversioni BCE ricalcolate, titoli sulle frasi misurate, FAQ con volume, avviso, nessun venditore di corsi, "
          f"sitemap, collegamenti, riquadro: {len(e41)} errori")
    for x in r41:
        print("    ·", x)
    e42, f42, u42, v42, b42, l42, s42 = controlla_recupero()
    print(f"42. Recupero dopo il cambio di dominio (25/11/2026): indice di {f42} sitemap per sezione con {u42} URL (= pagine in indice), "
          f"{G.SITEMAP_VECCHI} con {v42} vecchi indirizzi (fuori da indice e robots.txt), {b42} blocchi «Most used» con {l42} link "
          f"(pagine in sitemap, testo = H1, ordine delle visite, fuori dall'impronta del lastmod), home senza link a pagine noindex in scala o fisse, "
          f"con {s42} link verso pagine fuori indice (dal 5/12/2026 non ne esistono più: controllo 44): {len(e42)} errori")
    e43, r43, l43, p43, m43 = controlla_stessa_naz_lastmod()
    print(f"43. Riga «More about <Paese>» ({r43} pagine Paese, {l43} link, fuori dall'impronta) e lastmod senza le date di lettura "
          f"({p43} pagine provate cambiando le date; {m43} URL con lastmod diverso dal commit HEAD, tutti con un cambio di contenuto): {len(e43)} errori")
    e44, c44 = controlla_rimozione()
    print(f"44. Rimozione del 5/12/2026 (elenco congelato dati/rimozione.json, visite {c44['periodo']}): {c44['rimosse']} pagine fuori indice tolte dal sito "
          f"({c44['rimosse_con_visite']} con visite, {c44['visite_rimosse']} visite in tutto) e {c44['unite']} unite a un indice ({c44['visite_unite']} visite): nessun file, "
          f"nessun link interno o indirizzo scritto verso di loro ({c44['link']} link e {c44['file']} file letti); {c44['con_301']} con 301 in {RM_FILE} "
          f"({c44['regole']} regole: vecchio host e ramo in un salto + dominio; arrivo esistente, in indice, con l'ancora) e {c44['con_404']} senza regola (404); "
          f"{c44['rientrate']} rientrate in indice senza pubblicità; pagine online {c44['online_prima']} -> {c44['pagine']}, in indice {c44['prima']} -> {c44['in_indice']} "
          f"(= sitemap = tutte tranne la 404); script AdSense su {c44['ads']} pagine, nessuna sotto {SOGLIA_PAROLE_UNICHE} parole proprie o simile "
          f"≥ {SOGLIA_SOMIGLIANZA} a un'altra ({c44['sotto']} in indice senza script, {c44['simili']} per somiglianza); esperimento delle citazioni chiuso; "
          f"{c44['catena']} 301 del 5/12 portati all'arrivo finale (pagina di arrivo tolta il 26/12)")
    c2 = c44.get("secondo") or {}
    print(f"    Secondo sfoltimento del 26/12/2026 (visite {RM2_PERIODO}): {c2.get('tolte')} pagine senza visite tolte, 301 verso la pagina più vicina sopra di loro "
          f"({c2.get('arrivi')}) "
          f"({c2.get('ancore')} con l'ancora della riga), {c2.get('tenute')} tenute senza visite (home, primo livello, menu e piè di pagina, sopra "
          f"una pagina che resta); elenco {c2.get('ricalcolo')}; per sezione: "
          + ", ".join(f"{k} {v}" for k, v in sorted((c2.get('per_sezione') or {}).items())) + ".")
    c3 = c44.get("terzo") or {}
    print(f"    Unione del 29/12/2026 (audit indipendente, unioni certe): {c3.get('tolte')} pagine figlie con 301 alla pagina madre senza ancora "
          f"({c3.get('gruppi')}); tre righe per pagina (vecchio host e ramo in un salto, poi dominio), le assolute prima delle relative; "
          f"nessun hreflang verso di loro; tabella per Stato nell'indice dei tassi di rifiuto. Controllo 44: {len(e44)} errori")
    e45, c45, f45 = controlla_formato_esteso()
    print(f"45. Formato «facile da citare» fuori dall'esperimento (5/12/2026: riga «Updated on» = data vera, dateModified, «Key figures» con le cifre "
          f"già in pagina): {c45.get('facile', 0)} easiest, {c45.get('hub', 0)} hub, {c45.get('escluso', 0)} Paesi esclusi, {c45.get('generale', 0)} generali; "
          f"{c45.get('selt', 0)} pagine SELT (riga e dateModified) e {c45.get('cer', 0)} cerimonie (riga = dateModified di prima); {f45} pagine fuori indice senza formato; "
          + ("esperimento chiuso: formato anche sulle pagine ex controllo (controllo 25)" if G.ESP.get("chiuso_il") else
             f"{len(G.ESP.get('controllo', []))} di controllo senza formato e {len(G.ESP.get('trattate', []))} trattate, tutte uguali byte per byte alle impronte salvate")
          + f": {len(e45)} errori")
    e46, c46 = controlla_affiliazioni_v5()
    print(f"46. Affiliazioni solo dove il prodotto serve la pagina (5/12/2026, studio AdSense V5): riquadri su {c46['pagine']} pagine in indice su "
          f"{c46['in_indice']} ({c46['pagine'] / c46['in_indice']:.0%}, tetto {TETTO_PAGINE_AFF:.0%}), nessuno sotto {SOGLIA_AFF} parole proprie, nessuno su rifiuti (tranne le pagine della prova HelloSafe, controllo 51), "
          f"trasferimenti, cerimonie, elenchi dei centri d'esame, SafetyWing di DTV e Messico; per riquadro: "
          + ", ".join(f"{k} {v}" for k, v in sorted(c46['per_id'].items())) + f": {len(e46)} errori")
    e47, u47, p47 = controlla_2027(online="--offline" not in sys.argv)
    print(f"47. Cifre 2027 (13/12/2026): {u47} programmi con la tabella «Until / From» ricalcolata (indici con valore ufficiale successivo: "
          f"{', '.join(sorted(k for k, I in G.INDICI.items() if I.get('prossimo'))) or 'nessuno'}; già in vigore alla data {G.GIORNO_INDICI.isoformat()}: "
          f"{', '.join(sorted(G.CAMBIATI)) or 'nessuno'}), {p47} programmi con una cifra proposta solo nel riquadro «not yet official»: {len(e47)} errori")
    e48, n48, m48 = controlla_sottili()
    from collections import Counter as _C48
    _s48 = _C48(u.split("/")[0] if "/" in u else "(radice)" for u in SEGNALATE_48)
    print(f"48. Pagine da valutare (29/12/2026, misura severa a cifre mascherate, solo segnalazione): {n48} pagine in sitemap sotto {SOGLIA_INDICE_V} "
          f"parole proprie ({', '.join(f'{k} {v}' for k, v in sorted(_s48.items()))}), elenco = dati/sottili.json; nessuna pagina noindex oltre la 404; "
          f"nessun link verso indirizzi con 301; la pagina con meno parole proprie ne ha {m48}: {len(e48)} errori")
    e49, n49, t49, s49, p49 = controlla_quasi_doppie()
    print(f"49. Pagine stampo (29/12/2026, cifre mascherate): {n49} pagine in sitemap confrontate a coppie (Jaccard dei gruppi di 5 parole); "
          f"{t49} coppie oltre {SOGLIA_QUASI_DOPPIE} (" + ", ".join(f"{k} {v}" for k, v in sorted(s49.items())) + f"), massimo in {FILE_QUASI_DOPPIE.name}: {len(e49)} errori")
    for r, a, b in p49:
        print(f"    · {r:.3f} {a} ~ {b}")
    e50, n50, s50 = controlla_frasi_monche()
    print(f"50. Frasi e sezioni monche (26/12/2026): {n50} pagine, {s50} sezioni h2/h3 lette; nessuna sezione con solo titolo o titolo + lead, "
          f"nessun pezzo di frase dopo un link tolto, nessuna «own page» negli indici senza righe con link: {len(e50)} errori")
    e51, n51, ev51, acc51 = controlla_prova_hs()
    print(f"51. Prova HelloSafe sulle pagine Paese dei rifiuti (28/12/2026): {'accesa' if acc51 else 'spenta'}, {n51} pagine con il riquadro "
          f"(elenco di dati/affiliati.json), {ev51} eventi di clic diversi; link, rel, trasparenza, Commissione, nessuna promessa, nessun HelloSafe "
          f"sulle altre pagine Paese, riquadro fuori dall'impronta del lastmod: {len(e51)} errori")
    tutti = errori + e51 + e50 + e49 + e48 + e47 + e44 + e45 + e46 +e2 + e3 + e4 + e5 + e6 + e7 + e8 + e9 + e10 + e11 + e12 + e13 + e14 + e15 + e16 + e17 + e18 + e19 + e20 + e21 + e22 + e23 + e24 + e25 + e26 + e27 + e28 + e29 + e30 + e31 + e32 + e33 + e34 + e35 + e36 + e37 + e38 + e39 + e40 + e41 + e42 + e43
    if AVVISI:  # fonti che rispondono non-200 o con una pagina anti-robot (controllo 28): non sono errori
        per_punto = {}
        for k, _ in AVVISI:
            per_punto[k] = per_punto.get(k, 0) + 1
        print(f"AVVISI: {len(AVVISI)} (" + ", ".join(f"punto {k}: {n}" for k, n in sorted(per_punto.items(), key=lambda x: (0, int(x[0]), "") if x[0].isdigit() else (1, 0, x[0]))) +
              "); riletture online saltate, tutti gli altri controlli fatti:")
        for k, a in AVVISI:
            print(f" ~ [{k}] {a}")
    for e in tutti:
        print(" -", e)
    if tutti:
        sys.exit(1)
    print("TUTTO OK" + (f" (con {len(AVVISI)} avvisi)" if AVVISI else ""))


if __name__ == "__main__":
    main()
