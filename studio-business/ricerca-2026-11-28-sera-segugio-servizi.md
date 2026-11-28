# Ricerca del 28/11/2026, sera: segugio sui SERVIZI (dove passano soldi per lavori fatti quasi tutti dall'IA)

Solo ricerca. Nessun sito toccato. Nessun commit. Nessuna spesa. Non sono un consulente fiscale.

Regola applicata («partire dal mondo, non da noi»): niente siti nostri, niente libri, niente negozi di app o plugin. Ho cercato **chi paga già oggi per un servizio** e ho contato i pagamenti.
Le due ricerche di oggi (libri-scadenza; negozi di software) non sono ripetute.

Regola di metodo: conto solo ciò che ho letto oggi. Dove il dato manca c'è scritto **manca** o **ipotesi**. Cambio: 1 $ = 0,90 €; 1 £ = 1,17 €.

## 0. In breve

- **Segnali esaminati: 21.** Nessuno era in `ESPLORATE.md` come servizio venduto da noi.
- **La scoperta della sera è un registro pubblico, non un'opinione.** L'ANAC pubblica ogni mese tutti i contratti pubblici italiani. Ho scaricato il file del 1/10/2026 (565.898 righe) e ho contato i contratti di **servizi** pubblicati a **settembre 2026**:
  - **39.546 contratti di servizi tra 500 e 40.000 €** in un solo mese. Il 93 % è «affidamento diretto» (niente gara).
  - Il **40 %** (15.853) passa dal **MEPA** (il mercato online della Pubblica Amministrazione: è l'ente che cerca il fornitore).
  - Su 33.963 contratti con il vincitore già scritto, **6.523 (19 %) li ha vinti una persona fisica o una ditta individuale**, non una società.
- **Dentro ci sono lavori che oggi l'IA fa quasi da sola**, pagati a prezzi di prima dell'IA: verbali delle sedute dei consigli comunali (10 contratti nel mese, 100.316 €), traduzioni di testi (29-59), contenuti e comunicazione (194, mediana 13.500 €), gestione della pagina «Amministrazione Trasparente» (11, da 1.600 a 6.000 €).
- **I mercati dei freelance sono in parte chiusi, in parte non misurabili.** Freelancer.com l'ho misurato: 36-170 offerte per ogni lavoro da 250-750 $ → no. Fiverr e Upwork dichiarano domanda in forte salita (ricerche «Claude Code» +938 % in sei mesi su Fiverr; competenze IA +109 % su Upwork) ma le loro pagine non si leggono dal server (403: non aggirato). Quanti venditori ci sono già **manca**.
- **I contatti pagati (pay per lead) esistono e hanno cifre pubbliche** (27,50-80 $ a contatto), ma servono visite che non abbiamo, o annunci a pagamento che costano più del contatto. No.
- **Onestà sui voti: nessuna idea arriva a 7.** Le tre scelte hanno il caso prudente a **0 €**. Passano solo perché la prova costa 0 € e 2-3 ore tue.

### Le tre scelte

| # | Idea | Chi paga | € l'anno prudente / centrale / ottimista | Ore agenti | Ore tue | Voto |
|---|---|---|---|---|---|---|
| 1 | **Fornitore MEPA di servizi fatti dall'IA** (verbali di consiglio, traduzioni di testi, contenuti, Amministrazione Trasparente) | Comuni, scuole, enti | 0 / 6.000 / 25.000 | 80 | 12 | **6** |
| 2 | **Vetrine dove il cliente viene da solo** (Malt Italia + Fiverr): agenti IA, automazioni, «Claude Code» | piccole aziende italiane ed estere | 0 / 3.000 / 15.000 | 40 | 15 + le risposte ai clienti | **5,5** |
| 3 | **Corsi sull'IA per scuole ed enti**, presi dagli avvisi pubblici | scuole, Comuni, società pubbliche | 0 / 4.000 / 12.000 | 30 | 40-60 (insegni tu) | **5,5** |

Somma centrale: **13.000 € l'anno**. Somma prudente: **0 €**. Sono stime con formula (sez. 3), non misure. I verificatori hanno dimezzato le nostre stime tre volte su tre: tienine conto.

**Che cosa devi fare tu (30 minuti, 0 €):** dire sì o no alla prova n. 1, e dirmi se hai già la **firma digitale** e la **PEC**. Senza firma digitale al MEPA non si entra (costa circa 30-70 € l'anno: è una spesa, quindi decidi tu).

## 1. Come ho preso i dati

| Fonte | Che cosa | Letta |
|---|---|---|
| dati.anticorruzione.it (ANAC), file `20261001-cig_csv.zip` e `20261001-aggiudicatari_csv.zip` | tutti i contratti pubblici; 565.898 righe, di cui 117.915 pubblicate a settembre 2026; 264.382 righe di vincitori | sì, per intero |
| api.seodata.dev | 70 volumi di ricerca con costo per clic (it, de, gb, us). Medie 2025 | sì |
| freelancer.com (API pubblica) | lavori aperti, offerte per lavoro, budget, 16 ricerche | sì |
| api.ted.europa.eu (gare europee) | 4 conteggi per codice | sì |
| Avviso MIM prot. 73226 del 27/3/2026 (PDF ufficiale, 11 pagine) | regole e tariffe dei corsi IA nelle scuole | sì, per intero |
| Ricerca web | comunicati Upwork, Fiverr, Malt; tariffe dei programmi a contatto; Outlier, Mercor; esperti UE; GPSR; Algora | estratti |
| fiverr.com, orizzontescuola.it | **non lette** (403: non aggirato) | no |
| Upwork e Malt (numero di venditori e di lavori) | **non letti** | no |
| Capitolato del MEPA per i professionisti senza Camera di Commercio | **non trovato**: è il primo controllo della prova n. 1 | no |

Limite del dato ANAC: è **un mese solo** (settembre 2026). Il file riporta l'importo a base del contratto, non l'incasso finale. I contratti sotto 5.000 € ci sono solo in parte. Moltiplicare per 12 è un'ipotesi.

## 2. I 21 segnali

| # | Segnale | Chi paga | Dato misurato oggi | Come arriva il cliente | Esito |
|---|---|---|---|---|---|
| 1 | Contratti pubblici piccoli di servizi (Italia) | Comuni, scuole, ASL, enti | 39.546 nel mese tra 500 e 40.000 €; 93 % affidamento diretto; 40 % via MEPA; 19 % vinti da persone fisiche | MEPA, avvisi pubblici | **Base della 1ª** |
| 2 | Verbali e resoconti delle sedute consiliari | Comuni e Province | 10 contratti nel mese, 100.316 € in tutto. Esempi: Civitavecchia 13.300 € per 12 mesi; Mariano Comense 7.350 € per 3 anni; Matino 3.000 € per 2 anni; Martina Franca 15.840 €. Vincitori: piccole srl (Alcantara, Stenotype Emilia, Microvision) e 3 persone fisiche | MEPA, avvisi | **1ª** |
| 3 | Traduzioni di testi per enti | musei, università, Comuni | codice «traduzione»: 29 contratti, 28 % a persone fisiche. Con la parola nel titolo: 59, mediana 11.200 € (ma molti sono interpreti dal vivo, che l'IA non fa) | MEPA, avvisi | **1ª** (solo testi scritti) |
| 4 | Contenuti, social, piani di comunicazione degli enti | Comuni, fondazioni, musei | 194 contratti, mediana 13.500 €, 3,1 milioni nel mese; 40 su 163 a persone fisiche | MEPA, avvisi | **1ª** con un limite: l'«ufficio stampa» chiede un giornalista iscritto all'albo (legge 150/2000) |
| 5 | Gestione della sezione «Amministrazione Trasparente» dei piccoli Comuni | Comuni | 11 contratti: Petrosino 6.000 €, Corbola 5.000 €, Fiumefreddo Bruzio 1.600 € | MEPA | **1ª** (pezzo piccolo) |
| 6 | Accessibilità dei siti degli enti | Comuni, aziende pubbliche | 24 contratti, mediana 8.736 €. Ma 14 su 22 vanno a tre società (Eye-Able 7, OkAccedo 5, AccessiWay 2) | MEPA | NO (4): mercato già preso |
| 7 | Corsi sull'IA nelle scuole (decreto 219/2025) | 2.100 scuole, 99.961.489 € assegnati, fino a 50.000 € a scuola | tariffa ufficiale **122 € l'ora** per il formatore; lezioni anche online dal vivo; il formatore si sceglie con avviso pubblico. **Scadenza delle attività: 31/12/2026** (i presidi hanno chiesto una proroga: risposta non trovata) | avvisi delle scuole | **3ª**, ma questa ondata chiude tra un mese |
| 8 | Corsi sull'IA per enti e società pubbliche | Comuni, ASL, società dell'acqua | 137 contratti «IA» nel mese (quasi tutti corsi). Due persone fisiche: 6.000 € (Padania Acque) e 6.500 € (Brescia Infrastrutture) | MEPA, avvisi | **3ª** |
| 9 | Assistente virtuale per il sito del Comune | Comuni | Aritzo 5.960 €; Nocera Superiore 8.600 € per 3 anni; Valsamoggia 9.500 € | MEPA | NO (4): 3 fornitori già a catalogo, prezzi bassi su più anni, serve assistenza continua |
| 10 | Rassegna stampa in abbonamento | enti, società pubbliche | 8 contratti, mediana 8.734 €; 0 persone fisiche tra i vincitori | MEPA | NO (3,5): servono licenze dei giornali |
| 11 | Servizi fotografici per enti | Comuni, musei | 60 contratti, **51 % a persone fisiche**, mediana 7.440 € | MEPA, avvisi | Nota per te (è il tuo mestiere: lo dice il registro, non io). Lavoro in presenza; il fotografo di norma è artigiano → Camera di Commercio. Non scelta |
| 12 | Freelancer.com | aziende nel mondo | «ai agent» 740 lavori aperti, 36 offerte a lavoro, budget 250 $; «ai automation» 769, 41 offerte, 375 $; «n8n» 9 lavori, 104 offerte; «chatbot» 34, 170 offerte | bando aperto a tutti | NO (2,5): decine di offerte per pochi dollari |
| 13 | Upwork | aziende, soprattutto USA | Upwork (feb. 2026): competenze IA +109 % in un anno; «integrazione IA» +178 %. Costo per candidarsi 0,15 $ a gettone; commissione 0-15 %. Offerte per lavoro: **manca** | candidatura a pagamento | NO adesso (4): candidarsi costa, ed è «rincorsa di clienti» |
| 14 | Fiverr | piccole aziende nel mondo | Fiverr (giu. 2026): ricerche «Claude Code» +938 % in 6 mesi; «n8n» +125 %. Prezzi visti: 15-100 $. Numero di venditori: **manca** (403) | il cliente cerca e ordina | **2ª** |
| 15 | Malt (Italia, Francia, Germania) | aziende europee | Malt 2026: richieste di «AI agent» moltiplicate per 60 dal 2024; 90.000 aziende clienti. Tariffe ICT in Italia 347-540 € al giorno (Assintel, citato). Lavori in Italia: **manca** | l'azienda contatta il freelance | **2ª** |
| 16 | Programmi che pagano a contatto (USA) | assicurazioni, finanza | National Debt Relief 27,50 $; Ethos 55 $; Empower 80 $; Hiscox fino a 25 $; Liberty Mutual 3-10 $ | servono visite o annunci | NO (3,5): senza visite nostre restano gli annunci, e il clic costa come il contatto |
| 17 | Ricerche con clic caro (chi le serve incassa) | — | «cessione del quinto» 40.500 a 7,57 €; «preventivo fotovoltaico» 880 a 12,48 €; de «treppenlift kosten» 8.100 a 16,89 €; us «hire ai developer» 880 a 66,95 $; gb «ai consultant» 1.900 a 36,18 £; gb «ai agency» 12.100 a 22,59 £ | sito nuovo da zero | NO (3,5): mesi di attesa contro siti già forti; già visto in `A-lead-generation.md` |
| 18 | Relazione di accessibilità per vendere al governo USA («VPAT») | aziende di software | us «vpat» 5.400 a 20,55 $; «accessibility audit» 720 a 38,68 $ | ricerca Google | RISERVA (4,5): chi paga c'è, ma serve un sito che arrivi primo e un tecnico che firma |
| 19 | «Persona responsabile» in UE per venditori Amazon extra-UE (regola GPSR) | venditori cinesi, inglesi, americani | prezzi 150-550 € l'anno a venditore, fino a 1.650 €; ricerche 50-320 al mese | ricerca Google | NO (3): rispondi tu per legge dei prodotti altrui; attività d'impresa; poca ricerca |
| 20 | Lavori a ore per addestrare l'IA in italiano | Outlier, Mercor | fino a 20 $ l'ora (Outlier); 16-30 $ (Mercor); tipica 28 $ su 27 annunci | iscrizione | NO (3): sono ore tue vendute, e usare l'IA è vietato |
| 21 | Taglie sul codice aperto (Algora) e gare europee grandi (TED) | progetti software; UE | Algora: 8-158 proposte per taglia in poche ore (aneddoto). TED 2026: 588 avvisi di traduzione in UE, 9 in Italia, tutti sopra soglia | bando | NO (2,5) |

Segnale in più, non contato: **esperto valutatore per la Commissione europea**: 450 € al giorno (manuale ufficiale del portale), iscrizione gratuita. È lavoro tuo e ti scelgono loro. Non è un business: è un biglietto gratis, 20 minuti.

## 3. Le tre scelte, una per una

### 1ª — Fornitore MEPA di servizi fatti dall'IA (voto 6)

**Il fatto.** Gli enti comprano ogni mese migliaia di piccoli servizi senza gara. Per alcuni il lavoro è ormai quasi tutto automatico, ma il prezzo è rimasto quello di quando lo faceva una persona.

| Servizio | Contratti a settembre 2026 | Importo tipico | Chi vince oggi | Quanto fa l'IA |
|---|---|---|---|---|
| Verbali delle sedute consiliari (da audio o video) | 10 | 3.000-15.840 € | piccole srl e singoli | 90-95 % (resta la rilettura) |
| Traduzione di testi (guide di mostre, siti, documenti) | 29-59 | 5.650-11.200 € | agenzie e singoli (28 %) | 85-90 % |
| Contenuti, testi, social | 194 | 13.500 € | agenzie; singoli 25 % | 70 % |
| Amministrazione Trasparente per piccoli Comuni | 11 | 1.600-6.000 € | società di software | 60 % (serve l'accesso al loro sito) |

Totale delle quattro righe: circa **245-275 contratti al mese**, cioè circa 3.000 l'anno (ipotesi × 12).

**Come arriva il cliente senza email a freddo.** Tre porte, tutte in entrata:
1. **Catalogo MEPA**: l'ente cerca per categoria e chiede il preventivo a chi è abilitato.
2. **Richieste di offerta aperte** sul MEPA: le vede chi è abilitato nella categoria.
3. **Avvisi di «manifestazione di interesse»** sui siti degli enti: chiunque può rispondere.

Quanto sono larghe queste porte: nel mese, solo **1.077 contratti su 39.546 (2,7 %)** hanno nel titolo parole come «manifestazione di interesse», «confronto di preventivi», «richiesta di offerta». È un minimo (molti titoli non lo dicono), ma è il numero prudente. Il resto va a fornitori che l'ente conosce già.

**Conti.**
- Contratti nelle 4 categorie: 3.000 l'anno × 2,7 % aperti = **80 occasioni l'anno**.
- Ne proviamo 40 (quelle che si fanno a distanza). Vittorie: **5 % = 2 contratti**. Prezzo nostro basso per entrare: 3.000 € l'uno.
- **Centrale: 2 × 3.000 = 6.000 €.** Prudente: 0 vittorie = **0 €**. Ottimista: 5 contratti × 5.000 = **25.000 €**.
- Il 5 % di vittorie è un'**ipotesi**: nessuno l'ha misurato per un nuovo arrivato.

**Ore.** Agenti: 80 (lista dei contratti in scadenza, offerte, lavoro). Tue: 12 l'anno (abilitazione 2 ore; firma di ogni offerta 10 minuti).

**Fisco e carte (da confermare al CAF).**
- Traduzione di testi e redazione di contenuti sono lavoro autonomo: Gestione Separata, niente Camera di Commercio. Serve aggiungere un codice ATECO (traduzione 74.30; il 58.19 non copre). L'aggiunta è gratuita.
- **Attenzione: la trascrizione è «servizio di supporto agli uffici» (famiglia 82).** Può essere letta come impresa → Camera di Commercio e INPS commercianti (circa 3.050 € l'anno fissi, vedi `FISCO-PASS-ESAMEB1.md`). Si può proporre come «redazione del resoconto» (lavoro di scrittura), ma è un punto dubbio: va nell'interpello.
- **Non ho trovato il capitolato MEPA** che dice se un professionista senza Camera di Commercio può abilitarsi nelle categorie di servizi. Le guide lette dicono «anche i liberi professionisti», una dice «iscritta al Registro Imprese». È il primo controllo della prova.
- Verso gli enti: fattura elettronica alla PA, regolarità dei contributi, conto corrente dichiarato, **firma digitale** (spesa: 30-70 € l'anno, da te approvata).

**Regola che blocca e quanto vale toglierla.** «Niente contatti a freddo». Se si potesse scrivere via PEC a 500 Comuni che hanno il verbale in scadenza (li dà il registro ANAC), con l'1 % di risposta: 5 contratti × 4.000 € = **+20.000 € l'anno (ipotesi)**. Una PEC commerciale a un ente non è una email a un privato, ma se è lecita non l'ho verificato: non si fa senza il tuo sì e senza controllo.

**Perché non 7.** Nove contratti su dieci vanno a chi l'ente conosce. Il prudente è zero. L'ingresso al MEPA senza Camera di Commercio non è confermato.

### 2ª — Vetrine dove il cliente viene da solo: Malt e Fiverr (voto 5,5)

**Il fatto.** Le aziende cercano chi costruisce agenti IA e automazioni. Fiverr: ricerche «Claude Code» +938 % tra maggio-ottobre 2025 e novembre 2025-aprile 2026; «n8n» +125 %; «vibe coding» +61 %. Malt: richieste «AI agent» × 60 dal 2024. Upwork: competenze IA +109 %. Su Google: us «ai automation agency» 1.900 al mese a 20,29 $; gb «ai agency» 12.100 a 22,59 £; de «ki beratung» 1.900 a 10,84 €; it «consulente intelligenza artificiale» 210 a 4,10 €.

**Perché queste due e non le altre.** Su Malt e Fiverr **è il cliente che scrive a te** (niente candidature, niente email). Su Freelancer.com e Upwork sei tu che rincorri: Freelancer.com misurato oggi, 36-170 offerte per lavoro.

**Che cosa manca.** Quanti venditori ci sono già. Fiverr dà 403. I pochi annunci visti partono da 15-100 $: segno che l'offerta è già tanta. Le percentuali di Fiverr partono da numeri piccoli.

**Conti (ipotesi, non misura).**
- Centrale: 10 ordini l'anno × 375 € × 80 % (Fiverr trattiene il 20 %) = **3.000 €**.
- Prudente: un profilo nuovo senza recensioni non riceve ordini = **0 €**.
- Ottimista: 2 clienti Malt da 10 giornate a 400 € = 8.000 € + 20 ordini Fiverr = **15.000 €**.

**Ore.** Agenti 40 (profili, 3 offerte a prezzo fisso, esempi dimostrativi). Tue: 15 per aprire i conti, più le risposte ai clienti (parlano con te).

**Fisco (da confermare al CAF).** È consulenza informatica: lavoro autonomo, Gestione Separata, codice ATECO da aggiungere (famiglia 62). Tre obblighi nuovi: sulle commissioni di piattaforme estere il forfettario **versa l'IVA al 22 %** con integrazione della fattura; per clienti aziende UE servono iscrizione VIES e modello Intrastat; ogni ordine vuole la sua fattura.

**Regola toccata.** «Niente rincorsa di piccoli clienti»: qui il cliente arriva da solo, ma sono comunque piccoli clienti da seguire. Decidi tu se va bene.

### 3ª — Corsi sull'IA per scuole ed enti, dagli avvisi pubblici (voto 5,5)

**Il fatto.** Il Ministero ha dato **99.961.489 € a 2.100 scuole** per formare il personale sull'IA. Tariffa ufficiale: **122 € l'ora** al formatore, anche online dal vivo. Il formatore va scelto con procedura pubblica. Fuori dalla scuola: a settembre 137 contratti piccoli con «intelligenza artificiale» nel titolo, quasi tutti corsi; due vinti da singoli a 6.000 e 6.500 €.

**Il limite grosso.** Le attività delle scuole chiudono il **31/12/2026**. È stata chiesta una proroga; la risposta non l'ho trovata. Senza proroga, dalle scuole non si prende più niente. Restano enti e società pubbliche, dove l'obbligo di «competenza IA» (AI Act, art. 4) vale anche per loro.

**Conti.** Centrale: 2 incarichi × 20 ore × 100 € = **4.000 €**. Prudente: nessun incarico (non hai titoli da formatore sulla carta) = **0 €**. Ottimista: 5 incarichi × 20 ore × 122 € = **12.200 €**.

**Ore.** Agenti 30 (ricerca degli avvisi, domande, materiali del corso). **Tue 40-60: le lezioni le tieni tu.** Non è lavoro degli agenti: lo scrivo chiaro.

**Fisco.** Formazione = codice 85.59, lavoro autonomo, coefficiente 78 % (da confermare). Niente Camera di Commercio.

## 4. Scartate, in una riga

- **Freelancer.com**: 36-170 offerte per lavoro, budget 250-750 $. Chiuso.
- **Upwork**: ogni candidatura costa; offerte per lavoro non lette. Non adesso.
- **Contatti pagati (USA)**: 27,50-80 $ a contatto, ma senza visite servono annunci in perdita.
- **Clic cari**: sito nuovo contro siti forti, mesi di attesa, 0 € certi.
- **Accessibilità per enti**: tre società hanno 14 contratti su 22.
- **Assistenti virtuali per Comuni**: 6.000-9.500 € per tre anni, tre fornitori a catalogo.
- **Rassegna stampa**: servono le licenze dei giornali.
- **Persona responsabile GPSR**: rispondi per legge di prodotti altrui.
- **Addestrare l'IA a ore**: 16-30 $ l'ora di lavoro tuo.
- **Taglie sul codice e gare europee**: affollate o troppo grandi.

## 5. Che cosa ho imparato (per non rifarlo)

1. **Il registro ANAC è il miglior misuratore di «chi paga per un servizio» visto finora**: gratis, mensile, con il nome di chi vince. Si rilegge in 3 minuti con uno script.
2. **I mercati aperti a tutti (Freelancer.com) sono chiusi come i negozi di software**: stessa causa, tutti hanno l'IA.
3. **Dove serve una carta d'ingresso (abilitazione MEPA, firma digitale, fattura alla PA) la folla non c'è.** Una persona su cinque tra i vincitori è un singolo.
4. **Il freno vero è la conoscenza diretta**: il 97 % dei contratti piccoli non mostra una porta aperta nel titolo.

## 6. Fonti

- ANAC, dati aperti: `dati.anticorruzione.it/opendata/download/dataset/cig/filesystem/20261001-cig_csv.zip` e `…/aggiudicatari/filesystem/20261001-aggiudicatari_csv.zip` (letti il 28/11/2026)
- MIM, avviso prot. 73226 del 27/3/2026 (copia su scuolacalo.edu.it); decreto di assegnazione n. 34 del 19/5/2026 (da agendadigitale.eu e orizzontescuola.it, estratti)
- orizzonteinsegnanti.it: l'ANP chiede la proroga della scadenza del 31/12/2026 (estratto)
- upwork.com/research/in-demand-skills-2026; investors.upwork.com (comunicato)
- fiverr.com/cp/business-trends-index (comunicato di giugno 2026, da aimagazine.com e finviz.com)
- malt.com/resources/trends/malt-tech-trends/ai; lemondeinformatique.fr
- freelancer.com/api/projects/0.1/projects/active (16 ricerche, 28/11/2026)
- api.ted.europa.eu/v3/notices/search (4 conteggi)
- referralrock.com, phonexa.com, uppromote.com (tariffe a contatto, estratti)
- outlier.ai/languages/it-it; mercor.com; aitrainer.work
- webgate.ec.europa.eu, manuale del portale Funding & Tenders (450 € al giorno)
- euverify.com, easecert.com, forum Seller Central (prezzi GPSR)
- quifinanza.it, lentepubblica.it, pmi.it (requisiti MEPA: fonti in disaccordo)
- api.seodata.dev (70 ricerche)
