"""Controllo del sito generato di EsameB1 (esameb1/sito/), da lanciare dopo python3 esameb1/genera.py.

Uso (dalla radice del repository):
    python3 esameb1/verifica.py        # stampa il riepilogo; esce con 1 se c'è almeno un errore

Controlla, su tutte le pagine HTML:
- meta di verifica di Search Console (entrambe le proprietà), canonical giusto, un solo h1;
- sitemap e noindex coerenti (una pagina noindex non è in sitemap, una pagina in indice sì; la 404 è esclusa);
- sitemap.xml indice di sitemap di sezione, lastmod uguale al registro dati/lastmod.json, robots.txt con il solo indice,
  sitemap-vecchi-indirizzi.xml fuori dall'indice e con soli vecchi indirizzi vivi; la home non linka pagine noindex (25/11/2026);
- AdSense mai nelle pagine noindex; cancello della pubblicità rifatto qui (controlli_cancello): niente script e niente link di
  affiliazione sotto la soglia di parole proprie, niente script nelle privacy, script nella home;
- JSON-LD valido; ogni domanda e risposta del FAQPage è visibile nel testo della pagina;
- link interni e ancore (#id) esistenti;
- titoli ≤ 65 e description ≤ 155 caratteri, nessun titolo o description doppi tra le pagine in indice;
- nessuna parola di servizio rimasta nel testo (TODO, None, undefined, NaN, nomi di modelli).
- pagina /per-le-scuole/ e pulsante «Sei questa sede?» (27/11/2026, controlli_scuole): modulo Netlify «scuole» con tutti i campi, tre eventi di
  clic, pulsante su ogni scheda sede delle pagine città e solo lì, pulsante fuori dall'impronta del lastmod, regola «sponsorizzato» scritta,
  nessun pulsante che vende e nessun link di pagamento, cancello della pubblicità rispettato.
- pagine CPIA (/cpia/<slug>/, dal 20/11/2026) contro dati/cpia.json e dati/parole_cpia.json: una pagina per ogni CPIA dei dati e nessuna in più,
  titolo che comincia con la ricerca misurata (volume > 0), codice della scuola e tutte le sedi dell'anagrafe in pagina, fonte del Ministero
  con data di lettura, ogni testo tra «» uguale a una frase citata nei dati, riquadro del libro con l'etichetta libro-cpia e nessun link sponsorizzato.
- formato «citabile» (27/11/2026, controlli_citabile, dati/citabile.json): riquadro dei dati ufficiali solo nelle pagine dell'elenco, una volta sola;
  data «Pagina aggiornata il» = dateModified = lastmod del registro e della sitemap, e fuori dall'impronta; ogni riga con link alla fonte
  ufficiale e data del controllo; cifre del riquadro uguali ai dati; titolo, H1 e description uguali a prima; Pass, libro e pubblicità al loro posto.
- riquadri del 9/12/2026 (controlli_indagine, indagine sul calo delle visite da Google): «Prossimo esame e iscrizioni» subito sotto l'h1 nelle
  12 città di CITTA_RIQUADRO e solo lì, con data visibile non passata, calendario ufficiale di dati/sessioni.json e giorno del controllo; sezione
  «Iscriversi all'esame B1 a X» nelle città di dati/guida_citta.json con almeno 200 parole, fonti con data e nessun segnaposto rimasto; blocco
  «in evidenza» su home e pagine dei risultati senza righe con data-via già passata.
- blocchi «adesso» del 14/12/2026 (controlli_adesso, dati/adesso.json): ognuno dei 6 blocchi solo nella sua pagina e una volta sola; nessun data-via
  già passato; ogni termine d'iscrizione ancora aperto sta dentro un data-via o data-chiude con quel giorno (il giorno dopo il JS lo toglie
  anche senza rigenerare) e non compare in titolo e description; ogni data scritta nel blocco è una data di dati/sessioni.json, il risultato atteso contato sulla regola dell'ente, o il giorno di
  un controllo; una data già passata compare solo come esame fatto, termine passato o giorno di un controllo; ogni frase tra «» è in adesso.json;
  nessun link sponsorizzato o al libro dentro i blocchi; description senza date passate (salvo la sessione fatta di /risultati/cils/).
Nato dallo script di controllo usato nelle revisioni del 31/10-12/11/2026 (scratchpad), scritto qui il 13/11/2026.
"""
import collections
import json
import os
import re
import sys
from datetime import date
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

SITO = Path(__file__).resolve().parent / "sito"
URL = "https://esameb1.eu/"
VERIFICHE = ("btXTQU_vAoe1K9f3q-43GisAXTiyKQCYcShozNhrAgI", "oqTPjb5TjEbrEBUVj-ToW2AiPp1Vw85qL8ZHibY28FI")
VIETATE = ("TODO", "Lorem", "None", "undefined", "NaN", " null ", "Claude", "GPT", "Anthropic", "Gemini")


def testo(h):
    h = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", h)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h)))


def controlli_cpia(err):
    """Pagine /cpia/<slug>/ contro i dati: vedi l'elenco in cima al file. Restituisce il numero di pagine CPIA controllate."""
    dati = SITO.parent / "dati"
    if not (dati / "cpia.json").exists():
        return 0
    D = json.loads((dati / "cpia.json").read_text(encoding="utf-8"))
    volumi = json.loads((dati / "parole_cpia.json").read_text(encoding="utf-8"))["parole"]
    attese = {c["slug"] for c in D["cpia"]}
    trovate = {p.parent.name for p in (SITO / "cpia").glob("*/index.html")}
    for sl in sorted(attese ^ trovate):
        err.append(f"cpia/{sl}/: pagina senza dati o dati senza pagina")
    if not (SITO / "cpia" / "index.html").exists():
        err.append("cpia/index.html: manca l'indice dei CPIA")
    giorno, mese, anno = int(D["anagrafe"]["letta_il"][8:]), int(D["anagrafe"]["letta_il"][5:7]), D["anagrafe"]["letta_il"][:4]
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    letta = f"{giorno} {mesi[mese - 1]} {anno}"
    for c in D["cpia"]:
        f = SITO / "cpia" / c["slug"] / "index.html"
        if not f.exists():
            continue
        h = f.read_text(encoding="utf-8")
        rel = f"cpia/{c['slug']}/index.html"
        corpo = h[h.find("<main"):h.find("</main>")]
        t = testo(corpo)
        titolo = unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1))
        if not volumi.get(c["ricerca"], 0) > 0 or not titolo.lower().startswith(c["ricerca"].lower()):
            err.append(f"{rel}: il titolo non comincia con una ricerca misurata («{c['ricerca']}»)")
        if not re.fullmatch(r"[A-Z]{2}MM[0-9A-Z]{6}", c["codice"]) or c["codice"] not in t:
            err.append(f"{rel}: codice della scuola assente o non valido")
        for s in c["sedi"]:
            if s["codice"] not in t or s["cap"] not in t or "Non Disponibile" in t or "CARCER" in (s["nome"] + " " + s["indirizzo"]).upper():
                err.append(f"{rel}: sede {s['codice']} dell'anagrafe non in pagina")
        if "dati.istruzione.it" not in corpo or f"letta il {letta}" not in t:
            err.append(f"{rel}: manca la fonte del Ministero con la data di lettura")
        citate = {re.sub(r"\s+", " ", x["testo"]) for voci in c["citazioni"].values() for x in voci} | {c["nome_anagrafe"], "Centro territoriale"}
        avvisi = {x["citazione"] for x in json.loads((dati / "avvisi_sedi.json").read_text(encoding="utf-8"))["avvisi"]}  # avviso ufficiale di una sede
        for frase in re.findall(r"«([^»]+)»", t):
            if frase.strip() not in citate | avvisi:
                err.append(f"{rel}: testo tra virgolette non citato nei dati: {frase[:60]}")
        for x in citate - {"Centro territoriale"}:
            if x not in t:
                err.append(f"{rel}: frase dei dati non in pagina: {x[:60]}")
        libro = re.findall(r'<a [^>]*data-libro-proprio="si"[^>]*>', corpo)
        if not libro or any('data-goatcounter-click="esameb1.eu/clic/libro-cpia"' not in x for x in libro):
            err.append(f"{rel}: riquadro del libro assente o con un'altra etichetta")
        if "sponsored" in corpo:
            err.append(f"{rel}: link sponsorizzato in una pagina CPIA")
        for tema, parola in (("test_a2", "test A2"), ("certificazioni", "esami")):
            if not c["citazioni"].get(tema) and parola in titolo:
                err.append(f"{rel}: il titolo promette «{parola}» ma nei dati non c'è una frase del CPIA")
    return len(attese & trovate)


CLIC_SCUOLE = ("esameb1.eu/clic/scuole-licenza", "esameb1.eu/clic/scuole-scheda")
CLIC_SEDE = "esameb1.eu/clic/sede-sei-tu"
PAGAMENTI = r"stripe\.com|paypal|gumroad|lemonsqueezy|paddle\.com|checkout|satispay|sumup|buy\.|/pay/|/paga"
RE_PULSANTE_SEDE = re.compile(r'<a class="sede-tu" href="([^"]*?)(?:&amp;provincia=1)?(#modulo)" data-goatcounter-click="([^"]*)"[^>]*>([^<]*)</a>')


