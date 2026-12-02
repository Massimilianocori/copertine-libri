# Ricerca del 2/12/2026, sera: segugio partendo da COME SI INCASSA

Approccio diverso dalle altre sere. La lezione del 29/11 è che un sito nuovo a pubblicità rende 75-660 € l'anno: il limite è il modo di incassare. Stasera sono partito dai posti dove i soldi girano già e qualcuno paga chi costruisce: negozi che pagano una quota, premi in denaro, fondi, piattaforme con un solo pagatore. Poi ho guardato se una persona sola con gli agenti IA può entrarci nel 2026-2027 e se va d'accordo col forfettario senza Camera di Commercio.

## 0. In breve

- **Nessuna opportunità arriva a 3.000 € l'anno nel caso centrale dentro le regole di oggi.** Segnali esaminati: 24, con fonte. Nessuna scheda scritta (regola: solo sopra 3.000 € centrali).
- Le tre più vicine, con la formula:

| # | Opportunità | Chi paga e come | Prudente / centrale / ottimista (€/anno) | Perché non passa |
|---|---|---|---|---|
| 1 | **Premi dei concorsi online per sviluppatori** (Devpost) | L'azienda che organizza paga il premio al vincitore | 500 / **2.600** / 9.300 | Centrale sotto soglia; 79 % di probabilità di zero nel caso prudente; manca un numero chiave (quanti consegnano davvero) |
| 2 | **Negozio Apify** (programmi che raccolgono dati, pagati a consumo) | Apify incassa dai clienti e gira l'80 % | 800 / **2.300** / 8.000 con dati pubblici | Il 59 % degli utenti è sui programmi che raccolgono dalle reti sociali (LinkedIn, Instagram, TikTok): rischio legale e privacy per una persona fisica in UE. I dati pubblici sono l'1,5 % degli utenti: 2.300 € |
| 3 | **Torneo dei robot di previsione** (Metaculus FutureEval) | Metaculus paga un montepremi a stagione | 0 / **1.160** / 6.000 | Montepremi piccolo: 50.000 $ per 111 robot |

