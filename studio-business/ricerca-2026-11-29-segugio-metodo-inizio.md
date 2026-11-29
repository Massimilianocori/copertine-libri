# Segugio col metodo dell'inizio — 29/11/2026

## Il metodo che ha funzionato, in 5 righe
1. **Come si è trovata la domanda (10/10/2026, file `intelaiatura/16`, `17`, `19`):** non coi volumi (Google Trends dava 429), ma con i suggerimenti di Google: 130 frasi provate in 3 mercati; passava solo la domanda precisa e scomoda («reddito per il visto X per una famiglia di 4», «tassa di soggiorno a Y per notte», «sede d'esame B1 a Milano, costo»).
2. **La fonte:** al massimo 3 fonti ufficiali per pagina, leggibili dal server (risposta 200), con numero, data e link. Dove la fonte mancava l'idea cadeva (Francia, Spagna, NIE).
3. **Chi rispondeva prima di noi:** forum, pagine vecchie (ETOA ferma al 2025), cifre in conflitto fra siti, uffici che non pubblicano il dato per caso singolo. Mai un sito ufficiale chiaro o un marchio grande.
4. **Quanto in fretta e da dove:** visite a settimana dal 19/10 al 15/11: EsameB1 114 → 189 → 392 → 575 → 635; Visa Income 62 → 55 → 129 → 344 → 572; Before You Fly 22 → 30 → 117 → 305 → 414. All'inizio Visa era quasi tutta ChatGPT (31 visite in 9 giorni); rete 19-26/10: Google 91, ChatGPT 62, dirette 26. Dopo il calo di Google del 21/11 (−70 % sui domini nuovi) ChatGPT è rimasto a 44-55 al giorno ed è la prima fonte (53 % su Before You Fly).
5. **Perché hanno vinto:** una domanda precisa per caso singolo (nazionalità × Paese, città × esame), il numero in tabella con fonte e data in cima alla pagina (pagine «facili da citare»: 138 visite da ChatGPT contro 54), e una risposta che ChatGPT da solo non aveva. Il volume da solo non ha mai funzionato: i 12 siti di metà novembre, scelti sul volume, fanno 0-5 visite a settimana (errore n. 10).

## Come ho misurato (e i limiti, detti chiari)
- **Volumi:** `api.seodata.dev/v1/keyword` (media mensile Google Ads, CPC, frasi simili). 142 frasi in 15 Paesi; 56 senza dato (404). **Limite grave:** le frasi nate nel 2026 non ci sono (risposta 404: «examen civique», «medborgarskapsprov», «earned settlement», «trump accounts», tutto ciò che finisce in «2027»). La domanda nuova si vede solo dai suggerimenti di Google, come il 10/10. L'andamento nel tempo l'API non lo dà: «in crescita» qui vuol dire «regola nuova con data» più suggerimenti ricchi, non una curva misurata.
- **Primi 10 risultati:** seodata non ha i risultati di ricerca (provati 11 indirizzi, tutti 404). Ho usato la ricerca web della sessione (motore USA): 27 ricerche, elenco dei siti che escono. Non è la prima pagina di Google Italia/Francia/Svezia al centimetro: è una prova, non una misura.
- **ChatGPT:** non posso interrogarlo. Ho giudicato dalla risposta dell'assistente della ricerca web sulla stessa domanda: se risponde bene e completo, scarto; se dice «non trovo il dato» o dà la regola vecchia, è un buco.
- **Visite attese:** dai nostri tre siti simili, non dall'1-3 % del volume. Prudente = 150 visite a settimana di media nell'anno (7.800 l'anno); centrale = 450 a settimana (23.400 l'anno), cioè il livello di EsameB1 e Visa alla settimana 6-7, senza crescere oltre.
- **Euro (formule di `PIANO-FATTURATO.md`):** pubblicità 1,70 € (prudente) e 2,79 € (centrale) ogni 1.000 visite; libro d'esame come EsameB1: prudente visite × 1,4 clic ogni 100 × 10 % × 5,64 €; centrale visite × 3 ogni 100 × 15 % × 5,64 €. I due tassi del libro sono ipotesi, come nel piano.

**Conto onesto, prima dei nomi.** Con queste formule un sito nuovo che va bene come EsameB1 rende **circa 13 € prudente e 65 € centrale l'anno di sola pubblicità**; con un libro d'esame **circa 75 € prudente e 660 € centrale**. Nessun argomento qui sotto arriva a 3.000 € l'anno nel caso centrale. Per arrivarci servirebbero 5 volte le visite di EsameB1 oppure un prodotto da 20-30 € invece di un libro da 5,64 € a copia. Porto lo stesso i tre migliori perché sono gli unici che passano il cancello nuovo (risultati deboli + domanda precisa + ChatGPT che non risponde bene) e perché sono tutti e tre esami: l'unico tipo di sito dove una visita vale 9-15 volte la pubblicità.

## Tutti gli argomenti esaminati (36)
Volumi = ricerche al mese misurate (somma dei gruppi distinti); «404» = frase assente da seodata. Esito: COSTRUIRE, RISERVA, NO.

| # | Argomento (Paese) | Volume misurato e CPC | Chi c'è nei primi risultati | Esito |
|---|---|---|---|---|
| 1 | **Esame d'inglese B2 per restare nel Regno Unito** (dal 26/3/2027 sale da B1 a B2) | circa 23.800 (b1 english test 12.100 a 2,39 £; english test citizenship 3.600 a 2,73; british citizenship english test 1.900; selt 1.300 a 4,73; english test for ilr 1.300 a 3,17; b2 english level 1.600; b2 english test 1.000) | studi legali medi, 3 siti piccoli, enti d'esame con pagine ancora ferme a «B1 per ILR»; l'assistente risponde **sbagliato** («di solito serve B1, non B2») | **COSTRUIRE** (7) |
| 2 | **Examen civique in Francia** (obbligatorio dall'1/1/2026): centri, prezzi, date | «examen civique» 404; vicini misurati circa 18.000 (naturalisation française 12.100 a 1,22 €; livret du citoyen 2.400; tcf irn 1.600 a 2,68); suggerimenti: oltre 60, con città e «prix» | 5 siti piccoli nati nel 2026 in prima pagina; nessuno dà prezzo e date per centro («rubrica vuota») | **COSTRUIRE** (6,5) |
| 3 | **Medborgarskapsprov, esame di cittadinanza in Svezia** (primo esame 15/8/2026) | 404; vicini circa 12.000 (svenskt medborgarskap 8.100 a 1,38 €; ansökan 1.600; nya regler 1.300 a 22,40) | hurbra.se (piccolo, primo su 3 ricerche), sito scherzo, quiz vuoto, un `pages.dev`, app; materiale ufficiale solo in svedese | **COSTRUIRE** (6) |
| 4 | Che cosa non si compra più con i buoni spesa SNAP, Stato × prodotto (USA, 22 Stati, date fino al 2028, 5 Stati annullati dal giudice il 22/6/2026) | circa 42.000 (what can you buy with food stamps 5.400 a 3,10 $; with ebt 4.400; protein powder 4.400; energy drinks 1.300; soda 1.600; candy 880…) | Propel (forte, pagine per Stato e per prodotto), TV locali, USDA; 4 deboli. L'assistente risponde **bene** (Gatorade in Texas, caramelle in Ohio) | RISERVA (4,5): ChatGPT risponde già; solo pubblicità, 13 / 65 € |
| 5 | Prova d'inglese per camionisti USA (controlli dal 25/6/2025) | 1.100 (cdl english requirement 320; truck driver english proficiency test 170 a 4,68 $) | PDF di un'associazione, testlify, practicetestgeeks, pagine statali fuori tema: deboli | RISERVA (4,5): risultati deboli ma domanda misurata piccola |
| 6 | Esame di cittadinanza in Finlandia (domande dal 1/3/2027) | 404; suomen kansalaisuus 1.600 | solo ministero e giornali: il materiale non è ancora uscito | RISERVA (5): riguardare quando Migri pubblica il materiale; mercato piccolo (migri.fi 403, non aggirato) |
| 7 | Calcolatore «earned settlement» (anni per restare nel Regno Unito) | ilr 10 years 3.600; ilr new rules 2.900; indefinite leave new rules 2.900; «earned settlement» 404 | già 6 calcolatori (ilrtracker, centuro, jobbatical, IAS, EIN, Sterling) | NO (3,5): c'è già; regole non ancora in vigore |
| 8 | No tax on tips: il mio mestiere è nell'elenco? (USA) | no tax on tips 90.500 a 14,47 $ | irs.gov/TTOC, NerdWallet, Axios, CBS | NO (2): ufficiale chiaro + marchi grandi |
| 9 | Calcolatore straordinari detassati (USA) | 6.600 a 3,08 $; overtime tax 60.500 | già scartato il 13/11 (calcolatori dei grandi siti) | NO (2,5) |
| 10 | Interessi del prestito auto deducibili: auto montata negli USA dal telaio | 2.900 a 4,16 $ (× 6 varianti uguali) | IRS rimanda al decodificatore NHTSA, che risponde | NO (3) |
| 11 | Obbligo di lavoro Medicaid dal 1/1/2027, Stato per Stato | 12.100 a 11,75 $; by state 480 | KFF con monitoraggio; già NO il 18/10 | NO (4): confermato |
| 12 | Nuovo piano di rimborso dei prestiti studenteschi RAP (USA) | repayment assistance plan 60.500 a 2,50 $; student loan calculator 60.500 a 12,46 $ | studentaid.gov, NerdWallet, TISLA | NO (2,5) |
| 13 | Nuovo test di cittadinanza USA, 128 domande (dal 20/10/2025) | american citizenship test 60.500; citizenship test 40.500; questions 27.100; CPC 0,25-1 $ | USCIS, USAHello con traduzioni in 10 lingue | NO (3): risposta ufficiale buona |
| 14 | Scaglioni IRMAA 2027 | 33.100 (2025) | 10 siti dedicati, già RISERVA il 14/11 | NO (confermato) |
| 15 | Calcolatore invalidità veterani | 135.000 a 1,69 $ | va.gov, Hill & Ponton; è l'esempio dell'errore n. 10 | NO |
| 16 | Trump accounts | 404 | verificatore ufficiale, già NO il 6/11 | NO (confermato) |
| 17 | Livello salariale H-1B e lotteria pesata | h1b wage levels 1.600 a 12,23 $; lottery results 22.200 | già decisa come sezione di Visa Income | non è un argomento nuovo |
| 18 | Calcolatore mutuo a 50 anni | 210 | qualunque calcolatore | NO (1) |
| 19 | Calcolatore dazi d'importazione (USA) | 4.400 a 3,95 $ + 4.400 a 8,02 $ | SimplyDuty, Zonos, Easyship | NO (3) |
| 20 | Cittadinanza canadese per discendenza (legge C-3) | US 4.400 a 1,44 $; CA 1.300 | strumento ufficiale «Am I Canadian», avvocati | NO (3) |
| 21 | Cittadinanza italiana per discendenza | US 14.800 a 2,79 $ | studi legali; è consulenza | NO (3) |
| 22 | Calcolatore stipendi 8ª commissione paghe (India) | 110.000 a 0,02 $; testa 368.000 | grandi giornali indiani; clic a 1-2 centesimi | NO (2) |
| 23 | Verifactu (Spagna, 2027) | 18.100 a 3,46 € | venditori di programmi (Holded, Quipu) | NO (3) |
| 24 | Calcolo pensione (ES 18.100; IT 27.100 a 0,67 €; FR 49.500 a 1,22 €) | vedi a sinistra | simulatori ufficiali (INPS, Seguridad Social, info-retraite) | NO (2) |
| 25 | Targa del monopattino (Italia) | circa 20.000 (6.600 + 8.100 + 2.900 + 1.600), CPC 0,07 € | Money, Altroconsumo, Fanpage, Geopop; ChatGPT risponde bene; obbligo già partito | NO (2) |
| 26 | Kei truck: in quali Stati sono legali | circa 2.500 | piccolo | NO (2) |
| 27 | Servizio militare tedesco, questionario e visita 2027 | 404; suggerimenti ricchi | non controllato: è notizia, nessuno strumento | NO (2,5) |
| 28 | «Professional degree» e tetti ai prestiti (USA) | professional degree 3.600 a 22,27 $; elenco 110 | una regola sola | NO (2,5) |
| 29 | Attese per l'esame di guida per sede (UK) | 3.600 a 1,95 £ | già studiato il 10/11 | NO (confermato) |
| 30 | Programmi che danno il permesso di lavoro dopo gli studi (Canada, PGWP) | 2.900 a 2,52 $; testa 6.600 | tabella ufficiale IRCC con ricerca | NO (3) |
| 31 | Esami di cittadinanza già vecchi (UK Life in the UK 135.000; DE Einbürgerungstest 60.500; ES CCSE 6.600 + 3.600; NL 8.100 a 3,99 €; AU 5.400) | vedi a sinistra | app e siti con anni di storia | NO (2,5): l'esame nuovo è il buco, quello vecchio no |
| 32 | Semestre filtro di medicina (Italia) | 1.900 a 2 € | Alpha Test, Testbusters | NO (2,5) |
| 33 | Legge sugli affitti UK (Renters' Rights) | 5.400 a 0,94 £ | GOV.UK, Shelter; già studiato l'11/11 | NO (confermato) |
| 34 | Calcolatore debito universitario (Australia) | 6.600 a 1,55 A$ | ufficiale e banche | NO (2) |
| 35 | Baliza V16 omologata (Spagna) | 4.400 + 1.900, CPC 0,22 € | elenco DGT, negozi; obbligo dal 1/1/2026 già passato | NO (2) |
| 36 | Punteggio graduatorie ATA (Italia, rinnovo 2027) | circa 2.500, CPC 0 | Orizzonte Scuola, sindacati con calcolatore | NO (2) |

Che cosa dice la tabella: dove il volume è grande (righe 8, 12, 13, 15, 22, 24) in cima ci sono enti e marchi grandi. I tre che passano hanno una cosa in comune: **un esame o un livello nuovo, deciso nel 2026, con data**, che gli enti spiegano male e che gli assistenti raccontano ancora con la regola vecchia.

## I primi 5

| # | Argomento | Volume | Andamento | Concorrenza | € l'anno prudente / centrale | Ore | Voto |
|---|---|---|---|---|---|---|---|
| 1 | Inglese B2 per restare nel Regno Unito | 23.800 misurati | regola in vigore dal 26/3/2027: picco gennaio-marzo | debole: risposte vecchie, nessuno strumento | 75 / 660 (13 / 65 pubblicità + 62 / 594 libro) | 20 | 7 |
| 2 | Examen civique Francia: centri, prezzi, date | non misurabile; 18.000 vicini | esame nato l'1/1/2026; 60+ suggerimenti | media: 5 siti piccoli sui quiz; vuoto su prezzi e date | 75 / 660 | 30 | 6,5 |
| 3 | Esame di cittadinanza Svezia | non misurabile; 12.000 vicini | primo esame 15/8/2026 (875 persone), poi tutti i richiedenti; 2.000 corone dal 2027 | la più debole | 75 / 660 | 25 | 6 |
| 4 | SNAP: che cosa non si compra, Stato × prodotto | 42.000 | 22 Stati, date nuove fino al 2028 | Propel forte; ChatGPT risponde già | 13 / 65 | 18 | 4,5 |
| 5 | Inglese per camionisti USA | 1.100 | controlli dal 2025 | debole | 75 / 660 se c'è il libro | 15 | 4,5 |

Sotto i 20.000 misurati: le righe 2 e 3 restano solo per «crescita chiara» (esame nuovo di legge), non per il volume. La 5 non raggiunge nessuna delle due soglie: è in tabella solo come quinta.

## Prove dei risultati per i tre scelti

### 1. Inglese B2 per restare nel Regno Unito
Fatto: dal 26/3/2027 chi chiede il permesso a tempo indeterminato deve avere il livello B2 e non più B1 (comunicato GOV.UK letto, 200; data riportata da Bates Wells, Lewis Silkin, KPMG). Chi presenta domanda prima resta a B1. Esenzioni invariate; esclusi i titolari BN(O) di Hong Kong.

| Ricerca | Che cosa esce | Deboli |
|---|---|---|
| B2 English requirement settlement 26 March 2027 who is affected exemptions accepted tests | Bates Wells, Lewis Silkin (3 volte), migrate-uk.com, thestandard.com.hk, legit.ng (2), Morgan Lewis, EIN, SCMP, morgansmithimmigration (2), KPMG, Davidson Morris | migrate-uk.com, morgansmithimmigration, legit.ng: 3 |
| B2 SELT speaking and listening test practice questions for indefinite leave to remain | ielts.org (3), Pearson PTE, IAS, idp (3), LanguageCert, how2become, Wikipedia, British Council. **Tutte parlano ancora di B1**; l'assistente conclude «di solito serve B1, non B2» | risposta vecchia ovunque |
| selt b2 test centre price booking near me Trinity ISE II LanguageCert B2 cost | talkdrill.com (blog), LanguageCert (6), Trinity (4), British Council (2), eecglobal. Prezzo Trinity B2 non trovato; LanguageCert 270 $ ufficiale contro 165 $ di un blog | talkdrill, eecglobal: 2; prezzi in conflitto |
| b2 english test for ilr 2027 which test accepted sample questions | università spagnole e italiane, tracktest, testgorilla, adaface, Cambridge: **nessun risultato sul tema** | 10 su 10 fuori tema |

Suggerimenti di Google (gb): «b2 english test for ilr», «…for citizenship», «…for spouse visa», «…for ilr 2027», «…sample questions», «…practice free»; «selt b2 test sample pdf», «selt b2 pass mark», «selt b2 test booking». Giudizio su ChatGPT: risposta vecchia o incerta → buco aperto fino a quando gli enti aggiornano le pagine.

### 2. Examen civique, Francia
Fatto: dall'1/1/2026 serve per la prima carta pluriennale, la carta di residente e la naturalizzazione; 40 domande, 45 minuti, 32 giuste. Due enti: CCI Paris Île-de-France (125 centri approvati) e France Éducation International. La pagina ufficiale (200) dice: «le tariffe sono fissate dal centro e possono cambiare da un centro all'altro». Nessuno pubblica l'elenco.

| Ricerca | Che cosa esce | Deboli |
|---|---|---|
| examen civique centre d'examen Lyon dates prix | prepacivique.fr (2), poi 11 pagine di vroomvroom.fr sull'esame della patente e il Goethe. L'assistente: «né calendario né elenco ufficiale dei centri a Lyon» | 1 sola pagina in tema, senza date |
| examen civique prix Marseille centre d'examen | prepacivique.fr (rubrica «quanto costa a Marseille» **vuota**), poi 17 pagine sulla patente | come sopra |
| examen civique 2026 questions et réponses qcm gratuit | digischool (medio), franceaccueil.com (5), prepacivique (2), testciviquefrance.fr, demarchesetrangers.fr, easy-quizzz, travail-industrie.com, un'app, un PDF d'università | 6 siti piccoli o nuovi: qui la risposta c'è già |
| examen civique prix inscription centre agréé liste officielle | CCI Paris, lefrancaisdesaffaires (5), testciviquefrance, prepacivique (4), FEI, service-public. Prezzo: «circa 70 €, da 65 a 80» solo da siti non ufficiali | prezzo vero per centro: nessuno |
| examen civique dispense qui est concerné | ministero (6 pagine, chiare), service-public, digischool, prepacivique, justice.fr | ufficiale buono: non è un buco |

Lettura: sui quiz siamo in ritardo di 11 mesi dietro 5 siti. Il buco è quello di EsameB1: **città × centro × prezzo × prossima data**. Suggerimenti: «examen civique prix paris / marseille / lyon», «centre lyon / annecy / rennes», «inscription … lyon / bordeaux», «résultat délai».

### 3. Medborgarskapsprov, Svezia
Fatto: regolamento 2026:451; primo esame il 15/8/2026 a Stoccolma, 875 persone, soglia 28 su 40, circa 700 promossi, risultati il 22/10. La pagina UHR (200) dice oggi: «iscrizioni chiuse; le informazioni sulla prossima data arriveranno». Dal 2027 costa 2.000 corone. Materiale ufficiale «Sverige i fokus» solo in svedese.

| Ricerca | Che cosa esce | Deboli |
|---|---|---|
| medborgarskapsprov frågor test online 2026 | easy-quizzz («0 frågor»), 3 app, testi di legge (5), TV4 (2), SVT, Migrationsverket, UHR, hurbra.se | easy-quizzz, hurbra.se, app, LinkedIn: 4+ |
| medborgarskapsprov nästa provtillfälle anmälan öppnar | **hurbra.se primo**, lagen.nu, Sveriges Radio, Migrationsverket (5), governo (3), TV4, due pagine fuori tema. Nessuno ha la data | hurbra.se (3 volte), fuori tema 2 |
| medborgarskapsprov antal rätt godkänt gräns resultat | **hurbra.se primo e secondo**, TV4 (3), testi di legge e di governo (9), Sveriges Radio | hurbra.se |
| swedish citizenship test practice questions english | hejsweden.com (pagina scherzo, prima), Sveriges Radio (5), The Local (6), `citizenshiptest.pages.dev` (201 domande), sito della patente | hejsweden, pages.dev, fuori tema: 3 |
| medborgarskapsprov 2027 anmälan provtillfällen orter avgift UHR | Migrationsverket, governo, testi di legge, hurbra.se; la Finlandia (migri.fi) in mezzo | nessuna risposta su date e sedi |

Lettura: un sito piccolo (hurbra.se) è primo su tre ricerche: un sito nuovo qui entra. Concorrenti veri: The Local (forte, a pagamento) e un `pages.dev` in inglese.

## Che cosa blocca e quanto vale toglierlo
- **Il tetto è il prezzo del prodotto, non le visite.** Con il libro a 5,64 € a copia il centrale è 660 €. Con un «pacchetto esame» da 19 € (simulazioni complete con correzione, come il pass di EsameB1) e gli stessi tassi: 23.400 × 3 % × 15 % × 19 € = **2.000 € l'anno a sito**. Regola che lo frena: `FISCO-PASS-ESAMEB1.md` (vendita diretta, contributi). Serve la decisione già aperta lì, non una nuova.
- **Un sito alla volta** (errore n. 10): parte il n. 1; gli altri due solo dopo che il precedente è online e controllato.
- **Lingue:** francese e svedese scritti dagli agenti. Per lo svedese serve un secondo revisore che legga la lingua; senza, il sito svedese esce in inglese con le parole chiave svedesi.

## Decisione proposta
Costruire i tre, in fila: **B2 Regno Unito (online il 3/12)**, **examen civique Francia (5/12)**, **Svezia (6/12)**. Schede in `schede/2026-11-29-nuovo-*.md`. Soglia comune a 28 giorni: almeno 60 visite nella quarta settimana, di cui almeno 10 da ChatGPT; sotto 20, il sito si ferma e non si tocca più.
