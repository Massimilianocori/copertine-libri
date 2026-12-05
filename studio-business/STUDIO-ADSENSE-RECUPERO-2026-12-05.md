# Studio: farsi accettare da AdSense e riportare le visite da Google — 5/12/2026

Studio di sola lettura. Nessun sito toccato, nessun commit. Siti guardati dal vivo il 5/12 con un client semplice (curl e Python, senza User-Agent da browser): nessun blocco, tutte le risposte 200.
Dove scrivo **ipotesi** non ho una prova diretta. I numeri delle visite sono pagine viste di GoatCounter, lette oggi giorno per giorno (17/10–4/12).

## 1. Cosa fare, in ordine

1. **Oggi (Massimiliano, 10 minuti):** aprire AdSense → Home e Sites. Fotografare l'elenco dei compiti in Home, la scheda di esameb1.eu e il motivo esatto del rifiuto di visaincomechecker.com. **Non togliere e non rimettere esameb1.eu** (Google: «can delay the process»).
2. **Entro lunedì 7/12 — Before You Fly, taglio forte:** da 899 pagine in indice a circa 250. Via le 405 pagine dei passaporti per Paese (restano 3 indici con il controllo delle date), via le pagine deboli con meno di 3 visite in 7 settimane. Si tiene l'82 % delle visite.
3. **Stessa pubblicazione:** cancellare davvero le 963 pagine `noindex` di BYF (940 mai visitate) e la sezione italiana `/it/` (219 pagine). Oggi sono online e linkate: AdSense le vede.
4. **Entro martedì 8/12 — Visa, taglio medio:** cancellare le 660 pagine `noindex` mai visitate, togliere i 5.636 link che le raggiungono, unire nell'indice 48 pagine delle cerimonie e 16 dei test d'inglese, sistemare il modello dei test. In indice da 609 a circa 545.
5. **Togliere i limiti interni:** fermo fino al 9–10/12, tetti 30 %/60 %, «ogni pagina con 1 visita resta», «i link verso le pagine uscite restano», «solo noindex fino al 23/12», attesa di 14 giorni prima di chiedere la revisione, esperimenti fermi fino al 28/12.
6. **Perché adesso:** Google ha annunciato l'aggiornamento principale di dicembre e al 5/12 **non è ancora partito**. Un sito pulito prima vale più di uno pulito dopo: il prossimo può arrivare mesi dopo.
7. **EsameB1 (8/12):** togliere italki e la ricerca libri Amazon dalle pagine città (resta il riquadro del libro proprio); pubblicare subito le 6 pagine «esempi ufficiali» previste per il 28/12.
8. **Visa ed EsameB1:** chiudere ora gli esperimenti e dare il formato «citabile» alle pagine di controllo (36 + 3).
9. **9/12:** ricontrollo dal vivo dei tre siti con la lista del punto 8 di questo studio.
10. **Nuova richiesta AdSense: Visa giovedì 10/12, BYF sabato 12/12**, solo se la lista è tutta SÌ. Una richiesta sola per sito: dopo più rifiuti il pulsante si blocca.
11. **EsameB1:** nessuna richiesta, la revisione è in corso. Se arriva «Needs attention»: correzione e nuova richiesta entro 48 ore.
12. **Massimiliano (5 minuti):** in Search Console inviare `sitemap.xml` di visaincomechecker.com (il 4/12 risultava 0 sitemap) e rimandare quelle di BYF dopo il taglio.
13. **14/12 e 28/12:** misura (visite per fonte, foto di Search Console). Secondo giro solo sui dati.
14. **Aspettative oneste:** AdSense può rispondere in giorni (fino a 2–4 settimane). Google no: «several months». Nessuna azione riporta le impressioni in una settimana.
15. **Restano fermi:** niente sezioni nuove su BYF e Visa, niente fatti senza fonte, niente autori o recensioni finte, niente dati personali nuovi sui siti senza il sì di Massimiliano.

---

## 2. Come ho misurato

- **Dal vivo:** home, robots, ads.txt, sitemap, pagina 404, pagine Chi siamo / Come lavoriamo / Contatti / Privacy dei tre siti; più un campione casuale per sezione dalle sitemap online: **55 pagine EsameB1, 90 Visa, 90 BYF**. Tutte 200. Il testo delle 235 pagine è identico a quello salvato nel repository (ultimo commit), quindi le misure complete sono fatte sul commit, solo sulle pagine che stanno nella sitemap online (218, 609, 899).
- **Parole proprie fuori dalle citazioni:** tolgo testata, menu, piè di pagina e script. Divido il testo in gruppi di 5 parole. Una parola è «propria» se non sta in un gruppo che compare in 3 o più pagine in indice dello stesso sito **e non sta dentro una citazione** (`<blockquote>`, `<q>`).
- **Somiglianza:** quota di gruppi di 5 parole in comune con la pagina più simile della stessa sezione.
- **Differenza con la nostra misura interna:** la nostra conta come «proprio» anche il testo citato dai governi, se le citazioni sono sotto il 30 % della pagina. Per questo sottostima il problema dei passaporti (vedi 5.1).
- **Fonti per pagina:** per le pagine con visite negli ultimi 14 giorni ho letto la provenienza pagina per pagina (21/11–4/12).

Visite a settimana (lette oggi): EsameB1 625 → 400 → 426 → **530**; Visa 505 → 359 → 275 → **264**; BYF 387 → 278 → 216 → **241** (settimane dal 7/11, dal 14/11, dal 21/11, dal 28/11).

