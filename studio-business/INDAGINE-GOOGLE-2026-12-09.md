# Indagine sul calo delle visite da Google (9/12/2026)

Siti: EsameB1 (esameb1.eu) e Before You Fly (before-you-fly.com, «BYF»). Visa Income solo come confronto.
Nessuna modifica ai siti, nessuna pubblicazione: questo file è solo un rapporto.

Fonti usate oggi:
- GoatCounter, API pubblica, `stats/toprefs/Google` e `stats/toprefs/chatgpt.com`, per settimana e per giorno (5/11 – 9/12). Il 9/12 è un giorno non finito.
- Storia dei commit del repository (10/11 – 20/11 e oltre).
- Pagina ufficiale di stato di Google Search (`status.search.google.com`, file `incidents.json`, letto il 9/12).
- Controlli dal vivo con client semplice (nessun browser).
- Schermate di Search Console riferite dal titolare il 9/12 (3 mesi, Web; Azioni manuali).
- Documenti già scritti: `STRATEGIA-RECUPERO.md` (24-26/11), `CRUSCOTTO-RETE.md`, `BYF-PIANO-RILANCIO-2026-11-27.md`, `STUDIO-ADSENSE-RECUPERO-2026-12-05.md`.

Dove ragiono senza prova diretta scrivo **ipotesi**.

---

## In breve

