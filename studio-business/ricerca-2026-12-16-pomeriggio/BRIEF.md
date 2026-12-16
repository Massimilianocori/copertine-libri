# Brief comune: ricerca nuove opportunità (16/12/2026 pomeriggio)

Il titolare è Massimiliano: fotografo italiano, partita IVA forfettaria. Pubblica libri Amazon KDP con più marchi; il libro «Esame B1 Cittadinanza Italiana» vende. Ha 5 siti live: esameb1.eu (italiano per la cittadinanza, ~400 visite/settimana), visaincomechecker.com, before-you-fly.com, pagaccnl.com, payrolltaxbystate.com (US+Australia buste paga). Ha un negozio Etsy. Ha BookBeam (vede BSR Amazon) e può fare screenshot. La pubblicità AdSense rende 1,7-2,8 € ogni 1.000 visite: le idee che vivono di pubblicità non servono.

OBIETTIVO: trovare opportunità dove QUALCUNO PAGA UN PREZZO (libro, prodotto digitale, abbonamento, servizio automatico, licenza dati), con stima ≥ 3.000 €/anno nel caso centrale, costruibili da un agente AI + il titolare con poco tempo suo.

REGOLE:
- Parti dal MONDO e dai numeri, non da preferenze. Ogni cifra con fonte (link) e data di lettura; se manca scrivi «manca» o «ipotesi».
- Prima di proporre, controlla che l'idea non sia già stata chiusa: `grep -i "<parola>" /home/user/copertine-libri/studio-business/intelaiatura/ESPLORATE.md` (1.677 righe: non leggerlo tutto, cerca). Una idea già NO si riapre solo se è cambiato un fatto, e lo scrivi.
- Vietato: email a freddo, social media, spese senza un sì del titolare (puoi proporre una spesa con il conto), aggirare anti-bot/403/geoblocchi, User-Agent da browser. Amazon dal server dà 503: per i libri proponi le ricerche BookBeam esatte che il titolare deve fare.
- Volumi di ricerca: puoi usare al massimo 3 chiamate a seodata: `curl -s -H "Authorization: Bearer $(cat /root/.config/seodata/key)" "https://api.seodata.dev/v1/keyword?q=<parole%20codificate>&country=<it|us|gb|au|de|fr|es>"`. Non stampare mai la chiave. Scrivi le parole che hai misurato.
- Solo ricerca: non toccare il repo, nessun commit. Scrivi il tuo rapporto in /tmp/claude-0/s/024923439736/scratchpad/ricerca/<tuo-tema>.md, in italiano semplice.
- Non usare nomi di modelli AI nei file.

FORMATO del rapporto e della risposta finale (massimo 3 candidati, i migliori):
per ognuno: prodotto e prezzo; chi paga; domanda misurata (numeri + fonti); concorrenti (quanti, prezzo, punti deboli); come lo vendiamo senza social e senza email a freddo (canale); €/anno pessimo/centrale/buono con il conto esplicito; lavoro per costruirlo (ore agente, ore titolare); cosa serve dal titolare (es. 3 ricerche BookBeam esatte); rischi; voto 0-10 con il motivo. Poi una riga: «idee scartate» con il motivo in una frase ciascuna.
Sii duro: meglio 1 idea vera che 3 gonfiate. Lo sbaglio storico di questo progetto è stato stimare 34.000 € e incassarne quasi 0: niente ottimismo non misurato.