Provenienza, ultimi 14 giorni:

| Sito | Pagine viste | ChatGPT | Google | Bing | Diretto | Navigazione interna e altro |
|---|---|---|---|---|---|---|
| EsameB1 | 956 | 325 (34 %) | 164 (17 %) | 50 | 91 | 326 |
| Visa | 539 | 212 (39 %) | **34 (6 %)** | 3 | 117 | 173 |
| BYF | 457 | 206 (45 %) | 105 (23 %) | 3 | 82 | 61 |

---

## 3. Che cosa dice Google (pagine lette il 5/12/2026)

**AdSense — «Your AdSense account wasn't approved»** (support.google.com/adsense/answer/81904)
- «Your site has content quality issues. We believe that there isn't enough original, rich content that would be of value to users.»
- «Don't place the ad code on auto-generated pages or pages with little to no original content.»
- «Your site shouldn't participate in affiliate programs without adding sufficient value to users. Affiliate program content should form only a minor part of the content of your site if the content adds no additional features.»
- «Keep in mind that we may review all pages of your site, not just the sign-up URL where you placed the code.»
- Navigazione: «redirects, pages behind a login or restricted access, broken links, excessive pop-ups… and pages under construction».

**AdSense — «Google AdSense content and user experience»** (answer/10015918)
- «Sites that copy and republish content from other sites without adding any original content or value» (esempio di sito non ammesso).
- «It's important that you contribute your own original content, whether it's specialist knowledge, improvement ideas, reviews, or your personal thoughts.»
- «If you have many pages that are similar or have very similar content, consider expanding each page or consolidating the pages into one.»
- «Avoid repeating the same content in multiple categories or pages of your site or creating multiple pages or sites with content taken from other sources.»
- Il sito non deve avere link verso «Irrelevant or misleading pages» né «Text on a page not related to the theme or business model of the site».

**Norme per gli editori** (answer/9335564 e publisherpolicies/answer/11112688)
- Niente annunci «on screens with embedded or copied content from others without additional commentary, curation, or otherwise adding value to that content».
- Niente annunci su schermate «without publisher-content or with low-value content».
- «Don't place ads on automatically generated content without manual review or curation.»
- Niente annunci «with more ads or other paid promotional material than publisher-content».

**AdSense — stati e tempi** (answer/12170222, answer/12176698, answer/7003627)
- «Getting ready: We're running some checks on your site. The review process usually takes a few days, but in some cases can take 2-4 weeks.»
- «If your account isn't active yet, you might have other tasks to complete before your site gets reviewed… Your AdSense homepage has a list of the tasks you need to complete.»
- «Make sure you don't remove your site and resubmit it because this can delay the process.»
- «If you request a review without completing the required account setup tasks, your site will not be reviewed and will remain in the "Getting ready" status.»
- «The Start review process button will be inactive if your site has been reviewed and rejected several times recently.»
- «Building a high-quality site takes effort and time. When you've addressed the above points, submit your site for review.» **Nessun tempo minimo di attesa scritto.**

**Ricerca — norme antispam** (developers.google.com/search/docs/essentials/spam-policies)
- «Scaled content abuse is when many pages are generated for the primary purpose of manipulating search rankings and not helping users… large amounts of unoriginal content that provides little to no value to users, no matter how it's created.»
- Esempi: «Scraping feeds, search results, or other content to generate many pages… where little value is provided to users»; «Stitching or combining content from different web pages without adding value»; «Creating multiple sites with the intent of hiding the scaled nature of the content».
- «If you're hosting such content on your site, exclude it from Search.»
- Scraping: «Republishing content from other sites without adding any original content or value, or even citing the original source».
- Doorway: «Creating substantially similar pages that are closer to search results than a clearly defined, browseable hierarchy».

**Ricerca — contenuti utili** (developers.google.com/search/docs/fundamentals/creating-helpful-content)
- «Does your site have a primary purpose or focus?»
- «Are you producing lots of content on many different topics in hopes that some of it might perform well in search results?»
- «Are you using extensive automation to produce content on many topics?»
- «Are you mainly summarizing what others have to say without adding much value?»
- «Is it self-evident to your visitors who authored your content?» e «avoid using deceptive authorship information».

**Ricerca — aggiornamenti principali** (developers.google.com/search/docs/appearance/core-updates)
- «Deleting content is a last resort… In fact, if you're considering deleting entire sections of your site, that's likely a sign those sections were created for search engines first, and not people. If that's the case for your site, then deleting the unhelpful content can help the good content on your site perform better.»
- «some changes can take effect in a few days, but it could take several months for our systems to learn and confirm that the site as a whole is now producing helpful, reliable, people-first content… If it's been a few months and you still haven't seen any effect, that could mean waiting until the next core update.»

**Stato della Ricerca** (status.search.google.com, letto il 5/12)
- Aggiornamento principale di novembre: dal 10/11, durata 13 giorni e 20 ore.
- Aggiornamento di dicembre: «Preannounced the December 2026 core update… This update is scheduled to be released in December 2026.» Voce del 24/11, stato «Information». **È un preannuncio: non è partito.** Il cruscotto lo dava «in corso dal 24/11»: va corretto.
- Nel 2026 gli aggiornamenti principali sono stati a marzo, maggio, novembre e dicembre. Dopo dicembre il prossimo può essere lontano.

---

## 4. Tre scoperte che cambiano il piano