def controlli_scuole(err, sotto_soglia):
    """Prova di domanda «EsameB1 per le sedi e le scuole» (27/11/2026). Controlli scritti qui, senza usare genera_scuole.py:
    a) la pagina c'è, è in indice e supera il cancello della pubblicità (non è tra le pagine sotto la soglia e ha lo script);
    b) modulo Netlify «scuole»: attributo data-netlify, trappola per i robot, tutti i campi, le 4 scelte del ruolo e le 3 dell'interesse,
       messaggio di conferma; action "/" (nessun invio a terzi);
    c) i due eventi di clic sui pulsanti «Mi interessa», una volta ciascuno, su un link che porta solo a #modulo: nessun pulsante vende;
    d) nessun link di pagamento e nessuna parola da negozio nei pulsanti; i due prezzi veri e l'avviso «non vendiamo niente» ci sono;
    e) regola della scheda a pagamento scritta («sponsorizzato», una per città, mai nell'elenco ufficiale) e «non affiliato»; oggi nessuna
       pagina città ha una scheda a pagamento;
    f) pagine città: ogni scheda sede finisce con il pulsante «Sei questa sede?» (evento sede-sei-tu, link a /per-le-scuole/?citta=<slug
       della pagina>#modulo), una volta sola; fuori dalle pagine città il pulsante non c'è;
    g) il pulsante è fuori dall'impronta del lastmod: l'impronta di genera.py della pagina con e senza pulsanti è la stessa ed è quella
       scritta in dati/lastmod.json;
    h) privacy con la frase sul modulo; link alla pagina da «Chi siamo» e dalla prova online.
    Restituisce (schede con il pulsante, pagine città controllate)."""
    f = SITO / "per-le-scuole" / "index.html"
    if not f.exists():
        err.append("per-le-scuole/index.html: la pagina non esiste")
        return 0, 0
    h = f.read_text(encoding="utf-8")
    head, corpo = h[:h.find("</head>")], m_main(h)
    t = testo(corpo)
    if '<meta name="robots" content="noindex' in head:
        err.append("per-le-scuole/: la pagina è in noindex")
    if "per-le-scuole/index.html" in sotto_soglia or SCRIPT_ADSENSE not in head:
        err.append(f"per-le-scuole/: sotto il cancello della pubblicità ({sotto_soglia.get('per-le-scuole/index.html')} parole proprie) o senza script")
    moduli = re.findall(r"<form\b([^>]*)>(.*?)</form>", corpo, re.S)
    if len(moduli) != 1:
        err.append(f"per-le-scuole/: {len(moduli)} moduli, ne serve uno")
    else:
        attr, dentro = moduli[0]
        for pezzo in ('name="scuole"', 'data-netlify="true"', 'netlify-honeypot="bot-field"', 'method="POST"', 'action="/"'):
            if pezzo not in attr:
                err.append(f"per-le-scuole/: nel <form> manca {pezzo}")
        campi = {"form-name": r'<input type="hidden" name="form-name" value="scuole">', "bot-field": r'<input name="bot-field"',
                 "scuola": r'<input type="text" name="scuola" required', "citta": r'<input type="text" name="citta" required',
                 "ruolo": r'<select name="ruolo" required', "candidati": r'<select name="candidati"', "interesse": r'<select name="interesse" required',
                 "email": r'<input type="email" name="email" required', "messaggio": r'<textarea name="messaggio"(?![^>]*required)'}
        for nome, modello in campi.items():
            if len(re.findall(modello, dentro)) != 1:
                err.append(f"per-le-scuole/: campo «{nome}» del modulo assente, doppio o diverso")
        scelte = {n: [unescape(x) for x in re.findall(r"<option value=\"([^\"]+)\"", sel)] for n, sel in re.findall(r'<select name="(\w+)"[^>]*>(.*?)</select>', dentro, re.S)}
        ruoli = " ".join(scelte.get("ruolo", [])).lower()
        if len(scelte.get("ruolo", [])) != 4 or any(x not in ruoli for x in ("sede d'esame", "scuola", "cooperativa", "altro")):
            err.append("per-le-scuole/: le scelte del ruolo non sono sede d'esame, scuola, cooperativa, altro")
        if scelte.get("interesse") != ["gratis", "licenza", "scheda"] or re.search(r"<option[^>]*\bselected", dentro):
            err.append("per-le-scuole/: le scelte dell'interesse non sono gratis (per prima), licenza, scheda, o una scelta è già fatta")
        if len(scelte.get("candidati", [])) < 3:
            err.append("per-le-scuole/: mancano le scelte sul numero di candidati")
        if not re.search(r'<div class="ok" data-ok hidden>', corpo) or "data-errore" not in dentro or 'type="submit"' not in dentro:
            err.append("per-le-scuole/: mancano il pulsante di invio, il messaggio di conferma o quello di errore")
    for clic in CLIC_SCUOLE:
        tag = re.findall(r"<(\w+)\b([^>]*data-goatcounter-click=\"" + re.escape(clic) + r"\"[^>]*)>", h)
        if len(tag) != 1 or tag[0][0] != "a" or 'href="#modulo"' not in tag[0][1] or f'data-interesse="{clic.rsplit("-", 1)[1]}"' not in tag[0][1]:
            err.append(f"per-le-scuole/: l'evento {clic} deve stare una volta sola, su un link che porta al modulo con l'interesse scelto")
    for href in re.findall(r'<a\b[^>]*href="([^"]+)"', corpo) + re.findall(r'<form\b[^>]*action="([^"]+)"', corpo):
        if re.search(PAGAMENTI, href, re.I):
            err.append(f"per-le-scuole/: link di pagamento {href}")
    for etichetta in re.findall(r'<(?:a class="btn[^"]*"|button)\b[^>]*>(.*?)</(?:a|button)>', corpo, re.S):
        if re.search(r"\b(acquista|compra|paga|ordina|abbonati|carrello)\b", testo(etichetta), re.I):
            err.append(f"per-le-scuole/: pulsante che vende: {testo(etichetta).strip()[:50]}")
    for frase in ("199 €", "29 €", "Oggi non vendiamo niente e non chiediamo pagamenti", "«sponsorizzato»", "una per città",
                  "non entra mai nell'elenco ufficiale delle sedi e non ne cambia l'ordine", "non è affiliato a CILS, CELI, PLIDA o CERT.IT", "MEPA",
                  "mai i file degli enti"):
        if frase.lower() not in t.lower():
            err.append(f"per-le-scuole/: nel testo manca «{frase}»")
    n_schede = n_pagine = 0
    impronta = None
    try:  # g) l'impronta è quella di genera.py: qui si controlla solo che non veda i pulsanti (tolti con l'espressione scritta in questo file)
        sys.path.insert(0, str(SITO.parent))
        import genera
        impronta = genera.impronta_contenuto
    except Exception as e:  # noqa: BLE001
        err.append(f"pulsante «Sei questa sede?»: impossibile leggere l'impronta di genera.py ({e})")
    registro = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    for p in sorted(SITO.rglob("*.html")):
        rel = p.relative_to(SITO).as_posix()
        x = p.read_text(encoding="utf-8")
        pulsanti = RE_PULSANTE_SEDE.findall(x)
        parti = rel.split("/")
        if not (parti[0] == "citta" and len(parti) == 3):
            if pulsanti or "sede-sei-tu" in x:
                err.append(f"{rel}: pulsante «Sei questa sede?» fuori dalle pagine città")
            continue
        n_pagine += 1
        schede = re.findall(r'<li class="s-[A-Z]+">(.*?)</li>', m_main(x), re.S)
        atteso = (f"../../per-le-scuole/?citta={parti[1]}", "#modulo", CLIC_SEDE, "Sei questa sede? Aggiungi corso e date")
        if not schede:
            err.append(f"{rel}: nessuna scheda sede")
        for sc in schede:
            suoi = RE_PULSANTE_SEDE.findall(sc)
            if len(suoi) != 1 or suoi[0] != atteso or not sc.rstrip().endswith("</a>") or sc.index("Fonte:") > sc.index('class="sede-tu"'):
                err.append(f"{rel}: una scheda sede è senza il pulsante «Sei questa sede?», lo ha doppio, diverso o non in fondo")
                break
        n_schede += len(schede)
        if len(pulsanti) != len(schede) or x.count("sede-sei-tu") != len(schede):
            err.append(f"{rel}: {len(pulsanti)} pulsanti «Sei questa sede?» per {len(schede)} schede")
        if re.search(r"sponsorizzat", testo(re.sub(r'<section class="card prep".*?</section>', " ", m_main(x), flags=re.S)), re.I):
            err.append(f"{rel}: la parola «sponsorizzato» in una pagina città (oggi nessuna scheda è a pagamento)")
        if impronta:
            senza = RE_PULSANTE_SEDE.sub("", x)
            voce = registro.get(rel[:-len("index.html")], [None, None])[1]
            # TODO (27/11/2026): far scrivere a genera.py il registro dopo soglia_parole_proprie(), poi togliere questa eccezione.
            # le pagine sotto la soglia della pubblicità perdono i link di affiliazione dopo la scrittura del registro: lì il confronto con il registro non vale
            if senza == x or impronta(x) != impronta(senza) or (voce is not None and rel not in sotto_soglia and voce != impronta(senza)):
                err.append(f"{rel}: il pulsante «Sei questa sede?» entra nell'impronta del lastmod")
    if n_pagine == 0:
        err.append("pagine città: nessuna trovata")
    priv = testo((SITO / "privacy.html").read_text(encoding="utf-8"))
    dopo = priv[priv.find("per le sedi d'esame e le scuole"):][:700] if "per le sedi d'esame e le scuole" in priv else ""
    if any(x not in dopo for x in ("solo per risponderti", "art. 6.1.b GDPR", "Li cancelliamo dopo averti risposto")):
        err.append("privacy.html: manca la frase sul modulo delle scuole (dati usati solo per rispondere, base giuridica, cancellazione)")
    if "Li cancelliamo dopo averti risposto" not in t:
        err.append("per-le-scuole/: sotto il modulo manca quando cancelliamo i dati")
    # numero di sedi scritto in pagina: mai più delle schede diverse che stanno davvero nelle pagine città (conto rifatto qui)
    diverse = set()
    for p in sorted((SITO / "citta").glob("*/index.html")):
        diverse.update(RE_PULSANTE_SEDE.sub("", sc) for sc in re.findall(r'<li class="s-[A-Z]+">(.*?)</li>', m_main(p.read_text(encoding="utf-8")), re.S))
    scritto = re.search(r"schede di oltre (\d+) sedi d'esame, in (\d+) pagine città", t)
    if not scritto or not 0 < len(diverse) - int(scritto.group(1)) <= 100 or int(scritto.group(2)) != n_pagine:
        err.append(f"per-le-scuole/: numero di sedi o di pagine città diverso dal vero ({len(diverse)} schede diverse, {n_pagine} pagine)")
    for frase in ("senza audio", "l'ascolto con audio è in preparazione", "con o senza IVA", "quante visite ha avuto la pagina della tua città"):
        if frase not in t:
            err.append(f"per-le-scuole/: nel testo manca «{frase}»")
    for da, rel_link in (("chi-siamo/index.html", "../per-le-scuole/"), ("prova-b1-online/index.html", "../per-le-scuole/")):
        if f'href="{rel_link}"' not in m_main((SITO / da).read_text(encoding="utf-8")):
            err.append(f"{da}: manca il link a /per-le-scuole/")
    if "Insegni" not in testo(m_main((SITO / "prova-b1-online" / "index.html").read_text(encoding="utf-8"))):
        err.append("prova-b1-online/: manca la riga «Insegni…?»")
    return n_schede, n_pagine


