# Ricerca del 3/12/2026, sera: segugio sulle SCADENZE DECISE DALLE AZIENDE e sui negozi leggibili

## Perché un approccio diverso da quello proposto

L'approccio proposto per stasera (obblighi di legge con scadenza 2027 per piccole imprese e persone) è già stato fatto quattro volte: 6/11 («ciò che nasce adesso»), 8/11 sera («obblighi e scadenze 2026-2029»), 14/11 sera («regole e cifre 2027», 590 volumi) e 28/11 («segugio», 23 segnali). Esito ogni volta: nessuna idea grande. Rifarlo sarebbe stato il quinto giro nello stesso cerchio.

Stasera sono partito da un altro tipo di segnale: **le scadenze che non decide un governo ma un'azienda**. Sono di quattro tipi:

1. esami di certificazione nuovi (un'azienda lancia un esame, migliaia di dipendenti devono passarlo);
2. prodotti e reti che chiudono a una data (chi li usa deve migrare);
3. rimborsi di massa con una data ultima per chiedere i soldi;
4. negozi con un solo pagatore mai misurati finora, dove l'elenco pubblico si legge intero (seconda metà dell'approccio proposto).

Approcci già usati e non ripetuti: leggi 2027 (4 volte), cloni di esami di cittadinanza e lingua (29/11), negozi Atlassian / App Store / WordPress.org / Apify / Devpost (28/11 e 2/12), servizi MEPA / Malt / Fiverr / corsi IA (scartati da te), libri (altra sessione).

## 0. In breve

- **Niente di grande.** 20 segnali esaminati, nessuno arriva a 3.000 € l'anno nel caso centrale. Nessuna scheda scritta (regola: solo sopra 3.000 € centrali e voto ≥ 7).
- Il più vicino è «test di pratica su Udemy per gli esami nuovi»: **630 € l'anno centrali** con 10 titoli. Voto 4.
- **Due misure nuove, fatte stasera sugli elenchi pubblici, che chiudono una famiglia intera di idee:**
  - **Udemy**: lette 35 pagine di test di pratica su 4 certificazioni nate nel 2026. Ogni esame nuovo ha già 10 o più test concorrenti. Il test mediano ha **38 iscritti**. Un solo corso su 35 ha il 77 % di tutti gli iscritti.
  - **JetBrains Marketplace** (plugin a pagamento per programmatori): scaricato tutto l'elenco, 1.150 plugin. **746 (il 65 %) sono nati negli ultimi 10 mesi.** Il plugin nuovo mediano ha 79 download.
- **Che cosa dice, insieme al 2/12** (Apify: da 8.000 a 125.894 programmi in 13 mesi): è il terzo negozio aperto su tre dove chi costruisce con l'IA è già arrivato in massa. La famiglia «costruisco una cosa con gli agenti e la metto in un negozio aperto a tutti» si può chiudere. Non serve misurarne un quarto.
- Una cosa da sapere: l'idea «sito sulle scadenze 2027» ormai la fanno siti automatici altrui. Stasera ne ho trovati due nei risultati: uno elenca «347 leggi statali 2027» negli Stati Uniti, uno le scadenze per le piccole imprese inglesi.

## 1. Come ho preso i dati

- **Volumi e costo del clic:** `api.seodata.dev`, 55 ricerche (us, gb, it, de, fr). Limite noto: lo strumento si ferma alla media 2025, quindi le frasi nate nel 2026 danno 0 anche se oggi sono cercate.
- **Udemy:** 47 pagine di corso chieste una alla volta (permesse dal `robots.txt`), 41 con dati: 35 in inglese, tedesco e francese su esami nuovi, 6 in italiano. Da ogni pagina: iscritti, recensioni, voto, data. La ricerca interna e l'API sono vietate dal `robots.txt` o rispondono 403: non usate. Gli indirizzi dei corsi vengono dalla ricerca web.
- **JetBrains:** API pubblica dell'elenco (`plugins.jetbrains.com/api/searchPlugins`), tutti i 647 plugin a pagamento e i 503 «gratis con parti a pagamento». La data di nascita l'ho ricavata dal numero progressivo, tarato su 5 plugin.
- **Non letti, e non aggirati:** PrestaShop Addons (pagina anti-robot), ricerca di Odoo Apps (vietata dal `robots.txt`), Wix App Market (la pagina arriva ma i dati li carica il browser: dal server non si leggono).
- **ChatGPT:** non l'ho interrogato. Dove scrivo «un assistente risponde già» è una valutazione mia.
- **Leggi e date:** ricerca web del 3/12/2026, fonti in fondo.