### 4.1 Il `noindex` non nasconde le pagine ad AdSense

- Il `noindex` è un'istruzione per la Ricerca. Le pagine restano online, rispondono 200 e si raggiungono con un clic.
- AdSense scrive: «we may review all pages of your site».
- **BYF:** 1.863 pagine online, 899 in indice. Le altre **963** sono `noindex` ma vive; **940 non hanno mai avuto una visita** in 49 giorni. 568 pagine in indice le linkano con 2.480 link. 325 hanno il `noindex` solo per Google: Bing e gli altri le vedono.
- **Visa:** 1.310 pagine online, 609 in indice. Le altre **700** sono vive; **660 mai visitate**. 399 pagine in indice le linkano con **5.636 link**. La home ne linka 26 (12 schede Paese, Brisbane, Gold Coast…).
- Chi rivede il sito e clicca dalla home di Visa su «Italy» arriva su una pagina che noi stessi abbiamo giudicato debole.
- **Cosa fare:** cancellarle. Non costa visite: 1.663 pagine, 87 visite in 49 giorni in tutto. Solo 5 hanno 3 visite o più: quelle tornano in indice, senza pubblicità.
- Ipotesi: non so se il revisore AdSense tiene conto del `noindex`. Google non lo scrive. Cancellare toglie il dubbio.

### 4.2 Su BYF il testo dei passaporti è dei governi, non nostro

- Le pagine dicono: «We quote the FCDO text word for word and do not summarise it».
- Parole proprie fuori dalle citazioni, mediana: passaporto australiano **10**, canadese **6**, britannico **67**.
- Sono 405 pagine, il 45 % dell'indice di BYF. In 14 giorni: **18 visite** (4 %). 322 mai visitate in 49 giorni.
- 371 di queste pagine hanno il link di affiliazione eSIM. 103 hanno ancora lo script AdSense (73 britanniche: passano il nostro cancello perché le citazioni sono il 23 %, sotto la soglia del 30 %).
- È il caso scritto da Google: contenuto copiato «without additional commentary», più affiliazione «without adding sufficient value».
- Con questa misura **641 pagine su 899 in indice (71 %)** hanno meno di 100 parole proprie. La nostra misura ne contava 233 (26 %).

### 4.3 L'aggiornamento di dicembre non è ancora partito

- Lo sfoltimento del 3/12 su BYF e del 4/12 su Visa è un primo passo. Il taglio vero va online **prima** che parta l'aggiornamento.
- Il fermo fino al 9–10/12 nasceva da «Change only one thing at a time», che Google scrive per i cambi di dominio. Oggi costa più di quanto protegge.
- Rischio: non si potrà dire quale modifica ha funzionato. Lo accetto: l'obiettivo è il risultato, non la misura.

---

## 5. Before You Fly

Stato: rifiutato il 23/11 («Low value content»). 899 pagine in indice, 351 con lo script AdSense, 241 visite a settimana.

### 5.1 Il sito sezione per sezione (pagine in indice)

| Sezione | Pagine | Parole proprie fuori citazione (mediana) | Sotto 100 | Simili ≥ 0,6 | Visite 14 gg | Mai visitate 49 gg | Con affiliazione |
|---|---|---|---|---|---|---|---|
| passport-validity (UK) | 144 | 67 | 121 | 4 | 7 | 122 | 134 |
| australian-passport | 143 | 10 | 142 | 13 | 6 | 120 | 140 |
| canadian-passport | 118 | 6 | 117 | 8 | 5 | 80 | 97 |
| available-in | 125 | 29 | 116 | 108 | **226** | 1 | 1 |
| liquids | 103 | 53 | 82 | 52 | 37 | 54 | 11 |
| cabin-bags | 49 | 165 | 9 | 5 | 60 | 31 | 42 |
| driving-abroad | 44 | 77 | 30 | 3 | 6 | 20 | 28 |
| ticket-release-dates | 34 | 551 | 0 | 0 | 40 | 19 | 23 |
| public-transport-rules | 21 | 308 | 0 | 0 | 0 | 7 | 0 |
| india-e-visa-fee | 18 | 40 | 13 | 15 | 14 | 2 | 3 |
| 7 sezioni piccole scritte a mano | 88 | 135–449 | 10 | 12 | 12 | 54 | 45 |
| pagine singole | 12 | — | 1 | 0 | 21 | 5 | — |
| **Totale** | **899** | **45** | **641 (71 %)** | **220** | **434** | **515** | **527 (59 %)** |

