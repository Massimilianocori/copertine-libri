# Ricerca segugio di lunedì 7/12/2026 sera: chi paga una persona singola per un risultato, senza che venda niente

Approccio di stasera, **nuovo**: non negozi, non clienti, non siti. Ho cercato **chi paga denaro a una persona singola per un risultato**: sovvenzioni, premi e taglie. In questi casi Massimiliano non vende niente a nessuno: niente Camera di Commercio, niente carrello, niente visite da Google. Quattro famiglie:

1. fondi per il software libero pagati anche a persone singole (NLnet, FLOSS/fund, Sovereign Tech Agency, taglie sul codice);
2. premi per chi trova difetti: gare di revisione del codice delle criptovalute, taglie sulla sicurezza dell'IA, gare per «attaccare» gli assistenti di IA;
3. premi di innovazione aperta: un'azienda pubblica un problema e paga la soluzione migliore (InnoCentive/Wazoku, HeroX, premi federali americani);
4. **fondi europei «a cascata»**: progetti UE che girano somme fisse (lump sum) da 10.000 a 120.000 € a piccole imprese, scelte con bandi aperti.

Perché non gli spunti proposti: i mercati di dati e API (Datarade, RapidAPI, AWS, Snowflake) e i negozi di modelli (Canva, Figma, Notion, Envato, Framer) sono già stati misurati e chiusi il 26/11 (`ricerca-2026-11-26-opportunita-nuove.md`, sezione 1) e l'8/11 e l'11/11. NLnet era stato visto solo di sfuggita il 2/12 («regola sull'IA non letta») e Algora con un aneddoto il 28/11: stasera li ho misurati per bene, dentro la famiglia 1.

---

## 0. In breve

- **Niente regge del tutto.** 18 segnali esaminati. Uno solo supera 3.000 € l'anno nel caso centrale, ma ha voto 6: **nessuna scheda scritta** (regola: servono ≥ 3.000 € centrali **e** voto ≥ 7).
- **Le 3 più vicine:**

| # | Opportunità | Prudente / centrale / ottimista (€/anno) | Voto | Perché non passa |
|---|---|---|---|---|
| 1 | **Fondi europei a cascata per piccole imprese** (software e dati aperti, 30.000-60.000 € a progetto) | 1.260 / **8.100** / 35.700 | **6** | È una lotteria: col caso centrale c'è il 78 % di probabilità di incassare zero nel primo anno. Mancano 3 numeri: se un forfettario senza Camera di Commercio è ammesso, quanti bandi all'anno vanno bene per noi, quante vittorie vanno a ditte di una persona |
| 2 | **Premi di innovazione aperta** (HeroX, Wazoku) | 0 / **1.440** / 12.000 | 4 | Premio medio alto (circa 20.000 $), ma migliaia di concorrenti; i premi federali americani sono solo per cittadini USA |
| 3 | **Gare di revisione del codice delle criptovalute** (Code4rena, Immunefi) | 0 / **600** / 8.000 | 3 | Servono esperti veri; gli strumenti automatici delle aziende di sicurezza sono già in gara; Immunefi caccia chi manda rapporti scritti dall'IA |

- **La cosa nuova di stasera, misurata:** chi paga persone singole per un risultato **ha chiuso le porte al lavoro fatto con l'IA nel 2026**. NLnet (5.000-50.000 € a progetto, 7 milioni da distribuire) dal 20/10/2026 **vieta di usare l'IA per produrre qualsiasi cosa**: codice, disegni, documentazione, e anche la domanda. ESLint ha chiuso il suo programma di contributi pagati perché le richieste fatte con l'IA erano la maggioranza. Gray Swan (gare per attaccare l'IA, 300.000 $) chiede che ogni agente sia guidato da una persona. Su Immunefi le segnalazioni sono cresciute del 136 %, quelle valide solo del doppio. Il nostro vantaggio, «gli agenti lavorano veloce», qui diventa un divieto.
- **La regola tolta stasera: l'iscrizione alla Camera di Commercio** (circa 3.053 € l'anno). Dato nuovo: per l'UE è «impresa» anche chi lavora da solo (raccomandazione 2003/361, considerando 3). Quindi la Camera di Commercio **non serve per forza** per i fondi a cascata: aprirebbe solo i bandi che chiedono una ditta iscritta. Valore stimato: **circa +2.000 € l'anno netti** nel caso centrale (punto 4). Da sola non basta. **Nessuna idea nuova passa da sotto a sopra 3.000 € togliendo una regola stasera.**
- **Prova da avviare entro 48 ore** (0 €, 0 minuti di Massimiliano): leggere 15 bandi a cascata aperti e i risultati di quelli chiusi, per misurare i 3 numeri che mancano. Se passano la soglia, la 1ª sale a voto 7 e si scrive la scheda. Dettagli al punto 5.

