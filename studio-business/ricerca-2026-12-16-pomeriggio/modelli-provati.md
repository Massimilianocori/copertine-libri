# Modelli con incassi pubblici dimostrati (piccoli costruttori, 2025-2026)

Ricerca del 16/12/2026, pomeriggio. Fonti lette oggi: TrustMRR (pagine pubbliche `.md` delle singole startup, verificate da Stripe, RevenueCat o Paddle; pagine di categoria Travel, Legal, Education e del canale SEO), elenco pubblico di Apify (`api.apify.com/v2/store` e `/v2/acts/...`). Cambio usato: 1 $ = 0,90 €. Non letti: RapidAPI (vuota senza JavaScript, già vista l'11/11), Chrome Web Store, Indie Hackers, Flippa e Acquire.com (per mancanza di tempo).

## 0. Risposta in breve

**Nessuna idea supera con sicurezza i 3.000 €/anno centrali.** Il fatto più utile della giornata è una misura nuova che il progetto non aveva:

> **Chi vende la preparazione a un esame di cittadinanza o di immigrazione incassa 0,06-0,19 $ per ogni visitatore (pagamenti verificati).** La pubblicità ne rende 0,0017-0,0028 €. È **da 30 a 100 volte di più.**

| Prodotto (TrustMRR) | Esame | Prezzo | Visitatori in 30 giorni | Incasso in 30 giorni | $ per visitatore | Incasso in 12 mesi |
|---|---|---|---|---|---|---|
| [Francopass](https://trustmrr.com/startup/francopass.md) (app + web) | examen civique e colloquio di naturalizzazione (FR) | da 4,99 € | 16.666 | 3.149 $ | **0,19** | 23.724 $ |
| [GermanLanguagePractice](https://trustmrr.com/startup/german-language-practice.md) | Goethe/TELC A1-B2, DTZ, Einbürgerungstest | 9,99 € per 5 prove PDF + MP3 | 725 | 88 $ | **0,12** | 3.540 $ (16.721 $ in tutto, in calo) |
| [Prep For Certs](https://trustmrr.com/startup/prep-for-certs.md) | certificazioni informatiche | 19,99 $/anno, 29,99 $ a vita | 6.194 | 381 $ | **0,06** | 10.035 $ |
| [lebenindeutschlandtest.eu](https://trustmrr.com/startup/leben-in-deutschland-test.md) | Einbürgerungstest (DE) | "Free" + extra | manca | 559 $ | manca | 5.016 $ |
| [examready.at](https://trustmrr.com/startup/exam-ready.md) | ÖSD (AT) | 24,90 €/mese | manca | 136 $ | manca | 564 $ (dal 6/2026) |
| [FreeTCF](https://trustmrr.com/startup/freetcf.md) (app, Canada) | TCF Canada / TCF | manca | manca | 20.244 $ | manca | 222.174 $ |
| [Tree Nerd Academy](https://trustmrr.com/startup/tree-nerd-academy.md) | esame professionale ISA Arborist (USA) | 60-229 $ | 10.730 | 42.389 $ | 3,93 | 311.007 $ |

Tutti letti il 16/12/2026. Tree Nerd è un esame di mestiere a prezzo alto (paga spesso il datore di lavoro): non è confrontabile con EsameB1, lo tengo solo come tetto.

Le altre due strade chieste dal tema danno **NO** con numeri nuovi:
- **Apify con i nostri dati** (CCNL, festivi, buste paga, bagagli, visti, esami): nessun programma vicino ai nostri dati supera 2-3 utenti al mese (sezione 3).
- **API di dati che vendono davvero** (es. [SoldComps](https://trustmrr.com/startup/soldcomps.md), prezzi venduti di eBay, 30.345 $ in 30 giorni) vendono dati **commerciali e difficili da ottenere** a rivenditori. Le nostre regole ufficiali sono gratuite alla fonte: nessun compratore visibile.

---

## 1. Candidato 1: "Prove d'esame B1 con audio" su EsameB1 (Pass) — voto 5,5

**Prodotto e prezzo.** 4-6 prove complete dell'esame B1 per la cittadinanza (ascolto con audio, lettura, scrittura) con correzione e spiegazioni, 9,90-14,90 €. È la stessa forma di GermanLanguagePractice (5 prove PDF + MP3 a 9,99 €) e di Francopass (da 4,99 €). Già studiato come "Pass EsameB1" in `FISCO-PASS-ESAMEB1.md` e "kit" in `PIANO-FATTURATO.md` sez. 2.4: **la cosa nuova di oggi è il tasso misurato**, che prima era un'ipotesi (0,15-0,3 % di chi visita, mai verificato).

**Chi paga.** Stranieri che chiedono la cittadinanza italiana (B1 obbligatorio).

**Domanda misurata.** EsameB1 427 visite nell'ultima settimana, 1.906 in 28 giorni (`PIANO-FATTURATO.md`, righe 34-38). Tasso di incasso per visitatore dei prodotti simili: 0,06 / 0,12 / 0,19 $ (tabella sopra).

**Conto (€/anno, lordo, prima delle commissioni).** Visite al mese: 1.906 × 30/28 = circa 2.040.
- Pessimo: 2.040 × 12 × 0,06 $ × 0,90 = **1.320 €**
- Centrale: 2.040 × 12 × 0,12 $ × 0,90 = **2.640 €**
- Buono: 2.040 × 12 × 0,19 $ × 0,90 = **4.190 €**
- Da togliere: commissioni della piattaforma di pagamento (5-10 %), copie del libro cannibalizzate (**manca** quante), contributi.
- **Il cancello fiscale resta.** Se l'INPS lo legge come commercio servono circa 3.000 €/anno di contributi minimi (`PIANO-FATTURATO.md` sez. 2.4). Con il tasso centrale il Pass **paga appena i contributi**: guadagno netto vicino a 0. Il pareggio è a circa 27.800 visite l'anno (3.000 € ÷ 0,108 €), cioè **535 visite a settimana**. EsameB1 oggi sta fra 427 e 635.
- Con la strada "lavoro autonomo con correzione personale vera" (`FISCO-PASS-ESAMEB1.md` punto 7) non c'è il minimo, ma serve tempo di Massimiliano per correggere: **manca** quanto.

**Concorrenti.** In Italia: **manca** la verifica di oggi (vedi `ricerca-2026-10-21.md` sugli esempi ufficiali dei 4 enti). Gli enti pubblicano prove d'esempio gratuite: è il punto debole, il prodotto deve valere più del PDF gratuito.

**Canale.** Le pagine di EsameB1 che già ricevono visite da Google. Niente social e niente email a freddo.

**Lavoro.** 20-30 ore di agente (prove, audio, pagine, pagamento); 2-4 ore di Massimiliano (rilettura delle prove, account di pagamento, commercialista).

**Rischi.** Fisco (sopra). I tassi vengono da prodotti in tedesco e francese, con app e in parte Reddit e Instagram: in italiano possono essere più bassi. Il calo di GermanLanguagePractice (16.721 $ in tutto, 88 $ negli ultimi 30 giorni) dice che un pacchetto PDF fermo si esaurisce.

**Voto 5,5.** Il modello è provato e il tasso ora è misurato, ma con le visite di oggi il centrale (2.640 € lordi) resta sotto i 3.000 € e sotto il costo della scelta fiscale sicura. **Diventa 7 quando EsameB1 passa stabilmente 600 visite a settimana**, oppure nella forma senza nodo fiscale: un **secondo libro KDP di prove con audio sul sito**, già proposto in `PIANO-FATTURATO.md` sez. 2.4. Per il libro servono 3 ricerche BookBeam (vedi la fine).

## 2. Candidato 2: libro KDP in francese per l'examen civique 2027 — voto 4,5 (da verificare)

**Prodotto e prezzo.** Libro "Examen civique 2027: 400 QCM corrigés" su Amazon.fr, 12-15 €. Royalties KDP, quindi diritti d'autore: nessun nodo fiscale nuovo.

**Chi paga.** Stranieri in Francia: l'esame è obbligatorio dal 1/1/2026 per la carta pluriennale, la carta di residente e la naturalizzazione (`ricerca-cloni-esameb1-2026-10-30.md` sez. 3.3).

**Domanda misurata.** Francopass incassa 3.149 $ in 30 giorni con 16.666 visitatori, dati verificati ([TrustMRR](https://trustmrr.com/startup/francopass.md), letto il 16/12). Vendite di libri su Amazon.fr: **manca** (Amazon dal server dà 503).

**Concorrenti.** Già libri "examen civique 2026" su Amazon.fr (`ricerca-cloni-esameb1` sez. 3.3, punto d); quanti e con che BSR: **manca**.

**Conto.** **Ipotesi** senza BookBeam: 0 / 600 / 2.500 €/anno. Non lo alzo finché non ci sono i BSR.

**Lavoro.** 30-40 ore di agente; 1-2 ore di Massimiliano (copertina, caricamento). Massimiliano non legge il francese: la rilettura sarebbe solo dell'agente.

**Rischi.** Mercato già coperto da editori francesi; domande d'esame ufficiali con regole di riproduzione da controllare.

**Voto 4,5.** La domanda è provata dall'app, ma per il libro non c'è ancora un numero.

## 3. Strade scartate con i numeri di oggi

### 3.1 Programmi Apify con i nostri dati

Letto il 16/12/2026 da `api.apify.com/v2/store?search=...`. Il numero è quello degli utenti degli ultimi 30 giorni del primo risultato pertinente.

| Ricerca | Primo programma pertinente | Utenti in 30 giorni |
|---|---|---|
| payroll | `wishbone_data/davis-bacon-wage-determinations` (salari minimi federali USA, 0,002 $ a riga) | 2 |
| collective agreement | nessuno pertinente (i risultati sono offerte di lavoro e moda usata) | 0 |
| public holidays / holiday | nessuno pertinente (escono raccoglitori di Facebook, TikTok, immobili) | 0 |
| baggage | nessuno sulle regole (solo prezzi dei voli) | 0 |
| gazzetta | `promptica/gazzetta-ufficiale-rag` | 3 |
| visa | `conserving_celerytop/uk-visa-sponsor-register-api` (registro ufficiale britannico) | 42 (nato il 4/10/2026; 92 in tutto) |
| trademark | `automation-lab/euipo-tmview-trademarks-scraper` | 148 |
| tender | appalti di Singapore, India, ONU, TED | 25-30 |

Gli utenti non sono incassi: Apify regala 5 $ al mese a ogni utente e i prezzi sono di 0,002-0,005 $ a riga, quindi molti usi non pagano nulla. L'unico dato ufficiale sui visti con utenti (42) è il registro degli sponsor britannici, che serve a chi cerca lavoro, non le nostre soglie di reddito. **Conferma il NO dell'11/11 e del 2/12** (`ESPLORATE.md`: mediana degli sviluppatori 0 utenti).

### 3.2 Altre idee guardate su TrustMRR, una frase ciascuna

- **Servizio visto con avvocato** ([Get Brazil Visa](https://trustmrr.com/startup/get-brazil-visa.md): 599 $ a pratica, 4.545 $ in 30 giorni con 1.043 visitatori, da SEO): in Italia servirebbe un avvocato socio e il procacciamento di clienti per avvocati è vietato (art. 37 del codice deontologico, già NO in `ESPLORATE.md`); in più chiede molto tempo a Massimiliano.
- **Avvisi a pagamento su disponibilità** ([Store Stock Checker](https://trustmrr.com/startup/store-stock-checker.md): 5-20 $/mese, 4,00 $ a visitatore): per gli esami B1 non è misurato che i posti finiscano; **manca** la prova che serva un avviso a pagamento invece di quello gratuito che EsameB1 ha già (62 iscritti).
- **Controllo foto per visti** ([visaphotocheck](https://trustmrr.com/startup/visaphotocheck.md): 12,99 $, 429 $ in 30 giorni): già NO in `ESPLORATE.md` (affollato) e vendita diretta.
- **Moduli e contratti generati** ([car-docs.ro](https://trustmrr.com/startup/car-docs-ro.md): 29,99 lei, 10.288 $ in 12 mesi; [V62Form](https://trustmrr.com/startup/v62form.md): 0 $ negli ultimi 3 mesi): in Italia la vendita d'auto passa da ACI e STA, e documenti legali senza revisione sono già NO (8/11).
- **API di dati che vendono** (SoldComps, 31,78 $ a visitatore): vendono dati commerciali difficili da ottenere; i nostri sono pubblici e gratuiti alla fonte.
- **Esami professionali a prezzo alto** (Tree Nerd, 3,93 $ a visitatore): il modello migliore della lista, ma serve un esame di mestiere con migliaia di candidati e una competenza che Massimiliano non ha. **Da cercare in una ricerca a parte**, perché il tasso è 20-60 volte quello degli esami di cittadinanza.

## 4. Cosa serve da Massimiliano

Tre ricerche BookBeam su **amazon.it** (BSR dei primi 10 risultati):
1. `simulazioni esame b1 cittadinanza`
2. `test italiano b1 cittadinanza esercizi audio`
3. `CILS B1 cittadinanza`

Tre ricerche BookBeam su **amazon.fr**:
1. `examen civique 2026`
2. `examen civique naturalisation QCM`
3. `livret du citoyen`

## 5. Idee scartate (una riga ciascuna)

- Programmi Apify o API per CCNL, festivi, buste paga, bagagli, visti, date d'esame: 0-3 utenti al mese per i programmi simili, nessun compratore visibile.
- Servizio visto con avvocato (modello Get Brazil Visa): vietato procacciare clienti per avvocati in Italia e troppo tempo di Massimiliano.
- Avvisi a pagamento sulle sessioni d'esame: nessuna prova di scarsità di posti, e c'è già l'avviso gratuito.
- Moduli e contratti generati: documenti legali senza revisione, già NO.
- Controllo foto per visti: affollato, già NO.
