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
- struttura del 14/12/2026 (controlli_struttura, dati/struttura.json; rifiuto di AdSense per «contenuti di scarso valore»): pagine città solo
  quelle di «citta_tenute»; nessuna pagina di una singola Prefettura o di un singolo CPIA; ogni indirizzo tolto ha il suo 301 in netlify.toml
  verso una pagina viva e in sitemap, e nessun link interno lo punta; riquadro del libro solo su home (sotto le date), /esempi/, /ente/,
  /dopo-esame/; nessun prodotto «in preparazione» (resta solo la lista d'attesa del libro CILS); privacy senza i prodotti tolti; nessuna
  pagina in sitemap sotto 300 parole proprie oltre a quelle elencate in «sotto_soglia_note» (stampate a ogni lancio).
- pagina /cpia/ (dal 14/12/2026 una pagina sola) contro dati/cpia.json: una sezione per ogni CPIA dei dati, codice della scuola e tutte le sedi
  dell'anagrafe nella sua sezione, fonte del Ministero con data di lettura, ogni testo tra «» uguale a una frase citata nei dati, nessun
  riquadro del libro e nessun link sponsorizzato.
- formato «citabile» (27/11/2026, controlli_citabile, dati/citabile.json): riquadro dei dati ufficiali solo nelle pagine dell'elenco, una volta sola;
  data «Pagina aggiornata il» = dateModified = lastmod del registro e della sitemap, e fuori dall'impronta; ogni riga con link alla fonte
  ufficiale e data del controllo; cifre del riquadro uguali ai dati; titolo, H1 e description uguali a prima; Pass, libro e pubblicità al loro posto.
- riquadri del 9/12/2026 (controlli_indagine, indagine sul calo delle visite da Google): «Prossimo esame e iscrizioni» subito sotto l'h1 nelle
  12 città di CITTA_RIQUADRO e solo lì, con data visibile non passata, calendario ufficiale di dati/sessioni.json e giorno del controllo; sezione
  «Iscriversi all'esame B1 a X» nelle città di dati/guida_citta.json con almeno 200 parole, fonti con data e nessun segnaposto rimasto; blocco
  «in evidenza» su home e pagine dei risultati senza righe con data-via già passata.
  Nello stesso giro, dal 14/12/2026 sera: sezione locale «in pratica» (h2 id="in-pratica") nelle 18 città di dati/locale_citta.json e solo lì,
  con almeno 150 parole, fonti con link e data di lettura, nessun segnaposto e nessun indirizzo email; nessun blocco o paragrafo in pagina
  dopo il suo «fino_al» di locale_citta.json (in pagina è un data-via).
- blocchi «adesso» del 14/12/2026 (controlli_adesso, dati/adesso.json): ognuno dei 6 blocchi solo nella sua pagina e una volta sola; nessun data-via
  già passato; ogni termine d'iscrizione ancora aperto sta dentro un data-via o data-chiude con quel giorno (il giorno dopo il JS lo toglie
  anche senza rigenerare) e non compare in titolo e description; ogni data scritta nel blocco è una data di dati/sessioni.json, il risultato atteso contato sulla regola dell'ente, o il giorno di
  un controllo; una data già passata compare solo come esame fatto, termine passato o giorno di un controllo; ogni frase tra «» è in adesso.json;
  nessun link sponsorizzato o al libro dentro i blocchi; description senza date passate (salvo la sessione fatta di /risultati/cils/).
- libro dopo l'esercizio (16/12/2026): riquadro del libro sotto i file ufficiali o dopo la parte «come esercitarsi» solo in 8 pagine di /esempi/, un evento dei clic
  per pagina (esameb1.eu/clic/libro-dopo-…), un solo pulsante, link diretto senza codice, nessun prezzo, promessa o scadenza.
- somiglianza (21/12/2026, controlli_somiglianza, dati/somiglianza_tetti.json): nessuna pagina in sitemap sopra 0,70 di parole in comune
  (testo del <main>) con un'altra pagina in sitemap, salvo un tetto scritto con il motivo; il tetto può solo scendere.