SOGLIA_PAROLE_PROPRIE = 200  # la stessa di genera.py (MIN_PAROLE_PROPRIE_ADSENSE): qui è scritta a mano apposta, mai sotto 100
SCRIPT_ADSENSE = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"
SOGLIA_SOMIGLIANZA = 0.6  # la stessa di genera.py (MAX_SOMIGLIANZA_ADSENSE), scritta a mano apposta: mai sopra 0,6
# Pagine che l'audit dal vivo del 6/12/2026 vuole senza script AdSense (somiglianza 0,60–0,63 misurata là), scritte a mano apposta
SENZA_SCRIPT_AUDIT = ("esempi/c1/index.html", "esempi/c2/index.html", "cpia/torino-2/index.html", "cpia/brescia-1/index.html")


def controlli_cancello(err):
    """Cancello della pubblicità (26/11/2026), misura rifatta qui senza usare genera.py: parole proprie = parole del <main> (senza
    riquadro di affiliazione, briciole, script, stili, icone, menu a tendina) fuori da ogni gruppo di 5 parole presente in almeno
    3 pagine. Ogni pagina sotto la soglia: niente script AdSense e niente link rel="sponsored". Ogni pagina con lo script: sopra la
    soglia, in indice, non privacy. La home ha lo script. L'elenco coincide con dati/cancello_pubblicita.json.
    Somiglianza (6/12/2026): indice di Jaccard dei gruppi di 5 parole dello stesso testo con la pagina più simile della stessa sezione
    (prima cartella; primo livello insieme); da SOGLIA_SOMIGLIANZA in su niente script; le pagine di SENZA_SCRIPT_AUDIT senza script;
    l'elenco «pagine_simili» di dati/cancello_pubblicita.json coincide con la misura rifatta qui.
    Restituisce (pagine con script, pagine sotto la soglia, {pagina sotto la soglia: parole proprie}, {pagina simile senza script: somiglianza})."""
    testi = {}
    for f in sorted(SITO.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        m = re.search(r"<main[^>]*>(.*?)</main>", h, re.S)
        if not m:
            continue
        corpo = re.sub(r'<section class="card prep".*?</section>', " ", m.group(1), flags=re.S)
        corpo = re.sub(r'<section class="card libro-cils" id="libro-cils".*?</section>', " ", corpo, flags=re.S)  # 28/11/2026: riquadro «libro CILS in preparazione», fuori dalla misura
        corpo = re.sub(r'<a class="sede-tu".*?</a>', " ", corpo, flags=re.S)  # 27/11/2026: pulsante «Sei questa sede?» delle schede, fuori dalla misura
        corpo = re.sub(r"<(nav|script|style|svg|select)\b.*?</\1>", " ", corpo, flags=re.S | re.I)
        testi[str(f.relative_to(SITO))] = (re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", corpo)).lower()), h)
    quante = collections.Counter()
    gruppi = {}
    for rel, (w, _) in testi.items():
        gruppi[rel] = [tuple(w[i:i + 5]) for i in range(len(w) - 4)]
        quante.update(set(gruppi[rel]))
    insiemi = {rel: set(g) for rel, g in gruppi.items()}
    sezione = lambda rel: rel.split("/")[0] if "/" in rel else ""  # noqa: E731
    somiglianza = {}
    for rel, a in insiemi.items():
        meglio = 0.0
        for q, b in insiemi.items():
            if q != rel and sezione(q) == sezione(rel) and a and b:
                x = len(a & b)
                meglio = max(meglio, x / (len(a) + len(b) - x))
        somiglianza[rel] = round(meglio, 3)
    sotto, con_script, simili = {}, 0, {}
    for rel, (w, h) in testi.items():
        comune = [False] * len(w)
        for i, g in enumerate(gruppi[rel]):
            if quante[g] >= 3:
                comune[i:i + 5] = [True] * 5
        proprie = comune.count(False)
        head = h[:h.find("</head>")]
        script = SCRIPT_ADSENSE in head
        con_script += script
        noindex = '<meta name="robots" content="noindex' in head
        privacy = rel == "privacy.html" or rel.endswith("privacy/index.html")
        if SCRIPT_ADSENSE in h[h.find("</head>"):]:
            err.append(f"{rel}: script AdSense fuori dal <head>")
        if privacy:
            if script:
                err.append(f"{rel}: script AdSense in una pagina privacy")
            continue
        troppo_simile = somiglianza[rel] >= SOGLIA_SOMIGLIANZA or rel in SENZA_SCRIPT_AUDIT
        if script and troppo_simile:
            err.append(f"{rel}: script AdSense con somiglianza {somiglianza[rel]} (soglia {SOGLIA_SOMIGLIANZA}) o in SENZA_SCRIPT_AUDIT")
        if proprie < SOGLIA_PAROLE_PROPRIE:
            if script:
                err.append(f"{rel}: script AdSense con {proprie} parole proprie (soglia {SOGLIA_PAROLE_PROPRIE})")
            if not noindex and rel != "404.html":
                if re.search(r'<a\b[^>]*\brel="[^"]*\bsponsored\b', h) or "di affiliazione" in unescape(re.sub(r"<[^>]+>", " ", m_main(h))):
                    err.append(f"{rel}: link di affiliazione o riga di trasparenza in una pagina sotto la soglia")
                sotto[rel] = proprie
        elif troppo_simile:
            if not noindex and rel != "404.html":
                simili[rel] = somiglianza[rel]
        elif not script and not noindex and len(re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(form|script|style|svg)\b.*?</\1>", " ", m_main(h), flags=re.S))))) >= 400:
            err.append(f"{rel}: {proprie} parole proprie e testo sufficiente, ma senza script AdSense")
    if SCRIPT_ADSENSE not in (SITO / "index.html").read_text(encoding="utf-8").split("</head>")[0]:
        err.append("index.html: la home non ha lo script AdSense")
    C = json.loads((SITO.parent / "dati" / "cancello_pubblicita.json").read_text(encoding="utf-8"))
    if SOGLIA_PAROLE_PROPRIE < 100 or C["soglia_parole_proprie"] != SOGLIA_PAROLE_PROPRIE:
        err.append("cancello della pubblicità: soglia sotto 100 o diversa tra verifica.py e dati/cancello_pubblicita.json")
    diverse = sorted((k, v, sotto.get(k)) for k, v in C["pagine"].items() if sotto.get(k) != v)
    if diverse:
        err.append(f"cancello della pubblicità: misura rifatta diversa da dati/cancello_pubblicita.json (pagina, là, qui): {diverse[:5]}")
    if SOGLIA_SOMIGLIANZA > 0.6 or C.get("soglia_somiglianza") != SOGLIA_SOMIGLIANZA:
        err.append("cancello della pubblicità: soglia di somiglianza sopra 0,6 o diversa tra verifica.py e dati/cancello_pubblicita.json")
    la = {k: v.get("somiglianza") for k, v in C.get("pagine_simili", {}).items()}
    if la != simili:
        err.append(f"cancello della pubblicità: pagine simili diverse da dati/cancello_pubblicita.json (là, qui): {sorted(la.items())[:5]}, {sorted(simili.items())[:5]}")
    for rel in SENZA_SCRIPT_AUDIT:
        if rel not in testi:
            err.append(f"{rel}: pagina dell'audit del 6/12/2026 che non esiste più (togliere da SENZA_SCRIPT_AUDIT se è voluto)")
    return con_script, len(sotto), sotto, simili


ETICHETTE_CONTATTI = {"it": "Contatti", "en": "Contact (in Italian)", "uk": "Контакти (італійською)", "ro": "Contact (în italiană)"}


def controlli_piede_contatti(err):
    """6/12/2026 (audit dal vivo): il piè di pagina di ogni pagina, in tutte le lingue, ha il link alla pagina Contatti (/contatti/),
    con l'etichetta della lingua della pagina. Restituisce {lingua: pagine controllate}."""
    n = collections.Counter()
    for f in sorted(SITO.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        piede = re.search(r'<footer class="piede">(.*?)</footer>', h, re.S)
        if not piede:
            continue
        rel = f.relative_to(SITO)
        lg = rel.parts[0] if rel.parts[0] in ("en", "uk", "ro") else "it"
        ok = False
        for href, etichetta in re.findall(r'<a href="([^"]*)"[^>]*>([^<]*)</a>', piede.group(1)):
            if etichetta == ETICHETTE_CONTATTI[lg]:
                destinazione = (f.parent / href).resolve() if not href.startswith("/") else (SITO / href.lstrip("/")).resolve()
                ok = destinazione == (SITO / "contatti").resolve()
                break
        if not ok:
            err.append(f"{rel}: nel piè di pagina manca il link «{ETICHETTE_CONTATTI[lg]}» alla pagina /contatti/")
        n[lg] += 1
    if not (SITO / "contatti" / "index.html").exists():
        err.append("contatti/index.html: la pagina non esiste")
    return n


def controlli_citabile(err, registro, lastmod_sitemap, sotto_soglia, simili=()):
    """Formato «citabile» (27/11/2026, scheda studio-business/schede/2026-11-27-esameb1-citabile.md). Restituisce il numero di pagine controllate.
    a) il riquadro (id="dati-ufficiali") c'è una volta sola nelle pagine di dati/citabile.json e in nessun'altra; con "attivo": false in nessuna;
    b) «Pagina aggiornata il <data>», dateModified del nodo WebPage e lastmod (registro e sitemap) sono la stessa data; nessun segnaposto rimasto;
    c) la data è fuori dall'impronta: cambiandola l'impronta di genera.py non cambia ed è quella del registro;
    d) ogni riga della tabella ha almeno un link a una fonte fuori dal sito e «controllato il <data>»; isBasedOn = i link del riquadro;
    e) le cifre vengono dai dati: durata, punteggio, costo (pagine ente), costo breve e durata dei 4 enti (indice), numero dei file con link
       diretto di ogni gruppo, tutti presenti nella pagina (pagine dei livelli);
    f) titolo, H1 e description uguali a prima del formato (niente riscrittura dei titoli); FAQPage ancora primo JSON-LD;
    g) riquadro del Pass una volta sola dove c'era, riquadro del libro presente, script AdSense presente (pagine sopra la soglia)."""
    dati = SITO.parent / "dati"
    C = json.loads((dati / "citabile.json").read_text(encoding="utf-8"))
    attese = set(C["pagine"]) if C.get("attivo") else set()
    for rel in C.get("controllo", {}):  # pagine tenute fuori apposta fino al verdetto: esistono e non sono anche tra le trattate
        if rel in C["pagine"] or not (SITO / rel / "index.html").exists():
            err.append(f"{rel}: pagina di controllo del formato citabile che è anche trattata, o che non esiste")
    for f in sorted(SITO.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        rel = str(f.relative_to(SITO)).replace("index.html", "")
        if "9999-12-31" in h:
            err.append(f"{rel}: segnaposto della data del formato citabile rimasto nella pagina")
        if rel not in attese and ('class="cit-agg"' in h or 'class="card cit"' in h or 'class="cit card"' in h or '"@type": "WebPage"' in h):
            err.append(f"{rel}: elementi del formato citabile in una pagina fuori da dati/citabile.json")
    if not attese:
        return 0
    try:
        sys.path.insert(0, str(SITO.parent))
        import genera
    except Exception as e:  # noqa: BLE001
        err.append(f"formato citabile: impossibile leggere genera.py ({e})")
        return 0
    E = {e["sigla"]: e for e in json.loads((dati / "enti.json").read_text(encoding="utf-8"))}
    R = json.loads((dati / "risultati.json").read_text(encoding="utf-8"))["enti"]
    ES = {e["sigla"]: e for e in json.loads((dati / "esempi.json").read_text(encoding="utf-8"))["enti"]}
    FILE = {k: json.loads((dati / f"{k}.json").read_text(encoding="utf-8")) for k in ("esempi_livelli", "esempi_ufficiali", "dopo_esame")}
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    for rel, voce in sorted(C["pagine"].items()):
        f = SITO / rel / "index.html"
        if not f.exists():
            err.append(f"{rel}: pagina di dati/citabile.json che non esiste")
            continue
        h = f.read_text(encoding="utf-8")
        riq = re.findall(r'<section class="(?:card cit|cit card)" id="dati-ufficiali".*?</section>', h, re.S)
        if len(riq) != 1 or h.count('id="dati-ufficiali"') != 1:
            err.append(f"{rel}: il riquadro dei dati ufficiali deve esserci una volta sola (trovati {len(riq)})")
            continue
        riq = riq[0]
        visibile = testo(riq)
        # b) una sola data, uguale ovunque
        giorno = registro.get(rel, [None])[0]
        m = re.search(r'<time class="cit-agg" datetime="(20\d\d-\d\d-\d\d)">([^<]+)</time>', riq)
        nodi = [n for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S) for n in [json.loads(b)] if isinstance(n, dict)]
        web = [n for n in nodi if n.get("@type") == "WebPage"]
        if not m or not giorno or m.group(1) != giorno or m.group(2) != f"{int(giorno[8:])} {mesi[int(giorno[5:7]) - 1]} {giorno[:4]}":
            err.append(f"{rel}: «Pagina aggiornata il» diversa dal registro dati/lastmod.json ({giorno})")
        if len(web) != 1 or web[0].get("dateModified") != giorno or web[0].get("url") != URL + rel or lastmod_sitemap.get(URL + rel) != giorno:
            err.append(f"{rel}: dateModified, indirizzo o lastmod della sitemap diversi dal registro ({giorno})")
        if not nodi or nodi[0].get("@type") != "FAQPage":
            err.append(f"{rel}: il primo JSON-LD deve restare il FAQPage")
        # c) la data fuori dall'impronta
        altra = re.sub(r'(<time class="cit-agg" datetime=")[^"]*(">)[^<]*', r"\g<1>2001-01-01\g<2>1 gennaio 2001", h).replace(f'"dateModified": "{giorno}"', '"dateModified": "2001-01-01"')
        if rel not in sotto_soglia and (altra == h or genera.impronta_contenuto(altra) != genera.impronta_contenuto(h)
                                       or genera.impronta_contenuto(h) != registro.get(rel, [None, None])[1]):
            err.append(f"{rel}: la data del formato citabile entra nell'impronta del lastmod, o l'impronta non è quella del registro")
        # d) fonte e data in ogni riga
        righe = re.findall(r"<tr>(.*?)</tr>", riq[riq.find("<tbody>"):], re.S)
        link_riq = []
        for r in righe:
            link = [unescape(u) for u in re.findall(r'<td class="cit-f"[^>]*>.*?</td>', r, re.S) for u in re.findall(r'href="(https://[^"]+)"', u)]
            link_riq += link
            if not link or any("esameb1" in u for u in link) or not re.search(r"controllato il \d{1,2} [a-z]+ 20\d\d", testo(r)):
                err.append(f"{rel}: una riga del riquadro è senza fonte ufficiale o senza data del controllo: {testo(r)[:60]}")
        if not righe or (web and sorted(set(web[0].get("isBasedOn", []))) != sorted(set(link_riq))):
            err.append(f"{rel}: isBasedOn diverso dalle fonti del riquadro, o riquadro senza righe")
        # e) cifre = dati
        attesi = []
        if voce["regola"] == "ente_b1":
            s_ = voce["ente"]
            attesi = [E[s_]["fatti"]["durata"]["prove"]["totale"], R[s_]["tabella"]["superare"], R[s_]["tabella"]["ripeti"], E[s_]["fatti"]["costo"]["testo"],
                      f"il {ES[s_]['esame']} dura {E[s_]['fatti']['durata']['prove']['totale']}", "Per superare serve", "se non superi una parte"]
            if ES[s_].get("link_diretti", True):
                attesi.append(f"{len(ES[s_]['file'])} file")
                if any(escape_(x["url"]) not in h for x in ES[s_]["file"]):
                    err.append(f"{rel}: un file ufficiale contato nel riquadro non è nella pagina")
        elif voce["regola"] == "indice_b1":
            for s_ in E:
                attesi += [E[s_]["fatti"]["durata"]["prove"]["totale"], E[s_]["fatti"]["costo"]["breve"], ES[s_]["esame"]]
        else:
            n = 0
            for g in voce["gruppi"]:
                D = FILE[g["dati"]]
                gr = D["gruppi"][g["gruppo"]] if g["dati"] in ("esempi_livelli", "esempi_ufficiali") else {"file": D["esempi"][g["gruppo"]], "esame": g["esame"]}
                attesi.append(gr["esame"])
                if gr.get("link_diretti", True):
                    n += len(gr["file"])
                    attesi.append(f"{len(gr['file'])} file")
                    if any(escape_(x["url"]) not in h for x in gr["file"]):
                        err.append(f"{rel}: un file contato nel riquadro ({gr['esame']}) non ha il link nella pagina")
            if len(voce["gruppi"]) > 1:
                attesi.append(f"In breve: {n} file ufficiali gratis con link diretto" if n else "i file si scaricano dalla pagina ufficiale dell'ente")
        if ("<details" in riq) != (len(righe) > 1):  # una riga sola: tabella aperta, senza comando; più righe: chiusa su telefono
            err.append(f"{rel}: tabella del riquadro con il comando «apri» sbagliato per {len(righe)} righe")
        if "fonti ufficiali e date dei controlli nella tabella" not in visibile or not re.search(r"Dati: [^·]*\((CILS|CELI|PLIDA|CERT\.IT)\)", visibile):
            err.append(f"{rel}: nella riga della data manca l'ente dei dati o «date dei controlli nella tabella»")
        compatto = re.sub(r"\s+", "", visibile).lower()
        for a in attesi:
            if re.sub(r"\s+", "", a).lower() not in compatto:
                err.append(f"{rel}: nel riquadro manca il dato «{a[:60]}» di dati/")
        # f) titolo, H1 e description come prima
        for nome, espr in (("titolo", r"<title>(.*?)</title>"), ("h1", r"<h1[^>]*>(.*?)</h1>"), ("description", r'<meta name="description" content="(.*?)">')):
            x = re.search(espr, h, re.S)
            if not x or x.group(1) != voce[nome]:
                err.append(f"{rel}: {nome} cambiato rispetto a dati/citabile.json (se il cambio è voluto, aggiorna lì la voce «{nome}»)")
        # g) Pass, libro, pubblicità
        if h.count('id="pass"') != (0 if (not genera.PASS_ACCESO or rel.split("/")[1] in genera.PASS_ESCLUSE) else 1):
            err.append(f"{rel}: riquadro del Pass assente, doppio o comparso dove non c'era")
        if rel not in ("esempi/a2/", "esempi/b2/") and 'data-libro-proprio="si"' not in h:  # A2 e B2 non hanno mai avuto il riquadro del libro
            err.append(f"{rel}: riquadro del libro sparito")
        if rel not in sotto_soglia and rel + "index.html" not in simili and "adsbygoogle" not in h[:h.find("</head>")]:
            err.append(f"{rel}: script AdSense sparito da una pagina sopra la soglia")
    return len(attese)


# 9/12/2026: le stesse 12 città di genera.CITTA_RIQUADRO (GoatCounter, visite da Google 9-15/11/2026), scritte qui una seconda volta apposta
CITTA_RIQUADRO = ("milano", "bologna", "torino", "brescia", "parma", "bari", "como", "verona", "monza", "lecco", "roma", "bergamo")
MIN_PAROLE_GUIDA = 200


def controlli_indagine(err):
    """Riquadro «Prossimo esame e iscrizioni», sezione «Iscriversi all'esame B1 a X» e blocco «in evidenza» (vedi la testa del file).
    Restituisce (pagine con il riquadro, {città: parole della sezione}, pagine con il blocco «in evidenza»)."""
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    dati = SITO.parent / "dati"
    fonti_calendario = {s["fonte"] for s in json.loads((dati / "sessioni.json").read_text(encoding="utf-8"))}
    guide = json.loads((dati / "guida_citta.json").read_text(encoding="utf-8"))["citta"]
    con_riquadro, parole_guida = 0, {}
    for f in sorted((SITO / "citta").glob("*/index.html")):
        sl, h = f.parent.name, f.read_text(encoding="utf-8")
        rel = f"citta/{sl}/index.html"
        m = re.search(r'</h1>\s*<div class="risposta" id="prossimo-esame"[^>]*>(.*?)<p class="lead">', h, re.S)
        if (sl in CITTA_RIQUADRO) != bool(m) or h.count('id="prossimo-esame"') != (1 if sl in CITTA_RIQUADRO else 0):
            err.append(f"{rel}: riquadro «Prossimo esame e iscrizioni» {'assente o non subito sotto il titolo' if sl in CITTA_RIQUADRO else 'in una città fuori elenco'}")
        if m:
            con_riquadro += 1
            slot = re.findall(r'<div class="slot" data-slot>(.*?)</div>\n(?=<div class="slot"|<div class="r-piede")', m.group(1), re.S)
            if len(slot) != 2:
                err.append(f"{rel}: il riquadro «Prossimo esame» non ha i due blocchi (esame, iscrizioni)")
            for blocco in slot:
                visibili = re.findall(r'<div data-fino="(\d{4}-\d\d-\d\d)">', blocco)
                if len(visibili) > 1 or any(date.fromisoformat(x) < oggi for x in visibili):
                    err.append(f"{rel}: nel riquadro «Prossimo esame» c'è una data passata in vista o più di una voce in vista")
                if not visibili and not re.search(r"<p data-riserva[^>]*(?<! hidden)>", blocco):
                    err.append(f"{rel}: riquadro «Prossimo esame» senza data e senza frase di riserva in vista")
            if slot and not any(u in fonti_calendario for u in re.findall(r'href="([^"]+)"', unescape(slot[0]))):
                err.append(f"{rel}: il riquadro «Prossimo esame» non ha il link al calendario ufficiale di sessioni.json")
            if slot and not re.search(r"controllato (il |l')\d", unescape(slot[0])):
                err.append(f"{rel}: il riquadro «Prossimo esame» non dice quando è stato controllato il calendario")
        g = re.search(r'<section>\s*<h2 id="iscriversi">(.*?)</section>', h, re.S)
        if (sl in guide) != bool(g):
            err.append(f"{rel}: sezione «Iscriversi all'esame B1» {'assente' if sl in guide else 'in una città senza testo in guida_citta.json'}")
        if g:
            t = testo(re.sub(r'<p class="small">.*?</p>', " ", g.group(1), flags=re.S))
            parole_guida[sl] = len(re.findall(r"\w+", t))
            if parole_guida[sl] < MIN_PAROLE_GUIDA:
                err.append(f"{rel}: sezione «Iscriversi all'esame B1» con {parole_guida[sl]} parole (minimo {MIN_PAROLE_GUIDA})")
            if "{" in t or "}" in t:
                err.append(f"{rel}: segnaposto non riempito nella sezione «Iscriversi all'esame B1»")
            if not re.search(r"Fonti controllate (il |l')\d", unescape(g.group(1))):
                err.append(f"{rel}: sezione «Iscriversi all'esame B1» senza fonti con data")
    evidenza = 0
    for rel in ["index.html", "risultati/index.html"] + [f"risultati/{f.parent.name}/index.html" for f in sorted((SITO / "risultati").glob("*/index.html"))]:
        h = (SITO / rel).read_text(encoding="utf-8")
        b = re.search(r'<section class="card" id="adesso"[^>]*>(.*?)</section>', h, re.S)
        if not b:
            err.append(f"{rel}: manca il blocco «in evidenza» (risultati attesi e iscrizioni)")
            continue
        evidenza += 1
        for x in re.findall(r'data-via="(\d{4}-\d\d-\d\d)"', b.group(1)):
            if date.fromisoformat(x) < oggi:
                err.append(f"{rel}: nel blocco «in evidenza» una riga con data-via {x} già passata")
        if not re.search(r"(lette|controllati) (il |l')\d", unescape(b.group(1))):
            err.append(f"{rel}: blocco «in evidenza» senza fonti con data")
    return con_riquadro, parole_guida, evidenza


CITTA_ADESSO = ("milano",)  # la stessa di genera.py, scritta a mano apposta
BLOCCHI_ADESSO = {  # id del blocco → pagine che lo devono avere (e nessun'altra)
    "ultima-sessione": ["risultati/cils/index.html"],
    "cittadinanza": ["ente/cils/index.html"],
    "adesso-citta": [f"citta/{c}/index.html" for c in CITTA_ADESSO],
    "calendar": ["en/b1-exam-dates/index.html"],
    "prossima-sessione": ["esempi/cils/index.html", "esempi/cils-b1-standard/index.html"],
}
_MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
_MESI_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
_RE_DATA = re.compile(r"\b(\d{1,2})°? (" + "|".join(_MESI_IT + _MESI_EN) + r")(?: (\d{4}))?\b")
# una data già passata può stare nel blocco solo così: esame fatto, termine passato, giorno di un controllo o di una lettura
_RE_PASSATO_OK = re.compile(r"(esame( CILS)? (del |dell' ?)|esito (del |dell' ?)|dopo (il |l' ?)|passato (il |l' ?)|passed on |closed on |"
                            r"(controllat[oi]|lett[aeo]|rilett[oi]) (il |l' ?)|checked on )$", re.I)


class _Coperture(HTMLParser):
    """Per ogni termine d'iscrizione ancora aperto scritto nel testo di un blocco: è dentro un elemento con data-via o data-chiude
    non oltre quel giorno? (Così il giorno dopo il JS toglie la frase anche senza rigenerare.) scoperte = le frasi senza copertura."""
    VUOTI = {"br", "img", "input", "hr", "meta", "link", "use", "path", "source", "wbr"}

    def __init__(self, termini):
        super().__init__(convert_charrefs=True)
        self.termini, self.pila, self.scoperte = termini, [], []  # termini: {date: [regex del giorno e mese, in italiano e in inglese]}

    def handle_starttag(self, tag, attrs):
        if tag in self.VUOTI:
            return
        a = dict(attrs)
        v = a.get("data-via") or a.get("data-chiude")
        self.pila.append((tag, date.fromisoformat(v) if v else None))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        while self.pila:
            if self.pila.pop()[0] == tag:
                break

    def handle_data(self, data):
        for giorno, regole in self.termini.items():
            if any(r.search(data) for r in regole) and not any(v and v <= giorno for _, v in self.pila):
                self.scoperte.append((giorno, " ".join(data.split())[:70]))


def _piu_mesi(x, n):
    import calendar
    m = x.month - 1 + n
    a, me = x.year + m // 12, m % 12 + 1
    return x.replace(year=a, month=me, day=min(x.day, calendar.monthrange(a, me)[1]))


def _piu_lavorativi(x, n):
    from datetime import timedelta
    while n:
        x += timedelta(days=1)
        if x.weekday() < 5:
            n -= 1
    return x


def controlli_adesso(err):
    """Blocchi «adesso» del 14/12/2026 (vedi la testa del file). Restituisce il numero di blocchi trovati al posto giusto."""
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    dati = SITO.parent / "dati"
    sess = json.loads((dati / "sessioni.json").read_text(encoding="utf-8"))
    adesso = json.loads((dati / "adesso.json").read_text(encoding="utf-8"))
    sedi = json.loads((dati / "sedi.json").read_text(encoding="utf-8"))
    citazioni = {re.sub(r"\s+", " ", c["testo"]) for c in adesso["citazioni"].values()}
    for c in adesso["citazioni"].values():
        if c["fonte"] not in adesso["fonti"]:
            err.append(f"adesso.json: citazione con fonte sconosciuta «{c['fonte']}»")
    ammesse = {date.fromisoformat(adesso["letto_il"])} | {date.fromisoformat(s["verificato_il"]) for s in sedi}
    for s in sess:
        x = date.fromisoformat(s["data"])
        ammesse |= {date.fromisoformat(s[k]) for k in ("data", "scadenza", "iscrizioni_dal", "iscrizioni_al", "risultati_urgenti", "risultati_ordinari", "verificato_il") if s.get(k)}
        if s["ente"] == "CILS":
            ammesse.add(_piu_mesi(x, 3))      # risultato atteso: circa 3 mesi (conto dichiarato in pagina)
        elif s["ente"] == "CELI":
            ammesse.add(_piu_lavorativi(x, 90))  # 90 giorni lavorativi (conto dichiarato in pagina)
    giorni_mese = {(x.day, x.month) for x in ammesse}
    termini = {}  # termini d'iscrizione ancora aperti (termine nazionale o ultimo giorno scritto da Roma Tre)
    for s in sess:
        z = s.get("scadenza") or s.get("iscrizioni_al")
        if z and date.fromisoformat(z) >= oggi:
            x = date.fromisoformat(z)
            termini[x] = [re.compile(rf"\b{x.day}°? {_MESI_IT[x.month - 1]}\b"), re.compile(rf"\b{x.day} {_MESI_EN[x.month - 1]}\b")]
    passate = [s for s in sess if s["ente"] == "CILS" and date.fromisoformat(s["data"]) < oggi <= _piu_mesi(date.fromisoformat(s["data"]), 3)
               and (oggi - date.fromisoformat(s["data"])).days <= 150]
    trovati = 0
    for f in sorted(SITO.rglob("*.html")):
        rel = f.relative_to(SITO).as_posix()
        h = f.read_text(encoding="utf-8")
        for id_, pagine in BLOCCHI_ADESSO.items():
            blocchi = re.findall(r'<section[^>]*\bid="' + id_ + r'"[^>]*>.*?</section>', h, re.S)
            atteso = rel in pagine and not (id_ == "ultima-sessione" and not passate)
            if rel not in pagine:
                if blocchi and not (id_ == "cittadinanza" and rel != "ente/cils/index.html" and "quale certificato vale" not in blocchi[0]):
                    err.append(f"{rel}: blocco «{id_}» in una pagina fuori elenco")
                continue
            if len(blocchi) != (1 if atteso else 0):
                err.append(f"{rel}: blocco «{id_}» {'assente o doppio' if atteso else 'presente senza una sessione in attesa del risultato'} ({len(blocchi)})")
                continue
            if not blocchi:
                continue
            trovati += 1
            b = blocchi[0]
            for x in re.findall(r'data-via="(\d{4}-\d\d-\d\d)"', b):
                if date.fromisoformat(x) < oggi:
                    err.append(f"{rel}: blocco «{id_}» con data-via {x} già passata")
            if re.search(r'rel="[^"]*sponsored|amazon\.|amzn\.|data-libro-proprio', b):
                err.append(f"{rel}: blocco «{id_}» con un link sponsorizzato o al libro")
            if not re.search(r"(controllat[oi]|lett[ae]|checked on) (il |l')?\d", testo(b)):
                err.append(f"{rel}: blocco «{id_}» senza fonte con data")
            cop = _Coperture(termini)
            cop.feed(b)
            for giorno, frase in cop.scoperte:
                err.append(f"{rel}: blocco «{id_}»: il termine d'iscrizione {giorno.isoformat()} è scritto fuori da un data-via o data-chiude: «{frase}»")
            t_ = testo(b)
            for m in _RE_DATA.finditer(t_):
                g, mese, anno = int(m.group(1)), m.group(2), m.group(3)
                me = (_MESI_IT.index(mese) if mese in _MESI_IT else _MESI_EN.index(mese)) + 1
                if not anno:
                    if (g, me) not in giorni_mese:
                        err.append(f"{rel}: blocco «{id_}»: «{m.group(0)}» non è una data dei dati")
                    continue
                try:
                    x = date(int(anno), me, g)
                except ValueError:
                    err.append(f"{rel}: blocco «{id_}»: data impossibile «{m.group(0)}»")
                    continue
                if x not in ammesse:
                    err.append(f"{rel}: blocco «{id_}»: la data «{m.group(0)}» non è in sessioni.json né un risultato atteso né un controllo")
                elif x < oggi and not _RE_PASSATO_OK.search(t_[max(0, m.start() - 40):m.start()]):
                    err.append(f"{rel}: blocco «{id_}»: la data passata «{m.group(0)}» non è presentata come esame fatto, termine passato o controllo")
            if id_ != "calendar":
                for q in re.findall(r"«([^«»]+)»", t_):
                    q = re.sub(r"\s+", " ", q).strip()
                    if (len(q.split()) >= 6 or q.endswith(".")) and q not in citazioni:
                        err.append(f"{rel}: blocco «{id_}»: frase tra «» che non è in adesso.json: «{q[:60]}»")
            if id_ == "calendar":  # una riga per ogni sessione futura di sessioni.json, nessuna in più
                righe = re.findall(r'<tr data-via="(\d{4}-\d\d-\d\d)">', b)
                future = sorted(s["data"] for s in sess if date.fromisoformat(s["data"]) >= oggi)
                if sorted(righe) != future:
                    err.append(f"{rel}: la tabella del calendario ha {len(righe)} righe, le sessioni future sono {len(future)}")
        if any(rel in p for p in BLOCCHI_ADESSO.values()):  # titolo e description: nessuna data passata spacciata per futura
            head = h.split("</head>")[0]
            td = unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1)) + " · " + unescape(re.search(r'<meta name="description" content="([^"]*)"', head).group(1))
            for giorno, regole in termini.items():
                if any(r.search(td) for r in regole):
                    err.append(f"{rel}: titolo o description con il termine d'iscrizione {giorno.isoformat()}, che scade tra una pubblicazione e l'altra")
            for m in _RE_DATA.finditer(td):
                if not m.group(3):
                    continue
                me = (_MESI_IT.index(m.group(2)) if m.group(2) in _MESI_IT else _MESI_EN.index(m.group(2))) + 1
                x = date(int(m.group(3)), me, int(m.group(1)))
                if x not in ammesse or (x < oggi and not re.search(r"Risultati CILS (del |dell')$", td[max(0, m.start() - 20):m.start()])):
                    err.append(f"{rel}: titolo o description con la data «{m.group(0)}» passata o non presente nei dati")
    return trovati


def escape_(u):
    return u.replace("&", "&amp;")


def m_main(h):
    m = re.search(r"<main[^>]*>(.*?)</main>", h, re.S)
    return m.group(1) if m else ""


def controlli_clic_affiliati(err, sotto_soglia):
    """28/11/2026 (scheda 2026-11-28-clic-affiliazioni): ogni link di affiliazione di sito/ ha l'evento GoatCounter
    esameb1.eu/clic/aff-<programma>-<sezione> (programma: italki o amazon; sezione: prima cartella dell'indirizzo); il conteggio è
    quello di monetizzazione.py; l'attributo resta fuori dall'impronta del lastmod; nessun evento nelle pagine sotto la soglia."""
    sys.path.insert(0, str(SITO.parent))
    import genera
    ec, riga = genera.MON.verifica_clic(genera.SITO_ID, SITO, "esameb1.eu", genera.PROGRAMMI_CLIC, genera.sezione_clic)
    err.extend(ec)
    if set(genera.PROGRAMMI_CLIC.values()) - {"italki", "amazon"}:
        err.append(f"contatore dei clic: programmi non previsti {sorted(genera.PROGRAMMI_CLIC.values())}")
    prova = '<title>t</title><main><a href="x" rel="sponsored noopener" target="_blank"{}>y</a></main>'
    if genera.impronta_contenuto(prova.format(' data-goatcounter-click="esameb1.eu/clic/aff-italki-citta"')) != genera.impronta_contenuto(prova.format("")):
        err.append("contatore dei clic: l'attributo data-goatcounter-click dei link di affiliazione cambia l'impronta del lastmod")
    for rel in sotto_soglia:
        f = SITO / rel
        if f.exists() and "/clic/aff-" in f.read_text(encoding="utf-8"):
            err.append(f"{rel}: pagina sotto la soglia con un evento di clic di affiliazione")
    return riga


PAGINE_LIBRO_CILS = ("esempi/cils/index.html", "ente/cils/index.html", "risultati/cils/index.html")  # scritte a mano apposta, come nella scheda
RE_LIBRO_CILS = re.compile(r'<section class="card libro-cils" id="libro-cils".*?</section>', re.S)


def controlli_libro_cils(err, registro, sotto_soglia):
    """28/11/2026 (scheda 2026-11-28-libro-cils-prova): riquadro «libro CILS B1 Cittadinanza in preparazione».
    a) c'è una volta sola in ognuna delle 3 pagine CILS e in nessun'altra pagina; b) un solo evento GoatCounter
    esameb1.eu/clic/libro-cils, su un pulsante che non è un link; c) modulo Netlify «avvisami» con fonte=libro-cils: l'unico campo
    da scrivere è l'email, più la casella del consenso; d) testo onesto: «preparando», «non è ancora in vendita», nessun prezzo, nessun
    link a un negozio, e le sole date scritte sono quelle della decisione e della cancellazione delle email; e) il riquadro resta fuori
    dall'impronta del lastmod e dalla misura delle parole; il riquadro del libro 1 e quello del Pass ci sono ancora."""
    evento = 'data-goatcounter-click="esameb1.eu/clic/libro-cils"'
    for f in sorted(SITO.rglob("*.html")):
        rel = f.relative_to(SITO).as_posix()
        h = f.read_text(encoding="utf-8")
        riquadri = RE_LIBRO_CILS.findall(h)
        if rel not in PAGINE_LIBRO_CILS:
            if riquadri or "libro-cils" in h:
                err.append(f"{rel}: riquadro o evento del libro CILS fuori dalle 3 pagine CILS")
            continue
        if len(riquadri) != 1 or h.count('id="libro-cils"') != 1 or riquadri[0] not in m_main(h):
            err.append(f"{rel}: riquadro del libro CILS assente, doppio o fuori dal <main>")
            continue
        r = riquadri[0]
        # b) evento
        tag = re.findall(r"<(\w+)\b([^>]*" + re.escape(evento) + r"[^>]*)>", r)
        if h.count("/clic/libro-cils") != 1 or len(tag) != 1 or tag[0][0] != "button" or 'type="button"' not in tag[0][1] or "data-goatcounter-title=" not in tag[0][1]:
            err.append(f"{rel}: l'evento esameb1.eu/clic/libro-cils non è una volta sola, su un pulsante con il titolo")
        if 'aria-controls="libro-cils-pannello"' not in r or not re.search(r'<div class="libro-cils-pannello" id="libro-cils-pannello" tabindex="-1" hidden>', r):
            err.append(f"{rel}: il pulsante del libro CILS non apre il pannello del modulo, o il pannello non nasce chiuso")
        # c) modulo
        moduli = re.findall(r"<form\b([^>]*)>(.*?)</form>", r, re.S)
        if len(moduli) != 1:
            err.append(f"{rel}: il riquadro del libro CILS non ha un solo modulo")
            continue
        attr, dentro = moduli[0]
        for pezzo in ('class="form avvisami"', 'name="avvisami"', 'method="POST"', 'action="/"', 'data-netlify="true"', 'netlify-honeypot="bot-field"'):
            if pezzo not in attr:
                err.append(f"{rel}: modulo del libro CILS senza {pezzo}")
        campi = sorted((re.search(r'name="([^"]*)"', c).group(1), (re.search(r'type="([^"]*)"', c) or [None, "text"])[1])
                       for c in re.findall(r"<(?:input|select|textarea)\b[^>]*>", dentro))
        if campi != [("bot-field", "text"), ("consenso", "checkbox"), ("email", "email"), ("fonte", "hidden"), ("form-name", "hidden"), ("source", "hidden")]:
            err.append(f"{rel}: campi del modulo del libro CILS diversi dal previsto (solo email e consenso, più i campi nascosti): {campi}")
        for pezzo in ('<input type="hidden" name="form-name" value="avvisami">', '<input type="hidden" name="fonte" value="libro-cils">',
                      '<input type="email" name="email" required', '<input type="checkbox" name="consenso" value="si" required>', 'href="/privacy.html"',
                      "data-errore hidden"):
            if pezzo not in dentro:
                err.append(f"{rel}: nel modulo del libro CILS manca {pezzo}")
        if "data-ok hidden" not in r[r.find("</form>"):]:
            err.append(f"{rel}: dopo il modulo del libro CILS manca il messaggio di conferma")
        # d) testo onesto
        vis = testo(re.sub(r"<(script|style)\b.*?</\1>", " ", r, flags=re.S))
        for frase in ("Pensiamo di fare un libro di sole prove CILS B1 Cittadinanza", "Non è ancora in vendita", "la data di uscita e il prezzo non sono decisi",
                      "una sola email quando il libro esce", "Posso cancellarmi quando voglio", "solo per questo avviso",
                      "se non lo facciamo, cancelliamo la tua email entro il 15 gennaio 2027", "Non paghi niente"):
            if frase not in vis:
                err.append(f"{rel}: nel riquadro del libro CILS manca «{frase}»")
        if re.search(r"€|\beuro\b|amazon|sconto|gratis|garantit|supera", vis, re.I) or re.search(r'<a\b[^>]*href="(?!/privacy\.html")', r):
            err.append(f"{rel}: il riquadro del libro CILS ha un prezzo, una promessa o un link che non è la privacy")
        date_ = re.findall(r"\b\d{1,2} (?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre) \d{4}\b|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b20\d\d\b", vis)
        if sorted(set(date_)) != ["10 gennaio 2027", "15 gennaio 2027"]:
            err.append(f"{rel}: nel riquadro del libro CILS ci sono date diverse da decisione (10 gennaio 2027) e cancellazione (15 gennaio 2027): {date_}")
        if re.search(r"[\w.+-]+@(?!esempio\.it)[\w-]+\.\w+", vis):
            err.append(f"{rel}: un indirizzo email scritto nel riquadro del libro CILS")
        # e) impronta, misura delle parole, altri riquadri
        import genera
        senza = h.replace(r, "")
        voce = registro.get(rel[:-len("index.html")], [None, None])[1]
        if genera.impronta_contenuto(h) != genera.impronta_contenuto(senza) or (rel not in sotto_soglia and voce != genera.impronta_contenuto(senza)):
            err.append(f"{rel}: il riquadro del libro CILS entra nell'impronta del lastmod (o l'impronta non è quella del registro)")
        if genera._parole_main(h) != genera._parole_main(senza) or genera.parole_principali(m_main(h)) != genera.parole_principali(m_main(senza)):
            err.append(f"{rel}: il riquadro del libro CILS entra nella misura delle parole della pubblicità")
        # /risultati/cils/ non ha mai avuto il riquadro del libro 1
        if (not rel.startswith("risultati/") and 'data-libro-proprio="si"' not in senza) or (rel.startswith("esempi/") and senza.count('id="pass"') != (1 if genera.PASS_ACCESO else 0)):
            err.append(f"{rel}: con il riquadro del libro CILS è sparito il riquadro del libro 1 o quello del Pass")
    for rel in PAGINE_LIBRO_CILS:
        if not (SITO / rel).exists():
            err.append(f"{rel}: pagina CILS mancante")
    # nessun dato personale nel repository: nessun file di iscrizioni fra i dati
    for f in sorted((SITO.parent / "dati").iterdir()):
        if re.search(r"iscri|avvisami|email|libro-cils", f.name, re.I):
            err.append(f"dati/{f.name}: un file che sembra un elenco di iscrizioni non deve stare nel repository")
    return len(PAGINE_LIBRO_CILS)


def main():
    err = []
    pagine = sorted(SITO.rglob("*.html"))
    ids = {f: set(re.findall(r'\sid="([^"]+)"', f.read_text(encoding="utf-8"))) for f in pagine}
    # sitemap.xml è un indice (25/11/2026): le pagine stanno nelle sitemap di sezione elencate; lastmod vero da dati/lastmod.json
    indice = (SITO / "sitemap.xml").read_text(encoding="utf-8")
    file_sm = [u.rsplit("/", 1)[1] for u in re.findall(r"<loc>([^<]+)</loc>", indice)]
    if "<sitemapindex" not in indice or not file_sm:
        err.append("sitemap.xml: non è un indice di sitemap")
    voci = []
    for nome in file_sm:
        if nome == "sitemap-vecchi-indirizzi.xml" or not (SITO / nome).exists():
            err.append(f"sitemap.xml: {nome} non deve stare nell'indice o non esiste")
            continue
        voci += re.findall(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>", (SITO / nome).read_text(encoding="utf-8"))
    sitemap = {u for u, _ in voci}
    if len(voci) != len(sitemap):
        err.append("sitemap: un indirizzo compare in più di una sitemap di sezione")
    registro = json.loads((SITO.parent / "dati" / "lastmod.json").read_text(encoding="utf-8"))["pagine"]
    for u, giorno in voci:
        if registro.get(u[len(URL):], [None])[0] != giorno or not re.fullmatch(r"20\d\d-\d\d-\d\d", giorno):
            err.append(f"sitemap: lastmod di {u} diverso dal registro dati/lastmod.json")
    robots = (SITO / "robots.txt").read_text(encoding="utf-8")
    if robots.count("Sitemap:") != 1 or f"Sitemap: {URL}sitemap.xml" not in robots:
        err.append("robots.txt: deve indicare solo sitemap.xml")
    vecchi = re.findall(r"<loc>([^<]+)</loc>", (SITO / "sitemap-vecchi-indirizzi.xml").read_text(encoding="utf-8"))
    for u in vecchi:  # vecchio host, e la pagina di oggi esiste allo stesso percorso (301 dal vecchio indirizzo, poi 200)
        perc = u[len("https://esameb1.netlify.app/"):]
        if not u.startswith("https://esameb1.netlify.app/") or not (SITO / (perc if perc.endswith(".html") else perc + "index.html")).is_file():
            err.append(f"sitemap-vecchi-indirizzi.xml: {u} non è un vecchio indirizzo con la pagina di oggi")
    if not vecchi:
        err.append("sitemap-vecchi-indirizzi.xml: vuota")
    # la home non linka pagine in noindex (25/11/2026)
    home = (SITO / "index.html").read_text(encoding="utf-8")
    for href in set(re.findall(r'<a [^>]*href="([^"#:]+/)"', home)):
        dest = SITO / href / "index.html"
        if dest.exists() and '<meta name="robots" content="noindex' in dest.read_text(encoding="utf-8"):
            err.append(f"index.html: link a una pagina in noindex: {href}")
    for f in pagine:
        if "<!--piu-usate:" in f.read_text(encoding="utf-8"):
            err.append(f"{f.relative_to(SITO)}: segnaposto «più usate» non riempito")
    n_link = n_faq = 0
    tit, des = collections.defaultdict(list), collections.defaultdict(list)
    for f in pagine:
        h = f.read_text(encoding="utf-8")
        rel = str(f.relative_to(SITO))
        head = h[:h.find("</head>")]
        for v in VERIFICHE:
            if v not in head:
                err.append(f"{rel}: manca la verifica di Search Console")
        m = re.search(r'<link rel="canonical" href="([^"]+)"', head)
        canon = URL + rel.replace("index.html", "")
        if not m or m.group(1) != canon:
            err.append(f"{rel}: canonical {m.group(1) if m else 'assente'}")
        noindex = '<meta name="robots" content="noindex' in head
        if f.name != "404.html" and noindex == (canon in sitemap):
            err.append(f"{rel}: sitemap e noindex incoerenti")
        if noindex and "adsbygoogle" in head:
            err.append(f"{rel}: AdSense in una pagina noindex")
        if h.count("<h1") != 1:
            err.append(f"{rel}: {h.count('<h1')} h1")
        visibile = testo(h)
        visibile_compatto = re.sub(r"\s+", "", visibile)  # i tag in mezzo alle frasi (link, grassetti) lasciano spazi in più
        for blocco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                ld = json.loads(blocco)
            except ValueError:
                err.append(f"{rel}: JSON-LD non valido")
                continue
            grafo = ld.get("@graph", [ld]) if isinstance(ld, dict) else ld
            for nodo in grafo:
                if isinstance(nodo, dict) and nodo.get("@type") == "FAQPage":
                    for q in nodo["mainEntity"]:
                        n_faq += 1
                        for parte in (q["name"], q["acceptedAnswer"]["text"]):
                            if re.sub(r"\s+", "", parte) not in visibile_compatto:
                                err.append(f"{rel}: FAQ non visibile: {parte[:70]}")
        for parola in VIETATE:
            if parola in visibile:
                err.append(f"{rel}: parola «{parola.strip()}» nel testo")
        for href in re.findall(r'href="([^"]+)"', h):
            if href.startswith(("http:", "https:", "mailto:", "tel:", "data:")):
                continue
            n_link += 1
            u = urlparse(unescape(href))
            path = unquote(u.path)
            t = f if not path else ((SITO / path.lstrip("/")) if path.startswith("/") else (f.parent / path)).resolve()
            if path and (path.endswith("/") or t.is_dir()):
                t = t / "index.html"
            if not t.exists():
                if not (SITO / "netlify.toml").read_text(encoding="utf-8").count(f'from = "{path.rstrip("/")}'):
                    err.append(f"{rel}: link rotto {href}")
                continue
            if u.fragment and t.suffix == ".html" and u.fragment not in ids.get(t, set()):
                err.append(f"{rel}: ancora rotta {href}")
        if not noindex and f.name != "404.html":
            t_ = unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1))
            md = re.search(r'<meta name="description" content="([^"]*)"', head)
            d_ = unescape(md.group(1)) if md else ""
            tit[t_].append(rel)
            des[d_].append(rel)
            if len(t_) > 65 or not d_ or len(d_) > 155:
                err.append(f"{rel}: titolo {len(t_)} o description {len(d_)} fuori limite")
    doppi_t = {k: v for k, v in tit.items() if len(v) > 1 and k != "Privacy | EsameB1"}  # privacy it/en: stesso titolo, già noto
    doppi_d = {k: v for k, v in des.items() if len(v) > 1}
    for k, v in doppi_t.items():
        err.append(f"titolo doppio «{k}»: {v}")
    for k, v in doppi_d.items():
        err.append(f"description doppia «{k[:60]}»: {v}")
    n_cpia = controlli_cpia(err)
    n_piede = controlli_piede_contatti(err)
    con_script, sotto, sotto_soglia, simili = controlli_cancello(err)
    n_schede = controlli_scuole(err, sotto_soglia)
    n_cit = controlli_citabile(err, registro, dict(voci), sotto_soglia, set(simili))
    riga_clic = controlli_clic_affiliati(err, sotto_soglia)
    n_cils = controlli_libro_cils(err, registro, sotto_soglia)
    n_riq, parole_guida, n_evid = controlli_indagine(err)
    n_adesso = controlli_adesso(err)
    print(f"cancello della pubblicità (misura rifatta qui, soglia {SOGLIA_PAROLE_PROPRIE} parole proprie): script AdSense su {con_script} pagine, "
          f"{sotto} pagine in indice sotto la soglia senza script e senza link di affiliazione, {len(simili)} pagine con somiglianza da {SOGLIA_SOMIGLIANZA} "
          f"o dell'audit del 6/12 senza script ({', '.join(f'{k} {v}' for k, v in sorted(simili.items()))}), privacy senza script, home con lo script")
    print(f"pagine CPIA controllate contro i dati: {n_cpia}")
    print("link «Contatti» nel piè di pagina: " + ", ".join(f"{lg} {n_piede[lg]}" for lg in ("it", "en", "uk", "ro")) + " pagine")
    print(riga_clic)
    print(f"per le scuole: pagina, modulo «scuole», 3 eventi di clic, pulsante «Sei questa sede?» su {n_schede[0]} schede di {n_schede[1]} pagine città, fuori dall'impronta del lastmod")
    print(f"libro CILS in preparazione: riquadro solo su {n_cils} pagine CILS, evento esameb1.eu/clic/libro-cils, modulo «avvisami» con solo email e consenso (fonte=libro-cils), fuori dall'impronta del lastmod e dalla misura delle parole")
    print(f"formato citabile: {n_cit} pagine con riquadro dei dati ufficiali, data = dateModified = lastmod, fonte e data in ogni riga, titoli e H1 invariati")
    print(f"indagine del 9/12: riquadro «Prossimo esame e iscrizioni» sotto il titolo in {n_riq} città; sezione «Iscriversi» in {len(parole_guida)} città ("
          + ", ".join(f"{k} {v} parole" for k, v in parole_guida.items()) + f"); blocco «in evidenza» su {n_evid} pagine, nessuna data passata in vista")
    print(f"blocchi «adesso» del 14/12: {n_adesso} blocchi al posto giusto, date uguali a sessioni.json, nessuna data passata presentata come futura, frasi citate in adesso.json")
    print(f"pagine {len(pagine)}, in sitemap {len(sitemap)}, link interni {n_link}, domande FAQ {n_faq}, errori {len(err)}")
    for e in err[:60]:
        print("ERRORE:", e)
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