## 2. I 20 segnali

Volumi = ricerche al mese su Google (media 2025). «0» = frase assente dallo strumento.

| # | Segnale (fonte e data) | Domanda misurata | Chi serve oggi | Esito e voto |
|---|---|---|---|---|
| 1 | **Esami di certificazione nuovi del 2026** (Microsoft: 17 esami nuovi da febbraio 2026; ITIL versione 5; CompTIA SecAI+; Claude Certified Architect) → test di pratica venduti dentro Udemy | us «az-900 practice test» 2.400 a 10,39 $; «pmp practice exam» 3.600; «ccna practice test» 3.600 a 13,39 $. Le sigle nuove danno 0 | 10 o più test per ogni esame entro poche settimane; mediana 38 iscritti | **NO (4)**. Vedi 3.1 |
| 2 | Gli stessi test in italiano (AZ-900) | it «az-900» 880 a 1,82 € | 6 test letti: 0, 4, 21, 26, 59, 185 iscritti | NO (3): circa 400 € centrali con 10 titoli |
| 3 | Sito gratuito con domande di prova per un esame nuovo, a pubblicità | sigle nuove a 0; «anthropic certification» 50 | Udemy, ente d'esame, 10 venditori | NO (3): un sito a pubblicità rende 75-660 € (misura del 29/11); un assistente scrive domande di prova gratis |
| 4 | CCNA rifatto dal 3/2/2027 (Cisco, temi pubblicati il 20/5/2026) | «ccna practice test» 3.600 a 13,39 $ | marchi con anni di storia (Boson, ExamTopics, istruttori Udemy con centinaia di migliaia di iscritti) | NO (3) |
| 5 | **JetBrains Marketplace**: plugin a pagamento, JetBrains incassa e paga | us «intellij plugin» 720 | 1.150 plugin, 746 nati in 10 mesi | **NO (3)**. Vedi 3.2 |
| 6 | Negozio dei moduli Shopware / PrestaShop / Odoo per gli obblighi dei negozi online | non misurabile: PrestaShop anti-robot, Odoo ricerca vietata | — | NO per ora (3,5): dato mancante; stesso dubbio fiscale «software = impresa»; chi vende un modulo fiscale risponde degli errori |
| 7 | Wix App Market (riserva del 2/12) | non leggibile dal server | — | Resta RISERVA (4): serve un browser. Dopo Apify, JetBrains e Udemy l'attesa è bassa |
| 8 | **Rimborso dei finanziamenti auto nel Regno Unito** (FCA, PS26/3 del 30/3/2026: 7,5 miliardi di £; chi non è contattato dalla banca può aderire fino al 31/8/2027; parti sospese dal tribunale il 2/7/2026) | gb «car finance claims» 49.500 a 28,14 £; «car finance claim» 40.500 a 38,14 £; «mis sold car finance» 14.800 a 37,36 £ | FCA, MoneySavingExpert con strumento gratuito, società di reclami | **NO (2,5)**: portare clienti a chi fa i reclami è attività regolata, serve l'autorizzazione FCA. Non è una regola tua: è la legge inglese |
| 9 | Accordi delle cause collettive USA con data ultima | «class action settlements» 33.100 a 1,86 $; «no proof class action lawsuits» 12.100 | Top Class Actions, ClassAction.org, ClaimDepot | NO (2,5): siti con anni di storia, clic a 0,2-1,9 $ |
| 10 | Spegnimento della rete telefonica in rame nel Regno Unito, 31/1/2027 (Openreach: 1,5 milioni di linee ancora da passare a luglio 2026; 300.000-500.000 di aziende) | gb «pstn switch off» 1.600 a 3,53 £; «digital voice» 1.900; «voip phone system for small business» 1.300 a 43,37 £ | Openreach (controllo per codice postale), venditori VoIP | NO (3): già NO l'8/11; domanda piccola, il clic caro lo comprano i venditori |
| 11 | App Nest chiusa il 25/1/2027, dati cancellati dal 25/3/2027; Assistente Google spento sui dispositivi di casa il 2/8/2027 (annuncio del 20/11/2026) | us «nest app» 8.100 a 1,13 $; frasi nuove a 0 | Google, stampa tecnologica | NO (3): una pagina di istruzioni, solo pubblicità |
| 12 | Fine di Microsoft Publisher (ottobre 2026) | us «microsoft publisher alternative» 1.300; «pub to pdf» 1.000; «how to open a pub file» 720 | convertitori grandi (CloudConvert, Zamzar), Microsoft | NO (2,5) |
| 13 | Uscita da VMware dopo il cambio di licenze | us «vmware alternative» 2.400 a 27,90 $ | i venditori concorrenti | NO (2,5): vendita ad aziende |
| 14 | Fine del supporto di Windows Server 2016, 12/1/2027 | us 8.100, clic 0 | Microsoft | NO (2): risposta ufficiale, clic a zero |
| 15 | Contatori elettrici a segnale radio spenti nel Regno Unito (RTS) | gb «radio teleswitch» 27.100 a 3,01 £; «rts meter» 18.100; «rts switch off» 6.600 | Ofgem, fornitori (cambio gratuito) | NO (3): domanda vera, ma nessuno paga: il cambio è gratis e lo fa il fornitore |
| 16 | Certificati dei siti: durata massima 100 giorni dal 15/3/2027 | 0 (frase nuova) | fornitori di certificati | NO (2,5): servizio in abbonamento, vendita diretta |
| 17 | Spegnimento della radio FM (de «ukw abschaltung» 3.600, clic 0) e della TV vecchia (it «dvb-t2 quando» 1.000, clic 0) | vedi a sinistra | giornali | NO (2) |
| 18 | **Premi per chi trova falle di sicurezza con l'IA** (HackerOne e simili) | us «bug bounty» 5.400 a 7,66 $ | — | NO (2,5): invii +76 % in un anno; curl ha chiuso i premi a gennaio 2026; HackerOne ha sospeso il programma «Internet Bug Bounty» (aprile 2026) e tagliato del 75 % i premi massimi (maggio 2026); Google rifiuta i rapporti fatti con l'IA |
| 19 | **Isole di Fortnite** (Epic paga i creatori: oltre 1 miliardo di $ dal 2023; 352 milioni nel 2024 a 70.000 creatori) | us «uefn» 3.600 | 198.000 isole pubblicate nel solo 2024 | NO (2,5): distribuzione dei guadagni non pubblicata; si costruisce a mano in un programma Windows, non con gli agenti |
| 20 | Leggi nuove trovate con la ricerca di stasera: registro dei venditori di dati in Connecticut (1/1/2027, 2.500 $ l'anno); dichiarazione sui diritti sindacali ai nuovi assunti nel Regno Unito (1/1/2027); regolamento UE sulla deforestazione per le piccole imprese (30/6/2027) | us «data broker registration» 20; gb «eudr» 3.600 a 7,38 £; gb «employment rights act 2027» 0 | studi legali, GOV.UK; EUDR già NO in ESPLORATE | NO (2-3): pochi obbligati o risposta ufficiale gratuita |

Trovato e non verificato: un solo blog scrive che dal 1/1/2027 la California tassa il software in abbonamento. Volume «saas sales tax» 480 a 15,98 $. Una fonte sola, non la conto.

## 3. Le tre più vicine, coi conti

### 3.1 Test di pratica su Udemy per esami nati nel 2026-2027 (voto 4)

**Segnale.** Le aziende lanciano esami nuovi a raffica. Microsoft: 17 certificazioni ed esami nuovi da febbraio 2026 (riepilogo ufficiale di giugno 2026). ITIL versione 5, CompTIA SecAI+, Claude Certified Architect: tutti del 2026. CCNA nuovo il 3/2/2027. Chi deve passarli compra test di pratica dentro Udemy. Udemy incassa e paga l'autore: un solo pagatore.

**Misura (35 pagine lette stasera).**

| Esame | Test letti | Iscritti, dal più grande | Mediana |
|---|---|---|---|
| Claude Certified Architect | 10 | 53.470; 5.990; 297; 265; 231; 168; 115; 12; 8; 8 | 200 |
| ITIL versione 5 (inglese, tedesco, francese) | 6 | 3.184; 69; 34; 17; 5; 2 | 26 |
| CompTIA SecAI+ | 9 | 417; 91; 89; 74; 38; 8; 2; 1; 0 | 38 |
| Microsoft AB-900, AB-730, AI-103 | 10 | 2.699; 1.214; 406; 147; 17; 15; 10; 1; 0; 0 | 16 |
| **Tutti** | **35** | totale 69.104 | **38** |

- Il primo corso ha il 77 % di tutti gli iscritti. I primi 5 hanno il 96 %.
- Sopra 1.000 iscritti: 5 su 35 (14 %). Sono istruttori con un pubblico già grande.
- Gli iscritti contano anche i buoni gratuiti che gli autori regalano per farsi le recensioni: i paganti sono meno.

**Concorrenza.** La regola dell'errore n. 10 chiede almeno 3 risultati deboli nei primi 10. Qui i deboli ci sono (voti 2,0-3,1, zero recensioni), ma non conta: nel negozio vince chi ha già pubblico, e gli ultimi arrivati restano a 0-20 iscritti. Un assistente scrive domande di prova gratis: la seconda prova non passa.

**€ l'anno, con la formula.** Iscritti × quota paganti × incasso per vendita × numero di titoli. Incasso per vendita: prezzo in promozione circa 12 €, meno IVA e commissioni del negozio circa 9 €, quota dell'autore 37 % (pagina ufficiale Udemy) = **3,3 €**.

| Caso | Conto | € l'anno |
|---|---|---|
| Prudente | 10 titoli × 38 iscritti × 15 % paganti × 3,3 € | **190** |
| Centrale | 10 titoli × 38 iscritti × 50 % paganti × 3,3 € | **630** |
| Ottimista (tra i primi 3 su ogni esame: 265 iscritti, il valore al 75° posto su 100) | 10 × 265 × 50 % × 3,3 € | **4.400** |

**Ore.** 60 degli agenti (6 a titolo) + 30 tue (3 a titolo: Udemy chiede che una persona rilegga e corregga le domande).

**Che cosa la blocca.**
- **Regola di Udemy, non tua:** «non accettiamo corsi fatti interamente dall'IA; l'IA non può sostituire la competenza dell'istruttore». Serve anche la dichiarazione sull'uso dell'IA. Tu non sei un esperto di questi esami: presentarti come tale sarebbe scorretto verso chi compra.
- **Dubbio fiscale:** compenso da Udemy = diritto d'autore (come KDP) o attività d'impresa? Va nell'interpello già previsto.
- **Regola «niente social, niente pubblico proprio»:** con un tuo pubblico la quota sale dal 37 % al 97 % (vendita con il buono dell'autore). Quanto renderebbe toglierla: **manca**, non ho un dato misurato sul pubblico che servirebbe.

### 3.2 Plugin a pagamento su JetBrains Marketplace (voto 3)

**Segnale.** JetBrains vende i plugin per i suoi programmi, incassa e paga lo sviluppatore (trattiene il 15 %). Una persona fisica può vendere.

**Misura (elenco intero, 3/12/2026).** 1.150 plugin: 647 a pagamento e 503 con parti a pagamento.

| Nati tra | Plugin | Download mediani | Con almeno 1.000 download |
|---|---|---|---|
| i più vecchi (numero progressivo sotto 15.000; data non tarata) | 56 | 105.721 | non contato |
| dicembre 2024 - luglio 2025 | 53 | 1.514 | non contato |
| luglio 2025 - gennaio 2026 | 110 | 592 | non contato |
| **dal 31/1/2026 a oggi (10 mesi)** | **746** | **79** | **62 (8 %)** |

Sopra 5.000 download tra i nati nel 2026: 13 su 746 (1,7 %).

**€ l'anno.** Quanti download diventano acquisti JetBrains non lo pubblica: **manca**. Ipotesi mia: 2 % dei download paga 15 € l'anno, 12,75 € netti. Centrale: 5 plugin × 79 download × 2 % × 12,75 € = **100 €**. Ottimista (729 download, il valore al 90° posto su 100, e 3 %): 5 × 729 × 3 % × 12,75 = **1.400 €**. Prudente: 0. Ore: 40 a plugin.

**Che cosa la blocca.** Niente di tuo: è il conto che non regge. In più il dubbio fiscale «software = impresa».

### 3.3 Rimborso dei finanziamenti auto inglesi (voto 2,5)

È il segnale con più soldi di tutta la serata: 90.000 ricerche al mese a 28-38 £ a clic, 7,5 miliardi di £ da distribuire, data ultima 31/8/2027. Il clic caro lo pagano le società di reclami, che trattengono fino al 30 % del rimborso.

**Perché no.** L'unico modo di incassare è mandare clienti a quelle società, e nel Regno Unito «cercare e segnalare reclami» è attività regolata: serve l'autorizzazione della FCA. Con la sola pubblicità: un sito nuovo contro FCA e MoneySavingExpert, che ha già lo strumento gratuito. Prudente 0, centrale circa 200 €, ottimista 660 € (tetto misurato il 29/11 per un sito nuovo a pubblicità). Ore: 25.

**Regola che blocca:** la legge inglese. Non si toglie.

## 4. Classifica

| # | Idea | Prudente / centrale / ottimista (€/anno) | Ore | Voto | Blocco principale |
|---|---|---|---|---|---|
| 1 | Test di pratica Udemy, esami nuovi (10 titoli) | 190 / **630** / 4.400 | 60 + 30 tue | 4 | Udemy vieta i corsi tutti fatti dall'IA; negozio già pieno |
| 2 | Test di pratica Udemy in italiano | 100 / 400 / 1.500 | 60 + 30 tue | 3 | mercato piccolo |
| 3 | Rimborso auto UK, sito a pubblicità | 0 / 200 / 660 | 25 | 2,5 | attività regolata FCA |
| 4 | Plugin JetBrains (5 titoli) | 0 / 100 / 1.400 | 200 | 3 | 746 plugin nuovi in 10 mesi |
| 5-20 | Tutti gli altri | sotto 300 centrali o dato mancante | — | 2-3,5 | vedi tabella al punto 2 |

## 5. Prove entro 48 ore per le prime tre

Nessuna delle tre passa la soglia, quindi **non propongo di costruire niente**. Propongo solo la prima prova: costa 0 €, 0 minuti tuoi, e trasforma una stima in una misura.

| # | Prova | Soglia di successo | Regola di stop | Data |
|---|---|---|---|---|
| 1 | **Seconda lettura delle stesse 35 pagine Udemy** tra 30 giorni. I numeri di stasera (punto 3.1) sono la prima lettura. Misura gli iscritti nuovi al mese dei test arrivati per ultimi, cioè la vera velocità di un nuovo arrivato | Il test mediano tra quelli sotto 100 iscritti guadagna **almeno 20 iscritti in 30 giorni**. Allora 10 titoli × 240 l'anno × 50 % × 3,3 € = 3.960 €: supera la soglia e si riapre, partendo dal nodo della competenza | Sotto 20 al mese: Udemy chiuso in ESPLORATE, non si riguarda | prima lettura 3/12/2026 (fatta); seconda 2/1/2027 |
| 2 | Wix App Market: lettura con un browser delle 20 app più recenti di una categoria (numero di recensioni). Sono 15 minuti tuoi, perché dal server non si legge | Almeno 5 app su 20 nate nel 2026 con 20 o più recensioni | Meno di 5: Wix chiuso | **Non la consiglio**: tre negozi su tre hanno dato lo stesso risultato |
| 3 | Rimborso auto UK | — | Già chiusa: serve un'autorizzazione che non possiamo avere | — |

## 6. Regole che bloccano, e quanto renderebbe toglierle

| Regola | Che cosa aprirebbe stasera | Quanto |
|---|---|---|
| Niente vendita diretta (Camera di Commercio, circa 3.050 € l'anno) | Niente di misurato stasera diventa positivo: i negozi provati hanno già un solo pagatore | 0 |
| Niente social e niente pubblico proprio | Udemy: quota dell'autore dal 37 % al 97 % sulle vendite portate da te | **manca**: serve un pubblico che non esiste |
| Niente email a freddo | Niente stasera | 0 |
| Niente spese senza sì | Niente stasera: nessuna idea chiede una spesa | 0 |
| Dubbio «software e corsi = impresa?» | Riguarda Udemy, JetBrains, Wix, Apify, plugin. L'interpello resta la leva che chiarisce tutta la famiglia. Ma dopo tre misure la famiglia rende poco anche col via libera | sotto 1.500 € centrali |

## 7. Che cosa ho imparato (per non rifarlo)

1. **I negozi aperti a tutti sono pieni.** Tre misure su elenchi interi o campioni larghi: Apify 15 volte in 13 mesi (2/12); JetBrains 65 % dei plugin a pagamento nati in 10 mesi; Udemy 10 o più test per ogni esame nuovo in poche settimane. Chi arriva oggi ha una mediana vicina a zero. Non misurare un quarto negozio aperto.
2. **Le scadenze decise dalle aziende si comportano come quelle di legge:** chi chiude un prodotto spiega anche come uscirne, e gratis. La domanda c'è, il pagatore no.
3. **Dove c'è molto denaro e una data (rimborsi inglesi), c'è anche un'autorizzazione obbligatoria.** È la stessa lezione del 28/11 sera vista al contrario: la carta d'ingresso tiene fuori la folla, ma tiene fuori anche noi.
4. **Per le prossime sere, approcci non ancora usati** (non valutati stasera): mestieri con abilitazione o accreditamento che una persona può ottenere in pochi mesi e che danno accesso a compensi fissati per legge; diritti e licenze che si comprano una volta e rendono (cataloghi, marchi, contenuti già esistenti da tradurre e ripubblicare con licenza); compratori che pagano per un dato che oggi si raccoglie solo a mano e non è su internet.

## 8. Limiti di questa ricerca

- I 35 corsi Udemy vengono dai primi 10 risultati di 4 ricerche web: non sono tutti i test esistenti. Chi non compare nei primi 10 ha con ogni probabilità meno iscritti, quindi la mediana vera è più bassa di 38.
- La data letta sulle pagine Udemy è quella dell'ultimo aggiornamento, non della nascita: non posso dire in quanti mesi sono arrivati gli iscritti. La seconda lettura del 2/1/2027 serve a questo.
- La quota di paganti su Udemy (15 % e 50 %) è un'ipotesi mia.
- Il tasso di acquisto dei plugin JetBrains (2-3 %) è un'ipotesi mia.
- I volumi delle frasi nate nel 2026 sono a 0 nello strumento: la domanda vera di quelle frasi non la conosco.
- Wix, PrestaShop e Odoo non letti.
- Le cifre sul rimborso inglese vengono da pagine FCA lette attraverso la ricerca web, non aperte una per una.

## 9. Fonti lette il 3/12/2026

- Udemy, quota degli autori: https://support.udemy.com/hc/en-us/articles/229605008
- Udemy, regole sull'uso dell'IA: https://support.udemy.com/hc/en-us/articles/30999984483607-Course-Quality-Checklist-Use-of-AI
- Udemy, obbligo di dichiarazione: https://community.udemy.com/en/discussion/161910/ai-policy-clarification-course-quality-standards-and-new-disclosure-requirements
- Udemy, `robots.txt`: https://www.udemy.com/robots.txt
- Udemy, pagine di corso lette: 47, da `https://www.udemy.com/course/…` (elenco nelle tabelle del punto 3.1)
- Coursera e Udemy, fusione chiusa l'11/5/2026: https://axios.com/2026/05/11/coursera-udemy-ai-skills
- Microsoft, esami nuovi: https://techcommunity.microsoft.com/blog/skills-hub-blog/microsoft-credentials-roundup-june-2026/4528350
- Cisco, CCNA dal 3/2/2027: https://www.cbtnuggets.com/blog/certifications/cisco/major-cisco-cert-changes
- JetBrains Marketplace, elenco: https://plugins.jetbrains.com/api/searchPlugins
- FCA, rimborso dei finanziamenti auto: https://www.fca.org.uk/publications/policy-statements/ps26-3-motor-finance-consumer-redress-scheme e https://www.fca.org.uk/publication/corporate/motor-finance-redress-scheme-analyst-briefing-march-2026.pdf
- Openreach, rete in rame: https://www.ispreview.co.uk/index.php/2026/07/openreach-says-1-5-million-uk-analogue-phone-lines-yet-to-make-digital-switch.html e https://www.theregister.com/2026/02/07/openreach_ptsn_hikes/
- Google, chiusura dell'app Nest: https://www.howtogeek.com/google-shutting-down-nest-app-assistant/
- Premi per le falle: https://www.hackerone.com/blog/ai-driven-report-volume-insights-and-actions ; https://www.theregister.com/security/2026/05/21/hackerone-takes-an-axe-to-its-bug-bounty-rewards/5244458 ; https://www.privacyguides.org/news/2026/04/17/hackerone-pauses-internet-bug-bounty/
- Fortnite, pagamenti ai creatori: https://www.tubefilter.com/2026/06/17/epic-games-unreal-editor-for-fortnite-creator-payouts/ ; https://www.pocketgamer.biz/unreal-engine-for-fortnite-creator-payouts-surpass-1bn/
- Leggi 2027: https://sprintlaw.co.uk/articles/uk-new-business-laws-2027/ ; https://www.miricklaw.com/ringing-in-2027-louisiana-and-oklahoma-privacy-laws-take-effect-january-1/ ; https://lawsignals.com/new-laws/2027 ; https://compliancecheck.uk/
- Volumi: `api.seodata.dev /v1/keyword`, 55 ricerche