Nato dallo script di controllo usato nelle revisioni del 31/10-12/11/2026 (scratchpad), scritto qui il 13/11/2026.
"""
import collections
import json
import os
import re
import sys
from datetime import date
from html import escape, unescape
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
    """Pagina /cpia/ contro i dati (dal 14/12/2026 una pagina sola, una sezione per CPIA): vedi l'elenco in cima al file.
    Restituisce il numero di CPIA controllati."""
    dati = SITO.parent / "dati"
    D = json.loads((dati / "cpia.json").read_text(encoding="utf-8"))
    f = SITO / "cpia" / "index.html"
    if not f.exists():
        err.append("cpia/index.html: manca la pagina dei CPIA")
        return 0
    for p in sorted((SITO / "cpia").glob("*/index.html")):
        err.append(f"cpia/{p.parent.name}/: pagina di un singolo CPIA (dal 14/12/2026 sono sezioni di /cpia/)")
    h = f.read_text(encoding="utf-8")
    corpo = m_main(h)
    giorno, mese, anno = int(D["anagrafe"]["letta_il"][8:]), int(D["anagrafe"]["letta_il"][5:7]), D["anagrafe"]["letta_il"][:4]
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    if "dati.istruzione.it" not in corpo or f"letta il {giorno} {mesi[mese - 1]} {anno}" not in testo(corpo):
        err.append("cpia/index.html: manca la fonte del Ministero con la data di lettura")
    if 'data-libro-proprio="si"' in corpo or "sponsored" in corpo:
        err.append("cpia/index.html: riquadro del libro o link sponsorizzato nella pagina dei CPIA")
    citate = {"Centro territoriale", "Scuola in Chiaro", "Scritto sul sito", "Non trovato sul sito", "In elenco CILS/CELI/PLIDA", "Cosa non abbiamo trovato"}
    citate |= {x["citazione"] for x in json.loads((dati / "avvisi_sedi.json").read_text(encoding="utf-8"))["avvisi"]}  # avviso ufficiale di una sede
    n = 0
    for c in D["cpia"]:
        m = re.search(rf'<article class="cpia-blocco" id="{re.escape(c["slug"])}">(.*?)</article>', corpo, re.S)
        if not m or corpo.count(f'id="{c["slug"]}"') != 1 or f'href="#{c["slug"]}"' not in corpo:
            err.append(f"cpia/#{c['slug']}: sezione del CPIA assente, doppia o senza link dall'elenco")
            continue
        n += 1
        t = testo(m.group(1))
        if not re.fullmatch(r"[A-Z]{2}MM[0-9A-Z]{6}", c["codice"]) or c["codice"] not in t:
            err.append(f"cpia/#{c['slug']}: codice della scuola assente o non valido")
        for s in c["sedi"]:
            if s["codice"] not in t or s["cap"] not in t or "CARCER" in (s["nome"] + " " + s["indirizzo"]).upper():
                err.append(f"cpia/#{c['slug']}: sede {s['codice']} dell'anagrafe non in pagina")
        sue = {re.sub(r"\s+", " ", x["testo"]) for voci in c["citazioni"].values() for x in voci} | {c["nome_anagrafe"]}
        citate |= sue
        for x in sue:
            if x not in t:
                err.append(f"cpia/#{c['slug']}: frase dei dati non in pagina: {x[:60]}")
    if "Non Disponibile" in testo(corpo):
        err.append("cpia/index.html: «Non Disponibile» nel testo")
    for frase in re.findall(r"«([^»]+)»", testo(corpo)):
        if frase.strip() not in citate:
            err.append(f"cpia/index.html: testo tra virgolette non citato nei dati: {frase[:60]}")
    return n


LIBRO_NOSTRO = "B0HRS46GSB"  # il nostro libro su Amazon: l'unico link che conta come «riquadro del libro»
# Sezioni dove il riquadro del libro può stare (14/12/2026), scritte qui a mano apposta: devono coincidere con dati/struttura.json
LIBRO_SOLO_IN = ("", "esempi/", "ente/", "libro/", "dopo-esame/non-superato/",  # 27/12/2026 (piano di recupero 5.11): via /dopo-esame/ tranne «non superato», più /libro/
                 "citta/", "cittadinanza/", "risultati/", "reddito-minimo-cittadinanza/", "en/")  # 31/12/2026: striscia del libro dove si prepara il B1 per la cittadinanza
MIN_PAROLE_PROPRIE_SITEMAP = 300  # scritta a mano apposta: deve coincidere con dati/struttura.json
SITI_404 = ("poloparitariosanpietro.it/DanteAlighieriIsernia",)  # link esterni che il 14/12/2026 rispondevano 404: non devono tornare
# Parole dei prodotti non usciti tolti il 14/12/2026 (pagina /per-le-scuole/, Pass, riquadro «Libro in arrivo»)
PRODOTTI_TOLTI = (r"In preparazione</span>", r"sc-offerta", r"Mi interessa l[ae] ", r"Licenza di classe", r"Scheda in evidenza", r"Pass EsameB1",
                  r"Libro in arrivo", r"Sei questa sede\?", r'class="sede-tu"', r'name="scuole"', r"sede-sei-tu", r"scuole-licenza", r"scuole-scheda", r"199\s€", r"29\s€ al mese")


def controlli_struttura(err, sitemap, proprie):
    """Struttura del 14/12/2026 (rifiuto di AdSense per «contenuti di scarso valore»), contro dati/struttura.json:
    a) pagine città: tutte e sole quelle di «citta_tenute»; nessuna pagina di una singola Prefettura o di un singolo CPIA; /sedi/ c'è ed è in sitemap;
    b) ogni indirizzo tolto («rinvii»): la pagina non esiste, non è in nessuna sitemap, ha il suo 301 in netlify.toml (con e senza barra
       finale) verso una pagina che esiste, è in sitemap e non è a sua volta rinviata; nessun 301 a catena;
    c) nessun link interno, in nessuna pagina e in nessuna lingua, porta a un indirizzo tolto (anche canonical, hreflang e JSON-LD);
    d) riquadro del libro (link al nostro libro su Amazon) solo su home, /esempi/, /ente/, /dopo-esame/; in home sta sotto il blocco delle date;
    e) nessun prodotto «in preparazione»: nessuna offerta, prezzo o pulsante della vecchia pagina per le scuole, niente Pass, niente
       «Sei questa sede?» sulle schede; al massimo una riga «Lavori in una di queste sedi?» per pagina; fuori dal riquadro del libro CILS
       (l'unica lista d'attesa rimasta, sulle 3 pagine CILS) le parole «in preparazione» non compaiono;
    f) privacy senza i paragrafi dei prodotti tolti; nessun link esterno dell'elenco SITI_404;
    g) parole proprie (misura del cancello della pubblicità): elenco delle pagine in sitemap sotto MIN_PAROLE_PROPRIE_SITEMAP. È un errore
       per le pagine unite (/sedi/, /cittadinanza/, /cpia/), per la home e per ogni pagina che non è in «sotto_soglia_note» di
       dati/struttura.json (le pagine già corte il 14/12/2026: si elencano, non si riempiono di testo; nessuna pagina nuova può aggiungersi).
    Restituisce (pagine città, indirizzi tolti, [(pagina in sitemap sotto la soglia, parole proprie)])."""
    import tomllib
    S = json.loads((SITO.parent / "dati" / "struttura.json").read_text(encoding="utf-8"))
    rinvii, tenute = S["rinvii"], set(S["citta_tenute"])
    if tuple(S["libro_solo_in"]) != LIBRO_SOLO_IN or S["min_parole_proprie_sitemap"] != MIN_PAROLE_PROPRIE_SITEMAP:
        err.append("struttura: «libro_solo_in» o «min_parole_proprie_sitemap» di dati/struttura.json diversi da quelli scritti in verifica.py")
    # a)
    trovate = {p.parent.name for p in (SITO / "citta").glob("*/index.html")}
    for sl in sorted(trovate ^ tenute):
        err.append(f"citta/{sl}/: {'pagina città fuori da «citta_tenute»' if sl in trovate else 'città tenuta senza pagina'}")
    for sez in ("cittadinanza", "cpia"):
        for p in sorted((SITO / sez).glob("*/index.html")):
            err.append(f"{sez}/{p.parent.name}/: pagina singola che doveva diventare una sezione di /{sez}/")
    for u in ("sedi/", "cittadinanza/", "cpia/", "contatti/"):
        if not (SITO / u / "index.html").exists() or URL + u not in sitemap:
            err.append(f"{u}: la pagina non esiste o non è in sitemap")
    # b)
    toml = tomllib.loads((SITO / "netlify.toml").read_text(encoding="utf-8"))
    regole = {r["from"]: r for r in toml.get("redirects", [])}
    tutte_sitemap = "".join(p.read_text(encoding="utf-8") for p in SITO.glob("sitemap*.xml"))
    for da, a in rinvii.items():
        if (SITO / da / "index.html").exists() or (SITO / da.rstrip("/")).exists():
            err.append(f"{da}: indirizzo tolto ma la pagina esiste ancora")
        if f"/{da}<" in tutte_sitemap:
            err.append(f"{da}: indirizzo tolto ancora in una sitemap")
        for forma in ("/" + da.rstrip("/"), "/" + da + "*"):
            r = regole.get(forma)
            if not r or r.get("to") != "/" + a or r.get("status") != 301 or r.get("force") is not True:
                err.append(f"{da}: manca il rinvio 301 da {forma} a /{a} in netlify.toml")
        if a in rinvii or not (SITO / a / "index.html").exists() or URL + a not in sitemap:
            err.append(f"{da}: il rinvio porta a /{a}, che non esiste, non è in sitemap o è a sua volta rinviata")
    # 18/12/2026: Netlify usa la PRIMA regola che corrisponde. Simula l'ordine vero: ogni indirizzo tolto (con e senza «/»,
    # e una sottopagina) deve arrivare alla sua pagina, non a quella di una regola più generale scritta prima.
    ordinate = [r for r in toml.get("redirects", []) if "://" not in r["from"]]

    def prima_regola(percorso):
        for r in ordinate:
            f = r["from"]
            if (f.endswith("*") and percorso.startswith(f[:-1])) or (not f.endswith("*") and percorso.rstrip("/") == f.rstrip("/")):
                return r
        return None
    for da, a in rinvii.items():
        for prova in ("/" + da, "/" + da.rstrip("/"), "/" + da + "x/"):
            r = prima_regola(prova)
            if not r or r.get("to") != "/" + a:
                err.append(f"{da}: {prova} arriva a {r and r.get('to')} invece di /{a} (ordine delle regole in netlify.toml)")
    for r in toml.get("redirects", []):  # nessun 301 del sito porta a un indirizzo tolto (niente catene)
        if r["to"].startswith("/") and r["to"].lstrip("/") in rinvii:
            err.append(f"netlify.toml: il rinvio da {r['from']} porta a {r['to']}, che è un indirizzo tolto")
    # c), d), e), f)
    con_libro = collections.Counter()
    for f in sorted(SITO.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        rel = f.relative_to(SITO).as_posix()
        percorso = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        for href in set(re.findall(r'(?:href|content)="([^"]+)"', h) + re.findall(r'"(?:url|@id|item)": "([^"]+)"', h)):
            if href.startswith(URL):
                dest = href[len(URL):]
            elif href.startswith(("http:", "https:", "mailto:", "tel:", "data:", "#")) or " " in href:
                continue
            else:
                p_ = unquote(urlparse(unescape(href)).path)
                if not p_:
                    continue
                d_ = (SITO / p_.lstrip("/")) if p_.startswith("/") else (f.parent / p_)
                try:
                    dest = os.path.relpath(os.path.normpath(d_), SITO).replace(os.sep, "/")
                except ValueError:
                    continue
            dest = dest.split("#")[0].split("?")[0]
            dest = dest[:-len("index.html")] if dest.endswith("index.html") else dest
            if dest.rstrip("/") + "/" in rinvii:
                err.append(f"{rel}: link a un indirizzo tolto: {href}")
        if LIBRO_NOSTRO in h:
            con_libro[percorso.split("/")[0] + "/" if "/" in percorso else percorso] += 1
            if not (percorso in LIBRO_DIRETTO or percorso == "libro/" or percorso.startswith(LIBRO_STRISCIA)):  # 27/12/2026 (31/12: + LIBRO_STRISCIA): il link ad Amazon solo nelle pagine B1 di /esempi/ e in /libro/
                err.append(f"{rel}: link ad Amazon al libro fuori dalle pagine B1 di /esempi/ e da /libro/")
        senza_cils = RE_LIBRO_CILS.sub(" ", h)
        for modello in PRODOTTI_TOLTI:
            if re.search(modello, senza_cils):
                err.append(f"{rel}: resto di un prodotto tolto il 14/12/2026 ({modello})")
        if rel != "privacy.html" and re.search(r"in preparazione", testo(m_main(senza_cils)), re.I):
            err.append(f"{rel}: «in preparazione» nel testo, fuori dal riquadro del libro CILS")
        if h.count("Lavori in una di queste sedi?") > 1:
            err.append(f"{rel}: la riga «Lavori in una di queste sedi?» compare più di una volta")
        for s in SITI_404:
            if s in h:
                err.append(f"{rel}: link esterno che risponde 404: {s}")
    home = (SITO / "index.html").read_text(encoding="utf-8")
    # 27/12/2026 (piano di recupero 5.1): in home il riquadro del libro sta una volta sola, sotto «Dal certificato alla cittadinanza: i passi»
    # e sopra le città, e porta alla pagina /libro/ (non ad Amazon)
    i_passi, i_libro, i_citta = home.find('<section id="passi">'), home.find('class="libro-mini libro-sito"'), home.find('<section id="citta">')
    if not 0 <= i_passi < home.find("</section>", i_passi) < i_libro < i_citta or home.count('class="libro-mini libro-sito"') != 1 or LIBRO_NOSTRO in home:
        err.append("index.html: il riquadro del libro deve stare una volta sola, sotto i passi e sopra le città, con il link a /libro/")
    priv = testo((SITO / "privacy.html").read_text(encoding="utf-8"))
    for frase in ("Pass EsameB1", "Libro in arrivo", "per le sedi d'esame e le scuole", "licenza", "scheda in evidenza"):
        if frase.lower() in priv.lower():
            err.append(f"privacy.html: c'è ancora «{frase}» (prodotto tolto il 14/12/2026)")
    for frase in ("Titolare del trattamento", "Lista email per le nuove date", "Segnala un errore", "Netlify", "GoatCounter", "artt. 15-22 GDPR", "garanteprivacy.it"):
        if frase not in priv:
            err.append(f"privacy.html: manca «{frase}» (serve per quello che è online)")
    # g)
    sotto = sorted((rel, n) for rel, n in proprie.items()
                   if n < MIN_PAROLE_PROPRIE_SITEMAP and URL + (rel[:-len("index.html")] if rel.endswith("index.html") else rel) in sitemap)
    note = set(S.get("sotto_soglia_note", []))  # le pagine già sotto la soglia il giorno della decisione: elencate, non riempite
    for rel, n in sotto:
        if rel in ("index.html", "sedi/index.html", "cittadinanza/index.html", "cpia/index.html"):
            err.append(f"{rel}: {n} parole proprie, sotto la soglia di {MIN_PAROLE_PROPRIE_SITEMAP} (pagina unita o home)")
        elif rel not in note:
            err.append(f"{rel}: {n} parole proprie, sotto la soglia di {MIN_PAROLE_PROPRIE_SITEMAP}, e non è tra le pagine note di dati/struttura.json "
                       "(«sotto_soglia_note»): una pagina nuova così corta non va in sitemap")
    return len(trovate), len(rinvii), sotto, dict(con_libro)


SOGLIA_PAROLE_PROPRIE = 200  # la stessa di genera.py (MIN_PAROLE_PROPRIE_ADSENSE): qui è scritta a mano apposta, mai sotto 100
SCRIPT_ADSENSE = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"
SOGLIA_SOMIGLIANZA = 0.6  # la stessa di genera.py (MAX_SOMIGLIANZA_ADSENSE), scritta a mano apposta: mai sopra 0,6
# Pagine che l'audit dal vivo del 6/12/2026 vuole senza script AdSense (somiglianza 0,60–0,63 misurata là), scritte a mano apposta
SENZA_SCRIPT_AUDIT = ()  # 29/12/2026: /esempi/c1/ e /esempi/c2/ tolte con un 301 (pacchetto finale); prima ("esempi/c1/index.html", "esempi/c2/index.html")  # fino al 14/12/2026 anche due pagine CPIA, ora sezioni di /cpia/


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
        corpo = RE_LIBRO_DOPO.sub(" ", corpo)  # 16/12/2026: riquadro del libro dopo l'esercizio, fuori dalla misura
        corpo = RE_LIBRO_SITO.sub(" ", corpo)  # 27/12/2026: riquadro del libro verso /libro/, fuori dalla misura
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
    sotto, con_script, simili, tutte_proprie = {}, 0, {}, {}
    for rel, (w, h) in testi.items():
        comune = [False] * len(w)
        for i, g in enumerate(gruppi[rel]):
            if quante[g] >= 3:
                comune[i:i + 5] = [True] * 5
        proprie = comune.count(False)
        tutte_proprie[rel] = proprie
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
    # 29/12/2026 (pacchetto finale, audit punto 4): per le pagine città una seconda misura, «parole proprie rispetto alle pagine generali»:
    # come sopra, ma è comune anche un gruppo di 5 parole che c'è in /cittadinanza/, /sedi/ o in una pagina /ente/ (testo copiato da una
    # pagina generale, che la misura del cancello, «in almeno 3 pagine», contava come proprio). È la misura di MIN_PROPRIE_CITTA.
    hub = set()
    for rel, g in insiemi.items():
        if rel in ("cittadinanza/index.html", "sedi/index.html") or rel.startswith("ente/"):
            hub |= g
    proprie_hub = {}
    for rel, (w, _) in testi.items():
        if not rel.startswith("citta/"):
            continue
        comune = [False] * len(w)
        for i, g in enumerate(gruppi[rel]):
            if quante[g] >= 3 or g in hub:
                comune[i:i + 5] = [True] * 5
        proprie_hub[rel] = comune.count(False)
    return con_script, len(sotto), sotto, simili, tutte_proprie, proprie_hub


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
        # 29/12/2026: ogni pagina ha ora un nodo WebPage (publisher EsameB1): il segno del formato citabile nel JSON-LD è «isBasedOn»
        if rel not in attese and ('class="cit-agg"' in h or 'class="card cit"' in h or 'class="cit card"' in h or '"isBasedOn"' in h):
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
        nodi = [n for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S) for x in [json.loads(b)]
                for n in (x.get("@graph", [x]) if isinstance(x, dict) else x) if isinstance(n, dict)]  # 29/12/2026: un solo script con @graph
        web = [n for n in nodi if n.get("@type") == "WebPage"]
        if not m or not giorno or m.group(1) != giorno or m.group(2) != f"{int(giorno[8:])} {mesi[int(giorno[5:7]) - 1]} {giorno[:4]}":
            err.append(f"{rel}: «Pagina aggiornata il» diversa dal registro dati/lastmod.json ({giorno})")
        if len(web) != 1 or web[0].get("dateModified") != giorno or web[0].get("url") != URL + rel or lastmod_sitemap.get(URL + rel) != giorno:
            err.append(f"{rel}: dateModified, indirizzo o lastmod della sitemap diversi dal registro ({giorno})")
        if any(n.get("@type") == "FAQPage" for n in nodi):  # 29/12/2026 (audit punto 7): FAQPage tolto ovunque; prima doveva essere il primo nodo
            err.append(f"{rel}: FAQPage nel JSON-LD (tolto dal 29/12/2026)")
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
        if rel in LIBRO_DIRETTO and 'data-libro-proprio="si"' not in h:  # 27/12/2026: solo le pagine B1 tengono il riquadro del libro
            err.append(f"{rel}: riquadro del libro sparito")
        if rel not in sotto_soglia and rel + "index.html" not in simili and "adsbygoogle" not in h[:h.find("</head>")]:
            err.append(f"{rel}: script AdSense sparito da una pagina sopra la soglia")
    return len(attese)


# 9/12/2026: le stesse 12 città di genera.CITTA_RIQUADRO (GoatCounter, visite da Google 9-15/11/2026), scritte qui una seconda volta apposta
CITTA_PRATICA_DATI = ("roma", "bologna", "firenze")  # 29/12/2026: «in pratica» costruita dai dati (sedi.json), scritta a mano apposta
CITTA_RIQUADRO = ("milano", "bologna", "torino", "brescia", "parma", "bari", "como", "verona", "monza", "lecco", "roma", "bergamo")
MIN_PAROLE_GUIDA = 200


def controlli_indagine(err):
    """Riquadro «Prossimo esame e iscrizioni», sezione «Iscriversi all'esame B1 a X» e blocco «in evidenza» (vedi la testa del file).
    Restituisce (pagine con il riquadro, {città: parole della sezione}, pagine con il blocco «in evidenza»)."""
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    dati = SITO.parent / "dati"
    fonti_calendario = {s["fonte"] for s in json.loads((dati / "sessioni.json").read_text(encoding="utf-8"))}
    guide = json.loads((dati / "guida_citta.json").read_text(encoding="utf-8"))["citta"]
    LOCALE = json.loads((dati / "locale_citta.json").read_text(encoding="utf-8"))["citta"]
    MIN_PAROLE_LOCALE = 150
    MIN_PAROLE_PRATICA_DATI = 80
    con_riquadro, parole_guida = 0, {}
    for f in sorted((SITO / "citta").glob("*/index.html")):
        sl, h = f.parent.name, f.read_text(encoding="utf-8")
        rel = f"citta/{sl}/index.html"
        # 29/12/2026: tra il titolo e il riquadro c'è la riga «A cura di EsameB1 · Come lavoriamo» (audit punto 1)
        m = re.search(r'</h1>\s*(?:<p class="a-cura">.*?</p>\s*)?<div class="risposta" id="prossimo-esame"[^>]*>(.*?)<p class="lead">', h, re.S)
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
        # testo locale del 14/12 (sera): sezione «in pratica» solo nelle città di dati/locale_citta.json, con le fonti e la data di lettura
        lp = re.search(r'<section>\s*<h2 id="in-pratica">(.*?)</section>', h, re.S)
        # 29/12/2026 (pacchetto finale, audit punto 4): anche le città senza testo locale né guida (Roma, Bologna, Firenze) hanno la
        # sezione, costruita solo dai dati (genera.pratica_da_dati); prima doveva mancare. Stesse regole: parole minime, fonti con data.
        dai_dati = sl in CITTA_PRATICA_DATI
        if (sl in LOCALE or dai_dati) != bool(lp) or h.count('id="in-pratica"') != (1 if (sl in LOCALE or dai_dati) else 0):
            err.append(f"{rel}: sezione locale «in pratica» {'assente' if sl in LOCALE or dai_dati else 'in una città senza testo in locale_citta.json'}")
        if lp:
            t = testo(re.sub(r'<p class="small">.*?</p>', " ", lp.group(1), flags=re.S))
            n_loc = len(re.findall(r"\w+", t))
            # 29/12/2026: la sezione costruita dai dati (Roma, Bologna, Firenze) ha il minimo più basso, MIN_PAROLE_PRATICA_DATI, e
            # almeno 2 blocchi di fatti (h3): non si allunga il testo per passare il conto
            minimo = MIN_PAROLE_PRATICA_DATI if dai_dati else MIN_PAROLE_LOCALE
            if n_loc < minimo or (dai_dati and lp.group(1).count("<h3") < 2):
                err.append(f"{rel}: sezione locale «in pratica» con {n_loc} parole (minimo {minimo}) o, se costruita dai dati, meno di 2 blocchi")
            if "{" in t or "}" in t or "[[" in t or "@" in t:
                err.append(f"{rel}: segnaposto, link non reso o indirizzo email nella sezione locale «in pratica»")
            passate = [x for x in re.findall(r'data-via="(\d{4}-\d\d-\d\d)"', lp.group(1)) if date.fromisoformat(x) < oggi]
            if passate:
                err.append(f"{rel}: nella sezione locale «in pratica» c'è un blocco o un paragrafo con scadenza già passata ({', '.join(passate)})")
            for b in LOCALE.get(sl, {}).get("blocchi", []):
                if b.get("fino_al") and date.fromisoformat(b["fino_al"]) < oggi and escape(b["titolo"], quote=False) in lp.group(1):
                    err.append(f"{rel}: il blocco locale «{b['titolo'][:40]}» è in pagina dopo il suo «fino_al» ({b['fino_al']})")
                if b.get("fino_al") and date.fromisoformat(b["fino_al"]) >= oggi and f'data-via="{b["fino_al"]}"' not in lp.group(1):
                    err.append(f"{rel}: il blocco locale «{b['titolo'][:40]}» ha «fino_al» ma in pagina non porta data-via")
            if not re.search(r"Fonti lette (il |l')\d", unescape(lp.group(1))) or "<a href=" not in lp.group(1).rsplit('<p class="small">', 1)[-1]:
                err.append(f"{rel}: sezione locale «in pratica» senza fonti con data")
    # 29/12/2026 (revisione del pacchetto finale): la riga «Prova B1 online gratis: N domande» (genera.riga_prova_online) dice il numero
    # di domande che ci sono davvero in /prova-b1-online/ (una domanda = un elemento con data-giusta)
    n_prova = (SITO / "prova-b1-online" / "index.html").read_text(encoding="utf-8").count("data-giusta=")
    for f in sorted(SITO.rglob("*.html")):
        for n in re.findall(r"Prova B1 online gratis: (\d+) domande", f.read_text(encoding="utf-8")):
            if int(n) != n_prova:
                err.append(f"{f.relative_to(SITO).as_posix()}: la riga della prova online dice {n} domande, in /prova-b1-online/ sono {n_prova}")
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


# 16/12/2026: riquadro del libro «dopo l'esercizio» (genera.libro_dopo). Pagina -> (evento dei clic, titolo dopo il quale deve stare,
# titoli prima dei quali deve stare): sotto i file ufficiali in CILS, CELI, PLIDA e CERT.IT, dopo «come usare/esercitarti» nelle altre;
# scritti qui a mano apposta: devono coincidere con genera.CLIC_LIBRO_DOPO.
RE_LIBRO_DOPO = re.compile(r'<div class="libro-mini libro-dopo"[^>]*>.*?</a></div></div>', re.S)
RE_LIBRO_SITO = re.compile(r'<div class="libro-mini libro-sito"[^>]*>.*?</a></div></div>', re.S)  # 27/12/2026: riquadro verso /libro/
_PRIMA = ('id="date"', 'id="preparati"')  # il riquadro sta sempre prima delle date e del riquadro «Preparati»
LIBRO_DOPO = {"esempi/": ("libro-dopo-esempi", 'id="esercitarti"', _PRIMA), "esempi/cils/": ("libro-dopo-cils", 'id="file"', ('id="prove"',)),
              "esempi/celi/": ("libro-dopo-celi", 'id="file"', ('id="prove"',)), "esempi/plida/": ("libro-dopo-plida", 'id="file"', ('id="prove"',)),
              "esempi/certit/": ("libro-dopo-certit", 'id="file"', ('id="prove"',)),
              "esempi/cils-b1-standard/": ("libro-dopo-b1standard", 'id="come-usare"', _PRIMA)}  # 27/12/2026: via A2 e B2 (altri livelli)


def controlli_libro_dopo(err):
    """16/12/2026: riquadro del libro dopo l'esercizio. a) solo nelle 8 pagine di LIBRO_DOPO, una volta, dentro il <main>, al suo posto
    (sotto i file ufficiali, o dopo la parte «come esercitarsi» e prima delle date e del riquadro «Preparati»); b) due link (copertina e pulsante) più quello alla pagina degli audio; i primi due al nostro
    libro su Amazon, senza codice affiliato e senza rel sponsored, con l'evento della pagina: ogni evento sta in una pagina sola, così ogni
    posizione si misura a parte; c) un solo pulsante; d) nessun prezzo, nessuna promessa di superare l'esame, nessuna fretta; i numeri
    scritti sono solo quelli delle simulazioni del libro (1-4) e dei livelli; e) elenco uguale a genera.CLIC_LIBRO_DOPO.
    Restituisce il numero di pagine con il riquadro."""
    import genera
    if {k: v[0] for k, v in LIBRO_DOPO.items()} != genera.CLIC_LIBRO_DOPO:
        err.append("libro dopo l'esercizio: l'elenco di verifica.py è diverso da genera.CLIC_LIBRO_DOPO")
    n = 0
    for f in sorted(SITO.rglob("*.html")):
        rel = str(f.relative_to(SITO)).replace("index.html", "")
        h = f.read_text(encoding="utf-8")
        riquadri = RE_LIBRO_DOPO.findall(h)
        if rel not in LIBRO_DOPO:
            if riquadri or "libro-dopo" in h:
                err.append(f"{rel}: riquadro o evento del libro dopo l'esercizio fuori dalle pagine previste")
            continue
        evento, titolo, prima = LIBRO_DOPO[rel]
        main = m_main(h)
        if len(riquadri) != 1 or riquadri[0] not in main:
            err.append(f"{rel}: riquadro del libro dopo l'esercizio assente, doppio o fuori dal <main>")
            continue
        n += 1
        r, i = riquadri[0], main.find(riquadri[0])
        poi = [main.find(x) for x in prima if x in main]  # dei titoli che devono venire dopo, quelli che la pagina ha (almeno uno)
        if not 0 <= main.find(titolo) < i or not poi or any(i >= x for x in poi):
            err.append(f"{rel}: il riquadro del libro dopo l'esercizio non è tra «{titolo}» e «{'», «'.join(prima)}»")
        # 3 link: copertina e pulsante al libro, più il link alla pagina degli audio del libro (interno, senza evento)
        link = re.findall(r"<a ([^>]*)>", r)
        audio = [x for x in link if x == f'href="{"../" * rel.count("/")}audio-libro/"']
        link = [x for x in link if x not in audio]
        if len(audio) != 1:
            err.append(f"{rel}: nel riquadro del libro dopo l'esercizio manca il link alla pagina degli audio del libro (uno solo)")
        if len(link) != 2 or any(f'href="https://www.amazon.it/dp/{LIBRO_NOSTRO}"' not in x or 'data-libro-proprio="si"' not in x or "sponsored" in x
                                 or f'data-goatcounter-click="esameb1.eu/clic/{evento}"' not in x for x in link):
            err.append(f"{rel}: i link del riquadro del libro dopo l'esercizio non sono 2, al nostro libro, senza codice e con l'evento {evento}")
        if r.count('class="btn"') != 1 or h.count(f"/clic/{evento}\"") != 2 or "tag=" in r:
            err.append(f"{rel}: il riquadro del libro dopo l'esercizio deve avere un solo pulsante e l'evento {evento} solo lì")
        t = testo(r)
        if re.search(r"€|euro|prezz|scont|offerta|gratis per|solo oggi|ultim[ie]|affrettati|garant|sicur|superi|promoss|recension|stelle|pagine\b", t, re.I):
            err.append(f"{rel}: nel riquadro del libro dopo l'esercizio c'è un prezzo, una promessa, una recensione o una scadenza")
        if set(re.findall(r"\d+", re.sub(r"\b[ABC][12]\b", " ", t))) - {"1", "2", "3", "4"}:
            err.append(f"{rel}: nel riquadro del libro dopo l'esercizio c'è un numero che non è quello delle simulazioni: {t}")
    return n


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


RE_LIBRO_CILS = re.compile(r'<section class="card libro-cils" id="libro-cils".*?</section>', re.S)


# 27/12/2026: piano di recupero dopo l'aggiornamento di Google di novembre (studio-business/ESAMEB1-PIANO-RECUPERO.md), fase 1. Elenchi
# scritti qui a mano apposta: devono coincidere con dati/struttura.json («libro_diretto», «libro_verso_pagina», «modulo_solo_in»).
LIBRO_DIRETTO = ("esempi/", "esempi/cils/", "esempi/celi/", "esempi/plida/", "esempi/certit/", "esempi/celi-2/", "esempi/cils-b1-standard/",
                 "esempi/ascolto/", "esempi/prova-orale/", "esempi/prova-scritta/", "esempi/simulazione/", "esempi/confronto/")
LIBRO_VERSO_PAGINA = ("", "ente/", "dopo-esame/non-superato/")
# 31/12/2026: pagine con la striscia del libro e link diretto ad Amazon oltre a /esempi/ B1 e /libro/ (dati/struttura.json, «libro_solo_in»)
LIBRO_STRISCIA = tuple(v for v in LIBRO_SOLO_IN if v and v not in ("esempi/", "ente/", "libro/") and v not in LIBRO_VERSO_PAGINA)
MODULO_SOLO_IN = ("", "citta/", "ente/", "iscrizione/", "en/b1-exam-dates/")
TOLTE_410 = ()  # 29/12/2026: decreto-flussi-click-day/ ora 301 a carta-di-soggiorno/ (richiesta di Massimiliano)  # pagine tolte dal piano senza una pagina che le sostituisca: 410 verso /pagina-tolta.html
# 27/12/2026 (revisione): le 12 città con più visite prima del calo (piano, tabella 2b): tetto dello scheletro 20 %; le altre 15 al 25 %, finché
# la fase 2 non aggiunge le righe locali «sede per sede» (date e prezzi nazionali per ente sono in ogni pagina città, per scelta).
CITTA_TOP_PIANO = ("milano", "torino", "bologna", "parma", "verona", "roma", "bari", "brescia", "genova", "como", "napoli", "udine")
MAX_QUOTA_SCHELETRO_ALTRE = 0.25
# Parole proprie (misura del cancello) delle 12 città con il riquadro «Prossimo esame», il 27/12/2026: possono solo salire.
# Seconda revisione (27/12/2026, sera): Milano 1598→1575, Bari 783→781, Parma 600→596 (il prezzo ripetuto due volte ora sta una volta sola,
# nel blocco «Quanto costa» della guida locale), Como 462→458 (nota delle date del riquadro al singolare con un ente solo).
# 29/12/2026 (pacchetto finale, audit punto 4): misura nuova, «parole proprie rispetto alle pagine generali» (controlli_cancello: è comune
# anche il testo uguale a /cittadinanza/, /sedi/, /ente/). Prima il blocco della Prefettura copiato da /cittadinanza/ contava come proprio:
# con la misura nuova, sulle pagine del 28/12, Roma 88, Bologna 54, Firenze 66 parole proprie; oggi 266, 158, 261 (sezione «in pratica»
# dai dati). Valori del 29/12/2026 con la misura nuova; possono solo salire.
MIN_PROPRIE_CITTA = {"milano": 874, "bologna": 158, "torino": 505, "brescia": 359, "parma": 437, "bari": 444, "como": 367, "verona": 234,
                     "monza": 315, "lecco": 269, "roma": 266, "bergamo": 394, "firenze": 261}
PIEDE_VIETATI = ("ricongiungimento-familiare/", "permesso-soggiorno-motivi-familiari/", "idoneita-alloggiativa/", "decreto-flussi-click-day/",
                 "family-reunification-income/")
MAX_QUOTA_SCHELETRO = 0.20  # pagine città: quota di parole in gruppi di 5 parole presenti in almeno metà delle pagine città (misura del piano)
MAX_FAQ_HOME = 4
RE_RIQUADRI_LIBRO = re.compile(r'<div class="libro-mini(?: libro-(?:dopo|sito)"[^>]*|")>.*?</a></div></div>|<section class="card libro libro-top" id="libro">.*?</section>'
                               r'|<aside class="libro-top".*?</aside>|<section class="card libro-cils" id="libro-cils".*?</section>', re.S)


def parole_main_piano(h):
    """Parole del <main> come le misura il piano: senza nav, script, stili, icone, menu a tendina e moduli."""
    m = re.sub(r"<(nav|script|style|svg|select|form)\b.*?</\1>", " ", m_main(h), flags=re.S | re.I)
    m = re.sub(r'<p class="a-cura">.*?</p>', " ", m, flags=re.S)  # 29/12/2026: riga «A cura di EsameB1» del sito, uguale ovunque come il menu
    return re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", m)).lower())


def quote_scheletro(pagine_citta, minimo):
    """{pagina: quota di parole dentro gruppi di 5 parole presenti in almeno «minimo» pagine città}."""
    gr = {k: [tuple(w[i:i + 5]) for i in range(len(w) - 4)] for k, w in pagine_citta.items()}
    quante = collections.Counter(g for k in gr for g in set(gr[k]))
    out = {}
    for k, w in pagine_citta.items():
        com = [False] * len(w)
        for i, g in enumerate(gr[k]):
            if quante[g] >= minimo:
                com[i:i + 5] = [True] * 5
        out[k] = sum(com) / len(w) if w else 0
    return out


ESEMPI_NON_B1 = tuple(f"esempi/{x}/" for x in ("a1", "a2", "b2", "c1", "c2", "cils-a2", "cils-b2", "celi-1", "celi-3", "plida-a2", "plida-b2"))
RE_AMAZON = re.compile(r'href="https?://(?:[\w-]+\.)*(?:amazon\.[a-z.]+|amzn\.[a-z]+)[/"]', re.I)
_RE_BLOCCO_TESTO = re.compile(r"<(p|li)\b[^>]*>(.*?)</\1>", re.S)


def sospese(h):
    """27/12/2026: frasi del <main> (paragrafi e voci di elenco) che finiscono con «:» senza un elenco, una tabella o un riquadro subito dopo."""
    m = m_main(h)
    out = []
    for x in _RE_BLOCCO_TESTO.finditer(m):
        if "<ul" in x.group(2) or "<ol" in x.group(2) or "<table" in x.group(2):
            continue
        t = testo(x.group(2)).strip()
        if t.endswith(":"):
            dopo = m[x.end():x.end() + 400].lstrip()
            if not re.match(r"<(ul|ol|table|div|blockquote|dl|figure|details|section|form|pre)\b|<p class=\"citaz\"|<p>«", dopo):
                out.append(t[-70:])
    return out


def controlli_scadenze_ripetute(err, massimo=2):
    """27/12/2026 (revisione): nella home e nelle pagine città lo stesso termine d'iscrizione ancora aperto (giorno e mese) compare al massimo
    «massimo» volte nel testo visibile del <main> (elenco in alto + calendario, o riquadro + elenco per ente). Restituisce il massimo trovato."""
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    sess = json.loads((SITO.parent / "dati" / "sessioni.json").read_text(encoding="utf-8"))
    termini = {date.fromisoformat(s.get("scadenza") or s["iscrizioni_al"]) for s in sess if (s.get("scadenza") or s.get("iscrizioni_al"))}
    termini = {x for x in termini if x >= oggi}
    peggiore = 0
    for f in [SITO / "index.html"] + sorted((SITO / "citta").glob("*/index.html")):
        m = re.sub(r"<(script|style|select|form)\b.*?</\1>", " ", m_main(f.read_text(encoding="utf-8")), flags=re.S)
        m = re.sub(r'<div data-fino="[^"]+" hidden>.*?</div>\n</div>', " ", m, flags=re.S)  # voci nascoste del riquadro: si vedono solo quando tocca a loro
        t = " ".join(testo(m).split())
        for x in termini:
            n = len(re.findall(rf"\b{x.day}°? {_MESI_IT[x.month - 1]}\b(?! (?!{x.year})\d{{4}})", t))  # un altro anno non conta
            esami = {s["data"] for s in sess if (s.get("scadenza") or s.get("iscrizioni_al")) == x.isoformat()}
            if any(date.fromisoformat(e).day == x.day and date.fromisoformat(e).month == x.month for e in esami):
                continue  # stesso giorno di un esame: il conto non distingue
            peggiore = max(peggiore, n)
            if n > massimo:
                err.append(f"{f.relative_to(SITO).as_posix()}: il termine del {x.day} {_MESI_IT[x.month - 1]} compare {n} volte (al massimo {massimo})")
    return peggiore


def controlli_citta_enti(err, proprie):
    """27/12/2026 (revisione della fase 1). Ogni pagina città, per ogni ente con almeno una sede nella pagina (dati/sedi.json: la provincia per i
    capoluoghi, il comune per le altre città; le sedi lette dal titolo «X a Città (n)» o «X in provincia di …» dei blocchi della pagina sono
    confrontate con sedi.json): una voce (li o riga di tabella) con il marchio dell'ente, la prossima data dell'ente da dati/sessioni.json e il
    suo termine (giorno del termine, o «lo decide il centro»); la riga del costo o il link a /costo/; il blocco della Prefettura con
    «In breve, secondo la Prefettura di X.» quando la Prefettura ha il suo testo in dati/prefetture_locali.json. Le 12 città del riquadro: parole
    proprie non sotto MIN_PROPRIE_CITTA."""
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    dati = SITO.parent / "dati"
    sess = sorted(json.loads((dati / "sessioni.json").read_text(encoding="utf-8")), key=lambda s: s["data"])
    sedi = json.loads((dati / "sedi.json").read_text(encoding="utf-8"))
    citta = {c["slug"]: c for c in json.loads((dati / "citta.json").read_text(encoding="utf-8"))}
    loc = json.loads((dati / "prefetture_locali.json").read_text(encoding="utf-8"))["prefetture"]
    controllate = 0
    for f in sorted((SITO / "citta").glob("*/index.html")):
        sl, h = f.parent.name, f.read_text(encoding="utf-8")
        rel = f"citta/{sl}/"
        m = m_main(h)
        c = citta.get(sl)
        if not c:
            continue
        enti = {x for x in re.findall(r'<h3 id="sedi-([a-z]+)"', m)}
        mappa = {"cils": "CILS", "celi": "CELI", "plida": "PLIDA", "certit": "CERT.IT"}
        enti_pag = {mappa[x] for x in enti if x in mappa}
        enti_dati = {s["ente"] for s in sedi if s["provincia"] == c["provincia"]}
        if not enti_pag <= enti_dati or not enti_pag:
            err.append(f"{rel}: gli enti dei blocchi delle sedi ({', '.join(sorted(enti_pag))}) non tornano con dati/sedi.json")
        voci = re.findall(r"<(li|tr)\b[^>]*>(.*?)</\1>", m, re.S)
        for e in sorted(enti_pag):
            prossima = next((s for s in sess if s["ente"] == e and date.fromisoformat(s["data"]) >= oggi), None)
            if not prossima:
                continue
            x = date.fromisoformat(prossima["data"])
            giorno = rf"\b{x.day}°? {_MESI_IT[x.month - 1]} {x.year}\b"
            t_ = prossima.get("scadenza") or prossima.get("iscrizioni_al")
            if t_:
                y = date.fromisoformat(t_)
                termine = rf"\b{y.day}°? {_MESI_IT[y.month - 1]}\b"
            else:
                termine = r"(lo decide|la decide|decide il suo)"
            if not any(f'eb-{e.replace(".", "")}"' in v for _, v in voci
                       if re.search(giorno, " ".join(testo(v).split())) and re.search(termine, " ".join(testo(v).split()))):
                err.append(f"{rel}: manca la voce {e} con la prossima data ({x.isoformat()}) e il suo termine d'iscrizione")
        if 'id="costo"' not in m and 'href="../../costo/"' not in m:
            err.append(f"{rel}: manca la riga del costo (o il link a /costo/)")
        if sl != "roma":  # 27/12/2026 (seconda revisione): gli 80 € del CERT.IT sono il prezzo della sede di Roma Tre, non di questa città
            t_m = " ".join(testo(m).split())
            for x in re.finditer(r"(?<![\d.,])80 (?:€|euro)\b", t_m):
                if not re.search(r"CERT\.IT|Roma Tre", t_m[max(0, x.start() - 80):x.end() + 50]):
                    continue  # un altro prezzo di 80 € (es. il CELI al CPIA di Modena), non quello di Roma Tre
                if not re.search(r"^.{0,40}(solo alla sede di Roma Tre|valgono per la sede di Roma\b)", t_m[x.end():]):
                    err.append(f"{rel}: «{t_m[max(0, x.start() - 40):x.end() + 30]}»: gli 80 € del CERT.IT vanno detti come prezzo della sola sede di Roma Tre")
        if m.count('id="costo"') != 1 or ('<h3 id="costo">' in m and re.search(r"<strong>Costo (?:a|ad|in) ", m)):
            err.append(f"{rel}: il prezzo deve stare una volta sola (la riga «Costo a X» oppure il blocco «Quanto costa» della guida locale)")
        i = m.find('id="domanda-cittadinanza"')
        if i >= 0:
            sez = m[i:m.find("</section>", i)]
            for para in re.findall(r"<p\b[^>]*>(.*?)</p>", sez, re.S):
                t = testo(para).strip()
                if t and t[0].islower():
                    err.append(f"{rel}: nel blocco della Prefettura un paragrafo comincia in minuscolo: «{t[:50]}»")
            t_sez = " ".join(testo(sez).split())
            if any(v.get("lead") and " ".join(testo(v["lead"]).split())[:60] in t_sez for v in loc.values()) and not re.search(r"In breve, secondo la Prefettura [^:.,]{2,40}[.,]", t_sez):
                err.append(f"{rel}: il testo della Prefettura è in pagina senza «In breve, secondo la Prefettura di ….»")
        r = proprie.get(f"citta/{sl}/index.html")
        # 28/12/2026: le parole proprie scendono anche per un cambio vero degli elenchi ufficiali (una sede in meno a Milano il
        # 28/12). Il pavimento ferma i tagli di testo, non i dati: errore sotto il 90 % del valore del 27/12, avviso sotto il 100 %.
        if sl in MIN_PROPRIE_CITTA and r is not None and r < 0.9 * MIN_PROPRIE_CITTA[sl]:
            err.append(f"{rel}: {r} parole proprie, meno del 90 % di {MIN_PROPRIE_CITTA[sl]} (valore del 29/12/2026, rispetto alle pagine generali): testo tagliato?")
        elif sl in MIN_PROPRIE_CITTA and r is not None and r < MIN_PROPRIE_CITTA[sl]:
            print(f"  avviso: {rel}: {r} parole proprie, sotto le {MIN_PROPRIE_CITTA[sl]} del 29/12/2026 (controllare che siano i dati, non il testo)")
        controllate += 1
    return controllate


def controlli_piano_recupero(err, sitemap):
    """27/12/2026, piano di recupero (fase 1). a) al massimo un riquadro del libro per pagina; b) riquadri del libro solo nelle pagine B1 di
    /esempi/ (link diretto ad Amazon), in home e in /ente/ (riquadro verso /libro/, senza Amazon) e in /libro/; nessuno nelle pagine d'esempio
    degli altri livelli, in /dopo-esame/, /risultati/, città e guide; c) /libro/ esiste, è in sitemap e ha il link ad Amazon; d) modulo
    «avvisami» solo nelle pagine di MODULO_SOLO_IN e senza la promessa di avvisi automatici; e) ogni pagina tolta dal piano non esiste, non è in
    sitemap e ha il suo 301 (dati/struttura.json); f) piede senza le guide sull'immigrazione tolte; g) /chi-siamo/ senza le versioni in
    ucraino e rumeno; h) home: al massimo MAX_FAQ_HOME domande, scadenze d'iscrizione prima del calendario, «Aggiornamenti»; i) pagine
    città: quota dello scheletro (gruppi di 5 parole presenti in almeno metà delle pagine città) al massimo MAX_QUOTA_SCHELETRO in ogni pagina.
    Restituisce la riga del riepilogo."""
    S = json.loads((SITO.parent / "dati" / "struttura.json").read_text(encoding="utf-8"))
    if (tuple(S["libro_diretto"]) != LIBRO_DIRETTO or tuple(S["libro_verso_pagina"]) != LIBRO_VERSO_PAGINA
            or tuple(S["modulo_solo_in"]) != MODULO_SOLO_IN):
        err.append("piano di recupero: «libro_diretto», «libro_verso_pagina» o «modulo_solo_in» di dati/struttura.json diversi da verifica.py")
    # 31/12/2026: la striscia del libro con link diretto ad Amazon torna anche nelle pagine di chi prepara il B1 per la cittadinanza
    # (città, /cittadinanza/, /risultati/, /reddito-minimo-cittadinanza/, inglese): sono le voci di «libro_solo_in» oltre a home,
    # /esempi/, /ente/, /libro/ e alle pagine «verso /libro/».
    striscia = LIBRO_STRISCIA
    n_riq, n_amazon, n_moduli, max_riq = 0, 0, 0, 0
    citta_w = {}
    for f in sorted(SITO.rglob("*.html")):
        rel = f.relative_to(SITO).as_posix()
        p = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        h = f.read_text(encoding="utf-8")
        riq = RE_RIQUADRI_LIBRO.findall(h)
        max_riq = max(max_riq, len(riq))
        n_riq += 1 if riq else 0
        if len(riq) > 1:
            err.append(f"{rel}: {len(riq)} riquadri del libro (al massimo uno per pagina)")
        verso = any((v == "" and p == "") or (v and p.startswith(v)) for v in LIBRO_VERSO_PAGINA)
        diretto = p in LIBRO_DIRETTO or p == "libro/" or any(p.startswith(v) for v in striscia)
        if riq and not (diretto or verso):
            err.append(f"{rel}: riquadro del libro in una pagina dove chi legge non prepara il B1")
        if verso and riq and ('class="libro-mini libro-sito"' not in riq[0] or LIBRO_NOSTRO in h):
            err.append(f"{rel}: in home e in /ente/ il riquadro del libro porta a /libro/, non ad Amazon")
        if verso and p != "" and f.parent.parent.name == "ente" and riq:
            m = m_main(h)
            if not 0 <= m.find('id="prepararsi"') < m.find(riq[0]) < m.find('id="sedi"'):
                err.append(f"{rel}: il riquadro del libro deve stare dopo «Come prepararti» e prima delle sedi")
        if p in ESEMPI_NON_B1 and re.search(r'href="(?:\.\./)*libro/"', m_main(h)):
            err.append(f"{rel}: pagina d'esempio di un altro livello con il link alla pagina del libro (il libro è sul B1)")
        if LIBRO_NOSTRO in h or RE_AMAZON.search(h):  # 27/12/2026: per dominio (amazon.*, amzn.*), non solo per codice del libro
            n_amazon += 1
            if not diretto:
                err.append(f"{rel}: link ad Amazon fuori dalle pagine dove chi legge prepara il B1 (dati/struttura.json)")
        if p.startswith(("", "en/")) and rel.endswith(".html"):
            for frase in sospese(h):
                err.append(f"{rel}: testo che finisce con «:» e non ha niente dopo: «{frase}»")
        moduli = len(re.findall(r'<form\b[^>]*name="avvisami"', h))
        n_moduli += moduli
        ammesso = any((v == "" and p == "") or (v and p.startswith(v)) for v in MODULO_SOLO_IN)
        if moduli and not ammesso:
            err.append(f"{rel}: modulo «avvisami» fuori dalle pagine di date e scadenze")
        if moduli and re.search(r"Ti scriviamo quando esce|Ti scriveremo quando|We write when a new|We will write when", h):
            err.append(f"{rel}: il modulo promette avvisi automatici che non partono")
        piede = h[h.find('<footer class="piede"'):]
        for v in PIEDE_VIETATI:  # il link alla stessa pagina in un'altra lingua (hreflang) non conta
            if re.search(r'<a href="(?:\.\./|\./)*(?:en/)?' + re.escape(v) + r'"(?![^>]*hreflang)', piede):
                err.append(f"{rel}: nel piede c'è ancora il link a {v}")
        if p.startswith("citta/") and p.count("/") == 2 and URL + p in sitemap:
            citta_w[p] = parole_main_piano(RE_RIQUADRI_LIBRO.sub("", h))  # 31/12/2026: la striscia del libro non è testo della pagina
    libro = SITO / "libro" / "index.html"
    if not libro.exists() or URL + "libro/" not in sitemap or LIBRO_NOSTRO not in libro.read_text(encoding="utf-8"):
        err.append("libro/: la pagina del libro non esiste, non è in sitemap o non ha il link ad Amazon")
    import tomllib
    regole = {r["from"]: r for r in tomllib.loads((SITO / "netlify.toml").read_text(encoding="utf-8")).get("redirects", [])}
    tolta = SITO / "pagina-tolta.html"
    if tuple(S.get("tolte_410", [])) != TOLTE_410 or not tolta.exists() or 'name="robots" content="noindex' not in tolta.read_text(encoding="utf-8"):
        err.append("pagina-tolta.html: «tolte_410» di dati/struttura.json diverso da verifica.py, o la pagina del 410 manca o non è in noindex")
    for da in TOLTE_410:
        if da in S["rinvii"] or (SITO / da / "index.html").exists() or URL + da in sitemap:
            err.append(f"{da}: pagina tolta con 410 ancora tra i rinvii 301, online o in sitemap")
        for forma in ("/" + da.rstrip("/"), "/" + da + "*"):
            r = regole.get(forma)
            if not r or r.get("to") != "/pagina-tolta.html" or r.get("status") != 410 or r.get("force") is not True:
                err.append(f"{da}: manca la regola 410 da {forma} a /pagina-tolta.html in netlify.toml")
    chi = testo(m_main((SITO / "chi-siamo" / "index.html").read_text(encoding="utf-8")))
    if re.search(r"piccola rete", chi, re.I):
        err.append("chi-siamo/: c'è ancora la frase sulla «piccola rete di siti» senza siti da nominare")
    if re.search(r"ucrain|rumen", chi, re.I):
        err.append("chi-siamo/: parla ancora delle versioni in ucraino e rumeno (tolte il 18/12/2026)")
    home = (SITO / "index.html").read_text(encoding="utf-8")
    faq_home = len(re.findall(r'"@type":\s*"Question"', home))
    m_h = m_main(home)
    i_faq = m_h.find("Domande frequenti</h2>")
    faq_vis = m_h[i_faq:m_h.find("</section>", i_faq)].count("<details><summary>") if i_faq >= 0 else 0  # 27/12/2026: anche nell'HTML visibile
    # 29/12/2026: il FAQPage è tolto (audit punto 7): nel JSON-LD 0 domande, visibili al massimo MAX_FAQ_HOME (prima: uguali nei due posti)
    if faq_vis > MAX_FAQ_HOME or faq_home:
        err.append(f"index.html: {faq_home} domande nel JSON-LD (devono essere 0: FAQPage tolto) e {faq_vis} visibili (al massimo {MAX_FAQ_HOME})")
    for f in ("pagina-tolta.html", "privacy.html", "contatti/index.html"):
        t = testo((SITO / f).read_text(encoding="utf-8"))
        if f != "pagina-tolta.html" and re.search(r"\bavvisi (sulle|delle) date|Avvisami|iscritto agli avvisi|riquadro del libro «CILS B1 Cittadinanza» \(in preparazione\)", t):
            err.append(f"{f}: parla ancora di «avvisi»/«Avvisami» o del riquadro del libro CILS come se fosse online")
    n_scad = controlli_scadenze_ripetute(err)
    if not 0 <= home.find('class="scad-home"') < home.find('<section id="date">') or 'id="aggiornamenti"' not in home:
        err.append("index.html: mancano le scadenze d'iscrizione prima del calendario o il blocco «Aggiornamenti»")
    q = quote_scheletro(citta_w, (len(citta_w) + 1) // 2) if citta_w else {}
    q3 = quote_scheletro(citta_w, 3) if citta_w else {}
    for k, v in sorted(q.items()):
        tetto = MAX_QUOTA_SCHELETRO if k.split("/")[1] in CITTA_TOP_PIANO else MAX_QUOTA_SCHELETRO_ALTRE
        if v > tetto + 1e-9:
            err.append(f"{k}: {v:.1%} di testo uguale nella maggior parte delle pagine città (massimo {tetto:.0%})")
    import statistics
    med = statistics.median(q.values()) if q else 0
    return (f"piano di recupero del 27/12: riquadri del libro su {n_riq} pagine (al massimo {max_riq} per pagina), link ad Amazon su {n_amazon} pagine, "
            f"modulo «avvisami» {n_moduli} volte; pagine città: scheletro mediana {med:.0%}, massimo {max(q.values(), default=0):.0%} "
            f"(gruppi di 5 parole in almeno metà delle città; in almeno 3 città: mediana {statistics.median(q3.values()) if q3 else 0:.0%}); "
            f"home {faq_home} domande; pagine tolte con 410: {', '.join(TOLTE_410)}; stessa scadenza al massimo {n_scad} volte in una pagina")


def controlli_libro_cils(err, registro, sotto_soglia):
    """27/12/2026 (piano di recupero 5.11): il riquadro «libro CILS B1 Cittadinanza in preparazione» (28/11/2026, lista d'attesa sulle 3
    pagine CILS) è tolto. Nessuna pagina ha più il riquadro, l'evento esameb1.eu/clic/libro-cils o il modulo con fonte=libro-cils.
    Nessun dato personale nel repository: nessun file di iscrizioni fra i dati. Restituisce il numero di pagine con un resto (0)."""
    n = 0
    for f in sorted(SITO.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        if RE_LIBRO_CILS.search(h) or "libro-cils" in h:
            n += 1
            err.append(f"{f.relative_to(SITO).as_posix()}: resto del riquadro del libro CILS (tolto il 27/12/2026)")
    for f in sorted((SITO.parent / "dati").iterdir()):
        if re.search(r"iscri|avvisami|email|libro-cils", f.name, re.I):
            err.append(f"dati/{f.name}: un file che sembra un elenco di iscrizioni non deve stare nel repository")
    return n


# 21/12/2026 (pagine quasi doppie, «Rilevata, ma attualmente non indicizzata» in Search Console): somiglianza del testo tra pagine in
# sitemap, misurata qui con codice scritto a parte (come beforeyoufly e ccnl). Testo dentro <main> senza script e stili, tag tolti, parole
# separate dagli spazi; quota = 2 × parole in comune (contate con le ripetizioni) / (parole di A + parole di B); coppie confrontate solo se
# la pagina più corta ha almeno il 60 % delle parole della più lunga. Una pagina sopra SOGLIA_TESTO è un errore, salvo un tetto in
# dati/somiglianza_tetti.json (misura arrotondata per eccesso al centesimo, con il motivo). Il tetto può solo scendere.
SOGLIA_TESTO, RAPPORTO_LUNGHEZZE = 0.70, 0.6


def _parole_main(t):
    m = re.search(r"<main.*?</main>", t, re.S)
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", m.group(0) if m else t, flags=re.S)
    return re.sub(r"<[^>]+>", " ", t).split()


def _parole_pagina(t):
    """Misura solo informativa (revisione del 21/12/2026): tutto il testo del <body> tranne testata e piè di pagina del sito, script,
    stili e icone svg. Conta anche i blocchi spostati dopo il <main> (città vicine, guide, modulo), che la misura con i tetti non vede."""
    m = re.search(r"<body.*?</body>", t, re.S)
    t = re.sub(r"<header\b.*?</header>|<footer\b.*?</footer>|<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ",
               m.group(0) if m else t, flags=re.S)
    return re.sub(r"<[^>]+>", " ", t).split()


def _piu_simili(pg):
    """{pagina: (quota più alta, pagina più simile)} sulle coppie con lunghezze entro RAPPORTO_LUNGHEZZE."""
    meglio, uu = {}, list(pg)
    for i, a in enumerate(uu):
        ca, la = pg[a]
        for b in uu[i + 1:]:
            cb, lb = pg[b]
            if not la or not lb or min(la, lb) < RAPPORTO_LUNGHEZZE * max(la, lb):
                continue
            q = 2 * sum((ca & cb).values()) / (la + lb)
            for x, y in ((a, b), (b, a)):
                if q > meglio.get(x, (0.0, None))[0]:
                    meglio[x] = (q, y)
    return meglio


def _tetti_committati():
    """I tetti dell'ultima versione salvata in git (HEAD), se il file c'è già: un tetto non può salire sopra quello."""
    import subprocess
    try:
        r = subprocess.run(["git", "show", "HEAD:esameb1/dati/somiglianza_tetti.json"], cwd=SITO.parent, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return {u: x.get("tetto") for u, x in json.loads(r.stdout).get("tetti", {}).items() if isinstance(x, dict)}


def controlli_somiglianza(err, sitemap):
    """Nessuna pagina in sitemap sopra SOGLIA_TESTO di parole in comune con un'altra pagina in sitemap, salvo i tetti di
    dati/somiglianza_tetti.json; errore anche per un tetto di una pagina fuori dalla sitemap o non arrotondato al centesimo, per un tetto
    più alto di quello salvato in git (HEAD: il tetto può solo scendere) e per un tetto oltre 0,01 sopra la misura arrotondata per
    eccesso; avviso per un tetto più di 0,01 sopra la misura di oggi o per una pagina tornata sotto la soglia. Accanto, solo da leggere,
    la stessa misura sul testo di tutta la pagina (_parole_pagina) per le pagine città. Restituisce (pagine misurate, pagine sopra la
    soglia, tetti, quota più alta con le due pagine, avvisi, (quota più alta tra le pagine città a pagina intera, con le due pagine,
    pagine città sopra la soglia a pagina intera))."""
    import math
    T = json.loads((SITO.parent / "dati" / "somiglianza_tetti.json").read_text(encoding="utf-8"))
    if T.get("soglia") != SOGLIA_TESTO:
        err.append(f"somiglianza_tetti.json: «soglia» {T.get('soglia')} diversa da quella scritta in verifica.py ({SOGLIA_TESTO})")
    tetti, avvisi = T.get("tetti", {}), []
    pg, pg_intera = {}, {}
    for u in sorted(sitemap):
        rel = u[len(URL):]
        f = SITO / (rel + "index.html" if rel == "" or rel.endswith("/") else rel)
        if f.exists():
            h = f.read_text(encoding="utf-8")
            w = _parole_main(h)
            pg[rel] = (collections.Counter(w), len(w))
            w = _parole_pagina(h)
            pg_intera[rel] = (collections.Counter(w), len(w))
    meglio = _piu_simili(pg)
    intera = {u: v for u, v in _piu_simili(pg_intera).items() if u.startswith("citta/")}
    top_i = max(((q, u, con) for u, (q, con) in intera.items()), default=(0.0, "", ""))
    info_intera = (top_i, sum(1 for q, _ in intera.values() if q > SOGLIA_TESTO))
    vecchi = _tetti_committati()
    sopra, top = 0, (0.0, "", "")
    for u, (q, con) in sorted(meglio.items()):
        top = max(top, (q, u, con))
        if q <= SOGLIA_TESTO:
            if u in tetti:
                avvisi.append(f"somiglianza_tetti.json: {u or 'home'} è a {q:.3f}, sotto {SOGLIA_TESTO}: il tetto si può togliere")
            continue
        sopra += 1
        serve = math.ceil(round(q * 100, 6)) / 100
        x = tetti.get(u)
        if not isinstance(x, dict) or not isinstance(x.get("tetto"), (int, float)) or not x.get("motivo"):
            err.append(f"{u or 'home'}: {q:.3f} di parole in comune con {con} (sopra {SOGLIA_TESTO}) senza tetto con motivo in dati/somiglianza_tetti.json")
        elif x["tetto"] + 1e-9 < serve:
            err.append(f"{u or 'home'}: {q:.3f} di parole in comune con {con}, sopra il tetto {x['tetto']} (dati/somiglianza_tetti.json)")
        elif x["tetto"] - serve > 0.01 + 1e-9:
            err.append(f"{u or 'home'}: tetto {x['tetto']} oltre 0,01 sopra la misura arrotondata per eccesso ({serve:.2f}): abbassarlo (dati/somiglianza_tetti.json)")
        elif x["tetto"] - q > 0.01 + 1e-9:
            avvisi.append(f"somiglianza_tetti.json: {u or 'home'}: tetto {x['tetto']} oltre 0,01 sopra la misura di oggi ({q:.3f}): abbassarlo")
    for u, x in tetti.items():
        if u not in pg:
            err.append(f"somiglianza_tetti.json: tetto per {u}, che non è nella sitemap")
        elif not isinstance(x, dict) or not isinstance(x.get("tetto"), (int, float)) or round(x["tetto"], 2) != x["tetto"]:
            err.append(f"somiglianza_tetti.json: tetto di {u} mancante o non arrotondato al centesimo")
        elif vecchi is not None and isinstance(vecchi.get(u), (int, float)) and x["tetto"] > vecchi[u] + 1e-9:
            err.append(f"somiglianza_tetti.json: tetto di {u} salito da {vecchi[u]} (HEAD) a {x['tetto']}: un tetto può solo scendere")
        elif vecchi is not None and u not in vecchi and vecchi:
            # Tetto nuovo (21/12, seconda revisione): ammesso solo come tolleranza breve per una pagina spinta appena sopra la soglia da
            # dati nuovi (nuove sedi, sessioni): tetto ≤ 0,72, «motivo» scritto e «scade_il» entro 30 giorni; scaduto = errore, la pagina si riscrive.
            from datetime import date as _d
            try:
                scade = _d.fromisoformat(str(x.get("scade_il", "")))
            except ValueError:
                scade = None
            oggi = _d.today()
            if x["tetto"] > 0.72 + 1e-9 or not str(x.get("motivo", "")).strip() or scade is None or (scade - oggi).days > 30:
                err.append(f"somiglianza_tetti.json: tetto nuovo per {u}, che in HEAD non c'era: ammesso solo fino a 0.72, con «motivo» e «scade_il» entro 30 giorni; altrimenti la pagina si riscrive")
            elif scade < oggi:
                err.append(f"somiglianza_tetti.json: tetto provvisorio di {u} scaduto il {scade.isoformat()}: la pagina si riscrive")
            else:
                avvisi.append(f"somiglianza_tetti.json: tetto provvisorio di {u} ({x['tetto']}) fino al {scade.isoformat()}: riscrivere la pagina prima")
    return len(pg), sopra, len(tetti), top, avvisi, info_intera


# 21/12/2026 (revisione): un punto di dati/prefetture_locali.json che parla di date future («le prossime», «entro il», «non oltre»,
# scadenza, termine) con tutte le date già passate, o con «fino_al» passato, non deve stare in nessuna pagina (né /cittadinanza/ né le
# pagine città). Scritto qui a parte, non preso da genera.py.
MESI_V = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre")


def _tipi_ld(x):
    """Tutti i @type di un JSON-LD, anche annidati (29/12/2026)."""
    if isinstance(x, dict):
        return ([x["@type"]] if "@type" in x else []) + [t for v in x.values() for t in _tipi_ld(v)]
    if isinstance(x, list):
        return [t for v in x for t in _tipi_ld(v)]
    return []


def controlli_punti_prefetture(err, pagine):
    oggi = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()
    rx = re.compile(r"(\d{1,2})°? (" + "|".join(MESI_V) + r")(?: (\d{4}))?")
    L = json.loads((SITO.parent / "dati" / "prefetture_locali.json").read_text(encoding="utf-8"))
    testi = {f: f.read_text(encoding="utf-8") for f in pagine}
    n = scaduti = 0
    for sl, p in L["prefetture"].items():
        for x in p.get("punti", []):
            n += 1
            t = x["testo"] + " " + " ".join(x.get("citazioni", []))
            dd, attesa = [], []
            for m in rx.finditer(t):
                attesa.append((int(m.group(1)), MESI_V.index(m.group(2)) + 1))
                if m.group(3):
                    dd += [date(int(m.group(3)), me, g) for g, me in attesa]
                    attesa = []
            futuro = re.search(r"\bprossim|\bentro il\b|\bnon oltre\b|\bscadenz|\btermine\b", t, re.I)
            if x.get("fino_al"):
                passato = date.fromisoformat(x["fino_al"]) < oggi
            else:
                passato = bool(dd and futuro and max(dd) < oggi)
            if not passato:
                continue
            scaduti += 1
            pezzo = x["testo"][:60]
            for f, h in testi.items():
                if pezzo in h:
                    err.append(f"{f.relative_to(SITO)}: punto della Prefettura ({sl}) «{x['titolo'][:50]}» con date già passate presentate come future")
    return n, scaduti


def controlli_audio_a2(err, sitemap):
    """30/12/2026: pagina esameb1.eu/audio-a2 del libro A2 (QR stampato nel libro: indirizzo e àncore #t01-#t40 non cambiano mai).
    40 tracce in ordine con file esistenti, àncore, titolo esatto, riga sulle voci, noindex, niente AdSense, fuori sitemap,
    nessuna frase dei testi delle tracce (niente trascrizioni né soluzioni), intestazioni noindex dei 40 MP3."""
    if not (SITO.parent / "dati" / "audio_a2.json").exists():
        return
    pag = SITO / "audio-a2" / "index.html"
    if not pag.is_file():
        err.append("audio-a2: manca sito/audio-a2/index.html")
        return
    h = pag.read_text(encoding="utf-8")
    src = re.findall(r'<audio [^>]*src="\.\./audio-a2/(a2-traccia-(\d\d)\.mp3)"', h)
    if [int(n) for _, n in src] != list(range(1, 41)):
        err.append(f"audio-a2: servono 40 lettori audio in ordine 01-40, trovati {len(src)}")
    for f, _ in src:
        if not (SITO / "audio-a2" / f).is_file():
            err.append(f"audio-a2: manca il file {f}")
        if f'href="../audio-a2/{f}" download' not in h:
            err.append(f"audio-a2: manca il link per scaricare {f}")
    for n in range(1, 41):
        if h.count(f'id="t{n:02d}"') != 1:
            err.append(f"audio-a2: àncora #t{n:02d} mancante o doppia")
    if "<h1>Audio del libro Test Italiano A2 Permesso di Soggiorno</h1>" not in h:
        err.append("audio-a2: titolo h1 diverso da quello stampato nel libro")
    if "<strong>Le voci sono sintetiche.</strong>" not in h:
        err.append("audio-a2: manca la riga «Le voci sono sintetiche.»")
    if "Ascolta ogni traccia due volte" in h:  # 2/1/2027, Massimiliano: il testo è già due volte in ogni file
        err.append("audio-a2: c'è ancora «Ascolta ogni traccia due volte» (il testo si ripete già dentro ogni file)")
    if 'content="noindex' not in h or "adsbygoogle" in h or "pagead2" in h:
        err.append("audio-a2: deve essere noindex e senza AdSense")
    if any(u.rstrip("/").endswith("/audio-a2") for u in sitemap):
        err.append("audio-a2: non deve stare nella sitemap")
    testi = (SITO.parent / "audio-a2-sorgente" / "A2_testi_audio.txt").read_text(encoding="utf-8")
    corpo = unescape(re.sub(r"<[^>]+>", " ", h))
    for riga in testi.splitlines():
        riga = re.sub(r"^[A-ZÀ-Ü][\wà-ü' ]{0,20}( \d)?: ", "", riga.strip())
        if len(riga) > 40 and not riga.startswith(("===", "#", "Voci:", "TRACCE", "Pagina", "Regole", "I nomi", "Nei dialoghi", "Nella pagina")) and riga[:40] in corpo:
            err.append(f"audio-a2: la pagina contiene il testo di una traccia: «{riga[:50]}…»")
    toml = (SITO / "netlify.toml").read_text(encoding="utf-8")
    for n in range(1, 41):
        if f'for = "/audio-a2/a2-traccia-{n:02d}.mp3"' not in toml:
            err.append(f"audio-a2: netlify.toml senza intestazioni per a2-traccia-{n:02d}.mp3")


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
    controlli_audio_a2(err, sitemap)  # 30/12/2026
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
    n_tipi = collections.Counter()  # 29/12/2026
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
            # 29/12/2026 (pacchetto finale, audit punto 7): niente FAQPage, EducationEvent né Offer; ogni pagina ha un WebPage con publisher EsameB1
            tipi = [t for t in _tipi_ld(ld)]
            for vietato in ("FAQPage", "EducationEvent", "Offer"):
                if vietato in tipi:
                    err.append(f"{rel}: JSON-LD con {vietato} (tolto dal 29/12/2026)")
            web = [n for n in grafo if isinstance(n, dict) and n.get("@type") == "WebPage"]
            if f.name not in ("404.html", "pagina-tolta.html") and (len(web) != 1 or web[0].get("publisher") != {"@type": "Organization", "name": "EsameB1", "url": "https://esameb1.eu/"}
                                                                  or web[0].get("url") != canon):
                err.append(f"{rel}: JSON-LD senza un solo WebPage con l'indirizzo della pagina e il publisher Organization EsameB1")
            n_tipi.update(tipi)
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
    con_script, sotto, sotto_soglia, simili, proprie, proprie_hub = controlli_cancello(err)
    n_citta, n_tolti, sotto_300, con_libro = controlli_struttura(err, sitemap, proprie)
    n_cit = controlli_citabile(err, registro, dict(voci), sotto_soglia, set(simili))
    riga_clic = controlli_clic_affiliati(err, sotto_soglia)
    n_cils = controlli_libro_cils(err, registro, sotto_soglia)
    piano = controlli_piano_recupero(err, sitemap)
    n_citta_enti = controlli_citta_enti(err, proprie_hub)
    n_riq, parole_guida, n_evid = controlli_indagine(err)
    n_adesso = controlli_adesso(err)
    n_dopo = controlli_libro_dopo(err)
    n_sim, sopra_sim, n_tetti, top_sim, avvisi_sim, (top_int, sopra_int) = controlli_somiglianza(err, sitemap)
    n_punti, n_scaduti = controlli_punti_prefetture(err, pagine)
    print(f"cancello della pubblicità (misura rifatta qui, soglia {SOGLIA_PAROLE_PROPRIE} parole proprie): script AdSense su {con_script} pagine, "
          f"{sotto} pagine in indice sotto la soglia senza script e senza link di affiliazione, {len(simili)} pagine con somiglianza da {SOGLIA_SOMIGLIANZA} "
          f"o dell'audit del 6/12 senza script ({', '.join(f'{k} {v}' for k, v in sorted(simili.items()))}), privacy senza script, home con lo script")
    print(f"CPIA controllati contro i dati nella pagina /cpia/: {n_cpia}")
    print("link «Contatti» nel piè di pagina: " + ", ".join(f"{lg} {n_piede[lg]}" for lg in ("it", "en", "uk", "ro")) + " pagine")
    print(riga_clic)
    print(f"struttura del 14/12: {n_citta} pagine città (dati/struttura.json), {n_tolti} indirizzi tolti ognuno con il suo 301 e nessun link interno; "
          f"link ad Amazon al libro solo su: {', '.join(f'{k or 'home'} {v}' for k, v in sorted(con_libro.items()))}; nessun prodotto «in preparazione»")
    print(f"parole proprie: {len(sotto_300)} pagine in sitemap sotto {MIN_PAROLE_PROPRIE_SITEMAP} (elencate, non riempite): "
          + ", ".join(f"{rel.replace('index.html', '') or 'home'} {n}" for rel, n in sotto_300))
    print(f"libro CILS in preparazione: tolto il 27/12/2026, riquadro ed evento in {n_cils} pagine; nessun file di iscrizioni fra i dati")
    print(piano)
    print(f"pagine città controllate ente per ente (prossima data e termine di ogni ente con sedi, costo, Prefettura): {n_citta_enti}")
    print(f"formato citabile: {n_cit} pagine con riquadro dei dati ufficiali, data = dateModified = lastmod, fonte e data in ogni riga, titoli e H1 invariati")
    print(f"indagine del 9/12: riquadro «Prossimo esame e iscrizioni» sotto il titolo in {n_riq} città; sezione «Iscriversi» in {len(parole_guida)} città ("
          + ", ".join(f"{k} {v} parole" for k, v in parole_guida.items()) + f"); blocco «in evidenza» su {n_evid} pagine, nessuna data passata in vista")
    print(f"blocchi «adesso» del 14/12: {n_adesso} blocchi al posto giusto, date uguali a sessioni.json, nessuna data passata presentata come futura, frasi citate in adesso.json")
    print(f"libro dopo l'esercizio del 16/12: riquadro su {n_dopo} pagine di /esempi/, un evento per pagina ({', '.join(v[0] for v in LIBRO_DOPO.values())}), "
          "un solo pulsante, link diretto senza codice, nessun prezzo e nessuna promessa, fuori dall'impronta del lastmod e dalla misura delle parole")
    print(f"somiglianza del 21/12: {n_sim} pagine in sitemap misurate (parole del <main>), {sopra_sim} sopra {SOGLIA_TESTO} "
          f"({n_tetti} tetti in dati/somiglianza_tetti.json, il tetto può solo scendere), la più alta {top_sim[1] or 'home'} {top_sim[0]:.3f} con {top_sim[2]}; "
          f"solo informativa, pagine città a pagina intera (senza testata, piè di pagina, script, stili, svg): la più alta {top_int[1]} {top_int[0]:.3f} "
          f"con {top_int[2]}, {sopra_int} sopra {SOGLIA_TESTO}")
    print(f"punti delle Prefetture: {n_punti} punti in dati/prefetture_locali.json, {n_scaduti} con date o termini già passati e in nessuna pagina")
    for a in avvisi_sim:
        print("AVVISO:", a)
    print("dati strutturati (tipi nel JSON-LD, 29/12/2026): " + ", ".join(f"{t} {n}" for t, n in n_tipi.most_common()))
    print(f"pagine {len(pagine)}, in sitemap {len(sitemap)}, link interni {n_link}, domande FAQ nel JSON-LD {n_faq}, errori {len(err)}")
    for e in err[:60]:
        print("ERRORE:", e)
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