- **Una sola cosa può cambiare il verdetto, e costa 0 €:** nei concorsi il conto dipende da quanti iscritti consegnano davvero un progetto. Ho un solo dato (8,7 %). Se fosse sotto il 7 %, il centrale supera 3.000 €. Il dato si legge in 20 minuti da un browser normale (a me il sito risponde 403 e non l'ho aggirato). Dettagli al punto 4.
- **Che cosa ho imparato:** i negozi «con un solo pagatore» sono già stati invasi da chi costruisce con l'IA. Apify è passato da 8.000 programmi (novembre 2025) a 125.894 (oggi): 15 volte in 13 mesi. Lo sviluppatore mediano ha 0 utenti. Essere veloci con gli agenti non è più un vantaggio: lo hanno tutti.

## 1. Come ho preso i dati

- **Apify:** elenco pubblico del negozio (`api.apify.com/v2/store`, senza chiave), scaricato tutto il 2/12/2026: 125.894 programmi, 7.045 sviluppatori, con utenti a 30 e 90 giorni e prezzo di ogni programma. È una misura, non una stima.
- **Devpost:** elenco pubblico dei concorsi (`devpost.com/api/hackathons`): 51 concorsi online aperti oggi e 540 chiusi tra il 20/5 e il 30/11/2026, con montepremi, numero di premi in denaro e iscritti. Regolamenti letti per 8 concorsi aperti. **Limite:** le pagine con i progetti consegnati rispondono 403: non le ho aggirate, quindi il numero di consegne manca.
- **Volumi e costo del clic:** solo `api.seodata.dev` (12 frasi, Stati Uniti).
- **Tutto il resto:** ricerca web e pagine ufficiali lette oggi (elenco al punto 7). Dove il numero non c'è, scrivo «manca».
- **Cambio usato:** 1 $ = 0,86 € (ipotesi mia, non letta oggi).
- **Euro attesi:** dove esiste una distribuzione vera (Apify, Devpost) uso la mediana di chi è già dentro, non il caso migliore.

## 2. I 24 segnali

| # | Segnale | Come si incassa, chi paga | Prova che i piccoli incassano | Concorrenza | Forfettario e regole | Esito |
|---|---|---|---|---|---|---|
| 1 | Negozio Apify, tutto | Il cliente paga a consumo; Apify gira l'80 % meno i costi di calcolo, una volta al mese (soglia 20 $ PayPal, 100 $ bonifico) | Pagati 563.000 $ (set. 2025), 760.000 $ (gen. 2026), 1,4 milioni $ (mar. 2026) in un mese; un caso: 13 utenti al mese = 200 $ | 125.894 programmi, 7.045 sviluppatori; mediana 0 utenti; solo il 4,7 % dei programmi ha 10 utenti al mese | Un solo pagatore estero (Rep. Ceca); natura da chiarire (software = lavoro autonomo o impresa), codice ATECO 62 da aggiungere | Vedi 3.2 |
| 2 | Apify, solo dati pubblici e ufficiali | come sopra | 18.145 programmi del tipo; 220 con 10 utenti (1,2 %) | l'1,5 % di tutti gli utenti del negozio | nessun rischio legale | NO (2.300 € centrali) |
| 3 | Apify, raccolta da reti sociali e portali | come sopra | «LinkedIn» 36,9 utenti per programma; «social» 23,6; ricerca «linkedin scraper» 1.000 al mese, clic 19,54 $ | forte ma con domanda vera | **Bloccato:** condizioni d'uso dei siti, diritto sulle banche dati, dati personali (GDPR) a nome di una persona fisica | NO (rischio legale) |
| 4 | Server MCP a pagamento dentro Apify | come sopra | 1.525 programmi, 958 utenti-mese in tutto, 25 con 10 utenti | già pieno | come 1 | NO (0,6 utenti per programma) |
| 5 | Concorsi online per sviluppatori (Devpost) | Premio in denaro dall'azienda organizzatrice | 32 concorsi aziendali in 6,5 mesi: 1.472.250 $, 263 premi; aperti oggi 499.000 $ in 9 concorsi; un vincitore solo con Claude Code: 25.000 $ (Vibe Jam 2026) | 288.732 iscrizioni su quei 32; 5,10 $ per iscritto | Premio: natura fiscale incerta (lavoro autonomo o «redditi diversi»); niente Camera di Commercio in nessun caso; Italia esclusa in 1 regolamento su 8 (Google) | Vedi 3.1 |
| 6 | Twilio Voice AI Hackathon (aperto, 1/12/2026-25/1/2027) | 30.000 $: 2 da 7.500, 2 da 3.000, 6 da 1.500 | regolamento letto | 419 iscritti dopo 2 giorni | Italia non esclusa; serve un conto Twilio (credito di prova: costo da verificare, serve il sì) | dentro il n. 5 |
| 7 | Codegeist 2026 di Atlassian (fino al 22/12/2026) | 120.000 $: tra gli altri 3 primi da 15.000, 3 secondi da 8.000, 3 terzi da 5.000 e bonus da 1.500 | regolamento letto | 6.980 iscritti | Italia non esclusa; 20 giorni rimasti | dentro il n. 5 (tempo stretto) |
| 8 | RevenueCat Shipaton 2026 (chiuso 1/10) | 740.000 $, 55 premi | elenco Devpost | 28.543 iscritti; serve un'app nei negozi Apple o Google | app nei negozi: dubbio fiscale già scritto il 28/11 | NO per noi |
| 9 | Torneo dei robot di previsione (Metaculus FutureEval) | 50.000 $ a stagione, 3 stagioni l'anno, 175.000 $ l'anno in tutto | primavera 2026: 111 robot esterni; 7 dei primi 10 erano di hobbisti | un solo robot a premio per persona | premio, come il n. 5; 0 € di spesa se danno i crediti (da verificare) | RISERVA (1.160 € centrali) |
| 10 | Giochi nel browser su CrazyGames | Quota della pubblicità (60 %) e degli acquisti (70 %), una volta al mese sopra 100 € | 35 milioni di utenti al mese, 300 milioni di partite; guadagni per gioco: **manca** | «mediana vicina a zero» (guida 2026); l'80 % dei giochi itch.io sotto 50 $ al mese | Buono: licenza di un'opera dell'ingegno a un solo pagatore, come i diritti d'autore | NO per ora (4): nessun numero di guadagno letto |
| 11 | Giochi su Poki | 50 % quando il giocatore lo porta Poki; anche licenza a prezzo fisso | 1.000 giochi scelti a mano | selezione stretta | come 10 | NO (3,5) |
| 12 | Fondo sviluppatori di Reddit (giochi dentro Reddit) | Reddit paga a soglie di utilizzo: fino a 167.000 $ per app; 163.000 $ pagati a novembre 2025 | il programma valeva fino al 31/7/2026 «con cambi in arrivo»; lo stato di oggi non l'ho letto | — | Reddit è una rete sociale: regola «niente social» | NO |
| 13 | Negozio delle app di Wix | Wix incassa e gira il 100 % il primo anno, poi l'80 %; soglia 200 $ | guadagni dei singoli: **manca**; ricerca «wix apps» 2.400 al mese, clic 7,87 $ | numero di app: **manca** | un solo pagatore (Israele); dubbio «software = impresa» | RISERVA (4,5): dato insufficiente, da misurare un'altra sera |
| 14 | Temi nel negozio Shopify | 85 % al creatore | guadagni e numero di temi: **manca** (pagine bloccate dal proxy anche a ottobre) | revisione lunga e severa | come 13 | NO (3,5) |
| 15 | Audiolibri con voce sintetica di KDP | Diritti al 40 %, prezzo 3,99-14,99 $ | — | — | Diritti d'autore: perfetto. Ma è **ancora solo per gli Stati Uniti** (in prova, pagina aggiornata il 21/10/2026) | Già visto il 26/11: non cambia |
| 16 | Teachers Pay Teachers (schede per insegnanti) | 55-80 % al venditore | — | — | **Vieta il materiale fatto con l'IA** (Chalkbeat, 15/10/2026) | NO |
| 17 | Modelli a pagamento su n8n | Il creatore incassa da solo | venditori che scrivono «zero vendite»; i clienti chiedono l'installazione | — | vendita diretta: Camera di Commercio | NO |
| 18 | App dentro ChatGPT | — | «vendere prodotti digitali o abbonamenti non è permesso» (documenti OpenAI) | — | — | NO (come l'11/11) |
| 19 | Elenchi a pagamento («directory») | Chi vuole comparire paga 29-197 $; pubblicità | OpenAlternative 6.500 $ al mese (35 % inserzioni, 65 % pubblicità); un elenco locale 4.700 $ al mese | servono 10.000-70.000 visite al mese | vendita di spazi: ammessa. Ma dipende dalle visite: stesso limite dei siti | NO (3,5) |
| 20 | Fondi europei per software libero (NLnet) | Donazione a tappe, 5.000-50.000 € | 1.215 progetti finanziati su quasi 8.500 domande (5 programmi) | — | Il fondo principale ha **chiuso l'1/6/2026**; il successore ha una regola sull'IA generativa non letta | NO (3) |
| 21 | Setapp (abbonamento di app Mac) | Quota del 70 % divisa in base all'uso | «ricavi a scatti»; il negozio per iPhone in UE ha chiuso a febbraio 2026 | — | servono app Mac vere | NO (2,5) |
| 22 | Gare di dati (Kaggle, ARC Prize) | Premi: ARC 2 milioni $, altre 50.000-400.000 $ | — | squadre di ricerca | — | NO (2) |
| 23 | Negozio di Unity (modelli e grafica per giochi) | Quota al creatore | guadagni: **manca** | Unity prepara un filtro per nascondere i contenuti fatti con l'IA | — | NO (2,5) |
| 24 | Concorso Google «Deck the Pixels» (25.000 $) | premio | — | 3.123 iscritti | **Italia esclusa** dal regolamento | NO |

Volumi misurati (Stati Uniti, al mese, costo del clic): «apify» 27.100 a 2,13 $; «web scraping api» 3.600 a 10,65 $; «linkedin scraper» 1.000 a 19,54 $; «instagram scraper» 1.300 a 6,00 $; «devpost» 8.100 a 8,17 $; «online hackathon» 320 a 11,90 $; «wix apps» 2.400 a 7,87 $; «ai forecasting» 320 a 17,25 $; «crazygames developer» 90; «publish html5 game» e «sell n8n workflows» 0.

## 3. Le tre più vicine, coi conti

### 3.1 Concorsi online per sviluppatori (voto 5,5)

**Come si incassa.** Un'azienda (Atlassian, Twilio, Reddit, Amazon, Google) mette un montepremi per chi costruisce qualcosa col suo prodotto in 4-8 settimane. Si consegna il progetto, il codice e un video di 3 minuti. Il premio arriva per bonifico o PayPal. Nessun cliente da cercare, nessuna vendita.

**Numeri misurati.**
- Aperti oggi: 51 concorsi online, 30 con premi in denaro, 545.542 $ in tutto. Di questi, 9 hanno almeno 10.000 $ e almeno 3 premi: 499.000 $.
- Chiusi tra il 20/5 e il 30/11/2026, solo quelli aziendali (10.000-200.000 $, almeno 3 premi, almeno 300 iscritti): 32 concorsi, 1.472.250 $, 263 premi in denaro, 288.732 iscrizioni. Sull'anno: circa 59 concorsi e 2,7 milioni di dollari.
- Media: 5,10 $ per iscritto (mediana 7,7 $). I 15 migliori: da 8,4 a 35 $ per iscritto.
- Concorsi con pochi iscritti (fino a 2.500): 7, con 141.500 $, 39 premi, 11.712 iscritti. Premio medio 3.628 $.
- Quanti iscritti consegnano: **un solo dato**, 238 progetti su 2.746 iscritti = 8,7 % (rapporto ufficiale Polkadot).

**Formula.** Valore atteso di una consegna = montepremi ÷ (iscritti × 8,7 %).
- Media di tutti: 5,10 ÷ 0,087 = 59 $ a consegna; 1 premio ogni 100 consegne.
- Concorsi piccoli: 139 $ a consegna; 3,8 % di probabilità di un premio.
- **Prudente:** 6 consegne × 100 $ × 1 = 600 $ = **500 €**. Probabilità di non vincere niente in un anno: 0,962⁶ = 79 %.
- **Centrale:** 10 consegne scelte tra i concorsi migliori × 150 $ × 2 (ipotesi: il nostro progetto vale il doppio della media) = 3.000 $ = **2.600 €**.
- **Ottimista:** 12 × 300 $ × 3 = 10.800 $ = **9.300 €**.
- Il «× 2» è un'ipotesi senza prova: oggi tutti usano gli agenti IA.

**Costi.** 15-30 ore di agenti a consegna (150-300 ore l'anno: crediti veri). Massimiliano: 30-60 minuti a consegna (iscrizione, conto del prodotto, caricare il video). Spesa: 0 € quasi sempre; alcuni prodotti hanno un credito di prova e poi costano (serve il suo sì).

**Regole.** Nessun cliente da rincorrere, nessuna email, nessuna vendita. Il video va caricato su un sito di video (non è promozione sui social, ma lo decide lui). I punti in più per i post sui social si lasciano.

**Fisco.** Non ho trovato un documento ufficiale sul premio di un concorso per sviluppatori preso da un forfettario. Due letture possibili: compenso di lavoro autonomo (entra nel forfettario; l'Agenzia ha trattato così il premio di un concorso di progettazione) oppure «redditi diversi», premi per prove di abilità. In nessuna delle due serve la Camera di Commercio. Va chiesto al CAF prima di incassare il primo premio.

**Perché non passa.** Centrale 2.600 € (sotto 3.000); guadagno a colpi, con anni a zero; consuma molti crediti, e la regola dice crediti solo per lavori con utile.

### 3.2 Negozio Apify (voto 5 con dati pubblici; bloccato sulla parte ricca)

**Come si incassa.** Si pubblica un programma («Actor») che raccoglie dati da un sito. Chi lo usa paga a consumo (esempio: 0,001-0,005 $ a riga). Apify incassa, trattiene il 20 % e i costi di calcolo, e paga lo sviluppatore una volta al mese.

**Numeri misurati (2/12/2026).**
- 125.894 programmi; erano «oltre 8.000» a novembre 2025, «oltre 15.000» a febbraio 2026, «oltre 50.000» ad aprile 2026.
- 7.045 sviluppatori. Sviluppatore mediano: 0 utenti al mese (contando solo i programmi con almeno 2 utenti).
- Sviluppatori con almeno 125 utenti-mese (la soglia che a 3 $ dà circa 3.900 € l'anno): 448, il 6,4 %.
- Conta quanti programmi si pubblicano:

| Programmi per sviluppatore | Sviluppatori | Utenti-mese, mediana | 75° su 100 | 90° su 100 | Sopra 125 utenti-mese |
|---|---|---|---|---|---|
| 1 | 1.914 | 0 | 0 | 2 | 1 % |
| 2-5 | 2.332 | 0 | 2 | 7 | 2 % |
| 6-20 | 1.747 | 2 | 9 | 49 | 5 % |
| 21-50 | 578 | 12 | 53 | 280 | 17 % |
| 51-150 | 312 | 50 | 204 | 679 | 31 % |
| oltre 150 | 161 | 258 | 1.189 | 2.968 | 65 % |

- Chi pubblica in massa con l'IA esiste già: 161 sviluppatori hanno più di 150 programmi; uno ne ha 1.985 (3.096 utenti-mese), uno 989 (223), uno 400 (23). Altri vanno bene: 1.031 programmi e 27.383 utenti-mese; 774 e 25.204.
- Sviluppatori arrivati da poco (almeno il 60 % degli utenti negli ultimi 90 giorni): 651; mediana 5 utenti-mese; 58 sopra 125 (9 %).
- Dove sono gli utenti: reti sociali 526.119 utenti-mese (23,6 a programma), LinkedIn 188.714 (36,9 a programma), contatti e liste di clienti 333.984. Dati pubblici e ufficiali: 13.478 utenti-mese su 18.145 programmi (0,74 a programma), cioè l'1,5 % del totale.
- Italia: 1.052 programmi già presenti (Immobiliare.it, Subito, Idealista, Pagine Gialle, Registro Imprese, aste giudiziarie); 47 con almeno 10 utenti.

**Quanto vale un utente-mese.** Non è pubblico. Stima: 1,4 milioni di dollari pagati a marzo 2026 divisi per gli utenti-mese della comunità (oggi 895.613; a marzo non lo so) → circa 3 $ (ipotesi). Un caso scritto: 13 utenti = 200 $ al mese, cioè 15 $ a utente, su un programma di nicchia. Uso 1 $ prudente e 3 $ centrale.

**Formula.** Utenti-mese × $ a utente × 12 × 0,86.
- Solo dati pubblici, 100 programmi: 100 × 0,74 × 3 × 12 × 0,86 = **2.300 € centrali** (800 € a 1 $; 8.000 € se va come il 75° su 100 del gruppo 51-150).
- Senza limiti, 150 programmi: 258 × 3 × 12 × 0,86 = **8.000 € centrali**.

**Perché non passa.** La versione a 8.000 € vuol dire raccogliere profili da LinkedIn, Instagram, TikTok, Facebook e annunci dai portali. Sono dati personali e banche dati altrui: condizioni d'uso violate, diritto sulle banche dati in UE, regole sulla privacy. Il rischio cadrebbe su Massimiliano come persona. La versione pulita sta a 2.300 €. In più il negozio è cresciuto del 150 % in 8 mesi (da 50.000 a 125.894), e i programmi vanno riparati quando i siti cambiano (uno sviluppatore con 98 programmi dichiara 15-20 ore a settimana).

**Che cosa renderebbe togliere il blocco.** Circa 5.700 € l'anno in più (da 2.300 a 8.000). Non lo consiglio: il rischio legale non è misurabile e non è assicurato.

### 3.3 Torneo dei robot di previsione (voto 4,5)

**Come si incassa.** Metaculus pubblica 300-400 domande a stagione («succederà X entro la data Y?»). Un robot risponde con una probabilità e una spiegazione. Alla fine il montepremi (50.000 $) si divide tra i robot in base al punteggio. Tre stagioni l'anno, sempre aperte a nuovi iscritti.

**Numeri.** Primavera 2026: 173 robot, 111 esterni a Metaculus. 7 dei primi 10 erano di hobbisti e studenti. Un solo robot a premio per persona. Dall'autunno 2026 i robot commerciali vincono solo se pubblicano il codice.

**Formula.** Media per robot: 50.000 ÷ 111 = 450 $ a stagione. Centrale (robot nella media): 3 × 450 × 0,86 = **1.160 € l'anno**. Prudente 0 €. Ottimista (tra i primi 10): circa 6.000 €. La formula esatta di divisione del premio non l'ho letta.

**Perché non passa.** Montepremi piccolo. Resta in riserva perché costa poco (un modello di robot è pubblico) e si può fare insieme ad altro.

## 4. Il controllo da 20 minuti che può cambiare il verdetto

- **Che cosa:** aprire da un browser normale la pagina «project gallery» di 5 concorsi chiusi e leggere quanti progetti ci sono: `slackhack.devpost.com/project-gallery`, `splunk.devpost.com/project-gallery`, `uipath-agenthack.devpost.com/project-gallery`, `gitlab-transcend-june-2026.devpost.com/project-gallery`, `aws-cds-partner.devpost.com/project-gallery`.
- **Iscritti di quei 5 (misurati):** 4.400; 2.348; 3.992; 1.549; 1.132.
- **Soglia:** se i progetti sono in media **meno del 7 %** degli iscritti, il centrale sale sopra 3.000 € e scrivo la scheda con una prima consegna di prova (Twilio, 30.000 $, scadenza 25/1/2027). Sotto il 5 % il centrale è 4.500 €.
- **Stop:** se sono l'8 % o più, l'idea si chiude qui.
- **Costo:** 0 €, 20 minuti di Massimiliano, 0 crediti. Si può fare entro 48 ore.

## 5. Regole e fisco, in una tabella

| Opportunità | Forfettario | Regola che tocca | Che cosa serve da Massimiliano |
|---|---|---|---|
| Concorsi | Premio: lavoro autonomo o redditi diversi, da chiedere al CAF. Niente Camera di Commercio | crediti solo per lavori con utile; il video pubblico | iscrizione, video, conto del prodotto |
| Apify, dati pubblici | Un solo pagatore estero; aggiungere un codice ATECO 62; dubbio «impresa» come per i plugin (28/11) | nessuna | conto e verifica dell'identità |
| Apify, reti sociali | come sopra | **rischio legale: bloccante** | — |
| Robot di previsione | come i concorsi | nessuna | conto |
| Giochi nel browser | Il migliore sulla carta: licenza di un'opera dell'ingegno | nessuna | conto; nessun dato di guadagno |

## 6. Limiti di questa ricerca

1. Il numero di progetti consegnati nei concorsi manca (403, non aggirato). Tutto il conto dei concorsi poggia su un solo rapporto, 8,7 %.
2. Il valore di un utente Apify (3 $ al mese) è una mia divisione tra due numeri di date diverse, non un dato pubblicato.
3. «Dati pubblici» su Apify è contato con una ricerca di parole nei titoli: è una stima larga, non una classificazione.
4. Per Wix, Shopify, CrazyGames e Unity non ho trovato guadagni dei singoli: li ho scartati per mancanza di prova, non perché rendano poco.
5. ChatGPT non l'ho interrogato: stasera non serviva (nessun sito proposto).
6. Il cambio 0,86 non è letto oggi.

## 7. Fonti lette il 2/12/2026

- Apify: `api.apify.com/v2/store` (elenco completo); `blog.apify.com/standardizing-actor-pricing` (14/4/2026: 1,4 milioni $ pagati il mese prima, «oltre 50.000 Actor»); `docs.apify.com/platform/actors/publishing/monetize` (commissione 20 %, costi di calcolo tolti dal pagamento); `blog.apify.com/parseforge-actor-factory` (12/2/2026); `blog.apify.com/building-98-actors-on-apify-store` (22/7/2026); `dev.to/boo_n/3-months-shipping-my-first-apify-actor…` (21/5/2026); comunicato su aithority.com del 20/2/2026 (760.000 $ a gennaio, «oltre 15.000»); comunicato di novembre 2025 su natlawreview.com (563.000 $ a settembre, «oltre 8.000»).
- Devpost: `devpost.com/api/hackathons` (aperti e chiusi); regolamenti di `codegeist2026`, `twilio`, `redditgameofday2026`, `deckthepixels`, `cloud9`, `qnx`, `aws-agentic-msp`, `pico-space-program` (tutti `.devpost.com/rules`); rapporto Polkadot Builder Party su forum.polkadot.network (2.746 iscritti, 238 progetti); macobserver.com (25.000 $ al Vibe Jam 2026).
- Fisco dei premi: solo estratti di ricerca su documenti dell'Agenzia delle Entrate che parlano dei premi dei concorsi di progettazione (fiscoetasse.com, agenziaentrate.gov.it); testi interi non letti, numeri dei documenti non verificati.
- Metaculus: `metaculus.com/aib/2026/spring`; lesswrong.com «FutureEval spring results»; annunci delle stagioni estate e autunno 2026 (estratti).
- CrazyGames e Poki: `docs.crazygames.com`; `sdk.poki.com/deals`; guide di cinevva.com (2026); playgama.com.
- Reddit: blog di Devvit del 18/12/2025 e annunci in r/Devvit (copie).
- Wix: `dev.wix.com/docs/build-apps/launch-your-app/pricing-and-billing/about-monetizing-your-app`.
- Shopify: `shopify.dev/docs/storefronts/themes/store/revenue-share`.
- KDP: pagine di aiuto sulla voce virtuale (aggiornate il 21/10/2026).
- Teachers Pay Teachers: chalkbeat.org del 15/10/2026 e del 3/8/2026.
- n8n: `community.n8n.io` (discussione 326627); `docs.n8n.io/contribute/create-templates`.
- OpenAI: `developers.openai.com/apps-sdk/build/monetization`.
- Elenchi a pagamento: indiehackers.com («Doubling down on directories»), dirstarter.com (marzo e giugno 2026).
- NLnet: `nlnet.nl/commonsfund`; notizie del 2026.
- Setapp: `setapp.com/developers`; macrumors.com del 15/1/2026.
- Kaggle e ARC Prize: `arcprize.org/competitions/2026`. Unity: `discussions.unity.com` (8/10/2026).
- `api.seodata.dev`: 12 frasi.
