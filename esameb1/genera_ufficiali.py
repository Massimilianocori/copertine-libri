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
5/12/2026 (revisione): PLIDA B2 e PLIDA A2 non nascono più dallo stesso ciclo: ogni pagina è scritta sul suo Quaderno delle specifiche
(parti, esercizi, tempi, parole, orale) e sulle FAQ ufficiali del PLIDA (a che cosa serve il certificato; fonte «plida_faq», letta con il
client semplice dall'indirizzo da cui la pagina prende il testo). Misura: gruppi di 6 parole in comune tra le due pagine dal 75% al 42%.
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
        # 23/12/2026: per i file CELI non aperti la descrizione era «Documento elencato dal CVCL.» su ogni riga; lo dice già la nota sotto la tabella
        generica = not g.get("link_diretti", True) and f["contenuto"] == "documento elencato dal CVCL"
        cosa = "" if generica else f'<span class="cosa">{escape(f["contenuto"][0].upper() + f["contenuto"][1:])}.</span>'
        righe.append(
            f'<tr><td>{G.eb(g["ente"])}</td><td data-l="Esame">{escape(g["esame"])}</td>'
            f'<td data-l="Parte">{escape(f["parte"])}</td>'
            f'<td data-l="Formato"><strong>{f["formato"]}</strong>{" · " + escape(dettagli) if dettagli else ""}</td>'
            f'<td data-l="File">{link}{cosa}</td></tr>')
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
    return (testa + f'<div class="fonte">{G.ic("doc")}<span>File sul sito {escape(" e ".join(siti))} · link controllati il {V(G)}</span></div>')


# 23/12/2026 (somiglianza tra le pagine di /esempi/): al posto dei tre consigli uguali in tutte le pagine d'esempio, una frase con il link
# a /esempi/#esercitarti (i cinque consigli degli enti per il B1: tempi e ordine delle prove, ascolto, foglio delle risposte, parole, orale;
# la frase dice che sono regole scritte per il B1) e i passi propri di ogni esame, scritti sui file e sulle frasi ufficiali della pagina.
def come_usare(G, nome, passi):
    voci = "".join(f"<li><div><strong>{escape(t)}</strong><p>{x}</p></div></li>" for t, x in passi)
    return f"""<section>
<h2 id="come-usare">{G.ic("matita")}Cosa farne</h2>
<p>Come fare una prova d'esempio dall'inizio alla fine (tempi veri e ordine delle prove, ascolto, foglio delle risposte, parole da contare, orale), con le regole che gli enti scrivono per il B1:
<a href="../#esercitarti">come esercitarti</a>. Qui quello che cambia con il {escape(nome)}.</p>
<ol class="passi">
{voci}
</ol>
</section>"""


def tabella_prove(righe, colonne=("Prova", "Com'è fatta", "Tempo")):
    assert all(len(r) == len(colonne) for r in righe), colonne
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
    # 5/12/2026 (revisione): niente più «il B2 è il livello chiesto di solito per l'università» senza fonte. CILS B2: la frase del CVCL sul suo
    # esame B2 (la stessa della pagina CELI 3), detta per quello che è; PLIDA B2: le FAQ ufficiali del PLIDA (più sotto, nella pagina).
    uso_b2 = (f"<p>Per la cittadinanza basta il B1. Sul livello B2 e l'università le frasi ufficiali che abbiamo letto parlano di altri esami: il CVCL di Perugia "
              f"scrive che il Ministero {Q('celi_generici', 'riconosce il CELI 3')} (il CELI 3 è l'esame B2 del CVCL: {A('celi_generici')}, letta il {v}), e le FAQ del PLIDA parlano del <a href=\"../plida-b2/\">PLIDA B2 o C1</a>. "
              "Per il CILS B2 non abbiamo letto una frase così sulle pagine del Centro CILS: chiedi all'università a cui ti iscrivi quale certificato accetta. "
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
        # 23/12/2026: dove sta il B2 tra il B1 standard e il C1 del Centro CILS (tempi e parole dei quaderni, già nelle pagine B1 standard e C1);
        # sezione dopo «Cosa farne», sotto il riquadro del libro, che così resta dove era nella pagina
        "scala": ("Tra il B1 e il C1: che cosa cambia nel CILS",
                  "<p>Con il CILS UNO-B1 standard il DUE-B2 ha in comune la scala dei punti e i tempi scritti nei quaderni: 50 minuti per la lettura, 1 ora per le strutture, "
                  "1 ora e 10 minuti per la scrittura. Cresce il testo da scrivere: nel B1 i due fogli chiedono da 100 a 120 e da 50 a 80 parole, nel B2 il primo ne chiede da 120 a 140. "
                  'Al TRE-C1 si allungano i tempi: lettura 1 ora e 10 minuti, strutture 1 ora e 15, scrittura 1 ora e 30. '
                  '<a href="../cils-b1-standard/">CILS B1 standard</a> · <a href="../c1/#cils">CILS TRE-C1</a></p>'),
        "uso": uso_b2,
        "passi": [
            ("Lettura e strutture: 1 ora e 50 minuti di fila",
             "Nel quaderno del candidato (19 pagine) la comprensione della lettura ha 3 prove in 50 minuti e l'analisi delle strutture di comunicazione 4 prove in 1 ora: "
             "è il blocco più lungo dello scritto, fallo senza fermarti."),
            ("Due testi in 1 ora e 10 minuti",
             "Il foglio della prima prova di scrittura chiede da 120 a 140 parole, il secondo foglio ha un'altra traccia. Decidi prima quanti minuti dare a ognuno."),
            ("All'orale guarda l'orologio",
             "Conversazione di 2-3 minuti ed esposizione di circa un minuto e mezzo, da solo davanti all'esaminatore. Registrati e riascoltati con i criteri di attribuzione dei punteggi (3 pagine)."),
            ("Conta i punti abilità per abilità",
             "Le soluzioni (2 pagine) coprono ascolto, lettura e strutture. Servono almeno 11 punti su 20 in ognuna delle cinque abilità: una sola sotto 11 e il certificato non c'è, anche con un buon totale."),
        ],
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
        # 23/12/2026: dove sta l'A2 tra l'A1 e il B1 del Centro CILS (soglie e parole già nelle pagine A1 e B1 standard), dopo «Cosa farne»
        "scala": ("Tra l'A1 e il B1: che cosa cambia nel CILS",
                  "<p>Dall'A1 all'A2 le soglie non si muovono, né nello standard (7 punti su 12 per abilità) né nei moduli per l'integrazione (10 in ascolto e orale, 7 in lettura e scrittura). "
                  "Il salto è al B1 standard: ogni abilità vale 20 punti e se ne devono prendere 11, e la prima prova di scrittura chiede da 100 a 120 parole, contro le 40-60 dell'A2. "
                  '<a href="../a1/">Prove d\'esempio A1</a> · <a href="../cils-b1-standard/">CILS B1 standard</a></p>'),
        "uso": uso_a2,
        "passi": [
            ("Prima scegli l'esame",
             "Integrazione in Italia: quattro abilità, senza la prova di grammatica e senza capitalizzazione. Standard: cinque abilità da 12 punti, con l'analisi delle strutture "
             "in una prova a parte. Allenati sull'esempio dell'esame a cui ti iscrivi."),
            ("Integrazione in Italia: un'ora e mezza di scritto",
             "Sommando i tempi del quaderno (9 pagine): ascolto 20 minuti, lettura 30, scrittura 40. Nella scrittura descrivi un'immagine con 40-60 parole e rispondi a 3 messaggi "
             "con 15-30 parole ciascuno."),
            ("Integrazione: niente soluzioni, usa le trascrizioni",
             "Dopo l'ascolto rileggi le trascrizioni (2 pagine) e segna quello che non avevi capito. Qui ascolto e orale valgono 18 punti, lettura e scrittura 12: ascolto e orale pesano di più."),
            ("Standard: correggi con le chiavi",
             "Solo l'A2 standard ha il PDF delle soluzioni (2 pagine). Il quaderno (16 pagine) è della sessione di giugno 2017; il primo foglio di scrittura chiede da 40 a 60 parole."),
        ],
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
    # 5/12/2026 (revisione): PLIDA B2 e PLIDA A2 erano un ciclo con lo stesso testo (73-75% dei gruppi di 6 parole in comune).
    # Ora ogni pagina è scritta sul suo Quaderno delle specifiche: parti, esercizi, tempi, parole, orale, a chi serve. Titolo, H1 e description invariati.
    qb, qa = "plida_b2_quaderno", "plida_a2_quaderno"
    P["plida-b2"] = {
        "gruppi": ("plida_b2",), "livello": "B2", "bottone": "I 6 file PLIDA B2",
        "titolo": "PLIDA B2 prova d'esempio: PDF, audio e criteri ufficiali",
        "h1": "PLIDA B2: la prova d'esempio ufficiale, PDF, audio e criteri di valutazione",
        "desc": ("PLIDA B2: la prova d'esempio ufficiale gratis della Dante Alighieri, 6 file (2 ZIP e 4 PDF) con audio e criteri. "
                 "Durata delle prove e punti per superare."),
        "lead": (f"Secondo la pagina ufficiale «Preparati all'esame» del PLIDA (Società Dante Alighieri), sezione «Scarica i materiali», letta il {v}, "
                 f"i materiali ufficiali del PLIDA B2 sono gratis e sono {conta('plida_b2')}. Il Quaderno delle specifiche descrive un esame di circa 3 ore e un quarto: "
                 "Ascoltare 50 minuti, Leggere 70, Scrivere 60 (due testi da 160 a 200 parole) e Parlare circa 15."),
        "esame": (f"<p>Il Quaderno delle specifiche ({Q(qb, 'Livello PLIDA')}, 67 pagine) dice che cosa verifica l'esame: se il candidato "
                  f"{Q(qb, 'è in grado di comprendere le idee fondamentali')}. Le prove sono quattro. Sommando i tempi scritti nel Quaderno "
                  "(50 + 70 + 60 + 15 minuti) l'esame dura circa 3 ore e un quarto.</p>"
                  "<h3>Ascoltare: 50 minuti, 4 parti, 18 domande</h3>"
                  f"<p>{Q(qb, 'La prova Ascoltare')} Gli audio sono {Q(qb, 'registrazioni tratte da tv')}</p>"
                  + tabella_prove([
                      ("Prima parte", f"{Q(qb, '4 monologhi')}, circa 7 minuti", "abbinare ogni testo all'audio", "4"),
                      ("Seconda parte", "3 brani, monologhi o dialoghi, circa 14 minuti", "completare frasi scegliendo tra 3 opzioni", "6"),
                      ("Terza parte", "1 brano lungo, circa 10 minuti", "completare frasi scegliendo tra 3 opzioni", "4"),
                      ("Quarta parte", "2 monologhi, circa 8 minuti", "completare frasi con un abbinamento", "4")],
                      ("Parte", "Che cosa ascolti", "Esercizio", "Domande"))
                  + "<h3>Leggere: 70 minuti, 4 testi, 15 domande</h3>"
                  f"<p>{Q(qb, 'La prova Leggere')} Ogni parte ha testi di circa 500 parole. {Q(qb, 'I testi della prova Leggere')}</p>"
                  + tabella_prove([
                      ("Prima parte", "1 testo espositivo o descrittivo", "completare frasi scegliendo tra 4 opzioni", "3"),
                      ("Seconda parte", "2 testi argomentativi o espositivi sullo stesso tema", "completare una griglia", "5"),
                      ("Terza parte", "1 testo argomentativo", Q(qb, "incastro di paragrafi"), "3"),
                      ("Quarta parte", "1 testo scientifico o specialistico", "abbinare ogni domanda a un paragrafo", "4")],
                      ("Parte", "Che cosa leggi", "Esercizio", "Domande"))
                  + "<h3>Scrivere: 60 minuti, due testi da 160 a 200 parole</h3>"
                  f"<p>{Q(qb, 'La prova Scrivere')} Per tutti e due i testi il Quaderno scrive: {Q(qb, 'Numero di parole')} "
                  f"La prima parte è una {Q(qb, 'scrittura guidata di un testo informativo')}: si parte da un testo o da grafici e si segue una scaletta. "
                  f"Nell'esempio del Quaderno la traccia comincia così: {Q(qb, 'Scrivi su un sito')} La seconda parte è una {Q(qb, 'scrittura guidata di un testo argomentativo')}: "
                  f"{Q(qb, 'il candidato sceglie fra due tracce')}. Attenzione alla lunghezza: il Quaderno scrive che la prova scritta non è valida, e viene annullata, "
                  f"se il numero di parole di una o di entrambe le parti è {Q(qb, 'inferiore a quanto richiesto')}.</p>"
                  "<h3>Parlare: circa 15 minuti, un'interazione e un monologo</h3>"
                  f"<p>La prova Parlare ha {Q(qb, 'una parte di presentazione')}. {Q(qb, 'Solo la seconda e la terza parte')} "
                  f"Nell'interazione {Q(qb, 'i due candidati devono accordarsi')}. Nel monologo si riferisce quello che si è letto e si dice la propria opinione: "
                  f"{Q(qb, 'Alla fine del monologo')} Interazione e monologo durano ognuno {Q(qb, 'minimo 3 / massimo 4 minuti')}.</p>"
                  "<h3>Punti: 30 per prova, 18 per superarla</h3>"
                  f"<p>Per Ascoltare e per Leggere il Quaderno scrive: {Q(qb, 'I punti disponibili sono 30')} Le domande non valgono tutte uguale: "
                  f"{Q(qb, 'chi risponde correttamente')}. Per superare l'esame {Q(qb, 'è necessario ottenere')} "
                  f"I candidati che non superano una o più abilità, fino a tre, {Q(qb, 'possono recuperarle')}.</p>"
                  + fonte(G, "plida_prepara", qb)),
        "uso": (f"<p>Nelle FAQ ufficiali del PLIDA la Società Dante Alighieri scrive: {Q('plida_faq', 'I Certificati PLIDA possono')} tra gli usi elencati ci sono "
                f"{Q('plida_faq', 'richiedere il visto di studio')} e {Q('plida_faq', 'iscriversi all')}. Ogni università decide che cosa chiede: prima di iscriverti all'esame, "
                f"chiedi alla segreteria quale livello vuole. Anche le prove guardano allo studio: tra i contesti del livello il Quaderno mette {Q(qb, 'all’università')} e "
                f"{Q(qb, 'a convegni e seminari')}, e tra i testi orali {Q(qb, 'Lezioni universitarie')}.</p>"
                + fonte(G, "plida_faq", qb)
                + '<p>Per la cittadinanza basta il B1. <a href="../b2/">Le prove d\'esempio B2 di tutti gli enti</a> · <a href="../">le prove d\'esempio B1 per la cittadinanza</a> · '
                '<a href="../../esonero-test-italiano/">quali titoli esonerano dal B1</a>.</p>'),
        "passi": [
            ("Apri prima il Quaderno delle specifiche",
             "Sono 67 pagine: l'esempio di prova d'esame comincia a pagina 39, i testi degli ascolti sono a pagina 62 e le soluzioni a pagina 67."),
            ("Fai Leggere con l'orologio",
             "70 minuti per quattro testi di circa 500 parole. Nella terza parte devi rimettere al loro posto i paragrafi di un testo argomentativo: è l'esercizio da provare di più."),
            ("Scrivi i due testi e conta le parole",
             f"Da 160 a 200 parole ognuno, in 60 minuti in tutto. Poi confronta: nel Quaderno c'è un {Q(qb, 'Esempio di prova realizzata')}, e tra i file c'è una prova Scrivere commentata di 27 pagine."),
            ("Prepara il monologo",
             "Tre minuti per prepararti, poi parli da 3 a 4 minuti e rispondi a una domanda. I criteri di valutazione dell'orale sono in un PDF di una pagina."),
        ],
        "faq": [
            ("Dove trovo una prova d'esempio PLIDA B2 in PDF?",
             "Sul sito del PLIDA (Società Dante Alighieri), nella pagina «Preparati all'esame», sezione «Scarica i materiali», livello B2. "
             "La prova d'esempio è uno zip con 4 file: il fascicolo di ascolto e lettura, la prova Scrivere e la prova Parlare in PDF, più l'audio in MP3. "
             "In questa pagina trovi il link diretto a tutti i 6 file del livello."),
            ("Quanto dura l'esame PLIDA B2?",
             "Secondo il Quaderno delle specifiche PLIDA B2: Ascoltare 50 minuti (4 parti, 18 domande), Leggere 70 minuti (4 parti, 15 domande), "
             "Scrivere 60 minuti (2 testi guidati), Parlare circa 15 minuti. In tutto circa 3 ore e un quarto."),
            ("Quante parole bisogna scrivere nel PLIDA B2?",
             "Due testi, ognuno da un minimo di 160 a un massimo di 200 parole: uno informativo o espositivo e uno argomentativo, con due tracce tra cui scegliere. "
             "Secondo il Quaderno delle specifiche la prova scritta viene annullata se una delle due parti ha meno parole di quelle richieste."),
            ("Com'è la prova orale del PLIDA B2?",
             "Dura circa 15 minuti. Dopo una breve presentazione, che non viene valutata, ci sono un'interazione, in cui due candidati devono trovare un accordo, e un monologo "
             "su materiali da leggere: ognuno dura da 3 a 4 minuti, con 3 minuti di preparazione."),
            # 23/12/2026 (somiglianza PLIDA A2 - PLIDA B2): al posto di «Quanti punti servono» (stessa regola, stesse parole nelle due pagine) una domanda propria del B2
            ("Nel PLIDA B2 tutte le domande valgono uguale?",
             "No. Il Quaderno delle specifiche PLIDA B2 scrive che in Ascoltare e in Leggere chi risponde correttamente alle domande più difficili ottiene più punti. "
             "In ognuna delle due prove i punti sono 30 e ne servono 18, come nelle altre abilità."),
            ("Il PLIDA B2 serve per l'università o per la cittadinanza?",
             "Nelle FAQ ufficiali del PLIDA, tra gli usi dei certificati, ci sono il visto di studio (PLIDA B2) e l'iscrizione all'università (PLIDA B2 o C1): "
             "chiedi all'università quale livello vuole. Per la cittadinanza è richiesto il livello B1."),
        ]}
    P["plida-a2"] = {
        "gruppi": ("plida_a2",), "livello": "A2", "bottone": "I 6 file PLIDA A2",
        "titolo": "PLIDA A2 prova d'esempio: PDF, audio e criteri ufficiali",
        "h1": "PLIDA A2: la prova d'esempio ufficiale, PDF, audio e criteri di valutazione",
        "desc": ("PLIDA A2: la prova d'esempio ufficiale gratis della Dante Alighieri, 6 file (2 ZIP e 4 PDF) con audio e criteri. "
                 "Durata delle prove e punti per superare."),
        "lead": (f"Per il PLIDA A2 la Società Dante Alighieri pubblica gratis {conta('plida_a2')} nella sezione «Scarica i materiali» della pagina ufficiale "
                 f"«Preparati all'esame», letta il {v}. È un esame corto, circa 2 ore: 15 domande di ascolto in 25 minuti, 12 di lettura in 40, "
                 "due messaggi da 55 a 75 parole in 40 minuti e un colloquio di circa 15."),
        "esame": (f"<p>Il PLIDA A2 verifica se il candidato {Q(qa, 'riesce a comprendere frasi isolate')}: lo scrive il Quaderno delle specifiche "
                  f"({Q(qa, 'Livello PLIDA')}, 77 pagine). I tempi scritti nel Quaderno, sommati, fanno circa 2 ore (25 + 40 + 40 + 15 minuti).</p>"
                  + tabella_prove([
                      ("Ascoltare", "2 parti, 15 domande",
                       f"Prima parte: {Q(qa, '6 brevi dialoghi')}, con un {Q(qa, 'test a scelta multipla')} (6 domande, circa 5 minuti). "
                       f"Seconda parte: tre gruppi di tre {Q(qa, 'messaggi vocali')} da abbinare a un'immagine (9 domande, circa 15 minuti).", "25 minuti circa"),
                      ("Leggere", "3 parti, 12 domande",
                       "Annunci, pubblicità e dépliant da abbinare (3 domande); volantini da completare scegliendo da una lista (4 domande); "
                       "cinque testi brevi con 3 risposte tra cui scegliere (5 domande).", "40 minuti"),
                      ("Scrivere", "2 messaggi",
                       f"Prima parte: {Q(qa, 'Scrittura guidata di e-mail')} Seconda parte: {Q(qa, 'Scrittura guidata di un’e-mail')} Per ognuna: {Q(qa, 'Numero di parole')}", "40 minuti"),
                      ("Parlare", "presentazione e 2 parti",
                       "Una presentazione di circa un minuto, poi un'interazione e un'intervista, ognuna da 3 a 4 minuti con 3 minuti di preparazione.", "circa 15 minuti")],
                      ("Prova", "Quanto è lunga", "Che cosa devi fare", "Tempo"))
                  + "<h3>Ascolto e lettura: testi di tutti i giorni</h3>"
                  f"<p>{Q(qa, 'La prova Ascoltare')} A questo livello gli audio sono {Q(qa, 'copioni registrati in studio')}. "
                  f"{Q(qa, 'La prova Leggere')} I testi vengono da materiali veri, semplificati dove serve: {Q(qa, 'La percentuale di semplificazione')} "
                  f"Sui punti: {Q(qa, 'Il valore di ogni risposta esatta')} {Q(qa, 'Ogni risposta errata')}</p>"
                  "<h3>Scrivere: un messaggio e un'e-mail</h3>"
                  f"<p>{Q(qa, 'La prova Scrivere')} Nell'esempio del Quaderno la prima traccia comincia così: {Q(qa, 'Un tuo amico/una tua amica')} "
                  "Devi lasciargli un messaggio: dove vai e quando torni, che cosa deve comprare e che cosa deve fare in casa. "
                  "Nella seconda parte rispondi a un'e-mail che ti chiede notizie di te, della famiglia o del lavoro.</p>"
                  "<h3>Parlare: una presentazione, un'interazione e un'intervista</h3>"
                  f"<p>La prova ha {Q(qa, 'una parte di presentazione')}; la presentazione non viene valutata. {Q(qa, 'Il candidato si presenta brevemente')} "
                  f"Nell'interazione, per esempio, i due candidati {Q(qa, 'si mettono d’accordo')}. Nell'intervista: {Q(qa, 'Il candidato sceglie uno dei temi')}.</p>"
                  "<h3>Come si supera</h3>"
                  f"<p>Il Quaderno scrive che {Q(qa, 'è necessario ottenere')} Chi non supera una, due o tre abilità non rifà tutto l'esame: i candidati "
                  f"{Q(qa, 'possono recuperarle')}.</p>"
                  + fonte(G, "plida_prepara", qa)),
        "uso": (f"<p>L'A2 è il livello della vita quotidiana: tra i contesti delle prove il Quaderno mette {Q(qa, 'al mercato')} e {Q(qa, 'in uffici pubblici')}. "
                f"Nelle FAQ ufficiali del PLIDA, tra gli usi dei certificati, c'è {Q('plida_faq', 'richiedere il permesso di soggiorno UE')}. "
                f"Per quel permesso però la Società Dante Alighieri indica un esame apposito: {Q('plida_faq', 'Iscriviti all’esame PLIDA A2 inItalia')} "
                f"{Q('plida_faq', 'Il certificato PLIDA A2 è valido')} I materiali del PLIDA A2 inItalia sono nelle <a href=\"../a2/#plida\">prove d'esempio A2 di tutti gli enti</a>.</p>"
                + fonte(G, "plida_faq", qa)
                + '<p><a href="../../test-italiano-a2/">Il test di italiano A2 in Prefettura: come funziona</a> · <a href="../../carta-di-soggiorno/">Carta di soggiorno: requisiti e documenti</a>. '
                'Per la cittadinanza serve invece il B1: <a href="../">le prove d\'esempio B1</a>.</p>'),
        "passi": [
            ("Comincia dall'ascolto",
             "Nello zip della prova d'esempio c'è l'audio in MP3. Nella prima parte scegli tra tre disegni, nella seconda abbini i messaggi vocali alle immagini: in tutto 25 minuti circa."),
            ("Scrivi due messaggi corti",
             f"Da 55 a 75 parole ognuno, in 40 minuti in tutto. Poi guarda come vengono valutati: nel Quaderno c'è un {Q(qa, 'Esempio di prova realizzata')} e, da pagina 63, "
             "una prova Scrivere valutata e commentata; tra i file c'è anche una prova commentata di 23 pagine."),
            ("Prepara la presentazione e un tema per l'intervista",
             "All'orale ti presenti in circa un minuto, poi risolvi un compito con un altro candidato o con l'intervistatore e rispondi a domande su un tema che scegli tu."),
            ("Controlla le risposte",
             "Il Quaderno delle specifiche ha 77 pagine: l'esempio di prova d'esame comincia a pagina 38, i testi degli ascolti sono a pagina 74 e le soluzioni a pagina 77."),
        ],
        "faq": [
            ("Dove scarico la prova d'esempio PLIDA A2?",
             "Dalla pagina «Preparati all'esame» del sito PLIDA (Società Dante Alighieri): nella sezione «Scarica i materiali» scegli il livello A2. "
             "Qui sopra c'è il link diretto a ognuno dei 6 file: lo zip della prova d'esempio ha il fascicolo di ascolto e lettura, la prova Scrivere, la prova Parlare e l'audio."),
            ("Quanto dura l'esame PLIDA A2 e quante domande ha?",
             "Secondo il Quaderno delle specifiche PLIDA A2: Ascoltare 25 minuti circa (2 parti, 15 domande), Leggere 40 minuti (3 parti, 12 domande), "
             "Scrivere 40 minuti (2 testi guidati), Parlare circa 15 minuti. In tutto circa 2 ore."),
            ("Quante parole si scrivono nel PLIDA A2?",
             "Due testi corti, ognuno da un minimo di 55 a un massimo di 75 parole: un messaggio o un'e-mail su istruzioni date, e la risposta a un'e-mail con notizie su di te."),
            ("Che cosa si fa all'orale del PLIDA A2?",
             "Ci si presenta in circa un minuto, con l'aiuto dell'intervistatore; poi c'è un'interazione, con un altro candidato o con l'intervistatore, e un'intervista su un tema "
             "scelto dal candidato. La presentazione non viene valutata. In tutto circa 15 minuti."),
            # 23/12/2026 (somiglianza PLIDA A2 - PLIDA B2): al posto di «Quanti punti servono» (stessa regola, stesse parole nelle due pagine) una domanda propria dell'A2
            ("Nel PLIDA A2 una risposta sbagliata toglie punti?",
             "No: secondo il Quaderno delle specifiche PLIDA A2 una risposta errata, omessa o doppia vale 0 punti, e quanto vale ogni risposta esatta è scritto all'inizio di ogni parte. "
             "Per superare l'esame servono almeno 18 punti su 30 in ogni abilità."),
            ("Il PLIDA A2 vale per il permesso di soggiorno o per la cittadinanza?",
             "Per il permesso di soggiorno UE per soggiornanti di lungo periodo le FAQ ufficiali del PLIDA indicano l'esame PLIDA A2 inItalia. "
             "Per la cittadinanza è richiesto il livello B1."),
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
        "passi": [
            ("Apri prima la struttura della prova",
             "Tra i 9 file che il CVCL elenca per il CELI 3 ci sono struttura e descrizione della prova, valutazione e punteggi e la tabella di conversione dei punteggi. Non li abbiamo aperti: scaricali dalla pagina del CVCL insieme agli esempi."),
            ("Due esempi: uno per capire, uno per misurarti",
             "Il CVCL elenca due esempi d'esame in zip. Fai il primo per vedere le prove; tieni il secondo per dopo, per vedere se sei migliorato."),
            ("Allenati anche sulla competenza linguistica",
             "Rispetto al CELI 2, dal CELI 3 la parte scritta ha anche la competenza linguistica, oltre a lettura, scrittura e ascolto. "
             "Per la valutazione il CVCL elenca due documenti separati, competenze e punteggi dello scritto e dell'orale."),
            ("Leggi il risultato in lettere",
             "A, B e C vogliono dire esame superato, D ed E non superato. Se superi solo lo scritto o solo l'orale, tieni il risultato per un anno e rifai la parte che manca."),
        ],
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
        "passi": [
            ("CELI 1 i o CELI 1 generico",
             "Il CELI 1 i è per chi vive in Italia e, soprattutto all'orale, parla di vita sociale e civile; il CELI 1 è per adulti scolarizzati. "
             "Gli esempi stanno su due pagine diverse del CVCL: scarica quelli del tuo esame."),
            ("CELI 1 i: due fascicoli in 2 ore e 10 minuti",
             "Nel primo fascicolo la lettura (prove A) e l'interazione scritta (prove B), nel secondo l'ascolto (prove C). Falli di seguito, come all'esame, poi passa all'orale."),
            ("Per l'orale ci sono quattro documenti",
             "Per il CELI 1 i la pagina del CVCL elenca, oltre agli esempi, input orale celi A2, vademecum celi orale, vademecum celi A2 e criteri di valutazione orale. "
             "Non li abbiamo aperti: scaricali insieme agli esempi e leggili prima di provare la parte orale."),
            ("Il risultato non ha lettere",
             "Per A1 e A2 il Regolamento scrive solo positivo o negativo. Se superi solo lo scritto o solo l'orale, la parte superata vale per un anno."),
        ],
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
{come_usare(G, nome, c["passi"])}
{f'<section class="ris-sez"><h2 id="scala">{G.ic("lista")}{escape(c["scala"][0])}</h2>{c["scala"][1]}</section>' if c.get("scala") else ""}
<section>
<h2 id="date">{G.ic("cal")}Le date dell'esame {escape(nome)}</h2>
<p>{c.get("date", f"Le date degli esami {c['livello']} sono nei calendari ufficiali degli enti.")} Date, costi e sedi {escape(ente)}: <a href="../../ente/{ente.lower()}/">la pagina {escape(ente)}</a>. Le date B1 di CILS, CELI, PLIDA e CERT.IT, con le scadenze, sono in un posto solo: <a href="../../#date">tutte le date B1</a>.</p>
</section>
<section>
<h2 id="domande">{G.ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<p class="small">{NOTA}</p>
</section>"""
    # 23/12/2026 (somiglianza tra le pagine di /esempi/, come C1 e C2 il 21/12): l'elenco delle date B1, uguale in tutte le pagine, diventa
    # una frase con il link al calendario della home; modulo «Avvisami», altri esempi e guide stanno dopo il <main>. Link e modulo invariati.
    dopo_main = f"""<div class="due">
<nav aria-label="Altri esempi e guide">
<section>
<h2>{G.ic("libro")}Altri esempi ufficiali</h2>
{altri_link(slug)}
<h2>{G.ic("info")}Altre guide</h2>
{G.link_guide("../../", salta="esempi/")}
</section>
</nav>
<aside>{G.modulo()}</aside>
</div>"""
    G.pagina(f"esempi/{slug}/index.html", G.titolo_pagina(c["titolo"]), G.descrizione_pagina(c["desc"]), corpo, jsonld, dopo_main=dopo_main)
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
        # 29/12/2026 (pacchetto finale, audit punto 5): le 6 pagine «ente × livello» non B1 sono unite con un 301 in /esempi/a2/ e
        # /esempi/b2/ (dati/struttura.json, «rinvii»); il codice resta per riaprirle.
        if f"esempi/{slug}/" not in G.RINVII:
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
        for q in G.faq_di(p):  # 29/12/2026: FAQPage tolto dal JSON-LD, le domande restano visibili
            if escape(q["name"]) not in main or escape(q["acceptedAnswer"]["text"]) not in main:
                errori.append(f"{p}: domanda frequente non visibile: {q['name']}")
        libro = re.findall(r'<a [^>]*data-libro-proprio="si"[^>]*>', main)
        if p not in G.LIBRO_DIRETTO:  # 27/12/2026 (piano di recupero 5.11): niente libro B1 nelle pagine degli altri livelli
            if libro:
                errori.append(f"{p}: riquadro del libro B1 in una pagina di un altro livello")
        elif len(libro) != 2 or any(f'data-goatcounter-click="esameb1.eu/clic/{CLIC_LIBRO}"' not in x for x in libro):
            errori.append(f"{p}: riquadro del libro assente, doppio o con un'altra etichetta dei clic")
        for u in re.findall(r'href="(https?://[^"]+)"', main):
            u = unescape(u)
            if "//www.unistrapg.it" in u or "uniroma3.it/wp-content" in u:
                errori.append(f"{p}: link vietato (file non aperto): {u}")
            if re.search(r"\.(pdf|mp3|zip)$", u, re.I) and G.host(u) not in host_enti:
                errori.append(f"{p}: link a un file fuori dai siti degli enti: {u}")
        if not re.search(r"controllat[oaie] il " + re.escape(V(G)), main):  # 29/12/2026: la data una volta sola, in qualunque forma
            errori.append(f"{p}: manca la data di controllo")
    tutte = " ".join((G.SITO / p / "index.html").read_text(encoding="utf-8") for p in PAGINE)
    for g in (D["gruppi"].values() if PAGINE else ()):  # 29/12/2026: con le 6 pagine tolte (301) i dati restano, senza pagina
        for f in g["file"]:
            if f.get("url") and escape(f["url"]) not in tutte:
                errori.append(f"file di dati/esempi_ufficiali.json non usato in nessuna pagina: {f['url']}")
    if errori:
        raise SystemExit("ERRORI NELLE PAGINE «ESEMPI UFFICIALI» (genera_ufficiali.py):\n" + "\n".join(errori))
    return len(PAGINE)
