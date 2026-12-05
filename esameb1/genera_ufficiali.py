"""Sei pagine «esempi ufficiali» per ente e livello, dentro /esempi/ (5/12/2026).
Azione E3 di studio-business/PIANO-CHATGPT-2026-11-29.md (sezione 3.1), anticipata dal 28/12 con
studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md (sezione 7.2).

    /esempi/cils-b2/   CILS DUE-B2: i 9 file della pagina «Prove Liv. B2» del Centro CILS
    /esempi/celi-3/    CELI 3 (B2): i 9 documenti che la pagina «Esami CELI generici» del CVCL elenca (non aperti: nessun link diretto)
    /esempi/plida-b2/  PLIDA B2: i 6 file della sezione «Scarica i materiali» della pagina «Preparati all'esame»
    /esempi/cils-a2/   CILS A2 integrazione in Italia (7 file) e CILS A2 standard (9 file)
    /esempi/celi-1/    CELI 1 (A2) e CELI 1 i (A2, immigrati): i documenti che le due pagine del CVCL elencano (non aperti)
    /esempi/plida-a2/  PLIDA A2: i 6 file della sezione «Scarica i materiali»

Stesso schema delle pagine /esempi/<ente>/ e di genera_livelli.py: una frase d'apertura con il dato, la fonte e la data del controllo,
la tabella dei file (esame, parte, formato, link), «com'è fatto l'esame» con le frasi degli enti, «cosa farne», domande frequenti.
Solo link: i file restano sui siti degli enti. I dati sono in dati/esempi_ufficiali.json: tutte le fonti lette il 5/12/2026 con un
client semplice (nessun browser); li ricontrolla raccolta/esempi_ufficiali.py. Ogni testo tra «» è una frase di quel file presa con
Q() parola per parola, oppure il nome di una fonte. CELI: le pagine del CVCL (cvcl.unistrapg.it) sono lette e linkate, ma i file
stanno su www.unistrapg.it, che al client semplice dà un errore di certificato: fonte non usata, quindi niente link diretti e niente
descrizione del contenuto (la pagina lo dice). Nessuna frase sul contenuto di un file che non abbiamo aperto.
Riquadro del libro: in basso, dopo la frase che rimanda alle prove B1 (come in A1, C1 e C2); etichetta dei clic
esameb1.eu/clic/libro-ufficiali. Formato «citabile» come le altre pagine di /esempi/ (voci in dati/citabile.json, regola «file»).
Chiamato da main() di genera.py: genera(G, prossime) e controlli(G)."""
import json
import re
from html import escape, unescape

D = None  # dati/esempi_ufficiali.json
PAGINE = []  # percorsi generati, per controlli()
CLIC_LIBRO = "libro-ufficiali"
SLUG = ("cils-b2", "celi-3", "plida-b2", "cils-a2", "celi-1", "plida-a2")  # anche in genera.PASS_ESCLUSE: il Pass è un prodotto B1
NOTA = ("Informazioni, non consulenza: questa pagina riporta quello che gli enti pubblicano sulle loro pagine ufficiali. "
        "I file sono degli enti e sono protetti dal diritto d'autore: scaricali per studiare, non ricaricarli su altri siti.")
NOMI_PAGINE = {"cils-b2": "CILS B2", "celi-3": "CELI 3 (B2)", "plida-b2": "PLIDA B2", "cils-a2": "CILS A2", "celi-1": "CELI 1 (A2)", "plida-a2": "PLIDA A2"}


# ---------------------------------------------------------------- strumenti
def Q(k, inizio):
    """Frase citata parola per parola dalla fonte k: quella che comincia con «inizio». Se non c'è più, la generazione si ferma."""
    trovate = [c["testo"] for c in D["citazioni"] if c["fonte"] == k and c["testo"].lower().startswith(inizio.lower())]
    if len(trovate) != 1:
        raise SystemExit(f"genera_ufficiali: citazione di «{k}» che comincia con «{inizio}»: trovate {len(trovate)}")
    return "«" + escape(trovate[0].replace('"', "")) + "»"


def A(k, testo=None):
    f = D["fonti"][k]
    return f'<a href="{escape(f["url"])}" rel="noopener">{escape(testo or f["nome"])}</a>'


def V(G):
    return G.data_breve(D["verificato_il"])


def fonte(G, *chiavi):
    una = len(chiavi) == 1
    return (f'<div class="fonte">{G.ic("doc")}<span>{"Fonte" if una else "Fonti"}: {" · ".join(A(k) for k in chiavi)} · '
            f'{"letta" if una else "lette"} il {V(G)}</span></div>')


def conta(*gruppi):
    """«9 file (8 PDF e 1 MP3)» per uno o più gruppi con link diretti."""
    per, n = {}, 0
    for g in gruppi:
        for x in D["gruppi"][g]["file"]:
            per[x["formato"]] = per.get(x["formato"], 0) + 1
            n += 1
    parti = [f"{per[k]} {k}" for k in ("ZIP", "PDF", "MP3") if k in per]
    return f"{n} file ({' e '.join(parti)})"