Altri fatti:
- 22 pagine fanno il 50 % delle visite; 75 fanno l'80 %.
- Google manda ancora 105 visite in 14 giorni: 67 su «available-in», 12 sui passaporti.
- ChatGPT: 206. Bagaglio a mano 54, date dei biglietti 30, pagine per Paese di «available-in» 69 (quasi tutte Starlink).
- 108 pagine hanno lo script AdSense e meno di 100 parole proprie fuori dalle citazioni.
- 9 delle 20 pagine più viste sono deboli (7 Starlink per Paese, gli indici di Apple TV e Spotify). Non hanno lo script.
- Il sito ha 2 mesi (online dall'11/10) ed è passato da 1.141 a 1.858 pagine in due settimane.
- La home ha 24 sezioni: passaporti, liquidi, bagagli, app per Paese, patenti, pedaggi, gomme invernali, biglietti dei musei, monopattini, Blue Badge, visto indiano. Google chiede: «Does your site have a primary purpose or focus?»
- Pagine di fiducia: About (5.052 parole, fonti e licenze), How we check, Contact (modulo), Privacy. Buone. Mancano i Termini: Google non li chiede.
- Link rotti: 0. Testi segnaposto: 0. 404 vero: sì. ads.txt: giusto.

### 5.2 Serve il taglio forte? Sì

Ragioni:
1. Il 71 % dell'indice è debole con la misura giusta. Il 3/12 abbiamo tolto le pagine senza visite; il problema è la natura delle pagine, non le visite.
2. Le tre famiglie dei passaporti sono il 45 % dell'indice e il 4 % delle visite. Sono il testo di tre governi.
3. Google lo scrive: se pensi di cancellare sezioni intere, è il segno che erano fatte per i motori; cancellarle aiuta le pagine buone.
4. AdSense lo scrive: unisci le pagine simili in una.

Ho simulato tre tagli sulle 899 pagine:

| Taglio | Regola | In indice | Visite tenute (14 gg) | Google | ChatGPT | Deboli rimaste |
|---|---|---|---|---|---|---|
| 1 (consigliato) | forti + indici + deboli con ≥ 3 visite in 49 gg; passaporti solo indici | **248** | 356 su 434 (82 %) | 84 su 100 | 171 su 200 | 67 (27 %) |
| 2 | come sopra, soglia 5 visite | 213 | 310 (71 %) | 76 | 150 | 35 (16 %) |
| 3 | solo forti + indici | 172 | 178 (41 %) | 36 | 93 | 1 |

«Forte» = almeno 200 parole proprie fuori dalle citazioni e somiglianza sotto 0,6.

**Consiglio il taglio 1.** Il taglio 3 butta metà delle visite: Starlink per Paese è debole per misura ma risponde a una domanda vera (la fonte ufficiale è un file illeggibile) e porta visite da Google e da ChatGPT. Le 67 deboli che restano non hanno pubblicità né affiliazioni e si arricchiscono in ordine di visite.

### 5.3 Azioni (in ordine di effetto)

| # | Che cosa non va | Che cosa cambiare | Lavoro | Effetto atteso | Rischio |
|---|---|---|---|---|---|
| B1 | 405 pagine dei passaporti: testo dei governi, 18 visite in 14 gg, eSIM su 371 | Tenere 3 indici: `/passport-validity/` con il controllo delle date per 213 destinazioni; `/canadian-passport/` e `/australian-passport/` come tabelle (Paese, riga ufficiale breve, link alla pagina del governo). Le pagine per Paese: rinvio 301 all'indice | 4 ore | Grande su AdSense e sulla qualità vista da Google. Indice −402 pagine | Fino a 18 visite in 14 gg (parte resta sull'indice). Basso |
| B2 | 963 pagine `noindex` vive e linkate; 940 mai visitate | Non generarle più. Rinvio 301 all'indice che ha la stessa riga (available-in, driving, passaporti); 404 per le altre. Le 3 con almeno 3 visite (Starlink Aruba, Spotify Russia, animali UK–Lituania) tornano in indice senza pubblicità | 2 ore | Grande su AdSense (4.1) | Quasi nullo: 33 visite in 49 gg |
| B3 | Sezione `/it/`: 219 pagine in italiano dentro un sito inglese, 0 visite in 14 gg | Cancellare (404) e togliere il link «documenti per italiani» dalle pagine | 0,5 ore | Medio: meno pagine a modello, niente lingua mescolata | Nullo |
| B4 | Deboli sparse: liquids 82, driving 30, available-in 116, india 13 | Regola unica: resta chi è forte o ha ≥ 3 visite in 49 gg. Le altre (circa 245): 301 all'indice della sezione, che ha già la riga | 2 ore | Medio | Fino a 60 visite in 14 gg nel caso peggiore |
| B5 | 108 pagine con script AdSense e meno di 100 parole proprie fuori citazione | Cambiare il cancello: contare le parole **fuori dalle citazioni**. Dopo B1 ne restano 27 (driving 13, liquids 13, 1 patenti): via lo script | 1 ora | Grande su AdSense | Nullo (sito non approvato) |
| B6 | Affiliazioni sul 59 % delle pagine | Dopo B1 scendono da sole. Regola: nessun riquadro sotto 200 parole proprie fuori citazione. Obiettivo: sotto il 30 % delle pagine | 0,5 ore | Medio | Guadagno perso: zero incassi finora |
| B7 | 6 indici di servizio deboli (Apple Music 51 parole, YouTube Premium 47, Uber 70, Bolt 78, Spotify 80, Apple TV 93) | Arricchirli come Apple Pay e Stripe (già previsto; il costruttore al lavoro sta facendo YouTube e le pagine con visite: non rifare) | 3 ore | Medio: sono pagine di arrivo | Nullo |
| B8 | 15 pagine liquidi deboli con visite | Testo vero dalle pagine degli aeroporti, come Barcellona | 4 ore | Medio | Nullo |
| B9 | Home con 24 sezioni e numeri che dopo il taglio non valgono più | Riscrivere la home: 5 blocchi (bagaglio a mano, liquidi, date dei biglietti, app all'estero, passaporti e guida). Numeri veri | 1,5 ore | Medio: «primary purpose or focus» | Basso |
| B10 | Link nel piè di pagina verso 4 siti della rete, 2 su netlify.app | Toglierli dal piè di pagina. Un rigo in About basta | 0,2 ore | Piccolo (ipotesi) | Nullo |
| B11 | Vecchi indirizzi netlify.app e `sitemap-vecchi-indirizzi.xml` | I 301 dei vecchi indirizzi devono puntare alla destinazione finale in un solo salto. Togliere dalla sitemap dei vecchi indirizzi quelli delle pagine cancellate | 1 ora | Evita catene di rinvii | Basso |

Da non rifare: il blocco YouTube e il testo sulle pagine con visite (in corso). Vanno fusi nel taglio: le pagine arricchite che diventano forti restano da sole.

### 5.4 Rischio vero e come lo riduco

- ChatGPT oggi cita indirizzi che spariranno. Con il 301 chi clicca arriva sull'indice, con la riga del suo Paese. Ipotesi: una parte delle citazioni future si perde.
- Perdita massima misurata: 78 visite su 434 in 14 giorni (18 %), se nessuna visita delle pagine tolte si salvasse.
- Non si cambia nessun indirizzo delle 248 pagine che restano.

---

## 6. Visa Income Checker

Stato: rifiutato il 4/12 alle 15:57. **Il rifiuto riguarda il sito di prima della pulizia** (813 pagine in indice; la pulizia è uscita la sera). Oggi: 609 in indice, 483 con lo script, 264 visite a settimana, Google 34 visite in 14 giorni.

### 6.1 Il sito sezione per sezione (pagine in indice)

| Sezione | Pagine | Parole proprie (mediana) | Sotto 100 | Simili ≥ 0,6 | Visite 14 gg | Mai visitate 49 gg |
|---|---|---|---|---|---|---|
| visa-refusal-rates | 153 | 608 | 0 | 0 | **226** | 38 |
| moved-to | 89 | 244 | 0 | 0 | 73 | 38 |
| ceremony-wait-times | 81 | **64** | **72** | **73** | 31 | 2 |
| uk-english-test | 61 | 142 | 26 | **50** | 45 | 3 |
| h1b-wage-level | 40 | 696 | 0 | 4 | 12 | 24 |
| es + pt | 42 | 218–228 | 2 | 5 | 8 | 20 |
| thailand-dtv-visa | 18 | 196 | 1 | 0 | 0 | 13 |
| study-in-italy | 15 | 311 | 0 | 2 | 39 | 1 |
| altre 10 sezioni | 78 | 135–799 | 2 | 6 | 18 | 50 |
| pagine singole | 32 | — | 0 | 0 | 34 | 13 |
| **Totale** | **609** | **326** | **103 (17 %)** | **140** | **486** | **202** |

Altri fatti:
- Il cuore è sano: i rifiuti dei visti hanno 608 parole proprie di mediana e fanno il 47 % delle visite.
- Le pagine deboli stanno in due famiglie: cerimonie (72 su 81) e test d'inglese (26 su 61, 50 simili).
- 33 pagine hanno lo script AdSense e somiglianza ≥ 0,6 (23 test d'inglese). Su BYF questo criterio è a zero, su Visa no.
- Affiliazioni su 337 pagine (55 %): SafetyWing su 334, Wise su 115. 115 di queste pagine non hanno mai avuto una visita.
- La home elenca 24 argomenti: reddito, rifiuti, trasferimenti, test d'inglese, DTV, OPT, Messico, borse di studio, H-1B, cerimonie australiane, infermieri. Stessa domanda di Google sul «focus».
- Pagine di fiducia: About (1.988 parole), How it works (3.045), Contact, Privacy. Buone.
- Link rotti: 0. 404 vero. ads.txt giusto.
- Il 3/12 ci sono state 19 pagine viste su indirizzi H-1B che non esistono (`/h1b-wage-level/tutors/san-jose-ca/` e simili). Il calcolatore non li produce: qualcuno li ha provati a mano o li ha inventati un assistente. Nessuna azione.

### 6.2 Serve il taglio forte? No, medio

- Mediana 326 parole proprie; 417 pagine forti su 609 fanno l'85 % delle visite.
- Le sezioni senza visite (DTV, pt, Australia, Germania, insegnare inglese, H-1B) **non sono deboli**: sono nate a novembre e Google ha smesso di mostrare il sito il 17/11. «Zero visite» qui non è un verdetto. Non le cancello.
- Vanno però tolte le 660 pagine morte fuori indice e sistemate le due famiglie a modello.

### 6.3 Azioni (in ordine di effetto)

| # | Che cosa non va | Che cosa cambiare | Lavoro | Effetto atteso | Rischio |
|---|---|---|---|---|---|
| V1 | 700 pagine `noindex` vive; 660 mai visitate; 5.636 link da 399 pagine in indice; 26 dalla home | Non generare più le 660. Rinvio 301 all'indice della sezione dove c'è la stessa riga (moved-to 263, h1b 118, cerimonie 92, top-university 70…). Togliere i link. Le 12 schede `country/` fuori dalla home finché non hanno testo | 3 ore | Grande su AdSense | Quasi nullo: 54 visite in 49 gg su 40 pagine; le 2 con almeno 3 visite tornano in indice |
| V2 | Cerimonie: 72 pagine su 81 con meno di 100 parole proprie, 73 simili | Tenere l'indice (tabella di tutti i council) e le 33 pagine con ≥ 3 visite in 49 gg. Le altre 48: 301 all'indice. Sulle 33: aggiungere le date delle prossime cerimonie dalla pagina del council, lette a mano, 5 a settimana partendo dalle più viste | 2 ore + 6 ore di letture | Medio-grande: le pagine deboli in indice scendono da 103 a circa 41 (con V3) | Fino a 9 visite in 14 gg |
| V3 | Test d'inglese: 50 pagine su 61 simili ≥ 0,6 | Il testo uguale (livelli per tipo di visto, chi è esentato) va una volta sola nell'indice, con un link. Sulla pagina del Paese restano i centri, gli indirizzi, i gestori. Le 16 pagine deboli con meno di 3 visite: 301 all'indice. Via lo script dove la somiglianza resta ≥ 0,6 | 2,5 ore | Medio | Basso: il contenuto utile (i centri) resta |
| V4 | Tetti 30 % e 60 % nel controllo 44 di `verifica.py`; «ogni pagina con 1 visita resta»; «i link restano» | Sostituire con una regola sola: non esce mai una pagina forte o con ≥ 3 visite in 49 gg; nessun link da pagine in indice verso pagine uscite | 1 ora | Permette V1–V3 | Nullo |
| V5 | Affiliazioni sul 55 % delle pagine, 115 su pagine mai visitate | Tenere il riquadro solo dove il prodotto c'entra con la pagina (assicurazione sui visti che la chiedono, Wise sui trasferimenti con ≥ 3 visite). Obiettivo: sotto il 30 % | 1 ora | Medio su AdSense | Nessun incasso finora |
| V6 | Esperimento fermo fino al 28/12: 36 pagine di controllo senza il formato | Chiuderlo ora. Il risultato c'è già (155 contro 63 visite). Formato anche sulle 36 | 0,5 ore | +9–17 visite a settimana (stima del piano ChatGPT) | Si perde il verdetto «pulito» |
| V7 | Home con 24 argomenti | Raggruppare in 4 blocchi: quanto reddito serve; rifiuti dei visti; dopo l'arrivo (test, cerimonie, trasferimenti); studio e lavoro | 1,5 ore | Medio | Basso |
| V8 | In Search Console 0 sitemap inviate (4/12) | Massimiliano invia `sitemap.xml` | 2 minuti | Google rilegge prima il sito pulito | Nullo |
| V9 | Link nel piè di pagina verso 3 siti della rete | Toglierli | 0,2 ore | Piccolo (ipotesi) | Nullo |

Da non rifare: «Updated on», `dateModified` e «Key figures» su 53 pagine dei rifiuti, sui test d'inglese e sulle cerimonie (in corso). Nota: 48 pagine delle cerimonie su cui il costruttore lavora verrebbero unite da V2. Se il lavoro è già fatto, non è perso: le cifre chiave passano nella tabella dell'indice.

---

## 7. EsameB1

Stato: «Getting ready» dall'8/11, 27 giorni. 218 pagine in indice, 210 con lo script, 530 visite a settimana, vende il libro.

### 7.1 Che cosa vede un revisore

| Sezione | Pagine | Parole proprie (mediana) | Sotto 100 | Sotto 200 | Visite 14 gg | Google 14 gg |
|---|---|---|---|---|---|---|
| esempi | 17 | 677 | 0 | 0 | **485** | 5 |
| citta | 81 | 187 | 0 | 48 | 197 | **108** |
| cittadinanza (Prefetture) | 31 | 218 | 1 | 10 | 24 | 9 |
| en / uk / ro | 38 | 436–702 | 0 | 1 | 35 | 12 |
| cpia | 13 | 176 | 0 | 8 | 3 | 0 |
| guide e pagine singole | 38 | 276–4.239 | 0 | 0 | 210 | 30 |
| **Totale** | **218** | **249** | **1** | **67** | **954** | **164** |

- Nessuna pagina con lo script sotto 100 parole proprie. 4 pagine simili ≥ 0,6 (2 CPIA, C1 e C2).
- 7 pagine fanno il 50 % delle visite; 29 l'80 %.
- Chi siamo, Come lavoriamo, Contatti, Privacy: presenti e curati. Link rotti 0.
- **Punto debole:** le 81 pagine città sono il 37 % dell'indice. Mediana 1.354 parole, di cui 187 proprie: le date sono uguali in tutta Italia e si ripetono su ogni pagina. 77 hanno il riquadro italki + ricerca libri su Amazon. Somiglianza 0,5–0,6.
- **Precedente da non dimenticare:** l'11/11 il vecchio indirizzo esameb1.netlify.app è stato giudicato «Low value content» (cruscotto, nota del 12/11). Il sito è stato corretto il 13/11, ma un rifiuto resta possibile.
- I 27 giorni: Google scrive «in some cases 2-4 weeks». Le 4 settimane scadono il 6/12. BYF ha avuto il verdetto dopo 15 giorni, Visa dopo 26.

### 7.2 Azioni

| # | Che cosa | Lavoro | Effetto atteso | Rischio |
|---|---|---|---|---|
| E1 | Massimiliano: foto di AdSense → Home (elenco compiti) e della scheda del sito. Se c'è un compito aperto (pagamenti, verifica dell'indirizzo o dell'identità), chiuderlo. Non togliere il sito dalla lista | 10 minuti | Può sbloccare la revisione | Nullo |
| E2 | Via italki e la ricerca libri Amazon dalle pagine città (resta il riquadro del libro proprio, che non è affiliazione). Affiliazioni dal 48 % al 12 % delle pagine | 0,5 ore | Medio: toglie il motivo «affiliate… minor part» | Nessun incasso da questi link finora |
| E3 | Pubblicare ora le 6 pagine «esempi ufficiali» (CILS B2, CELI 3, PLIDA B2, CILS A2, CELI 1, PLIDA A2), previste per il 28/12 | 6 ore | +10–40 visite a settimana (stima del piano ChatGPT): gli esempi fanno il 51 % delle visite | Basso: pagine scritte a mano |
| E4 | Chiudere l'esperimento: formato «citabile» anche su `/esempi/plida/`, `/b2/`, `/a2/` | 0,5 ore | +7–25 a settimana | Si perde il verdetto «pulito» |
| E5 | Piè di pagina: via il link a Italy Strikes | 0,1 ore | Piccolo | Nullo |
| E6 | **Solo se arriva un rifiuto:** pagine città. Blocco date ridotto a «prossima data + scadenza + link al calendario»; unire in pagine di provincia le 23 città con meno di 200 parole proprie e al massimo 2 visite in 49 gg | 5 ore | Medio | Medio: le città sono le pagine che Google premia. Per questo non prima |

Non tocco la struttura di EsameB1 adesso: è il sito che Google mostra ancora e gli esami di febbraio (10–18/2, iscrizioni CILS entro il 18/1) porteranno ricerche da gennaio.

---

## 8. Che cosa deve essere vero prima di chiedere la revisione

Misura rifatta sul sito online, con un client semplice, da chi non ha fatto il lavoro.

| N. | Criterio | BYF | Visa |
|---|---|---|---|
| 1 | Nessuna pagina `noindex` raggiungibile con un link (salvo privacy e 404) | oggi 658 | oggi 700 |
| 2 | 0 pagine con lo script e meno di 100 parole proprie **fuori dalle citazioni** | oggi 108 | oggi 3 |
| 3 | 0 pagine con lo script e somiglianza ≥ 0,6 | oggi 0 | oggi 33 |
| 4 | Pagine deboli sotto il 25 % delle pagine online, tutte senza script e senza affiliazioni | oggi 71 % | oggi 17 % |
| 5 | Affiliazioni su meno del 30 % delle pagine; nessuna sotto 200 parole proprie | oggi 59 % | oggi 55 % |
| 6 | Le 20 pagine più viste: forti, oppure senza script | 9 deboli, senza script | 0 deboli |
| 7 | Home con i numeri veri del sito dopo il taglio | da rifare | da rifare |
| 8 | 0 link interni rotti; vecchi indirizzi → 301 → 200 in un salto; sitemap = pagine online | da ricontrollare | da ricontrollare |
| 9 | Privacy, About, Contatti, ads.txt | sì | sì |
| 10 | Messaggio di consenso visibile da un Paese UE (finestra anonima) | Massimiliano | Massimiliano |

Tolgo dalla lista due criteri nostri: «14 giorni senza pubblicazioni» e «20 pagine su 30 indicizzate con impressioni ogni giorno». Google non li chiede e non lega l'approvazione all'indicizzazione.

---

## 9. Calendario

| Data | Che cosa | Chi |
|---|---|---|
| Sab 5/12 | Foto AdSense (Home, Sites, motivo di Visa). I due costruttori finiscono | Massimiliano; costruttori |
| Dom 6 – lun 7/12 | BYF: B1–B6, B9–B11 costruiti, revisione indipendente, **una pubblicazione** | costruttore + revisore |
| Lun 7 – mar 8/12 | Visa: V1–V7, V9, revisione, **una pubblicazione**. EsameB1: E2, E4, E5 | costruttore + revisore |
| Mar 8/12 | Sitemap in Search Console (Visa e BYF). IndexNow sui due siti | Massimiliano; automatico |
| Mer 9/12 | Controllo dal vivo con la lista del punto 8. Messaggio di consenso | revisore; Massimiliano |
| **Gio 10/12** | **Richiesta di revisione AdSense per Visa** | Massimiliano |
| Gio 10 – ven 11/12 | BYF: B7, B8 (indici di servizio, liquidi). EsameB1: E3 | costruttore |
| **Sab 12/12** | **Richiesta di revisione AdSense per BYF** | Massimiliano |
| Lun 14/12 | Misura: visite per fonte; foto di Search Console (impressioni a 7 giorni, rapporto Pagine) | automatico; Massimiliano |
| Dom 20/12 | EsameB1 ancora «Getting ready» (6 settimane)? Nuova foto della Home di AdSense | Massimiliano |
| 7 giorni dopo la fine dell'aggiornamento di dicembre | Confronto delle impressioni con la settimana prima dell'inizio | — |
| Lun 28/12 | Secondo giro: arricchire o unire le deboli rimaste, in ordine di visite | — |

Crediti Netlify: 3 pubblicazioni grosse (una per sito) più 2 piccole. Solo sui tre siti che possono guadagnare.

Se una richiesta viene respinta: leggere il motivo, correggere **quel** motivo, una sola nuova richiesta. Mai due richieste a vuoto.

---

## 10. Limiti interni: quali tolgo e quali tengo

**Tolgo (non sono regole di Google):**
- Fermo delle pubblicazioni fino al 9–10/12.
- Tetti del controllo 44: uscite ≤ 30 %, fuori indice ≤ 60 %.
- «Ogni pagina con almeno 1 visita resta in indice»: 1–2 visite in 7 settimane sono rumore. Soglia nuova: 3.
- «Tutti i link interni verso le pagine uscite restano» (Visa) e i 1.749 link lasciati su BYF.
- «Solo `noindex`; unioni e cancellazioni non prima del 23/12».
- «Il secondo gruppo dei passaporti aspetta le esportazioni di Search Console».
- «Le famiglie scritte a mano restano comunque» (liquidi senza visite).
- «Nuova richiesta AdSense non prima del 16–17/12 (BYF) e del 24/12 (Visa)».
- Esperimenti fermi fino al 28/12 su Visa (36 pagine) ed EsameB1 (3 pagine, niente pagine nuove B2 e A2).
- Misura delle parole proprie che conta le citazioni come testo nostro.

**Tengo (hanno una fonte o sono limiti di Massimiliano):**
- Niente sezioni nuove e niente pagine in massa su BYF e Visa: è il profilo che Google chiama «scaled content».
- Senza fonte ufficiale non si scrive.
- Nessun cambio di indirizzo per le pagine che restano; i 301 dai vecchi domini restano almeno un anno.
- `lastmod` e date cambiano solo se cambia il contenuto («changing the date of pages to make them seem fresh»: Google lo cita tra i segnali negativi).
- EsameB1 non si toglie e non si rimette in AdSense.
- Niente autori, recensioni o titoli finti; niente email a freddo; niente social; niente spese senza sì; nessun aggiramento dei blocchi.

---

## 11. Pagina «Chi siamo» con una persona vera

- Google non la chiede per AdSense. Per la Ricerca scrive: «Is it self-evident to your visitors who authored your content?».
- Oggi i tre siti dicono «run from Italy by one person… named in the privacy notice». Il nome di Massimiliano è già nelle tre informative privacy, come titolare dei dati.
- Giudizio: effetto piccolo sull'approvazione, utile sulla fiducia nel tempo. Più utile su EsameB1, dove il libro in vendita porta già il suo nome su Amazon.
- **Non lo faccio senza il suo sì.** Se dice sì, servono da lui: (1) il permesso di scrivere il nome nella pagina Chi siamo; (2) tre o quattro frasi vere su chi è e perché ha fatto il sito (fotografo, vive in Italia, raccoglie dati da fonti ufficiali, non è avvocato né consulente); (3) per EsameB1, la frase «autore del libro…»; (4) una foto, solo se vuole. Niente indirizzo, telefono o codici fiscali. Niente titoli che non ha.

---

## 12. Altre leve per le visite (dopo i tagli)

| Leva | Dato | Effetto | Nota |
|---|---|---|---|
| ChatGPT: pagine nuove dello stesso tipo delle vincenti, **solo su EsameB1** | `/esempi/` 485 visite in 14 gg | +10–40 a settimana | E3 |
| Formato «citabile» sulle pagine di controllo | Visa 155 contro 63 | +16–42 a settimana sui due siti | V6, E4 |
| Bing | Domini nuovi importati il 4/12, IndexNow inviato | Da misurare il 14/12: oggi Bing manda 50 visite in 14 gg a EsameB1, 3 a Visa, 3 a BYF | Nessun lavoro in più |
| Dati scaricabili con licenza (CSV dei rifiuti, già online) in un archivio pubblico di dati con link al sito | Nessun dato nostro | Piccolo, lento. **Ipotesi** | Serve il sì di Massimiliano: è una pubblicazione fuori dai siti |
| Stagione degli esami | Febbraio 2027 | EsameB1 sale da gennaio senza lavoro | Tenere date e sedi aggiornate |

Che cosa non propongo: pagine nuove su BYF e Visa, altri siti, scambi di link, testi scritti per allungare. Google: «Are you writing to a particular word count…? (No, we don't.)»

---

## 13. Quanto vale, detto chiaro

- Con le visite di oggi (circa 1.035 a settimana sui tre siti, circa 4.400 al mese) e la pubblicità solo sulle pagine forti, AdSense rende pochi euro al mese per sito. **Stima mia**, non un dato: tra 10 e 35 € al mese in tutto.
- Il valore dell'approvazione è un altro: da quel giorno ogni visita in più rende, e il conto AdSense ha un sito attivo.
- Le visite da Google non tornano con un'azione sola. Google scrive «several months». Il taglio prima dell'aggiornamento di dicembre è la mossa con più probabilità di accorciare i tempi; non è una garanzia («there's no guarantee»).

## 14. Cosa non so

- Quali pagine guarda il revisore AdSense e se tiene conto del `noindex`.
- Il motivo esatto del rifiuto di Visa (va letto in Sites).
- Perché EsameB1 è ancora «Getting ready» dopo 27 giorni.
- Se il messaggio di consenso compare davvero (va visto da una finestra anonima).
- Lo stato dell'indice in Search Console dopo il 4/12: da qui non si vede.
- Come reagisce ChatGPT ai rinvii 301 verso gli indici.
- Quando parte l'aggiornamento di dicembre.
- Le soglie (100 e 200 parole, 0,6, 3 visite, 25 %, 30 %) sono mie. Google non dà numeri.

## 15. Dove stanno i calcoli

Cartella temporanea della sessione (si può perdere a un riavvio): `/tmp/claude-0/-home-user-copertine-libri/a4fa9633-2b6d-5231-b485-6055a7ae062b/scratchpad/`. Dentro: `scripts/` (misura, visite, fonti, link, simulazione dei tagli), `misura_r.json` (una riga per pagina in indice: parole, parole proprie fuori citazione, somiglianza, script, affiliazioni, visite a 14 e 49 giorni, fonti), `visite_giorni.json`, `refs14.json`, `google/` (le pagine di Google lette, in testo).
