# Piano anti-errore della rete di siti (dal 29/12/2026)

Richiesta di Massimiliano (29/12/2026): «fai un piano per i controlli anti errori per il futuro», «non devi più sbagliare», «devi seguire una strategia precisa», «scrivi tutto quello che hai imparato dagli errori e ogni volta segui il piano, controlla tutto ogni volta fino a che serve».

**Questo piano vale per ogni lavoro su ogni sito, senza eccezioni.** Prima di toccare un sito si rilegge questa pagina. Un passo saltato vale come un errore.

## 1. Gli errori fatti, la causa e la regola che li impedisce

| # | Errore | Causa vera | Regola fissa | Controllo automatico |
|---|---|---|---|---|
| 1 | Visa ed EsameB1: pagine fatte con lo stesso stampo; testo aggiunto per arrivare alle soglie (Bologna, prose «confronto/storia/contesto» di Visa) | Misuravo le «parole proprie» contando come proprie le frasi uguali con un numero diverso, e il generatore aggiungeva testo fino a passare la soglia | Mai testo scritto per arrivare a un numero. Una pagina che non ha abbastanza da dire si unisce a un'altra, non si allunga | `qualita.py contenuto`: cifre mascherate; una pagina nuova sotto 250 parole proprie o uguale > 0,6 a un'altra è bloccata; il lotto non può far salire pagine deboli o coppie stampo |
| 2 | Correzione dei rinvii dei 3 siti scritta il 27/12 e mai pubblicata: indirizzi di ramo a 200 per due settimane | Consideravo «fatto» un lavoro scritto, non uno verificato online | Un lavoro è fatto solo quando il controllo online passa. Mai dire «fatto» prima | `qualita.py live` dopo ogni pubblicazione: sitemap, canonical, vecchio indirizzo, ramo, pagine tolte |
| 3 | Rinvii in due salti, o verso la pagina sbagliata (Bari → /cittadinanza/) | Regole relative scattavano prima di quelle dell'host; nessun controllo pagina per pagina | Pagina tolta → UN solo 301 verso la pagina più vicina per argomento, da ogni indirizzo (dominio, vecchio netlify.app, ramo) | `qualita.py live` prova vecchio indirizzo e ramo su pagine vive e tolte |
| 4 | Cifre sbagliate: «19 domande» invece di 24, frase falsa sui prezzi, Austria 2027 non aggiornata, fonte di Boston morta | Cifre scritte nel codice o prese dal campo sbagliato; fonti non rilette | Ogni cifra viene dai dati con la sua fonte; un numero che compare su più pagine ha un controllo che lo confronta con la pagina che lo genera; ogni fonte ha una data di lettura vera | `verifica.py` di ogni sito (es. EsameB1: domande = voci della prova); revisione indipendente rilegge almeno 10 cifre sulle fonti |
| 5 | Date che scadono: tabella delle scadenze di Payroll scritta a mano, cifre 2027 di PagaCCNL, amnistia QLD, «prossima data» passata | Date scritte a mano nel codice; nessuna prova del sito «nel futuro» | Nessuna data scritta a mano: le date si calcolano dai dati. Ogni 1° del mese si costruisce ogni sito con la data a +30 giorni e si guarda cosa scade | `qualita.py contenuto` blocca una data passata presentata come prossima; prova mensile (sezione 4) |
| 6 | Pagine pubblicate che non hanno portato niente (15/12: 9 pagine EsameB1 con 0 visite da Google) | Pubblicavo per fare, senza domanda misurata e senza controllo dopo | Una pagina nuova solo con ricerca misurata (volume) e un posto chiaro nel sito; controllo a 14 giorni; a 0 impressioni dopo 60 giorni si unisce o si toglie | Voce in DA-PUBBLICARE con obiettivo, numero di partenza e data del controllo; promemoria programmato |
| 7 | Troppi cambi di struttura (Visa 1.310 → 312 pagine in 22 giorni, sezioni RO/UK aperte e chiuse) | Reagivo a ogni calo con un altro cambio | Un solo lotto di qualità per sito, poi struttura ferma per 8-12 settimane. Massimo 1 pubblicazione per sito al giorno | Regola in REGOLE-FISSE; data di fermo scritta in DA-PUBBLICARE |
| 8 | Dati strutturati usati male (FAQPage su centinaia di pagine, EducationEvent, Offer) | Seguivo vecchie abitudini SEO | Solo dati strutturati veri e utili (WebPage, Organization, BreadcrumbList). Niente FAQPage | `qualita.py contenuto` blocca nuovi FAQPage |
| 9 | I miei controlli dicevano «tutto a posto» mentre i problemi c'erano | Controllavo il mio lavoro con le mie misure | Ogni lotto passa da un revisore indipendente a cui si dà il codice e il sito, non la mia conclusione. Si pubblica solo con voto ≥ 8,5 e nessun difetto bloccante | Voce di revisione in DA-PUBBLICARE con voto |
| 10 | Frasi sulla pagina non vere («ogni pubblicazione passa da questi controlli»), nome dell'autore proposto | Scrivevo promesse sul metodo senza che nulla le garantisse | Sulle pagine solo affermazioni che sono vere oggi. Nessun nome di persona: firma solo il nome del sito | Revisione indipendente |
| 11 | Settimane per trovare la causa del crollo di EsameB1 (aggiornamento principale di Google di novembre) | Cambiavo il sito prima di capire la causa | In caso di calo, prima la diagnosi (sezione 5), poi un solo intervento | Protocollo della sezione 5 |
| 12 | Crediti Netlify spesi in pubblicazioni inutili | Pubblicazioni piccole e frequenti | Pubblicare a lotti, solo con un guadagno atteso scritto prima | Regola PUBBLICAZIONI E CREDITI in REGOLE-FISSE |
| 13 | Fonti vecchie mostrate come fresche (piè di pagina «controllato l'11 novembre» su tutte le pagine; BYF «not re-checked since 5 November») | Data globale invece della data vera di ogni fonte | Mai una data nel piè di pagina. Ogni fonte con la sua data; le fonti bloccate (403) si dicono non rilette | Rilettura mensile delle fonti (sezione 4) |

## 2. La sequenza fissa per ogni lavoro su un sito (ogni volta, in quest'ordine)

**A. Prima di iniziare**
1. Rileggere questa pagina e le ultime voci di `DA-PUBBLICARE.md` del sito.
2. Scrivere in DA-PUBBLICARE: cosa cambia, perché (con un numero: visite, impressioni, ricerche), obiettivo, numero di partenza, data del controllo.
3. Se è una pagina nuova: volume di ricerca misurato e pagina che la ospita. Senza, non si fa.

**B. Costruzione**
4. Cifre e date solo dai dati, con fonte letta con il client semplice. Fonte bloccata = non usata.
5. Niente testo per arrivare a una soglia, niente stampo ripetuto, niente FAQPage, niente nome di persona.

**C. Controlli in locale (tutti devono dare 0 errori)**
6. `genera.py` e `verifica.py` del sito.
7. `python3 studio-business/strumenti/monetizzazione.py verifica <sito>`.
8. `python3 studio-business/strumenti/qualita.py contenuto <sito>`.
9. Foto delle pagine cambiate a 390 e 1280 px: niente scorrimento orizzontale, niente errori.

**D. Revisione indipendente**
10. Revisore con il codice e il sito, non la mia conclusione. Voto ≥ 8,5 e 0 difetti bloccanti; se corregge qualcosa, seconda revisione.

**E. Pubblicazione**
11. Commit con percorsi espliciti; prima del commit: niente chiave seodata, niente dati personali nel diff.
12. Push sul ramo.

**F. Dopo la pubblicazione (il lavoro non è finito finché questi non passano)**
13. Attendere il deploy, poi `python3 studio-business/strumenti/qualita.py live <sito>`: 0 errori.
14. Aprire online le pagine cambiate e le pagine tolte (rinvio in un salto).
15. IndexNow per l'host.
16. `python3 studio-business/strumenti/qualita.py contenuto <sito> --salva` (nuova base).
17. In DA-PUBBLICARE: «Pubblicato il …» con i numeri del controllo online. Solo adesso si scrive a Massimiliano «fatto».

**G. Controllo dell'effetto**
18. Alla data scritta (14 giorni): visite e impressioni delle pagine cambiate contro il numero di partenza. Se non serve, si toglie o si unisce. Esito scritto in DA-PUBBLICARE.

## 3. Cosa non si fa mai
- Dire «fatto» prima del controllo online.
- Pubblicare senza revisione indipendente o con un controllo in errore.
- Scrivere una cifra o una data a mano nel codice.
- Allungare una pagina per passare un controllo.
- Cambiare la struttura di un sito fermo prima della sua data di controllo.
- Aggirare un blocco (403, anti-bot, certificato) di una fonte.

## 4. Controlli a calendario
- **Ogni lunedì:** `qualita.py live` sui 5 siti + `salute.py`. Ogni errore si corregge in giornata.
- **Ogni 1° del mese:** costruire ogni sito con la data a +30 giorni (dove il generatore lo permette, in una copia fuori dal repository) e leggere le date che scadono; rileggere le fonti con data più vecchia di 30 giorni; segnare non rilette quelle bloccate.
- **A ogni voce di DA-PUBBLICARE:** controllo dell'effetto alla data scritta.

## 5. Protocollo in caso di calo di visite
Entro 24 ore, in quest'ordine, prima di cambiare qualsiasi cosa:
1. Calendario degli aggiornamenti di Google (Search Central Status, Search Engine Roundtable).
2. Search Console: azioni manuali, problemi di sicurezza, pagine indicizzate.
3. `qualita.py live` e `salute.py` sul sito.
4. Quali pagine hanno perso (GoatCounter, Google per pagina, prima e dopo).
5. Solo allora: una causa scritta, un intervento, una data di controllo.