def righe_file(G, gruppo):
    g = D["gruppi"][gruppo]
    righe = []
    for f in g["file"]:
        if g.get("link_diretti", True):
            dettagli = " · ".join(x for x in (G.peso(f["byte"]), f'{f["pagine"]} pag.' if f.get("pagine") else "",
                                              f'{f["numero"]} file dentro' if f.get("numero") else "") if x)
            link = f'<a href="{escape(f["url"])}" rel="noopener" data-file-ente="si">{escape(f["nome"])}</a>'
        else:
            dettagli = "non aperto"
            link = f'{escape(f["nome"])}: {A(g["fonte"], "sulla pagina ufficiale " + g["ente"])}'
        righe.append(
            f'<tr><td>{G.eb(g["ente"])}</td><td data-l="Esame">{escape(g["esame"])}</td>'
            f'<td data-l="Parte">{escape(f["parte"])}</td>'
            f'<td data-l="Formato"><strong>{f["formato"]}</strong>{" · " + escape(dettagli) if dettagli else ""}</td>'
            f'<td data-l="File">{link}<span class="cosa">{escape(f["contenuto"][0].upper() + f["contenuto"][1:])}.</span></td></tr>')
    return "".join(righe)


NOTA_CELI = (" I file CELI stanno sul sito www.unistrapg.it, che al nostro client semplice dà un errore di certificato: non li abbiamo aperti, "
             "quindi qui non ci sono link diretti né descrizioni del contenuto. Li scarichi dalla pagina ufficiale del CVCL.")


def tabella_file(G, *gruppi):
    diretti = [x for x in gruppi if D["gruppi"][x].get("link_diretti", True)]
    testa = ('<div class="tab-wrap ris-tab liv-tab"><table class="conf"><thead><tr><th scope="col">Ente</th><th scope="col">Esame</th>'
             '<th scope="col">Parte</th><th scope="col">Formato</th><th scope="col">File ufficiale</th></tr></thead>'
             f'<tbody>{"".join(righe_file(G, x) for x in gruppi)}</tbody></table></div>')
    if not diretti:
        n = sum(len(D["gruppi"][x]["file"]) for x in gruppi)
        return (testa + f'<div class="fonte">{G.ic("ok")}<span>Elenco controllato il {V(G)}: la pagina ufficiale del CVCL linka i {n} file della tabella.'
                f'{NOTA_CELI}</span></div>')
    n = sum(len(D["gruppi"][x]["file"]) for x in diretti)
    siti = list(dict.fromkeys(G.host(f["url"]) for x in diretti for f in D["gruppi"][x]["file"]))
    return (testa + f'<div class="fonte">{G.ic("ok")}<span>Link controllati il {V(G)}: i {n} file con link diretto si aprono sul sito '
            f'{escape(" e ".join(siti))} (stato 200), con il formato e la dimensione indicati.</span></div>')


def come_usare(G, scritto_e_orale=True):
    terzo = ("<li><div><strong>Scrittura e orale: non c'è una risposta giusta</strong><p>I criteri di valutazione dicono come si danno i punti, "
             "ma il tuo testo non lo corregge nessun file: fallo leggere a un insegnante.</p></div></li>" if scritto_e_orale else "")
    secondo = ("<li><div><strong>Fai la prova intera con i tempi scritti</strong><p>Stampa il fascicolo, fai partire l'audio e non fermarlo. "
               "Poi correggi con le soluzioni, dove ci sono.</p></div></li>" if scritto_e_orale else
               "<li><div><strong>Fai un esempio intero, senza pause</strong><p>Scarica uno dei due esempi d'esame dalla pagina del CVCL e fai tutte le prove "
               "di seguito, come all'esame.</p></div></li>")
    return f"""<section>
<h2 id="come-usare">{G.ic("matita")}Cosa farne</h2>
<ol class="passi">
<li><div><strong>Capisci se è il tuo livello</strong><p>Il Centro CILS scrive delle sue prove d'esempio: {Q('cils_esempi', 'Puoi utilizzare queste prove')} Vale per ogni esempio d'esame.</p></div></li>
{secondo}
{terzo}
</ol>
<p class="ris-nota">Un esempio non è l'esame: le prove cambiano a ogni sessione. Serve a capire il tipo di domande, i tempi e i punti.</p>
</section>"""


def tabella_prove(righe, colonne=("Prova", "Com'è fatta", "Tempo")):
    testa = "".join(f'<th scope="col">{c}</th>' for c in colonne)
    corpo = "".join("<tr>" + "".join(f'<td{"" if i == 0 else f" data-l=\"{colonne[i]}\""}>{x}</td>' for i, x in enumerate(r)) + "</tr>" for r in righe)
    return f'<div class="tab-wrap ris-tab"><table class="conf"><thead><tr>{testa}</tr></thead><tbody>{corpo}</tbody></table></div>'


def altri_link(slug):
    voci = [(f"../{s}/", n) for s, n in NOMI_PAGINE.items() if s != slug]
    voci += [("../", "Prove d'esempio B1"), ("../b2/", "Prove d'esempio B2, tutti gli enti"), ("../a2/", "Prove d'esempio A2, tutti gli enti"),
             ("../a1/", "Prove d'esempio A1"), ("../c1/", "Prove d'esempio C1"), ("../c2/", "Prove d'esempio C2"),
             ("../confronto/", "I 4 esami B1 a confronto")]
    return '<div class="altre">' + "".join(f'<a href="{u}">{escape(n)}</a>' for u, n in voci) + "</div>"


