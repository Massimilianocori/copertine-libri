"""Pagina /cpia/ di EsameB1: i CPIA letti, uno per sezione (20/11/2026; dal 14/12/2026 una pagina sola).
Idea n. 4 di studio-business/intelaiatura/fronti-2026-11-14-nostri-dati.md.

    /cpia/            una pagina: tabella dei CPIA in ordine di ricerche misurate, poi una sezione per CPIA (ancora = slug):
                      nome e codice ufficiali, sedi e indirizzi, cosa scrive su corsi di italiano, test A2 della Prefettura,
                      esami di certificazione, iscrizione

Fino al 14/12/2026 ogni CPIA aveva una pagina sua (/cpia/<slug>/): 12 pagine con la stessa struttura, somiglianza 0,60 tra loro e
nessuna visita. Dopo il rifiuto di AdSense per «contenuti di scarso valore» sono diventate sezioni di questa pagina; i vecchi
indirizzi rinviano qui con un 301 (dati/struttura.json, netlify.toml scritto da genera.py).

Fonti, solo ufficiali: l'anagrafe delle scuole statali del Ministero (dati aperti, dati.istruzione.it) per nome, codice, sedi,
indirizzi ed email; il sito di ogni CPIA per tutto il resto. Ogni testo tra «» è una frase di dati/cpia.json copiata parola per
parola dalla pagina indicata, con la data di lettura. Quello che il sito del CPIA non scrive è detto in «Cosa non abbiamo trovato»:
la pagina non deduce niente. Le sedi d'esame B1 vengono da dati/sedi.json (elenchi ufficiali degli enti).
Le ricerche misurate sono in dati/parole_cpia.json (ordine della tabella).
Chiamato da main() di genera.py: genera(G, prossime) e controlli(G)."""
import json
import re
from html import escape, unescape

D = None       # dati/cpia.json
PAROLE = None  # dati/parole_cpia.json
TEMI = [
    ("corsi", "Corsi di italiano per stranieri", "lista",
     "una frase sui corsi di italiano per stranieri (livelli A1, A2, B1)"),
    ("test_a2", "Test di italiano A2 per la carta di soggiorno", "doc",
     "una frase sul test di italiano A2 della Prefettura (permesso UE per soggiornanti di lungo periodo)"),
    ("certificazioni", "Esami di certificazione (B1 per la cittadinanza)", "ok",
     "una frase sugli esami di certificazione di italiano (CILS, CELI, PLIDA, CERT.IT)"),
    ("iscrizione", "Come iscriversi", "info",
     "una frase su come ci si iscrive"),
]
NOTA = ("Informazioni, non consulenza: questa pagina riporta i dati dell'anagrafe delle scuole del Ministero e le frasi scritte dal CPIA sul suo sito. "
        "Non siamo il CPIA e non siamo collegati alla scuola: orari, date e posti li decide la scuola. Prima di andare, controlla sul sito ufficiale o chiama la segreteria.")


# ---------------------------------------------------------------- strumenti
def bello(testo):
    """L'anagrafe scrive tutto in maiuscolo: «VIA PONTANO 43» diventa «Via Pontano 43». Le sigle restano come sono."""
    def parola(m):
        p = m.group(0)
        if p in ("CPIA", "CTP", "IC", "SMS", "IIS", "ITIS", "IPSIA", "ITC", "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XX", "XXV", "XXIII", "XXIV"):
            return p
        return p[0] + p[1:].lower()
    return re.sub(r"[A-Za-zÀ-ÿ]+", parola, testo).replace(" Di ", " di ").replace(" Del ", " del ").replace(" Della ", " della ") \
        .replace(" Dei ", " dei ").replace(" E ", " e ").replace("C/O", "c/o").replace("C/o", "c/o")


def volume(c):
    return PAROLE["parole"][c["ricerca"]]