---

## 1. Come ho preso i dati

- **Ricerca web del 7/12/2026:** 15 ricerche, fonti in fondo.
- **Pagine lette con un client semplice** (User-Agent `Python-urllib/3 (client semplice, nessun browser)`): NLnet (pagina dei fondi e regola sull'IA versione 2.0), NGI (elenco dei bandi aperti), Code4rena (elenco delle gare chiuse), HeroX (pagina iniziale con le gare in vetrina), Challenge.gov, EUR-Lex (definizione di piccola impresa), CEIN (elenchi dei bandi a cascata di agosto e novembre 2026), EUACC (scheda del bando SECURE), Brussels Times (bando MaJoR).
- **Pagine che rispondono 403 e che NON ho aggirato:** InnoCentive (elenco gare, domande frequenti, pagamenti), Cantina, Immunefi, sito del bando NOSTRADAMUS, classifica Sherlock (seconda pagina). Per questi uso solo gli estratti della ricerca web, e lo scrivo accanto al numero.
- **Pagine che si leggono ma senza numeri** (i numeri arrivano dopo, con codice che non eseguo): classifica di Code4rena, classifica di Sherlock, statistiche in fondo alla pagina di HeroX.
- **Strumento dei volumi di Google:** non usato. Stasera nessuna idea dipende dalle ricerche su Google.
- **Dati nostri:** solo il costo della Camera di Commercio (3.053 € l'anno, `FISCO-PASS-ESAMEB1.md`) e le regole fisse.

---

## 2. I 18 segnali

| # | Segnale dal mondo (fonte e data) | Dato misurato | Chi lo serve oggi | € l'anno prud. / centr. | Voto | Esito |
|---|---|---|---|---|---|---|
| 1 | **NLnet, fondo «Restack»** (pagina dei fondi, letta il 7/12) | Sovvenzioni da 5.000 a 50.000 €; 7 milioni da distribuire fino al 2030; scadenze il 3 di ogni mese dispari (prossima 3/1/2027); aperto anche a persone singole | Programmatori di software libero di tutta Europa; il 2/12 avevamo letto 1.215 progetti finanziati su circa 8.500 domande (14 %) | 0 / 0 | 1,5 | **NO.** Regola sull'IA versione 2.0 del 20/10/2026: *«It is not allowed to use generative AI for producing artefacts of any kind, including code, design, and documentation»*. Vietata anche per scrivere la domanda. Pena: niente pagamento o fine del contributo |
| 2 | **NLnet, programma CodeSupply** (stessa pagina) | Bando aperto, scadenza 3/2/2027 | come 1 | 0 / 0 | 1,5 | NO, stessa regola |
| 3 | **FLOSS/fund** (fondo di un'azienda indiana) | 1 milione $ l'anno; nel 2025 28 contributi (media circa 36.000 $; dato da fonti secondarie) | Chi mantiene progetti già molto usati | 0 / 0 | 2 | NO: premia progetti che esistono e sono usati da molti. Noi non ne abbiamo |
| 4 | **Sovereign Tech Agency** (Germania) | Borse per al massimo 12 persone nel 2026, domande chiuse il 6/4/2026; programma «standard» fino a 5.200 € al mese | Chi mantiene software critico da anni | 0 / 0 | 1,5 | NO: serve una storia di anni su un progetto importante |
| 5 | **Compensi e taglie per contributi al codice** (ESLint, tldraw, Ghostty; notizie di febbraio-marzo 2026) | ESLint ha chiuso il programma di contributori pagati: le richieste fatte con l'IA erano la maggioranza. tldraw chiude in automatico le richieste esterne. Ghostty accetta contributi fatti con l'IA solo da chi già lavora al progetto | Gli sviluppatori già di casa nei progetti | 0 / 0 | 1,5 | NO: la porta si chiude proprio per chi arriva con gli agenti. Vale anche per le taglie Algora (28/11) |
| 6 | **Code4rena, gare di revisione del codice** (elenco delle gare, letto il 7/12) | 13 gare chiuse da gennaio a maggio 2026, montepremi totale 655.000 $; nessuna gara chiusa dopo maggio nell'elenco | Esperti di sicurezza; uno strumento automatico di un'azienda (Zellic) è già in gara, con risultati esclusi dai premi (fonte secondaria) | 0 / 600 | 3 | Vedi 3.3 |
| 7 | **Immunefi, taglie sulle criptovalute** (riassunti di fonti secondarie; il sito risponde 403) | 1° trimestre 2026: 7,87 milioni $ su 1.104 segnalazioni pagate (circa 7.100 $ l'una); luglio 2026: 2,32 milioni $; gennaio-settembre 2026: segnalazioni +136 %, quelle valide solo ×2 | Esperti; dal 2023 Immunefi espelle chi manda rapporti scritti con un chatbot | dentro il 6 | 3 | dentro la 3.3 |
| 8 | **Cantina** (fonte secondaria; sito 403) | 56,8 milioni $ pagati, 25.019 ricercatori: circa 2.270 $ a testa dall'inizio | come 7 | dentro il 6 | 3 | dentro la 3.3 |
| 9 | **Gray Swan Arena 2.0, gare per «attaccare» gli assistenti di IA** (Fortune, 20/10/2026) | Montepremi 300.000 $. Dall'inizio: più di 15.000 partecipanti, più di 1 milione $ pagati, cioè circa 67 $ a testa. Gara del 2025 con l'istituto inglese: 1,8 milioni di tentativi, 171.800 $ pagati | Persone che provano a mano, ore e ore | 0 / 200 | 2,5 | NO: ogni agente deve essere guidato da una persona; sarebbero ore di Massimiliano |
| 10 | **0DIN, taglie di Mozilla sulla sicurezza dell'IA** (pagina delle regole, aggiornata il 2/10/2026, letta tramite ricerca) | Premi da 500 $ a 15.000 $ per gravità; totali pagati: manca | Ricercatori di sicurezza | 0 / 200 | 2 | NO: abilità da specialista, nessun dato sui pagamenti |
| 11 | **InnoCentive / Wazoku** (estratti della ricerca; sito 403) | Più di 60 milioni $ pagati a «migliaia» di persone; 2.500 gare risolte; 700.000 iscritti; premio medio circa 20.000 $ | Ingegneri, scienziati, studenti di tutto il mondo | 0 / 1.440 | 4 | Vedi 3.2 |
| 12 | **HeroX** (pagina iniziale, letta il 7/12) | Gare aperte in vetrina: rene e IA della NASA 100.000 $ (255 iscritti), idee su spettroscopia con l'IA 50.000 $ (464 iscritti, 7 giorni rimasti), origine della vita 10 milioni $ (3.300 iscritti) | come 11 | dentro l'11 | 4 | Vedi 3.2 |
| 13 | **Challenge.gov chiuso** (pagina ufficiale, letta il 7/12) | Il portale dei premi del governo americano è chiuso dal 30/3/2026; le gare restano sui siti delle agenzie | Cittadini e residenti americani | 0 / 0 | 1 | NO: i premi federali sono di norma solo per cittadini o residenti USA (regola non riletta stasera) |
| 14 | **Fondi europei a cascata per piccole imprese** (CEIN, elenchi di agosto e novembre 2026; Women TechEU, maggio 2026; Brussels Times, 5/6/2026) | Agosto: 6 bandi da 40.000 a 120.000 €; novembre: 4 bandi. Un gestore: 36 bandi, 25,2 milioni €, 373 progetti (media 67.600 €). Bando MaJoR: più di 200 domande per 10-20 vincitori (5-10 %) | Piccole imprese e startup di tutta Europa, molte alla prima esperienza | 1.260 / **8.100** | **6** | Vedi 3.1 |
| 15 | **Studio del Centro comune di ricerca UE** (18/3/2026) | Circa il 40 % dei riassunti delle domande Horizon a fine 2024 è stato ritoccato con l'IA. Le domande scritte in gran parte con l'IA prendono **punteggi e probabilità di finanziamento più bassi** | — | — | — | Fattore di rischio per la 3.1: la domanda deve essere davvero di Massimiliano |
| 16 | **Definizione UE di piccola impresa** (raccomandazione 2003/361, EUR-Lex) | *«si deve considerare impresa qualsiasi entità, a prescindere dalla forma giuridica rivestita, che svolga un'attività economica, incluse in particolare le entità che svolgono un'attività artigianale o altre attività a titolo individuale»* | — | — | — | Apre la 3.1 anche a un forfettario, in principio. Ogni bando però può chiedere di più |
| 17 | **Bando SECURE** (scheda EUACC, letta il 7/12) | 11,5 milioni €; fino a 30.000 € a progetto, ma copre solo il **50 % dei costi**; chiude l'11/12/2026 | Piccole imprese che si adeguano alla legge UE sulla sicurezza dei prodotti digitali | — | — | Esempio di bando che non conviene: paga metà del lavoro |
| 18 | **Bando RISTANC** (CEIN, novembre 2026) | 7.500-12.000 € a progetto, 5-8 progetti; ammesse anche **persone singole** residenti nell'UE | Progetti sul mare sloveno | 0 / 0 | 1,5 | NO per il tema, ma prova che alcuni bandi a cascata accettano persone fisiche |

---

## 3. Le tre più vicine, coi conti

### 3.1 Fondi europei a cascata per piccole imprese (voto 6)

**Che cos'è.** Molti progetti pagati dall'UE (Horizon Europe, Europa digitale, Fondo europeo per la difesa, cluster industriali) devono girare una parte dei soldi a piccole imprese esterne, con bandi aperti. La piccola impresa riceve una **somma fissa** (lump sum), pagata a tappe quando consegna il lavoro: un'app, un prototipo, una prova su dati. Non vende niente a nessuno.

**Domanda misurata (chi paga e quanto).**
- Elenco CEIN di agosto 2026: 6 bandi, da 40.000 a 120.000 €. Novembre 2026: 4 bandi. Sono solo quelli scelti da un ente spagnolo per le sue startup: il totale europeo è più grande (manca il numero).
- Un gestore di questi bandi (Women TechEU, maggio 2026): **36 bandi, 25,2 milioni €, 373 progetti**, cioè circa 10 vincitori a bando e 67.600 € di media.
- Esempio adatto a chi fa software: NOSTRADAMUS (novembre 2026), **fino a 50.000 €** a piccole imprese singole per app aperte di aiuto alle decisioni in agricoltura, costruite su dati satellitari e dati aperti già pronti. Scadenza 2/12/2026 (passata). Il sito del bando risponde 403: uso solo l'estratto CEIN.

**Chi lo serve oggi e quanto è forte.** Startup e piccole imprese, spesso con squadre di 3-10 persone e una storia nel settore. Bando MaJoR (difesa): **più di 200 domande per 10-20 vincitori a turno, cioè 5-10 %**; la maggior parte era alla prima esperienza con questi fondi. Lo studio UE del 18/3/2026 dice che chi scrive la domanda quasi tutta con l'IA prende punteggi più bassi.

**Che cosa ci manca (scritto chiaro).**
1. Quanti bandi all'anno vanno bene per una persona sola in forfettario che fa software (senza co-finanziamento alto, senza obbligo di ditta iscritta): **manca**. Ipotesi: 4 / 8 / 12.
2. Probabilità di vincere per una ditta di una persona, senza storia nel settore: **manca**. La media è 5-10 %; noi partiamo sotto la media. Ipotesi: 1,5 % / 3 % / 7 %.
3. Quanto resta in tasca: alcuni bandi pagano solo il 50 % dei costi (SECURE), altri chiedono il 20-40 % di soldi propri (RENEW-BOOSTER). Ipotesi: 60 % / 75 % / 85 % della somma.

**Conti.**
- Prudente: 4 domande × 1,5 % × 35.000 € × 60 % = **1.260 €**
- Centrale: 8 domande × 3 % × 45.000 € × 75 % = **8.100 €**
- Ottimista: 12 domande × 7 % × 50.000 € × 85 % = **35.700 €**
- **Attenzione: è una lotteria.** Col caso centrale la probabilità di non vincere niente in un anno è 0,97^8 = **78 %**. Il valore atteso è alto, ma il risultato più probabile del primo anno è zero. È lo stesso difetto dei concorsi per sviluppatori del 2/12 (79 % di zero).

**Ore.**
- Agenti: circa 35 ore a domanda (lettura del bando, piano, bilancio, parti tecniche) e circa 200 ore per un progetto vinto (il software vero). Nel caso centrale: 8 × 35 + 0,24 × 200 ≈ **330 ore l'anno**.
- Massimiliano: circa 10 ore a domanda (la domanda deve essere sua, vedi lo studio UE; firma; a volte un colloquio in video in inglese) e 80-120 ore per un progetto vinto (riunioni con i tutor, relazioni, prova finale). Nel caso centrale: 8 × 10 + 0,24 × 100 ≈ **105 ore l'anno**, cioè circa 77 € l'ora sue.

**Fisco e regole.**
- Per l'UE il lavoratore autonomo è un'impresa (segnale 16). Molti bandi però chiedono documenti «da società» (per esempio l'«Allegato A» di SECURE): quanti, **manca**.
- Forfettario: il contributo per un progetto di sviluppo software fatto da lui è più vicino al lavoro autonomo (codice 62, coefficiente 67 %) che alla vendita di un prodotto. **Da verificare con il CAF**: se le somme fisse UE entrano nel reddito forfettario come compensi (non l'ho letto in nessun testo ufficiale stasera) e se il lavoro fatto quasi tutto dagli agenti fa pendere l'attività verso «organizzazione», cioè impresa.
- Rischio di correttezza: nel bilancio della domanda le ore dichiarate devono essere vere. Non si può scrivere «200 ore di Massimiliano» se le fanno gli agenti. Il bilancio va scritto con costi veri (servizi di calcolo, ore vere).
- Non tocca nessuna regola fissa: niente vendita, niente clienti da cercare, niente Google. Tocca la regola sul tempo di Massimiliano.

**Esito: RISERVA, voto 6.** Supera i 3.000 € centrali, ma tre numeri su tre sono ipotesi mie e il primo anno ha il 78 % di probabilità di dare zero. Si sale a 7 solo con la prova del punto 5.

### 3.2 Premi di innovazione aperta (voto 4)

**Che cos'è.** Un'azienda o un ente pubblica un problema («come proteggere le reti elettriche dalle tempeste?») e paga la soluzione migliore, spesso solo scritta (gare «di idee»), a volte con un prototipo. Di solito chi vince cede i diritti sull'idea.

**Domanda misurata.** InnoCentive/Wazoku: più di 60 milioni $ pagati dall'inizio, 2.500 gare risolte, 700.000 iscritti, premio medio circa 20.000 $ (estratti della ricerca; il sito risponde 403). HeroX, letto oggi: 100.000 $ con 255 iscritti, 50.000 $ con 464 iscritti, 10 milioni $ con 3.300 iscritti.

**Concorrenza.** Sessanta milioni divisi per 700.000 iscritti fanno circa 86 $ a testa dall'inizio. Molti premi grandi (Stati Uniti, difesa americana) sono solo per cittadini o residenti USA. Challenge.gov ha chiuso il 30/3/2026: le gare federali sono più difficili da trovare, ma restano chiuse a noi.

**Conti.**
- Prudente: 0 €.
- Centrale: 12 gare all'anno × 1,5 % di premio × 8.000 € (quota media, perché molti premi sono divisi tra più vincitori) = **1.440 €**.
- Ottimista: 12 × 5 % × 20.000 € = **12.000 €**.

**Ore.** Agenti 15 ore a gara (180 l'anno); Massimiliano 2 ore a gara (rilettura, invio a suo nome, firma della cessione dei diritti): 24 l'anno.

**Fisco.** Premio a una persona con partita IVA: compenso dell'attività o «reddito diverso», da chiedere al CAF. Nessuna Camera di Commercio.

**Esito: NO per ora (4).** Sotto soglia. Le regole sull'IA di queste piattaforme non le ho lette (InnoCentive 403).

### 3.3 Gare di revisione del codice delle criptovalute (voto 3)

**Che cos'è.** Un progetto di criptovalute pubblica il suo codice e paga chi trova errori gravi prima che lo facciano i ladri. Gare a tempo (Code4rena, Sherlock, Cantina) o taglie sempre aperte (Immunefi).

**Domanda misurata.** Code4rena: 13 gare chiuse da gennaio a maggio 2026, 655.000 $ di montepremi (letto oggi). Immunefi, primo trimestre 2026: 7,87 milioni $ su 1.104 segnalazioni pagate (fonte secondaria, un'altra tabella della stessa serie dà 7,3 milioni su 1.268). Cantina: 56,8 milioni $ a 25.019 ricercatori (fonte secondaria).

**Concorrenza.** Molto forte e in crescita: segnalazioni +136 % in un anno ma valide solo il doppio; uno strumento automatico di un'azienda di sicurezza è già in gara su Code4rena con i risultati esclusi dai premi; Immunefi espelle chi manda rapporti scritti con un chatbot. Uno studio di marzo 2026 (BlockSec) dice che sostituire gli esperti umani «non è vicino».

**Conti.**
- Prudente: 0 €.
- Centrale: 10 gare × 1 segnalazione media pagata ogni 10 gare × 6.000 $ ≈ **600 €** (circa 550 $ arrotondati in euro con margine).
- Ottimista: 10 gare con 1 segnalazione grave all'anno da 8.000-10.000 $ ≈ **8.000 €**.

**Ore.** Agenti circa 40 ore a gara (400 l'anno); Massimiliano 3 ore a gara (verifica dell'identità una volta, invio).

**Esito: NO (3).** Serve un esperto vero che controlli ogni segnalazione; il rischio di essere espulsi è alto.

---

## 4. Regola tolta stasera: l'iscrizione alla Camera di Commercio

Le misure del 2-5/12 su questa regola davano «0 o negativo», perché nessun negozio la ripagava. Stasera il dato cambia, perché c'è un mercato nuovo (i fondi a cascata) che chiede «una piccola impresa».

**Dato nuovo.** Per l'UE è impresa anche chi lavora da solo (raccomandazione 2003/361). Quindi **la Camera di Commercio non serve per entrare nella famiglia**: serve solo per i bandi che chiedono una ditta iscritta o documenti da società. Quanti sono: **manca**. Ipotesi mia: 40 % dei bandi adatti.

**Conto (caso centrale).**
- Senza Camera di Commercio: 8 domande all'anno (sezione 3.1) → 8.100 €.
- Con Camera di Commercio: 8 ÷ 60 % ≈ 13 domande all'anno → 13 × 3 % × 45.000 € × 75 % = 13.160 €.
- Differenza: 13.160 − 8.100 = 5.060 € lordi in più, meno 3.053 € l'anno di costo fisso = **circa +2.000 € l'anno netti**.
- Prudente: (4 ÷ 60 % − 4) ≈ 3 domande in più × 1,5 % × 35.000 € × 60 % = 945 € − 3.053 € = **−2.100 €** (ci si perde).
- Ottimista: 8 domande in più × 7 % × 50.000 € × 85 % = 23.800 € − 3.053 € = **+20.700 €**.

**Quale idea diventa ≥ 3.000 € togliendo la regola:** nessuna nuova. La 3.1 è già sopra 3.000 € centrali **senza** Camera di Commercio; l'iscrizione aggiunge circa 2.000 € centrali e porta il rischio di perdere 2.100 € nel caso prudente. **Non conviene finché la prova del punto 5 non dice quanti bandi chiedono davvero la ditta iscritta.** Se la prova trova che sono più del 60 %, la Camera di Commercio diventa la porta d'ingresso della 3.1 e il conto va rifatto con quel numero.

Due «autorizzazioni» più piccole, da verificare nella stessa prova: il codice PIC (registrazione gratuita sul portale UE, a nome di Massimiliano) e la firma digitale (costo annuo: **manca**, non l'ho letto stasera). Servono probabilmente per firmare l'accordo con chi gira i soldi.

---

## 5. Le 3 migliori: prova entro 48 ore, soglia, stop

| # | Prova (entro il 9/12/2026) | Soglia di successo | Regola di stop |
|---|---|---|---|
| 1 | **Fondi a cascata.** Un agente legge 15 bandi aperti oggi (database EUACC, elenchi CEIN, portale UE Funding & Tenders) e 5 pagine di risultati di bandi chiusi. Per ognuno scrive: se ammette un lavoratore autonomo senza Camera di Commercio; quota di soldi propri richiesta; regole sull'IA; domande ricevute e vincitori; quanti vincitori sono ditte di 1-2 persone. 0 €, 0 minuti di Massimiliano | Almeno 6 bandi all'anno adatti a un forfettario che fa software, con co-finanziamento ≤ 20 %; percentuale di vittoria pubblicata ≥ 8 %; almeno 1 vincitore su 20 è una ditta di 1-2 persone. Allora voto 7 → scheda `schede/2026-12-..-fondi-cascata.md` e prima domanda sul bando con la scadenza più vicina | Meno di 3 bandi adatti all'anno, oppure vittorie sotto il 4 %, oppure nessuna ditta di una persona tra i vincitori: famiglia chiusa in ESPLORATE |
| 2 | **Premi di innovazione aperta.** Un agente legge 20 gare **chiuse** su HeroX (il sito si legge) e conta: iscritti, proposte, premi pagati, se l'Italia è ammessa, regole sull'IA. 0 € | In media 1 premio ogni 40 proposte, nelle gare «di idee» aperte agli italiani con almeno 10.000 $ | Meno di 1 premio ogni 100 proposte, o meno di 5 gare all'anno aperte agli italiani: chiusa |
| 3 | **Gare di revisione del codice.** Nessuna prova nuova: chiederebbe ore di un esperto vero e c'è il rischio di essere espulsi. Si guarda solo se tra 30 giorni Code4rena ha gare nuove dopo maggio 2026 (lettura dell'elenco, 5 minuti di agente, 6/1/2027) | — | Già sotto soglia: non si costruisce niente |

**Che cosa serve da Massimiliano per le prove:** niente. Se la prova 1 passa, servirà più avanti: la registrazione del codice PIC e dell'accesso UE a suo nome (suoi account), circa 10 ore a domanda e il sì a scrivere lui le parti principali della domanda.

---

## 6. Che cosa ho imparato (per non rifarlo)

1. **Chi paga persone singole per un risultato si chiude all'IA nel 2026.** NLnet vieta l'IA per produrre qualunque cosa (20/10/2026), ESLint chiude i contributi pagati, tldraw e Ghostty chiudono le porte, Gray Swan chiede una persona alla guida, Immunefi espelle chi usa un chatbot, Apple e curl hanno messo limiti alle segnalazioni. È il quinto mercato dove l'arrivo in massa di chi usa l'IA cambia le regole (dopo Apify, Udemy, JetBrains, Etsy). Qui però la risposta non è la folla: è il **divieto**. **Non misurare altri fondi per il software libero, altre taglie, altre gare di attacco all'IA.**
2. **Dove il denaro non dipende dalla velocità** (fondi UE a cascata) la porta è ancora aperta, ma il premio è una lotteria (5-10 % di vittorie) e chiede una persona vera che firmi, parli e segua il progetto per mesi. Lo studio UE del 18/3/2026 dice che le domande scritte quasi tutte con l'IA perdono punti.
3. **La Camera di Commercio, per i fondi UE, conta meno di quanto pensavamo:** l'UE considera impresa anche il lavoratore autonomo. Il blocco vero non è l'iscrizione: è il tempo di Massimiliano e la mancanza di una storia nel settore.
4. **Approcci ancora non usati, per le prossime ricerche** (non valutati stasera): bandi UE e nazionali per «prove su dati pubblici» dove il risultato è un insieme di dati, non software; diritti su opere già esistenti da comprare e ripubblicare con licenza; gare pubbliche europee sotto soglia per servizi di dati (senza contatto diretto, solo portale).

---

## 7. Limiti di questa ricerca

- InnoCentive, Cantina, Immunefi, il sito del bando NOSTRADAMUS e una pagina Sherlock rispondono 403: **non aggirati**. Per questi uso solo estratti della ricerca web, scritti come «fonte secondaria».
- Le classifiche di Code4rena e Sherlock e le statistiche di HeroX caricano i numeri con codice che non eseguo: non ho guadagni per persona.
- Le cifre di FLOSS/fund, Gray Swan, Cantina e Immunefi vengono da articoli, non dai siti ufficiali.
- Gli elenchi CEIN sono una scelta fatta da un ente spagnolo, non tutti i bandi europei. Il numero vero di bandi a cascata all'anno adatti a noi **manca**.
- Le tre ipotesi chiave della 3.1 (bandi adatti, probabilità di vittoria, quota che resta) sono mie. La sola percentuale misurata è 5-10 % (MaJoR, difesa).
- Non ho letto testi ufficiali sul trattamento delle somme fisse UE nel regime forfettario, né il costo della firma digitale.
- La regola sui premi federali americani riservati ai cittadini USA non l'ho riletta stasera.

---

## 8. Fonti lette il 7/12/2026

**Fondi per il software libero**
- NLnet, fondi attivi: https://nlnet.nl/funding/
- NLnet, regola sull'IA, versione 2.0 del 20/10/2026: https://nlnet.nl/foundation/policies/generativeAI/2.0
- NLnet, bando con scadenza 3/11/2026 e successiva 3/1/2027: https://nlnet.nl/news/2026/20260903-call.html
- NGI, bandi aperti (Restack, 7 milioni €): https://ngi.eu/opencalls/
- FLOSS/fund (ricerca web): https://fossunited.org/blog/grants/2025-grants-recap · https://zerodha.com/open-source/2025-report/
- Sovereign Tech Agency (ricerca web): https://phoronix.com/news/sovereign-tech-fellowship-2026 · https://itsfoss.com/news/sovereign-tech-standards-program/
- ESLint chiude i contributi pagati: https://socket.dev/blog/eslint-ends-paid-contributor-program
- Progetti che chiudono le porte ai contributi fatti con l'IA: https://infoq.com/news/2026/02/ai-floods-close-projects · https://axios.com/2026/03/10/ai-agents-spam-the-volunteers-securing-open-source-software

**Premi per chi trova difetti**
- Code4rena, gare chiuse: https://code4rena.com/audits
- Immunefi (fonti secondarie): https://www.kucoin.com/blog/en-immunefi-ecosystem-2026-q1-update · https://theblock.co/news/defi/2026-08-10-crypto-hacks-july-immunefi-411246 · notizia The Block del 20/7/2023 sull'espulsione di chi manda rapporti scritti con un chatbot (indirizzo non riportato)
- Cantina e Sherlock (fonte secondaria): https://startupik.com/best-smart-contract-audit-firms/
- BlockSec sugli strumenti automatici: The Block, articolo del 20/3/2026 sulla ricerca BlockSec (indirizzo non riportato)
- Gray Swan Arena 2.0: https://fortune.com/2026/10/20/exclusive-ai-security-company-gray-swan-red-team-arena-contest-to-jailbreak-ai-agents/ · https://www.nist.gov/blogs/caisi-research-blog/insights-ai-agent-security-large-scale-red-teaming-competition
- 0DIN: https://0din.ai/scope · https://0din.ai/policy

**Premi di innovazione aperta**
- HeroX, pagina iniziale: https://www.herox.com/
- InnoCentive (solo estratti, sito 403): https://www.innocentive.com/showcases/education/ · https://en.wikipedia.org/wiki/InnoCentive
- Challenge.gov chiuso: https://www.challenge.gov/

**Fondi europei a cascata**
- CEIN, bandi di novembre 2026: https://www.cein.es/en/blog/2026/convocatorias-europeas-de-financiacion-en-cascada-noviembre-2026
- CEIN, bandi di agosto 2026: https://www.cein.es/en/blog/2026/convocatorias-europeas-de-financiacion-en-cascada-agosto-2026
- Women TechEU, documento di maggio 2026: https://womentecheurope.eu/wp-content/uploads/2026/05/WTEU-Policy-Paper-4-202605.pdf
- Bando MaJoR, più di 200 domande: https://www.brusselstimes.com/2175108/eu-defence-cash-attracts-first-time-innovators-as-e3-6-million-pool-opens
- Bando SECURE (scheda EUACC): https://www.euacc.ai/knowledge/call/CASCADE-16321
- Bandi PMI del Fondo europeo per la difesa: https://eudis.europa.eu/sme-calls_en
- Centro comune di ricerca UE, domande scritte con l'IA (18/3/2026): https://publications.jrc.ec.europa.eu/repository/handle/JRC146131
- Raccomandazione 2003/361 (definizione di piccola impresa): https://eur-lex.europa.eu/legal-content/IT/TXT/HTML/?uri=CELEX:32003H0361
- Lavoratori autonomi e fondi europei in Italia (ricerca web): https://www.ipsoa.it/documents/quotidiano/2017/06/02/jobs-act-autonomi-nessun-limite-per-l-accesso-ai-fondi-ue

**Nostri file**
- `REGOLE-FISSE.md`, `FISCO-PASS-ESAMEB1.md`, `ricerca-2026-11-26-opportunita-nuove.md`, `ricerca-2026-11-28-sera-segugio-servizi.md`, `ricerca-2026-12-02-sera-segugio-incasso.md`, `ricerca-2026-12-03-sera-segugio.md`, `ricerca-2026-12-05-pomeriggio-segugio.md`.

Prossimo: prova 1 (lettura di 15 bandi a cascata e dei risultati di 5 bandi chiusi), da chiudere entro mercoledì 9/12/2026; ricerca segugio successiva giovedì 10/12/2026 sera.