# ---------------------------------------------------------------- contenuti delle 6 pagine
def contenuti(G):
    v = V(G)
    b1 = 'Per la cittadinanza serve il livello B1: <a href="../">le prove d\'esempio B1 ufficiali</a>.'
    uso_b2 = ('<p>Il B2 è il livello chiesto di solito per iscriversi all\'università in Italia; per la cittadinanza basta il B1. '
              '<a href="../b2/">Le prove d\'esempio B2 di tutti gli enti</a> · <a href="../">le prove d\'esempio B1 per la cittadinanza</a> · '
              '<a href="../../esonero-test-italiano/">quali titoli esonerano dal B1</a>.</p>')
    uso_a2 = ('<p>Il livello A2 serve per il permesso di soggiorno UE per soggiornanti di lungo periodo (carta di soggiorno). '
              '<a href="../../test-italiano-a2/">Il test di italiano A2 in Prefettura: come funziona</a> · <a href="../../carta-di-soggiorno/">Carta di soggiorno: requisiti e documenti</a> · '
              '<a href="../a2/">le prove d\'esempio A2 di tutti gli enti</a>. Per la cittadinanza serve invece il B1: <a href="../">le prove d\'esempio B1</a>.</p>')
    P = {}
    P["cils-b2"] = {
        "gruppi": ("cils_b2",), "livello": "B2", "bottone": "I 9 file CILS B2",
        "titolo": "CILS B2 prove d'esame: PDF, audio e soluzioni ufficiali",
        "h1": "CILS B2 (DUE-B2): l'esempio d'esame ufficiale, PDF, audio e soluzioni",
        "desc": "CILS DUE-B2: l'esempio d'esame ufficiale gratis, 9 file (8 PDF e 1 MP3) con audio, soluzioni e criteri. Tempi delle prove e punti per superare.",
        "lead": (f"Secondo la pagina ufficiale «Prove Liv. B2» del Centro CILS (Università per Stranieri di Siena), letta il {v}, l'esempio d'esame del CILS DUE-B2 "
                 f"è gratis e ha {conta('cils_b2')}: quaderno del candidato, audio dell'ascolto con la trascrizione, prove dell'orale, soluzioni, "
                 "criteri di attribuzione dei punteggi e fogli delle risposte."),
        "esame": (f"<p>Le Linee guida CILS scrivono: {Q('cils_linee', 'Nei livelli UNO-B1')} (ascolto, comprensione della lettura, analisi delle strutture di comunicazione, "
                  f"produzione scritta, produzione orale) ha un punteggio massimo di 20 punti. {Q('cils_linee', 'Per superare una abilità')} "
                  f"{Q('cils_linee', 'Il punteggio totale massimo ottenibile è 100')} Chi supera solo alcune abilità può rifare le altre: {Q('cils_linee', 'Le abilità capitalizzate')}</p>"
                  + tabella_prove([
                      ("Ascolto", "3 prove, con l'audio in MP3 e la trascrizione in PDF", "non scritto nel quaderno"),
                      ("Comprensione della lettura", "3 prove", "50 minuti"),
                      ("Analisi delle strutture di comunicazione", "4 prove", "1 ora"),
                      ("Produzione scritta", f"2 prove; nel foglio della prima: {Q('cils_b2_ps1', 'Devi scrivere')}", "1 ora e 10 minuti"),
                      ("Produzione orale", f"{Q('cils_b2_orale', 'Il test di produzione orale')} Una conversazione e un'esposizione",
                       f"{Q('cils_b2_orale', 'Durata della conversazione')} {Q('cils_b2_orale', 'Durata dell’esposizione')}")])
                  + "<p class=\"ris-nota\">Numero delle prove e tempi sono quelli scritti nel quaderno del candidato e nel file dell'orale dell'esempio. "
                  f"Sul file dell'orale, sulle soluzioni e sui criteri è scritto che sono della sessione di giugno 2017 ({Q('cils_b2_orale', 'Sessione')}).</p>"
                  + fonte(G, "cils_prove_b2", "cils_linee", "cils_b2_quaderno", "cils_b2_ps1", "cils_b2_orale")),
        "uso": uso_b2,
        "faq": [
            ("Dove trovo le prove d'esame CILS B2 in PDF?",
             "Sulla pagina ufficiale «Prove Liv. B2» del Centro CILS (Università per Stranieri di Siena). Ci sono 8 PDF (quaderno del candidato, trascrizione, "
             "prove dell'orale, soluzioni, criteri di attribuzione dei punteggi, foglio delle risposte e i due fogli della produzione scritta) e un MP3 con l'audio dell'ascolto. "
             "In questa pagina trovi il link diretto a ogni file."),
            ("Le prove CILS B2 hanno le soluzioni e l'audio?",
             "Sì. Tra i file ufficiali ci sono il PDF delle chiavi di soluzione di ascolto, lettura e analisi delle strutture di comunicazione e il file audio MP3 "
             "della prova di ascolto, con la trascrizione in PDF."),
            ("Quanti punti servono per superare il CILS B2?",
             "Secondo le Linee guida CILS ogni abilità vale al massimo 20 punti e si supera con almeno 11; il totale massimo è 100 e il minimo 55. "
             "Le abilità superate valgono per un anno dalla data del primo esame."),
            ("Quanto durano le prove del CILS B2?",
             "Nel quaderno dell'esempio ufficiale i tempi scritti sono: comprensione della lettura 50 minuti, analisi delle strutture di comunicazione 1 ora, "
             "produzione scritta 1 ora e 10 minuti. Il tempo dell'ascolto non è scritto nel quaderno: lo dà l'audio."),
            ("Il CILS B2 serve per la cittadinanza?", "No: per la cittadinanza è richiesto il livello B1. Il Centro CILS ha un esame apposito, il CILS B1 Cittadinanza."),
        ]}
    P["cils-a2"] = {
        "gruppi": ("cils_a2i", "cils_a2"), "livello": "A2", "bottone": "I 16 file CILS A2",
        "titolo": "CILS A2 prove d'esame: PDF, audio e soluzioni ufficiali",
        "h1": "CILS A2: gli esempi d'esame ufficiali, PDF e audio (integrazione in Italia e standard)",
        "desc": "CILS A2: i due esempi d'esame ufficiali gratis, A2 integrazione in Italia (7 file) e A2 standard (9 file), con audio. Tempi e punti per superare.",
        "lead": (f"Secondo le pagine ufficiali «Prove Liv. A2 integrazione in Italia» e «Prove Liv. A2 standard» del Centro CILS (Università per Stranieri di Siena), "
                 f"lette il {v}, gli esempi d'esame CILS A2 sono gratis: A2 integrazione in Italia {conta('cils_a2i')}, A2 standard {conta('cils_a2')}. "
                 "Tutti e due hanno l'audio dell'ascolto con le trascrizioni e le prove dell'orale; il PDF delle soluzioni c'è solo nell'A2 standard."),
        "esame": ("<h3>CILS A2 integrazione in Italia</h3>"
                  f"<p>Le Linee guida CILS scrivono: {Q('cils_linee', 'Nel modulo per l’integrazione in Italia')} (ascolto, comprensione della lettura, produzione scritta, "
                  f"produzione orale), il punteggio massimo è 18 punti per ascolto e produzione orale e 12 punti per lettura e produzione scritta. "
                  f"{Q('cils_linee', 'Per superare le abilità di comprensione')}, e 7 punti in lettura e in scrittura. {Q('cils_linee', 'Il punteggio totale massimo ottenibile è 60. Il punteggio minimo è 34')} "
                  f"La pagina ufficiale dell'esempio scrive: {Q('cils_prove_a2i', 'Per questo livello')}.</p>"
                  + tabella_prove([
                      ("Ascolto", "2 prove, con l'audio in MP3 e le trascrizioni in PDF", "20 minuti"),
                      ("Comprensione della lettura", "2 prove", "30 minuti"),
                      ("Produzione scritta", f"2 prove: descrivere un'immagine ({Q('cils_a2i_scritta', 'Devi scrivere da 40')}) e rispondere a 3 messaggi "
                       f"({Q('cils_a2i_scritta', 'Devi scrivere da 15')} per ogni messaggio)", "40 minuti"),
                      ("Produzione orale", "2 prove, individuali", "non scritto nel quaderno")])
                  + fonte(G, "cils_prove_a2i", "cils_linee", "cils_a2i_quaderno", "cils_a2i_scritta")
                  + "<h3>CILS A2 standard</h3>"
                  f"<p>Cinque abilità da 12 punti (c'è anche l'analisi delle strutture di comunicazione). Le Linee guida scrivono: {Q('cils_linee', 'Per superare un’abilità')} "
                  f"{Q('cils_linee', 'Il punteggio totale massimo ottenibile è 60. Il punteggio minimo è 35')} Chi supera solo alcune abilità può rifare le altre: "
                  f"{Q('cils_linee', 'Le abilità capitalizzate')} Il quaderno dell'esempio è quello della sessione di giugno 2017 ({Q('cils_a2_quaderno', 'Sessione')}): "
                  f"ascolto 2 prove, lettura 3 prove, analisi delle strutture di comunicazione 3 prove, produzione scritta 2 prove. Nel foglio della prima prova di scrittura: "
                  f"{Q('cils_a2_ps1', 'Devi scrivere')}</p>"
                  + fonte(G, "cils_prove_a2", "cils_linee", "cils_a2_quaderno", "cils_a2_ps1")),
        "uso": uso_a2,
        "faq": [
            ("Dove trovo le prove d'esame CILS A2 in PDF?",
             "Sul sito del Centro CILS (Università per Stranieri di Siena), nelle pagine «Prove Liv. A2 integrazione in Italia» e «Prove Liv. A2 standard»: "
             "quaderno, trascrizioni, prove di scrittura e orale, criteri di attribuzione dei punteggi e fogli delle risposte in PDF, più l'audio in MP3. "
             "In questa pagina trovi il link diretto a tutti i 16 file."),
            ("Le prove CILS A2 hanno le soluzioni?",
             "L'esempio CILS A2 standard sì: tra i file c'è il PDF delle chiavi di soluzione. Nell'esempio CILS A2 integrazione in Italia la pagina ufficiale elenca quaderno, audio, "
             "trascrizioni, prove di scrittura e orale, criteri e foglio delle risposte, senza un file di soluzioni."),
            ("Quanti punti servono per superare il CILS A2?",
             "Secondo le Linee guida CILS, nell'A2 integrazione in Italia servono almeno 10 punti in ascolto e in produzione orale e almeno 7 in lettura e in scrittura "
             "(totale minimo 34 su 60); nell'A2 standard almeno 7 punti su 12 in ognuna delle cinque abilità (totale minimo 35 su 60)."),
            ("Quanto durano le prove del CILS A2 integrazione in Italia?",
             "Nel quaderno dell'esempio ufficiale i tempi scritti sono: ascolto 20 minuti, comprensione della lettura 30 minuti, produzione scritta 40 minuti."),
            ("Nel CILS A2 integrazione in Italia si può rifare solo una parte?",
             "La pagina ufficiale dell'esempio scrive che per questo livello non è prevista la capitalizzazione. Nell'A2 standard, secondo le Linee guida, "
             "le abilità superate valgono per un anno dalla data del primo esame."),
        ]}
    for liv, L in (("b2", "B2"), ("a2", "A2")):
        qd, g = f"plida_{liv}_quaderno", f"plida_{liv}"
        parole = Q(qd, "Numero di parole")
        if liv == "b2":
            righe = [("Ascoltare", "4 parti, 18 domande", "50 minuti"), ("Leggere", "4 parti, 15 domande", "70 minuti"),
                     ("Scrivere", f"2 esercizi di scrittura guidata; nel Quaderno: {parole}", "60 minuti"),
                     ("Parlare", "prova orale", "circa 15 minuti")]
            frasi = f"{Q(qd, 'La prova Ascoltare')} {Q(qd, 'La prova Leggere')} {Q(qd, 'La prova Scrivere')}"
            tempi_faq = "Ascoltare 50 minuti (4 parti, 18 domande), Leggere 70 minuti (4 parti, 15 domande), Scrivere 60 minuti (2 testi guidati), Parlare circa 15 minuti"
            uso = uso_b2
        else:
            righe = [("Ascoltare", "2 parti, 15 domande", "25 minuti circa"), ("Leggere", "3 parti, 12 domande", "40 minuti"),
                     ("Scrivere", f"2 esercizi di scrittura guidata; nel Quaderno: {parole}", "40 minuti"),
                     ("Parlare", "prova orale", "circa 15 minuti")]
            frasi = f"{Q(qd, 'La prova Ascoltare')} {Q(qd, 'La prova Leggere')} {Q(qd, 'La prova Scrivere')}"
            tempi_faq = "Ascoltare 25 minuti circa (2 parti, 15 domande), Leggere 40 minuti (3 parti, 12 domande), Scrivere 40 minuti (2 testi guidati), Parlare circa 15 minuti"
            uso = uso_a2.replace('<a href="../a2/">le prove d\'esempio A2 di tutti gli enti</a>',
                                 'per quel permesso la Società Dante Alighieri ha un esame apposito, il PLIDA A2 inItalia: lo trovi nelle <a href="../a2/#plida">prove d\'esempio A2 di tutti gli enti</a>')
        P[f"plida-{liv}"] = {
            "gruppi": (g,), "livello": L, "bottone": f"I 6 file PLIDA {L}",
            "titolo": f"PLIDA {L} prova d'esempio: PDF, audio e criteri ufficiali",
            "h1": f"PLIDA {L}: la prova d'esempio ufficiale, PDF, audio e criteri di valutazione",
            "desc": (f"PLIDA {L}: la prova d'esempio ufficiale gratis della Dante Alighieri, 6 file (2 ZIP e 4 PDF) con audio e criteri. "
                     "Durata delle prove e punti per superare."),
            "lead": (f"Secondo la pagina ufficiale «Preparati all'esame» del PLIDA (Società Dante Alighieri), sezione «Scarica i materiali», letta il {v}, "
                     f"i materiali ufficiali del PLIDA {L} sono gratis e sono {conta(g)}: la prova d'esempio con l'audio, il Quaderno delle specifiche, "
                     "una prova di scrittura commentata, i criteri di valutazione di Scrivere e Parlare e l'esempio del PLIDA Juniores."),
            "esame": (f"<p>Il Quaderno delle specifiche PLIDA {L} ({Q(qd, 'Livello PLIDA')}) scrive: {frasi} L'orale: {Q(qd, 'La prova Parlare')}.</p>"
                      + tabella_prove(righe)
                      + f"<p>Per superare, il Quaderno scrive che {Q(qd, 'è necessario ottenere')} I candidati che non superano una o più abilità, fino a tre, "
                      f"{Q(qd, 'possono recuperarle')}.</p>"
                      + fonte(G, "plida_prepara", qd)),
            "uso": uso,
            "faq": [
                (f"Dove trovo una prova d'esempio PLIDA {L} in PDF?",
                 f"Sul sito del PLIDA (Società Dante Alighieri), nella pagina «Preparati all'esame», sezione «Scarica i materiali», livello {L}. "
                 "La prova d'esempio è uno zip con 4 file: il fascicolo di ascolto e lettura, la prova Scrivere e la prova Parlare in PDF, più l'audio in MP3. "
                 "In questa pagina trovi il link diretto a tutti i 6 file del livello."),
                (f"Quanto dura l'esame PLIDA {L}?", f"Secondo il Quaderno delle specifiche PLIDA {L}: {tempi_faq}."),
                (f"Quanti punti servono per superare il PLIDA {L}?",
                 f"Secondo il Quaderno delle specifiche PLIDA {L} serve un punteggio di almeno 18 su 30 in ogni abilità: Ascoltare, Leggere, Scrivere e Parlare."),
                (f"Nel PLIDA {L} si può rifare solo una parte?",
                 "Sì. Secondo il Quaderno delle specifiche, chi non supera le prove di una o più abilità, fino a tre, può recuperarle nei 18 mesi successivi."),
                (f"Il PLIDA {L} serve per la cittadinanza?",
                 "No: per la cittadinanza è richiesto il livello B1." + (" Per il permesso di soggiorno UE per soggiornanti di lungo periodo serve il livello A2." if liv == "a2" else "")),
            ]}
    P["celi-3"] = {
        "gruppi": ("celi_3",), "livello": "B2", "bottone": "I 9 documenti CELI 3",
        "titolo": "CELI 3 (B2) prove d'esame: gli esempi ufficiali del CVCL",
        "h1": "CELI 3 (B2): gli esempi d'esame ufficiali e i documenti del CVCL",
        "desc": "CELI 3 (B2): cosa pubblica il CVCL di Perugia, 2 esempi d'esame in zip e 7 documenti PDF, dove si scaricano, come si supera l'esame, a cosa serve.",
        "lead": (f"Secondo la pagina ufficiale «Esami CELI generici» del CVCL (Università per Stranieri di Perugia), letta il {v}, per il CELI 3 (livello B2) il CVCL "
                 "pubblica 9 file: 2 esempi d'esame in zip e 7 documenti PDF su competenze, struttura della prova, punteggi e foglio delle risposte. "
                 "I file si scaricano dalla pagina del CVCL: da qui non c'è un link diretto, perché non siamo riusciti ad aprirli."),
        "esame": (f"<p>Il CVCL scrive: {Q('celi_generici', 'Il CELI 3 attesta')} {Q('celi_generici', 'Al livello B2 i candidati')}. "
                  f"I CELI generici sono {Q('celi_generici', 'rivolti ad adulti scolarizzati')}. La pagina porta la data {Q('celi_generici', 'Ultimo aggiornamento')}.</p>"
                  f"<p>Il Regolamento degli esami CELI scrive che dal CELI 3 la parte scritta ha anche la competenza linguistica ({Q('celi_regolamento', 'Competenza Linguistica')}), "
                  "oltre a comprensione della lettura, produzione scritta e comprensione dell'ascolto; poi c'è la parte orale. Sul risultato: "
                  f"{Q('celi_regolamento', 'Tre sono i gradi')} {Q('celi_regolamento', 'I gradi D')} Chi supera solo lo scritto o solo l'orale può "
                  f"{Q('celi_regolamento', 'capitalizzare per un anno')}.</p>"
                  '<p class="ris-nota">Durata e punteggi di ogni prova sono nei documenti «struttura e descrizione della prova» e «valutazione e punteggi» elencati dal CVCL: '
                  "non li abbiamo aperti, quindi qui non li riportiamo.</p>"
                  + fonte(G, "celi_generici", "celi_regolamento")),
        "uso": (f"<p>Il CVCL scrive che il Ministero {Q('celi_generici', 'riconosce il CELI 3')}. Per la cittadinanza basta il B1: "
                '<a href="../celi/">CELI 2 i cittadinanza, gli esempi ufficiali</a> · <a href="../celi-2/">CELI 2 (B1), file per file</a> · '
                '<a href="../b2/">le prove d\'esempio B2 di tutti gli enti</a>.</p>'),
        "faq": [
            ("Dove trovo le prove d'esame CELI 3 in PDF?",
             "Sulla pagina ufficiale «Esami CELI generici» del CVCL (Università per Stranieri di Perugia), nella parte sul CELI 3, sotto «Documenti correlati»: "
             "ci sono due esempi d'esame in zip e sette documenti PDF. Qui non mettiamo link diretti perché non siamo riusciti ad aprire i file: si scaricano dalla pagina del CVCL."),
            ("Quali documenti pubblica il CVCL per il CELI 3?",
             "Competenze richieste, struttura e descrizione della prova, facsimile del foglio delle risposte, valutazione e punteggi, tabella di conversione dei punteggi, "
             "competenze e punteggi dell'orale, competenze e punteggi dello scritto, più due esempi di prova d'esame in zip."),
            ("Come si supera il CELI 3?",
             "Secondo il Regolamento degli esami CELI il risultato è espresso in cinque gradi: A, B e C indicano che l'esame è superato, D ed E che non è superato. "
             "Chi supera solo la parte scritta o solo la parte orale può tenere il risultato per un anno e rifare la parte insufficiente pagando il 70% della tassa."),
            ("A cosa serve il CELI 3?",
             "Il CVCL scrive che il Ministero riconosce il CELI 3 come certificato valido per attestare la conoscenza dell'italiano necessaria per iscriversi all'università "
             "in Italia, nel contingente che ogni università destina agli studenti stranieri."),
            ("Il CELI 3 serve per la cittadinanza?", "Per la cittadinanza è richiesto il livello B1: l'esame del CVCL per la cittadinanza è il CELI 2 i cittadinanza."),
        ]}
    P["celi-1"] = {
        "gruppi": ("celi_1i", "celi_1"), "livello": "A2", "bottone": "I 18 documenti CELI 1",
        "titolo": "CELI 1 (A2) prove d'esame: gli esempi ufficiali del CVCL",
        "h1": "CELI 1 e CELI 1 i (A2): gli esempi d'esame ufficiali e i documenti del CVCL",
        "desc": "CELI 1 e CELI 1 i (A2): cosa pubblica il CVCL di Perugia, 2 esempi d'esame in zip per esame più i documenti PDF. Struttura, durata e risultato.",
        "lead": (f"Secondo le pagine ufficiali «Esami CELI immigrati» e «Esami CELI generici» del CVCL (Università per Stranieri di Perugia), lette il {v}, "
                 "il CVCL ha due esami di livello A2 e per ognuno pubblica 2 esempi d'esame in zip e 7 documenti PDF: il CELI 1 i, per chi vive in Italia, e il CELI 1 generico. "
                 "I file si scaricano dalle pagine del CVCL: da qui non c'è un link diretto, perché non siamo riusciti ad aprirli."),
        "esame": ("<h3>CELI 1 i (A2, immigrati)</h3>"
                  f"<p>Gli esami CELI i sono per {Q('celi_immigrati', 'cittadini stranieri legati')} e, scrive il CVCL, servono anche a "
                  f"{Q('celi_immigrati', 'rappresentare un titolo idoneo')}. Il CELI 1 i e il CELI 2 i cittadinanza, {Q('celi_immigrati', 'in particolare nella parte orale')}.</p>"
                  + tabella_prove([
                      ("Prove A", "comprensione della lettura", "primo fascicolo"),
                      ("Prove B", "interazione scritta", "primo fascicolo"),
                      ("Prove C", "comprensione dell'ascolto", "secondo fascicolo"),
                      ("Prova orale", "con i materiali che il CVCL chiama «input orale celi A2 (pdf)»", "a parte")], ("Prova", "Che cos'è", "Dove"))
                  + f"<p>La pagina scrive: {Q('celi_immigrati', 'Numero fascicoli')}; {Q('celi_immigrati', 'Contenuto del primo fascicolo')}; "
                  f"{Q('celi_immigrati', 'Contenuto del secondo fascicolo')}; {Q('celi_immigrati', 'Durata totale')}. La pagina porta la data {Q('celi_immigrati', 'Ultimo aggiornamento')}.</p>"
                  + fonte(G, "celi_immigrati")
                  + "<h3>CELI 1 (A2, generico)</h3>"
                  f"<p>Il CVCL scrive: {Q('celi_generici', 'Il CELI 1 attesta')} {Q('celi_generici', 'Al livello A2 i candidati')}. "
                  f"I CELI generici sono {Q('celi_generici', 'rivolti ad adulti scolarizzati')}.</p>"
                  f"<p>Per tutti e due gli esami il Regolamento degli esami CELI scrive: {Q('celi_regolamento', 'Per i livelli A1 e A2')} "
                  f"Chi supera solo lo scritto o solo l'orale può {Q('celi_regolamento', 'capitalizzare per un anno')}.</p>"
                  '<p class="ris-nota">Durata e punteggi del CELI 1 generico sono nei documenti «struttura e descrizione della prova» e «valutazione e punteggi» elencati dal CVCL: '
                  "non li abbiamo aperti, quindi qui non li riportiamo.</p>"
                  + fonte(G, "celi_generici", "celi_regolamento")),
        "uso": uso_a2,
        "faq": [
            ("Dove trovo le prove d'esame CELI 1 in PDF?",
             "Sul sito del CVCL (Università per Stranieri di Perugia): gli esempi del CELI 1 i sono nella pagina «Esami CELI immigrati», quelli del CELI 1 generico nella pagina "
             "«Esami CELI generici», sotto «Documenti correlati». Per ogni esame ci sono due esempi d'esame in zip. Qui non mettiamo link diretti perché non siamo riusciti "
             "ad aprire i file: si scaricano dalle pagine del CVCL."),
            ("Che differenza c'è tra CELI 1 e CELI 1 i?",
             "Sono tutti e due di livello A2. Il CELI 1 è un esame generico, per adulti scolarizzati. Il CELI 1 i è pensato per cittadini stranieri che vivono in Italia "
             "e, scrive il CVCL, soprattutto nella parte orale ha prove che fanno riferimento alla vita sociale e civile in Italia."),
            ("Quanto dura l'esame CELI 1 i?",
             "Secondo la pagina «Esami CELI immigrati» del CVCL la durata totale dell'esame è di 2 ore e 10 minuti. I fascicoli sono due: il primo con le prove A "
             "(comprensione della lettura) e B (interazione scritta), il secondo con le prove C (comprensione dell'ascolto); poi c'è la prova orale."),
            ("Come viene comunicato il risultato del CELI 1?",
             "Secondo il Regolamento degli esami CELI, per i livelli A1 e A2 il risultato finale viene comunicato come positivo o negativo, senza graduazione."),
            ("Il CELI 1 serve per la cittadinanza?",
             "No: per la cittadinanza è richiesto il livello B1 (per il CVCL, il CELI 2 i cittadinanza). Il livello A2 serve per il permesso di soggiorno UE per soggiornanti di lungo periodo."),
        ]}
    return P