1. **Non è una penalità manuale.** Search Console → Azioni manuali dice «Nessun problema rilevato» per tutti e due i siti (9/12; per BYF già il 4/12).
2. **Non è un guasto tecnico nostro di oggi.** Le pagine che hanno perso di più rispondono 200, hanno il canonical giusto, nessun noindex, un solo H1, sono in sitemap, robots.txt aperto, nessun indirizzo doppio.
3. **Il giorno del crollo è lunedì 16/11.** Quel giorno, per i commit, sono successe due cose insieme: (a) il titolare ha avviato il «Cambio di indirizzo» in Search Console per 5 siti (nota nel commit `7de709123`, 16/11 ore 11:28 UTC: «FATTO 16/11»); (b) era in corso l'aggiornamento principale di Google di novembre (10/11 – 24/11). Tre giorni prima (pubblicazione del 13/11) avevamo messo in noindex 307 pagine BYF e 495 Visa, tagliato il 20-25 % del testo delle pagine città di EsameB1 e messo online 12 siti nuovi in 3 giorni.
4. **Spiegazione che regge meglio (aggiornata con l'ultimo dato di Search Console, sezione 2.4):** le pagine **sono nell'indice** (BYF circa 775 indicizzate, stabili dal 13/11 al 4/12; EsameB1 40-80, oggi 84) ma dal 16-17/11 Google **non le mostra più**. Quindi non è deindicizzazione e non è un guasto dello spostamento: è un **filtro di qualità sul sito intero**, scattato durante l'aggiornamento principale di novembre (10-24/11) su domini nuovi di pochi giorni, subito dopo le nostre modifiche di massa del 13/11 e nello stesso giorno del Cambio di indirizzo. Tempi onesti: Google scrive «several months» per rivalutare un sito; il primo momento utile è la chiusura dell'aggiornamento principale di dicembre (aperto dal 24/11), poi il successivo.
5. **Un dato che resta da chiarire:** Search Console (proprietà nuove) mostra impressioni quasi a zero dal 17/11, ma GoatCounter conta ancora visite da Google ogni giorno (EsameB1 5-26, BYF 3-28). Probabile spiegazione: quei clic sono contati sulla **proprietà vecchia `.netlify.app`** (per EsameB1 una nota del 23/11 lo dice: «la proprietà vecchia conta ancora quasi tutti i clic»). Va guardato (sezione 5, punto 1): dice quante visite da Google sono ancora «in prestito» dal vecchio indirizzo.

---

## 1. Chi ha perso e chi ha tenuto (GoatCounter, fonte Google)

### 1.0 Per sito, a settimana

| Sito (vecchio + nuovo indirizzo) | 2-8/11 (prima del picco) | 9-15/11 | 16-22/11 | 23-29/11 | 30/11-6/12 | 3-9/12 |
|---|---|---|---|---|---|---|
| EsameB1 | 211 | 260 | 92 | 90 | 75 | 54 |
| Before You Fly | 127 | 200 | 63 | 49 | 73 | 85 |
| Visa Income | 87 | 240 | 70 | 17 | 22 | 27 |
| Tutta la rete | 454 | 752 | 391 | 199 | 261 | 244 |

ChatGPT nello stesso periodo: EsameB1 47 → 94 → 129 → 156 → 160 → 109; BYF 31 → 97 → 116 → 106 → 90 → 80; rete 164 → 325 → 400 → 381 → 372 → 311.

Nota: la settimana 9-15/11 era un picco (la migliore di sempre, subito dopo il cambio di dominio dell'8/11 e con gli esami dell'11/11). Rispetto alla settimana **prima** del picco, oggi EsameB1 è a −74 %, BYF a −33 %, Visa a −69 %.

### 1.1 Giorno per giorno (visite da Google)

| Giorno | EsameB1 | BYF | Visa | Paga CCNL |
|---|---|---|---|---|
| lun 9/11 | 58 | 30 | 19 | 0 |
| mar 10/11 | 52 | 33 | 51 | 0 |
| mer 11/11 | 48 | 30 | 38 | 0 |
| gio 12/11 | 30 | 26 | 31 | 0 |
| ven 13/11 | 43 | 33 | 33 | 0 |
| sab 14/11 | 22 | 26 | 32 | 5 |
| dom 15/11 | 6 | 22 | 36 | 3 |
| **lun 16/11** | **15** | **16** | **18** | 16 |
| mar 17/11 | 18 | 13 | 19 | 25 |
| mer 18/11 | 15 | 2 | 15 | 17 |
| gio 19/11 | 18 | 9 | 10 | 11 |
| ven 20/11 | 12 | 10 | 5 | 12 |
| sab 21/11 | 11 | 5 | 1 | 2 |
| dom 22/11 | 4 | 8 | 2 | 0 |
| lun 23/11 – dom 29/11 (media) | 13 | 7 | 2 | 1 |
| lun 30/11 – dom 6/12 (media) | 11 | 10 | 3 | 0 |

Lettura:
- Il confronto giusto è lunedì con lunedì: EsameB1 58 → 15, BYF 30 → 16, Visa 19-51 → 18. **Il gradino è il 16/11**, non il 21/11.
- C'è un **secondo gradino il 20-21/11**: Visa scende a 1-2 al giorno, Paga CCNL da 12 a 0-2. Quel giorno calano anche siti mai spostati (Tourist Tax, Cruise: numeri piccoli).
- Le visite da Google **non sono a zero**: EsameB1 e BYF ricevono ancora circa 10 visite al giorno da Google.

### 1.2 EsameB1 per sezione (Google)

| Sezione | 2-8/11 | 9-15/11 | 16-22/11 | 23-29/11 | 30/11-6/12 | 3-9/12 |
|---|---|---|---|---|---|---|
| Città `/citta/` | 134 | 157 | 57 | 59 | 46 | 32 |
| Enti `/ente/` | 27 | 26 | 7 | 7 | 6 | 5 |
| Inglese `/en/` | 11 | 25 | 10 | 5 | 6 | 7 |
| Home | 34 | 19 | 8 | 11 | 6 | 4 |
| Cittadinanza (prefetture) | 3 | 13 | 5 | 4 | 7 | 5 |
| Risultati | 1 | 12 | 0 | 0 | 0 | 0 |
| Esempi | 1 | 2 | 2 | 3 | 1 | 0 |

Pagine che hanno perso di più (9-15/11 → 3-9/12; tra parentesi 2-8/11):
- `/citta/milano/` 29 → **0** (27). Serie: 27, 29, 0, 7, 0, 0.
- `/ente/cils/` 22 → 4 (20).
- Home 19 → 4 (34).
- `/en/b1-exam-dates/` 14 → 2 (5).
- `/risultati/cils/` 11 → 0 (0): questa è stagionale (risultati usciti a metà novembre).
- `/citta/torino/` 10 → **0** (15). `/citta/napoli/` 3 → 0 (7). `/citta/genova/` 4 → 0 (6). `/citta/parma/` 7 → 0 (7). `/citta/bari/` 6 → 0 (7). `/citta/lecco/` 6 → 0. `/citta/bergamo/` 5 → 0. `/citta/reggio-emilia/` 4 → 0 (6).
- `/citta/bologna/` 13 → 5. `/citta/brescia/` 8 → 4. `/citta/monza/` 6 → 2. `/citta/verona/` 6 → 2.

Pagine che hanno tenuto o sono salite: `/citta/roma/` 5 → 6, `/citta/crema/` 1 → 3, `/citta/rimini/` 1 → 2, `/citta/busto-arsizio/` 1 → 2 (7 la settimana prima), `/citta/como/` 6 → 3, `/cittadinanza/pavia/` 0 → 2.

Cosa si vede: **le città grandi vanno a zero di colpo** (Milano, Torino, Napoli, Genova), le città piccole tengono. Un calo di posizioni non fa questo: la pagina più forte non passa da 29 a 0 in una settimana mentre le deboli restano. È il disegno di una pagina che Google **non mostra più** (con il vecchio indirizzo) e non mostra ancora (con il nuovo).

ChatGPT su EsameB1 va quasi tutto su `/esempi/` (57 → 99 → 139 → 139 → 90 a settimana). Le città da ChatGPT: 29 → 11.

### 1.3 Before You Fly per sezione (Google)

| Sezione | 2-8/11 | 9-15/11 | 16-22/11 | 23-29/11 | 30/11-6/12 | 3-9/12 |
|---|---|---|---|---|---|---|
| `liquids` | 29 | 46 | 5 | 3 | 6 | 11 |
| `canadian-passport` | 1 | 22 | 3 | 1 | 3 | 2 |
| `australian-passport` | 2 | 17 | 9 | 4 | 5 | 6 |
| `india-e-visa-fee` | 7 | 15 | 5 | 1 | 2 | 2 |
| `ticket-release-dates` | 10 | 14 | 2 | 2 | 8 | 9 |
| `passport-validity` | 1 | 10 | 4 | 0 | 2 | 0 |
| `public-transport-rules` | 8 | 10 | 1 | 0 | 0 | 1 |
| `train-luggage-rules` | 3 | 7 | 0 | 0 | 1 | 1 |
| `driving-abroad` | 13 | 5 | 2 | 1 | 0 | 0 |
| `pets` | 15 | 3 | 0 | 0 | 0 | 0 |
| **`available-in`** | 28 | 33 | 27 | 36 | 39 | **46** |

Pagine che hanno perso di più: `/liquids/berlin/` 6 → 0, `/liquids/stockholm-arlanda/` 3 → 0, `/liquids/madrid/` 4 → 1, `/liquids/` 4 → 2, `/liquids/us-airports-tsa/` 5 → 3, `/ticket-release-dates/nintendo-museum/` 4 → 0, `/public-transport-rules/milan/` 3 → 0, `/train-luggage-rules/lumo/` 3 → 0, `/available-in/starlink/germany/` 4 → 0, le pagine Paese dei passaporti (1-2 visite l'una, tante pagine).

Pagine che hanno tenuto o sono salite: gli **indici** di `available-in` (`/available-in/apple-pay/` 3 → 7, `spotify` 1 → 5, `apple-tv` 0 → 4, `starlink` 3 → 6, `stripe` 3 → 5, `wise` 0 → 3), `/ticket-release-dates/washington-monument/` 0 → 4, `/ticket-release-dates/anne-frank-house/` 1 → 4.

Cosa si vede: BYF ha perso le sezioni «una pagina per Paese / per aeroporto» e ha tenuto la sezione `available-in`, soprattutto le pagine indice (tabelle lunghe con dati ufficiali). `available-in` è anche la prima sezione per ChatGPT (42 a settimana, stabile).

---

## 2. Che cosa coincide con il calo

### 2.1 Date ufficiali di Google (status.search.google.com, letto il 9/12)

| Aggiornamento | Inizio (UTC) | Fine (UTC) |
|---|---|---|
| September 2026 spam update | 24/9 16:15 | 8/10 08:00 |
| **November 2026 core update** | **10/11 18:06** | **24/11 14:03** |
| December 2026 core update | 24/11 15:02 | ancora aperto il 9/12 |
| December 2026 spam update | 8/12 08:29 | 9/12 12:45 |

**Tra il 10 e il 20/11 non c'è nessun aggiornamento antispam.** C'è solo l'aggiornamento principale di novembre. L'aggiornamento antispam dell'8-9/12 è appena finito: i suoi effetti, se ci sono, si vedono nei numeri dei prossimi giorni, non in questo calo.

### 2.2 Che cosa abbiamo fatto noi (commit)

| Data (UTC) | Cosa | Commit |
|---|---|---|
| 8/11 | Cambio di dominio di EsameB1 e BYF (301 pagina per pagina); 13 città EsameB1 in noindex; città −350 parole | `1676cdacf`, `a4860dab0` |
| 11/11 | Visa: +210 pagine | `1c20b37ff` |
| **12/11 23:13** (pubblicazione del 13/11) | **BYF: 307 pagine noindex**, +221 pagine nuove (Starlink 215 Paesi), 551 pagine modificate. **Visa: 495 pagine noindex.** **EsameB1: pagine città riordinate, tolto il riquadro in alto «Prossimo esame», −20/25 % di testo** (Milano 2.927 → 2.347 parole, Torino 2.418 → 1.817, Napoli 2.588 → 1.973), 7 comuni uniti con 301 | `6f9ae4711`, `3e595edca`, `a0e1d1769` |
| 12-14/11 | **12 siti nuovi online in 3 giorni** (codici ATECO, pompe di calore UK, prescrizione USA, paga militare, inflazione, NAICS, quiz, farmaci, Paga CCNL, Payroll Tax, busta paga USA, esami immobiliari), tutti con IndexNow e, dove serve, Search Console | vari |
| 13/11 23:24 | Visa: 128 titoli cambiati; EsameB1: 4 guide nuove; BYF: 6 biglietti nuovi | `e73bac3c0`, `7eb4f42bf`, `cbd857071` |
| 15/11 | EsameB1: riquadro del libro su 108 pagine, 18 pagine nuove | `d7811d40e`, `73e370939` |
| **16/11 (prima delle 11:28)** | **«Cambio di indirizzo» avviato in Search Console per 5 siti**: esameb1, before-you-fly, visa-income-checker, payroll-tax-by-state, paga-ccnl | nota in `7de709123` |
| 18/11 20:06 | BYF: **701 titoli cambiati**, 1.369 pagine modificate | `5e46a94ab` |
| 19-20/11 | BYF +pagine (bagagli, animali, power bank); EsameB1 12 pagine CPIA | `a5396ff9b`, `69999ce76`, `48c34e1b0` |

Controllato e **escluso** come causa:
- `robots.txt`, `_headers`, `netlify.toml`: tra l'8 e il 21/11 nessun commit li cambia sui siti già online, se non per i rinvii 301 (corretti). Nessun `X-Robots-Tag` sulle pagine.
- Canonical: sempre sul dominio nuovo dall'8/11, mai cambiato dopo.
- Titoli delle pagine EsameB1 che hanno perso: **non sono cambiati** (cambia solo la data della prossima sessione). H1 uguale.
- hreflang e link tra i siti: le home di EsameB1, BYF e Visa hanno 2-5 link verso altri siti della rete, gli stessi di prima del calo. Non è nato un «anello» di link tra i 12 siti nuovi e questi tre.
- Noindex del 13/11: le pagine messe in noindex avevano preso 13 visite (BYF) e 42 (Visa) in tutto: il noindex non ha tolto traffico diretto. Le pagine che hanno perso sono rimaste in indice per noi.

### 2.3 Quale spiegazione regge meglio

| Spiegazione | A favore | Contro |
|---|---|---|
| **A. Passaggio di dominio non completato, accelerato dal Cambio di indirizzo del 16/11, dentro l'aggiornamento principale** (la più probabile) | Stesso giorno (16/11) per tutti i siti toccati dallo strumento. Le pagine più forti vanno a zero di colpo (Milano 29 → 0), non scendono piano. Impressioni a zero sulla proprietà nuova ma visite da Google ancora presenti. I siti **non** spostati (Italy Strikes, Tourist Tax, Cruise) nella settimana 16-22/11 non calano (32, 26, 20 visite da Google contro 13, 21, 5). | Google scrive che lo strumento non dovrebbe azzerare le impressioni. Paga CCNL (anche lui nel Cambio di indirizzo, ma nato già sul dominio) cade il 21/11, non il 16/11. |
| **B. Giudizio di qualità di Google sul dominio nuovo** (aggiornamento principale 10-24/11) | Il crollo cade dentro la finestra. AdSense ha rifiutato tutti e tre i siti per «contenuti di scarso valore». BYF aveva 791 pagine «rilevate, non indicizzate». BYF tiene solo dove le pagine hanno molti dati propri (indici `available-in`). Secondo gradino del 21/11 anche su siti non spostati. | Da solo non spiega perché il gradino è lo stesso giorno su tre siti molto diversi, né perché le pagine migliori (Milano, CILS) vanno a zero. |
| **C. Sistema contro i contenuti in scala sull'intera rete** (23 siti dello stesso titolare, 12 nuovi in 3 giorni) | Le date ci stanno (12-14/11 i siti nuovi, 16/11 il calo). | Nessuna azione manuale. Nessun aggiornamento antispam in quei giorni. I siti vecchi non spostati non calano il 16/11. Paga CCNL e Payroll, nati proprio in quei giorni, **salgono** dal 16 al 20/11. |
| **D. Le nostre modifiche del 13/11** (testo città tagliato, noindex di massa, titoli) | EsameB1: le città hanno perso il riquadro in alto e il 20-25 % del testo tre giorni prima del calo. La nota del 12/11 dice già: «se scendono di oltre il 30 % senza motivo stagionale, rimettere la scheda in alto». | Roma, Crema, Rimini hanno avuto lo stesso taglio e tengono. Le pagine ente e la home non sono state tagliate e calano lo stesso. I 701 titoli BYF sono del 18/11 sera: dopo il calo. |
| **E. Fine stagione esami** (solo EsameB1) | Sessioni l'11 e il 18/11, poi 3/12, poi febbraio. `/risultati/cils/` 11 → 0. | Prima del picco (2-8/11) Milano faceva 27 visite da Google: zero non è stagione. |

**Conclusione (prima dell'ultimo dato, vedi 2.4 per l'aggiornamento):** A + B insieme. Il calo comincia il giorno del Cambio di indirizzo, dentro l'aggiornamento principale, tre giorni dopo una modifica di massa. Non si può dare una percentuale a ognuna delle tre cose con i dati di GoatCounter: lo decide la Search Console (sezione 5). C (filtro sulla rete) è la meno sostenuta dai dati. D pesa solo su EsameB1 città, e solo in parte. E spiega una parte piccola.

Nota su un errore dei documenti precedenti: `REVISIONE-STRATEGIA-RECUPERO.md` usa «Paga CCNL crolla senza Cambio di indirizzo» come prova contro l'ipotesi A. La nota del 16/11 dice invece che il Cambio di indirizzo è stato avviato **anche per paga-ccnl e payroll-tax-by-state**. Quella prova contro non vale finché non si controlla in Search Console.

### 2.4 Ultimo dato di Search Console (Indicizzazione → Pagine, aggiornato al 4/12, riferito dal titolare il 9/12)

| | Indicizzate | Non indicizzate | Di cui |
|---|---|---|---|
| before-you-fly.com | 775 (stabili dal 13/11 al 4/12) | 810 | 791 «Rilevata, ma attualmente non indicizzata», 19 «Duplicata, Google ha scelto un'altra canonica» |
| esameb1.eu | 84 (tra 40 e 80 nel periodo) | 141 | 130 «Rilevata, ma attualmente non indicizzata», 6 noindex (volute), 3 duplicate, 1 canonica alternativa, 1 «Scansionata, non indicizzata» |

In più: impressioni di before-you-fly.com circa 3.800 al giorno il 9/11, poi zero netto dal 17/11 al 7/12; esameb1.eu picco di circa 600 l'11/11, poi poche decine al giorno dal 16-17/11. Azioni manuali: nessun problema.

Che cosa cambia:
- **Cade la lettura «pagine uscite dall'indice».** Le pagine indicizzate non calano il 16-17/11. Google le ha, ma non le serve.
- **Sale la spiegazione B** (giudizio di qualità sul sito intero): impressioni a zero con indice stabile, su più siti nello stesso giorno, senza azione manuale, è il comportamento di un classificatore di sito, non di una pagina. Google lo descrive così: «Site-wide signals and classifiers are also used».
- **La spiegazione A scende a «innesco»**: il Cambio di indirizzo del 16/11 ha fatto passare tutto il traffico dal vecchio al nuovo dominio in un giorno; il nuovo dominio era giovane (8 giorni), con centinaia di pagine uguali per modello e appena modificate in massa. Resta ipotesi: la data coincide, la prova diretta non c'è.
- **Non si può distinguere** tra «aggiornamento principale» e «sistema contro i contenuti in scala»: Google non lo comunica al sito. Nessun aggiornamento antispam ufficiale cade tra il 10 e il 20/11, quindi la prima è la più sostenuta.
- **Attenzione ai numeri di BYF:** il dato è del 4/12. Le 791 «rilevate, non indicizzate» sono in gran parte pagine che dal 3 e dal 6/12 non esistono più o sono fuori sitemap (sitemap di oggi: 218 indirizzi). Il conteggio scenderà da solo nelle prossime settimane: non è un segnale nuovo.
- **EsameB1:** 84 indicizzate su 201 in sitemap, 130 mai scansionate. Più di metà del sito non è ancora stata letta da Google sul dominio nuovo. Qui la domanda che decide è se Milano, Torino, CILS e la home sono tra le 84 (sezione 5, punto 2).

Tempi onesti di recupero:
- Google, pagina sugli aggiornamenti principali: alcuni cambi «can take effect in a few days», ma «it could take several months for our systems to learn and confirm that the site as a whole is now producing helpful, reliable, people-first content».
- Momenti in cui il giudizio può cambiare: chiusura dell'aggiornamento principale di dicembre (aperto dal 24/11, di solito 2-3 settimane: non ha ancora una data), poi il successivo.
- Stima di lavoro: **nessun ritorno pieno prima di 2-4 mesi**; nelle prossime 2-6 settimane è realistico solo un recupero parziale. BYF sta già risalendo piano su GoatCounter (49 → 73 → 85 a settimana); EsameB1 no (90 → 75 → 54), ma dicembre è fuori stagione. Per EsameB1 il momento che conta è gennaio-febbraio 2027: il lavoro va fatto entro il 18/12 perché Google abbia 4-6 settimane per rileggerlo.

Che cosa aumenta la fiducia di Google in un sito giovane (dalle fonti già citate in `STRATEGIA-RECUPERO.md`) e che cosa no:
- Serve: sito fermo nella struttura; meno pagine quasi uguali; testo e dati propri sulle pagine che la gente cerca; fonti e date vere; `lastmod` vero; pagine Chi siamo / Come lavoriamo / Contatti (ci sono già); tempo.
- Non serve o serve poco: reinviare la sitemap (innocuo, 2 minuti, non cambia il giudizio: va fatto una volta dopo la prossima pubblicazione); richieste di indicizzazione a raffica (utili solo su poche pagine chiave); sfoltire ancora (Mueller, 11/11: «Just making the site smaller doesn't significantly raise the overall quality of the site»). BYF è già stato sfoltito da 1.553 a 218 indirizzi: un altro taglio adesso non aggiunge niente e toglie pagine citate da ChatGPT.
- Manca del tutto: **segnali da fuori**. I due domini hanno un mese e nessun link da altri siti che non siano nostri. Poche citazioni vere (un patronato, una scuola di italiano, una sede d'esame che linka il calendario; per BYF un forum di viaggi che cita una tabella) valgono più di qualunque ritocco interno. Non si comprano e non si scambiano tra i nostri siti.

---

## 3. Controlli tecnici dal vivo (9/12, client semplice)

Host e rinvii:
- `http://` e `www.` → 301 verso `https://esameb1.eu/` e `https://before-you-fly.com/`. Giusto.
- `esameb1.netlify.app/citta/milano/` → 301 → `https://esameb1.eu/citta/milano/`. `before-you-fly.netlify.app/liquids/berlin/` → 301 → stessa pagina sul dominio nuovo. Giusto.
- Indirizzo senza barra finale → 301 alla versione con la barra. `/index.html` risponde 200 con canonical sulla versione con la barra: nessun doppione dannoso.
- `robots.txt`: `User-agent: *`, `Allow: /`, riga `Sitemap`. Nessun blocco per i bot degli assistenti.
- Sitemap: EsameB1 201 indirizzi, BYF 218 (dopo gli sfoltimenti del 3 e 6/12; erano 1.553 il 24/11). Date `lastmod` diverse tra loro (non più tutte uguali).

Pagine EsameB1 che hanno perso di più:

| Pagina | Stato | Canonical | Noindex | In sitemap | Parole nel corpo | H1 |
|---|---|---|---|---|---|---|
| `/` | 200 | giusto | no | sì | 2.730 | 1 |
| `/citta/milano/` | 200 | giusto | no | sì | 2.252 | 1 |
| `/citta/torino/` | 200 | giusto | no | sì | 1.596 | 1 |
| `/citta/napoli/` | 200 | giusto | no | sì | 1.753 | 1 |
| `/citta/bologna/` | 200 | giusto | no | sì | 1.426 | 1 |
| `/citta/genova/` | 200 | giusto | no | sì | 1.444 | 1 |
| `/citta/parma/` | 200 | giusto | no | sì | 1.153 | 1 |
| `/citta/bari/` | 200 | giusto | no | sì | 1.446 | 1 |
| `/ente/cils/` | 200 | giusto | no | sì | 9.225 | 1 |
| `/risultati/cils/` | 200 | giusto | no | sì | 1.217 | 1 |
| `/en/b1-exam-dates/` | 200 | giusto | no | sì | 1.529 | 1 |

Titoli di oggi: «Esame B1 cittadinanza a Milano: prossima data 10 febbraio 2027» (e uguale per le altre città); `/risultati/cils/` ha ancora «2026» nel titolo.
Testo proprio: per la misura del 12/11 (`esameb1/NOTE.md`) le pagine città hanno il 71 % di testo di modello e circa 66 parole uniche (mediana); Milano 48 % di modello. È il punto debole noto, non è cambiato in peggio dopo il 13/11.

Pagine BYF che hanno perso di più:

| Pagina | Stato | Canonical | Noindex | In sitemap | Parole nel corpo |
|---|---|---|---|---|---|
| `/` | 200 | giusto | no | sì | 1.448 |
| `/liquids/` | 200 | giusto | no | sì | 3.669 |
| `/liquids/berlin/` | 200 | giusto | no | sì | 1.215 |
| `/liquids/stockholm-arlanda/` | 200 | giusto | no | sì | 1.115 |
| `/liquids/madrid/` | 200 | giusto | no | sì | 1.537 |
| `/liquids/us-airports-tsa/` | 200 | giusto | no | sì | 952 |
| `/ticket-release-dates/nintendo-museum/` | 200 | giusto | no | sì | 1.406 |
| `/public-transport-rules/milan/` | 200 | giusto | no | sì | 1.336 |
| `/train-luggage-rules/lumo/` | 200 | giusto | no | sì | 587 |
| `/india-e-visa-fee/australia/` | 200 | giusto | no | sì | 1.145 |
| `/available-in/starlink/germany/` | 200 | giusto | no | sì | 409 |
| `/canadian-passport/thailand/` | **301 → `/canadian-passport/`** | – | – | – | – |
| `/australian-passport/russia/` | **301 → `/australian-passport/`** | – | – | – | – |
| `/passport-validity/mexico/` | **301 → `/passport-validity/`** | – | – | – | – |

Le tre pagine Paese dei passaporti oggi rinviano all'indice della sezione (sfoltimento di dicembre, voluto). Da controllare che l'indice contenga davvero la risposta per quel Paese (azione B3).

Esito: **nessun errore tecnico trovato** sulle pagine che hanno perso. Il problema non si vede dal lato nostro: si vede solo dentro Search Console.

---

## 4. Proposta di azioni

Regole tenute: ChatGPT è la prima fonte e non si tocca niente di ciò che cita (`/esempi/` su EsameB1, `available-in`, `cabin-bags`, `ticket-release-dates` su BYF: stessi indirizzi, stesse tabelle). Niente pagine sottili. Una sola pubblicazione per sito entro il 18/12 (circa 15 crediti l'una). Nessuna modifica di massa finché l'aggiornamento principale di dicembre è aperto.

Le stime sono **ipotesi prudenti**, costruite così: parto dalle visite da Google misurate prima del picco (settimana 2-8/11) e da quelle di oggi; «prudente» = recupero di circa un quinto della differenza della pagina o sezione, «centrale» = circa metà. Google non pubblica soglie: servono per mettere in ordine le azioni, non per prevedere.

### EsameB1 (oggi 54 visite da Google a settimana; prima del picco 211; ChatGPT 109-160)

| # | Azione | Ore | Visite/settimana (prudente – centrale) | Crediti |
|---|---|---|---|---|
| E1 | **Controllo URL e richiesta di indicizzazione** (titolare, in Search Console, proprietà esameb1.eu) per home, `/citta/milano/`, `/citta/torino/`, `/citta/napoli/`, `/citta/genova/`, `/citta/bologna/`, `/ente/cils/`, `/en/b1-exam-dates/`. Per ognuna si annota: indicizzata sì/no, canonica scelta da Google, data dell'ultima scansione. Noi prepariamo la lista | 0,5 | 10 – 30 | 0 |
| E2 | **Rimettere in alto nelle pagine città il riquadro «Prossimo esame e iscrizioni»** con i dati della città (enti presenti lì, termine d'iscrizione, sedi), come dice la regola scritta il 12/11. Solo le 12 città più cercate, non tutte: non è una modifica di massa | 2 | 8 – 25 | 15 (unica pubblicazione, insieme a E3 e E4) |
| E3 | **Pagine per la stagione gennaio-febbraio**: titolo e primo paragrafo di `/risultati/cils/` sulla sessione del 3 dicembre («quando escono i risultati»), termine d'iscrizione di febbraio 2027 in evidenza su home, `/ente/cils/` e `/en/b1-exam-dates/` | 1,5 | 5 – 20 (nelle settimane di iscrizioni e risultati) | stessa pubblicazione |
| E4 | **Più testo proprio nelle 6 città andate a zero** (Milano, Torino, Napoli, Genova, Parma, Bari): dati che solo quella città ha (sedi con indirizzo e ente, Prefettura, costo locale se la sede lo scrive). Solo da fonti lette | 3 | 5 – 15 | stessa pubblicazione |
| E5 | **Proteggere `/esempi/`** (90-139 visite a settimana da ChatGPT): nessun cambio di indirizzo, titolo o struttura; controllo che le tabelle e le risposte in alto restino uguali dopo la pubblicazione | 0,5 | 0 nuove, protegge ~110 | 0 |

Ordine per visite all'ora: E1, E2, E3, E4; E5 è una regola da rispettare in ogni pubblicazione.

Dopo il dato della sezione 2.4: le stime «centrali» valgono solo **se il filtro di sito si allenta** (chiusura dell'aggiornamento di dicembre o successivo); finché resta, vale la stima prudente o meno. Sitemap di esameb1.eu da reinviare una volta dopo la pubblicazione (titolare, 2 minuti). **Niente sfoltimento su EsameB1 adesso**: le 130 pagine «rilevate» non sono state giudicate, sono in attesa di lettura. Fuori tabella, a costo zero di crediti: chiedere 3-5 link veri (sedi d'esame, patronati, scuole di italiano che già mandano persone a cercare le date); è l'unica leva che agisce sulla fiducia del dominio. Tempo: 2 ore per le email, effetto non stimabile in visite.

### Before You Fly (oggi 85 visite da Google a settimana; prima del picco 127; ChatGPT 80-116)

| # | Azione | Ore | Visite/settimana (prudente – centrale) | Crediti |
|---|---|---|---|---|
| B1 | **Controllo URL e richiesta di indicizzazione** (titolare) per home, `/liquids/`, `/liquids/berlin/`, `/liquids/madrid/`, `/liquids/us-airports-tsa/`, `/liquids/stockholm-arlanda/`, `/ticket-release-dates/`, `/available-in/apple-pay/`. Stesse tre cose da annotare | 0,5 | 5 – 15 | 0 |
| B2 | **Rinforzare i 6 indici `available-in` che crescono** (Apple Pay, Spotify, Apple TV, Starlink, Stripe, Wise): data di lettura della fonte in alto, risposta diretta, differenze tra Paesi che la fonte scrive. È l'unica sezione che sale sia su Google (33 → 46) sia su ChatGPT (42) | 3 | 5 – 15 | 15 (unica pubblicazione, con B3 e B4) |
| B3 | **Indici dei passaporti dopo l'unione**: controllare che `/canadian-passport/`, `/australian-passport/`, `/passport-validity/` abbiano una riga chiara per ogni Paese che prima aveva la pagina, con un'ancora (`#thailand`) e che il 301 porti lì. La sezione faceva 49 visite a settimana al picco | 1,5 | 3 – 10 | stessa pubblicazione |
| B4 | **Biglietti con uscita settimanale** (`washington-monument`, `anne-frank-house`: 4 visite l'una da Google, sezione 13 da ChatGPT): far uscire la correzione dell'8/12 sulle descrizioni e controllare le date | 1 | 3 – 8 | stessa pubblicazione |
| B5 | **Nessun'altra modifica di struttura** (unioni, noindex, titoli in massa) fino a una settimana dopo la chiusura dell'aggiornamento principale di dicembre. BYF è già passato da 1.553 a 218 indirizzi in sitemap: ora Google deve poterlo rileggere fermo | 0 | protegge il recupero in corso (49 → 73 → 85) | 0 |

Dopo il dato della sezione 2.4: per BYF il lavoro grosso (sfoltimento) è già fatto il 3 e il 6/12; ora la cosa che rende di più è **non toccare la struttura** e lasciare che Google rilegga 218 pagine invece di 1.553. Sitemap da reinviare una volta dopo la pubblicazione. Le stime centrali valgono solo se il filtro di sito si allenta.

Totale crediti entro il 18/12: circa 30 (una pubblicazione EsameB1 + una BYF).

---

## 5. Che cosa serve solo dal titolare (Search Console)

In ordine di importanza. In tutto circa 25 minuti.

| # | Dove | Che cosa guardare | Che cosa cambia nella diagnosi |
|---|---|---|---|
| 1 | **Rendimento, 3 mesi, proprietà VECCHIE** `esameb1.netlify.app` e `before-you-fly.netlify.app` (grafico al giorno, clic e impressioni) | Se dal 16/11 ci sono ancora clic (circa 10 al giorno) | **Sì** → Google mostra ancora gli indirizzi vecchi e non ha adottato i nuovi: il passaggio è bloccato a metà, il sito non è «sparito». **No, zero anche lì** → le visite «Google» di GoatCounter non sono ricerca normale e la situazione è più grave: sito tolto dai risultati |
| 2 | **Controllo URL**, proprietà nuove, su `https://esameb1.eu/`, `https://esameb1.eu/citta/milano/`, `https://before-you-fly.com/`, `https://before-you-fly.com/liquids/berlin/` | «L'URL è su Google» sì/no; **«Pagina canonica selezionata da Google»**; data dell'ultima scansione | Canonica = indirizzo `.netlify.app` → conferma del punto 1 (Google preferisce ancora il vecchio). «Scansionata, non indicizzata» → giudizio di qualità sulla pagina. «Rilevata, non indicizzata» e mai scansionata → Google non spende scansioni sul dominio nuovo |
| 3 | **Indicizzazione → Pagine**, proprietà nuove | Numero di pagine indicizzate e grafico dall'8/11; conteggi di «Pagina con reindirizzamento», «Duplicata, Google ha scelto una pagina canonica diversa», «Scansionata/Rilevata, ma attualmente non indicizzata», «Esclusa dal tag noindex» | Pagine indicizzate in calo dal 16/11 → uscita dall'indice. Pagine indicizzate stabili e impressioni a zero → posizioni (aggiornamento principale). Molte «canonica diversa» → problema di doppioni tra vecchio e nuovo indirizzo |
| 4 | **Impostazioni → Cambio di indirizzo**, sulle 5 proprietà vecchie (anche paga-ccnl e payroll) | Stato («in corso»), data di avvio | Conferma la data del 16/11. Se per Paga CCNL risulta avviato, cade la prova che i documenti usavano contro questa ipotesi |
| 5 | **Impostazioni → Statistiche di scansione**, proprietà nuove | Richieste al giorno dall'8/11 | Scansioni crollate dal 16-17/11 → Google ha smesso di leggere il sito (qualità); scansioni normali → sta rileggendo, serve tempo |
| 6 | **Rendimento, scheda Pagine, 9-15/11**, proprietà nuove | Quali indirizzi avevano impressioni | Dice quali pagine Google aveva già accettato sul dominio nuovo: sono le prime da far rileggere |
| 7 | **Sicurezza e azioni manuali → Problemi di sicurezza** | Deve essere vuoto | Chiude l'ultima causa non controllata |

Già fatto dal titolare: Azioni manuali = «Nessun problema rilevato» su tutti e due i siti.

Che cosa NON fare intanto: non annullare il Cambio di indirizzo, non togliere i 301, non cambiare altri indirizzi.

---

## 6. Limiti di questa indagine

- GoatCounter conta solo chi non blocca lo script e raggruppa sotto «Google» tutti i domini di Google: non distingue la ricerca dalle altre superfici.
- I numeri per pagina sono piccoli (da 0 a 30 a settimana): una differenza di 2-3 visite non significa niente.
- Il 9/12 è contato solo fino all'ora della lettura.
- Non ho potuto vedere i risultati di Google (nessuna ricerca automatica): quale indirizzo Google mostra oggi lo dice solo Search Console.
- Le stime della sezione 4 sono ipotesi di lavoro.