def cit(c, x):
    """Frase citata. 'pubblicata_il' (sulla frase): è un avviso con una data; 'nota' (sulla frase): avvertenza nostra, per esempio
    «avviso temporaneo, può cambiare»; 'revisione' (sulla fonte): data dell'ultima revisione scritta nella pagina del CPIA."""
    f = c["fonti"][x["fonte"]]
    prima = []
    if x.get("pubblicata_il"):
        prima.append(f"Avviso del {GD(x['pubblicata_il'])}")
    if x.get("nota"):
        prima.append(escape(x["nota"][0].upper() + x["nota"][1:]))
    etichetta = f'<strong>{" · ".join(prima)}</strong> · ' if prima else ""
    rivista = f' · la pagina dice: ultima revisione {GD(f["revisione"])}' if f.get("revisione") else ""
    # 29/12/2026 (pacchetto finale, audit punto 3): la data di lettura sotto ogni frase solo se è diversa da quella del CPIA, che è
    # scritta una volta, nella riga delle fonti in fondo alla sezione
    letta = f' · letta il {GD(f["letta_il"])}' if f["letta_il"] != c["letto_il"] else ""
    return (f'<blockquote style="margin:10px 0;padding:10px 14px;border-left:4px solid var(--brand);background:var(--surface);border-radius:8px;min-width:0">'
            f'<p style="margin:0 0 6px;overflow-wrap:anywhere">«{escape(x["testo"])}»</p>'
            f'<footer class="small" style="overflow-wrap:anywhere">{etichetta}Dal sito del CPIA, {"" if f["nome"] == "pagina iniziale" else "pagina "}'
            f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>{letta}{rivista}</footer></blockquote>')


def indirizzo(s):
    """Indirizzo di una sede dell'anagrafe; il CAP si scrive solo se l'anagrafe lo ha (in alcune righe è «Non Disponibile»)."""
    return f'{bello(s["indirizzo"])}, {s["cap"] + " " if s.get("cap") else ""}{bello(s["comune"])}'


def a_capo(faq_html):
    """Le risposte delle domande frequenti possono contenere indirizzi web lunghi: a 375 px devono andare a capo."""
    return faq_html.replace("<p>", '<p style="overflow-wrap:anywhere">')


def GD(iso):
    return _G.data_breve(iso)


def fonte_anagrafe(G):
    a = D["anagrafe"]
    return (f'<div class="fonte">{G.ic("doc")}<span>Fonte: <a href="{escape(a["pagina"])}" rel="noopener">{escape(a["nome"])}</a>, '
            f'anno scolastico {escape(a["anno_scolastico"])} · letta il {G.data_breve(a["letta_il"])}</span></div>')


def sedi_esame(G, c):
    """Sedi d'esame degli enti (dati/sedi.json) che portano il nome di questo CPIA: [(sede, ...)]. Si ferma se una voce non c'è più."""
    trovate = []
    for v in c.get("sedi_esame", []):
        mie = [s for s in G.sedi if s["ente"] == v["ente"] and s["nome"] == v["nome"]]
        if not mie:
            raise SystemExit(f"genera_cpia: la sede d'esame «{v['nome']}» ({v['ente']}) di {c['slug']} non è più in dati/sedi.json")
        trovate.append(mie[0])
    return trovate


def riga_sede(s):
    return (f'<tr><td>{escape(bello(s["nome"]))}<br><small>codice {escape(s["codice"])}</small></td>'
            f'<td data-l="Indirizzo">{escape(indirizzo(s))}</td>'
            f'<td data-l="Tipo">{escape(s["tipo"])}</td></tr>')


def blocco_tema(G, c, chiave, titolo, icona, cosa):
    voci = c["citazioni"].get(chiave, [])
    if voci:
        corpo = '<p>Il sito del CPIA scrive:</p>' + "".join(cit(c, x) for x in voci)
    else:
        corpo = (f'<p>Nelle pagine del sito del CPIA elencate in fondo alla sezione non abbiamo trovato {cosa}. '
                 f'Non vuol dire che il servizio non c\'è: chiedi alla segreteria o guarda il <a href="{escape(c["sito"])}" rel="noopener">sito ufficiale</a>.</p>')
    return f'<h4 id="{c["slug"]}-{chiave.replace("_", "-")}">{G.ic(icona)}{titolo}</h4>{corpo}{extra_tema(G, c, chiave)}'


def link_sedi_esame(G, c):
    """Dove sono le sedi d'esame della città del CPIA: la pagina città se c'è, altrimenti la provincia in /sedi/ (14/12/2026)."""
    x = next(x for x in G.citta if x["slug"] == c["citta_slug"])
    if G.citta_indicizzata(x):
        return f'<a href="../citta/{x["slug"]}/">esame B1 per la cittadinanza a {escape(c["citta"])}</a>'
    return f'<a href="../sedi/#{G.ancora_sedi(x["provincia"])}">sedi d\'esame B1 in provincia di {escape(G.nome_provincia(x))}</a>'


def extra_tema(G, c, chiave):
    if chiave == "certificazioni":
        mie = sedi_esame(G, c)
        dove = link_sedi_esame(G, c)
        if mie:
            voci = "".join(
                f'<li>{G.eb(s["ente"])} {escape(s["nome"])}, {escape((s.get("indirizzo") or "indirizzo non scritto").rstrip(","))}, {escape(s["citta"])} · '
                f'<a href="{escape(s["fonte"])}" rel="noopener">elenco ufficiale {escape(s["ente"])}</a>, letto il {GD(s["verificato_il"])}</li>' for s in mie)
            return (f'<p>Negli elenchi ufficiali degli enti certificatori questo CPIA compare come sede d\'esame:</p><ul>{voci}</ul>'
                    f'<p class="small">Indirizzo come scritto nell\'elenco dell\'ente: può essere diverso da quello dell\'anagrafe. '
                    f'L\'elenco dice che è una sede dell\'ente, non in quali sessioni fa l\'esame B1 per la cittadinanza: chiedilo al CPIA. '
                    f'Tutte le sedi della zona: {dove}.</p>')
        return (f'<p>Negli elenchi ufficiali degli enti certificatori non abbiamo trovato una sede con il nome di questo CPIA. '
                f'Le sedi della zona: {dove}.</p>')
    return ""


# ---------------------------------------------------------------- pagina
def blocco_cpia(G, c):
    """Un CPIA dentro la pagina /cpia/ (14/12/2026: prima era una pagina a sé, /cpia/<slug>/, ora rinviata qui con un 301)."""
    a = D["anagrafe"]
    centrale = c["sedi"][0]
    n = len(c["sedi"])
    carc = c["sedi_carcerarie"]
    dove = indirizzo(centrale)
    mancano = [cosa for chiave, _, _, cosa in TEMI if not c["citazioni"].get(chiave)]
    non_scritto = "".join(f"<li>{escape(x[0].upper() + x[1:])}.</li>" for x in mancano + c.get("non_scritto", []))
    temi = "".join(blocco_tema(G, c, *t) for t in TEMI)
    contatti = [("Nome ufficiale", f'{escape(c["nome_anagrafe"])}<br><small>così è scritto nell\'anagrafe del Ministero</small>'),
                ("Codice della scuola", f'{escape(c["codice"])}<br><small>codice meccanografico</small>'),
                ("Sede centrale", escape(dove)),
                ("Sito ufficiale", f'<a href="{escape(c["sito"])}" rel="noopener">{escape(G.host(c["sito"]))}</a><br><small>{escape(c["sito_nota"])}</small>')]
    if c.get("email"):
        contatti.append(("Email della scuola", f'<a href="mailto:{escape(c["email"])}">{escape(c["email"])}</a><br><small>dall\'anagrafe del Ministero</small>'))
    schede = "".join(f'<div class="fatto"><div class="f-et">{G.ic("info")}<span>{t}</span></div><p>{v}</p></div>' for t, v in contatti)
    return f"""<article class="cpia-blocco" id="{c["slug"]}">
<h3>{G.ic("edificio")}{escape(c["nome"])}</h3>
<p>Il {escape(c["nome"])} (nome ufficiale «{escape(c["nome_anagrafe"])}», codice {escape(c["codice"])}) ha la sede centrale in {escape(dove)}.
Nell'anagrafe delle scuole del Ministero per l'anno scolastico {escape(a["anno_scolastico"])} ha {n} {"sede aperta" if n == 1 else "sedi aperte"} al pubblico{f" e {carc} {'sede' if carc == 1 else 'sedi'} in carcere" if carc else ""}.</p>
<div class="fatti">{schede}</div>
<details><summary>{"La sede" if n == 1 else f"Le {n} sedi"} del {escape(c["nome"])}, con gli indirizzi{G.ic("giu")}</summary>
<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Sede</th><th scope="col">Indirizzo</th><th scope="col">Tipo</th></tr></thead>
<tbody>{"".join(riga_sede(s) for s in c["sedi"])}</tbody></table></div>
{f'<p class="small">{"Le " + str(carc) + " sedi dentro gli istituti penitenziari non sono in elenco: non sono aperte al pubblico." if carc > 1 else "La sede dentro l&#x27;istituto penitenziario non è in elenco: non è aperta al pubblico."}</p>' if carc else ""}
</details>
{temi}
<h4 id="{c["slug"]}-non-scritto">{G.ic("attenzione")}Cosa non abbiamo trovato</h4>
{f'<ul>{non_scritto}</ul>' if non_scritto else '<p>Per i quattro temi il sito del CPIA scrive almeno una frase. Orari, date dei corsi e posti liberi cambiano: chiedili alla segreteria.</p>'}
<p class="small">Pagine del sito del CPIA lette il {GD(c["letto_il"])}: {" · ".join(f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>' for f in c["fonti"].values())}.
<a class="btn btn-2" style="margin-top:8px" href="{escape(c["sito"])}" rel="noopener">{G.ic("freccia")}Sito ufficiale del {escape(c["nome"])}</a></p>
<p class="small"><a href="#elenco">Torna all'elenco dei CPIA</a></p>
</article>"""


def pagina_indice(G, prossime):
    a = D["anagrafe"]
    ordinati = sorted(D["cpia"], key=lambda c: (-volume(c), c["nome"]))
    si = lambda c, k: "scritto sul sito" if c["citazioni"].get(k) else "non trovato sul sito"

    def esami(c):
        enti = sorted({v["ente"] for v in c.get("sedi_esame", [])})
        return si(c, "certificazioni") + (f'<br><small>in elenco {"/".join(enti)}</small>' if enti else "")
    righe = "".join(
        f'<tr><td><a href="#{c["slug"]}"><strong>{escape(c["nome"])}</strong></a><br><small>codice {escape(c["codice"])}</small></td>'
        f'<td data-l="Sede centrale">{escape(bello(c["sedi"][0]["comune"]))}<br><small>{len(c["sedi"])} {"sede" if len(c["sedi"]) == 1 else "sedi"} in anagrafe</small></td>'
        f'<td data-l="Test A2">{si(c, "test_a2")}</td><td data-l="Esami di certificazione">{esami(c)}</td></tr>' for c in ordinati)
    faq = [("Che cos'è un CPIA?",
            "CPIA vuol dire Centro provinciale per l'istruzione degli adulti: è una scuola statale per adulti. "
            f"Nell'anagrafe delle scuole statali del Ministero per l'anno scolastico {a['anno_scolastico']} i CPIA sono {a['n_cpia']}, ognuno con il suo codice e con più sedi."),
           ("Come trovo il CPIA vicino a me?",
            f"In questa pagina ci sono i {len(ordinati)} CPIA più cercati, con tutte le sedi e gli indirizzi dell'anagrafe del Ministero. "
            "Per gli altri CPIA puoi cercare la scuola nel portale del Ministero «Scuola in Chiaro» o chiedere al tuo Comune."),
           ("Al CPIA si fa il test di italiano A2 per la carta di soggiorno?",
            "Il test A2 si prenota con una domanda alla Prefettura, che poi comunica dove e quando farlo. Molti CPIA scrivono sul loro sito che il test si svolge nelle loro sedi: "
            "nella tabella vedi per quali CPIA abbiamo trovato la frase, e nella sezione di ogni CPIA la leggi parola per parola."),
           ("Al CPIA si può fare l'esame B1 per la cittadinanza?",
            "Solo se quel CPIA è sede d'esame di uno degli enti certificatori (CILS, CELI, PLIDA, CERT.IT). Nella sezione di ogni CPIA trovi quello che scrive la scuola "
            "e le sedi che compaiono negli elenchi ufficiali degli enti.")]
    jsonld, faq_html = G.faq_html_e_jsonld(faq)
    faq_html = a_capo(faq_html)
    corpo = f"""<section class="hero">
{G.briciole(("EsameB1", "../"), ("CPIA", None))}
<span class="occhiello">{G.ic("scudo")}Anagrafe del Ministero e siti dei CPIA · letti il {GD(D["letto_il"])}</span>
<h1>CPIA: sedi, corsi di italiano, test A2 ed esami in {len(ordinati)} città</h1>
<p class="lead">Per {len(ordinati)} CPIA (Centri provinciali per l'istruzione degli adulti) trovi qui il nome e il codice ufficiali, tutte le sedi con l'indirizzo,
quello che la scuola scrive su corsi di italiano per stranieri, test A2 ed esami di certificazione, e come iscriversi.
I dati vengono dall'anagrafe delle scuole del Ministero (anno scolastico {escape(a["anno_scolastico"])}) e dal sito di ogni CPIA, letti il {GD(D["letto_il"])}.</p>
</section>
<section>
<h2 id="elenco">{G.ic("lista")}I {len(ordinati)} CPIA di questa pagina</h2>
<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">CPIA</th><th scope="col">Sede centrale</th><th scope="col">Test A2</th><th scope="col">Esami di certificazione</th></tr></thead>
<tbody>{righe}</tbody></table></div>
{fonte_anagrafe(G)}
<p class="small">«Scritto sul sito» vuol dire che abbiamo trovato una frase sul sito del CPIA e la riportiamo qui sotto, nella sua sezione. «Non trovato sul sito» non vuol dire che il servizio non c'è.
«In elenco CILS/CELI/PLIDA» vuol dire che una sede con il nome di quel CPIA è nell'elenco ufficiale delle sedi d'esame di quell'ente.
Per ora {len(ordinati)} CPIA su {a["n_cpia"]}: abbiamo cominciato da quelli più cercati.</p>
</section>
<section>
<h2 id="come-leggere">{G.ic("info")}Come leggere le sezioni dei CPIA</h2>
<ul>
<li><strong>Nome, codice, sedi e indirizzi</strong> vengono dall'anagrafe delle scuole statali del Ministero. «Centro territoriale» è il nome che l'anagrafe dà alle sedi dove si fanno i corsi (spesso dentro un'altra scuola).
L'anagrafe non scrive orari e telefoni delle sedi, e l'elenco può essere diverso da quello del sito del CPIA, perché le sedi dei corsi cambiano durante l'anno.</li>
<li><strong>Le frasi tra virgolette</strong> sono copiate parola per parola dal sito del CPIA, con il link alla pagina; il giorno della lettura è nella riga delle fonti in fondo a ogni sezione.</li>
<li><strong>Il test di italiano A2</strong> si prenota con una domanda alla Prefettura, non al CPIA: nella guida al <a href="../test-italiano-a2/">test di italiano A2</a> trovi come funziona e chi non deve farlo
(<a href="../esonero-test-italiano/">esonero</a>); i requisiti della <a href="../carta-di-soggiorno/">carta di soggiorno</a> sono in un'altra guida.</li>
<li><strong>«Cosa non abbiamo trovato»</strong>: abbiamo letto le pagine elencate in fondo a ogni sezione, non tutto il sito. La segreteria del CPIA ha la risposta.</li>
</ul>
<style>.cpia-blocco{{margin:26px 0 0;padding-top:18px;border-top:2px solid var(--line-2);min-width:0}}.cpia-blocco h3{{margin-top:0}}.cpia-blocco h4{{margin:18px 0 6px}}</style>
{"".join(blocco_cpia(G, c) for c in ordinati)}
</section>
<div class="due">
<section>
<h2 id="date">{G.ic("cal")}Le prossime date dell'esame B1 per la cittadinanza</h2>
{G.lista_sessioni(prossime[:6], con_filtri=False)}
<p><a href="../#date">Tutte le date</a> · <a href="../sedi/">Le sedi d'esame, provincia per provincia</a> · <a href="../test-italiano-a2/">Il test di italiano A2</a></p>
</section>
<aside>{G.modulo()}</aside>
</div>
<section>
<h2 id="domande">{G.ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<p class="small">{NOTA}</p>
<h2>{G.ic("info")}Altre guide</h2>
{G.link_guide("../")}
</section>"""
    G.pagina("cpia/index.html", "CPIA: sedi, corsi di italiano e test A2 città per città",
             f"CPIA: per {len(ordinati)} centri nome e codice ufficiali, sedi e indirizzi, corsi di italiano, test A2, esami e iscrizione. Dati del Ministero e dei siti dei CPIA.",
             corpo, jsonld)


# ---------------------------------------------------------------- dati, generazione, controlli
_G = None


def carica(G):
    global D, PAROLE, _G
    _G = G
    D = json.loads((G.DATI / "cpia.json").read_text(encoding="utf-8"))
    PAROLE = json.loads((G.DATI / "parole_cpia.json").read_text(encoding="utf-8"))


def controlli_dati(G):
    """Prima di scrivere le pagine: i dati di dati/cpia.json sono completi e coerenti. Si ferma con l'elenco dei problemi."""
    e = []
    a = D["anagrafe"]
    for k in ("pagina", "file", "nome", "anno_scolastico", "letta_il", "n_cpia"):
        if not a.get(k):
            e.append(f"anagrafe: manca «{k}»")
    if not a.get("pagina", "").startswith("https://dati.istruzione.it/"):
        e.append("anagrafe: la fonte non è dati.istruzione.it")
    slug_citta = {c["slug"] for c in G.citta}
    visti = set()
    for c in D["cpia"]:
        p = c.get("slug", "?")
        for k in ("slug", "codice", "nome", "nome_anagrafe", "citta", "citta_slug", "ricerca", "sito", "sito_nota", "letto_il", "titolo", "titolo_h1", "descrizione", "sedi", "fonti", "citazioni"):
            if c.get(k) in (None, "", [], {}) and k != "citazioni":
                e.append(f"{p}: manca «{k}»")
        if p in visti or c["codice"] in visti:
            e.append(f"{p}: slug o codice doppio")
        visti |= {p, c["codice"]}
        if not re.fullmatch(r"[A-Z]{2}MM[0-9A-Z]{6}", c["codice"]):
            e.append(f"{p}: codice «{c['codice']}» non è un codice meccanografico di CPIA")
        if c["sedi"][0]["codice"] != c["codice"] or c["sedi"][0]["tipo"] != "sede centrale":
            e.append(f"{p}: la prima sede non è la sede centrale")
        for s in c["sedi"]:
            if not all(s.get(k) for k in ("codice", "nome", "indirizzo", "comune", "tipo")) or not re.fullmatch(r"\d{5}|", s.get("cap", "?")):
                e.append(f"{p}: sede incompleta o CAP non valido {s.get('codice')}")
            if "CARCER" in (s["nome"] + " " + s["indirizzo"]).upper():
                e.append(f"{p}: la sede {s['codice']} è in un carcere: non va tra le sedi aperte al pubblico")
        if c["citta_slug"] not in slug_citta:
            e.append(f"{p}: non esiste la pagina città «{c['citta_slug']}»")
        if not PAROLE["parole"].get(c["ricerca"]):
            e.append(f"{p}: la ricerca «{c['ricerca']}» non è misurata con volume maggiore di 0 (dati/parole_cpia.json)")
        if not c["titolo"].lower().startswith(c["ricerca"].lower()):
            e.append(f"{p}: il titolo non comincia con la ricerca misurata «{c['ricerca']}»")
        for tema, parola in (("test_a2", "test A2"), ("certificazioni", "esami"), ("corsi", "corsi di italiano"), ("iscrizione", "iscrizioni")):
            if not c["citazioni"].get(tema) and any(parola in c[k] for k in ("titolo", "titolo_h1", "descrizione")):
                e.append(f"{p}: titolo o descrizione promettono «{parola}» ma sul sito del CPIA non abbiamo trovato una frase")
        if not c["sito"].startswith("https://") or not c.get("codice_sul_sito"):
            e.append(f"{p}: sito non https o codice della scuola non ritrovato sul sito")
        for k, f in c["fonti"].items():
            if not f.get("url", "").startswith("https://") or not f.get("nome") or not re.fullmatch(r"\d{4}-\d\d-\d\d", f.get("letta_il", "")):
                e.append(f"{p}: fonte «{k}» senza indirizzo, nome o data di lettura")
            elif (G.host(f["url"]).removeprefix("www.") != G.host(c["sito"]).removeprefix("www.")
                  # alcuni CPIA tengono pagine su Google Sites dentro il loro dominio: sites.google.com/<dominio del CPIA>/...
                  and not f["url"].startswith("https://sites.google.com/" + G.host(c["sito"]).removeprefix("www.") + "/")):
                e.append(f"{p}: la fonte «{k}» non è sul sito del CPIA")
        for tema, voci in c["citazioni"].items():
            if tema not in {t[0] for t in TEMI}:
                e.append(f"{p}: tema sconosciuto «{tema}»")
            for x in voci:
                if x.get("pubblicata_il") and not re.fullmatch(r"\d{4}-\d\d-\d\d", x["pubblicata_il"]):
                    e.append(f"{p}: data dell'avviso non valida: {x['pubblicata_il']}")
                if x["testo"].rstrip().endswith(":"):
                    e.append(f"{p}: citazione che finisce con i due punti (frase a metà): {x['testo'][:50]}")
                if x["fonte"] not in c["fonti"] or len(x["testo"]) < 25 or "«" in x["testo"] or "»" in x["testo"]:
                    e.append(f"{p}: citazione senza fonte, troppo corta o con virgolette: {x['testo'][:50]}")
    if e:
        raise SystemExit("ERRORI NEI DATI DEI CPIA (dati/cpia.json):\n" + "\n".join(e))


def genera(G, prossime):
    carica(G)
    controlli_dati(G)
    pagina_indice(G, prossime)
    return ["cpia/"]


def controlli(G):
    """Sulla pagina scritta: ogni testo tra «» è una frase citata di uno dei CPIA (o un nome ufficiale); ogni citazione e ogni sede
    dell'anagrafe sono in pagina, nella sezione del loro CPIA; codice, fonte e data ci sono; nessun riquadro del libro e nessun link
    sponsorizzato; le domande del JSON-LD sono visibili. Si ferma con l'elenco dei problemi."""
    e = []
    percorso = "cpia/index.html"
    h = (G.SITO / percorso).read_text(encoding="utf-8")
    main = h[h.find("<main"):h.find("</main>")]
    pulito = lambda x: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", x)))
    testo = pulito(main)
    ammesse = {"Centro territoriale", "Scuola in Chiaro", "Scritto sul sito", "Non trovato sul sito", "In elenco CILS/CELI/PLIDA", "Cosa non abbiamo trovato"}
    ammesse |= {a["citazione"] for a in G.AVVISI_SEDI}  # avviso ufficiale di una sede su una sessione (dati/avvisi_sedi.json)
    for c in D["cpia"]:
        ammesse |= {x["testo"] for voci in c["citazioni"].values() for x in voci} | {c["nome_anagrafe"]}
        m = re.search(rf'<article class="cpia-blocco" id="{re.escape(c["slug"])}">(.*?)</article>', main, re.S)
        if not m:
            e.append(f"{percorso}: manca la sezione di {c['slug']}")
            continue
        suo = pulito(m.group(1))
        for voci in c["citazioni"].values():
            for x in voci:
                if re.sub(r"\s+", " ", x["testo"]) not in suo:
                    e.append(f"{percorso}#{c['slug']}: citazione non in pagina: {x['testo'][:60]}")
        for s in c["sedi"]:
            if s["codice"] not in suo or s["cap"] not in suo:
                e.append(f"{percorso}#{c['slug']}: sede {s['codice']} non in pagina")
        if c["codice"] not in suo or f'href="#{c["slug"]}"' not in main:
            e.append(f"{percorso}#{c['slug']}: manca il codice o il link dall'elenco")
    for frase in re.findall(r"«([^»]+)»", testo):
        if frase not in ammesse:
            e.append(f"{percorso}: il testo tra virgolette «{frase[:60]}» non è tra le frasi citate")
    if "Non Disponibile" in testo or "dati.istruzione.it" not in main or G.data_breve(D["anagrafe"]["letta_il"]) not in testo:
        e.append(f"{percorso}: «Non Disponibile» in pagina, oppure manca la fonte del Ministero o la data di lettura")
    if 'data-libro-proprio="si"' in main or "sponsored" in main:
        e.append(f"{percorso}: riquadro del libro o link sponsorizzato nella pagina dei CPIA (non previsti dal 14/12/2026)")
    for q in G.faq_di(percorso):  # 29/12/2026: FAQPage tolto dal JSON-LD, le domande restano visibili
        if escape(q["name"]) not in main or escape(q["acceptedAnswer"]["text"]) not in main:
            e.append(f"{percorso}: domanda frequente non visibile: {q['name']}")
    if e:
        raise SystemExit("ERRORI NELLA PAGINA DEI CPIA (genera_cpia.py):\n" + "\n".join(e))
    return len(D["cpia"])