# ---------------------------------------------------------------- pagina
def pagina(G, slug, c, prossime):
    nome = NOMI_PAGINE[slug]
    ente = D["gruppi"][c["gruppi"][0]]["ente"]
    jsonld, faq_html = G.faq_html_e_jsonld(c["faq"])
    b1 = {"CILS": ("../cils/", "CILS B1 Cittadinanza: l'esempio d'esame ufficiale"), "CELI": ("../celi/", "CELI 2 i cittadinanza: gli esempi d'esame ufficiali"),
          "PLIDA": ("../plida/", "PLIDA B1: la prova d'esempio ufficiale")}[ente]
    corpo = f"""<section class="hero">
{G.briciole(("EsameB1", "../../"), ("Prove d'esempio", "../"), (nome, None))}
<span class="occhiello">{G.ic("libro")}Fonti ufficiali {escape(ente)} · controllato il {V(G)}</span>
<h1>{escape(c["h1"])}</h1>
<p class="lead">{escape(c["lead"])}</p>
<div class="azioni"><a class="btn" href="#file">{G.ic("archivio")}{escape(c["bottone"])}</a><a class="btn btn-2" href="#esame">{G.ic("lista")}Com'è fatto l'esame</a></div>
</section>
<section>
<h2 id="file">{G.ic("archivio")}{escape(nome)}: i file ufficiali, uno per uno</h2>
<p class="small">Ogni link apre la pagina o il file sul sito dell'ente: qui non copiamo niente. I file sono gratis.</p>
{tabella_file(G, *c["gruppi"])}
{fonte(G, *dict.fromkeys(D["gruppi"][g]["fonte"] for g in c["gruppi"]))}
</section>
<section class="ris-sez">
<h2 id="esame">{G.ic("lista")}{escape(nome)}: com'è fatto l'esame e come si supera</h2>
{c["esame"]}
</section>
<section class="ris-sez">
<h2 id="a-cosa-serve">{G.ic("info")}A cosa serve il livello {c["livello"]}</h2>
{c["uso"]}
<p>Stai preparando l'esame B1 per la cittadinanza? Parti da qui: <a href="{b1[0]}">{escape(b1[1])}</a>.</p>
{G.libro_mini("../../", CLIC_LIBRO)}
</section>
{come_usare(G, scritto_e_orale=ente != "CELI")}
<div class="due">
<section>
<h2 id="date">{G.ic("cal")}Le prossime date dell'esame B1</h2>
{G.lista_sessioni(prossime[:4], con_filtri=False)}
<p><a href="../../#date">Tutte le date B1</a>. Le date degli esami {c["livello"]} sono nei calendari ufficiali degli enti.</p>
</section>
<aside>{G.modulo()}</aside>
</div>
<section>
<h2 id="domande">{G.ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<p class="small">{NOTA}</p>
<h2>{G.ic("libro")}Altri esempi ufficiali</h2>
{altri_link(slug)}
<h2>{G.ic("info")}Altre guide</h2>
{G.link_guide("../../", salta="esempi/")}
</section>"""
    G.pagina(f"esempi/{slug}/index.html", G.titolo_pagina(c["titolo"]), G.descrizione_pagina(c["desc"]), corpo, jsonld)
    PAGINE.append(f"esempi/{slug}/")


