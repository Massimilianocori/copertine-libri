# Before You Fly – controlli prima della pubblicazione

Data: 10 ottobre 2026 (rifatti dopo le correzioni della revisione indipendente). Comandi (dalla radice del repository):

```
python3 -I beforeyoufly/raccolta/passaporti.py     # 226 pagine FCDO -> dati/passaporti.json
python3 -I beforeyoufly/raccolta/eesetias.py       # frasi ufficiali EES/ETIAS -> dati/ees_etias.json
python3 -I beforeyoufly/raccolta/liquidi.py   # ricontrollo delle frasi citate per i liquidi (client semplice, nessun browser)
python3 beforeyoufly/genera.py                     # sito in beforeyoufly/sito/
python3 beforeyoufly/verifica.py                   # i controlli qui sotto (esce con 1 se qualcosa non va)
```

## Risultato

| Controllo | Esito |
|---|---|
| Raccolta passaporti | 226 pagine su 226 lette dalla GOV.UK Content API, 0 errori; 213 regole automatiche, 13 da leggere sulla frase ufficiale |
| Raccolta EES/ETIAS | 8/8 frasi della Commissione e 8/8 frasi GOV.UK trovate parola per parola |
| Ricontrollo liquidi (con browser) | 41 pagine (38 aeroporti, 2 nazionali, FAQ Finavia): tutte le frasi citate presenti. Porto è tornata vuota una volta (pagina JavaScript) ed è stata riletta: frasi presenti. Ora lo script riprova da solo |
| Correzioni della revisione indipendente | tutte (vedi NOTE.md, ultima sezione) |
| Generatore | 272 pagine indicizzabili + 404: 225 paesi, 38 aeroporti, 2 regole nazionali, EES/ETIAS, indici e pagine di servizio |
| 1. Casi del passaporto calcolati a mano (sotto) | 33 su 33 (esito e data minima); nessun esito verde con passaporto che scade prima della partenza |
| 2. Motore JS (lo stesso delle pagine) contro Python | 0 differenze su 3.000 casi casuali (date anche impossibili come partenza prima dell'arrivo) + i 33 casi |
| 3. Link interni | 273 pagine, 0 link rotti (la 404 usa link assoluti) |
| 4. Fonti, date e citazioni | 225 pagine paese: link GOV.UK, data di aggiornamento della pagina FCDO, data del controllo, testo ufficiale completo, attribuzione OGL. 40 pagine liquidi: URL ufficiale, data del controllo, tutte le frasi citate (e la seconda fonte per FRA/MUC). EES/ETIAS: frasi, URL e date |
| 5. Struttura e contenuti | nessuna promessa di ricontrollo periodico nelle pagine; le 12 pagine senza controllo non lo promettono; Irlanda con la spiegazione FCDO; Gibilterra fuori dal gruppo Schengen;  meta Google in tutte le pagine, canonical in tutte tranne la 404 (noindex, link assoluti), sitemap = pagine indicizzabili, robots con sitemap, netlify.toml con `ignore`, nessuno script esterno |
| 6. Nomi di modelli o servizi di IA | nessuno (sito, dati, raccolta, note) |
| 7. Playwright, 375 px, tema chiaro e scuro | home, `passport-validity/spain/`, `liquids/`: nessuno scorrimento orizzontale, 0 errori in console; 7 prove riuscite: Spagna "no" con 1 giorno in meno e "sì" con 0 giorni di margine, etichette e nota Schengen, Colombia "no automatic check", Irlanda con il testo ufficiale intero (nessun taglio), Thailandia con passaporto che scade prima della partenza (riquadro rosso, nessun verde), Belize con l'avviso delle compagnie aeree nel risultato |

Le frasi dei liquidi sono state confrontate anche con le copie scaricate delle pagine (script di lavoro): 0 frasi mancanti.

## Casi del passaporto calcolati a mano

Regola applicata alla lettera. Mesi: stesso giorno N mesi dopo, ridotto all'ultimo giorno del mese se non esiste. "More than" = almeno un giorno dopo. "Duration of stay" = scadenza il giorno della partenza o dopo. "Less than 10 years before the date you arrive" = emissione dal giorno dopo la stessa data di 10 anni prima.

| # | Destinazione (regola FCDO) | Date (emissione / scadenza / arrivo / partenza) | Calcolo a mano | Atteso |
|---|---|---|---|---|
| 1 | Spagna (Schengen: emesso < 10 anni prima dell'arrivo; scadenza ≥ 3 mesi dopo l'uscita) | 1/3/2017 · 1/6/2027 · 1/11/2026 · 10/11/2026 | scadenza minima 10/2/2027; emissione minima 2/11/2016 | sì |
| 2 | Spagna | 1/11/2016 · 1/6/2027 · 1/11/2026 · 10/11/2026 | emesso esattamente 10 anni prima: non "less than" | **no** |
| 3 | Spagna | 2/11/2016 · … | emissione = minima | sì |
| 4 | Spagna | 1/1/2020 · 10/2/2027 · 1/11/2026 · 10/11/2026 | scadenza = minima (0 giorni di margine, avviso "Only just") | sì |
| 5 | Spagna | 1/1/2020 · 9/2/2027 · … | un giorno prima della minima | **no** |
| 6 | Thailandia (≥ 6 mesi dall'arrivo) | – · 28/2/2027 · 31/8/2026 · 14/9/2026 | 31/8 + 6 mesi = 28/2/2027 (fine mese) | sì |
| 7 | Thailandia | – · 28/2/2028 · 31/8/2027 · 14/9/2027 | 31/8/2027 + 6 mesi = 29/2/2028 (bisestile) | **no** |
| 8 | Belize (più di 3 mesi dall'arrivo) | – · 1/3/2027 · 1/12/2026 · 10/12/2026 | 1/12 + 3 mesi = 1/3; "more than" → minima 2/3/2027 | **no** |
| 9 | Belize | – · 2/3/2027 · … | = minima | sì |
| 10 | USA (durata del soggiorno) | – · 20/12/2026 · 1/12/2026 · 20/12/2026 | scade il giorno della partenza | sì |
| 11 | USA | – · 19/12/2026 · 1/12/2026 · 20/12/2026 | scade il giorno prima (anche avviso "scade prima della partenza") | **no** |
| 12 | Cile (scadenza dopo il giorno di uscita) | – · 20/12/2026 · 1/12/2026 · 20/12/2026 | minima 21/12/2026 | **no** |
| 13 | Costa Rica (≥ 1 giorno dopo l'uscita) | – · 21/12/2026 · 1/12/2026 · 20/12/2026 | minima 21/12/2026 | sì |
| 14 | Turchia (≥ 150 giorni dall'arrivo) | – · 9/3/2027 · 10/10/2026 · 20/10/2026 | 21 (ott) + 30 + 31 + 31 + 28 + 9 = 150 → 9/3/2027 | sì |
| 15 | Turchia | – · 8/3/2027 · … | un giorno prima | **no** |
| 16 | Cuba (≥ 6 mesi dall'arrivo e 3 mesi dopo la partenza) | – · 1/6/2027 · 1/11/2026 · 15/3/2027 | minime 1/5/2027 e 15/6/2027: la seconda non è rispettata | **no** |
| 17 | Cuba | – · 15/6/2027 · … | entrambe rispettate | sì |
| 18 | Hong Kong (≥ 1 mese dopo l'uscita) | – · 28/2/2027 · 20/1/2027 · 31/1/2027 | 31/1 + 1 mese = 28/2/2027 | sì |
| 19 | Israele (≥ 90 giorni dall'arrivo) | – · 1/3/2027 · 1/12/2026 · 8/12/2026 | 30 + 31 + 28 + 1 = 90 → 1/3/2027 | sì |
| 20 | Bosnia (emesso < 10 anni; ≥ 90 giorni dopo l'uscita) | 5/5/2019 · 18/1/2027 · 13/10/2026 · 20/10/2026 | 11 + 30 + 31 + 18 = 90 → 18/1/2027; emissione minima 14/10/2016 | sì |
| 21 | Gibilterra (emesso negli ultimi 10 anni; ≥ 3 mesi dopo l'uscita) | 28/2/2018 · 1/1/2029 · 29/2/2028 · 5/3/2028 | 29/2/2028 − 10 anni = 28/2/2018 (non esiste il 29) → minima 1/3/2018 | **no** |
| 22 | Gibilterra | 1/3/2018 · … | = minima; scadenza minima 5/6/2028 | sì |
| 23 | Maldive (≥ 1 mese dall'arrivo) | – · 5/12/2026 · 1/11/2026 · 15/12/2026 | minima 1/12/2026 rispettata, ma il passaporto scade prima della partenza: riquadro rosso | **no** |
| 24 | Colombia (frase con "However … recommend") | qualsiasi | nessun calcolo, si mostra la frase | da leggere |
| 25 | Spagna senza data di emissione | – · 1/1/2030 · 1/11/2026 · 10/11/2026 | serve la data di emissione | errore "issue" |
| 26 | Thailandia, partenza prima dell'arrivo | – · 1/1/2030 · 10/11/2026 · 1/11/2026 | date impossibili | errore "order" |
| 27 | Singapore (6 mesi dall'arrivo) | – · 30/9/2026 · 31/3/2026 · 5/4/2026 | 31/3 + 6 mesi = 30/9/2026 | sì |
| 28 | Thailandia (6 mesi dall'arrivo), soggiorno lungo | – · 10/4/2027 · 10/10/2026 · 1/5/2027 | minima 10/4/2027 rispettata, ma scade prima della partenza | **no** (rosso) |
| 29 | Thailandia | – · 1/5/2027 · 10/10/2026 · 1/5/2027 | scade il giorno della partenza: non prima | sì |
| 30 | Turchia (150 giorni dall'arrivo) | – · 20/3/2027 · 10/10/2026 · 1/4/2027 | minima 9/3/2027 rispettata, scade prima della partenza | **no** (rosso) |
| 31 | Israele (90 giorni dall'arrivo) | – · 5/3/2027 · 1/12/2026 · 10/3/2027 | minima 1/3/2027 rispettata, scade prima della partenza | **no** (rosso) |
| 32 | Kazakistan (30 giorni dall'arrivo) | – · 10/12/2026 · 1/11/2026 · 20/12/2026 | minima 1/12/2026 rispettata, scade prima della partenza | **no** (rosso) |
| 33 | Kazakistan | – · 21/12/2026 · 1/11/2026 · 20/12/2026 | scade dopo la partenza | sì |

## Da verificare a mano (Massimiliano o routine)

- Aprire 5 pagine paese a caso e confrontare il testo con la pagina GOV.UK "Entry requirements".
- Aprire le pagine di Francoforte e Monaco: le due frasi in contrasto sono ancora entrambe sul sito ufficiale?
- Aena (Spagna): se un aeroporto spagnolo pubblica una sua pagina con 2 litri, passa da "100 ml" a quella pagina.
- Dopo la pubblicazione: la 404 di Netlify, il modulo contatti (una prova) e Search Console.

## Controlli del 17 ottobre 2026 (liquidi e visti)

| Controllo | Esito |
|---|---|
| Raccolta passaporti e visti | 226 pagine su 226; validità invariata (213 automatiche, 13 da leggere); visti: 140 riassunti da schema, 82 solo citazione, 4 senza sezione (3 con pagina) |
| Ricontrollo liquidi (con browser) | 55 pagine (52 aeroporti, 2 nazionali, FAQ Finavia): frasi citate presenti |
| 8. Visti | ogni riassunto ricalcolato dallo schema, dentro i modelli fissi, numeri presenti nella frase FCDO; nessun riassunto senza schema |
| 9. Liquidi | risposta diretta coerente con la regola su 54 pagine; 130 risposte FAQ fatte solo di citazioni ufficiali intere (JSON-LD = testo visibile); collegamenti a tutti gli aeroporti dello stesso Paese |
| 10. Titoli e descrizioni | titoli ≤ 65 caratteri, descrizioni ≤ 160 in tutte le pagine |
| 7. Browser 375 px | 5 pagine × 2 temi (aggiunte `liquids/barcelona/` e `passport-validity/egypt/`): nessuno scorrimento orizzontale, 0 errori, FAQ e sezione visti visibili, riquadro dei visti apribile |

## Revisione indipendente del 17 ottobre 2026

| Controllo | Esito |
|---|---|
| Visti, confronto con la fonte | 226 pagine FCDO riscaricate; 140 riassunti letti contro la sezione intera: 16 corretti (5 tolti, 11 completati); restano 135 riassunti, 87 solo citazione |
| Liquidi, 14 aeroporti nuovi | pagine riaperte con Playwright: tutte le frasi citate presenti; Praga, Düsseldorf e Aena riletti e completati |
| verifica.py (anche browser 375 px) | TUTTO OK; schermate 375/1280 px chiaro/scuro di Barcellona, Schiphol, Zurigo, Spagna, Egitto: nessuno scorrimento orizzontale, 0 errori in console |

## Bagaglio a mano: casi dello strumento "Does my bag fit?" (18 ottobre 2026)

Provati nel browser da `verifica.py` (punto 7) e confrontati compagnia per compagnia con il Python (`genera.esito_compagnia`). Conteggi su 28 compagnie: gratis con ogni tariffa / solo alcune tariffe o a pagamento / troppo grande.

| Caso | Valori inseriti | Esito atteso |
|---|---|---|
| 1 | 40, 30, 20 cm | 21 / 7 / 0 (solo con alcune tariffe: Lufthansa, KLM, Air France, Pegasus, United, Air Canada, WestJet) |
| 2 | 20, 40, 30 cm (ruotata) | uguale al caso 1 |
| 3 | 55, 40, 20 cm | 6 / 11 / 11 |
| 4 | 30, 30, 30 cm (misure uguali) | 0 / 0 / 28 |
| 5 | 40.5, 30, 20 cm (decimale) | 15 / 13 / 0 (Ryanair, Wizz, Vueling passano a "solo alcune tariffe") |
| 6 | 45,5, 36, 20 cm (virgola) | 11 / 12 / 5 |
| 7 | 22, 14, 9 in | 10 / 4 / 14 (Delta: totale 45 in esatto, entra) |
| 8 | 22, 14, 9.5 in | 5 / 2 / 21 |
| 9 | 56, 45, 25 cm | 2 / 1 / 25 (gratis: Jet2.com, British Airways; a pagamento: easyJet) |
| 10 | 0, 30, 20 cm | messaggio d'errore, nessun risultato |

Pagine per misura (stessa funzione): 40x30x20 21/7/0 · 40x30x15 26/2/0 · 40x20x25 22/6/0 · 45x36x20 12/11/5 · 40x30x25 7/5/16 · 55x40x20 6/11/11 · 55x40x23 6/9/13 · 55x35x25 5/5/18 · 55x40x25 5/3/20 · 56x45x25 2/1/25.

**Aggiornamento del 19 novembre 2026 (40 compagnie, +12).** `verifica.py` ricalcola gli attesi dai dati a ogni giro; i conteggi sopra valgono per le 28 compagnie del 18/10. Con 40 compagnie: caso 1 (40x30x20 cm) 30 / 10 / 0 (solo con alcune tariffe: le 7 di prima più Condor, Air Transat, Porter) · caso 3 (55x40x20) 9 / 14 / 17 · caso 4 (30x30x30) 0 / 0 / 40 · caso 5 (40.5x30x20) 24 / 16 / 0 · caso 6 (45,5x36x20) 16 / 15 / 9 · caso 7 (22x14x9 in) 13 / 6 / 21 · caso 8 (22x14x9.5 in) 5 / 2 / 33 · caso 9 (56x45x25) 2 / 1 / 37 (invariato: Jet2.com, British Airways; easyJet). Pagine per misura: 40x30x20 30/10/0 · 40x30x15 37/3/0 (non gratis con ogni tariffa: United, WestJet, Air Transat) · 40x20x25 31/9/0 · 45x36x20 17/14/9 · 40x30x25 8/5/27 · 55x40x20 9/14/17 · 55x40x23 7/12/21 · 55x35x25 6/5/29 · 55x40x25 5/3/32 · 56x45x25 2/1/37. Le 87 frasi citate delle 12 compagnie nuove sono state ritrovate parola per parola sul testo delle 17 pagine ufficiali lette il 19/11 (copie in `raccolta/.cache/bagagli/`). `verifica.py`: TUTTO OK (12 avvisi, tutti di altre sezioni e già presenti); `monetizzazione.py verifica beforeyoufly`: 0 errori.

## Controlli del 21 ottobre 2026 (liquidi: titoli, FAQ a sei domande, 11 aeroporti nuovi)

| Controllo | Esito |
|---|---|
| Citazioni dei nuovi aeroporti (funzioni di `raccolta/liquidi.py`, diretta + browser) | 11 su 11: tutte le frasi presenti parola per parola (LCY, NCL, LPL, CWL letti nel browser; gli altri in diretta) |
| Generatore | 961 pagine indicizzabili + 404: 63 aeroporti + 2 regole nazionali |
| 9. Liquidi | risposta diretta e frase diretta su 65 pagine; 390 risposte FAQ: 264 blocchi di citazioni ufficiali intere (pagina dell'aeroporto o GOV.UK / Your Europe per il Paese giusto), 260 frasi nostre = regola + sintesi o modelli fissi senza numeri; JSON-LD = testo visibile; collegamenti tra aeroporti dello stesso Paese |
| 10. Titoli e descrizioni | titoli ≤ 65 (tutte le pagine liquidi tra 42 e 65 caratteri, forma con la regola salvo Berlino/Madeira/Arlanda/Schiphol/Canada con "100ml Limit" corto), descrizioni ≤ 160 |
| 14. Liquidi 21/10 | 311 blocchi FAQPage validi in tutto il sito; titolo e H1 con sigla, "liquid rules 2026", "hand luggage" e regola vera su 63 aeroporti; 11 aeroporti nuovi con dati, pagina e riga nell'indice; Birmingham, Glasgow, Belfast City esclusi con il motivo; riquadro liquidi in 28 pagine compagnie |
| 4. Fonti | 65 pagine liquidi: URL ufficiale, data del controllo, tutte le frasi citate |
| 7. Browser 375 px | 18 pagine × tema chiaro e scuro + 3 a 820 px: nessuno scorrimento orizzontale, 0 errori; Barcellona con risposta diretta e FAQ visibili |
| Schermate a 375 (chiaro/scuro) e 1280 px, pagina intera | indice liquidi, Heathrow, London City, Belfast International, Ryanair: nessuno scorrimento orizzontale, 0 errori in console (`scratchpad/byf-shot/`) |
| Esclusi riprovati | Birmingham 403 (anche nel browser, anche senza www); Glasgow controllo anti-robot sulla pagina sicurezza; Belfast City senza frase sui liquidi (sottopagine 404) |

Esito complessivo di `python3 beforeyoufly/verifica.py`: TUTTO OK (14 punti, 0 errori; browser compreso).

## Controlli del 5 novembre 2026 (liquidi: 37 aeroporti nuovi, riquadri di guadagno)

| Controllo | Esito |
|---|---|
| Lettura delle pagine ufficiali | 37 aeroporti + 2 seconde fonti, tutte HTTP 200 a una richiesta normale (nessun browser), frasi presenti parola per parola, impronta della zona citata salvata |
| `python3 -I beforeyoufly/raccolta/liquidi.py` (senza browser) | i 37 nuovi e le 2 seconde fonti [OK] con l'impronta ricalcolata; gli 11 Aena di prima [OK] anche con la lettura diretta; 18 pagine lette col browser in ottobre: «[SERVE IL BROWSER]» (da rilanciare con BYF_BROWSER=1 al ricontrollo mensile) |
| `python3 beforeyoufly/genera.py` | 1474 pagine indicizzabili + 404, 100 aeroporti + 2 regole nazionali |
| `python3 beforeyoufly/verifica.py --offline` | TUTTO OK; punto 30: 37/37 aeroporti nuovi, riquadro «Hire a car at» su 52 pagine di vacanza, «Where to stay» su 5, nessun riquadro sulle 28 pagine di partenza |
| Prove a mano del punto 30 | rel senza sponsored, senza target, senza riga di trasparenza, link DiscoverCars profondo, riquadro sopra la regola, DiscoverCars su Heathrow, link Stay22 scambiato, riquadro Stay22 senza etichetta: tutti errori |
| Prove a mano di `controlli()` | Heathrow nell'elenco del noleggio, Stay22 su Madrid con il link di Granada, aeroporto nuovo senza impronta: tutti errori |
| `python3 studio-business/strumenti/monetizzazione.py verifica beforeyoufly` | 0 errori |
| Browser (Playwright, 375 px, chiaro e scuro) | Barcellona, Corfù, Inverness: nessuno scorrimento orizzontale, 0 errori JavaScript |
| Correzioni della revisione del 5/11/2026 | 8 su 8 (NOTE.md); `genera.py`, `verifica.py --offline` TUTTO OK e `monetizzazione.py` 0 errori rifatti dopo le correzioni |

## Controlli del 19 novembre 2026 (power bank per compagnia: riquadro «Power banks» e indice `cabin-bags/power-banks/`)

| Controllo | Esito |
|---|---|
| Lettura delle pagine ufficiali (browser, stesso metodo di `bagagli.py` e `stiva.py`) | 35 pagine per 33 compagnie; 237 righe citate, tutte ritrovate parola per parola |
| `python3 -I beforeyoufly/raccolta/powerbank.py` (a lotti di 5 pagine, 7 lotti) | primo giro completo: finito, 35 pagine lette su 35 e copie riscritte; 12 falsi «[CAMBIATA?]» perché lo script cercava le righe di una citazione unite in una frase sola: corretto (riga per riga, come `verifica.py`). Secondo giro completo, circa 10 minuti: 34 pagine [OK], United non caricata (HTTP 0, «[DA CONTROLLARE A MANO]», esce con 1; la copia buona di poco prima resta). Da rilanciare: non è un cambio della pagina |
| `python3 -I beforeyoufly/raccolta/powerbank.py --domanda` | 210 richieste (40 compagnie × 5 frasi + 10 generali), `dati/powerbank_domanda.json` |
| `python3 beforeyoufly/genera.py` | 1.553 pagine indicizzabili + 404 (una in più: l'indice dei power bank) |
| `python3 beforeyoufly/verifica.py`, punto 39 | 33 pagine (28 con regola propria, 5 solo pagina generale), 237 righe mostrate e ritrovate nelle 35 copie rilette, 96 numeri dei riassunti nelle righe citate, 9 voci «non detto», frase misurata in 18 H2 e 13 descrizioni, indice 33 righe = dati, 7 escluse con il motivo, nessun link di affiliazione, interruttore Amazon vuoto: 0 errori |
| `python3 beforeyoufly/verifica.py` (tutto) | TUTTO OK (12 avvisi di altre sezioni, già presenti) |
| `python3 studio-business/strumenti/monetizzazione.py verifica beforeyoufly` | 0 errori |
| Browser 375 px (chiaro e scuro) e 1.280 px | indice, Ryanair, United, Air France: nessuno scorrimento orizzontale, 0 errori JavaScript; nelle schede del telefono l'etichetta della prima colonna non si ripete |
| Prove a mano del punto 39 (prima delle correzioni) | numero del riassunto non citato, cella dell'indice con un numero non citato, `uso_cod` incoerente: tutti errori |