# ---------------------------------------------------------------- ingresso
def carica(G):
    global D
    D = json.loads((G.DATI / "esempi_ufficiali.json").read_text(encoding="utf-8"))


def genera(G, prossime):
    carica(G)
    PAGINE.clear()
    C = contenuti(G)
    for slug in SLUG:
        pagina(G, slug, C[slug], prossime)
    return list(PAGINE)


def controlli(G):
    """Ogni testo tra «» delle 6 pagine è una frase citata o il nome di una fonte; ogni domanda del JSON-LD è visibile; ogni file con
    link diretto dei dati è in una pagina e punta al sito dell'ente; nessun link a www.unistrapg.it (file non aperti); il riquadro del
    libro c'è una volta sola, con l'etichetta dei clic giusta; la data del controllo è nella pagina."""
    da_fonti = (" ".join(c["testo"].replace('"', "") for c in D["citazioni"]) + " " + " ".join(f["nome"] for f in D["fonti"].values())
                + " «Preparati all'esame» «Scarica i materiali» «Prove Liv. B2» «Prove Liv. A2 standard» «Prove Liv. A2 integrazione in Italia» "
                "«Esami CELI generici» «Esami CELI immigrati»").lower()
    host_enti = ("cils.unistrasi.it", "cms.plida.dante.global")
    errori = []
    for p in PAGINE:
        h = (G.SITO / p / "index.html").read_text(encoding="utf-8")
        main = h[h.find("<main"):h.find("</main>")]
        testo = unescape(re.sub(r"<[^>]+>", "", G._RE_LIBRO.sub("", main)))
        for frase in re.findall(r"«([^»]+)»", testo):
            if frase.lower() not in da_fonti:
                errori.append(f"{p}: il testo tra virgolette «{frase}» non è tra le frasi citate")
        ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        for q in json.loads(ld.group(1))["mainEntity"]:
            if escape(q["name"]) not in main or escape(q["acceptedAnswer"]["text"]) not in main:
                errori.append(f"{p}: domanda frequente non visibile: {q['name']}")
        libro = re.findall(r'<a [^>]*data-libro-proprio="si"[^>]*>', main)
        if len(libro) != 2 or any(f'data-goatcounter-click="esameb1.eu/clic/{CLIC_LIBRO}"' not in x for x in libro):
            errori.append(f"{p}: riquadro del libro assente, doppio o con un'altra etichetta dei clic")
        for u in re.findall(r'href="(https?://[^"]+)"', main):
            u = unescape(u)
            if "//www.unistrapg.it" in u or "uniroma3.it/wp-content" in u:
                errori.append(f"{p}: link vietato (file non aperto): {u}")
            if re.search(r"\.(pdf|mp3|zip)$", u, re.I) and G.host(u) not in host_enti:
                errori.append(f"{p}: link a un file fuori dai siti degli enti: {u}")
        if f'controllato il {V(G)}' not in main:
            errori.append(f"{p}: manca la data di controllo")
    tutte = " ".join((G.SITO / p / "index.html").read_text(encoding="utf-8") for p in PAGINE)
    for g in D["gruppi"].values():
        for f in g["file"]:
            if f.get("url") and escape(f["url"]) not in tutte:
                errori.append(f"file di dati/esempi_ufficiali.json non usato in nessuna pagina: {f['url']}")
    if errori:
        raise SystemExit("ERRORI NELLE PAGINE «ESEMPI UFFICIALI» (genera_ufficiali.py):\n" + "\n".join(errori))
    return len(PAGINE)
