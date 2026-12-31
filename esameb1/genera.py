"""Genera il sito statico EsameB1 in esameb1/sito/ a partire da esameb1/dati/.

Uso (dalla radice del repository):
    python3 esameb1/genera.py

Dati: enti.json, sessioni.json (date curate a mano, con fonte), sedi.json (da raccolta/raccogli.py),
citta.json (pagine città). Nessuna dipendenza esterna.
"""
import collections
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import date, timedelta
from decimal import Decimal
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote_plus

RADICE = Path(__file__).resolve().parent
DATI = RADICE / "dati"
SITO = RADICE / "sito"
URL_SITO = "https://esameb1.eu"  # cambiare qui se il nome del sito su Netlify è diverso
NOME = "EsameB1"
# 5/12/2026 (studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md, azione E5): il blocco «Altri strumenti utili» non è più nel piè di
# ogni pagina (anche /en/, /uk/ e /ro/); l'altro sito dello stesso gestore è nominato in una riga della pagina «Chi siamo».
ALTRI_SITI = [  # riga della pagina «Chi siamo» (URL dal genera.py dell'altro sito)
    # EsamiDiStato tolto il 2/12/2026: sito chiuso il 28/11 (link rotto in fondo a ogni pagina)
    # Italy Strikes Today tolto il 5/12/2026: sito chiuso. Con l'elenco vuoto la riga di «Chi siamo» non nomina altri siti.
]
GOOGLE_VERIFICA = "btXTQU_vAoe1K9f3q-43GisAXTiyKQCYcShozNhrAgI"  # Search Console, proprietà https://esameb1.netlify.app (vecchio indirizzo; dal 8/11/2026 il sito è su https://esameb1.eu)
GOOGLE_VERIFICA_DOMINIO = "oqTPjb5TjEbrEBUVj-ToW2AiPp1Vw85qL8ZHibY28FI"  # Search Console, proprietà https://esameb1.eu (8/11/2026): non rimuoverlo

# Contatore visite GoatCounter, account condiviso "rete-siti" della rete (nessun cookie, nessun dato personale conservato).
# Il percorso inviato comprende l'host (location.host + percorso), così nel cruscotto https://rete-siti.goatcounter.com
# ogni sito si distingue dagli altri. Da localhost, da file:// e dalle reti private count.js non invia nulla
# (allow_local resta spento): le prove in locale non contano come visite. Unico punto da cambiare per tutto il sito.
GOATCOUNTER_URL = "https://rete-siti.goatcounter.com/count"
SCRIPT_CONTATORE = ('<script>window.goatcounter={path:function(p){return location.host+p}}</script>'
                    f'<script data-goatcounter="{GOATCOUNTER_URL}" async src="https://gc.zgo.at/count.js"></script>')
# IndexNow (Bing, Yandex, Naver, Seznam): chiave pubblica uguale per tutti i siti della rete. Il generatore scrive
# sito/<chiave>.txt (contenuto: la chiave) accanto a robots.txt; l'invio degli URL lo fa studio-business/strumenti/indexnow.py.
CHIAVE_INDEXNOW = "b5a26a844a465f58552debee2c8a0114"
# Monetizzazione (30/10/2026): codice editore AdSense, elenco dei siti con la pubblicità e domini di affiliazione ammessi stanno
# in un solo file comune, studio-business/strumenti/monetizzazione.json (logica in monetizzazione.py). Con il codice vuoto o con
# questo sito fuori elenco non cambia nulla: niente script nel <head>, niente ads.txt, privacy di oggi.
sys.path.append(str(RADICE.parent / "studio-business" / "strumenti"))
import monetizzazione as MON  # noqa: E402
import genera_en as EN  # noqa: E402  sezione inglese /en/ (dal 31/10/2026)
import genera_lingue as LG  # noqa: E402  sezioni /uk/ e /ro/ (dal 31/10/2026); hreflang e menu delle lingue per tutto il sito
import genera_cpia as CP  # noqa: E402  pagina /cpia/: i CPIA letti, uno per sezione (20/11/2026; dal 14/12/2026 una pagina sola)
import genera_sedi as SD  # noqa: E402  pagina /sedi/: tutte le sedi d'esame per regione e provincia (14/12/2026)
import genera_prova as PV  # noqa: E402  prova B1 online gratuita scritta da noi e prova di domanda «Pass EsameB1» (26/11/2026)
import genera_ufficiali as UF  # noqa: E402  sei pagine «esempi ufficiali» per ente e livello: CILS B2/A2, CELI 3/1, PLIDA B2/A2 (5/12/2026)
import genera_livelli as LV  # noqa: E402  prove d'esempio per livello: CILS B1 standard, A1, C1, C2 (25/11/2026)
import genera_dopo as DP  # noqa: E402  pagine «dopo l'esame» (certificato, tempi per sessione, esame non superato) ed esempi A2 e B2 (15/11/2026)
import genera_guide as GU  # noqa: E402  test A2, carta di soggiorno, cittadinanza per matrimonio, stato della pratica (13/11/2026); ricongiungimento familiare, documenti, permesso per motivi familiari, idoneità alloggiativa (14/11/2026)
SITO_ID = "esameb1"  # nome del sito in monetizzazione.json ("adsense_siti")
ADSENSE_HEAD = MON.script_adsense(SITO_ID)  # "" con AdSense spento; altrimenti a capo + script ufficiale, subito dopo il meta di verifica Google
# Qualità per AdSense (9/11/2026): niente script AdSense nelle pagine noindex o con meno di MIN_PAROLE_ADSENSE parole
# di contenuto principale (testo del <main> senza moduli, script e icone). Al posto dello script il <head> ha il segno
# MON.SEGNO_SENZA_ADSENSE, che monetizzazione.py verifica. Vale anche per /en/, /uk/ e /ro/ (testa_adsense()).
MIN_PAROLE_ADSENSE = 400
# Seconda soglia (26/11/2026, studio-business/ADSENSE-AUDIT-2026-11-26.md): niente script nelle pagine con meno di
# MIN_PAROLE_PROPRIE_ADSENSE «parole proprie», cioè parole che non stanno in nessun gruppo di 5 parole di fila presente in
# almeno PAGINE_GRUPPO_COMUNE pagine del sito (testo del <main> senza briciole, script, stili, icone e menu a tendina).
# È la misura dell'audit: una città con una sola sede ha quasi solo testo uguale alle altre città. L'audit chiede 100;
# la prima soglia era 110 perché la misura rifatta qui si scosta di qualche parola da quella dell'audit (isernia 97 là, 100 qui).
# Dal 5/12/2026 la soglia è 200 (revisione indipendente, AdSense ancora «Getting ready»): le pagine sottili restano senza annunci.
# Si misura a sito finito (parole_proprie_sito(), chiamata da extra()): una pagina che sale sopra la soglia riprende lo
# script da sola, una pagina nuova sotto la soglia nasce senza. Titoli, URL, robots, canonical e sitemap non cambiano.
# Le informative privacy (privacy.html, /privacy/ nelle altre lingue) restano sempre senza script: sono pagine di servizio.
MIN_PAROLE_PROPRIE_ADSENSE = 200
PAGINE_GRUPPO_COMUNE = 3
GRUPPO_PAROLE = 5
# Terza soglia (6/12/2026, audit dal vivo per la revisione AdSense): niente script nelle pagine con somiglianza da
# MAX_SOMIGLIANZA_ADSENSE in su con un'altra pagina della stessa sezione (prima cartella; le pagine di primo livello stanno insieme).
# Somiglianza = quota di gruppi di 5 parole in comune (indice di Jaccard), sullo stesso testo del <main> delle parole proprie
# (_parole_main). È la misura di ccnl/genera.py e dello studio AdSense del 5/12. Si toglie solo lo script, non le affiliazioni.
MAX_SOMIGLIANZA_ADSENSE = 0.6
# Pagine senza script decise a mano, con il motivo. /cpia/torino-2/: l'audit dal vivo del 6/12/2026 la misura 0,60–0,63 (testo della
# pagina online, con testata e riquadri); con la misura qui sopra sui file di oggi fa 0,578 (pagina più simile: /cpia/parma/).
# 15/12/2026: /esempi/c1/ ha una sezione propria in più (durata, punti e quote del C1) e la somiglianza con /esempi/c2/ scende da 0,618 a 0,52,
# sotto la soglia. Le due pagine restano senza script finché l'audit non viene rifatto: sono in SENZA_SCRIPT_AUDIT di verifica.py.
_MOTIVO_AUDIT_C = "audit dal vivo del 6/12/2026 (somiglianza 0,60-0,63 misurata sulla pagina online): senza script finché l'audit non viene rifatto"
SENZA_ADSENSE_A_MANO = {}  # 29/12/2026: /esempi/c1/ e /esempi/c2/ tolte (301 a /esempi/); prima: {"esempi/c1/index.html": _MOTIVO_AUDIT_C, "esempi/c2/index.html": _MOTIVO_AUDIT_C}  # fino al 14/12/2026 anche cpia/torino-2/ e cpia/brescia-1/, ora sezioni di /cpia/


def parole_principali(corpo):
    """Parole del contenuto principale di una pagina: testo visibile del corpo, senza moduli, script, stili e icone SVG."""
    t = re.sub(r'<section class="card libro-cils" id="libro-cils".*?</section>', " ", corpo, flags=re.S)  # 28/11/2026: prova di domanda, non è testo della pagina
    t = re.sub(r"<(form|script|style|svg)\b.*?</\1>", " ", t, flags=re.S | re.I)
    t = unescape(re.sub(r"<[^>]+>", " ", t))
    return len(re.findall(r"\w+", t))


def testa_adsense(corpo, indicizza=True):
    """Script AdSense per il <head> (a capo compreso), oppure il segno «senza pubblicità» se la pagina è noindex o ha poco testo."""
    return MON.script_adsense(SITO_ID, indicizza and parole_principali(corpo) >= MIN_PAROLE_ADSENSE)


_RE_RIQUADRO_AFF = re.compile(r'<section class="card prep".*?</section>', re.S)
_RE_SPONSOR = re.compile(r'<p class="prep-libri">.*?</p>\s*|<p class="[^"]*\baff-nota\b[^"]*">.*?</p>\s*|<a\b[^>]*\brel="[^"]*\bsponsored\b[^"]*"[^>]*>.*?</a>', re.S)
FRASI_SPONSOR = ("\nSu italki scegli tu un insegnante di italiano: fai lezioni 1 a 1 e paghi a lezione.",)  # frase che presenta il link italki
FILE_CANCELLO = DATI / "cancello_pubblicita.json"


def senza_affiliazioni(html):
    """La pagina senza link rel="sponsored", senza le frasi che li presentano e senza le righe di trasparenza (pagine sotto la soglia)."""
    html = _RE_SPONSOR.sub("", html)
    for f in FRASI_SPONSOR:
        html = html.replace(f, "")
    return html


def _parole_main(html):
    """Parole (minuscole) del <main> senza briciole e menu (<nav>), script, stili, icone e menu a tendina; None se non c'è <main>."""
    m = re.search(r"<main[^>]*>(.*?)</main>", html, re.S)
    if not m:
        return None
    t = _RE_RIQUADRO_AFF.sub(" ", m.group(1))  # il riquadro di affiliazione non conta: sotto la soglia viene tolto (stessa misura prima e dopo)
    t = re.sub(r'<section class="card libro-cils" id="libro-cils".*?</section>', " ", t, flags=re.S)  # 28/11/2026: riquadro «libro CILS in preparazione», fuori dalla misura (misura uguale a prima)
    t = re.sub(r'<p class="a-cura">.*?</p>', " ", t, flags=re.S)  # 29/12/2026: la riga «A cura di EsameB1 · Come lavoriamo» è del sito, non della pagina
    t = re.sub(r'<a class="sede-tu".*?</a>', " ", t, flags=re.S)  # 27/11/2026: il pulsante «Sei questa sede?» non è testo della pagina (misura uguale a prima)
    t = re.sub(r'<div class="libro-mini libro-(?:dopo|sito)"[^>]*>.*?</a></div></div>', " ", t, flags=re.S)  # 16/12/2026: riquadro del libro dopo l'esercizio (27/12: e quello verso /libro/), fuori dalla misura
    t = re.sub(r"<(nav|script|style|svg|select)\b.*?</\1>", " ", t, flags=re.S | re.I)
    return re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", t)).lower())


def somiglianza_sito(cartella):
    """{percorso del file: (somiglianza, pagina più simile)} per tutte le pagine HTML di cartella con <main>: indice di Jaccard dei gruppi
    di 5 parole di fila (stesso testo di parole_proprie_sito) con la pagina più simile della stessa sezione (prima cartella; le pagine
    di primo livello stanno insieme). Pagina più simile: percorso relativo a cartella, "" se non ce n'è."""
    cartella = Path(cartella)
    insiemi = {}
    for f in sorted(cartella.rglob("*.html")):
        w = _parole_main(f.read_text(encoding="utf-8"))
        if w is not None:
            insiemi[f] = {tuple(w[i:i + GRUPPO_PAROLE]) for i in range(len(w) - GRUPPO_PAROLE + 1)}
    sezione = lambda f: f.relative_to(cartella).parts[0] if len(f.relative_to(cartella).parts) > 1 else ""  # noqa: E731
    per_sezione = {}
    for f in insiemi:
        per_sezione.setdefault(sezione(f), []).append(f)
    out = {}
    for f, a in insiemi.items():
        meglio, simile = 0.0, ""
        for q in per_sezione[sezione(f)]:
            b = insiemi[q]
            if q == f or not a or not b:
                continue
            x = len(a & b)
            j = x / (len(a) + len(b) - x)
            if j > meglio:
                meglio, simile = j, q.relative_to(cartella).as_posix()
        out[f] = (round(meglio, 3), simile)
    return out


def parole_proprie_sito(cartella):
    """{percorso del file: numero di parole proprie} per tutte le pagine HTML di cartella (misura dell'audit AdSense del 26/11/2026)."""
    from collections import Counter
    parole = {}
    for f in sorted(Path(cartella).rglob("*.html")):
        w = _parole_main(f.read_text(encoding="utf-8"))
        if w is not None:
            parole[f] = w
    gruppi = {f: [tuple(w[i:i + GRUPPO_PAROLE]) for i in range(len(w) - GRUPPO_PAROLE + 1)] for f, w in parole.items()}
    in_quante = Counter(g for gg in gruppi.values() for g in set(gg))
    proprie = {}
    for f, w in parole.items():
        comune = [False] * len(w)
        for i, g in enumerate(gruppi[f]):
            if in_quante[g] >= PAGINE_GRUPPO_COMUNE:
                comune[i:i + GRUPPO_PAROLE] = [True] * GRUPPO_PAROLE
        proprie[f] = comune.count(False)
    return proprie


def _pagina_privacy(f):
    return f.name == "privacy.html" or (f.name == "index.html" and f.parent.name == "privacy")


def soglia_parole_proprie():
    """A sito finito: toglie lo script AdSense (e mette MON.SEGNO_SENZA_ADSENSE) dalle pagine con meno di
    MIN_PAROLE_PROPRIE_ADSENSE parole proprie, dalle pagine con somiglianza da MAX_SOMIGLIANZA_ADSENSE in su (o in
    SENZA_ADSENSE_A_MANO) e dalle informative privacy. Tocca solo quella riga del <head>:
    l'impronta del lastmod (titolo, description, JSON-LD, <main>) non la vede. Restituisce [(percorso, parole proprie)]."""
    tag = MON.tag_adsense(SITO_ID)
    if not tag:
        return []
    tolte, sotto, simili = [], {}, {}
    somiglianza = somiglianza_sito(SITO)  # misurata prima di togliere qualsiasi cosa: la misura non vede né lo script né le affiliazioni
    for f, n in sorted(parole_proprie_sito(SITO).items()):
        rel = f.relative_to(SITO).as_posix()
        privacy = _pagina_privacy(f)
        s_, simile = somiglianza.get(f, (0.0, ""))
        troppo_simile = s_ >= MAX_SOMIGLIANZA_ADSENSE or rel in SENZA_ADSENSE_A_MANO
        if n >= MIN_PAROLE_PROPRIE_ADSENSE and not privacy and not troppo_simile:
            continue
        t = f.read_text(encoding="utf-8")
        testa = t[:t.find("</head>")]
        if tag not in testa:
            continue  # già senza script: noindex, poco testo, 404
        nuovo = t.replace("\n" + tag, "\n" + MON.SEGNO_SENZA_ADSENSE, 1)
        if not privacy and n < MIN_PAROLE_PROPRIE_ADSENSE:
            nuovo = senza_affiliazioni(nuovo)  # sotto la soglia nemmeno link di affiliazione (revisione del 26/11/2026)
            sotto[rel] = n
        elif not privacy:
            simili[rel] = {"somiglianza": s_, "pagina_piu_simile": simile, **({"motivo": SENZA_ADSENSE_A_MANO[rel]} if rel in SENZA_ADSENSE_A_MANO else {})}
        f.write_text(nuovo, encoding="utf-8")
        tolte.append((rel, n))
    FILE_CANCELLO.write_text(json.dumps({"_nota": "Scritto da genera.py (soglia_parole_proprie): pagine in indice sotto la soglia di parole proprie, senza script "
                                         "AdSense e senza link di affiliazione, con la loro misura; pagine con somiglianza da soglia_somiglianza in su (o "
                                         "tolte a mano, con il motivo), senza script AdSense. verifica.py rifà la misura e la confronta. Non modificare a mano.",
                                         "soglia_parole_proprie": MIN_PAROLE_PROPRIE_ADSENSE, "pagine": sotto,
                                         "soglia_somiglianza": MAX_SOMIGLIANZA_ADSENSE, "pagine_simili": simili}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return tolte


AFFILIATI = json.loads((DATI / "affiliati.json").read_text(encoding="utf-8")) if (DATI / "affiliati.json").exists() else {}  # link di affiliazione (dal 30/10/2026: italki)


def ci_sono_affiliati():
    """True se il sito pubblica almeno un link di affiliazione (voce con "url" in dati/affiliati.json):
    accende la sezione privacy sui link di affiliazione. Domini ammessi in monetizzazione.json, controlli in verifica.py."""
    return any(isinstance(v, dict) and v.get("url") for k, v in AFFILIATI.items() if not k.startswith("_"))


# Frasi Amazon (Programma di Affiliazione Amazon EU): la prima va accanto a ogni link Amazon, la seconda nella privacy.
FRASE_AMAZON = "In qualità di Affiliato Amazon, ricevo un guadagno dagli acquisti idonei."
PRIVACY_AMAZON = ("<h2>Programma di Affiliazione Amazon</h2><p>Partecipiamo al Programma di Affiliazione Amazon EU, un programma di "
                  "affiliazione che permette ai siti di ricevere una commissione pubblicitaria pubblicizzando e fornendo link al sito Amazon.it. "
                  f"{FRASE_AMAZON} I link ad Amazon.it portano a ricerche di libri: prezzi e disponibilità li vedi solo su Amazon e possono cambiare.</p>")


def url_affiliato(voce):
    """URL della voce di dati/affiliati.json ("" se assente); errore se il dominio non è ammesso o se Amazon non ha il tag."""
    url = (AFFILIATI.get(voce) or {}).get("url", "")
    if url and not MON.dominio_ammesso(url):
        raise SystemExit(f"affiliati.json: dominio non ammesso in monetizzazione.json: {url}")
    if url and "amazon." in url and "tag=guideesami-21" not in url:
        raise SystemExit(f"affiliati.json: link Amazon senza tag=guideesami-21: {url}")
    return url


def riquadro_preparati(rel, gratis=None, scritto=False, solo_libro=False, libro=True):
    """Riquadro «Preparati alla prova orale» (dal 30/10/2026): insegnante di italiano su italki (voce "italki" di dati/affiliati.json),
    accanto sempre un link gratuito alle prove d'esame ufficiali e, sotto, un link discreto ai libri su Amazon.it (voce "amazon",
    una ricerca con tag=guideesami-21) con la frase obbligatoria di Amazon. Con le due voci vuote (18/12/2026) resta il link gratuito alle prove ufficiali e, dove ammessa, la striscia del libro proprio.
    Al massimo uno per pagina; mai nella privacy e nella 404. Nessun prezzo e nessuna promessa di superare l'esame.
    solo_libro=True (pagine città, 5/12/2026, studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md, azione E2): niente italki e niente
    ricerca libri su Amazon, quindi nessun link di affiliazione e nessuna riga di trasparenza; restano il link gratuito alle prove
    ufficiali e la striscia del libro proprio (link diretto senza codice affiliato).
    libro=False (/esempi/, 16/12/2026): senza la striscia del libro, perché la pagina ha già il riquadro in alto e quello dopo «Come esercitarti»."""
    url = "" if solo_libro else url_affiliato("italki")
    amazon = "" if solo_libro else url_affiliato("amazon")
    # 18/12/2026: senza italki e senza ricerca Amazon (dati/affiliati.json spenti) il riquadro resta come nelle pagine città:
    # link gratuito alle prove ufficiali e, dove ammessa, la striscia del libro proprio.
    gratis = gratis or f"{rel}esempi/"
    italki_txt = ("\nSu italki scegli tu un insegnante di italiano: fai lezioni 1 a 1 e paghi a lezione." if url else "")
    italki_btn = (f'<a class="btn" href="{escape(url)}" rel="sponsored noopener" target="_blank">{ic("voce")}Trova un insegnante di italiano su italki</a>'
                  if url else "")
    libri = (f'\n<p class="prep-libri">{ic("libro")}<a href="{escape(amazon)}" rel="sponsored noopener" target="_blank">'
             f'Libri per prepararsi all\'esame B1 su Amazon</a></p>\n<p class="small aff-nota">{FRASE_AMAZON}</p>' if amazon else "")
    return f"""<section class="card prep" id="preparati" aria-labelledby="preparati-titolo">
<span class="bolla">{ic("voce")}</span>
<div>
<h2 id="preparati-titolo">{("Fatti correggere i testi" if url else "Esercitati sulla prova scritta") if scritto else "Preparati alla prova orale"}</h2>
<p>{("Per la scrittura aiuta far correggere i tuoi testi da un insegnante madrelingua, anche online: ti dice gli errori che ripeti." if url else "Per la scrittura aiuta esercitarsi sulle prove ufficiali: scrivi il testo nel tempo dato e poi confrontalo con le istruzioni della prova.") if scritto else ("La prova orale è la parte che preoccupa molte persone. Per prepararti aiuta parlare spesso con un insegnante madrelingua, anche online." if url else "La prova orale è la parte che preoccupa molte persone. Per prepararti aiuta leggere ad alta voce le tracce delle prove ufficiali e rispondere a voce, cronometrandoti.")}{italki_txt}</p>
<div class="azioni">{italki_btn}<a class="btn btn-2" href="{gratis}">{ic("libro")}Prove d'esame ufficiali gratuite</a></div>
{libro_mini(rel) if libro else ""}{libri}
{MON.nota_trasparenza("it") if url or amazon else ""}
</div>
</section>"""


# Contatore dei clic sui link di affiliazione (28/11/2026, scheda 2026-11-28-clic-affiliazioni): ogni link rel="sponsored" porta
# l'evento GoatCounter esameb1.eu/clic/aff-<programma>-<sezione> (come i riquadri del libro: lo conta count.js, nessuno script
# nuovo). Lo mettono le tre funzioni che scrivono le pagine (pagina, pagina_en, pagina_l), così nessun link esce senza. La sezione
# è la prima cartella dell'indirizzo ("home" per la pagina iniziale). L'attributo resta fuori dall'impronta del lastmod.
DOMINIO_CLIC = URL_SITO.split("//")[1]
PROGRAMMI_CLIC = MON.programmi_clic(AFFILIATI, {"italki": "italki", "amazon": "amazon"})


def sezione_clic(percorso):
    """Sezione del sito per il nome dell'evento: "citta/roma/index.html" -> "citta", "en/cost/" -> "en", "index.html" -> "home"."""
    pezzi = percorso.split("/")
    return pezzi[0] if len(pezzi) > 1 and pezzi[0] else "home"


def con_clic(testo, percorso):
    return MON.segna_clic(testo, DOMINIO_CLIC, sezione_clic(percorso), PROGRAMMI_CLIC)


def riquadro_trasparenza(corpo, lingua="it"):
    """Riga di trasparenza sui link di affiliazione in fondo al contenuto della pagina ("Alcuni link sono di affiliazione: ..."):
    vuota finché la pagina non ha link rel="sponsored" o se un riquadro di affiliazione la mostra già."""
    return MON.riga_trasparenza(corpo, lingua)


# ESAMEB1_OGGI=AAAA-MM-GG simula un altro giorno (prova di «sessioni passate», 19/11/2026); senza, vale la data di oggi.
OGGI = date.fromisoformat(os.environ["ESAMEB1_OGGI"]) if os.environ.get("ESAMEB1_OGGI") else date.today()

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
        "settembre", "ottobre", "novembre", "dicembre"]
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
PREFETTURA = ("https://prefettura.interno.gov.it/sites/default/files/24/2024-06/"
              "certificato_di_conoscenza_della_lingua_italiana_-ente_privato-.pdf")

# Fonti ufficiali su chi deve fare l'esame e chi è esente (lette il 21/10/2026).
MININT_CITTADINANZA = "https://www.interno.gov.it/it/temi/cittadinanza-e-altri-diritti-civili/cittadinanza"
MININT_DOMANDA = "https://www.interno.gov.it/it/temi/cittadinanza-e-altri-diritti-civili/cittadinanza/cittadinanza-invia-tua-domanda"
PREFETTURA_MILANO = "https://prefettura.interno.gov.it/it/prefetture/milano/cittadinanza"
DLCI_RESIDENZA = ("https://libertaciviliimmigrazione.dlci.interno.gov.it/temi/"
                  "concessione-della-cittadinanza-italiana-residenza-sul-territorio-italiano-ai-sensi-dellart-9")
NORMATTIVA_91 = "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1992-02-05;91!vig="  # testo vigente della legge 91/1992 (link usato dal Ministero)

enti = json.loads((DATI / "enti.json").read_text())
sessioni = json.loads((DATI / "sessioni.json").read_text())
_RE_INCOLLATE = re.compile(r"(?<=[a-zà-ù])(Divisione|Centro|Territoriale|Tecnico)\b")


def ripulisci_testo(t):
    """29/12/2026 (pacchetto finale, audit punto 3): righe incollate dalla raccolta (due righe della pagina ufficiale senza spazio,
    «Citta' di TorinoDivisione Cultura…», «CentroTerritoriale», «Circolare MCircolare Ministeriale») e apostrofo al posto dell'accento.
    Solo spazi, virgole e l'accento di «Città»: nessuna parola cambia. I file dei dati restano come li scrive la raccolta."""
    if not t:
        return t
    t = t.replace("Circolare MCircolare", "Circolare")
    t = re.sub(r"\bCitta[’']\s", "Città ", t)
    return _RE_INCOLLATE.sub(lambda m: (", " if m.group(1) in ("Divisione", "Centro") else " ") + m.group(1), t)


sedi = json.loads((DATI / "sedi.json").read_text())
for _s in sedi:
    for _k in ("nome", "indirizzo"):
        _s[_k] = ripulisci_testo(_s.get(_k))
# Pagine di comuni non capoluogo unite alla pagina del capoluogo (12/11/2026, revisione AdSense «contenuti di scarso valore»):
# erano già fuori indice (dati/noindex.json: una sola sede, o due a Voghera, e 0-1 visite in 28 giorni), con la stessa sede già
# elencata nella pagina del capoluogo. La voce resta in dati/citta.json; qui la pagina non si genera più (main() rifà sito/ da zero)
# e netlify.toml rinvia (301) alla pagina del capoluogo. Per riaprire una pagina: togliere la riga e rigenerare.
CITTA_UNITE = {"alba": "cuneo", "borgomanero": "novara", "civitanova-marche": "macerata", "gavardo": "brescia",
               "rovereto": "trento", "schio": "vicenza", "voghera": "pavia"}
citta = [c for c in json.loads((DATI / "citta.json").read_text()) if c["slug"] not in CITTA_UNITE]
# Struttura del sito dal 14/12/2026 (rifiuto di AdSense per «contenuti di scarso valore», NOTE.md): dati/struttura.json dice quali
# città hanno ancora una pagina, dove può stare il riquadro del libro e quali indirizzi tolti rinviano (301) a quale pagina.
STRUTTURA = json.loads((DATI / "struttura.json").read_text(encoding="utf-8"))
CITTA_TENUTE = set(STRUTTURA["citta_tenute"])
RINVII = STRUTTURA["rinvii"]  # "citta/arezzo/" -> "sedi/": indirizzo tolto -> pagina che lo sostituisce
TOLTE_410 = STRUTTURA.get("tolte_410", [])  # 27/12/2026: indirizzi tolti senza una pagina che li sostituisce: rispondono 410
LIBRO_SOLO_IN = tuple(STRUTTURA["libro_solo_in"])  # "" è la home; le altre voci sono l'inizio del percorso
LIBRO_DIRETTO = frozenset(STRUTTURA["libro_diretto"])  # 27/12/2026: le 12 pagine B1 di /esempi/ con il link diretto ad Amazon
LIBRO_VERSO_PAGINA = tuple(STRUTTURA["libro_verso_pagina"])  # 27/12/2026: home e /ente/, riquadro che porta a /libro/
MODULO_SOLO_IN = tuple(STRUTTURA["modulo_solo_in"])  # 27/12/2026: pagine con il modulo «avvisami» ("" è la home; le altre: inizio del percorso)
_RE_MODULO = re.compile(r'<section class="card" id="avvisami">.*?</section>', re.S)


def modulo_ammesso(percorso):
    """True se la pagina può avere il modulo «avvisami» (27/12/2026, piano di recupero 5.13): home, città, /ente/, /iscrizione/, /en/b1-exam-dates/."""
    p = percorso[:-10] if percorso.endswith("index.html") else percorso
    return any((v == "" and p == "") or (v and p.startswith(v)) for v in MODULO_SOLO_IN)


def senza_modulo(html, dove):
    """Toglie il modulo «avvisami» (e il contenitore <aside> rimasto vuoto); i link interni a #avvisami portano a «dove» (il modulo
    della home, o del calendario in inglese)."""
    html = _RE_MODULO.sub("", html)
    html = re.sub(r"<aside>\s*</aside>", "", html)
    return html.replace('href="#avvisami"', f'href="{dove}"')
MIN_PAROLE_PROPRIE_SITEMAP = STRUTTURA["min_parole_proprie_sitemap"]


def libro_ammesso(percorso):
    """True se la pagina può avere un riquadro del nostro libro (27/12/2026, piano di recupero 5.11, dati/struttura.json): le pagine
    B1 di /esempi/ di «libro_diretto», la home, /ente/ e /libro/. Le altre pagine di /esempi/ (A1, A2, B2, C1, C2) e /dopo-esame/ no."""
    p = percorso[:-10] if percorso.endswith("index.html") else percorso
    if p.startswith("esempi/"):
        return p in LIBRO_DIRETTO
    return p == "" or any(v and p.startswith(v) for v in LIBRO_SOLO_IN)


def libro_verso_pagina(percorso):
    """True per le pagine (home, /ente/) dove il riquadro del libro non porta ad Amazon ma alla pagina /libro/."""
    p = percorso[:-10] if percorso.endswith("index.html") else percorso
    return any((v == "" and p == "") or (v and p.startswith(v)) for v in LIBRO_VERSO_PAGINA)


def rinvio_finale(u):
    """Dove porta oggi un indirizzo: se è tra quelli tolti, la pagina che lo sostituisce (un solo salto, mai una catena di 301)."""
    return RINVII.get(u, u)


def controlla_struttura():
    slug_citta = {c["slug"] for c in citta}
    tolte = {u.split("/")[1] for u in RINVII if u.startswith("citta/")}
    e = []
    if CITTA_TENUTE - slug_citta or tolte - slug_citta:
        e.append(f"città sconosciute: {sorted((CITTA_TENUTE | tolte) - slug_citta)}")
    if CITTA_TENUTE & tolte or (CITTA_TENUTE | tolte) != slug_citta:
        e.append(f"ogni città deve essere o tenuta o rinviata, una volta sola: {sorted(slug_citta - CITTA_TENUTE - tolte) + sorted(CITTA_TENUTE & tolte)}")
    for da, a in RINVII.items():
        if not da.endswith("/") or (a and not a.endswith("/")) or a in RINVII or da == a:
            e.append(f"rinvio non valido: {da} -> {a}")
    if e:
        raise SystemExit("ERRORI IN dati/struttura.json:\n" + "\n".join(e))
esempi = json.loads((DATI / "esempi.json").read_text())  # prove d'esempio ufficiali: solo link e descrizione, con data di verifica
esoneri = json.loads((DATI / "esoneri.json").read_text(encoding="utf-8"))  # chi è esonerato dal B1 (cittadinanza) e dal test A2 (permesso UE), con fonti
RICONG = json.loads((DATI / "ricongiungimento.json").read_text(encoding="utf-8"))  # reddito per il ricongiungimento (assegno sociale dell'anno, da aggiornare ogni gennaio)
ENTE ={e["sigla"]: e for e in enti}
SLUG_ENTE = {"CILS": "cils", "CELI": "celi", "PLIDA": "plida", "CERT.IT": "certit"}
RISULTATI = json.loads((DATI / "risultati.json").read_text(encoding="utf-8"))  # pagine /risultati/<ente>/ (dal 30/10/2026): solo fatti scritti dall'ente, con fonte
SLUG_RISULTATI = {s: r["slug"] for s, r in RISULTATI["enti"].items()}  # cils, celi, plida, cert-it


def d(iso):
    return date.fromisoformat(iso)


def data_lunga(iso):
    x = d(iso)
    return f"{GIORNI[x.weekday()]} {x.day} {MESI[x.month - 1]} {x.year}"


def data_breve(iso):
    x = d(iso)
    return f"{x.day} {MESI[x.month - 1]} {x.year}"


def future(lista):
    return [s for s in lista if d(s["data"]) >= OGGI]


def controllo_calendario(sigla):
    """Giorno (ISO) dell'ultima lettura del calendario ufficiale di un ente: la verifica più recente tra le sue sessioni."""
    return max((s["verificato_il"] for s in sessioni if s["ente"] == sigla), default=None)


def senza_date(sigla):
    """Testo per un ente senza sessioni future (19/11/2026): dice quando abbiamo letto il calendario ufficiale.
    La stessa data è nella pagina inglese dell'ente («checked on …»): genera_en.controlli() le confronta."""
    v = controllo_calendario(sigla)
    letto = f" Abbiamo letto il calendario ufficiale {sigla} {il_data(v)}: non c'erano nuove date B1." if v else ""
    return f"Al momento l'ente non ha pubblicato nuove date.{letto} Controlliamo il calendario ufficiale ogni settimana."


def verificato_ultimo():
    date_v = [s["verificato_il"] for s in sessioni] + [s["verificato_il"] for s in sedi]
    return data_breve(max(date_v))


# ---------------------------------------------------------------- identità visiva
# Palette "carta e tricolore": verde italiano profondo, rosso mattone per le urgenze, carta calda di fondo.
# Font: Figtree (SIL OFL, file in assets/fonts/, copiato in sito/fonts/). Icone: SVG in linea (sprite in ogni pagina).
MESI_BREVI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]

ICONE = {
    "cal": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "orologio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "campana": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "tel": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "ok": '<circle cx="12" cy="12" r="9"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>',
    "attenzione": '<path d="m21.7 18-8-14a2 2 0 0 0-3.5 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3Z"/><path d="M12 9v4M12 17h.01"/>',
    "giu": '<path d="m6 9 6 6 6-6"/>',
    "freccia": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M16 13H8M16 17H8"/>',
    "edificio": '<path d="M3 21h18M5 21V10M19 21V10M9 21v-5h6v5M2 10l10-7 10 7"/>',
    "lista": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
    "scudo": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/>',
    "euro": '<path d="M18 7.5A7 7 0 1 0 18 16.5"/><path d="M4 10.5h9M4 13.5h9"/>',
    "libro": '<path d="M2 4h7a3 3 0 0 1 3 3v14a2 2 0 0 0-2-2H2Z"/><path d="M22 4h-7a3 3 0 0 0-3 3v14a2 2 0 0 1 2-2h8Z"/>',
    "voce": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/>',
    "cuffie": '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3ZM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3Z"/>',
    "archivio": '<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8M10 12h4"/>',
    "matita": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
}


def ic(nome, classe="i"):
    return f'<svg class="{classe}" aria-hidden="true" focusable="false"><use href="#i-{nome}"/></svg>'


SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
          + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONE.items())
          + "</defs></svg>")

# Marchio: fumetto (la lingua) con "B1" e una piccola banda tricolore.
MARCHIO = """<svg class="marchio" viewBox="0 0 40 40" aria-hidden="true" focusable="false">
<path d="M8 4h24a6 6 0 0 1 6 6v15a6 6 0 0 1-6 6H17l-7.5 6.2c-.7.6-1.5.1-1.5-.7V31a6 6 0 0 1-6-6V10a6 6 0 0 1 6-6Z" fill="var(--brand)"/>
<text x="20" y="21.6" text-anchor="middle" font-family="Figtree,system-ui,sans-serif" font-weight="800" font-size="15" fill="var(--on-brand)">B1</text>
<rect x="11" y="25.6" width="6" height="2.4" rx="1.1" fill="#3FB37F"/><rect x="17" y="25.6" width="6" height="2.4" rx="1.1" fill="#FFFFFF"/><rect x="23" y="25.6" width="6" height="2.4" rx="1.1" fill="#E4573D"/>
</svg>"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E"
           "%3Cpath d='M8 4h24a6 6 0 0 1 6 6v15a6 6 0 0 1-6 6H17l-7.5 6.2c-.7.6-1.5.1-1.5-.7V31a6 6 0 0 1-6-6V10a6 6 0 0 1 6-6Z' fill='%230B6B4F'/%3E"
           "%3Ctext x='20' y='21.6' text-anchor='middle' font-family='Arial' font-weight='700' font-size='15' fill='white'%3EB1%3C/text%3E"
           "%3Crect x='11' y='25.6' width='6' height='2.4' fill='%233FB37F'/%3E%3Crect x='17' y='25.6' width='6' height='2.4' fill='white'/%3E"
           "%3Crect x='23' y='25.6' width='6' height='2.4' fill='%23E4573D'/%3E%3C/svg%3E")

CSS = """
.a-cura{font-size:.85rem;color:var(--ink-3);margin:2px 0 12px}.a-cura a{color:inherit}
.prova-link{display:flex;gap:8px;align-items:flex-start;background:var(--brand-soft);border-radius:10px;padding:10px 12px;margin:14px 0 0}.prova-link .i{flex:none;margin-top:3px}
@font-face{font-family:"Figtree";src:url("/fonts/figtree.woff2") format("woff2");font-weight:300 900;font-style:normal;font-display:swap}
:root{--bg:#FAF7F2;--surface:#FFFFFF;--surface-2:#F3EEE5;--ink:#1B2A28;--ink-2:#40504C;--ink-3:#5A6965;--line:#E5DDD0;--line-2:#D6CCBC;
--brand:#0B6B4F;--brand-2:#08573F;--on-brand:#FFFFFF;--brand-soft:#E2F0E9;--brand-ink:#08573F;
--rosso:#B3361F;--rosso-soft:#FBE6E0;--warn:#8A4B00;--warn-soft:#FFF2DF;--focus:#1B5FD1;
--hero-a:#0B6B4F;--hero-b:#0A4F3B;--hero-ink:#FFFFFF;--hero-ink-2:#D5ECE2;
--cils:#0D5A8A;--cils-bg:#E1EEF7;--celi:#6A3E9E;--celi-bg:#EEE6F7;--plida:#9A3412;--plida-bg:#FCE9DC;--certit:#7A5E00;--certit-bg:#F8EFCB;
--libro-bg:#FFF4DC;--libro-bordo:#E8A33A;--libro-ink:#3A2600;--libro-ink-2:#5C4214;--libro-etichetta:#2B1C00;
--r-s:8px;--r:14px;--r-l:20px;--ombra:0 1px 2px rgba(27,42,40,.06),0 4px 14px rgba(27,42,40,.06);color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0E1615;--surface:#15201E;--surface-2:#1B2826;--ink:#ECF2EF;--ink-2:#BCCAC5;--ink-3:#97A7A2;
--line:#283734;--line-2:#34463F;--brand:#4CC596;--brand-2:#6AD6AB;--on-brand:#052118;--brand-soft:#13332A;--brand-ink:#7FE0B9;
--rosso:#FF8D74;--rosso-soft:#3B1D16;--warn:#FFB45E;--warn-soft:#33250F;--focus:#8AB4FF;
--hero-a:#123D31;--hero-b:#0C2A22;--hero-ink:#ECF2EF;--hero-ink-2:#B5D6C8;
--cils:#8CC4EE;--cils-bg:#132A3B;--celi:#C9A8F0;--celi-bg:#271D36;--plida:#FFA57A;--plida-bg:#3A2116;--certit:#E8C95A;--certit-bg:#332B10;
--libro-bg:#2E2410;--libro-bordo:#E8A33A;--libro-ink:#FFF1D6;--libro-ink-2:#EAD7B0;--libro-etichetta:#2B1C00;
--ombra:0 1px 2px rgba(0,0,0,.3);color-scheme:dark}}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:12px}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Figtree",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
font-size:17px;line-height:1.6;font-feature-settings:"tnum" 0}
a{color:var(--brand-ink);text-underline-offset:2px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:6px}
.i{width:1.15em;height:1.15em;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-.2em}
.wrap{max-width:1100px;margin:0 auto;padding:0 16px}
.salta{position:absolute;left:-9999px;top:8px;background:var(--surface);color:var(--ink);padding:8px 14px;border-radius:8px;z-index:10}
.salta:focus{left:16px}
/* testata */
header.top{background:var(--surface);border-bottom:1px solid var(--line);position:relative}
header.top::before{content:"";display:block;height:4px;background:linear-gradient(90deg,#0B6B4F 0 33.3%,#F4F1EA 33.3% 66.6%,#C8402A 66.6%)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:60px}
.logo{display:inline-flex;align-items:center;gap:9px;font-weight:800;font-size:1.2rem;color:var(--ink);text-decoration:none;letter-spacing:-.015em;flex:none}
.logo b{color:var(--brand);font-weight:800}
.marchio{width:34px;height:34px;flex:none}
nav.menu{display:flex;align-items:center;gap:2px;white-space:nowrap;min-width:0}
nav.menu a{color:var(--ink-2);text-decoration:none;font-weight:600;font-size:.97rem;padding:8px 10px;border-radius:999px}
nav.menu a:hover{color:var(--brand-ink);background:var(--brand-soft)}
nav.menu a.nav-cta{display:inline-flex;align-items:center;gap:6px;background:var(--brand);color:var(--on-brand);margin-left:6px;padding:8px 14px}
nav.menu a.nav-cta:hover{background:var(--brand-2);color:var(--on-brand)}
.corto{display:none}
@media (max-width:640px){.lungo{display:none}.corto{display:inline}nav.menu a{padding:8px 7px;font-size:.95rem}
nav.menu a.nav-cta{padding:0;width:40px;height:40px;justify-content:center;margin-left:4px}.logo{font-size:1.1rem;gap:7px}.marchio{width:30px;height:30px}}
@media (max-width:350px){.logo-testo{display:none}}
/* titoli */
h1{font-size:clamp(1.55rem,4.2vw,2.4rem);line-height:1.15;letter-spacing:-.025em;margin:0 0 10px;font-weight:800;text-wrap:balance}
h2{font-size:clamp(1.25rem,2.6vw,1.5rem);line-height:1.25;margin:44px 0 14px;letter-spacing:-.015em;font-weight:750;display:flex;align-items:flex-start;gap:10px}
h2 .i{color:var(--brand);width:1em;height:1em;margin-top:.13em}
h3{font-size:1.08rem;margin:22px 0 10px;font-weight:700}
.lead{font-size:1.1rem;color:var(--ink-2);max-width:62ch;margin:0 0 6px}
.small{font-size:.9rem;color:var(--ink-3)}
.briciole{font-size:.88rem;color:var(--ink-3);margin:0 0 10px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.briciole a{color:var(--ink-3)}
.hero{padding:30px 0 6px}
.occhiello{display:inline-flex;align-items:center;gap:8px;font-size:.85rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--brand-ink);
background:var(--brand-soft);padding:5px 12px;border-radius:999px;margin-bottom:14px}
/* scheda risposta (prossimo esame / iscrizioni aperte) */
.risposta{margin:22px 0 8px;border-radius:var(--r-l);background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:var(--hero-ink);
padding:8px;display:grid;grid-template-columns:1fr 1fr;gap:8px;box-shadow:var(--ombra)}
.risposta .slot{padding:18px 20px;border-radius:14px;min-width:0}
.risposta .slot+.slot{background:var(--surface);color:var(--ink)}
.r-et{display:flex;align-items:center;gap:8px;font-size:.82rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;opacity:.92}
.r-data{font-size:clamp(1.9rem,5.4vw,2.7rem);font-weight:800;letter-spacing:-.03em;line-height:1.05;margin:8px 0 6px;font-variant-numeric:tabular-nums}
.r-data small{font-size:.5em;font-weight:700;letter-spacing:-.01em;opacity:.85}
.r-cosa{font-size:1rem;display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px}
.risposta .slot:first-child .r-cosa{color:var(--hero-ink-2)}
.risposta .slot:first-child .eb{background:rgba(255,255,255,.16);color:var(--hero-ink)}
.r-nota{font-size:.86rem;color:var(--ink-3);margin:10px 0 0}
.r-piede{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:space-between;padding:6px 12px 6px}
.r-piede a{color:var(--hero-ink);font-weight:700;display:inline-flex;align-items:center;gap:6px}
.r-piede span{font-size:.88rem;color:var(--hero-ink-2);display:inline-flex;align-items:center;gap:6px}
.azioni{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 6px;align-items:center}
.cifre{display:flex;flex-wrap:wrap;gap:8px 20px;margin:14px 0 0;padding:0;list-style:none;color:var(--ink-2);font-size:.95rem}
.cifre li{display:flex;align-items:center;gap:7px}
.cifre .i{color:var(--brand)}
.cifre strong{color:var(--ink)}
/* conteggi */
.conta{display:inline-flex;align-items:center;gap:5px;font-size:.8rem;font-weight:800;letter-spacing:.01em;padding:3px 10px;border-radius:999px;
background:var(--surface-2);color:var(--ink-2);white-space:nowrap;font-variant-numeric:tabular-nums}
.conta:empty{display:none}
.conta.urg{background:var(--rosso-soft);color:var(--rosso)}
.conta.vicino{background:var(--brand-soft);color:var(--brand-ink)}
.risposta .slot:first-child .conta{background:rgba(255,255,255,.18);color:var(--hero-ink)}
/* avvisi */
.avviso{display:flex;gap:12px;align-items:flex-start;background:var(--warn-soft);color:var(--ink);border:1px solid color-mix(in srgb,var(--warn) 25%,transparent);
padding:12px 16px;border-radius:12px;font-size:.95rem;margin:18px 0}
.avviso .i{color:var(--warn);margin-top:3px}
/* bottoni */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font:inherit;font-weight:750;background:var(--brand);color:var(--on-brand);border:0;
border-radius:12px;padding:12px 20px;min-height:48px;cursor:pointer;text-decoration:none;transition:background .15s,transform .15s}
.btn:hover{background:var(--brand-2)}
.btn:active{transform:scale(.98)}
.btn:disabled{opacity:.6;cursor:wait}
.btn-2{background:transparent;color:var(--brand-ink);box-shadow:inset 0 0 0 1.5px var(--line-2)}
.btn-2:hover{background:var(--brand-soft)}
/* schede */
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-l);padding:22px;box-shadow:var(--ombra)}
.eb{display:inline-flex;align-items:center;font-size:.76rem;font-weight:800;letter-spacing:.04em;padding:3px 9px;border-radius:6px;white-space:nowrap}
.eb-CILS{background:var(--cils-bg);color:var(--cils)}.eb-CELI{background:var(--celi-bg);color:var(--celi)}
.eb-PLIDA{background:var(--plida-bg);color:var(--plida)}.eb-CERTIT{background:var(--certit-bg);color:var(--certit)}
.tag{display:inline-flex;align-items:center;gap:5px;font-size:.8rem;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--surface-2);color:var(--ink-2)}
.tag.citt{background:var(--brand-soft);color:var(--brand-ink)}
/* filtri a chip */
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 16px}
.chips button{font:inherit;font-size:.9rem;font-weight:650;display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line-2);background:var(--surface);
color:var(--ink-2);padding:7px 13px;min-height:40px;border-radius:999px;cursor:pointer;white-space:nowrap;transition:background .15s,border-color .15s}
.chips button:hover{border-color:var(--brand)}
.chips button[aria-pressed="true"]{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.chips .pt{width:9px;height:9px;border-radius:50%;flex:none}
@media (max-width:640px){.chips{flex-wrap:nowrap;overflow-x:auto;margin-right:-16px;padding-right:16px;padding-bottom:6px;scrollbar-width:none;
-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent)}
.chips::-webkit-scrollbar{display:none}.chips button:last-child{margin-right:24px}}
.esito{font-size:.9rem;color:var(--ink-3);margin:-6px 0 12px;font-weight:600}
.esito:empty{display:none}
.mostra{width:100%;margin-top:12px}
/* sessioni */
.sessioni{display:grid;gap:12px}
.sess{display:grid;grid-template-columns:64px minmax(0,1fr);gap:16px;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;
min-width:0;overflow-wrap:anywhere;box-shadow:var(--ombra)}
.sess[hidden],.sess.oltre{display:none}
.tile{display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:10px;background:var(--surface-2);padding:9px 4px 7px;align-self:start;
line-height:1;text-align:center;box-shadow:inset 0 4px 0 var(--brand)}
.sess[data-tipo="generale"] .tile{box-shadow:inset 0 4px 0 var(--line-2)}
.tile .tm{font-size:.76rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:var(--brand-ink)}
.tile .td{font-size:1.7rem;font-weight:800;letter-spacing:-.03em;margin:4px 0 3px;font-variant-numeric:tabular-nums}
.tile .ty{font-size:.75rem;color:var(--ink-3);font-weight:600}
.sess .cosa{min-width:0}
.sess .testa{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
.sess .nome{font-weight:750;font-size:1.06rem;line-height:1.3}
.sess .testa .tag{font-size:.76rem;padding:2px 8px;margin-left:auto}
.sess .quando{display:flex;flex-wrap:wrap;gap:2px 14px;align-items:center;font-size:.94rem;color:var(--ink-2);margin-top:4px}
.sess .quando .sep{color:var(--line-2)}
.sess .quando time{color:var(--ink-3)}
.scad{display:inline-flex;flex-wrap:wrap;gap:2px 6px;align-items:center;min-width:0}
.scad.chiusa .stato{flex-basis:100%}
.scad>.i{color:var(--ink-3)}
.scad strong{color:var(--ink)}
.scad.urgente strong{color:var(--rosso)}
.scad.chiusa{color:var(--ink-3)}
.scad.chiusa strong{color:var(--ink-3);text-decoration:line-through;text-decoration-thickness:1px}
.scad.chiusa .stato{white-space:normal;background:none;padding:0;font-weight:600;font-size:.86rem;color:var(--ink-3)}
.sess .nota{font-size:.86rem;color:var(--ink-3);margin-top:4px}
.sess .fonte{margin-top:4px}
.note-scad{list-style:none;margin:0 0 14px;padding:12px 14px;background:var(--surface-2);border-radius:12px;display:grid;gap:6px;font-size:.9rem;color:var(--ink-2)}
.note-scad li{display:flex;gap:8px;align-items:baseline}
.note-scad .eb{flex:none}
.fonte{font-size:.8rem;color:var(--ink-3);margin-top:8px;display:flex;gap:6px;align-items:flex-start}
.fonte .i{margin-top:2px}
.fonte a{color:var(--ink-3)}
/* griglia città */
.griglia{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.griglia a{display:flex;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:10px 12px;min-height:52px;
text-decoration:none;color:var(--ink);font-weight:700;line-height:1.25;transition:border-color .15s,background .15s}
.griglia a .i{color:var(--brand)}
.griglia a small{display:block;font-weight:500;color:var(--ink-3);font-size:.82rem}
.griglia a:hover{border-color:var(--brand);background:var(--brand-soft)}
/* sedi */
.sedi{list-style:none;padding:0;margin:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}
.sedi li{position:relative;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px 14px 18px;min-width:0;overflow-wrap:anywhere}
.sedi li::before{content:"";position:absolute;left:-1px;top:14px;bottom:14px;width:4px;border-radius:0 4px 4px 0;background:var(--brand)}
.sedi li.s-CILS::before{background:var(--cils)}.sedi li.s-CELI::before{background:var(--celi)}
.sedi li.s-PLIDA::before{background:var(--plida)}.sedi li.s-CERTIT::before{background:var(--certit)}
details .sedi li{background:var(--bg)}
.sedi .nome{font-weight:700;display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;margin-bottom:6px}
.sedi .det{font-size:.92rem;color:var(--ink-2);display:flex;gap:8px;align-items:flex-start;margin-top:3px}
.sedi .det .i{color:var(--ink-3);margin-top:3px}
.sedi .contatti{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.92rem;margin-top:6px}
.sedi .contatti span,.sedi .contatti a{display:inline-flex;gap:6px;align-items:center}
.sedi .contatti .i{color:var(--ink-3)}
/* domande, tabelle */
details{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:0;margin:8px 0}
details summary{cursor:pointer;font-weight:700;padding:14px 16px;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:12px}
details summary::-webkit-details-marker{display:none}
details summary .i{transition:transform .2s;color:var(--ink-3)}
details[open] summary .i{transform:rotate(180deg)}
details>:not(summary){margin:0 16px 14px}
details>p{color:var(--ink-2)}
table.conf{width:100%;border-collapse:collapse;font-size:.95rem;background:var(--surface);border-radius:12px;overflow:hidden}
table.conf th{font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-3);background:var(--surface-2)}
table.conf th,table.conf td{border-bottom:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
.tab-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px}
ul.passi-lista{list-style:none;padding:0;display:grid;gap:10px}
ul.passi-lista li{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
ol.passi{counter-reset:p;list-style:none;padding:0;display:grid;gap:10px}
ol.passi li{counter-increment:p;display:grid;grid-template-columns:36px 1fr;gap:12px;align-items:start;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
ol.passi li::before{content:counter(p);display:grid;place-items:center;width:32px;height:32px;border-radius:50%;background:var(--brand);color:var(--on-brand);font-weight:800}
/* modulo */
.modulo-testa{display:flex;gap:12px;align-items:flex-start;margin-bottom:6px}
.libro{margin-top:28px}
/* riquadro del libro in prima pagina (15/11/2026): in alto a destra su schermo largo, sotto il titolo sul telefono */
.testa-home{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;align-items:start}
@media (max-width:860px){.testa-home{grid-template-columns:1fr;gap:16px}}
.libro-top{position:relative;background:var(--libro-bg);color:var(--libro-ink);border:2px solid var(--libro-bordo);border-radius:var(--r-l);
padding:18px 18px 16px;box-shadow:0 6px 22px rgba(138,75,0,.18)}
.libro-top .etichetta{display:inline-block;font-size:.75rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;background:var(--libro-bordo);
color:var(--libro-etichetta);padding:3px 10px;border-radius:999px;margin-bottom:10px}
.libro-top .riga{display:flex;gap:14px;align-items:flex-start}
.libro-top .cop{flex:none;line-height:0}.libro-top img{width:110px;height:auto;border-radius:4px;box-shadow:0 3px 10px rgba(0,0,0,.25)}
@media (max-width:860px){.libro-top img{width:92px}}
.libro-mini{display:flex;gap:12px;align-items:center;margin-top:14px;padding:12px;border:2px solid var(--libro-bordo);border-radius:var(--r);background:var(--libro-bg);color:var(--libro-ink)}
.libro-mini .cop{flex:none;line-height:0}.libro-mini img{width:64px;height:auto;border-radius:3px;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.libro-mini strong{display:block;color:var(--libro-ink)}.libro-mini small{display:block;color:var(--libro-ink-2);margin:2px 0 8px}
.libro-mini .btn{padding:8px 12px;font-size:.9rem;white-space:nowrap}
.libro-top .finto{width:72px;height:100px;flex:none;border-radius:4px;background:linear-gradient(135deg,var(--brand),var(--brand-2));color:var(--on-brand);
display:flex;align-items:center;justify-content:center;font-weight:800;font-size:1.3rem;box-shadow:0 3px 10px rgba(0,0,0,.25)}
.libro-top h2{font-size:1.15rem;line-height:1.25;margin:0 0 6px;color:var(--libro-ink)}
.libro-top p{margin:0;font-size:.92rem;color:var(--libro-ink-2)}
.libro-top .btn{display:flex;justify-content:center;margin-top:14px;width:100%}
.modulo-testa .bolla{display:grid;place-items:center;width:44px;height:44px;border-radius:12px;background:var(--brand-soft);color:var(--brand);flex:none}
.modulo-testa .bolla .i{width:22px;height:22px}
.modulo-testa h2{margin:0;font-size:1.25rem}
.form{display:grid;gap:14px;margin-top:14px}
.form label{display:grid;gap:6px;font-weight:650;font-size:.95rem}
.form textarea{font:inherit;font-size:1rem;padding:11px 12px;min-height:120px;border:1.5px solid var(--line-2);border-radius:10px;background:var(--bg);color:var(--ink);width:100%;min-width:0;resize:vertical}
.form input,.form select{font:inherit;font-size:1rem;padding:11px 12px;min-height:48px;border:1.5px solid var(--line-2);border-radius:10px;background:var(--bg);color:var(--ink);width:100%;min-width:0}
.form input:focus,.form select:focus{border-color:var(--brand)}
.form .check{display:flex;gap:10px;align-items:flex-start;font-weight:400;font-size:.9rem;color:var(--ink-2)}
.form .check input{width:20px;height:20px;min-height:0;padding:0;margin-top:2px;flex:none;accent-color:var(--brand)}
.form .btn{width:100%}
.hp{position:absolute;left:-9999px}
.ok{display:flex;gap:10px;background:var(--brand-soft);border:1px solid var(--brand);padding:14px;border-radius:12px;margin-top:12px}
.ok .i{color:var(--brand);margin-top:3px}
.errore{color:var(--rosso);font-weight:650}
/* impaginazione */
.due{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:32px;align-items:start}.due:not(:has(>:nth-child(2))){display:block}
.due>*{min-width:0}
.due>aside>section+section{margin-top:8px}
.due>section>h2:first-child,.due>aside>.card:first-child{margin-top:28px}
@media (min-width:861px){.due>aside{position:sticky;top:16px;align-self:start}}
@media (max-width:860px){.due{grid-template-columns:1fr;gap:8px}.risposta{grid-template-columns:1fr}}
@media (max-width:640px){body{font-size:16.5px}.lead{font-size:1.02rem}.r-piede span{display:none}.sess{grid-template-columns:1fr;gap:8px;padding:14px}.tile{flex-direction:row;align-items:baseline;justify-self:start;gap:7px;padding:6px 12px;border-radius:8px;box-shadow:none;background:var(--brand-soft)}.sess[data-tipo="generale"] .tile{box-shadow:none;background:var(--surface-2)}.tile .td{font-size:1.3rem;margin:0}
.sess .testa .tag{margin-left:0}.azioni .btn{flex:1 1 100%;justify-content:center}.sedi{grid-template-columns:minmax(0,1fr)}
.card{padding:18px}.risposta .slot{padding:16px}.hero{padding-top:22px}}
.piu-usate{margin:22px 0 4px;padding:18px 20px;background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--brand);border-radius:var(--r-l)}
.piu-usate h2{margin:0 0 10px;font-size:1.15rem}
.piu-lista{list-style:none;margin:0 0 12px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:6px 24px}
.piu-lista a{font-weight:650}
.piu-citta-t{margin:0 0 8px;font-size:.92rem;font-weight:750;color:var(--ink-2)}
.piu-usate .small{margin:10px 0 0}
details.piu-altre{background:none;border:0;border-radius:0;margin:0}
details.piu-altre>:not(summary){margin:0 0 12px}
details.piu-altre>summary{padding:8px 0;color:var(--brand-ink)}
@media (min-width:861px){details.piu-altre>summary{display:none}}
.altre{display:flex;flex-wrap:wrap;gap:6px}
.altre a{font-size:.9rem;padding:5px 11px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--ink-2);background:var(--surface)}
.altre a:hover{border-color:var(--brand);color:var(--brand-ink)}
.regioni{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:16px 28px;margin:6px 0 14px}
.regioni>div{min-width:0}
.regioni h4{margin:0 0 6px;font-size:.92rem;font-weight:750;color:var(--ink-2)}
/* piede */
footer.piede{margin-top:64px;background:#13201E;color:#C4D2CD;padding:36px 0 44px;font-size:.9rem}
footer.piede::before{content:"";display:block;height:4px;margin-top:-36px;margin-bottom:32px;background:linear-gradient(90deg,#0B6B4F 0 33.3%,#F4F1EA 33.3% 66.6%,#C8402A 66.6%)}
footer.piede a{color:#E8F0ED}
footer.piede .logo{color:#FFFFFF}
footer.piede .piede-altri{margin-top:26px;padding-top:18px;border-top:1px solid rgba(255,255,255,.16)}
footer.piede .piede-altri h2{font-size:1rem;line-height:1.3;color:#FFFFFF;margin:0 0 8px;font-family:inherit}
footer.piede .piede-altri ul{list-style:none;padding:0;margin:0}
footer.piede .piede-altri li{margin:0 0 6px;max-width:70ch}
footer.piede .piede-altri a{font-weight:700}
footer.piede .logo b{color:#6AD6AB}
footer.piede .marchio{--brand:#4CC596;--on-brand:#052118}
.piede-griglia{display:grid;grid-template-columns:1.2fr 1fr;gap:28px;align-items:start}
.piede-link{display:flex;flex-wrap:wrap;gap:8px 18px;list-style:none;padding:0;margin:14px 0 0}
.piede-link a{text-decoration:none;font-weight:600}
.piede-link a:hover{text-decoration:underline}
.piede p{margin:0 0 12px;max-width:70ch}
/* scheda per ente nella pagina città */
.perente{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.pe{background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--brand);border-radius:var(--r);padding:14px 16px;box-shadow:var(--ombra);
min-width:0;overflow-wrap:anywhere;display:grid;gap:12px;align-content:start}
.pe-CILS{border-top-color:var(--cils)}.pe-CELI{border-top-color:var(--celi)}.pe-PLIDA{border-top-color:var(--plida)}.pe-CERTIT{border-top-color:var(--certit)}
.pe-testa{display:flex;justify-content:space-between;align-items:center;gap:6px 10px;flex-wrap:wrap;font-size:.9rem}
.pe-testa a{font-weight:700;display:inline-flex;align-items:center;gap:5px}
.pe-et{font-size:.74rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3);display:flex;gap:6px;align-items:center;margin-bottom:2px}
.pe-data{font-size:1.12rem;font-weight:800;letter-spacing:-.01em;font-variant-numeric:tabular-nums;display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
.pe-cosa{font-size:.88rem;color:var(--ink-3);margin:2px 0 0}
/* fatti per ente (costo, durata, risultati...) */
.fatti{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}
.fatto{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;min-width:0;overflow-wrap:anywhere;box-shadow:var(--ombra);display:flex;flex-direction:column}
.f-et{display:flex;gap:8px;align-items:center;font-weight:750;flex-wrap:wrap}
.f-et .i{color:var(--brand)}
.f-breve{font-size:1.45rem;font-weight:800;letter-spacing:-.02em;line-height:1.2;margin:8px 0 0}
.fatto p{margin:8px 0 0;color:var(--ink-2);font-size:.95rem}
.fatto .fonte{margin-top:auto;padding-top:10px}
.fatto .btn{margin-top:12px;min-height:44px;padding:9px 14px;font-size:.95rem;align-self:flex-start}
.griglia.link3{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
/* prove d'esempio */
.es-vai{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:18px 0 4px}
.es-vai a{display:grid;gap:4px;background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--brand);border-radius:var(--r);padding:12px 14px;
text-decoration:none;color:var(--ink);font-weight:750;box-shadow:var(--ombra);transition:border-color .15s,background .15s}
.es-vai a:hover{background:var(--brand-soft)}
.es-vai small{font-weight:500;color:var(--ink-3);font-size:.86rem}
.es-vai .ri{display:flex;align-items:center;justify-content:space-between;gap:8px}
.es-vai .ri .i{color:var(--ink-3)}
.es-CILS{border-top-color:var(--cils)!important}.es-CELI{border-top-color:var(--celi)!important}.es-PLIDA{border-top-color:var(--plida)!important}.es-CERTIT{border-top-color:var(--certit)!important}
.es-card{background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--brand);border-radius:var(--r-l);padding:20px 22px;box-shadow:var(--ombra);min-width:0;overflow-wrap:anywhere}
.es-card h3:first-child{margin-top:0}.es-card+.es-card{margin-top:14px}
.es-testa{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center;justify-content:space-between;padding-bottom:16px;margin-bottom:4px;border-bottom:1px solid var(--line)}
.es-testa p{margin:0;color:var(--ink-2);font-size:.95rem;max-width:56ch}
.es-testa .btn{min-height:44px;padding:9px 16px;font-size:.95rem}
.es-prove{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:12px 0 0;padding:0;list-style:none}
.es-prove li{background:var(--surface-2);border-radius:10px;padding:9px 12px;min-width:0}
.es-prove b{display:block;font-size:.78rem;letter-spacing:.05em;text-transform:uppercase;color:var(--ink-3)}
.es-prove span{font-weight:700;font-size:.95rem;font-variant-numeric:tabular-nums}
.es-card>p{color:var(--ink-2);margin:10px 0 0}
.file-lista{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:8px}
.file-lista li{display:grid;grid-template-columns:40px minmax(0,1fr) auto;gap:4px 12px;align-items:center;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.file-lista .fi{display:grid;place-items:center;width:40px;height:40px;border-radius:10px;background:var(--brand-soft);color:var(--brand)}
.file-lista .fi .i{width:20px;height:20px}
.file-lista a,.file-lista .nome{font-weight:750;display:inline-flex;align-items:center;gap:6px}
.file-lista .cosa{display:block;font-size:.88rem;color:var(--ink-3);line-height:1.4;margin-top:1px}
.file-lista .meta{display:flex;flex-direction:column;align-items:flex-end;gap:2px;font-size:.82rem;color:var(--ink-3);text-align:right;white-space:nowrap}
.file-lista .meta strong{font-size:.78rem;font-weight:800;letter-spacing:.04em;color:var(--ink-2);background:var(--surface-2);padding:1px 7px;border-radius:5px}
.es-tab table{min-width:680px}
.liv-tab table{min-width:760px}.liv-tab .cosa{display:block;font-size:.88rem;color:var(--ink-3);line-height:1.4;margin-top:2px}
.liv-tab td a{font-weight:750;overflow-wrap:anywhere}
@media (min-width:641px){.liv-tab td:nth-child(4){white-space:nowrap}}
@media (max-width:640px){.tab-wrap.liv-tab tr{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3px 10px;align-items:center}
.tab-wrap.liv-tab table.conf td{padding:0}.tab-wrap.liv-tab td[data-l]::before{display:none}
.tab-wrap.liv-tab td:nth-child(2){font-weight:650;font-size:.9rem;color:var(--ink-2)}
.tab-wrap.liv-tab td:nth-child(5){order:3;grid-column:1/-1;padding-top:4px}
.tab-wrap.liv-tab td:nth-child(3){order:4;grid-column:1/-1;font-size:.86rem;color:var(--ink-3)}
.tab-wrap.liv-tab td:nth-child(4){order:5;grid-column:1/-1;font-size:.86rem;color:var(--ink-3)}}
.rc-tab table{min-width:640px}
.rc-tab caption{caption-side:top;text-align:left;padding:10px 12px;background:var(--surface)}
@media (max-width:640px){.rc-tab table{min-width:0}.rc-tab thead,.rc-tab .rc-vuota{display:none}
.rc-tab tr{display:grid;grid-template-columns:1fr auto;gap:2px 12px;padding:12px;border-bottom:1px solid var(--line)}
.rc-tab td{display:contents}.rc-tab td:first-child{display:block;grid-column:1/-1;margin-bottom:4px;padding:0;border:0}
.rc-tab td[data-l]::before{content:attr(data-l);color:var(--ink-3);font-size:.88rem}
.rc-tab tbody tr:last-child{border-bottom:0}}
@media (max-width:640px){.es-vai{grid-template-columns:1fr 1fr;gap:8px}.es-vai a{padding:10px 12px;font-size:.95rem}.es-vai small{font-size:.8rem}.es-card{padding:16px}.es-testa .btn{flex:1 1 100%}.file-lista li{grid-template-columns:36px minmax(0,1fr)}.file-lista .fi{width:36px;height:36px}
.file-lista .meta{grid-column:2;flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 10px;text-align:left;white-space:normal}}
table.conf td.si{color:var(--brand-ink);font-weight:650}
/* tabelle delle pagine risultati: su mobile ogni riga diventa una scheda con le etichette */
.ris-tab table{min-width:680px}
.ris-tab td .eb{margin-right:6px}
.ris-tab .ris-guida{white-space:nowrap}
@media (max-width:640px){.ris-tab table,.ris-tab tbody{display:block;min-width:0}.ris-tab thead{display:none}
.ris-tab tr{display:block;padding:12px 14px;border-bottom:1px solid var(--line)}
.ris-tab table.conf td{display:block;border:0;padding:3px 0}
.ris-tab table.conf td:first-child{padding-bottom:6px}
.ris-tab td[data-l]::before{content:attr(data-l);display:block;color:var(--ink-3);font-size:.8rem;font-weight:650;text-transform:uppercase;letter-spacing:.04em}
.ris-tab tbody tr:last-child{border-bottom:0}}
.ris-sez{margin-top:8px}
.ris-sez>p{max-width:72ch}
.ris-nota{color:var(--ink-2);font-size:.95rem;max-width:72ch}
table.conf td.no{color:var(--ink-3)}
ol.passi li>div p{margin:4px 0 0;color:var(--ink-2);font-size:.95rem}
ol.passi li .fonte{margin-top:6px}
/* riquadro "Preparati alla prova orale" (link gratuito alle prove ufficiali) */
/* calcolatore dei redditi e pagine prefettura (31/10/2026) */
.calc{max-width:560px;margin-top:0}
.calc-esito{display:grid;gap:10px;margin-top:16px;max-width:720px}
.calc-esito>div{border:1.5px solid var(--line-2);border-left-width:6px;border-radius:var(--r);padding:12px 14px;background:var(--surface)}
.calc-esito>div.si{border-left-color:var(--brand)}.calc-esito>div.no{border-left-color:var(--rosso)}
.c-tit{font-weight:700}.c-soglia{color:var(--ink-2);font-size:.95rem}.c-esito{font-weight:700}
.calc-esito>div.si .c-esito{color:var(--brand-ink)}.calc-esito>div.no .c-esito{color:var(--rosso)}
.uff{display:grid;gap:8px;margin:0;padding:0;list-style:none}
.uff li{display:flex;gap:10px;align-items:flex-start;overflow-wrap:anywhere}
.uff li .i{color:var(--brand);margin-top:.25em}
.uff b{font-weight:650}
.citaz{border-left:3px solid var(--line-2);padding:2px 0 2px 12px;margin:8px 0;color:var(--ink-2);font-style:italic;overflow-wrap:anywhere}
.locali{display:grid;gap:12px}
main a[href^="mailto:"]{overflow-wrap:anywhere;word-break:break-word}
@media (max-width:640px){.pref-tab tr{display:block;padding:12px}.pref-tab table.conf td,.pref-tab table.conf td:first-child{display:block;border:0;padding:2px 0;margin:0}
.pref-tab td[data-l]::before{display:block;font-size:.8rem;margin-top:6px}}
.pref-tab td{overflow-wrap:anywhere}
.pref-tab td a{white-space:normal}
.prep{display:grid;grid-template-columns:44px minmax(0,1fr);gap:14px 16px;align-items:start;margin:44px 0 8px;border-left:4px solid var(--brand)}
.prep .bolla{display:grid;place-items:center;width:44px;height:44px;border-radius:12px;background:var(--brand-soft);color:var(--brand)}
.prep .bolla .i{width:22px;height:22px}
.prep h2{margin:0 0 6px;font-size:1.25rem}
.prep p{margin:0;color:var(--ink-2);max-width:68ch}
.prep .azioni{margin:16px 0 0}
.prep .aff-nota{margin:12px 0 0;font-size:.84rem;color:var(--ink-3)}
.prep .prep-libri+.aff-nota{margin-top:4px}
.prep .prep-libri{display:flex;align-items:center;gap:8px;margin:14px 0 0;font-size:.95rem}
.prep .prep-libri .i{flex:none;color:var(--ink-3)}
@media (max-width:640px){.prep{grid-template-columns:1fr;gap:10px}.prep .bolla{width:40px;height:40px}}
.piede .dati{display:inline-flex;align-items:center;gap:8px;background:rgba(255,255,255,.07);padding:6px 12px;border-radius:999px;font-weight:600;color:#E8F0ED}
@media (max-width:760px){.piede-griglia{grid-template-columns:1fr}}
/* cronometro della simulazione e contaparole (11/11/2026) */
.crono,.contaparole{max-width:760px}
.crono .chips{margin:0 0 6px}
.crono-fase{font-weight:750;font-size:1.05rem;margin:12px 0 2px}
.crono-tempo{font-size:clamp(2.8rem,12vw,4rem);font-weight:800;line-height:1.05;font-variant-numeric:tabular-nums;letter-spacing:-.02em;color:var(--brand-ink)}
.crono-nota{color:var(--ink-2);margin:6px 0 0;max-width:62ch}
.crono .azioni{margin-top:16px}
.crono-stato{margin:10px 0 0;font-weight:650;color:var(--rosso)}
.crono-stato:empty{display:none}
.crono-fasi{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:6px;counter-reset:f}
.crono-fasi li{display:flex;justify-content:space-between;gap:12px;border:1px solid var(--line);border-radius:10px;padding:8px 12px;background:var(--surface);overflow-wrap:anywhere}
.crono-fasi li.ora{border-color:var(--brand);box-shadow:inset 4px 0 0 var(--brand);font-weight:650}
.crono-fasi li.fatta{color:var(--ink-3)}
.crono-fasi li.fatta span:first-child{text-decoration:line-through;text-decoration-thickness:1px}
.crono-fasi li span:last-child{font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--ink-2)}
.contaparole label{display:grid;gap:6px;font-weight:650;margin:0 0 12px}
.contaparole textarea{font:inherit;font-size:1rem;line-height:1.5;padding:12px;min-height:200px;border:1.5px solid var(--line-2);border-radius:10px;background:var(--bg);color:var(--ink);width:100%;min-width:0;resize:vertical}
.contaparole textarea:focus{border-color:var(--brand)}
.cp-riga{margin:0;display:flex;align-items:baseline;gap:8px}
.cp-numero{font-size:2.2rem;font-weight:800;font-variant-numeric:tabular-nums;color:var(--ink)}
.conta-esito{font-weight:650;margin:4px 0 8px}
.conta-esito.si{color:var(--brand-ink)}.conta-esito.no{color:var(--rosso)}
.es-guide{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin:14px 0 0}
"""
CSS += LG.CSS_FONT + LG.CSS_MENU  # font per cirillico e ă/ș/ț (solo se la pagina li contiene) e menu delle lingue (31/10/2026)

JS = """
(function(){
  var pa=document.querySelector('details.piu-altre');
  if(pa&&window.matchMedia&&window.matchMedia('(max-width:860px)').matches)pa.open=false;
  var oggi=new Date();oggi.setHours(0,0,0,0);
  function giorni(iso){var p=iso.split('-');var x=new Date(+p[0],+p[1]-1,+p[2]);return Math.round((x-oggi)/86400000);}
  function conta(el,g,modo){
    el.classList.remove('urg','vicino');
    if(modo==='esame'){el.textContent=g===0?'oggi':g===1?'domani':'tra '+g+' giorni';if(g<=15)el.classList.add('vicino');return;}
    el.textContent=g===0?'scade oggi':'mancano '+g+(g===1?' giorno':' giorni');if(g<=15)el.classList.add('urg');
  }
  document.querySelectorAll('.sess').forEach(function(el){
    if(giorni(el.dataset.data)<0){el.remove();return;}
    var sc=el.querySelector('.scad[data-scadenza]');
    if(!sc)return;
    var g=giorni(sc.dataset.scadenza);var t=sc.querySelector('.stato');
    sc.classList.remove('urgente','chiusa');t.classList.remove('urg','vicino');
    if(g<0){sc.classList.add('chiusa');t.textContent='termine nazionale passato: chiedi alla sede se accetta ancora iscrizioni';}
    else if(g===0){sc.classList.add('urgente');conta(t,g,'scad');}
    else if(g<=15){sc.classList.add('urgente');conta(t,g,'scad');}
    else{t.textContent='';}
  });
  document.querySelectorAll('[data-slot]').forEach(function(slot){
    var vista=false;
    slot.querySelectorAll('[data-fino]').forEach(function(o){var ok=!vista&&giorni(o.dataset.fino)>=0;o.hidden=!ok;if(ok)vista=true;});
    var r=slot.querySelector('[data-riserva]');if(r)r.hidden=vista;
  });
  /* /iscrizione/ (26/11/2026): via le righe degli esami passati; termine passato tra una pubblicazione e l'altra */
  document.querySelectorAll('[data-via]').forEach(function(el){if(giorni(el.dataset.via)<0){var tb=el.parentNode;el.remove();if(tb.tagName==='TBODY'&&!tb.children.length){var w=tb.closest('.tab-wrap');if(w)w.remove();}}});
  document.querySelectorAll('[data-chiude]').forEach(function(el){if(giorni(el.dataset.chiude)<0){var c=el.querySelector('.conta');var pr=el.querySelector('[data-prima]');if(pr)pr.remove();if(c){c.classList.remove('vicino');c.classList.add('urg');c.textContent='termine passato: chiedi alla sede';}}});
  document.querySelectorAll('[data-termine]').forEach(function(el){if(giorni(el.dataset.termine)<0)el.textContent=el.dataset.dopo;});
  document.querySelectorAll('[data-conta]').forEach(function(el){var g=giorni(el.dataset.conta);if(g>=0)conta(el,g,el.dataset.modo);});
  /* elenco corto: le prossime 6 date, poi "Mostra tutte" */
  var LIMITE=6;
  document.querySelectorAll('[data-elenco]').forEach(function(box){
    var lista=box.querySelector('.sessioni'),piu=box.querySelector('.mostra'),esito=box.querySelector('.esito');
    var bott=box.querySelectorAll('.chips button'),aperto=false;
    function aggiorna(etichetta){
      var vis=[].filter.call(lista.querySelectorAll('.sess'),function(el){return !el.hidden;});
      vis.forEach(function(el,i){el.classList.toggle('oltre',!aperto&&i>=LIMITE);});
      if(piu){piu.hidden=aperto||vis.length<=LIMITE;piu.textContent='Mostra tutte le '+vis.length+' date';}
      if(esito&&etichetta!==undefined)esito.textContent=vis.length+(vis.length===1?' sessione':' sessioni')+etichetta;
    }
    if(piu)piu.addEventListener('click',function(){aperto=true;aggiorna();});
    bott.forEach(function(b){b.addEventListener('click',function(){
      bott.forEach(function(x){x.setAttribute('aria-pressed','false');});b.setAttribute('aria-pressed','true');
      var f=b.dataset.filtro;
      lista.querySelectorAll('.sess').forEach(function(el){
        el.hidden=!(f==='tutti'||(f==='citt'&&el.dataset.tipo==='cittadinanza')||el.dataset.ente===f);
      });
      aggiorna(f==='tutti'?'':f==='citt'?' per la cittadinanza':' '+f);
    });});
    aggiorna();
  });
  /* link a una regione (#lombardia): apre il riquadro */
  try{var h=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));if(h&&h.tagName==='DETAILS')h.open=true;}catch(e){}
  var src=document.querySelectorAll('input[name=source]');
  var v='';try{var q=new URLSearchParams(location.search);v=q.get('ref')||q.get('utm_source')||document.referrer||'diretto';}catch(e){v='diretto';}
  src.forEach(function(i){i.value=String(v).slice(0,200);});
  document.querySelectorAll('form.avvisami,form.segnala').forEach(function(form){
    form.addEventListener('submit',function(ev){
      ev.preventDefault();
      var err=form.querySelector('[data-errore]');err.hidden=true;
      if(!form.checkValidity()){form.reportValidity();return;}
      var b=form.querySelector('button');b.disabled=true;
      fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},
        body:new URLSearchParams(new FormData(form)).toString()})
      .then(function(r){if(!r.ok)throw new Error(r.status);
        form.hidden=true;form.parentNode.querySelector('[data-ok]').hidden=false;})
      .catch(function(){err.hidden=false;b.disabled=false;});
    });
  });
})();
""" + LG.JS_MENU + "\n"


def il(iso):
    """Articolo davanti alla data: "il 24 ottobre", "l'8 maggio", "l'11 novembre"."""
    return "l'" if d(iso).day in (8, 11) else "il "


def del_(iso):
    """Preposizione articolata davanti alla data: "del 3 dicembre", "dell'8 aprile", "dell'11 novembre"."""
    return "dell'" if d(iso).day in (8, 11) else "del "


def testo_conta(iso, modo):
    g = (d(iso) - OGGI).days
    if modo == "esame":
        return "oggi" if g == 0 else "domani" if g == 1 else f"tra {g} giorni"
    return "scade oggi" if g == 0 else f"mancano {g} {'giorno' if g == 1 else 'giorni'}"


def classe_conta(iso, modo):
    g = (d(iso) - OGGI).days
    return "" if g > 15 else ("vicino" if modo == "esame" else "urg")


def eb(sigla):
    return f'<span class="eb eb-{sigla.replace(".", "")}">{escape(sigla)}</span>'


# Titoli e description (30/10/2026, per alzare il CTR): al massimo 65 e 155 caratteri, controllati in pagina().
# Le varianti si provano in ordine: vince la prima che ci sta; " | EsameB1" si aggiunge solo se c'è posto.
MARCHIO_TITOLO = " | EsameB1"
MAX_TITOLO, MAX_DESC = 65, 155

# 29/12/2026 (pacchetto finale, audit punto 1): chi cura il sito. Oggi nessun nome: la riga sotto ogni H1 dice «A cura di EsameB1».
# Per firmare con il nome del curatore basta scriverlo qui (es. "Nome Cognome"): cambia la riga sotto l'H1 di tutte le pagine, la pagina
# /come-lavoriamo/ e il JSON-LD (author di tipo Person). Nient'altro da toccare.
CURATORE = None
PUBLISHER = {"@type": "Organization", "name": "EsameB1", "url": "https://esameb1.eu/"}
FAQ_REGISTRO = {}  # 29/12/2026: pagina ("esempi/cils/") -> domande frequenti che prima andavano nel FAQPage; servono ai controlli dei moduli


def faq_di(p):
    """Domande frequenti visibili di una pagina (29/12/2026: il JSON-LD FAQPage è tolto, i controlli «domanda visibile» restano)."""
    return FAQ_REGISTRO.get(p[:-10] if p.endswith("index.html") else p, [])


def jsonld_ripulito(chiave, jsonld):
    """29/12/2026 (pacchetto finale, audit punto 7): toglie dal JSON-LD i nodi FAQPage (le domande restano visibili in pagina e vanno in
    FAQ_REGISTRO per i controlli) ed EducationEvent (con il loro Offer). Restituisce i nodi rimasti, senza @context."""
    if not jsonld:
        return []
    nodi = jsonld["@graph"] if "@graph" in jsonld else [{k: v for k, v in jsonld.items() if k != "@context"}]
    tenuti = []
    for n in nodi:
        if n.get("@type") == "FAQPage":
            FAQ_REGISTRO.setdefault(chiave, []).extend(n["mainEntity"])
        elif n.get("@type") != "EducationEvent":
            tenuti.append(n)
    return tenuti


def jsonld_pagina(chiave, titolo, lingua, nodi, nodo_cit=None):
    """Un solo <script> JSON-LD per pagina: nodo WebPage (quello del formato citabile, se c'è) con publisher Organization EsameB1,
    WebSite nella home, più gli altri nodi rimasti (29/12/2026)."""
    web = dict(nodo_cit) if nodo_cit else {"@type": "WebPage", "url": URL_SITO + "/" + chiave, "name": titolo, "inLanguage": lingua}
    web.pop("@context", None)
    web["isPartOf"] = {"@type": "WebSite", "name": NOME, "url": URL_SITO + "/"}
    web["publisher"] = PUBLISHER
    if CURATORE:
        web["author"] = {"@type": "Person", "name": CURATORE}
    grafo = [web] + nodi
    if chiave in ("", "en/"):
        grafo.insert(0, {"@type": "WebSite", "name": NOME, "url": URL_SITO + "/", "inLanguage": lingua, "publisher": PUBLISHER})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False) + "</script>"


_RE_H1_FINE = re.compile(r"</h1>")
_RE_FONTE_DIV = re.compile(r'(<div class="fonte">(?:<svg\b.*?</svg>)?<span>)(.*?)(</span></div>)', re.S)
_RE_DATA_CONTROLLO = re.compile(r"(\s*[·,;:]\s*|\s+)((?:ri)?(?:controllat|lett|verificat)[oaie] (?:il |l[’']\s?)(\d{1,2}º? [a-z]+ \d{4})"
                                r"|(?:checked|read) on (\d{1,2} [A-Z][a-z]+ \d{4}))", re.I)


_RE_APRE_ESENTE = re.compile(r'<(article|div|section|li|p|details|tr)\b[^>]*(?:class="sess"|\bdata-(?:via|fino)=)[^>]*>')


def _blocchi_esenti(h):
    """[(inizio, fine)] dei blocchi che il JS può nascondere (schede delle sessioni, data-via, data-fino), con il tag chiuso al suo
    livello (i tag uguali annidati contano)."""
    res, pos = [], 0
    while True:
        m = _RE_APRE_ESENTE.search(h, pos)
        if not m:
            return res
        tag, liv, i = m.group(1), 1, m.end()
        r = re.compile(rf"<{tag}\b[^>]*>|</{tag}>")
        while liv:
            x = r.search(h, i)
            if not x:
                return res
            liv += -1 if x.group(0).startswith("</") else 1
            i = x.end()
        res.append((m.start(), i))
        pos = i


def fonti_una_volta(corpo):
    """29/12/2026 (pacchetto finale, audit punto 3): la stessa fonte con la stessa data di controllo era scritta sotto ogni blocco della
    pagina («Fonte: calendario ufficiale CILS · controllato il 13 dicembre 2026» anche sei volte). Ora il link resta accanto a ogni cifra,
    la data del controllo si scrive la prima volta che la fonte compare nella pagina: nelle righe «Fonte» successive con gli stessi link e
    la stessa data, la data è tolta. Una fonte con un'altra data, o un link nuovo nella riga, tiene la sua data."""
    visti = set()

    def una(m):
        testa, dentro, coda = m.groups()
        link = set(re.findall(r'href="([^"]+)"', dentro))
        date = [x.group(3) or x.group(4) for x in _RE_DATA_CONTROLLO.finditer(dentro)]
        if not link or not date:
            return m.group(0)
        coppie = {(u, d) for u in link for d in date}
        if coppie <= visti:
            dentro = _RE_DATA_CONTROLLO.sub("", dentro).rstrip(" ·,;:")
            return testa + dentro + coda
        visti.update(coppie)
        return m.group(0)
    # le schede delle sessioni (<article class="sess">) tengono sempre la loro data: il JS nasconde quelle passate, e la data non deve
    # restare solo in una scheda nascosta. Non tolgono la data alle righe «Fonte» che vengono dopo.
    # Lo stesso per i blocchi con data-via / data-fino (il JS li nasconde dopo quella data).
    out, pos = [], 0
    for a, b in _blocchi_esenti(corpo):
        out += [_RE_FONTE_DIV.sub(una, corpo[pos:a]), corpo[a:b]]
        pos = b
    corpo = "".join(out) + _RE_FONTE_DIV.sub(una, corpo[pos:])

    # l'occhiello sopra il titolo («Fonti ufficiali degli enti · lette il 15 novembre 2026»): la data esce se è già scritta nella pagina
    def occhiello(m):
        x = _RE_DATA_CONTROLLO.search(m.group(2))
        d = x and (x.group(3) or x.group(4))
        if d and corpo.count(d) > 1:
            return m.group(1) + _RE_DATA_CONTROLLO.sub("", m.group(2)) + m.group(3)
        return m.group(0)
    return re.sub(r'(<span class="occhiello">(?:<svg\b.*?</svg>)?)(.*?)(</span>)', occhiello, corpo, flags=re.S)


def riga_prova_online(rel):
    """29/12/2026 (audit punto 8): link alla prova B1 online (scritta da noi, con correzione) nel primo riquadro delle pagine B1 di /esempi/
    e delle pagine /ente/. Il numero di domande viene da genera_prova.py."""
    n = PV.domande_html()[4]  # (parte1, parte2, parte3, primo spazio, totale): il totale
    return (f'<p class="prova-link">{ic("orologio")}<span><strong>Vuoi esercitarti subito?</strong> <a href="{rel}prova-b1-online/">Prova B1 online gratis: '
            f'{n} domande con correzione e spiegazione</a>. L\'abbiamo scritta noi sul modello dell\'esame: non è una prova ufficiale.</span></p>')


def con_prova_online(chiave, corpo, rel):
    """Mette riga_prova_online() in fondo al blocco del titolo (prima sezione) delle pagine di LIBRO_DIRETTO e di /ente/."""
    if not (chiave in LIBRO_DIRETTO or chiave.startswith("ente/")) or "prova-b1-online/" in corpo[:fine_blocco_titolo(corpo)]:
        return corpo
    i = fine_blocco_titolo(corpo)
    j = corpo.rfind("</section>", 0, i)
    return corpo[:j] + riga_prova_online(rel) + "\n" + corpo[j:]


def con_curatore(corpo, rel, lingua="it", chiave=""):
    """Riga «A cura di EsameB1 · Come lavoriamo» subito sotto il primo H1 (29/12/2026, audit punto 1). Su /chi-siamo/ e /come-lavoriamo/
    il nome della pagina stessa resta senza link (nessun link a sé)."""
    chi = f"{escape(CURATORE)} ({NOME})" if CURATORE else NOME
    a_chi = chi if chiave == "chi-siamo/" else f'<a href="{rel}chi-siamo/">{chi}</a>'
    a_come = "Come lavoriamo" if chiave == "come-lavoriamo/" else f'<a href="{rel}come-lavoriamo/">Come lavoriamo</a>'
    riga = (f'<p class="a-cura">A cura di {a_chi} · {a_come}</p>' if lingua == "it" else
            f'<p class="a-cura">By <a href="{rel}chi-siamo/" lang="it">{chi}</a> · <a href="{rel}come-lavoriamo/" lang="it">How we work (in Italian)</a></p>')
    return _RE_H1_FINE.sub("</h1>\n" + riga, corpo, count=1)


def titolo_pagina(*varianti):
    for v in varianti:
        if v and len(v + MARCHIO_TITOLO) <= MAX_TITOLO:
            return v + MARCHIO_TITOLO
        if v and len(v) <= MAX_TITOLO:
            return v
    raise SystemExit(f"nessun titolo entro {MAX_TITOLO} caratteri: {varianti}")


def descrizione_pagina(*varianti):
    for v in varianti:
        if v and len(v) <= MAX_DESC:
            return v
    raise SystemExit(f"nessuna description entro {MAX_DESC} caratteri: {varianti}")


def giorno_mese(iso):
    x = d(iso)
    return f"{x.day} {MESI[x.month - 1]}"


def prossima_di(prossime, sigle=None):
    """La prossima sessione (la lista è già in ordine di data), solo degli enti in sigle se indicati. None se non ce ne sono."""
    return next((s for s in prossime if sigle is None or s["ente"] in sigle), None)


_MESI_RE = "gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre"
_ELISIONE = {"il": "l'", "del": "dell'", "al": "all'", "dal": "dall'", "nel": "nell'", "sul": "sull'",
             "Il": "L'", "Del": "Dell'", "Al": "All'", "Dal": "Dall'", "Nel": "Nell'"}
_RE_ART_8_11 = re.compile(r"\b(il|del|al|dal|nel|sul|Il|Del|Al|Dal|Nel)((?:\s*<[^>]+>)*\s+)(8|11)(\s+(?:" + _MESI_RE + r")\b)")
_RE_PRIMO = re.compile(r"(?<![\d°.,/])\b1(\s+(?:" + _MESI_RE + r")\b)")


def articoli_date(html):
    """27/12/2026 (revisione della fase 1): articoli giusti davanti alle date in tutto il sito, in un punto solo: «dell'8 aprile»,
    «l'11 giugno», «il 1° maggio» (anche quando tra articolo e giorno c'è un tag). Il testo tra «» (citazioni delle fonti) non si tocca."""
    def fuori(t):
        t = _RE_ART_8_11.sub(lambda m: _ELISIONE[m.group(1)] + "".join(re.findall(r"<[^>]+>", m.group(2))) + m.group(3) + m.group(4), t)
        return _RE_PRIMO.sub(lambda m: "1°" + m.group(1), t)
    parti = re.split(r"(«[^«»]*»)", html)
    return "".join(x if x.startswith("«") else fuori(x) for x in parti)


def pagina(percorso, titolo, descrizione, corpo, jsonld=None, base=None, indicizza=True, dopo_main=""):
    """Scrive sito/<percorso> con la struttura comune. base: prefisso dei link ("/" per la 404).
    dopo_main (pagine città, 21/12/2026): navigazione e modulo «Avvisami», dopo il <main> e prima del piè di pagina, nella stessa colonna.
    indicizza=False: <meta name="robots" content="noindex, follow">, niente AdSense; la pagina resta online e linkata
    (main() la toglie dalla sitemap)."""
    if len(titolo) > MAX_TITOLO or len(descrizione) > MAX_DESC:
        raise SystemExit(f"{percorso}: titolo {len(titolo)}/{MAX_TITOLO} o description {len(descrizione)}/{MAX_DESC} troppo lunghi")
    profondita = percorso.count("/")
    rel = base if base is not None else ("../" * profondita or "./")
    # 26/11/2026, prova di domanda «Pass EsameB1»: riquadro del Pass nella prova gratis (al posto del segnaposto) e, nelle pagine
    # /esempi/, subito dopo il primo blocco (il titolo). Prima di libro_in_alto(), che lavora sullo stesso primo blocco.
    # 27/11/2026, formato «citabile» (dati/citabile.json): riquadro dei dati ufficiali subito sotto il titolo, o al posto del blocco
    # «in breve» dove la pagina scrive il segnaposto <!--cit-->. Prima del riquadro del Pass, che così resta dove era.
    chiave_cit = percorso[:-10] if percorso.endswith("index.html") else percorso
    ld_cit = ""
    if chiave_cit in CITABILI and indicizza:
        riq, fonti_cit = riquadro_citabile(chiave_cit, al_posto="<!--cit-->" in corpo)
        if "<!--cit-->" in corpo:
            corpo = corpo.replace("<!--cit-->", riq)
        else:
            i_cit = fine_blocco_titolo(corpo)
            corpo = corpo[:i_cit] + "\n" + riq + corpo[i_cit:]
        ld_cit = {"@type": "WebPage", "url": URL_SITO + "/" + chiave_cit, "name": titolo, "inLanguage": "it",
                  "dateModified": CIT_SEGNA, "isBasedOn": fonti_cit}
    elif "<!--cit-->" in corpo:
        raise SystemExit(f"{percorso}: segnaposto <!--cit--> in una pagina che non è in dati/citabile.json")
    if "<!--pass-->" in corpo:
        corpo = corpo.replace("<!--pass-->", riquadro_pass(rel, qui=True) if PASS_ACCESO else "")
    elif PASS_ACCESO and percorso.startswith("esempi/") and percorso.split("/")[1] not in PASS_ESCLUSE:
        i_pass = fine_primo_blocco_di_contenuto(corpo)
        corpo = corpo[:i_pass] + "\n" + riquadro_pass(rel) + corpo[i_pass:]
    if chiave_cit in LIBRO_CILS_PRIMA:
        corpo = con_libro_cils(corpo, chiave_cit)  # 28/11/2026: prova di domanda del libro «CILS B1 Cittadinanza» sulle 3 pagine CILS
    # 14/12/2026 (AdSense «contenuti di scarso valore»): il riquadro del nostro libro resta solo su home, /esempi/, /ente/ e
    # /dopo-esame/ (dati/struttura.json, «libro_solo_in»). Dalle altre pagine si toglie qui, in un punto solo; disegno e link invariati.
    # 27/12/2026 (piano di recupero 5.11): un riquadro al massimo per pagina, e solo dove chi legge prepara il B1 (un_solo_libro).
    corpo = un_solo_libro(chiave_cit, corpo)
    # 31/12/2026 (dati/struttura.json, «_nota_libro»): nelle pagine ammesse che non hanno un riquadro del libro (città, /cittadinanza/,
    # /risultati/, /reddito-minimo-cittadinanza/, pagine in inglese; non /sedi/ e /cpia/) la striscia torna in fondo al contenuto, una sola, con link diretto ad Amazon.
    if (chiave_cit != "libro/" and libro_ammesso(chiave_cit) and not libro_verso_pagina(chiave_cit)
            and "privacy" not in chiave_cit and not _RE_LIBRO_PROPRIO.search(corpo)):
        _sez = chiave_cit.split("/")[0] or "home"
        corpo = corpo.rstrip() + "\n" + (libro_mini_en(rel, f"libro-en") if _sez == "en" else libro_mini(rel, f"libro-{_sez}")) + "\n"
    corpo, dopo_main = articoli_date(corpo), articoli_date(dopo_main)
    if not modulo_ammesso(percorso):  # 27/12/2026 (piano di recupero 5.13): il modulo solo dove si cercano date e scadenze
        corpo, dopo_main = senza_modulo(corpo, f"{rel or './'}#avvisami"), senza_modulo(dopo_main, f"{rel or './'}#avvisami")
    avvisami = "#avvisami" if 'id="avvisami"' in corpo + dopo_main else f"{rel or '/'}#avvisami"
    canonico = URL_SITO + "/" + (percorso[:-10] if percorso.endswith("index.html") else percorso)
    if chiave_cit in RINVII:
        raise SystemExit(f"{percorso}: pagina tolta con un 301 (dati/struttura.json, «rinvii») che si sta ancora scrivendo")
    # 29/12/2026: niente FAQPage né EducationEvent; un nodo WebPage con publisher su ogni pagina; riga «A cura di» sotto l'H1
    ld = jsonld_pagina(chiave_cit, titolo, "it", jsonld_ripulito(chiave_cit, jsonld), ld_cit or None)
    ld_cit = ""
    if base != "/":
        corpo = con_prova_online(chiave_cit, con_curatore(fonti_una_volta(corpo), rel, chiave=chiave_cit), rel)
    home_href = rel or "./"
    # Lingue (31/10/2026): hreflang reciproci it/en/uk/ro solo se la pagina ha equivalenti (genera_en.COPPIE e genera_lingue.PAGINE);
    # il menu delle lingue porta all'equivalente o, se non c'è, alla home di quella lingua (/en/, /uk/, /ro/).
    alternati = LG.alternati(sys.modules[__name__], "it", percorso)
    radice = rel or "/"
    enti_link = "".join(f'<li><a href="{rel}ente/{SLUG_ENTE[e]}/">{e}</a></li>' for e in ENTE)
    # 14/11/2026: guide sul ricongiungimento nel piede di tutte le pagine tranne /audio-libro/ (pagina del libro: non si tocca)
    # 27/12/2026 (piano di recupero 5.8, azione 7): il piede segue solo il percorso B1 → cittadinanza (la carta di soggiorno resta: è il
    # ponte test A2 / esonero dal B1). Ricongiungimento, permesso per motivi familiari, idoneità alloggiativa e decreto flussi non sono
    # più nel piede: le prime tre restano linkate tra loro e dalle guide, il decreto flussi è tolto (rinvio 301).
    piede_famiglia = "" if percorso.startswith(("audio-libro/", "audio-a2/")) else (
        f'<li><a href="{rel}dopo-esame/">Dopo l\'esame: certificato</a></li>'  # 15/11/2026
        f'<li><a href="{rel}cpia/">CPIA: sedi e corsi</a></li>')  # 20/11/2026
    testo = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titolo)}</title>
<meta name="description" content="{escape(descrizione)}">
<link rel="canonical" href="{canonico}">{alternati}{"" if indicizza else chr(10) + '<meta name="robots" content="noindex, follow">'}
<meta property="og:title" content="{escape(titolo)}">
<meta property="og:description" content="{escape(descrizione)}">
<meta property="og:type" content="website">
<meta property="og:image" content="{URL_SITO}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{canonico}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B6B4F">
<meta name="google-site-verification" content="{GOOGLE_VERIFICA}">
<meta name="google-site-verification" content="{GOOGLE_VERIFICA_DOMINIO}">{testa_adsense(corpo, indicizza)}
<link rel="icon" href="{FAVICON}">
<link rel="preload" href="/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
{ld}{ld_cit}
</head>
<body>
{SPRITE}
<a class="salta" href="#contenuto">Vai al contenuto</a>
<header class="top"><div class="wrap">
<a class="logo" href="{home_href}" aria-label="{NOME}, pagina iniziale">{MARCHIO}<span class="logo-testo">Esame<b>B1</b></span></a>
<nav class="menu" aria-label="Menu">
<a href="{rel}#date">Date</a><a href="{rel}#citta">Città</a><a href="{rel}come-funziona/"><span class="lungo">Come funziona</span><span class="corto">Guida</span></a>{LG.menu_lingue(sys.modules[__name__], "it", percorso, radice)}<a class="nav-cta" href="{avvisami}" aria-label="Lista email per le nuove date">{ic("campana")}<span class="lungo">Lista email</span></a>
</nav>
</div></header>
<main class="wrap" id="contenuto">
{corpo}{riquadro_trasparenza(corpo)}
</main>
{f'<div class="wrap fuori-main">{dopo_main}</div>' if dopo_main else ""}<footer class="piede"><div class="wrap">
<div class="piede-griglia">
<div>
<a class="logo" href="{home_href}">{MARCHIO}<span class="logo-testo">Esame<b>B1</b></span></a>
<ul class="piede-link">
<li><a href="{rel}#date">Date d'esame</a></li><li><a href="{rel}#citta">Sedi per città</a></li><li><a href="{rel}sedi/">Tutte le sedi, per provincia</a></li><li><a href="{rel}come-funziona/">Come funziona</a></li><li><a href="{rel}costo/">Costo</a></li><li><a href="{rel}risultati/">Risultati</a></li><li><a href="{rel}esenzioni-e-domande/">Orale e domande</a></li><li><a href="{rel}esonero-test-italiano/">Chi è esonerato</a></li><li><a href="{rel}esempi/">Prove d'esempio</a></li><li><a href="{rel}esempi/confronto/">CILS, CELI, PLIDA, CERT.IT a confronto</a></li><li><a href="{rel}cittadinanza/">Domanda di cittadinanza</a></li><li><a href="{rel}reddito-minimo-cittadinanza/">Reddito minimo</a></li><li><a href="{rel}cittadinanza-per-matrimonio/">Cittadinanza per matrimonio</a></li><li><a href="{rel}pratica-cittadinanza/">Stato della pratica e giuramento</a></li><li><a href="{rel}carta-di-soggiorno/">Carta di soggiorno</a></li><li><a href="{rel}test-italiano-a2/">Test di italiano A2</a></li>{piede_famiglia}{enti_link}{LG.link_piede_lingue("it", percorso, radice)}<li><a href="{rel}chi-siamo/">Chi siamo</a></li><li><a href="{rel}come-lavoriamo/">Come lavoriamo</a></li><li><a href="{rel}come-lavoriamo/#segnala">Segnala un errore</a></li><li><a href="{rel}contatti/">Contatti</a></li><li><a href="{rel}privacy.html">Privacy</a></li>
</ul>
</div>
<div>
<p><strong>{NOME}</strong> è un sito indipendente, non affiliato agli enti certificatori. CILS, CELI, PLIDA e CERT.IT sono marchi dei rispettivi enti.
Le informazioni vengono dalle fonti ufficiali indicate accanto a ogni dato. <strong>Prima di iscriverti verifica sempre sul sito della sede.</strong>
Questo sito non dà consulenza sulla pratica di cittadinanza: per quella vedi la <a href="https://www.interno.gov.it/it/temi/cittadinanza-e-altri-diritti-civili/cittadinanza" rel="noopener">pagina del Ministero dell'Interno</a>.
<a href="{rel}chi-siamo/">Chi siamo</a> · <a href="{rel}come-lavoriamo/">come raccogliamo e controlliamo i dati</a>.</p>
<p><span class="dati">{ic("scudo")}Dati controllati il {verificato_ultimo()}.</span></p>
</div>
</div>
</div></footer>
<script>{JS}</script>
{SCRIPT_CONTATORE}
</body>
</html>
"""
    dest = SITO / percorso
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(con_clic(testo, percorso))


def tile(iso):
    x = d(iso)
    return (f'<div class="tile" aria-hidden="true"><span class="tm">{MESI_BREVI[x.month - 1]}</span>'
            f'<span class="td">{x.day}</span><span class="ty">{x.year}</span></div>')


def nota_comune(s):
    """Le note sulla scadenza ripetute in più sessioni (es. "le sedi possono chiudere prima") si dicono una volta sola, in testa all'elenco."""
    return sum(1 for x in sessioni if x["nota_scadenza"] == s["nota_scadenza"]) > 1


def scheda_sessione(s, avvisi=(), fonte=True):
    citt = s["tipo"] == "cittadinanza"
    esami = ", ".join(s["esami"])
    badge = (f'<span class="tag citt">{ic("ok")}Esame per la cittadinanza</span>' if citt
             else f'<span class="tag">{ic("ok")}B1 valido per la cittadinanza</span>')
    nota = "" if nota_comune(s) else f'<div class="nota">{escape(s["nota_scadenza"])}</div>'
    if s.get("scadenza"):
        scad = (f'<span class="scad" data-scadenza="{s["scadenza"]}">{ic("orologio")}Iscrizioni entro {il(s["scadenza"])}<strong>{data_breve(s["scadenza"])}</strong>'
                f'<span class="stato conta"></span></span>')
    else:
        scad = ""
    return f"""<article class="sess" data-data="{s['data']}" data-ente="{escape(s['ente'])}" data-tipo="{s['tipo']}">
{tile(s['data'])}
<div class="cosa"><div class="testa">{eb(s['ente'])}<span class="nome">{escape(esami)}</span>{badge}</div>
<div class="quando"><time datetime="{s['data']}">{data_lunga(s['data'])}</time>{scad}</div>
{nota}{"".join(f'<div class="avviso">{ic("attenzione")}<div>{testo_avviso(a, False)}</div></div>' for a in avvisi if a["ente"] == s["ente"] and a["sessione"] == s["data"])}
{f'<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(s["fonte"])}" rel="noopener">calendario ufficiale {escape(s["ente"])}</a> · controllato il {data_breve(s["verificato_il"])}</span></div>' if fonte else ""}
</div>
</article>"""


def note_scadenze(lista):
    """Una riga per ente con la nota sulla scadenza, detta una volta per tutto l'elenco."""
    righe, viste = [], set()
    for e in ENTE:
        for s in lista:
            if s["ente"] == e and nota_comune(s) and s["nota_scadenza"] not in viste:
                viste.add(s["nota_scadenza"])
                righe.append(f'<li>{eb(e)}<span>{escape(s["nota_scadenza"])}</span></li>')
    return f'<ul class="note-scad" aria-label="Come leggere le scadenze">{"".join(righe)}</ul>' if righe else ""


def fonti_calendario(lista):
    """27/12/2026 (piano di recupero 5.3): una riga di fonte sotto l'elenco delle date, al posto di una riga sotto ogni data. Tiene ogni
    calendario ufficiale (ente e indirizzo) con il giorno del controllo più vecchio delle sue date."""
    gruppi = {}
    for s in lista:
        gruppi.setdefault((s["ente"], s["fonte"]), []).append(s["verificato_il"])
    ordine = list(ENTE)
    voci = [f'<a href="{escape(u)}" rel="noopener">calendario ufficiale {escape(e)}</a>, controllato il {data_breve(min(v))}'
            for (e, u), v in sorted(gruppi.items(), key=lambda kv: ordine.index(kv[0][0]))]
    return f'<p class="small">{ic("doc")} {"Fonte" if len(voci) == 1 else "Fonti"}: {"; ".join(voci)}.</p>'


def lista_sessioni(lista, con_filtri=True, avvisi=(), fonte_unica=False):
    """fonte_unica (27/12/2026, home e /ente/): la fonte una volta sotto l'elenco (fonti_calendario), non sotto ogni data."""
    filtri = ""
    if con_filtri:
        bottoni = ['<button type="button" data-filtro="tutti" aria-pressed="true">Tutte</button>',
                   f'<button type="button" data-filtro="citt" aria-pressed="false">{ic("ok")}Solo cittadinanza</button>']
        bottoni += [f'<button type="button" data-filtro="{e}" aria-pressed="false"><span class="pt" style="background:var(--{e.replace(".", "").lower()})"></span>{e}</button>'
                    for e in ENTE if any(s["ente"] == e for s in lista)]
        filtri = (f'<div class="filtri chips" role="group" aria-label="Filtra per ente">{"".join(bottoni)}</div>'
                  '<p class="esito" aria-live="polite"></p>')
    return (f'<div data-elenco>{note_scadenze(lista)}{filtri}<div class="sessioni">' + "\n".join(scheda_sessione(s, avvisi, fonte=not fonte_unica) for s in lista)
            + '</div><button class="btn btn-2 mostra" type="button" hidden>Mostra tutte le date</button></div>'
            + (fonti_calendario(lista) if fonte_unica and lista else ""))


def date_brevi(lista):
    """25/12/2026 (dopo il <main> di /dopo-esame/<ente>/ e /risultati/<ente>/): le prossime sessioni di un ente, una riga ciascuna, con il
    termine d'iscrizione scritto come in voci_iscrizioni_mese(). Ogni riga porta il suo data-via (termine ancora aperto o giorno dell'esame),
    come le righe del blocco «in evidenza». Una sola riga di fonte, con il giorno del controllo del calendario."""
    righe = []
    for s in lista:
        (via, h), = voci_iscrizioni_mese([s])
        x = d(s["data"])
        come = h.split("</strong>: ", 1)[1]
        if nota_comune(s) and not s.get("scadenza"):  # nessun termine nazionale: lo dice la nota comune sotto l'elenco
            come = ""
        righe.append(f'<li data-via="{via}"><span>{eb(s["ente"])} <strong>{GIORNI[x.weekday()]} {data_breve(s["data"])}</strong>, '
                     f'{escape(", ".join(s["esami"]))}.{(" " + come[0].upper() + come[1:]) if come else ""}</span></li>')
    f = lista[0]
    note = list(dict.fromkeys(x["nota_scadenza"] for x in lista if nota_comune(x)))
    proprie = [re.split(r"(?<=\.) ", x["nota_scadenza"]) for x in lista if x.get("nota_scadenza") and not nota_comune(x)]
    if proprie:  # note proprie di ogni sessione (CERT.IT): le date sono già nella riga, le frasi uguali in tutte si dicono una volta
        note.append(" ".join(f for f in proprie[0] if all(f in p_ for p_ in proprie)))
    note = "".join(f"<p>{escape(n)}</p>" for n in note if n)
    return (f'<ul class="uff">{"".join(righe)}</ul>{note}<p class="small">{ic("doc")} Fonte: <a href="{escape(f["fonte"])}" rel="noopener">calendario ufficiale '
            f'{escape(f["ente"])}</a>, controllato il {data_breve(min(x["verificato_il"] for x in lista))}.</p>')


def risposta(prossime, rel="", quante=12, link_date=None, scadenze=True):
    """Scheda in cima: prossimo esame e prossima scadenza nazionale ancora aperta. Il JS la tiene aggiornata tra un rilascio e l'altro.
    quante: quante sessioni e scadenze mettere nell'HTML (12 in home; 4 nelle pagine città, che passano solo gli enti con sedi lì)."""
    esami = prossime[:quante]
    opz_e = []
    for i, s in enumerate(esami):
        x = d(s["data"])
        opz_e.append(f"""<div data-fino="{s['data']}"{"" if i == 0 else " hidden"}>
<div class="r-data">{x.day} {MESI[x.month - 1]} <small>{x.year}</small></div>
<div class="r-cosa">{eb(s['ente'])}<span>{escape(", ".join(s['esami']))}</span></div>
<p style="margin:12px 0 0"><span class="conta {classe_conta(s['data'], 'esame')}" data-conta="{s['data']}" data-modo="esame">{testo_conta(s['data'], 'esame')}</span></p>
</div>""")
    con_scad = sorted((s for s in prossime if s.get("scadenza") and d(s["scadenza"]) >= OGGI), key=lambda s: (s["scadenza"], s["data"]))[:quante]
    opz_s, primo = [], True
    for s in con_scad:
        visibile = primo and d(s["scadenza"]) >= OGGI
        if visibile:
            primo = False
        x = d(s["data"])
        opz_s.append(f"""<div data-fino="{s['scadenza']}"{"" if visibile else " hidden"}>
<div class="r-data"><small>entro {il(s['scadenza']).strip()}</small>{" " if il(s['scadenza']).endswith(" ") else ""}{data_breve(s['scadenza'])}</div>
<div class="r-cosa">per l'esame {eb(s['ente'])} del <strong>{x.day} {MESI[x.month - 1]}</strong></div>
<p style="margin:12px 0 0"><span class="conta {classe_conta(s['scadenza'], 'scad')}" data-conta="{s['scadenza']}" data-modo="scad">{testo_conta(s['scadenza'], 'scad')}</span></p>
<p class="r-nota">È il termine nazionale: la sede può chiudere prima. Chiedi sempre conferma.</p>
</div>""")
    riserva = ('<p data-riserva class="r-nota"{}>In questo momento non ci sono termini nazionali aperti: per PLIDA e CERT.IT la scadenza '
               'la decide ogni centro. Chiedi alla sede.</p>').format("" if primo else " hidden")
    return f"""<div class="risposta">
<div class="slot" data-slot><div class="r-et">{ic("cal")}Prossimo esame</div>{"".join(opz_e)}</div>
{f"""<div class="slot" data-slot><div class="r-et">{ic("orologio")}Iscrizioni ancora aperte</div>{"".join(opz_s)}{riserva}</div>""" if scadenze else ""}
<div class="r-piede"><a href="{link_date or rel + '#date'}">Tutte le date {ic("freccia")}</a><span>{ic("info")}Le date d'esame sono le stesse in tutta Italia.</span></div>
</div>"""


def modulo(citta_scelta="", breve=False):
    """Modulo «Avvisami», uguale in tutte le pagine: tutte le città e tutti gli enti. citta_scelta (pagine città): la città già scelta.
    Dal 21/12/2026 nelle pagine città sta dopo il <main>, come i link alle città vicine e alle guide.
    breve=True (pagine /dopo-esame/<ente>/ e /risultati/<ente>/, 25/12/2026): senza la riga di presentazione sotto il titolo."""
    opzioni = "".join(
        f'<option value="{escape(c["nome"])}"{" selected" if c["nome"] == citta_scelta else ""}>{escape(c["nome"])}</option>'
        for c in sorted(citta, key=lambda c: c["nome"]))
    enti_opt = "".join(f'<option value="{e}">{e}</option>' for e in ENTE)
    return f"""<section class="card" id="avvisami">
<div class="modulo-testa"><span class="bolla">{ic("campana")}</span><div>
<h2>Lista email per le nuove date</h2>{"" if breve else """
<p class="small" style="margin:4px 0 0">Gratis. Lasciaci la tua email e la città: possiamo scriverti quando un ente pubblica nuove date. Non è un avviso automatico: le date aggiornate sono sempre su questo sito.</p>"""}</div></div>
<form class="form avvisami" name="avvisami" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="avvisami">
<input type="hidden" name="fonte" value="date">
<input type="hidden" name="source" value="">
<p class="hp"><label>Non compilare <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>La tua email<input type="email" name="email" required autocomplete="email" placeholder="nome@esempio.it"></label>
<label>Città dove vuoi fare l'esame
<select name="citta" required><option value="">Scegli la città</option>{opzioni}<option value="Altra città">Altra città</option></select></label>
<label>Ente preferito (facoltativo)
<select name="ente"><option value="">Nessuna preferenza</option>{enti_opt}</select></label>
<label class="check"><input type="checkbox" name="consenso" value="si" required>
<span>Accetto di ricevere email da {NOME} sulle date dell'esame B1. Posso cancellarmi quando voglio. Ho letto la <a href="/privacy.html">privacy</a>.</span></label>
<button class="btn" type="submit">{ic("campana")}Iscrivimi alla lista</button>
<p class="errore" data-errore hidden>Non è stato possibile inviare. Riprova tra poco.</p>
</form>
<div class="ok" data-ok hidden>{ic("ok")}<span><strong>Fatto!</strong> Sei nella lista. Le date aggiornate restano sempre su questo sito.</span></div>
</section>"""


# Libro di Massimiliano (uscito su Amazon il 15/11/2026). Link diretto, SENZA codice affiliato (sua scelta del 15/11): non è un'affiliazione,
# quindi niente rel="sponsored" e niente riga di trasparenza; monetizzazione.py lo riconosce dall'attributo data-libro-proprio="si".
LIBRO_URL = "https://www.amazon.it/dp/B0HRS46GSB"  # libro cartaceo (15/11: prima puntava al Kindle B0HQ2TTHPY)
LIBRO_TITOLO = "Esame B1 Cittadinanza Italiana"
# Le simulazioni del libro, una per ente, lette dai titoli delle tracce audio (dati/audio_libro.json: «Simulazione 1 (CILS) · …»):
# {"CILS": 1, "CELI": 2, "PLIDA": 3, "CERT.IT": 4}. I riquadri del libro scrivono solo questo, non si inventa niente.
SIMULAZIONI_LIBRO = {}
for _t in json.loads((DATI / "audio_libro.json").read_text(encoding="utf-8"))["tracce"]:
    _m = re.match(r"Simulazione (\d+) \(([^)]+)\)", _t["titolo"])
    if _m:
        SIMULAZIONI_LIBRO.setdefault(_m.group(2), int(_m.group(1)))
if sorted(SIMULAZIONI_LIBRO.values()) != [1, 2, 3, 4] or set(SIMULAZIONI_LIBRO) != {"CILS", "CELI", "PLIDA", "CERT.IT"}:
    raise SystemExit(f"audio_libro.json: le simulazioni del libro non sono più 4, una per ente: {SIMULAZIONI_LIBRO}")


def riquadro_libro(rel="../"):
    """Riquadro del libro (dal 15/11/2026, prima era «in arrivo: avvisami»). Nessun prezzo e nessuna promessa di superare l'esame:
    il prezzo lo mostra Amazon. Rimanda anche alla pagina gratuita con gli audio del libro."""
    return f"""<section class="card libro libro-top" id="libro">
<div class="modulo-testa">{('<a href="' + LIBRO_URL + '" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/libro-esempi" class="cop"><img src="' + rel + COPERTINA_LIBRO + '" alt="Copertina del libro ' + LIBRO_TITOLO + '" width="80" height="104" loading="lazy" style="border-radius:4px;box-shadow:0 3px 10px rgba(0,0,0,.25)"></a>') if (RADICE / "assets" / COPERTINA_LIBRO).exists() else '<span class="bolla">' + ic("libro") + '</span>'}<div>
<h2>Libro «{LIBRO_TITOLO}»: 4 simulazioni con le soluzioni</h2>
<p class="small" style="margin:4px 0 0">Una simulazione per ogni ente ({", ".join(SIMULAZIONI_LIBRO)}), guida ai 4 esami, modelli di email e orale.
Le tracce audio delle prove d'ascolto sono gratis sulla pagina <a href="{rel}audio-libro/">audio del libro</a>.</p></div></div>
<div class="azioni"><a class="btn" href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/libro-esempi">{ic("libro")}Vedi il libro su Amazon</a></div>
</section>"""


# Decisione del 26/11/2026: il Pass è un prodotto B1, quindi niente riquadro nelle pagine degli altri livelli (i clic lì falserebbero
# la misura); nelle pagine B1 di /esempi/ sta SOTTO il primo blocco di contenuto, non subito sotto il riquadro del libro in alto.
PASS_ESCLUSE = {"a1", "a2", "b2", "c1", "c2", "cils-b2", "celi-3", "plida-b2", "cils-a2", "celi-1", "plida-a2"}
_RE_BLOCCHI = re.compile(r"<(/?)(section|div|aside)\b([^>]*)>")


def fine_primo_blocco_di_contenuto(corpo):
    """Indice subito dopo la fine della seconda <section> di primo livello del corpo (la prima è il titolo), saltando i riquadri
    (class="card ..."): è il primo blocco di contenuto della pagina. Errore se non c'è."""
    prof, viste, aperta = 0, 0, False
    for m in _RE_BLOCCHI.finditer(corpo):
        if not m.group(1):
            if prof == 0 and m.group(2) == "section" and 'class="card' not in m.group(3):
                viste += 1
                aperta = viste == 2
            prof += 1
        else:
            prof -= 1
            if prof == 0 and aperta:
                return m.end()
    raise SystemExit("riquadro del Pass: la pagina non ha un primo blocco di contenuto dopo il titolo")


# Stile e script del riquadro stanno dentro il riquadro (non nel CSS e nel JS comuni): così cambiano solo le pagine che lo hanno.
CSS_PASS = (".pass{margin:22px 0 8px;border:2px solid var(--brand)}"
            ".pass-riga{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between}"
            ".pass-riga p{margin:0;flex:1 1 300px}.pass .prezzo{font-weight:800;white-space:nowrap}"
            ".pass-pannello{border-top:1px solid var(--line);margin-top:16px;padding-top:14px;max-width:560px}"
            ".pass-pannello:focus{outline:none}.pass-pannello>p{margin:0}")
JS_PASS = ("(function(){var b=document.querySelector('[data-pass-apri]'),p=document.getElementById('pass-pannello');if(!b||!p)return;"
           "b.addEventListener('click',function(){p.hidden=false;b.setAttribute('aria-expanded','true');"
           "try{p.focus({preventScroll:true});p.scrollIntoView({block:'nearest'});}catch(e){}});})();")


# 2/12/2026, Massimiliano: «è inutile mettere il pass se ancora non va bene» → riquadro spento finché il sito non riparte.
PASS_ACCESO = False


def riquadro_pass(rel, qui=False):
    """Prova di domanda «Pass EsameB1» (26/11/2026, studio-business/schede/2026-11-26-prova-pass-esameb1.md): riquadro con il prezzo
    nella prova gratis (qui=True) e nelle pagine /esempi/ (lo mette pagina()). Il pulsante NON vende: conta il clic
    (esameb1.eu/clic/pass-prezzo) e apre il pannello «in preparazione» con il modulo Netlify «avvisami», campo nascosto fonte=pass.
    Nessun pagamento, nessuna data promessa. Resta fuori dall'impronta del lastmod (_RE_LIBRO), come i riquadri del libro."""
    come = "come questa" if qui else f'di livello B1 come la nostra <a href="{rel}{PV.PERCORSO}">prova gratis</a>'
    return f"""<section class="card pass" id="pass" aria-label="Pass EsameB1">
<style>{CSS_PASS}</style>
<div class="pass-riga"><p><strong>Pass EsameB1</strong>: 6 prove {come}, con correzione automatica e spiegazioni — prezzo indicativo <span class="prezzo">19 €</span></p>
<button class="btn" type="button" data-pass-apri aria-expanded="false" aria-controls="pass-pannello" data-goatcounter-click="esameb1.eu/clic/pass-prezzo" data-goatcounter-title="Pass EsameB1 19 €">Voglio il Pass · 19 €</button></div>
<noscript><p class="small">Il Pass è in preparazione: non è ancora in vendita.</p></noscript>
<div class="pass-pannello" id="pass-pannello" tabindex="-1" hidden>
<p><strong>Il Pass è in preparazione e non è ancora in vendita.</strong> Lasciaci l'email: ti scriviamo se e quando è pronto, con il prezzo definitivo (nessun pagamento ora).</p>
<form class="form avvisami" name="avvisami" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="avvisami">
<input type="hidden" name="fonte" value="pass">
<input type="hidden" name="source" value="">
<p class="hp"><label>Non compilare <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>La tua email<input type="email" name="email" required autocomplete="email" placeholder="nome@esempio.it"></label>
<label class="check"><input type="checkbox" name="consenso" value="si" required>
<span>Accetto di ricevere da {NOME} un'email quando il Pass è pronto. Posso cancellarmi quando voglio. Ho letto la <a href="/privacy.html">privacy</a>.</span></label>
<button class="btn" type="submit">{ic("campana")}Avvisami quando è pronto</button>
<p class="errore" data-errore hidden>Non è stato possibile inviare. Riprova tra poco.</p>
</form>
<div class="ok" data-ok hidden>{ic("ok")}<span><strong>Fatto!</strong> Ti scriviamo se e quando il Pass è pronto. Non hai pagato niente.</span></div>
</div>
<script>{JS_PASS}</script>
</section>"""


# Prova di domanda del libro «CILS B1 Cittadinanza» (28/11/2026, studio-business/schede/2026-11-28-libro-cils-prova.md), dal 30/11 al
# 20/12/2026 (al più tardi 10/1/2027). Solo sulle 3 pagine CILS; il riquadro va subito prima del blocco indicato qui (un pezzo di
# HTML che la pagina ha una volta sola): dopo i file ufficiali, dopo «Come prepararti», dopo «Se non hai superato l'esame».
# 16/12/2026: in /esempi/cils/ la lista d'attesa scende dopo «Come usare questo esempio» (prima di «Esercitazioni online»): sotto i file
# ufficiali ora sta il riquadro del libro che c'è già (libro_dopo), come nelle pagine degli altri enti.
# 27/12/2026 (piano di recupero 5.11): la lista d'attesa del libro CILS è tolta da tutte le pagine (prima: esempi/cils/, ente/cils/,
# risultati/cils/). Le email raccolte restano su Netlify e si cancellano come scritto (LIBRO_CILS_CANCELLA).
LIBRO_CILS_PRIMA = {}
CLIC_LIBRO_CILS = "libro-cils"       # evento GoatCounter esameb1.eu/clic/libro-cils (clic su «Avvisami quando esce»)
FONTE_LIBRO_CILS = "libro-cils"      # campo nascosto «fonte» del modulo Netlify «avvisami»: distingue queste iscrizioni
LIBRO_CILS_DECISIONE = "2027-01-10"  # ultimo giorno per decidere se fare il libro (scheda: 20/12/2026, prolungabile al 10/1/2027)
LIBRO_CILS_CANCELLA = "2027-01-15"   # se il libro non si fa, le email raccolte si cancellano entro questo giorno
CSS_LIBRO_CILS = (".libro-cils{margin:22px 0;border:2px dashed var(--brand)}"
                  ".libro-cils-riga{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between}"
                  ".libro-cils-riga p{margin:0;flex:1 1 300px}"
                  ".libro-cils-pannello{border-top:1px solid var(--line);margin-top:16px;padding-top:14px;max-width:560px}"
                  ".libro-cils-pannello:focus{outline:none}.libro-cils-pannello>p{margin:0}")
JS_LIBRO_CILS = ("(function(){var b=document.querySelector('[data-libro-cils-apri]'),p=document.getElementById('libro-cils-pannello');if(!b||!p)return;"
                 "b.addEventListener('click',function(){p.hidden=false;b.setAttribute('aria-expanded','true');"
                 "try{p.focus({preventScroll:true});p.scrollIntoView({block:'nearest'});}catch(e){}});})();")


def riquadro_libro_cils():
    """Riquadro «libro CILS in preparazione»: NON vende e non promette né data né prezzo (non sono decisi). Il pulsante conta il clic
    (esameb1.eu/clic/libro-cils) e apre il modulo Netlify «avvisami» con il solo campo email (più il consenso) e fonte=libro-cils.
    Le email stanno solo su Netlify, mai nel repository. Fuori dall'impronta del lastmod (_RE_LIBRO) e dalle misure delle parole."""
    return f"""<section class="card libro-cils" id="libro-cils" aria-label="Libro CILS B1 Cittadinanza in preparazione">
<style>{CSS_LIBRO_CILS}</style>
<div class="libro-cils-riga"><p><strong>Pensiamo di fare un libro di sole prove CILS B1 Cittadinanza.</strong> Non è ancora in vendita: decidiamo entro il 10 gennaio 2027 se farlo; la data di uscita e il prezzo non sono decisi. Vuoi saperlo se esce?</p>
<button class="btn" type="button" data-libro-cils-apri aria-expanded="false" aria-controls="libro-cils-pannello" data-goatcounter-click="esameb1.eu/clic/{CLIC_LIBRO_CILS}" data-goatcounter-title="Libro CILS B1 Cittadinanza: avvisami">{ic("campana")}Avvisami quando esce</button></div>
<noscript><p class="small">Per lasciare l'email serve JavaScript attivo nel browser.</p></noscript>
<div class="libro-cils-pannello" id="libro-cils-pannello" tabindex="-1" hidden>
<p>Lasciaci l'email: se il libro esce, ti scriviamo una sola volta. Non paghi niente e non ti impegni a comprare.</p>
<form class="form avvisami" name="avvisami" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="avvisami">
<input type="hidden" name="fonte" value="{FONTE_LIBRO_CILS}">
<input type="hidden" name="source" value="">
<p class="hp"><label>Non compilare <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>La tua email<input type="email" name="email" required autocomplete="email" placeholder="nome@esempio.it"></label>
<label class="check"><input type="checkbox" name="consenso" value="si" required>
<span>Accetto di ricevere da {NOME} una sola email quando il libro esce. Posso cancellarmi quando voglio. Ho letto la <a href="/privacy.html">privacy</a>.</span></label>
<button class="btn" type="submit">{ic("campana")}Avvisami</button>
<p class="errore" data-errore hidden>Non è stato possibile inviare. Riprova tra poco.</p>
<p class="small">Usiamo la tua email solo per questo avviso, poi la cancelliamo. Decidiamo entro {il(LIBRO_CILS_DECISIONE)}{data_breve(LIBRO_CILS_DECISIONE)} se fare il libro: se non lo facciamo, cancelliamo la tua email entro {il(LIBRO_CILS_CANCELLA)}{data_breve(LIBRO_CILS_CANCELLA)}, senza scriverti.</p>
</form>
<div class="ok" data-ok hidden>{ic("ok")}<span><strong>Fatto!</strong> Ti scriviamo se e quando il libro esce. Non hai pagato niente.</span></div>
</div>
<script>{JS_LIBRO_CILS}</script>
</section>"""


def con_libro_cils(corpo, chiave):
    """Mette il riquadro subito prima del blocco (<section>) che contiene il pezzo di LIBRO_CILS_PRIMA[chiave]. Errore se il pezzo
    non c'è una volta sola: la pagina è cambiata e il posto va scelto di nuovo."""
    pezzo = LIBRO_CILS_PRIMA[chiave]
    if corpo.count(pezzo) != 1 or 'id="libro-cils"' in corpo:
        raise SystemExit(f"{chiave}: riquadro del libro CILS, «{pezzo}» non compare una volta sola o il riquadro c'è già")
    i = corpo.rfind("<section", 0, corpo.find(pezzo) + len("<section"))
    if i < 0:
        raise SystemExit(f"{chiave}: riquadro del libro CILS, nessun blocco prima di «{pezzo}»")
    return corpo[:i] + riquadro_libro_cils() + "\n" + corpo[i:]


COPERTINA_LIBRO = "libro-b1.jpg"  # copertina in esameb1/assets/ (se manca: segnaposto «B1»); main() la copia in sito/


def libro_mini_en(rel="", clic="libro-en"):
    """31/12/2026: la striscia di libro_mini per le pagine in inglese (il libro è in italiano: lo dice)."""
    cop = (f'<a href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{clic}" class="cop">'
           f'<img src="{rel}{COPERTINA_LIBRO}" alt="Cover of the book {LIBRO_TITOLO}" width="64" height="83" loading="lazy"></a>'
           if (RADICE / "assets" / COPERTINA_LIBRO).exists() else "")
    return (f'<div class="libro-mini">{cop}<div><strong>Book (in Italian): {LIBRO_TITOLO}</strong>'
            f'<small>One practice exam with answers for each exam board ({", ".join(SIMULAZIONI_LIBRO)}), plus email and speaking templates.</small>'
            f'<a class="btn" href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{clic}">{ic("libro")}See the book on Amazon</a></div></div>')


def libro_mini(rel="", clic="libro-pagine"):
    """Striscia evidenziata del libro (copertina piccola + pulsante) per le pagine interne (15/11/2026).
    clic: etichetta del conteggio dei clic (le pagine CPIA del 20/11/2026 usano «libro-cpia»)."""
    if (RADICE / "assets" / COPERTINA_LIBRO).exists():
        cop = (f'<a href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{clic}" class="cop">'
               f'<img src="{rel}{COPERTINA_LIBRO}" alt="Copertina del libro {LIBRO_TITOLO}" width="64" height="83" loading="lazy"></a>')
    else:
        cop = ""
    return (f'<div class="libro-mini">{cop}<div><strong>Libro: {LIBRO_TITOLO}</strong>'
            f'<small>Una simulazione con soluzioni per ogni ente ({", ".join(SIMULAZIONI_LIBRO)}), modelli di email e orale.</small>'
            f'<a class="btn" href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{clic}">{ic("libro")}Vedi il libro su Amazon</a></div></div>')


# 16/12/2026: riquadro del libro «dopo l'esercizio». Dati 23/11-15/12/2026 (GoatCounter): 1.226 visite, 47 clic sul libro (3,8 %); le
# pagine più viste sono quelle di /esempi/, dove il riquadro stava solo in alto o in fondo. Qui sta dove chi legge ha appena finito
# di esercitarsi: subito sotto i file ufficiali (CILS, CELI, PLIDA, CERT.IT; in CILS la lista d'attesa del libro CILS è scesa dopo
# «Come usare questo esempio»), o dopo «Come esercitarti» (/esempi/), «Cosa farne» (B1 standard, A2, B2). Ogni posizione ha la sua etichetta dei clic
# (esameb1.eu/clic/libro-dopo-<pagina>), per misurarla a parte da quelle in alto e in fondo. Nessun prezzo, nessuna promessa di superare
# l'esame, nessuna scadenza: solo i fatti del libro già scritti nel repository (4 simulazioni con soluzioni, una per ente: i titoli
# delle tracce in dati/audio_libro.json; modelli di email e orale; audio gratis sul sito). Stessa striscia di libro_mini (classe in più
# «libro-dopo»): resta fuori dall'impronta del lastmod (_RE_LIBRO) e dalle misure delle parole (_parole_main e verifica.py).
CLIC_LIBRO_DOPO = {"esempi/": "libro-dopo-esempi", "esempi/cils/": "libro-dopo-cils", "esempi/celi/": "libro-dopo-celi",
                   "esempi/plida/": "libro-dopo-plida", "esempi/certit/": "libro-dopo-certit", "esempi/cils-b1-standard/": "libro-dopo-b1standard"}
# 27/12/2026: tolti esempi/a2/ e esempi/b2/ (piano di recupero 5.11: niente libro B1 nelle pagine degli altri livelli)
_RE_LIBRO_DOPO = re.compile(r'<div class="libro-mini libro-dopo"[^>]*>.*?</a></div></div>', re.S)


def libro_dopo(percorso, titolo=None, testo=None):
    """Riquadro del libro dopo l'esercizio, per le pagine di CLIC_LIBRO_DOPO. Senza titolo e testo: quelli della pagina di un ente
    (la simulazione del libro fatta sull'esame di quell'ente) o, per /esempi/, delle 4 simulazioni."""
    clic, rel = CLIC_LIBRO_DOPO[percorso], "../" * percorso.count("/")
    enti = ", ".join(SIMULAZIONI_LIBRO)
    sigla = next((s for s in SIMULAZIONI_LIBRO if SLUG_ENTE[s] == percorso.split("/")[1]), None) if not titolo else None
    if sigla:
        altre = [s for s in SIMULAZIONI_LIBRO if s != sigla]
        titolo = f"Dopo l'esempio ufficiale {sigla}: nel libro c'è una simulazione in più sul modello {sigla}"
        testo = (f"«{LIBRO_TITOLO}»: la simulazione {SIMULAZIONI_LIBRO[sigla]} è sull'esame {sigla}, con le soluzioni. Ci sono anche le simulazioni "
                 f"{', '.join(altre[:-1])} e {altre[-1]}, i modelli per l'email e per l'orale.")
    elif not titolo:
        titolo = "Dopo gli esempi ufficiali: nel libro ci sono altre 4 simulazioni"
        testo = f"«{LIBRO_TITOLO}»: una simulazione con le soluzioni per ogni ente ({enti}), i modelli per l'email e per l'orale."
    # la frase sugli audio è uguale in tutte le pagine e la scrive il riquadro, con il link alla pagina degli audio (come riquadro_libro)
    audio = f' Gli <a href="{rel}audio-libro/">audio</a> dell\'ascolto sono gratis su questo sito.'
    attr = f'href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{clic}"'
    cop = (f'<a {attr} class="cop"><img src="{rel}{COPERTINA_LIBRO}" alt="Copertina del libro {LIBRO_TITOLO}" width="64" height="83" loading="lazy"></a>'
           if (RADICE / "assets" / COPERTINA_LIBRO).exists() else "")
    # stile scritto qui e non nel foglio comune: così cambiano solo le pagine che hanno il riquadro
    return (f'<div class="libro-mini libro-dopo" style="margin:22px 0;padding:14px">{cop}<div><strong style="font-size:1.05rem;line-height:1.3">{escape(titolo)}</strong>'
            f'<small style="font-size:.92rem;margin:4px 0 10px">{escape(testo)}{audio}</small>'
            f'<a class="btn" {attr}>{ic("libro")}Vedi il libro su Amazon</a></div></div>')


def libro_sito(rel, clic):
    """27/12/2026 (piano di recupero 5.11): riquadro del libro per la home e le pagine /ente/. Non porta ad Amazon ma alla pagina
    /libro/ (cosa c'è dentro, per chi è). Stessa striscia di libro_mini (classe in più «libro-sito»): resta fuori dall'impronta del
    lastmod e dalla misura delle parole. Nessun prezzo e nessuna promessa."""
    attr = f'href="{rel}libro/" data-goatcounter-click="esameb1.eu/clic/{clic}"'
    cop = (f'<a {attr} class="cop"><img src="{rel}{COPERTINA_LIBRO}" alt="Copertina del libro {LIBRO_TITOLO}" width="64" height="83" loading="lazy"></a>'
           if (RADICE / "assets" / COPERTINA_LIBRO).exists() else "")
    return (f'<div class="libro-mini libro-sito" style="margin:22px 0;padding:14px">{cop}<div><strong>Il libro di chi cura questo sito: «{LIBRO_TITOLO}»</strong>'
            f'<small>Una simulazione con le soluzioni per ogni ente ({", ".join(SIMULAZIONI_LIBRO)}), i modelli per l\'email e per l\'orale.</small>'
            f'<a class="btn btn-2" {attr}>{ic("libro")}Cosa c\'è nel libro</a></div></div>')


def un_solo_libro(chiave, corpo):
    """27/12/2026 (piano di recupero 5.11, dati/struttura.json): al massimo un riquadro del libro per pagina.
    - pagine fuori da libro_ammesso (città, guide, risultati, /dopo-esame/, esempi degli altri livelli): nessun riquadro;
    - home e /ente/: solo il riquadro verso /libro/ (libro_sito), che la pagina mette dove serve;
    - pagine B1 di /esempi/: un riquadro con il link diretto, quello «dopo l'esercizio» se c'è (lì si clicca), se no il primo;
    - /libro/: la pagina stessa, non si tocca."""
    if chiave == "libro/":
        return corpo
    riquadri = [m.group(0) for m in _RE_LIBRO_PROPRIO.finditer(corpo)]
    if not libro_ammesso(chiave):
        tieni = None
    elif libro_verso_pagina(chiave):
        tieni = next((r for r in riquadri if 'class="libro-mini libro-sito"' in r), None)
    else:
        tieni = next((r for r in riquadri if "libro-dopo" in r and "libro-sito" not in r), riquadri[0] if riquadri else None)
    fatto = []

    def scegli(m):
        if m.group(0) == tieni and not fatto:
            fatto.append(1)
            return m.group(0)
        return ""
    return _RE_LIBRO_PROPRIO.sub(scegli, corpo)


def libro_top(rel=""):
    """Riquadro evidenziato del libro in prima pagina (15/11/2026, richiesta di Massimiliano: «un riquadro a destra evidenziato»).
    Link diretto al cartaceo, senza codice affiliato; nessun prezzo (lo mostra Amazon) e nessuna promessa di superare l'esame."""
    if (RADICE / "assets" / COPERTINA_LIBRO).exists():
        cop = (f'<a href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/libro-home" class="cop">'
               f'<img src="{rel}{COPERTINA_LIBRO}" alt="Copertina del libro {LIBRO_TITOLO}" width="110" height="142" loading="eager"></a>')
    else:
        cop = '<span class="finto" aria-hidden="true">B1</span>'
    return f"""<aside class="libro-top" id="libro" aria-label="Libro {LIBRO_TITOLO}">
<span class="etichetta">Novità · libro</span>
<div class="riga">{cop}<div>
<h2>{LIBRO_TITOLO}</h2>
<p>Guida a tutti e 4 gli esami (CILS, CELI, PLIDA, CERT.IT), 4 simulazioni con soluzioni, modelli di email e orale. Le tracce audio sono gratis su questo sito.</p>
</div></div>
<a class="btn" href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/libro-home">{ic("libro")}Compralo su Amazon</a>
</aside>"""


# Avvisi su singole sedi (26/11/2026): una sede che sul suo sito ufficiale scrive che non farà una sessione del calendario nazionale
# (dati/avvisi_sedi.json: sedi, giorno della sessione, frase citata, fonte, giorno della lettura). L'avviso compare nella scheda
# della sede e sotto le date della pagina città, finché la sessione non è passata. Le altre sedi e gli altri enti non cambiano.
AVVISI_SEDI = json.loads((DATI / "avvisi_sedi.json").read_text(encoding="utf-8"))["avvisi"]
for _a in AVVISI_SEDI:
    _mancano = [n for n in _a["sedi"] if not any(s["ente"] == _a["ente"] and s["nome"] == n for s in sedi)]
    if _mancano or not _a.get("citazione") or not _a["fonte"]["url"].startswith("https://") or not _a["fonte"].get("letta_il"):
        raise SystemExit(f"avvisi_sedi.json: sedi non trovate in sedi.json {_mancano}, oppure citazione o fonte mancante")


# Siti scritti negli elenchi ufficiali che rispondono «pagina non trovata» (404): la scheda non mostra il link, il resto non cambia.
# Chiave: l'indirizzo com'è in dati/sedi.json; valore: il giorno del controllo. Ricontrollare e togliere la voce quando risponde.
SITI_SEDI_NON_TROVATI = {"http://www.poloparitariosanpietro.it/DanteAlighieriIsernia": "2026-12-14"}  # PLIDA Isernia, 404 nel controllo dei link del 14/12/2026


def avvisi_di(lista_sedi):
    """Avvisi ancora validi (sessione non passata) che riguardano almeno una delle sedi date."""
    return [a for a in AVVISI_SEDI if d(a["sessione"]) >= OGGI and any(s["ente"] == a["ente"] and s["nome"] in a["sedi"] for s in lista_sedi)]


def testo_avviso(a, in_questa_sede=True):
    dove = "in questa sede" if in_questa_sede else escape(a["dove"])
    return (f'<strong>Attenzione: l\'esame {a["ente"]} {del_(a["sessione"])}{data_breve(a["sessione"])} non si fa {dove}.</strong> {escape(a["chi"][0].upper() + a["chi"][1:])} scrive: '
            f'«{escape(a["citazione"])}» (<a href="{escape(a["fonte"]["url"])}" rel="noopener">{escape(a["fonte"]["nome"])}</a>, letto il {data_breve(a["fonte"]["letta_il"])}). '
            f'Le altre sedi e gli altri enti non cambiano.')


def avviso_sede(s):
    return "".join(f'<div class="avviso">{ic("attenzione")}<div>{testo_avviso(a)}</div></div>' for a in avvisi_di([s]))


def scheda_sede(s, con_citta=False, fonte=True, sigla=True):
    """Scheda di una sede d'esame. Dal 14/12/2026 senza il pulsante «Sei questa sede?» (era ripetuto su ogni scheda):
    le pagine città e /sedi/ hanno una riga sola, RIGA_SEI_UNA_SEDE."""
    righe = [escape(s["indirizzo"])] if s["indirizzo"] else []
    luogo = " ".join(x for x in [s.get("cap", ""), s["citta"], f'({s["sigla"]})' if s.get("sigla") else ""] if x)
    if luogo:
        righe.append(escape(luogo))
    contatti = []
    if s.get("telefono"):
        contatti.append(f'<span>{ic("tel")}Tel. {escape(s["telefono"])}</span>')
    for mail in [x for x in re.split(r"[;,:\s]+", s.get("email") or "") if "@" in x]:
        contatti.append(f'<a href="mailto:{escape(mail)}">{ic("mail")}{escape(mail)}</a>')
    if s.get("sito") and s["sito"] not in SITI_SEDI_NON_TROVATI:
        url = s["sito"] if s["sito"].startswith("http") else "https://" + s["sito"]
        contatti.append(f'<a href="{escape(url)}" rel="noopener nofollow">{ic("web")}sito</a>')
    if s["indirizzo"]:  # 12/11/2026: ricerca dell'indirizzo ufficiale su una mappa (nessun dato nuovo: solo l'indirizzo scritto dall'ente)
        dove = quote_plus(", ".join(x for x in [s["indirizzo"], " ".join(y for y in [s.get("cap", ""), s["citta"]] if y)] if x))
        contatti.append(f'<a href="https://www.google.com/maps/search/?api=1&amp;query={dove}" rel="noopener nofollow">{ic("pin")}mappa</a>')
    return f"""<li class="s-{s['ente'].replace('.', '')}"><div class="nome">{eb(s['ente']) if sigla else ""}<span>{escape(s['nome'])}</span></div>
{f'<div class="det">{ic("pin")}<span>{"<br>".join(righe)}</span></div>' if righe else ""}
{f'<div class="contatti">{"".join(contatti)}</div>' if contatti else ""}
{f"""<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(s.get('fonte_pagina') or s['fonte'])}" rel="noopener">elenco ufficiale {escape(s['ente'])}</a></span></div>""" if fonte else ""}{avviso_sede(s)}</li>"""


def sedi_con_fonte(lista, dopo="", corta=False):
    """Pagine città (21/12/2026, somiglianza): la riga «Fonte: elenco ufficiale X» una volta sotto l'elenco di un ente, non su ogni
    scheda. Le sedi con una fonte diversa da quella più usata (fonte_pagina) tengono la riga sulla loro scheda. dopo: link in coda."""
    url = lambda s: s.get("fonte_pagina") or s["fonte"]  # noqa: E731
    urls = [url(s) for s in lista]
    comune = max(dict.fromkeys(urls), key=urls.count)  # la più usata; a parità, la prima nell'elenco
    righe = "".join(scheda_sede(s, fonte=url(s) != comune, sigla=False) for s in lista)  # l'ente è già nel titolo dell'elenco
    if corta:  # 27/12/2026 (piano di recupero 5.2), pagine città: «Fonte: elenco CILS, Emilia-Romagna», con i due link
        return (f'<ul class="sedi">{righe}</ul><p class="small">{ic("doc")} Fonte: <a href="{escape(comune)}" rel="noopener">elenco '
                f'{escape(lista[0]["ente"])}</a>{", " + dopo if dopo else ""}</p>')
    return (f'<ul class="sedi">{righe}</ul><p class="small">{ic("doc")} Fonte: <a href="{escape(comune)}" rel="noopener">elenco ufficiale '
            f'{escape(lista[0]["ente"])}</a>{" · " + dopo if dopo else ""}</p>')


def riga_sei_una_sede(rel, breve=False):
    """Una riga sola per pagina (14/12/2026), al posto del pulsante su ogni scheda: chi lavora in una sede può far correggere i dati,
    gratis, dalla pagina dei contatti. Nessuna offerta e nessun prezzo."""
    if breve:  # pagine città (21/12/2026): la stessa riga, più corta
        # 29/12/2026 (pacchetto finale): per chi legge, non per le sedi; più corta (scheletro delle pagine città)
        return f'<p class="small">{ic("edificio")} <a href="{rel}contatti/#sedi">Segnala un dato sbagliato</a>.</p>'
    return (f'<p class="small">{ic("edificio")} Lavori in una di queste sedi? Se un indirizzo o un contatto è cambiato, '
            f'<a href="{rel}contatti/#sedi">scrivici dalla pagina dei contatti</a>: lo controlliamo sulla fonte ufficiale e lo correggiamo, gratis.</p>')


def jsonld_sessioni(lista):
    eventi = []
    for s in lista[:20]:
        e = ENTE[s["ente"]]
        eventi.append({
            "@type": "EducationEvent", "name": f'Esame {", ".join(s["esami"])}', "startDate": s["data"], "endDate": s["data"], "image": URL_SITO + "/og.png",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled",
            "location": {"@type": "Place", "name": f'Sedi d\'esame {s["ente"]} in Italia',
                         "address": {"@type": "PostalAddress", "addressCountry": "IT"}},
            "organizer": {"@type": "Organization", "name": e["ente"], "url": e["sito"]},
            "performer": {"@type": "Organization", "name": e["ente"], "url": e["sito"]},
            "description": f'Sessione d\'esame {s["ente"]} di livello B1, valida per la domanda di cittadinanza italiana.',
        })
        offerta = offerta_ufficiale(s)
        if offerta:
            eventi[-1]["offers"] = offerta
    return {"@context": "https://schema.org", "@graph": eventi}


def offerta_ufficiale(s):
    """Offer solo se l'ente pubblica una tassa unica per quell'esame (oggi: CILS B1 Cittadinanza, 100 €). Altrimenti niente prezzo inventato."""
    e = ENTE[s["ente"]]
    if not e.get("prezzo_eur") or e.get("prezzo_esame") not in s["esami"]:
        return None
    o = {"@type": "Offer", "name": e["prezzo_esame"], "price": e["prezzo_eur"], "priceCurrency": "EUR", "url": e["prezzo_url"]}
    # availability e validFrom chiesti da Search Console (1/11/2026). validFrom = giorno in cui abbiamo letto la tassa
    # sulla fonte ufficiale (non conosciamo l'apertura vera delle iscrizioni); iscrizioni chiuse = SoldOut.
    aperte = not s.get("scadenza") or d(s["scadenza"]) >= OGGI
    o["availability"] = "https://schema.org/InStock" if aperte else "https://schema.org/SoldOut"
    if s.get("verificato_il"):
        o["validFrom"] = s["verificato_il"]
    return o


def avviso(testo):
    return f'<div class="avviso">{ic("attenzione")}<div>{testo}</div></div>'


def briciole(*voci):
    parti = [f'<a href="{h}">{escape(t)}</a>' if h else f'<span aria-current="page">{escape(t)}</span>' for t, h in voci]
    return f'<nav class="briciole" aria-label="Sei qui">{" <span aria-hidden=\"true\">›</span> ".join(parti)}</nav>'


def domanda(titolo, testo):
    return f'<details><summary>{titolo}{ic("giu")}</summary>\n<p>{testo}</p></details>'


def slug(testo):
    t = testo.lower().split("/")[0]
    for a, b in (("à", "a"), ("è", "e"), ("é", "e"), ("ì", "i"), ("ò", "o"), ("ù", "u"), ("'", "-")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def anni(lista):
    a = sorted({d(s["data"]).year for s in lista})
    return f"{a[0]}-{a[-1]}" if len(a) > 1 else (str(a[0]) if a else str(OGGI.year))


def ancora_regione(ente, regione):
    """Ancora nella pagina ente: la regione se l'ente ha sedi lì, altrimenti l'elenco completo."""
    return slug(regione) if any(s["ente"] == ente and s["regione"] == regione for s in sedi) else "sedi"


def regione_di(c):
    regs = [s["regione"] for s in sedi if s["provincia"] == c["provincia"]]
    return max(set(regs), key=regs.count) if regs else ""


PAROLE_VUOTE = {"di", "e", "della", "del", "nell", "nella"}


def norma_luogo(testo):
    """"Reggio di Calabria", "Reggio Calabria" → "reggio calabria"; "Reggio nell'Emilia" → "reggio emilia"."""
    t = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode().lower()
    return " ".join(w for w in re.split(r"[^a-z0-9]+", t) if w and w not in PAROLE_VUOTE)


def nomi_capoluogo(c):
    """Nomi con cui le fonti scrivono il capoluogo: nome della pagina e nome della provincia (anche bilingue, es. Bolzano/Bozen).
    Per una città che non è capoluogo ("capoluogo": false in citta.json, es. Busto Arsizio) vale solo il suo nome."""
    if not c.get("capoluogo", True):
        return {norma_luogo(c["nome"])}
    return {norma_luogo(c["nome"])} | {norma_luogo(x) for x in c["provincia"].split("/")}


def nel_capoluogo(s, c):
    return norma_luogo(s["citta"]) in nomi_capoluogo(c)


def nome_provincia(c):
    """Per "in provincia di …": il nome della pagina se coincide con la provincia, altrimenti il nome ufficiale (es. Monza e della Brianza)."""
    return c["nome"] if norma_luogo(c["nome"]) in {norma_luogo(x) for x in c["provincia"].split("/")} else c["provincia"].split("/")[0]


def a_(c):
    """"a Milano", "ad Alba"."""
    return f"{'ad' if c['nome'][0] == 'A' else 'a'} {escape(c['nome'])}"


def sedi_pagina(c):
    """Le sedi che la pagina conta come "sue": tutta la provincia per un capoluogo, il solo comune per le altre città."""
    if not c.get("capoluogo", True):
        return [s for s in sedi if nel_capoluogo(s, c)]
    return [s for s in sedi if s["provincia"] == c["provincia"]]


def sedi_di(c):
    return len(sedi_pagina(c))


def n_sedi(n):
    return f"{n} {'sede' if n == 1 else 'sedi'}"


def principali(n=12):
    """Le città con più sedi, per la griglia in evidenza e i link "altre città"."""
    return sorted(citta_in_indice(), key=lambda c: (-sedi_di(c), c["nome"]))[:n]


# Città vicine (blocco "Sedi nelle città vicine" delle pagine città). Per le città più viste (GoatCounter 21-27/10/2026) a mano,
# con le pagine delle province confinanti, anche di altre regioni; per le altre: il capoluogo (se la pagina è di un comune)
# e le città della stessa regione con più sedi. Gli slug senza pagina vengono saltati.
VICINE = {
    "milano": ["monza", "bergamo", "pavia", "lodi", "varese", "busto-arsizio", "como", "novara", "treviglio"],
    "verona": ["vicenza", "mantova", "brescia", "trento", "rovereto", "padova", "rovigo", "arzignano"],
    "napoli": ["caserta", "salerno", "avellino"],
    "roma": ["viterbo", "frosinone", "l-aquila"],
    # 12/11/2026: altre città tra le più viste (GoatCounter 15/10-11/11/2026) dove la regola di riserva (città della regione
    # con più sedi) dava città lontane (Como → Brescia) o troppo poche (Genova: solo La Spezia e Savona).
    "genova": ["savona", "la-spezia", "alessandria", "pavia", "piacenza", "parma"],
    "bologna": ["modena", "ferrara", "ravenna", "firenze", "prato", "forli"],
    "brescia": ["bergamo", "cremona", "mantova", "verona", "trento", "gavardo"],
    "parma": ["reggio-emilia", "piacenza", "cremona", "mantova", "modena", "massa"],
    "modena": ["bologna", "reggio-emilia", "mantova", "ferrara", "parma"],
    "reggio-emilia": ["parma", "modena", "mantova", "massa", "lucca", "bologna"],
    "como": ["varese", "lecco", "monza", "milano", "busto-arsizio"],
    "lecco": ["como", "monza", "bergamo", "milano", "treviglio"],
    "monza": ["milano", "lecco", "como", "bergamo", "treviglio"],
    "bergamo": ["brescia", "lecco", "monza", "milano", "treviglio", "crema"],
}


def citta_in_indice():
    """Le città con una pagina in indice (5/12/2026): le sole che ricevono link dal resto del sito. Le pagine in dati/noindex.json
    restano online ma senza link interni (studio AdSense del 5/12, criterio 1: nessuna pagina noindex raggiungibile con un link)."""
    return [c for c in citta if citta_indicizzata(c)]


def ancora_sedi(provincia):
    """Ancora della provincia nella pagina /sedi/ ("Bolzano/Bozen" → "bolzano", "Reggio nell'Emilia" → "reggio-nell-emilia")."""
    return slug(provincia)


def link_citta(x, rel="../", testo=None, ancora=""):
    """Link alla pagina di una città; se la città non ha una pagina (14/12/2026), link alla sua provincia nella pagina /sedi/.
    rel è il percorso verso /citta/ (per /sedi/ si risale di una cartella)."""
    t = escape(testo or x["nome"])
    if citta_indicizzata(x):
        return f'<a href="{rel}{x["slug"]}/{ancora}">{t}</a>'
    verso = RINVII.get(f'citta/{x["slug"]}/', "")
    if verso.startswith("citta/"):  # Treviglio, Arzignano: le schede complete sono nella pagina del capoluogo
        return f'<a href="{rel}{verso[len("citta/"):]}{ancora}">{t}</a>'
    return f'<a href="{rel}../sedi/#{ancora_sedi(x["provincia"])}">{t}</a>'


def citta_vicine(c, n=6):
    per_slug = {x["slug"]: x for x in citta_in_indice()}
    if c["slug"] in VICINE:
        return [per_slug[s] for s in VICINE[c["slug"]] if s in per_slug]
    regione = regione_di(c)
    cap = [] if c.get("capoluogo", True) else [x for x in citta_in_indice() if x["provincia"] == c["provincia"] and x.get("capoluogo", True)]
    stesse = sorted((x for x in citta_in_indice() if x is not c and x not in cap and regione and regione_di(x) == regione), key=lambda x: (-sedi_di(x), x["nome"]))
    return (cap + stesse)[:n]


def citta_per_regione(rel, solo_in_indice=False):
    """Tutte le città con pagina, raggruppate per regione (link relativi a rel).
    Dal 5/12/2026 sempre senza le pagine città in noindex (solo_in_indice resta per compatibilità): nessun link verso pagine fuori indice."""
    gruppi = {}
    for c in sorted(citta, key=lambda c: c["nome"]):
        if not citta_indicizzata(c):
            continue
        gruppi.setdefault(regione_di(c), []).append(c)
    return '<div class="regioni">' + "".join(
        f'<div><h4>{escape(r)}</h4><div class="altre">'
        + "".join(f'<a href="{rel}citta/{c["slug"]}/">{escape(c["nome"])}</a>' for c in cs) + "</div></div>"
        for r, cs in sorted(gruppi.items())) + "</div>"


# Fatti per ente (dati/enti.json → "fatti"): ogni voce ha testo, fonti e data di verifica.
VOCI_FATTI = {"costo": ("euro", "Quanto costa"), "durata": ("orologio", "Quanto dura"), "orale": ("voce", "L'orale"), "risultati": ("ok", "Risultati"),
              "documenti": ("doc", "Documenti e cosa portare"), "esempi": ("libro", "Esempi d'esame gratis"), "nota": ("info", "Da sapere")}


def fonte_fatto(f):
    link = " · ".join(f'<a href="{escape(x["url"])}" rel="noopener">{escape(x["nome"])}</a>' for x in f["fonti"])
    return f'<div class="fonte">{ic("doc")}<span>Fonte: {link} · controllato il {data_breve(f["verificato_il"])}</span></div>'


def scheda_fatto(e, chiave, titolo=None, breve=False, bottone=None, aggiunta=None):
    """Una scheda: ente (o voce) + testo + fonte. Se l'ente non pubblica il dato, lo dice e rimanda alla sede."""
    f = e.get("fatti", {}).get(chiave)
    icona, etichetta = VOCI_FATTI[chiave]
    testa = titolo if titolo is not None else f'{ic(icona)}<span>{etichetta}</span>'
    if not f:
        # data in cui abbiamo cercato il dato senza trovarlo: se è scritta nei dati vale quella (25/11/2026), altrimenti l'ultimo controllo
        v = e.get("fatti_assenti_verificato_il") or max(x["verificato_il"] for x in e["fatti"].values())
        return (f'<div class="fatto"><div class="f-et">{testa}</div><p>Il sito ufficiale {escape(e["sigla"])} non lo indica: chiedilo alla sede d\'esame.</p>'
                f'<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(e["sito"])}" rel="noopener">sito ufficiale {escape(e["sigla"])}</a> · controllato il {data_breve(v)}</span></div></div>')
    grande = f'<div class="f-breve">{escape(f["breve"])}</div>' if breve and f.get("breve") else ""
    btn = f'<a class="btn btn-2" href="{escape(f["url"])}" rel="noopener">{bottone} {ic("freccia")}</a>' if bottone and f.get("url") else ""
    if aggiunta:  # (html in più, fonti in più): 27/12/2026, i tempi dei risultati scritti in dati/risultati.json (pagine /ente/)
        f = dict(f, fonti=f["fonti"] + [x for x in aggiunta[1] if x["url"] not in {y["url"] for y in f["fonti"]}])
    return (f'<div class="fatto"><div class="f-et">{testa}</div>{grande}<p>{escape(f["testo"])}{" " + aggiunta[0] if aggiunta else ""}</p>'
            f'{btn}{fonte_fatto(f)}</div>')


def schede_per_ente(chiave, breve=False, bottone=None):
    return '<div class="fatti">' + "".join(
        scheda_fatto(e, chiave, titolo=f'{eb(e["sigla"])}<span>{escape(e["ente"])}</span>', breve=breve, bottone=bottone) for e in enti) + "</div>"


def link_guide(rel, salta=None, dopo_b1=True, brevi=False, solo=None):
    """Griglia delle guide. dopo_b1=False: senza le 2 voci del 31/10/2026 (domanda e reddito), per le pagine esempi ed esonero già revisionate.
    brevi=True (pagine città, 21/12/2026): solo i titoli, senza la riga di descrizione uguale in ogni città.
    solo (pagine /dopo-esame/<ente>/ e /risultati/<ente>/, 25/12/2026): solo queste guide, nell'ordine della griglia."""
    voci = [("costo/", "euro", "Quanto costa", "i prezzi di ogni ente"),
            ("come-funziona/", "lista", "Come si svolge", "durata, cosa portare, esempi"),
            ("risultati/", "ok", "Risultati", "quando arrivano e dove vederli"),
            ("esenzioni-e-domande/", "voce", "Orale e domande", "com'è l'orale, durata, domande"),
            ("esonero-test-italiano/", "scudo", "Chi è esonerato", "dal B1 e dal test A2, con le fonti"),
            ("esempi/", "libro", "Prove d'esempio", "gratis, ufficiali, ente per ente"),
            ("esempi/confronto/", "lista", "I 4 esami a confronto", "durata, prove, punteggio"),
            ("cittadinanza/", "edificio", "Dopo il B1: la domanda", "prefettura per prefettura"),
            ("reddito-minimo-cittadinanza/", "euro", "Reddito minimo", "cittadinanza e carta di soggiorno"),
            ("cittadinanza-per-matrimonio/", "scudo", "Cittadinanza per matrimonio", "requisiti, B1, domanda"),
            ("carta-di-soggiorno/", "doc", "Carta di soggiorno", "requisiti, documenti, test A2")]  # 29/12/2026: ricongiungimento tolto (301)
    return '<div class="griglia link3">' + "".join(
        f'<a href="{rel}{h}">{ic(i)}<span>{t}{"" if brevi else f"<small>{sm}</small>"}</span></a>' for h, i, t, sm in voci
        if h != salta and (solo is None or h in solo) and (dopo_b1 or h not in ("cittadinanza/", "reddito-minimo-cittadinanza/", "cittadinanza-per-matrimonio/", "carta-di-soggiorno/", "ricongiungimento-familiare/"))) + "</div>"


# Città più cercate (blocco in home): Search Console e GoatCounter fino al 27/10/2026 (Milano 22 visite in una settimana, Verona 12,
# Napoli 9, Roma 8; ricerche "esame b1 italiano per cittadinanza verona/modena/milano", "cpia parma"; prima Prato, Bologna, Torino, Genova).
# Da rivedere con i numeri nuovi: i nomi che non hanno più una pagina vengono saltati.
# Le 12 pagine città più viste in 28 giorni (GoatCounter 15/10-11/11/2026, somma dei due host; prima: elenco del 30/10, con Firenze e Prato).
CITTA_CERCATE = ["milano", "torino", "verona", "bologna", "roma", "brescia", "parma", "genova", "napoli", "bari", "modena", "como"]


def citta_cercate():
    per_slug = {c["slug"]: c for c in citta_in_indice()}
    return [per_slug[x] for x in CITTA_CERCATE if x in per_slug]


def testo_semplice(html_testo):
    """Testo di una risposta senza tag HTML, per il JSON-LD FAQPage (stesse parole che si vedono in pagina)."""
    return unescape(re.sub(r"<[^>]+>", "", html_testo))


def faq_jsonld(faq):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": testo_semplice(q), "acceptedAnswer": {"@type": "Answer", "text": testo_semplice(a)}} for q, a in faq]}


# ---------------------------------------------------------------- pagine
def passi_home(prossime):
    """Il percorso completo, dall'esonero alla domanda: ogni passo rimanda alla pagina con le fonti."""
    tempi = "; ".join(f'{e}: {RISULTATI["enti"][e]["tabella"]["tempi"]}' if RISULTATI["enti"][e]["tabella"]["tempi"]
                      else f'{e}: {"online, nel tuo account (l\'ente non indica i tempi)" if RISULTATI["enti"][e]["tabella"]["login"] else "chiedi alla sede"}' for e in ENTE)
    voci = [
        ("Controlla se devi farlo", 'Il certificato B1 serve per la cittadinanza per residenza o per matrimonio. Alcune persone sono esonerate, per esempio chi ha il permesso UE per soggiornanti di lungo periodo: <a href="esonero-test-italiano/">chi è esonerato</a>.'),
        ("Scegli l'ente", 'CILS, CELI, PLIDA e CERT.IT rilasciano un certificato B1 valido per la cittadinanza. Cambiano prezzo, durata e modo di contare i punti: <a href="esempi/confronto/">i 4 esami a confronto</a>.'),
        ("Trova una sede", f'Ci sono {len(sedi)} sedi in Italia. Cerca la tua città nell\'<a href="#citta">elenco per città</a>: per ogni sede trovi indirizzo e contatti pubblicati dall\'ente.'),
        ("Iscriviti presso la sede", 'Chiedi alla sede prezzo, documenti e ultimo giorno per iscriverti: può chiudere prima del termine nazionale. <a href="costo/">Quanto costa</a>.'),
        ("Fai l'esame", 'Si fa in presenza, con un documento d\'identità valido: scritto (ascolto, lettura, scrittura) e orale di 10-15 minuti; al CILS di solito lo stesso giorno, per gli altri enti il giorno lo dice la sede. <a href="come-funziona/">Come si svolge</a> · <a href="esempi/">prove d\'esempio gratis</a>.'),
        ("Aspetta il risultato", f'{tempi}. <a href="risultati/">Dove vederlo, ente per ente</a>.'),
        ("Manda la domanda di cittadinanza", f'Online sul portale del Ministero dell\'Interno, con SPID o CIE e un contributo di {CITT["contributo_eur"]} €. Prima controlla il <a href="reddito-minimo-cittadinanza/">reddito minimo</a>. <a href="cittadinanza/">La domanda, prefettura per prefettura</a>.'),
    ]
    righe = "".join(f"<li><span><strong>{t}.</strong> {x}</span></li>" for t, x in voci)
    return f"""<section id="passi">
<h2>{ic("lista")}Dal certificato alla cittadinanza: i passi</h2>
<ol class="passi">{righe}</ol>
<p class="small">Questo sito non dà consulenza sulla pratica: per il tuo caso decide la Prefettura.</p>
</section>"""


# ---------------------------------------------------------------- recupero dopo il cambio di dominio (25/11/2026)
# studio-business/STRATEGIA-RECUPERO.md, azioni 3, 5 e 6. Le visite stanno in dati/piu_usate.json (GoatCounter, periodo scritto
# nel file, solo pagine in indice): non si rileggono a ogni generazione.
PIU_USATE = json.loads((DATI / "piu_usate.json").read_text(encoding="utf-8"))
VISITE = {v["percorso"].lstrip("/"): v["visite"] for v in PIU_USATE["visite"]}  # "citta/milano/" -> visite ("" è la home)
# la home ha il suo riquadro (libro_top); dal 14/12/2026 valgono solo le pagine dove il riquadro del libro è ammesso (libro_ammesso)
# 27/12/2026 (piano di recupero 5.11): nessun riquadro del libro sotto il titolo, in nessuna pagina
LIBRO_IN_ALTO = set()


def libro_in_alto(corpo, rel):
    """Porta il riquadro del libro che la pagina ha già (stesso aspetto, stessa etichetta dei clic) subito sotto il titolo:
    alla fine del primo blocco (hero) o, se il primo blocco contiene già un h2 (pagine città), prima di quell'h2.
    Sposta, non aggiunge: /esempi/ ha il riquadro grande (libro-esempi), le altre la striscia del riquadro «Preparati» (libro-pagine)."""
    riquadro = next((r for r in (riquadro_libro(rel), libro_mini(rel)) if corpo.count(r) == 1), None)
    if not riquadro:
        raise SystemExit("libro_in_alto: la pagina non ha un solo riquadro del libro da spostare")
    corpo = corpo.replace(riquadro, "")
    i_h2, i_fine = corpo.find("<h2"), corpo.find("</section>")
    i_adesso = corpo.find('<section id="adesso-citta">')  # 14/12/2026: il riquadro resta fuori (sopra) dal blocco «cosa fare adesso»
    if 0 <= i_adesso < i_h2:
        return corpo[:i_adesso] + riquadro + corpo[i_adesso:]
    i = i_fine if 0 <= i_fine < i_h2 else i_h2
    return corpo[:i] + riquadro + corpo[i:]


# Blocchi «Le pagine più usate»: la pagina scrive solo il segnaposto; extra() lo riempie quando tutte le pagine esistono
# (il testo del link è l'H1 della pagina, più corto per le città). Il blocco sta tra due commenti e non entra nell'impronta
# del lastmod: la data di una pagina non cambia quando cambia la classifica.
def segnaposto_piu_usate(sezione):
    return f"<!--piu-usate:{sezione}-->"


TESTI_PIU_USATE = {  # sezione -> (titolo, quante pagine, riga sotto)
    "home": ("Le pagine più usate", 24, "Le pagine più aperte dai lettori tra il {dal} e il {al}."),
    "esempi": ("Le prove più aperte", 5, ""),
    "en": ("Most read", 8, ""),
}
_RE_PIU = re.compile(r"<!--piu-usate-->.*?<!--/piu-usate-->|<!--piu-usate:[a-z]+-->", re.S)  # blocco pieno o segnaposto


def _h1(u):
    f = SITO / (u if u.endswith(".html") else u + "index.html")
    m = re.search(r"<h1[^>]*>(.*?)</h1>", f.read_text(encoding="utf-8"), re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()  # già con le entità HTML: si riusa così


def blocco_piu_usate(sezione, urls, rel):
    titolo, quante, riga = TESTI_PIU_USATE[sezione]
    in_indice = set(urls)
    if sezione == "home":
        scelte = [u for u in sorted(VISITE, key=lambda u: -VISITE[u]) if u and u in in_indice][:quante]
    else:
        scelte = [u for u in sorted(VISITE, key=lambda u: -VISITE[u]) if u.startswith(sezione + "/") and u != sezione + "/" and u in in_indice][:quante]
    if len(scelte) < 5:
        raise SystemExit(f"più usate: la sezione {sezione} ha meno di 5 pagine con visite in dati/piu_usate.json")
    nomi = {c["slug"]: c["nome"] for c in citta}
    guide = [u for u in scelte if not u.startswith("citta/")]
    citta_ = [u for u in scelte if u.startswith("citta/")]
    lang = ' hreflang="en" lang="en"' if sezione == "home" else ""
    html_ = f'<!--piu-usate--><section class="piu-usate" aria-labelledby="piu-usate-t"><h2 id="piu-usate-t">{ic("ok")}{titolo}</h2>'
    voce = lambda u: f'<li><a href="{rel}{u}"{lang if u.startswith("en/") else ""}>{_h1(u)}</a></li>'
    # home: su telefono si vedono i primi 8 link, gli altri stanno in <details> (aperto nell'HTML: il JS lo chiude sotto 861px;
    # su schermo grande la riga «Altre pagine» non si vede e il blocco è tutto aperto)
    subito = guide[:8] if sezione == "home" else guide
    if subito:
        html_ += '<ul class="piu-lista">' + "".join(voce(u) for u in subito) + "</ul>"
    resto = ""
    if guide[len(subito):]:
        resto += '<ul class="piu-lista">' + "".join(voce(u) for u in guide[len(subito):]) + "</ul>"
    if citta_:
        resto += '<p class="piu-citta-t">Esame B1 città per città: date e sedi</p><div class="altre">' + "".join(
            f'<a href="{rel}{u}">Esame B1 {a_nome(nomi[u.split("/")[1]])}</a>' for u in citta_) + "</div>"
    if resto and sezione == "home":
        n = len(scelte) - len(subito)
        resto = f'<details class="piu-altre" open><summary>Altre {n} pagine: guide e città{ic("giu")}</summary>{resto}</details>'
    html_ += resto
    if riga:
        dal, al = (data_breve(x) for x in PIU_USATE["periodo"].split(" / "))
        html_ += f'<p class="small">{riga.format(dal=dal, al=al)}</p>'
    return html_ + "</section><!--/piu-usate-->"


def scrivi_piu_usate(urls):
    """Riempie i segnaposto (home e indici di sezione). Si ferma se un segnaposto manca o resta in una pagina."""
    for sezione, file in (("home", "index.html"), ("esempi", "esempi/index.html"), ("en", "en/index.html")):
        f = SITO / file
        t = f.read_text(encoding="utf-8")
        s_ = segnaposto_piu_usate(sezione)
        if t.count(s_) != 1:
            raise SystemExit(f"più usate: segnaposto {s_} assente o doppio in {file}")
        f.write_text(t.replace(s_, blocco_piu_usate(sezione, urls, "../" * file.count("/"))), encoding="utf-8")
    for f in SITO.rglob("*.html"):
        if "<!--piu-usate:" in f.read_text(encoding="utf-8"):
            raise SystemExit(f"più usate: segnaposto non riempito in {f.relative_to(SITO)}")


# lastmod vero per ogni URL della sitemap (stesso metodo di Visa Income, visaincome/genera.py «lastmod vero»).
# dati/lastmod.json tiene per ogni pagina la data dell'ultima modifica del contenuto e la sua impronta: titolo, descrizione, JSON-LD
# e <main>, senza il menu e il piè di pagina, senza i blocchi «più usate», senza i riquadri del libro (pubblicità nostra: spostarli
# non cambia il contenuto) e senza il testo dei conti alla rovescia («tra 8 giorni»), che cambia ogni giorno da solo.
# A ogni generazione: impronta uguale -> la data resta; diversa -> data di oggi. Pagina senza voce nel registro (prima volta, o
# pagina nuova): la data si ricava da git, cioè il giorno del commit da cui il contenuto della pagina è uguale a oggi; se la pagina
# è nuova o è cambiata adesso, oggi. Il vecchio indirizzo esameb1.netlify.app nel JSON-LD conta come quello nuovo.
REGISTRO_LASTMOD = DATI / "lastmod.json"
_RE_CONTA = re.compile(r'(<span class="conta)[^"]*("[^>]*>)[^<]*(</span>)')
_RE_LIBRO_PROPRIO = re.compile(r'<div class="libro-mini(?: libro-(?:dopo|sito)"[^>]*|")>.*?</a></div></div>|<section class="card libro libro-top" id="libro">.*?</section>'
                               r'|<aside class="libro-top".*?</aside>', re.S)  # i tre riquadri del nostro libro (libro_mini, riquadro_libro, libro_top)
_RE_LIBRO = re.compile(r'<div class="libro-mini(?: libro-(?:dopo|sito)"[^>]*|")>.*?</a></div></div>|<section class="card libro libro-top" id="libro">.*?</section>'
                       r'|<aside class="libro-top".*?</aside>|<section class="card pass" id="pass".*?</section>'
                       r'|<section class="card libro-cils" id="libro-cils".*?</section>'
                       r'|<a class="sede-tu".*?</a>', re.S)  # 27/11/2026: pulsante «Sei questa sede?» sulle schede delle pagine città


# Date di controllo («controllato il 23 novembre 2026», «letta il…», «checked on…», «verificat la…», «перевірено…»): rileggere una
# fonte senza che il dato cambi non è una modifica del contenuto (revisione indipendente del 25/11/2026): fuori dall'impronta.
# Restano nell'impronta le altre date: esami, scadenze, «aggiornata il» della fonte, «non erano ancora pubblicate il».
_MESI_IMPRONTA = ("gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|January|February|March|April|May|June|July|"
                  "August|September|October|November|December|ianuarie|februarie|martie|aprilie|mai|iunie|iulie|august|septembrie|octombrie|noiembrie|"
                  "decembrie|січня|лютого|березня|квітня|травня|червня|липня|серпня|вересня|жовтня|листопада|грудня")
# 26/11/2026: anche «Ultimo controllo dei dati: 23 novembre 2026» di /come-lavoriamo/ (prima la pagina cambiava data a ogni rilettura dei calendari).
_RE_CONTROLLO = re.compile(r"\b(lett[oaie]|controllat[oaie]|[Uu]ltimo controllo dei dati:|ultimo controllo|verificat[aeăi]?|checked|read|перевірено|прочитано)\s+"
                           r"(?:il\s+|l'|l&#x27;|la\s+|on\s+)?\d{1,2}°?\s+(?:" + _MESI_IMPRONTA + r")\s+\d{4}")


def impronta_contenuto(testo):
    import hashlib
    testo = _RE_CONTROLLO.sub(r"\1", _RE_LIBRO.sub("", _RE_PIU.sub("", testo)))
    testo = MON.senza_clic(testo)  # 28/11/2026: il contatore dei clic sui link di affiliazione è un attributo, non contenuto
    testo = _RE_CIT_DATA.sub("", testo)  # 27/11/2026: la data «Pagina aggiornata il» e dateModified sono la data del registro stesso
    testo = _RE_CONTA.sub(r"\1\2\3", testo).replace("https://esameb1.netlify.app", URL_SITO)
    tit = re.search(r"<title>(.*?)</title>", testo, re.S)
    des = re.search(r'<meta name="description" content="(.*?)">', testo, re.S)
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', testo, re.S)
    main = re.search(r"<main[^>]*>(.*?)</main>", testo, re.S)
    pezzi = [tit.group(1) if tit else "", des.group(1) if des else ""] + ld + [main.group(1) if main else ""]
    return hashlib.sha256(re.sub(r"\s+", "", "\n".join(pezzi)).encode("utf-8")).hexdigest()[:20]


def file_di(u):
    return SITO / (u if u.endswith(".html") else u + "index.html")


def data_da_git(u, impronta):
    """Data (AAAA-MM-GG) del commit da cui il contenuto della pagina è uguale a oggi, o None (pagina nuova o cambiata adesso)."""
    import subprocess
    file = file_di(u).relative_to(RADICE.parent).as_posix()
    repo = str(RADICE.parent)
    try:
        log = subprocess.run(["git", "-C", repo, "log", "--format=%H %cs", "--", file], capture_output=True, text=True, timeout=120).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    data = None
    for riga in log.split("\n"):
        if not riga.strip():
            continue
        h, giorno = riga.split()
        r = subprocess.run(["git", "-C", repo, "show", f"{h}:{file}"], capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or impronta_contenuto(r.stdout) != impronta:
            break
        data = giorno
    return data


def date_lastmod(urls):
    reg = json.loads(REGISTRO_LASTMOD.read_text(encoding="utf-8"))["pagine"] if REGISTRO_LASTMOD.exists() else {}
    oggi = OGGI.isoformat()
    nuovo = {}
    for u in urls:
        imp = impronta_contenuto(file_di(u).read_text(encoding="utf-8"))
        if u in reg and reg[u][1] == imp:
            giorno = reg[u][0]
        elif u not in reg:
            giorno = data_da_git(u, imp) or oggi
        else:
            giorno = oggi
        nuovo[u] = [giorno, imp]
    REGISTRO_LASTMOD.write_text(json.dumps({"_nota": "Scritto da genera.py: percorso -> [data dell'ultima modifica del contenuto, impronta]. Non modificare a mano.",
                                            "pagine": dict(sorted(nuovo.items()))}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    return {u: v[0] for u, v in nuovo.items()}


# Sitemap (25/11/2026): sitemap.xml è un indice; una sitemap per sezione con almeno MIN_SITEMAP_SEZ pagine, le altre in sitemap-altre.xml.
# Stesse pagine di prima, tutte e sole quelle in indice. sitemap-vecchi-indirizzi.xml è a parte: non sta nell'indice né in robots.txt.
MIN_SITEMAP_SEZ = 5
SITEMAP_ALTRE = "sitemap-altre.xml"
SITEMAP_VECCHI = "sitemap-vecchi-indirizzi.xml"
VECCHI_INDIRIZZI = json.loads((DATI / "vecchi_indirizzi.json").read_text(encoding="utf-8"))
_XMLNS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'


def scrivi_sitemap(urls, date_):
    sezione = lambda u: u.split("/")[0] if "/" in u else ""  # "citta/milano/" e "esempi/" -> la loro sezione; "privacy.html" e la home -> ""
    quante = {}
    for u in urls:
        quante[sezione(u)] = quante.get(sezione(u), 0) + 1
    gruppi = {}
    for u in urls:
        s_ = sezione(u)
        gruppi.setdefault(f"sitemap-{s_}.xml" if s_ and quante[s_] >= MIN_SITEMAP_SEZ else SITEMAP_ALTRE, []).append(u)
    if sorted(u for g in gruppi.values() for u in g) != sorted(urls) or len(set(urls)) != len(urls) or SITEMAP_VECCHI in gruppi:
        raise SystemExit("sitemap: le sitemap di sezione non contengono le stesse pagine dell'elenco")
    indice = ""
    for nome in sorted(gruppi, key=lambda n: (n == SITEMAP_ALTRE, n)):
        voci = "".join(f"<url><loc>{URL_SITO}/{u}</loc><lastmod>{date_[u]}</lastmod></url>" for u in gruppi[nome])
        (SITO / nome).write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset {_XMLNS}>{voci}</urlset>\n')
        indice += f"<sitemap><loc>{URL_SITO}/{nome}</loc><lastmod>{max(date_[u] for u in gruppi[nome])}</lastmod></sitemap>"
    (SITO / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex {_XMLNS}>{indice}</sitemapindex>\n')
    # vecchi indirizzi: solo quelli la cui pagina esiste oggi allo stesso percorso (il 301 del vecchio host porta lì e risponde 200)
    vivi = [p_ for p_ in VECCHI_INDIRIZZI["percorsi"] if file_di(p_).is_file()]
    voci = "".join(f'<url><loc>{VECCHI_INDIRIZZI["host"]}/{p_}</loc></url>' for p_ in vivi)
    (SITO / SITEMAP_VECCHI).write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset {_XMLNS}>{voci}</urlset>\n')


# ── 9/12/2026, indagine sul calo delle visite da Google, azione E3: in evidenza su home e pagine dei risultati (a) fino a quando
# ci si iscrive alle sessioni del prossimo mese d'esame e (b) quando aspettarsi il risultato delle sessioni appena fatte.
# Solo dati già nel sito: date e termini di dati/sessioni.json, tempi scritti dagli enti in dati/risultati.json; il conto
# «3 mesi» / «90 giorni lavorativi» è quello di genera_dopo.py (pagine /dopo-esame/) e la pagina dice che è un nostro conto.
# Niente date passate mostrate come future: tutto è scelto il giorno della generazione e ogni riga porta data-via, cioè il
# giorno dopo il quale il JS la toglie (esame fatto, termine passato, data attesa del risultato passata).
def sessioni_del_mese(prossime):
    """Le sessioni future del mese della prima sessione con le iscrizioni non ancora chiuse (o senza termine scritto dall'ente)."""
    p = next((s for s in prossime if not iscrizione_chiusa(s)), None)
    return [s for s in prossime if s["data"][:7] == p["data"][:7]] if p else []


def nome_mese(lista):
    x = d(lista[0]["data"])
    return f"{MESI[x.month - 1]} {x.year}"


def voci_iscrizioni_mese(lista):
    """[(giorno fino a cui la voce è vera, HTML)]: per ogni sessione del mese, ente, giorno e termine d'iscrizione come lo scrive
    l'ente. Con un termine ancora aperto la voce vale fino a quel giorno; senza termine (o già passato) fino al giorno dell'esame."""
    voci = []
    for s in lista:
        t = termine_iscrizione(s)
        aperto = bool(t) and d(t) >= OGGI
        if s.get("scadenza"):
            come = (f"iscrizioni entro {il(t)}{giorno_mese(t)}, termine nazionale" if aperto
                    else f"termine nazionale passato {il(t)}{giorno_mese(t)}: chiedi alla sede")
        elif t:
            come = (f"Roma Tre scrive: iscrizioni {dal_(s['iscrizioni_dal'])}{giorno_mese(s['iscrizioni_dal'])} {al_(t)}{giorno_mese(t)}" if aperto
                    else f"ultimo giorno scritto da Roma Tre passato {il(t)}{giorno_mese(t)}: chiedi al centro")
        else:
            come = "nessun termine nazionale, la scadenza la decide il centro"
        voci.append((t if aperto else s["data"], f'{eb(s["ente"])} esame <strong>{il(s["data"])}{giorno_mese(s["data"])}</strong>: {come}.'))
    return voci


def attese_risultati(sigle=None, giorni_noti=150, giorni_ignoti=100):
    """[(sessione, giorno atteso ISO o None)] delle sessioni già fatte di cui si aspetta il risultato: quelle con un tempo scritto
    dall'ente (CILS 3 mesi, CELI 90 giorni lavorativi, PLIDA date del calendario) finché il giorno atteso non è passato, le altre
    (ente che non scrive i tempi) per giorni_ignoti giorni. Stesso conto di genera_dopo.attesa()."""
    out = []
    for s in sorted(sessioni, key=lambda s: (s["data"], s["ente"]), reverse=True):  # prima la sessione più recente
        x = d(s["data"])
        fa = (OGGI - x).days
        if fa <= 0 or (sigle and s["ente"] not in sigle):
            continue
        if s["ente"] == "CILS":
            atteso = DP.piu_mesi(x, 3)
        elif s["ente"] == "CELI":
            atteso = DP.piu_lavorativi(x, 90)
        elif s.get("risultati_ordinari"):
            atteso = d(s["risultati_ordinari"])
        else:
            atteso = None
        if atteso and atteso >= OGGI and fa <= giorni_noti:
            out.append((s, atteso.isoformat()))
        elif atteso is None and fa <= giorni_ignoti:
            out.append((s, None))
    return out


def riga_attesa(s, atteso, rel, con_link=True):
    """Una riga «esame del … → risultato atteso intorno al …», con la regola dell'ente e il link alla guida dei risultati."""
    e = s["ente"]
    R = RISULTATI["enti"][e]
    testa = f'{eb(e)} <strong>Esame {escape(e)} {del_(s["data"])}{data_breve(s["data"])}</strong> – {escape(", ".join(s["esami"]))}: '
    link = f' <a href="{rel}{R["slug"]}/">Dove vedere i risultati {escape(e)}</a>.' if con_link else ""
    if e == "CILS":
        testo = (f'risultato atteso <strong>intorno {al_(atteso)}{data_breve(atteso)}</strong>. È il nostro conto sulla regola scritta '
                 f"dall'Università per Stranieri di Siena ({escape(R['tabella']['tempi'])}): il Centro CILS non pubblica una data per ogni sessione.")
    elif e == "CELI":
        testo = (f'risultato atteso <strong>intorno {al_(atteso)}{data_breve(atteso)} o più tardi</strong>. È il nostro conto di 90 giorni lavorativi '
                 f"dal giorno dell'esame; il Regolamento CELI li conta {escape(R['tabella']['tempi'].split('lavorativi ')[-1])}, quindi può servire più tempo.")
    elif atteso:
        testo = (f'risultati urgenti {il(s["risultati_urgenti"])}{data_breve(s["risultati_urgenti"])}, risultati ordinari '
                 f'<strong>{il(atteso)}{data_breve(atteso)}</strong>: date scritte nel calendario {escape(e)}.')
    else:
        testo = f"per questa sessione {escape(e)} non scrive la data dei risultati. Chiedi al centro dove hai fatto l'esame."
    via = atteso or (d(s["data"]) + timedelta(days=100)).isoformat()  # senza data attesa la riga resta 100 giorni dopo l'esame
    return f'<li data-via="{via}"><span>{testa}{testo}{link}</span></li>'


def in_evidenza(prossime, rel_ris, rel_iscr, rel_dopo, sigle=None, giorni_noti=150, giorni_ignoti=100, iscrizioni=True):
    """Blocco «in evidenza»: risultati attesi delle sessioni appena fatte e iscrizioni del prossimo mese d'esame. sigle: solo quegli enti.
    "" se non c'è niente da dire. Ogni riga ha il suo data-via; titolo, righe e fonti di ogni parte stanno in un contenitore con il
    data-via più lontano, e così tutta la scheda: quando l'ultima riga scade non restano titoli o fonti vuoti."""
    attese = attese_risultati(sigle, giorni_noti, giorni_ignoti)
    mese = [s for s in sessioni_del_mese(prossime) if not sigle or s["ente"] in sigle]
    if sigle and not mese and prossima_di(prossime, sigle):  # l'ente non ha sessioni in quel mese: la sua prossima
        mese = [prossima_di(prossime, sigle)]
    pezzi, vie = [], []
    if attese:
        fonti = []
        for e in ENTE:
            if any(s["ente"] == e for s, _ in attese):
                R = RISULTATI["enti"][e]
                f = R["fonti"][R["fonte_risposta"]]
                fonti.append(f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>')
        righe = [(s, riga_attesa(s, a, rel_ris, con_link=not sigle)) for s, a in attese]
        via_di = lambda r: re.search(r'data-via="([^"]+)"', r).group(1)
        prime, altre, visti = [], [], set()  # in vista l'ultima sessione di ogni ente, le precedenti dietro «Mostra»
        for s, r in righe:
            (altre if s["ente"] in visti else prime).append(r)
            visti.add(s["ente"])
        via = max(via_di(r) for _, r in righe)
        vie.append(via)
        prima = (f'<details data-via="{max(via_di(r) for r in altre)}"><summary>Mostra anche le sessioni precedenti ({len(altre)})</summary>'
                 f'<ul class="uff">{"".join(altre)}</ul></details>' if altre else "")
        pezzi.append(f'<div data-via="{via}"><h3 id="risultati-attesi">{ic("orologio")}Hai già fatto l\'esame? Quando aspettarsi il risultato</h3>'
                     f'<ul class="uff">{"".join(prime)}</ul>{prima}'
                     f'<p class="small">{ic("doc")} Fonti: {", ".join(fonti)}, lette il {data_breve(RISULTATI["verificato_il"])}. '
                     f'<a href="{rel_dopo}">Il conto per tutte le sessioni e cosa fare dopo il risultato</a>.</p></div>')
    if mese and (iscrizioni or not attese):  # 27/12/2026: in home le scadenze sono già in cima e nel calendario (iscrizioni=False)
        voci = voci_iscrizioni_mese(mese)
        via = max(v for v, _ in voci)
        vie.append(via)
        controllo = data_breve(min(s["verificato_il"] for s in mese))
        cal = ", ".join(dict.fromkeys(f'<a href="{escape(s["fonte"])}" rel="noopener">{escape(s["ente"])}</a>' for s in mese))
        pezzi.append(f'<div data-via="{via}"><h3 id="iscrizioni-adesso">{ic("cal")}{"Devi rifare o fare l\'esame?" if attese and sigle else "Devi ancora iscriverti?"} Le prossime sessioni</h3>'
                     f'<p><strong>Sessioni di {nome_mese(mese)}.</strong> Ogni sede può chiudere prima: chiedi conferma alla sede.</p>'
                     f'<ul class="uff">{"".join(f"""<li data-via="{v}"><span>{h}</span></li>""" for v, h in voci)}</ul>'
                     f'<p class="small">{ic("doc")} Fonti: calendari ufficiali {cal}, controllati il {controllo}. '
                     f'<a href="{rel_iscr}">{RIGA_ISCRIZIONE}</a>.</p></div>')
    return f'<section class="card" id="adesso" data-via="{max(vie)}">{"".join(pezzi)}</section>' if pezzi else ""


def in_evidenza_breve(prossime, sigla, rel_iscr):
    """25/12/2026 (/risultati/celi/, seconda revisione: troppo simile a /dopo-esame/celi/): il blocco «in evidenza» ridotto alle righe delle
    sessioni CELI. La regola dei 90 giorni lavorativi è nella risposta in alto e qui è detta una volta sola, non in ogni riga. Stessi data-via
    di in_evidenza(): ogni riga sparisce quando non è più vera, e con l'ultima tutto il blocco. Solo CELI (la frase «o più tardi» è sua)."""
    assert sigla == "CELI"
    R = RISULTATI["enti"][sigla]
    attese = attese_risultati([sigla])
    mese = [s for s in sessioni_del_mese(prossime) if s["ente"] == sigla]
    if not mese and prossima_di(prossime, [sigla]):
        mese = [prossima_di(prossime, [sigla])]
    righe = [(a, f'{eb(sigla)} Esame {del_(s["data"])}{data_breve(s["data"])} – {escape(", ".join(s["esami"]))}: risultato atteso '
                 f'<strong>intorno {al_(a)}{data_breve(a)} o più tardi</strong>.') for s, a in attese]
    righe += voci_iscrizioni_mese(mese)
    if not righe:
        return ""
    pezzi = []
    if attese:
        via = max(a for _, a in attese)
        f = R["fonti"][R["fonte_risposta"]]
        pezzi.append(f'<p data-via="{via}">Le date dei risultati sono un nostro conto di 90 giorni lavorativi dal giorno dell\'esame: il '
                     f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>, letto il {data_breve(RISULTATI["verificato_il"])}, li conta da quando le prove arrivano a Perugia: '
                     'il risultato può arrivare dopo la data scritta qui.</p>')
    pezzi.append(f'<ul class="uff">{"".join(f"""<li data-via="{v}"><span>{h}</span></li>""" for v, h in righe)}</ul>')
    if mese:
        pezzi.append(f'<p class="small" data-via="{max(v for v, _ in voci_iscrizioni_mese(mese))}">{ic("doc")} Fonti: calendari ufficiali '
                     f'<a href="{escape(mese[0]["fonte"])}" rel="noopener">{escape(sigla)}</a>, controllati il {data_breve(min(s["verificato_il"] for s in mese))}. '
                     f'<a href="{rel_iscr}">{RIGA_ISCRIZIONE}</a>.</p>')
    return (f'<section class="card" id="adesso" data-via="{max(v for v, _ in righe)}"><h2 id="quando">{ic("orologio")}Le ultime sessioni {escape(sigla)}: '
            f'risultato atteso e prossimo esame</h2>{"".join(pezzi)}</section>')


# ---------------------------------------------------------------- Blocchi «adesso» (14/12/2026)
# Cinque blocchi per le pagine che hanno perso più visite da Google, senza toccare indirizzi e titoli: /risultati/cils/ (l'ultima
# sessione fatta: quando esce il risultato e cosa fare), /ente/cils/ («CILS B1 e cittadinanza: quale certificato vale»),
# /citta/milano/ («a Milano adesso»), /esempi/cils/ e /esempi/cils-b1-standard/ («prepararsi per la prossima sessione»). Il calendario
# in inglese è in genera_en.py. Regole: ogni data d'esame o d'iscrizione viene da sessioni.json; ogni frase tra «» è copiata da una
# pagina ufficiale ed è in dati/adesso.json con fonte e giorno di lettura; le date attese dei risultati sono un conto nostro sulla
# regola dell'ente e la pagina lo dice. Nessun testo contiene la data di oggi (il lastmod non deve muoversi da un giorno all'altro):
# le righe con una data hanno data-via, come nel resto del sito.
ADESSO = json.loads((DATI / "adesso.json").read_text(encoding="utf-8"))
B1C, B1S = "CILS B1 Cittadinanza", "CILS B1 standard"
CITTA_ADESSO = ("milano",)  # pagine città con il blocco «a X adesso» (stessa tupla in verifica.py)


def db(iso):
    """data_breve() con «1°» per il primo del mese (solo nei blocchi «adesso»)."""
    x = data_breve(iso)
    return "1° " + x[2:] if d(iso).day == 1 else x


def gm(iso):
    x = giorno_mese(iso)
    return "1° " + x[2:] if d(iso).day == 1 else x


def finestra(s, anno=True):
    """«dal 4 al 21 gennaio 2027» (stesso mese) o «dal 23 marzo al 29 aprile 2027»."""
    a, z = s["iscrizioni_dal"], s["iscrizioni_al"]
    fine = db(z) if anno else gm(z)
    return f"{dal_(a)}{d(a).day} {al_(z)}{fine}" if a[:7] == z[:7] else f"{dal_(a)}{gm(a)} {al_(z)}{fine}"


def cit(k):
    """Frase copiata da una pagina ufficiale (dati/adesso.json), tra «»."""
    return "«" + escape(ADESSO["citazioni"][k]["testo"]) + "»"


def fonte_adesso(*chiavi):
    link = " · ".join(f'<a href="{escape(ADESSO["fonti"][k]["url"])}" rel="noopener">{escape(ADESSO["fonti"][k]["nome"])}</a>' for k in chiavi)
    una = len(chiavi) == 1
    return f'<div class="fonte">{ic("doc")}<span>{"Fonte" if una else "Fonti"}: {link} · {"letta" if una else "lette"} {il_data(ADESSO["letto_il"])}</span></div>'


def controlla_adesso():
    """Le date CILS 2027 lette sulla pagina ufficiale (dati/adesso.json) devono essere quelle di sessioni.json: se no, ci si ferma."""
    a = ADESSO["date_cils_2027"]
    cils = [s for s in sessioni if s["ente"] == "CILS" and s["data"].startswith("2027")]
    if (sorted(s["data"] for s in cils if B1C in s["esami"]) != a["B1 C"] or sorted(s["data"] for s in cils if B1S in s["esami"]) != a["B1 standard"]
            or {s["data"]: s["scadenza"] for s in cils} != a["scadenze"]):
        raise SystemExit("adesso.json: le date CILS 2027 lette sulla pagina ufficiale non sono quelle di sessioni.json")


def atteso_di(s):
    """Giorno atteso del risultato di una sessione, con la stessa regola di attese_risultati(): (date o None, come dirlo)."""
    x = d(s["data"])
    if s["ente"] == "CILS":
        a = DP.piu_mesi(x, 3)
        return a, f"intorno {al_(a.isoformat())}{db(a.isoformat())} (conto nostro: circa 3 mesi dopo l'esame)"
    if s["ente"] == "CELI":
        a = DP.piu_lavorativi(x, 90)
        return a, f"intorno {al_(a.isoformat())}{db(a.isoformat())} o più tardi (conto nostro: 90 giorni lavorativi)"
    if s.get("risultati_ordinari"):
        return d(s["risultati_ordinari"]), (f"urgenti {il(s['risultati_urgenti'])}{db(s['risultati_urgenti'])}, ordinari "
                                            f"{il(s['risultati_ordinari'])}{db(s['risultati_ordinari'])} (date del calendario PLIDA)")
    return None, f"{escape(s['ente'])} non scrive i tempi: chiedi al centro"


def iscrizione_breve(s):
    """Come ci si iscrive a una sessione, in poche parole, con le date scritte dall'ente. Un termine ancora aperto sta in un
    data-chiude: dal giorno dopo il JS toglie la frase e scrive «termine passato: chiedi alla sede», anche senza rigenerare."""
    t = termine_iscrizione(s)
    if s.get("scadenza"):
        return (f'<span data-chiude="{t}"><span data-prima>entro <strong>{il(t)}{db(t)}</strong> (termine nazionale: la sede può chiudere prima)</span><span class="conta"></span></span>'
                if d(t) >= OGGI else f"termine nazionale passato {il(t)}{db(t)}: chiedi alla sede")
    if t:
        return (f'<span data-chiude="{t}"><span data-prima><strong>{finestra(s)}</strong>, secondo Roma Tre</span><span class="conta"></span></span>'
                if d(t) >= OGGI else f"ultimo giorno scritto da Roma Tre passato {il(t)}{db(t)}: chiedi al centro")
    return "nessun termine nazionale: la scadenza la decide il centro, chiedila subito"


def cils_in_attesa():
    """Sessioni CILS già fatte con il risultato atteso (esame + 3 mesi) non ancora passato: [(sessione, giorno atteso)], prima la più recente."""
    return [(s, d(a)) for s, a in attese_risultati(["CILS"]) if a]


def sessioni_b1c(prossime):
    return [x for x in prossime if x["ente"] == "CILS" and B1C in x["esami"]]


def dopo_sessione_cils(prossime):
    """/risultati/cils/: per l'ultima sessione CILS fatta, quando è atteso il risultato, le scadenze che cadono prima e dopo quel giorno,
    cosa preparare, cosa fare se l'esame è superato o no. Restituisce (HTML, domande in più per la pagina); ("", []) se non c'è attesa."""
    att = cils_in_attesa()
    if not att:
        return "", []
    s, atteso = att[0]
    a_iso = atteso.isoformat()
    futuri = sessioni_b1c(prossime)
    prima = [x for x in futuri if d(x["scadenza"]) < atteso]            # l'iscrizione chiude prima del risultato atteso
    utile = next((x for x in futuri if d(x["scadenza"]) >= atteso), None)  # la prima a cui ci si iscrive conoscendo l'esito
    via_sezione = (atteso + timedelta(days=30)).isoformat()  # il risultato può tardare: la sezione resta 30 giorni oltre il giorno atteso
    righe = []
    for x in prima:
        chiusa = d(x["scadenza"]) < OGGI
        righe.append((x["scadenza"] if not chiusa else x["data"],
                      f'<td data-l="Quando">{"termine passato " + il(x["scadenza"]) if chiusa else ""}<strong>{db(x["scadenza"])}</strong></td>'
                      f'<td data-l="Cosa succede">{"Ha chiuso" if chiusa else "Chiude"} l\'iscrizione alla sessione CILS {del_(x["data"])}{db(x["data"])} (termine nazionale)</td>'
                      f'<td data-l="Per te">È prima del risultato atteso: chi si iscrive a questa sessione lo fa senza conoscere l\'esito {del_(s["data"])}{gm(s["data"])}.</td>'))
    righe.append((a_iso, f'<td data-l="Quando"><strong>intorno {al_(a_iso)}{db(a_iso)}</strong></td>'
                         f'<td data-l="Cosa succede">Risultato atteso dell\'esame {del_(s["data"])}{db(s["data"])}</td>'
                         '<td data-l="Per te">Conto nostro sulla regola dei «circa 3 mesi»: non è una data scritta dall\'università.</td>'))
    if utile:
        margine = (d(utile["scadenza"]) - atteso).days
        righe.append((utile["scadenza"], f'<td data-l="Quando"><strong>{db(utile["scadenza"])}</strong></td>'
                      f'<td data-l="Cosa succede">Chiude l\'iscrizione alla sessione CILS {del_(utile["data"])}{db(utile["data"])} (termine nazionale)</td>'
                      f'<td data-l="Per te">{"È lo stesso giorno del risultato atteso" if margine == 0 else f"{margine} {'giorno' if margine == 1 else 'giorni'} dopo il risultato atteso"}: '
                      "è la prima sessione a cui puoi iscriverti dopo aver visto l'esito. Se il risultato tarda, chiedi alla sede fino a quando accetta l'iscrizione.</td>"))
    tabella = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Quando</th><th scope="col">Cosa succede</th>'
               '<th scope="col">Cosa vuol dire per te</th></tr></thead><tbody>'
               + "".join(f'<tr data-via="{v}">{r}</tr>' for v, r in righe) + "</tbody></table></div>")
    campi = ADESSO["campi_modulo"]
    rifare = "".join(
        f'<li data-via="{x["data"]}">{ic("cal")}<span><strong>{db(x["data"])}</strong>: iscrizioni {iscrizione_breve(x)}.'
        f'{f""" <span data-via="{x["scadenza"]}">L\'iscrizione chiude prima del risultato atteso.</span>""" if x in prima and d(x["scadenza"]) >= OGGI else ""}'
        f'{" È la prima sessione dopo il risultato atteso." if x is utile else ""}</span></li>' for x in futuri[:3])
    mese = [x for x in sessioni_del_mese(prossime) if x["ente"] != "CILS"]
    altri_enti = ""
    if mese:
        altri_enti = (f'<div data-via="{max(x["data"] for x in mese)}"><p><strong>Gli altri enti, a {nome_mese(mese)}.</strong> Il B1 si può fare anche con un altro ente: '
                      'sono esami diversi, con altre prove e altri tempi per il risultato.</p>'
                      f'<ul class="uff">{"".join(f"""<li data-via="{x["data"]}"><span>{eb(x["ente"])} esame <strong>{il(x["data"])}{gm(x["data"])}</strong>: iscrizioni {iscrizione_breve(x)}.</span></li>""" for x in mese)}</ul>'
                      f'<p class="small"><a href="../../esempi/confronto/">I 4 esami a confronto</a> · <a href="../../iscrizione/">{RIGA_ISCRIZIONE}</a></p></div>')
    html = f"""<section class="ris-sez" id="ultima-sessione" data-via="{via_sezione}">
<h2>{ic("orologio")}Esame CILS {del_(s["data"])}{db(s["data"])}: quando esce il risultato e cosa fare intanto</h2>
<p>L'Università per Stranieri di Siena non pubblica una data dei risultati per ogni sessione. Sulla pagina ufficiale scrive solo la regola: {cit("tre_mesi")}
Il giorno atteso nella tabella è un conto nostro (<a href="#risultati-attesi">vedi sopra</a>).</p>
{tabella}
<h3 id="prepara">Cosa preparare prima che esca</h3>
<ol class="passi">
<li><div><strong>Il numero di matricola e la data di nascita</strong><p>Il modulo ufficiale ha tre campi: «{escape(campi[0])}», «{escape(campi[1])}» e una piccola somma di controllo («{escape(campi[2])}»). Nome, cognome e password non servono. Se non trovi la matricola, la pagina ufficiale non dice come recuperarla: chiedila alla sede dove hai fatto l'esame.</p></div></li>
<li><div><strong>Se il risultato non compare, non è una bocciatura</strong><p>Con matricola e data di nascita giuste e nessun risultato, la pagina ufficiale scrive che {cit("non_valutato")}. Riprova nei giorni dopo.</p></div></li>
<li><div><strong>Segna il giorno in cui esce</strong><p>Da quel giorno parte un termine: per vedere le tue prove devi scrivere al Centro CILS {cit("prove_30")}.</p></div></li>
</ol>
<h3 id="superato">Se hai superato l'esame</h3>
<ul class="uff">
<li>{ic("doc")}<span><strong>Il certificato.</strong> Le FAQ del Centro CILS scrivono che dalla pagina del risultato {cit("scarica")} Per quello di carta: {cit("ritiro")}</span></li>
<li>{ic("ok")}<span><strong>La scadenza.</strong> Alla domanda se il certificato ha una scadenza, le FAQ rispondono: {cit("scadenza")}</span></li>
<li>{ic("scudo")}<span><strong>Per la cittadinanza.</strong> Nella domanda online il Ministero dell'Interno chiede di allegare la {cit("ministero_b1")}. Il certificato del CILS B1 Cittadinanza è questo documento. Vedi:
<a href="../../cittadinanza/">come si fa la domanda di cittadinanza, Prefettura per Prefettura</a> · <a href="../../dopo-esame/cils/">il certificato CILS, con le frasi dell'ente</a>.</span></li>
</ul>
<h3 id="rifare">Se non hai superato l'esame</h3>
<p>Nel B1 Cittadinanza non si recupera una sola parte. La pagina ufficiale scrive: {cit("capitalizzazione")} Si paga di nuovo la tassa: {cit("tassa")}
Per la sede di Siena l'università scrive anche: {cit("rimborso")} Nelle altre sedi chiedi alla sede.</p>
<p><strong>Le prossime sessioni del CILS B1 Cittadinanza:</strong></p>
<ul class="uff">{rifare}</ul>
{altri_enti}
{fonte_adesso("risultati", "modulo", "faq", "b1c", "siena", "ministero")}
<p class="small">{ic("cal")} Date d'esame e termini d'iscrizione: <a href="{escape(futuri[0]["fonte"]) if futuri else escape(ENTE["CILS"]["pagina_date"])}" rel="noopener">calendario ufficiale CILS</a>{", controllato " + il_data(max(x["verificato_il"] for x in futuri)) if futuri else ""}.</p>
</section>"""
    faq = [(f"Quando escono i risultati CILS {del_(s['data'])}{db(s['data'])}?",
            "L'Università per Stranieri di Siena non pubblica una data per ogni sessione: scrive che i risultati sono disponibili dopo circa 3 mesi "
            f"e che non fa valutazioni anticipate. Per l'esame {del_(s['data'])}{db(s['data'])} il conto porta intorno {al_(a_iso)}{db(a_iso)}: "
            "è un conto nostro, non una data ufficiale.")]
    if utile:
        chiuse = [x for x in prima if d(x["scadenza"]) >= OGGI]
        prima_frase = (f"Il termine nazionale d'iscrizione alla sessione {del_(chiuse[0]['data'])}{db(chiuse[0]['data'])} cade prima del risultato atteso "
                       f"(intorno {al_(a_iso)}{db(a_iso)}). " if chiuse else "")
        faq.append((f"Se non supero l'esame CILS {del_(s['data'])}{gm(s['data'])}, a quale sessione posso iscrivermi?",
                    f"{prima_frase}La prima sessione del CILS B1 Cittadinanza con il termine nazionale d'iscrizione dopo il risultato atteso è quella "
                    f"{del_(utile['data'])}{db(utile['data'])}. Le date e i termini sono nella tabella di questa pagina; la sede può chiudere prima."))
    return html, faq


def cils_cittadinanza(prossime):
    """/ente/cils/: quale certificato CILS vale per la cittadinanza, i due esami B1 a confronto con le date di sessioni.json."""
    c_, s_ = sessioni_b1c(prossime), [x for x in prossime if x["ente"] == "CILS" and B1S in x["esami"]]
    if not c_:
        return ""
    t = RISULTATI["enti"]["CILS"]["tabella"]["ripeti"]
    rip_c, rip_s = [x.split(": ", 1)[1].rstrip(".") for x in t.split(". ", 1)]  # «B1 Cittadinanza: … . B1 standard: …»
    prove = ES["CILS"]["prove"]

    def elenco_date(lista):
        return ", ".join(f'<span data-via="{x["data"]}">{gm(x["data"])}</span>' for x in lista) + f" {anni(lista)}"

    def prossima(lista):
        x = lista[0]
        return f'<strong>{db(x["data"])}</strong>: iscrizioni {iscrizione_breve(x)}'

    def atteso(lista):  # 27/12/2026: senza «(conto nostro…)» in ogni cella: lo dice una volta la nota sotto il blocco
        return atteso_di(lista[0])[1].split(" (")[0]

    righe = [
        ("Sessioni in calendario", f"{len(c_)}: {elenco_date(c_)}", f"{len(s_)}: {elenco_date(s_)}" if s_ else "nessuna nel calendario pubblicato"),
        ("Prossima sessione", prossima(c_), prossima(s_) if s_ else "—"),
        ("Tassa d'esame", f'{ENTE["CILS"]["prezzo_eur"]} €, uguale in ogni sede. {cit("tassa")}', "Non c'è una tassa unica scritta dall'università: chiedi il prezzo alla sede"),
        ("Prove", f'{len(prove)} abilità ({", ".join(p["nome"].lower() for p in prove)}), {prove[0]["punti"]} punti l\'una; {escape(ENTE["CILS"]["fatti"]["durata"]["prove"]["totale"])}',
         'Una prova in più: la grammatica («analisi delle strutture di comunicazione») è separata dalla lettura. <a href="../../esempi/cils-b1-standard/#differenze">Tutte le differenze</a>'),
        ("Se non superi una parte", escape(rip_c[0].upper() + rip_c[1:]), escape(rip_s[0].upper() + rip_s[1:])),
        ("Quando arriva il risultato", "; ".join(f'esame {del_(x["data"])}{gm(x["data"])}: {atteso_di(x)[1].split(" (")[0]}' for x in c_[:2]),
         f'esame {del_(s_[0]["data"])}{gm(s_[0]["data"])}: {atteso(s_)}' if s_ else "—"),
    ]
    tab = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Cosa</th><th scope="col">CILS B1 Cittadinanza (B1 C)</th>'
           '<th scope="col">CILS B1 standard</th></tr></thead><tbody>'
           + "".join(f'<tr><td><strong>{a}</strong></td><td data-l="B1 Cittadinanza">{b}</td><td data-l="B1 standard">{c}</td></tr>' for a, b, c in righe)
           + "</tbody></table></div>")
    return f"""<section class="ris-sez" id="cittadinanza">
<h2>{ic("scudo")}CILS B1 e cittadinanza: quale certificato vale</h2>
<p>Per la domanda di cittadinanza il Ministero dell'Interno chiede una {cit("ministero_b1")}. Il Centro CILS ha due esami di livello B1 e dice quale scegliere:
{cit("b1c")}. «B1 C» è il CILS B1 Cittadinanza. Anche il CILS B1 standard è un certificato di livello B1: nelle sue FAQ il Centro CILS scrive {cit("livello_b1")}.</p>
{tab}
<ul class="uff">
<li>{ic("ok")}<span><strong>Ti serve solo per la cittadinanza?</strong> Il B1 Cittadinanza ha più sessioni ({len(c_)} contro {len(s_)}), una tassa uguale in ogni sede e un esame con una prova in meno. Ma se non superi una parte, lo rifai tutto.</span></li>
<li>{ic("info")}<span><strong>Forse non ti serve l'esame.</strong> <a href="../../esonero-test-italiano/">Chi è esonerato dal B1</a> · hai già un B1 di un altro ente? <a href="../../esempi/confronto/">I 4 esami a confronto</a>.</span></li>
</ul>
{fonte_adesso("ministero", "siena", "faq", "b1c", "date2027")}
<p class="small">{ic("cal")} Date e termini d'iscrizione: <a href="{escape(c_[0]["fonte"])}" rel="noopener">calendario ufficiale CILS</a>, controllato {il_data(max(x["verificato_il"] for x in c_))}. Le date attese dei risultati sono un conto nostro sulla regola dei «circa 3 mesi»: il Centro CILS non fa valutazioni anticipate.</p>
</section>"""


def adesso_citta(c, locali, mie, in_citta):
    """«Esame B1 a X: cosa fare adesso»: per ogni ente con sedi qui la prossima sessione, l'iscrizione, quante sedi in città e fuori,
    quando è atteso il risultato; poi come scegliere la sede e le scadenze in ordine. Solo dati di sedi.json e sessioni.json."""
    if c["slug"] not in CITTA_ADESSO:
        return ""
    righe, scad = [], []
    for e in [x for x in ENTE if any(z["ente"] == x for z in mie)]:
        s = next((x for x in locali if x["ente"] == e), None)
        if not s:
            continue
        dentro = [z for z in in_citta if z["ente"] == e]
        fuori = sorted({z["citta"] for z in mie if z["ente"] == e and z not in in_citta})
        n_fuori = sum(1 for z in mie if z["ente"] == e) - len(dentro)
        dove = f"{len(dentro)} {a_(c)}" if dentro else f"nessuna {a_(c)}"
        if n_fuori:
            dove += f", {n_fuori} in provincia" + (f", in {len(fuori)} comuni" if len(fuori) > 1 else "") + f" ({', '.join(escape(x) for x in fuori)})"
        righe.append((s["data"], f'<tr data-via="{s["data"]}"><td>{eb(e)}<strong>{escape(nome_esame(s))}</strong></td>'
                      f'<td data-l="Prossimo esame"><strong>{db(s["data"])}</strong></td><td data-l="Iscrizione">{iscrizione_breve(s)}</td>'
                      f'<td data-l="Sedi"><a href="#sedi-{SLUG_ENTE[e]}">{dove}</a></td><td data-l="Risultato atteso">{atteso_di(s)[1]}</td></tr>'))
        t = termine_iscrizione(s)
        if t and d(t) >= OGGI:
            scad.append((t, e, s))
    righe.sort()
    scad.sort(key=lambda x: (x[0], x[2]["data"]))
    if not righe:
        return ""
    tab = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Prossimo esame</th><th scope="col">Iscrizione</th>'
           '<th scope="col">Sedi</th><th scope="col">Risultato atteso</th></tr></thead><tbody>' + "".join(r for _, r in righe) + "</tbody></table></div>")
    enti_qui = [e for e in ENTE if any(z["ente"] == e for z in mie)]
    citt = [e for e in enti_qui if any(x["ente"] == e and x["tipo"] == "cittadinanza" for x in locali)]
    senza_termine = [e for e in enti_qui if not any(termine_iscrizione(x) for x in locali if x["ente"] == e)]
    passi = [f'<li><div><strong>Scegli l\'esame e scrivi a due o tre sedi</strong><p>Gli elenchi ufficiali non dicono quali sessioni fa ogni sede. Chiedi tre cose: '
             'se fa la data che ti interessa, qual è il suo ultimo giorno per iscriverti e quanto paghi in tutto. '
             + (f'<a href="#iscriversi">Cosa serve per iscriversi {a_(c)}, ente per ente</a>.' if c["slug"] in GUIDA_CITTA else "") + "</p></div></li>"]
    # 27/12/2026 (revisione della fase 1): i giorni dei termini stanno una volta sola, nella tabella qui sopra; qui il passo senza date
    if scad:
        passi.append(f'<li data-via="{max(t for t, _, _ in scad)}"><div><strong>Iscriviti entro il termine del tuo ente</strong><p>I giorni sono nella tabella qui sopra: '
                     'per CILS e CELI è il termine nazionale, per CERT.IT sono i giorni scritti da Roma Tre. La sede può chiudere prima: vale la data che ti scrive la sede.</p></div></li>')
    if senza_termine:
        passi.append(f'<li><div><strong>{elenco_e(senza_termine)}: chiedi la scadenza al centro</strong><p>Non c\'è un termine nazionale: ogni centro decide il suo ultimo giorno.</p></div></li>')
    scegli = [f'<li>{ic("ok")}<span><strong>Parti dall\'esame, non dalla sede.</strong> '
              + (f'{elenco_e(citt)} {"hanno" if len(citt) > 1 else "ha"} un esame fatto apposta per la cittadinanza; ' if citt else "")
              + 'gli altri sono B1 generali, che valgono lo stesso. <a href="../../esempi/confronto/">I 4 esami a confronto</a>.</span></li>']
    if scad:
        ordine = ", poi ".join(f'<span data-via="{t}">{escape(e)}</span>' for t, e, _ in scad[:4])
        scegli.append(f'<li>{ic("orologio")}<span><strong>Guarda la scadenza prima della distanza.</strong> <span data-via="{scad[0][0]}">Le iscrizioni chiudono in quest\'ordine: '
                      f'{ordine} (i giorni sono nella tabella).</span> Una sede comoda con le iscrizioni chiuse non ti serve.</span></li>')
    # 27/12/2026 (seconda revisione): a Milano il prezzo sta una volta sola, nella sezione «Quanto costa a Milano» della guida locale
    if not guida_con_costo(c):
        scegli.append(f'<li>{ic("euro")}<span><strong>Il prezzo.</strong> {frase_costi(enti_qui)} <a href="../../costo/">Quanto costa l\'esame B1</a>.</span></li>')
    controllo = max(s["verificato_il"] for s in locali)
    sedi_v = max(z["verificato_il"] for z in mie)
    return f"""<section id="adesso-citta">
<h2>{ic("orologio")}Esame B1 {a_(c)}: cosa fare adesso</h2>
<p>Le prossime sessioni dei {len(righe)} enti con sedi {a_(c)} e provincia, con l'iscrizione, il numero di sedi e il giorno in cui è atteso il risultato.</p>
{tab}
<h3>Come scegliere fra le {len(mie)} sedi</h3>
<ul class="uff">{"".join(scegli)}</ul>
<h3>Le cose da fare, in ordine</h3>
<ol class="passi">{"".join(passi)}</ol>
<p class="small">{ic("doc")} Date e iscrizioni dai calendari ufficiali degli enti: {controlli_calendari(locali)}; sedi dagli elenchi ufficiali, riletti {il_data(sedi_v)}.
I giorni attesi dei risultati sono un conto nostro sulle regole scritte dagli enti: <a href="../../risultati/">risultati, ente per ente</a>.</p>
</section>"""


def prepararsi_cils(prossime, standard=False):
    """/esempi/cils/ e /esempi/cils-b1-standard/: la prossima sessione dell'esame della pagina, il termine d'iscrizione e da cosa cominciare."""
    c_, s_ = sessioni_b1c(prossime), [x for x in prossime if x["ente"] == "CILS" and B1S in x["esami"]]
    mia = s_ if standard else c_
    if not mia:
        return ""
    x = mia[0]
    giorni = (d(x["data"]) - d(x["scadenza"])).days
    fonte = (f'<p class="small">{ic("cal")} Date e termini: <a href="{escape(x["fonte"])}" rel="noopener">calendario ufficiale CILS</a>, controllato {il_data(x["verificato_il"])}. '
             f'<a href="../../ente/cils/">Tutte le date, il costo e le sedi CILS</a>.</p>')
    testa = (f'<p>La prossima sessione del {B1S if standard else B1C} è <strong>{GIORNI[d(x["data"]).weekday()]} {db(x["data"])}</strong>. Ti iscrivi presso la sede '
             f'{iscrizione_breve(x)}.'
             + (f' <span data-via="{x["scadenza"]}">Fra l\'ultimo giorno d\'iscrizione e l\'esame ci sono {giorni} giorni: comincia a esercitarti prima di iscriverti.</span>' if d(x["scadenza"]) >= OGGI else "")
             + "</p>")
    if standard:
        prima_c = [z for z in c_ if z["data"] < x["data"]]
        solo_c = (f'<p class="ris-nota" data-via="{prima_c[-1]["data"]}"><strong>Attenzione alle date.</strong> Nel calendario {x["data"][:4]} il B1 standard ha {len(s_)} '
                  f'{"sessione" if len(s_) == 1 else "sessioni"} ({", ".join(gm(z["data"]) for z in s_)}). '
                  f'Prima ci sono {len(prima_c)} sessioni del solo B1 Cittadinanza: {", ".join(gm(z["data"]) + (f"""<span data-via="{z["scadenza"]}"> (iscrizioni entro {il(z["scadenza"])}{gm(z["scadenza"])})</span>""" if d(z["scadenza"]) >= OGGI else "") for z in prima_c)}. '
                  'Se il certificato ti serve per la cittadinanza e vuoi fare l\'esame prima, l\'esempio giusto è l\'altro: '
                  '<a href="../cils/#prossima-sessione">prepararsi al CILS B1 Cittadinanza</a>.</p>' if prima_c else "")
        passi = ("<li><div><strong>La prova di grammatica</strong><p>L'analisi delle strutture di comunicazione dura 1 ora ed è una prova a parte: nel B1 Cittadinanza non c'è. "
                 "Falla per prima e correggila con le soluzioni.</p></div></li>"
                 "<li><div><strong>I due testi scritti</strong><p>Hai 1 ora e 10 minuti per due testi, non per uno. Scrivili tutti e due di seguito, con l'orologio.</p></div></li>"
                 "<li><div><strong>Ascolto e lettura</strong><p>Fai partire l'MP3 senza fermarlo, poi la lettura in 50 minuti. Ogni abilità si supera da sola: "
                 'guarda i punti nella tabella <a href="#differenze">B1 standard e B1 Cittadinanza</a>.</p></div></li>')
        titolo = f"Prepararsi per il CILS B1 standard {del_(x['data'])}{db(x['data'])}"
        return f"""<section class="ris-sez" id="prossima-sessione" data-via="{x["data"]}">
<h2>{ic("cal")}{titolo}</h2>
{testa}{solo_c}
<p><strong>Da cosa cominciare</strong>, con i file qui sotto:</p>
<ol class="passi">{passi}</ol>
{fonte}
</section>"""
    p = {z["nome"]: z for z in ES["CILS"]["prove"]}
    cr = dict(ES["CILS"]["scrittura"]["criteri"])
    sc = ES["CILS"]["scrittura"]["compiti"][0]
    passi = (f'<li><div><strong>Ascolto e lettura, con le chiavi</strong><p>Sono le due prove che puoi correggere da solo: ascolto ({escape(p["Ascolto"]["tempo"])}) e lettura con la grammatica '
             f'({escape(p["Lettura e grammatica"]["tempo"])}). Falle con il tempo, poi conta le risposte giuste con le <a href="#file">Chiavi</a>: ogni abilità vale al massimo {p["Ascolto"]["punti"]} punti.</p></div></li>'
             "<li><div><strong>Poi l'abilità più debole</strong><p>In questo esame serve la sufficienza in ogni abilità e non si recupera una parte sola: "
             f'{cit("capitalizzazione")} Il tempo va alla prova in cui hai fatto meno punti, non a quella che ti riesce meglio.</p></div></li>'
             f'<li><div><strong>Scrittura e orale, che nessun file corregge</strong><p>Scrivi un\'email da {sc["min"]} a {sc["max"]} parole in {escape(p["Scrittura"]["tempo"])}: la grammatica vale '
             f'{escape(cr["Correttezza morfosintattica (grammatica)"])} su {p["Scrittura"]["punti"]}, quindi rileggi i verbi prima di consegnare. Per l\'orale prepara {escape(p["Orale"]["cosa"].split(" partendo")[0].lower())} '
             'e registrati con il telefono: all\'esame l\'orale è registrato e valutato a Siena. '
             '<a href="../prova-scritta/#cils">La prova scritta CILS</a> · <a href="../prova-orale/">la prova orale</a> · <a href="../simulazione/">simulazione con il cronometro</a>.</p></div></li>')
    return f"""<section class="ris-sez" id="prossima-sessione" data-via="{x["data"]}">
<h2>{ic("cal")}Prepararsi per il CILS B1 Cittadinanza {del_(x["data"])}{db(x["data"])}</h2>
{testa}
<p><strong>Da cosa cominciare</strong>, con i file qui sotto:</p>
<ol class="passi">{passi}</ol>
{fonte_adesso("b1c", "valutazione")}
{fonte}
</section>"""


def scadenze_home(prossime):
    """27/12/2026 (piano di recupero 5.1): in cima alla home, prima del calendario, il prossimo termine d'iscrizione di ogni ente, come lo
    scrive l'ente (termine nazionale CILS e CELI, giorni scritti da Roma Tre per CERT.IT, nessun termine per PLIDA). Ogni voce ha il suo
    data-via (il termine, o il giorno dell'esame se non c'è un termine aperto): il JS la toglie quando passa."""
    voci = []
    for e in ENTE:
        sue = [s for s in prossime if s["ente"] == e]
        if not sue:
            continue
        aperta = next((s for s in sue if termine_iscrizione(s) and d(termine_iscrizione(s)) >= OGGI), None)
        s = aperta or sue[0]
        t = termine_iscrizione(s)
        esame = f"esame {del_(s['data'])}{giorno_mese(s['data'])}"
        if aperta and s.get("scadenza"):
            testo, via = f"iscrizioni entro <strong>{il(t)}{giorno_mese(t)}</strong>, per l'{esame}.", t
        elif aperta:
            inizio = str(d(s['iscrizioni_dal']).day) if s['iscrizioni_dal'][:7] == t[:7] else giorno_mese(s['iscrizioni_dal'])
            testo, via = (f"iscrizioni <strong>{dal_(s['iscrizioni_dal'])}{inizio} {al_(t)}{giorno_mese(t)}</strong>, "
                          f"per l'{esame} (giorni scritti da Roma Tre).", t)
        else:
            testo, via = f"il termine lo decide ogni centro; prossimo esame: {giorno_mese(s['data'])}.", s["data"]
        voci.append((via, f'<li data-via="{via}">{eb(e)} <span>{testo}</span></li>'))
    if not voci:
        return ""
    righe = "".join(h for _, h in sorted(voci))
    return (f'<div class="scad-home"><p style="margin:14px 0 6px"><strong>{ic("orologio")}Prossime scadenze d\'iscrizione</strong></p>'
            f'<ul class="uff">{righe}</ul><p class="small" style="margin:4px 0 0">La sede può chiudere prima: chiedi conferma. '
            f'<a href="iscrizione/">Le scadenze a confronto</a>.</p></div>')


def aggiornamenti_home():
    """27/12/2026 (piano di recupero 5.1): «Aggiornamenti», solo dai giorni scritti nei dati (nessuna voce scritta a mano): l'ultima
    rilettura di ogni calendario (dati/sessioni.json, verificato_il delle sessioni future), degli elenchi delle sedi (dati/sedi.json),
    delle pagine delle Prefetture (dati/prefetture.json) e gli avvisi delle sedi (dati/avvisi_sedi.json). Le 5 voci più recenti."""
    future = [s for s in sessioni if d(s["data"]) >= OGGI]
    per_giorno = {}
    for e in ENTE:
        sue = [s for s in future if s["ente"] == e]
        if sue:
            per_giorno.setdefault(max(s["verificato_il"] for s in sue), []).append(f"{e} ({len(sue)} {'sessione' if len(sue) == 1 else 'sessioni'} in programma)")
    voci = [(g, f"ricontrollati sui siti ufficiali i calendari {elenco_e(x)}" if len(x) > 1 else f"ricontrollato sul sito ufficiale il calendario {x[0]}")
            for g, x in per_giorno.items()]
    g_sedi = max(s["verificato_il"] for s in sedi)
    voci.append((g_sedi, f"riletti gli elenchi ufficiali delle sedi dei 4 enti: {len(sedi)} sedi in Italia "
                         f"({', '.join(f'{sum(1 for s in sedi if s['ente'] == e)} {e}' for e in ENTE)})"))
    g_pref = max(r["letto_il"] for r in PREF.values())
    voci.append((g_pref, f"rilette le pagine «Cittadinanza» delle {sum(1 for r in PREF.values() if r['letto_il'] == g_pref)} Prefetture "
                         f'(<a href="cittadinanza/">la domanda, prefettura per prefettura</a>)'))
    for a in AVVISI_SEDI:
        voci.append((a["fonte"]["letta_il"], f"avviso letto sul sito della sede: {escape(a['chi'])} non fa la sessione {escape(a['ente'])} {del_(a['sessione'])}{data_breve(a['sessione'])}"))
    voci = sorted(voci, key=lambda v: v[0], reverse=True)[:5]
    righe = "".join(f"<li><span><strong>{data_breve(g)}</strong>: {t}.</span></li>" for g, t in voci)
    return (f'<section id="aggiornamenti"><h2>{ic("orologio")}Aggiornamenti</h2><ul class="uff">{righe}</ul>'
            f'<p class="small">Le date vengono dai dati del sito: il giorno in cui abbiamo riletto ogni fonte. '
            f'<a href="come-lavoriamo/">Come raccogliamo e controlliamo i dati</a>.</p></section>')


def home(prossime):
    # 27/12/2026 (piano di recupero 5.1): 4 domande che hanno la risposta solo qui (prima 10: esonero, reddito, costo, durata, risultati
    # ed esempi hanno la loro pagina, linkata nei passi e nel calendario)
    faq = [  # (domanda, risposta in HTML): visibili in pagina e, senza tag, nel JSON-LD FAQPage
        ("Quale esame devo fare per la cittadinanza italiana?", f'Serve un certificato di italiano almeno di livello B1, rilasciato da un ente riconosciuto. I 4 enti principali, con sedi in tutta Italia, sono CILS (Università per Stranieri di Siena), CELI (Università per Stranieri di Perugia), PLIDA (Società Dante Alighieri) e CERT.IT (Università Roma Tre). Fonte: <a href="{PREFETTURA}" rel="noopener">Prefettura – Ministero dell\'Interno</a>. Il Vademecum del Ministero (2025) elenca anche l\'Università per Stranieri «Dante Alighieri» di Reggio Calabria. Per i casi particolari (titoli di studio italiani, esenzioni) leggi <a href="esonero-test-italiano/">chi è esonerato secondo la legge e il Ministero</a> e chiedi alla Prefettura.'),
        ('Che differenza c\'è tra "B1 cittadinanza" e B1 normale?', 'CILS e CELI hanno un esame B1 pensato per la cittadinanza, con più sessioni durante l\'anno. Il B1 "normale" degli stessi enti, il PLIDA B1 e il CERT.IT B1 sono anch\'essi certificati di livello B1. Leggi la <a href="come-funziona/">pagina Come funziona</a>.'),
        ("Come mi iscrivo?", "Ci si iscrive presso la sede d'esame, non su questo sito. Scegli una sede nella tua città, contattala e chiedi costo, documenti e scadenza. <a href=\"iscrizione/\">Le scadenze dei 4 enti a confronto</a>."),
        ("Si può fare l'esame online?", "No. L'esame B1 per la cittadinanza si fa in presenza, in una sede d'esame, con un documento d'identità. <a href=\"come-funziona/#online\">Fonti ufficiali</a>."),
    ]
    faq_html = "\n".join(domanda(q, a) for q, a in faq)
    cercate = citta_cercate()
    griglia = "".join(
        f'<a href="citta/{c["slug"]}/">{ic("pin")}<span>{escape(c["nome"])}<small>{sedi_di(c)} {"sede" if sedi_di(c) == 1 else "sedi"}</small></span></a>'
        for c in sorted(citta_in_indice(), key=lambda c: c["nome"]) if c not in cercate)
    griglia_cercate = "".join(
        f'<a href="citta/{c["slug"]}/">{ic("pin")}<span>{escape(c["nome"])}<small>{n_sedi(sedi_di(c))}</small></span></a>' for c in cercate)
    # anni delle sessioni ancora da fare (13/12/2026: il titolo diceva «2026 e 2027» con tutte le sessioni 2026 già passate)
    anni_date = " e ".join(dict.fromkeys(s["data"][:4] for s in prossime)) or "dei prossimi esami"
    corpo = f"""<section class="hero">
<div><div>
<span class="occhiello">{ic("scudo")}CILS · CELI · PLIDA · CERT.IT</span>
<h1>Esame di italiano B1 per la cittadinanza: tutte le date {anni_date}</h1>
<p class="lead">Per chiedere la cittadinanza italiana per residenza o matrimonio serve un certificato di italiano almeno B1. Qui trovi date, scadenze e sedi
dei 4 enti principali: le date sono uguali in tutta Italia, ci si iscrive presso la sede.</p>
{scadenze_home(prossime)}
</div>
</div>
{risposta(prossime, scadenze=False)}
<div class="azioni"><a class="btn" href="#avvisami">{ic("campana")}Iscriviti alla lista email</a><a class="btn btn-2" href="#citta">{ic("pin")}Trova una sede</a></div>
<ul class="cifre"><li>{ic("edificio")}<span><strong>{len(sedi)}</strong> sedi d'esame in Italia</span></li>
<li>{ic("cal")}<span><strong>{len(prossime)}</strong> sessioni in programma</span></li>
<li>{ic("doc")}<span>dati presi dalle fonti ufficiali</span></li></ul>
</section>
{avviso(f'Ogni sede può avere una scadenza diversa da quella nazionale. <strong>Prima di iscriverti, chiedi sempre conferma alla sede.</strong> <a href="iscrizione/">{RIGA_ISCRIZIONE}</a>.')}
{in_evidenza(prossime, "risultati/", "iscrizione/", "dopo-esame/", giorni_noti=45, giorni_ignoti=0, iscrizioni=False)}
{segnaposto_piu_usate("home")}
<div class="due">
<section id="date">
<h2>{ic("cal")}Prossime date d'esame</h2>
{lista_sessioni(prossime, fonte_unica=True)}
</section>
<aside>
{modulo()}
</aside>
</div>
{passi_home(prossime)}
<p>{ic("matita")} Vuoi provare subito? <a href="{PV.PERCORSO}">Prova B1 online gratis, con correzione automatica</a>: l'abbiamo scritta noi, non è una prova ufficiale.</p>
{libro_sito("", "libro-home")}
<section id="citta">
<h2>{ic("pin")}Sedi per città</h2>
<p>Tutte le {len(sedi)} sedi d'esame, divise per regione e provincia, sono in una pagina sola: <a href="sedi/"><strong>sedi d'esame B1 in Italia, provincia per provincia</strong></a>.
Per le città qui sotto c'è anche una pagina con le prossime date, ente per ente.</p>
<h3>Città più cercate</h3>
<div class="griglia">{griglia_cercate}</div>
<h3>Altre città con una pagina</h3>
<div class="griglia">{griglia}</div>
<div class="azioni"><a class="btn btn-2" href="sedi/">{ic("pin")}Tutte le sedi, provincia per provincia</a></div>
</section>
{aggiornamenti_home()}
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
<p class="small">Per chiedere la cittadinanza italiana per residenza o matrimonio serve un certificato di italiano di livello B1.
Qui trovi in un solo posto le date, le scadenze e le sedi dei 4 enti principali: CILS, CELI, PLIDA e CERT.IT.</p>
</section>
"""
    p = prossime[0]  # main() si ferma se non ci sono sessioni future
    titolo = titolo_pagina(f"Esame B1 cittadinanza {anni(prossime)}: prossima data {giorno_mese(p['data'])}",
                           f"Esame B1 cittadinanza: prossima data {giorno_mese(p['data'])}")
    descr = descrizione_pagina(
        f"Prossimo esame B1 {il(p['data'])}{data_breve(p['data'])} ({p['ente']}). Tutte le date {anni(prossime)} di CILS, CELI, PLIDA e CERT.IT, "
        f"scadenze, costi e {len(sedi)} sedi in Italia.",
        f"Prossimo esame B1 {il(p['data'])}{giorno_mese(p['data'])} ({p['ente']}). Date, scadenze, costi e {len(sedi)} sedi d'esame in Italia.")
    jsonld = jsonld_sessioni(prossime)
    jsonld["@graph"].append(faq_jsonld(faq))
    pagina("index.html", titolo, descr, corpo, jsonld)


def sessioni_saltate(lista_sedi):
    """{(ente, giorno)} delle sessioni che NESSUNA delle sedi date di quell'ente farà (dati/avvisi_sedi.json): la pagina di una città
    con sole sedi sotto avviso mostra come prossimo esame la sessione dopo."""
    return {(a["ente"], a["sessione"]) for a in avvisi_di(lista_sedi)
            if all(s["nome"] in a["sedi"] for s in lista_sedi if s["ente"] == a["ente"])}


def riga_avviso_ente(e, lista, avvisi):
    """Nella scheda dell'ente di una città dove solo alcune sedi saltano la sessione: per quelle sedi, la prossima data vera."""
    righe = []
    for a in avvisi:
        if a["ente"] != e or not any(s["data"] == a["sessione"] for s in lista):
            continue
        dopo = next((s for s in lista if s["data"] > a["sessione"]), None)
        righe.append(f'<p class="pe-cosa"><strong>{escape(a["dove"][0].upper() + a["dove"][1:])}</strong> l\'esame {del_(a["sessione"])}{data_breve(a["sessione"])} non si fa'
                     + (f': lì il prossimo esame è {il(dopo["data"])}{data_breve(dopo["data"])}' if dopo else "") + '. <a href="#avviso-sedi">Leggi l\'avviso</a>.</p>')
    return "".join(righe)


def per_ente(c, qui, in_citta, prossime, avvisi=()):
    """Una scheda per ente con sedi in provincia: prossimo esame e prima scadenza nazionale ancora aperta.
    Il JS (data-slot / data-fino) nasconde le voci passate anche tra un aggiornamento e l'altro.
    21/12/2026 (somiglianza tra pagine città): una voce per scheda (prima 3 nascoste): le date sono nazionali e uguali in ogni città;
    passata la voce, il JS mostra la frase di riserva con il calendario completo. Il sito si rigenera ogni pochi giorni."""
    schede = []
    for e in enti_per_data(list(ENTE), prossime):
        n_c = sum(1 for s in in_citta if s["ente"] == e)
        n_q = sum(1 for s in qui if s["ente"] == e)
        lista = [s for s in prossime if s["ente"] == e]
        if not n_q:
            continue
        dove = f'{n_c} {"sede" if n_c == 1 else "sedi"} {a_(c)}' if n_c else f'{n_q} in provincia'
        if not lista:
            schede.append(f"""<article class="pe pe-{e.replace('.', '')}">
<div class="pe-testa">{eb(e)}<a href="#sedi-{SLUG_ENTE[e]}">{ic("pin")}{dove}</a></div>
<div><div class="pe-et">{ic("cal")}Prossimo esame</div><p class="pe-cosa" style="margin:0">Nessuna nuova data pubblicata dall'ente per ora.
Controlliamo il calendario ogni settimana e la data nuova esce qui.</p></div>
</article>""")
            continue
        esami = "".join(
            f'<div data-fino="{s["data"]}"{"" if i == 0 else " hidden"}><div class="pe-data">{data_breve(s["data"])}'
            f'<span class="conta {classe_conta(s["data"], "esame")}" data-conta="{s["data"]}" data-modo="esame">{testo_conta(s["data"], "esame") if i == 0 else ""}</span></div>'
            f'<p class="pe-cosa">{escape(", ".join(s["esami"]))}</p></div>' for i, s in enumerate(lista[:1]))
        esami += f'<p class="pe-cosa" data-riserva hidden>Altre date: <a href="../../#date">calendario completo</a>.</p>'
        con_scad = [s for s in lista if s.get("scadenza") and d(s["scadenza"]) >= OGGI][:1]
        if any(s.get("scadenza") for s in lista):
            righe, primo = [], True
            for s in con_scad:
                vis = primo and d(s["scadenza"]) >= OGGI
                primo = primo and not vis
                righe.append(f'<div data-fino="{s["scadenza"]}"{"" if vis else " hidden"}><div class="pe-data">entro {il(s["scadenza"])}{data_breve(s["scadenza"])}'
                             f'<span class="conta {classe_conta(s["scadenza"], "scad")}" data-conta="{s["scadenza"]}" data-modo="scad">{testo_conta(s["scadenza"], "scad") if vis else ""}</span></div>'
                             f'<p class="pe-cosa">per l\'esame {del_(s["data"])}{data_breve(s["data"])}</p></div>')
            riserva = ("Nessun termine nazionale aperto: chiedi alla sede." if primo else
                       'Termine successivo: <a href="../../iscrizione/">scadenze a confronto</a>.')
            iscr = "".join(righe) + (f'<p class="pe-cosa" data-riserva{"" if primo else " hidden"}>{riserva}</p>')
        else:
            # nota della prossima sessione dal calendario (CERT.IT: da quando si aprono le iscrizioni; dal 12/11/2026, prima era
            # nell'elenco delle date tolto dalle pagine città)
            iscr = f'<p class="pe-cosa" style="margin:0">{escape(lista[0]["nota_scadenza"])}</p>'
        schede.append(f"""<article class="pe pe-{e.replace('.', '')}">
<div class="pe-testa">{eb(e)}<a href="#sedi-{SLUG_ENTE[e]}">{ic("pin")}{dove}</a></div>
<div data-slot><div class="pe-et">{ic("cal")}Prossimo esame</div>{esami}</div>
<div data-slot><div class="pe-et">{ic("orologio")}Iscrizioni (termine nazionale)</div>{iscr}</div>{riga_avviso_ente(e, lista, avvisi)}
</article>""")
    return f'<div class="perente">{"".join(schede)}</div>'


MESI_IT = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre")
RX_DATA_IT = re.compile(r"(\d{1,2})°? (" + "|".join(MESI_IT) + r")(?: (\d{4}))?")
RX_FUTURO = re.compile(r"\bprossim|\bentro il\b|\bnon oltre\b|\bscadenz|\btermine\b", re.I)


def date_scritte(t):
    """Le date «2 novembre, 16 novembre e 14 dicembre 2026» di un testo: l'anno vale anche per i giorni scritti prima senza anno."""
    out, attesa = [], []
    for m in RX_DATA_IT.finditer(t):
        attesa.append((int(m.group(1)), MESI_IT.index(m.group(2)) + 1))
        if m.group(3):
            out += [date(int(m.group(3)), me, g) for g, me in attesa]
            attesa = []
    return out


def punto_scaduto(p):
    """21/12/2026: un punto di dati/prefetture_locali.json non esce più se il suo «fino_al» è passato, oppure se parla di date future
    («le prossime», «entro il», «non oltre», scadenza, termine) e tutte le date che scrive (testo e citazioni) sono già passate."""
    if p.get("fino_al"):
        return date.fromisoformat(p["fino_al"]) < OGGI
    t = p["testo"] + " " + " ".join(p.get("citazioni", []))
    dd = date_scritte(t)
    return bool(dd and RX_FUTURO.search(t) and max(dd) < OGGI)


def punti_validi(sl):
    """I punti di una Prefettura ancora validi (vedi punto_scaduto), per /cittadinanza/ e per le pagine città."""
    return [p for p in PREF_LOC["prefetture"].get(sl, {}).get("punti", []) if not punto_scaduto(p)]


def punti_pref_citta(c, sl, sl_prov, gia_pagina=""):
    """21/12/2026 (somiglianza tra pagine città): i punti che la Prefettura scrive sulla sua pagina (dati/prefetture_locali.json, ogni
    punto con la frase citata, controllata da raccolta/prefetture.py --controlla), anche nella pagina città e non solo in /cittadinanza/.
    Solo per la Prefettura della provincia della città (non quando la pratica la tratta un'altra Prefettura: Monza → Milano) e senza i
    punti che la sezione locale «in pratica» (dati/locale_citta.json) racconta già: un punto è già lì se una sua citazione c'è.
    Senza i punti scaduti (punto_scaduto) e, dopo la revisione del 21/12/2026, senza quelli che ripetono la stessa sezione (gia_pagina:
    «in breve», contatti e moduli): un indirizzo email, un sito o un telefono già scritto nei contatti, un modulo «…» già nell'elenco dei
    moduli, il cambio di residenza quando la nota dei contatti ne parla già."""
    if sl != sl_prov or not ha_pagina_pref(sl):
        return ""
    gia = json.dumps(LOCALE_CITTA.get(c["slug"], {}), ensure_ascii=False)
    gia_p = unescape(re.sub(r"<[^>]+>", " ", gia_pagina))
    nome = PREF[sl]["nome"]
    righe = []
    for p in punti_validi(sl):
        if any(x[:40] in gia for x in p["citazioni"]):
            continue
        t = unescape(re.sub(r"<[^>]+>", " ", p["testo"]))
        segni = (re.findall(r"[\w.\-]+@[\w.\-]+\w", t) + re.findall(r"\b(?:[\w\-]+\.)+(?:it|eu|gov)\b", t)
                 + re.findall(r"\b0\d{1,3} ?\d{5,8}\b", t) + re.findall(r"«([^»]{8,})»", t))
        if any(x in gia_p for x in segni) or ("residenza" in p["titolo"].lower() and "cambio di residenza" in gia_p.lower()):
            continue
        altra = (f' (<a href="{escape(p["url"])}" rel="noopener">{escape(p.get("fonte") or "pagina della Prefettura")}</a>)'
                 if p.get("url") and p["url"] != PREF[sl]["url"] else "")
        via = f' data-via="{p["fino_al"]}"' if p.get("fino_al") else ""  # il giorno dopo il JS lo toglie anche senza rigenerare
        righe.append(f'<li{via}>{ic(p.get("icona", "info"))}<span><strong>{escape(p["titolo"])}.</strong> {p["testo"]}{altra}</span></li>')
    if not righe:
        return ""
    return f'<h3 id="dalla-prefettura">Cosa scrive la Prefettura {di_(nome)}, punto per punto</h3><ul class="uff">{"".join(righe)}</ul>'


def sezione_dopo_b1(c, breve=False):
    """Pagina città → la sua Prefettura (il «passo successivo» dopo l'esame). Dal 12/11/2026 (revisione AdSense, «contenuti di scarso
    valore») le pagine dei capoluoghi mostrano i dati propri della provincia già raccolti in dati/prefetture.json e
    dati/prefetture_locali.json: contatti dell'ufficio cittadinanza scritti dalla Prefettura, moduli pubblicati sulla sua pagina,
    data dell'ultimo aggiornamento e data di lettura. breve=True (comuni non capoluogo): solo i link, i dati sono nella pagina del capoluogo."""
    sl_prov = pref_di(c["provincia"])
    if not sl_prov:
        return ""
    sl = pref_pratica(sl_prov)  # 14/12/2026: la Prefettura che tratta la pratica (Monza e della Brianza → Milano)
    r = PREF[sl]
    nome = r["nome"]
    if ha_pagina_pref(sl):
        pref = f'<a href="../../cittadinanza/#{ancora_pref(sl)}">{ic("edificio")}<span>Prefettura {di_(nome)}<small>cosa scrive sulla cittadinanza</small></span></a>'
    else:
        pref = f'<a href="../../cittadinanza/#{pref_url(sl)}">{ic("edificio")}<span>Prefettura {di_(nome)}<small>nell\'elenco delle 106 Prefetture</small></span></a>'
    link = (f'<div class="griglia link3">{pref}<a href="../../reddito-minimo-cittadinanza/">{ic("euro")}<span>Reddito minimo per la cittadinanza<small>soglie ufficiali e calcolatore</small></span></a>'
            f'<a href="../../cittadinanza/#come">{ic("lista")}<span>Come si presenta la domanda<small>online, {CITT["contributo_eur"]} €, documenti</small></span></a></div>')
    link = re.sub(r"<small>.*?</small>", "", link)  # 21/12/2026: pagine città, solo i titoli (le descrizioni erano uguali ovunque)
    link = link.replace("<span>Reddito minimo per la cittadinanza</span>", "<span>Reddito minimo</span>").replace(
        "<span>Come si presenta la domanda</span>", "<span>Domanda online</span>")  # 27/12/2026: titoli più corti (piano 5.2)
    intro = (f'<p>Con il certificato B1 la domanda di cittadinanza si manda online; poi la segue la <strong>Prefettura {di_(nome)}</strong>. '
             'Prima controlla il reddito minimo.</p>' + nota_istruttoria(sl_prov))
    if not breve and r["stato"] == 200:  # 21/12/2026: la versione lunga ha già titolo, «in breve» e contatti; resta solo la nota sull'istruttoria
        intro = nota_istruttoria(sl_prov)
    if breve or r["stato"] != 200:
        return f"""<section>
<h2 id="domanda-cittadinanza">{ic("edificio")}Dopo il B1: la domanda di cittadinanza</h2>
{intro}
{link}
</section>"""
    loc = PREF_LOC["prefetture"].get(sl, {})
    agg = data_it(r.get("ultimo_aggiornamento", ""))
    letto = data_breve(r["letto_il"])
    contatti = contatti_pref(sl)
    in_breve = (f'<p class="pref-lead"><strong>In breve, secondo la Prefettura {di_(nome)},</strong> {loc["lead"]}</p>' if ha_pagina_pref(sl) and loc.get("lead") else "")
    if contatti:
        blocco_c = (f'<h3>Contatti dell\'ufficio</h3><ul class="uff">{contatti}</ul>'
                    + (f'<p class="small">{loc["nota_contatti"]}</p>' if loc.get("nota_contatti") else ""))
    else:
        blocco_c = (f'<p>La pagina «Cittadinanza» della Prefettura {di_(nome)} non scrive contatti propri dell\'ufficio cittadinanza: '
                    f'usa la <a href="{escape(r["url"])}" rel="noopener">pagina ufficiale</a>.</p>')
    # 21/12/2026: i primi 10 moduli anche quando la Prefettura ha il suo blocco in /cittadinanza/ (dati propri della provincia, prima
    # solo là; prima qui i primi 5 e solo per le Prefetture senza blocco)
    file_ok = [a for a in r.get("allegati", []) if a["titolo"].strip() and a.get("stato") == 200]
    allegati = "".join(f'<li>{ic("doc")}<a href="{escape(a["url"])}" rel="noopener">{escape(nome_file(a["titolo"]))}</a></li>' for a in file_ok[:10])
    if allegati:
        altri = len(file_ok) - 10
        blocco_c += (f'<h3>Moduli</h3><ul class="uff">{allegati}</ul>'
                     + (f'<p class="small">Sulla pagina ufficiale ce ne sono altri {altri}.</p>' if altri > 1 else ""))
    fonte = (f'<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(r["url"])}" rel="noopener">Prefettura {di_(nome)}, pagina «Cittadinanza»</a>'
             f'{f" (aggiornata il {agg})" if agg else ""} · letta il {letto}</span></div>')
    blocco_c += punti_pref_citta(c, sl, sl_prov, in_breve + blocco_c)
    # 29/12/2026 (pacchetto finale, audit punto 4): contatti, moduli e punti della Prefettura erano la copia della sua scheda in
    # /cittadinanza/. Qui restano «in breve», la nota sull'istruttoria e 2 righe con il conto di cosa c'è nella scheda e il link.
    ancora = ancora_pref(sl) if ha_pagina_pref(sl) else pref_url(sl)
    n_cont, n_mod = len(contatti_di(sl)), len(file_ok)
    titoli = [p["titolo"] for p in punti_validi(sl)] if ha_pagina_pref(sl) else []
    pezzi = [x for x in (f"{n_cont} {'contatto' if n_cont == 1 else 'contatti'} dell'ufficio" if n_cont else "",
                         f"{n_mod} {'modulo' if n_mod == 1 else 'moduli'}" if n_mod else "",
                         f"{len(titoli)} {'indicazione propria' if len(titoli) == 1 else 'indicazioni proprie'} della Prefettura "
                         f"({'; '.join(escape(t[:1].lower() + t[1:]) for t in titoli)})" if titoli else "") if x]
    blocco_c = (f'<p>Nella <a href="../../cittadinanza/#{ancora}">scheda della Prefettura {di_(nome)}</a> trovi {_elenco(pezzi)}.</p>' if pezzi else
                f'<p>La scheda della Prefettura {di_(nome)} è nella <a href="../../cittadinanza/#{ancora}">pagina sulla domanda di cittadinanza</a>.</p>')
    link = link.replace(re.sub(r"<small>.*?</small>", "", pref), "")  # la scheda è già linkata qui sopra
    return f"""<section>
<h2 id="domanda-cittadinanza">{ic("edificio")}Prefettura {di_(nome)}: dopo il B1</h2>
{intro}
{in_breve}
{blocco_c}
{fonte}
{link}
</section>"""

def citta_indicizzata(c):
    """True se la città ha una pagina (14/12/2026, dati/struttura.json: «citta_tenute»). Le altre città non hanno più una pagina:
    le loro sedi sono in /sedi/, nella sezione della provincia, e il vecchio indirizzo rinvia lì con un 301.
    (Fino al 14/12/2026 erano pagine in noindex, dati/noindex.json: quel file resta solo come storia.)"""
    return c["slug"] in CITTA_TENUTE


def elenco_e(voci):
    """["a", "b", "c"] → "a, b e c"."""
    voci = list(voci)
    if not voci:
        return ""
    return voci[0] if len(voci) == 1 else ", ".join(voci[:-1]) + " e " + voci[-1]


def a_nome(nome):
    """"a Parma", "ad Alba"."""
    return f"{'ad' if nome[:1] in 'AaEe' else 'a'} {escape(nome)}"


DI_SPECIALI = {"L'Aquila": "dell'Aquila", "La Spezia": "della Spezia"}


def di_(nome):
    """"di Parma", "dell'Aquila", "della Spezia" (testo già sicuro per l'HTML)."""
    return escape(DI_SPECIALI.get(nome, "di " + nome))


def comuni_delle_sedi(lista):
    """Dove sono le sedi: "La sede è ad Alba", "Le 3 sedi sono tutte a Parma", "Le sedi sono in 2 comuni: Parma (3), Fidenza (1)"."""
    conta = {}
    for x in lista:
        conta[x["citta"]] = conta.get(x["citta"], 0) + 1
    if len(conta) == 1:
        nome = next(iter(conta))
        return f"La sede è {a_nome(nome)}." if len(lista) == 1 else f"Le {len(lista)} sedi sono tutte {a_nome(nome)}."
    elenco = ", ".join(f"{escape(n)} ({k})" for n, k in sorted(conta.items(), key=lambda x: (-x[1], x[0])))
    return f"Le sedi sono in {len(conta)} comuni: {elenco}."


def costo_breve(e):
    """Una frase sul costo di un ente, presa da dati/enti.json (fatti.costo)."""
    if e == "CILS":
        x = ENTE["CILS"]
        return f'il {x["prezzo_esame"]} costa {x["prezzo_eur"]} €, la stessa tassa in tutte le sedi'
    if e == "CERT.IT":
        return f'il CERT.IT B1 costa {ENTE[e]["fatti"]["costo"]["breve"]}, nelle altre sedi il prezzo lo decide la sede'
    return f"per il {e} il prezzo lo decide la sede"


def frase_costi(enti_qui):
    """"Qui c'è solo il CILS: il CILS B1 Cittadinanza costa 100 €…" oppure "Dipende dall'ente. Il CILS…; per il PLIDA…"."""
    if len(enti_qui) == 1:
        return f"Qui c'è solo il {enti_qui[0]}: {costo_breve(enti_qui[0])}."
    fissi = [costo_breve(e) for e in enti_qui if e in ("CILS", "CERT.IT")]
    centro = [e for e in enti_qui if e not in ("CILS", "CERT.IT")]
    if centro:
        fissi.append(f"per il {centro[0]} il prezzo lo decide la sede" if len(centro) == 1 else f"per {elenco_e(centro)} il prezzo lo decide la sede")
    t = "; ".join(fissi)
    return f"Dipende dall'ente. {t[0].upper() + t[1:]}."


def vicine_ente(c, e):
    """Le prime 4 città vicine (citta_vicine) con sedi dell'ente e, con il numero di sedi: per «altri enti» e per la domanda frequente."""
    con = [(x, sum(1 for s in sedi_pagina(x) if s["ente"] == e)) for x in citta_vicine(c, n=99)]
    return [(x, n) for x, n in con if n][:4]


def altri_enti_vicino(c, mancano, regione):
    """Pagine città (5/12/2026, studio AdSense del 5/12: più contenuto proprio della pagina, solo da dati/sedi.json): per ogni ente
    senza sedi qui, le altre città del sito che hanno sedi di quell'ente, con il numero. Per le città di VICINE sono le città
    vicine scelte a mano; per le altre sono le città della stessa regione (prima il capoluogo, poi quelle con più sedi): il titolo
    lo dice. Solo pagine in indice. Vuoto se non manca nessun ente."""
    if not mancano:
        return ""
    a_mano = c["slug"] in VICINE
    righe = []
    for e in mancano:
        con = vicine_ente(c, e)
        elenco_ente = f'<a href="../../ente/{SLUG_ENTE[e]}/#{ancora_regione(e, regione)}">elenco {e} per regione</a>'
        if con:
            dove = ", ".join(f'<a href="../{x["slug"]}/#sedi-{SLUG_ENTE[e]}">{escape(x["nome"])}</a> ({n_sedi(n)})' for x, n in con)
            righe.append(f'<li>{eb(e)} <span><strong>{e}</strong>: {dove}. Altre nell\'{elenco_ente}.</span></li>')
        else:
            righe.append(f'<li>{eb(e)} <span><strong>{e}</strong>: nessuna sede vicina con una pagina qui; vedi l\'{elenco_ente}.</span></li>')
    titolo = (f"{elenco_e(mancano)} {'vicino a' if a_mano else 'in'} {escape(c['nome'] if a_mano else regione)}")  # 27/12/2026: titolo con il luogo
    return (f'<h3 id="altri-enti">{ic("pin")}{titolo}</h3><ul class="uff altri-enti">{"".join(righe)}</ul>'
            + ('<p class="small">Per un capoluogo il numero conta tutta la provincia.</p>' if any("sedi-" in r for r in righe) else ""))


def termine_frase(s, vivo=False):
    """27/12/2026: il termine d'iscrizione di una sessione, in una frase intera, come lo scrive l'ente (dati/sessioni.json).
    vivo=True: con il termine ancora aperto la frase sta in uno <span data-termine data-dopo>: il giorno dopo il termine lo script della
    pagina la sostituisce con la frase «iscrizioni chiuse…» (la pagina può restare online qualche giorno prima di essere rigenerata)."""
    t = termine_iscrizione(s)
    if s.get("scadenza"):
        chiusa = f"iscrizioni chiuse: il termine dell'ente era {il(t)}{data_breve(t)}"
        aperta = f"iscrizioni entro {il(t)}{data_breve(t)}"
    elif t:
        chiusa = f"iscrizioni chiuse: per Roma Tre l'ultimo giorno era {il(t)}{data_breve(t)}"
        inizio = str(d(s['iscrizioni_dal']).day) if s['iscrizioni_dal'][:7] == t[:7] else giorno_mese(s['iscrizioni_dal'])
        aperta = f"iscrizioni {dal_(s['iscrizioni_dal'])}{inizio} {al_(t)}{data_breve(t)}, secondo Roma Tre"
    else:
        return "il termine lo decide il centro"
    if d(t) < OGGI:
        return chiusa
    return f'<span data-termine="{t}" data-dopo="{escape(chiusa)}">{aperta}</span>' if vivo else aperta


def controlli_calendari(lista, link=False):
    """27/12/2026: «CILS e CELI controllati il 13 dicembre 2026; CERT.IT controllato il 21 dicembre 2026»: il giorno del controllo di ogni
    ente (controllo_calendario, da dati/sessioni.json), raggruppato per giorno. link=True: il nome dell'ente porta al calendario ufficiale."""
    per_giorno = {}
    for e in dict.fromkeys(s["ente"] for s in lista):
        u = next(s["fonte"] for s in lista if s["ente"] == e)
        per_giorno.setdefault(controllo_calendario(e), []).append(f'<a href="{escape(u)}" rel="noopener">{escape(e)}</a>' if link else escape(e))
    return "; ".join(f"{elenco_e(v)} {'controllato' if len(v) == 1 else 'controllati'} {il_data(g_)}" for g_, v in sorted(per_giorno.items()))


def date_citta(c, enti_qui, locali, n_sessioni, mie=()):
    """27/12/2026 (piano di recupero 5.2, revisione): al posto delle schede «Prossime date a X, ente per ente», per OGNI ente con sedi
    qui la prossima data e il suo termine d'iscrizione (o la finestra di Roma Tre, o «lo decide il centro»), da dati/sessioni.json; se
    il termine della prossima sessione è chiuso, anche la prima sessione con iscrizioni aperte. Una voce per ente con il suo data-via.
    Sotto, i calendari ufficiali con il giorno del controllo di ogni ente e la riga con il link al calendario nazionale."""
    if c["slug"] in CITTA_ADESSO:  # la tabella «cosa fare adesso» ha già prossima data e iscrizione di ogni ente: non si ripete
        return ""
    voci, usati = [], []
    for e in enti_per_data(enti_qui, locali):  # in ordine di data
        sue = [x for x in locali if x["ente"] == e]
        if not sue:
            continue
        s = sue[0]
        frase = termine_frase(s, vivo=True)
        t = termine_iscrizione(s)
        if t and d(t) < OGGI:
            aperta = next((x for x in sue if termine_iscrizione(x) and d(termine_iscrizione(x)) >= OGGI), None)
            if aperta:
                frase += f". Sessione successiva: {data_breve(aperta['data'])}, {termine_frase(aperta, vivo=True)}"
        usati.append(s)
        n = sum(1 for z in mie if z["ente"] == e)  # quante sedi di questo ente conta la pagina
        dove_n = f' ({n_sedi(n)})' if n else ""  # le sedi contate come nella frase in alto («a X e provincia» o «a X»)
        voci.append(f'<li data-via="{s["data"]}">{eb(e)} <span><strong>{data_breve(s["data"])}</strong>{dove_n}: {frase}.</span></li>')
    if not voci:
        testa = f'<p>Per ora gli enti con sedi {a_(c)} non hanno pubblicato nuove date.</p>'
    else:
        controlli = controlli_calendari(usati, link=True)
        testa = (f'<p style="margin:14px 0 6px"><strong>{ic("cal")}Prossime date {a_(c)}</strong></p><ul class="uff">{"".join(voci)}</ul>'
                 f'<p class="small" style="margin:4px 0 0">{"" if c["slug"] in CITTA_RIQUADRO else "La sede può chiudere prima. "}'
                 f'Calendari ufficiali: {controlli}.'
                 + ("" if c["slug"] in CITTA_RIQUADRO else ' <a href="../../#date">Calendario completo</a>.')
                 + '</p>')  # nelle città con il riquadro in alto la frase sul termine e i due link stanno già lì
    if voci or c["slug"] in CITTA_RIQUADRO:  # i link al calendario completo e alle scadenze stanno nella riga delle fonti o nel riquadro
        return testa
    return (f'{testa}<p class="small">{ic("cal")}<a href="../../#date">Calendario completo</a> · <a href="../../iscrizione/">scadenze a confronto</a>.</p>')


def guida_con_costo(c):
    """True se la guida locale della città (dati/guida_citta.json) ha il blocco «Quanto costa…»: allora il prezzo sta solo lì."""
    return any(b["titolo"].startswith("Quanto costa") for b in GUIDA_CITTA.get(c["slug"], {}).get("blocchi", []))


def costo_citta_riga(c, enti_qui):
    """27/12/2026 (revisione della fase 1): una riga sul costo, ente per ente, come lo scrive dati/enti.json, con il link a /costo/."""
    parti = []
    if "CILS" in enti_qui:
        parti.append(f"CILS {ENTE['CILS']['prezzo_eur']} €")
    # 27/12/2026 (seconda revisione): gli 80 € li scrive Roma Tre per la sua sede, non sono il prezzo delle altre sedi CERT.IT
    euro = re.search(r"\d+ €", ENTE["CERT.IT"]["fatti"]["costo"]["breve"]).group(0)
    sede = sorted((e for e in enti_qui if e != "CILS" and not (e == "CERT.IT" and c["slug"] == "roma")), key=lambda e: e == "CERT.IT")  # CERT.IT per ultimo, accanto alla parentesi
    if sede:
        parti.append(f"{elenco_e(sede)}: lo fissa la sede" + (f" (CERT.IT: {euro} solo alla sede di Roma Tre)" if "CERT.IT" in sede else ""))
    if "CERT.IT" in enti_qui and c["slug"] == "roma":
        parti.append(f"CERT.IT: {euro} alla sede di Roma Tre, nelle altre sedi lo fissa la sede")
    return f'<p id="costo">{ic("euro")}<strong><a href="../../costo/">Costo</a> {a_(c)}:</strong> {"; ".join(parti)}.</p>'


def passi_citta(c, enti_qui, mie, cap, n_altre):
    """Coda dell'introduzione della pagina città (21/12/2026, somiglianza tra pagine città; prima era la sezione «Come fare l'esame
    B1 a X, passo per passo», con testo uguale in tutte le città): dove sono le sedi (solo dati di sedi.json) e una riga con i link
    alle pagine che spiegano il resto una volta sola: /come-funziona/ (cosa portare, durata), /risultati/, /iscrizione/ (account PLIDA)."""
    capoluogo = c.get("capoluogo", True) or cap is None  # senza pagina del capoluogo la pagina conta le sedi della provincia
    dove_sedi = comuni_delle_sedi(mie) + " " if capoluogo and mie else ""
    plida = ' Per il PLIDA serve prima un <a href="../../iscrizione/">account online</a>.' if "PLIDA" in enti_qui else ""
    # 27/12/2026 (piano di recupero 5.2): i link alle guide nazionali (cosa portare, durata, risultati) stanno nella riga sotto le date
    return f'{dove_sedi}Ti iscrivi alla sede.{plida}' 


def costi_citta(enti_qui, locale, dove=""):
    """Frase sul costo con il numero di sedi di ogni ente della pagina (21/12/2026): «Le 6 sedi CILS fanno pagare la stessa tassa:
    il CILS B1 Cittadinanza costa 100 €. Nelle 5 sedi CELI e nella sede PLIDA il prezzo lo decide la sede.» Solo enti.json e sedi.json.
    dove (revisione del 21/12/2026): «in provincia di X» quando i numeri contano tutta la provincia, «a X» quando contano il comune."""
    n = {e: sum(1 for s in locale if s["ente"] == e) for e in enti_qui}
    sp = f" {dove}" if dove else ""
    def le(e):
        return f"nella sede {e}" if n[e] == 1 else f"nelle {n[e]} sedi {e}"
    frasi = []
    if "CILS" in n:
        x = ENTE["CILS"]
        frasi.append(f'{f"La sede CILS{sp} fa" if n["CILS"] == 1 else f"Le {n['CILS']} sedi CILS{sp} fanno"} pagare la stessa tassa nazionale: '
                     f'il {x["prezzo_esame"]} costa {x["prezzo_eur"]} €.')
    if "CERT.IT" in n:
        frasi.append(f'Il CERT.IT B1 costa {ENTE["CERT.IT"]["fatti"]["costo"]["breve"]}; nelle altre sedi CERT.IT il prezzo lo decide la sede.')
    centro = [e for e in enti_qui if e not in ("CILS", "CERT.IT")]
    if centro:
        t = elenco_e(le(e) for e in centro)
        frasi.append(f"{t[0].upper() + t[1:]}{sp if 'CILS' not in n else ''} il prezzo lo decide la sede.")
    return " ".join(frasi)


def faq_citta(c, enti_qui, mancano, regione, cap, locale):
    """Domande frequenti della pagina città: (domanda, risposta, nel JSON-LD). Dal 12/11/2026 non c'è più la domanda «Le date
    d'esame a X sono diverse dal resto d'Italia?»: era uguale in tutte le città e la risposta è già nell'introduzione e nei passi.
    21/12/2026 (somiglianza tra pagine città): le risposte partono dai dati della città (sedi per ente, città vicine con l'ente che
    manca, contatti della Prefettura); il testo uguale ovunque (portale, SPID, contributo) sta in /cittadinanza/#come, qui con un link."""
    capoluogo = c.get("capoluogo", True) or cap is None
    dove = f"in provincia {di_(nome_provincia(c))}" if capoluogo else a_(c)
    dove_n = "in provincia" if capoluogo else a_(c)  # revisione 21/12/2026: con i numeri, dove si contano le sedi
    faq = [(f"Quanto costa l'esame B1 {a_(c)}?",
            f'{costi_citta(enti_qui, locale, dove_n)} Prima di pagare chiedi alla sede il prezzo finale. '
            f'<a href="../../costo/">Tutti i costi, con le fonti</a>.', True)]
    if mancano:
        # 21/12/2026 (revisione): per ogni ente che manca, le città vicine con sedi di quell'ente (le stesse della sezione «altri enti»)
        # se ce ne sono; altrimenti, come prima, l'elenco dell'ente per regione. I numeri delle sedi di qui con «in provincia» o «a X».
        if capoluogo:
            con_vicine = [e for e in mancano if regione and vicine_ente(c, e)]
            senza = [e for e in mancano if e not in con_vicine]
            frasi_e = []
            if con_vicine:
                frasi_e.append(f'Le più vicine, città per città, sono <a href="#altri-enti">qui sopra</a>.' if not senza else
                               f'Le sedi {elenco_e(con_vicine)} più vicine, città per città, sono <a href="#altri-enti">qui sopra</a>.')
            if senza:
                frasi_e.append(f'Le sedi {elenco_e(senza)} delle altre province, divise per regione, sono nelle pagine ' + elenco_e(
                    f'<a href="../../ente/{SLUG_ENTE[e]}/#{ancora_regione(e, regione)}">{e}</a>' for e in senza) + ".")
            altrove = " ".join(frasi_e) + " "
        else:
            altrove = f'Le sedi del resto della provincia sono nella pagina di {link_citta(cap)}. '
        qui_n = elenco_e(f'{e} ({n_sedi(sum(1 for s in locale if s["ente"] == e))})' for e in enti_qui)
        faq.append((f"Ci sono sedi {elenco_e(mancano)} {dove}?",
                    f"No, negli elenchi ufficiali non ce ne sono. {altrove}"
                    f"Per la cittadinanza vale anche il B1 degli enti con sedi {dove_n}: {qui_n}.", True))
    sl_prov = pref_di(c["provincia"])
    if sl_prov:
        sl = pref_pratica(sl_prov)  # 14/12/2026: la Prefettura che tratta la pratica (Monza e della Brianza → Milano)
        nome = PREF[sl]["nome"]
        link = f"../../cittadinanza/#{ancora_pref(sl)}"
        # 12/11/2026: la risposta porta i contatti scritti dalla Prefettura (dati/prefetture.json, prefetture_locali.json), non solo il link
        voci_c = {"pec": "PEC", "email": "email", "telefono": "telefono", "indirizzo": "sede"}
        cc = [f"{voci_c[tp]} {escape(v)}" for tp, v, _ in contatti_di(sl) if tp in voci_c][:3] if PREF[sl]["stato"] == 200 else []
        suoi = f" Sulla sua pagina l'ufficio cittadinanza scrive: {'; '.join(cc)}." if cc else ""
        faq.append((f"Dopo l'esame, dove presento la domanda di cittadinanza {a_(c)}?",
                    f'La domanda si manda online (<a href="../../cittadinanza/#come">come si presenta</a>). '
                    f'La pratica la segue la Prefettura {di_(nome)}.{suoi}{nota_istruttoria(sl_prov, corta=True)} <a href="{link}">{"Cosa scrive la Prefettura" if ha_pagina_pref(sl) else "Tutte le Prefetture"}</a>.', True))
    return faq


def enti_per_data(enti_qui, prossime):
    """Gli enti in ordine di prossima sessione (a parità, nell'ordine solito CILS, CELI, PLIDA, CERT.IT; senza date in fondo).
    Pagine città dal 12/11/2026: schede «ente per ente» e blocchi delle sedi in quest'ordine."""
    ordine = list(ENTE)
    def prima(e):
        return next((s["data"] for s in prossime if s["ente"] == e), "9999-12-31")
    return sorted(enti_qui, key=lambda e: (prima(e), ordine.index(e)))


# Note locali delle pagine città (26/11/2026, audit AdSense: 17 città simili tra loro oltre 0,6): 2-3 frasi scritte a mano per
# città, solo con fatti letti sul sito ufficiale della sede, nell'anagrafe del Ministero o negli elenchi ufficiali degli enti.
# dati/note_citta.json tiene frasi, fonti (nome, url, giorno della lettura) e citazioni; una città senza voce non ha il blocco.
NOTE_CITTA = json.loads((DATI / "note_citta.json").read_text(encoding="utf-8"))["citta"]


def controlla_note_citta():
    """Ogni nota ha 2-3 frasi, fonti complete e citazioni; ogni numero di almeno 2 cifre delle frasi sta in una citazione o in 'dati'."""
    errori = []
    slug_citta = {c["slug"] for c in citta}
    for sl, n in NOTE_CITTA.items():
        if sl not in slug_citta:
            errori.append(f"note_citta.json: {sl} non è una città del sito")
        if not 2 <= len(n.get("frasi", [])) <= 3:
            errori.append(f"note_citta.json: {sl} deve avere 2 o 3 frasi")
        if not n.get("fonti") or any(not f.get("nome") or not f.get("url", "").startswith("https://")
                                     or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.get("letta_il", "")) for f in n.get("fonti", [])):
            errori.append(f"note_citta.json: {sl} ha una fonte senza nome, url https o data di lettura")
        if not n.get("citazioni"):
            errori.append(f"note_citta.json: {sl} senza citazioni")
        cifre = [re.sub(r"\D", "", x) for x in n.get("citazioni", []) + n.get("dati", [])]
        for frase in n.get("frasi", []):
            for num in re.findall(r"\d[\d .:/-]*\d", frase):
                for pezzo in ([re.sub(r"\D", "", num)] if re.fullmatch(r"0\d[\d ]+", num) else re.findall(r"\d{2,}", num)):
                    if not any(pezzo in x for x in cifre):
                        errori.append(f"note_citta.json: {sl}: il numero {pezzo} della frase «{frase[:50]}…» non è nelle citazioni")
    if errori:
        raise SystemExit("\n".join(errori))


def nota_sede(c):
    """Blocco «Cosa scrive la sede» della pagina città: frasi di dati/note_citta.json con le fonti e il giorno della lettura."""
    n = NOTE_CITTA.get(c["slug"])
    if not n:
        return ""
    fonti = "; ".join(f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>, letta il {data_breve(f["letta_il"])}' for f in n["fonti"])
    return (f'<h3 id="dalla-sede">{ic("info")}Da sapere {a_(c)}</h3>' + "".join(f"<p>{escape(x)}</p>" for x in n["frasi"])
            + f'<p class="small">{"Fonte" if len(n["fonti"]) == 1 else "Fonti"}: {fonti}.</p>')


# ── 9/12/2026, indagine sul calo delle visite da Google (studio-business/INDAGINE-GOOGLE-2026-12-09.md, azioni E2 ed E4) ──────────
# E2: nelle 12 pagine città con più visite da Google nella settimana 9-15/11/2026 (GoatCounter, fonte «Google», percorsi
# /esameb1.eu/citta/…: Milano 29, Bologna 13, Torino 10, Brescia 8, Parma 7, Bari 6, Como 6, Verona 6, Monza 6, Lecco 6, Roma 5,
# Bergamo 5; letto il 9/12/2026) torna subito sotto il titolo il riquadro «Prossimo esame e iscrizioni», tolto il 12/11/2026.
# Solo queste 12: non è una modifica di massa. Il riquadro parla solo degli enti con sedi lì e si aggiorna come le altre schede
# (data-slot / data-fino: il JS nasconde le voci passate anche tra una rigenerazione e l'altra).
RIQUADRO_VOCI = 1  # 21/12/2026: voci per scheda del riquadro «Prossimo esame / Iscrizioni» (riquadro_prossimo)
CITTA_RIQUADRO = ("milano", "bologna", "torino", "brescia", "parma", "bari", "como", "verona", "monza", "lecco", "roma", "bergamo")
COME_ISCRIVERSI_LETTE = "2026-11-26"  # giorno in cui abbiamo letto le pagine ufficiali «come ci si iscrive» (COME_ISCRIVERSI, più sotto)


def riquadro_prossimo(c, locali, mie):
    """«Prossimo esame e iscrizioni a X»: la prossima data tra gli enti con sedi nella pagina (con ente, numero di sedi e calendario
    ufficiale con il giorno del controllo) e la prossima scadenza scritta da un ente (termine nazionale di CILS e CELI, ultimo giorno
    scritto da Roma Tre per il CERT.IT), con la pagina ufficiale «come iscriversi». locali: sessioni future degli enti con sedi qui."""
    chiaro = ' style="color:var(--hero-ink-2)"'
    dove_sedi = f"{a_(c)} e provincia" if c.get("capoluogo", True) else a_(c)
    # 21/12/2026 (somiglianza tra pagine città): al massimo RIQUADRO_VOCI voci per scheda. Le date sono nazionali, uguali in tutte
    # le città: la lista completa (fino a 15 voci nascoste) ripeteva lo stesso testo in 12 pagine. Le date successive restano nelle
    # schede «ente per ente» qui sotto e nel calendario della home; il sito si rigenera prima che passino tutte.
    tutte_locali = locali
    tagliate = len(locali) > RIQUADRO_VOCI
    locali = locali[:RIQUADRO_VOCI]
    esami = []
    for i, s in enumerate(locali):  # le voci dopo la prima restano nascoste finché non tocca a loro (data-slot)
        x, e = d(s["data"]), s["ente"]
        n = sum(1 for z in mie if z["ente"] == e)
        esami.append(f"""<div data-fino="{s['data']}"{"" if i == 0 else " hidden"}>
<div class="r-data"><time datetime="{s['data']}">{x.day} {MESI[x.month - 1]} <small>{x.year}</small></time></div>
<div class="r-cosa">{eb(e)}<span>{escape(", ".join(s['esami']))}</span></div>
<p style="margin:12px 0 0"><span class="conta {classe_conta(s['data'], 'esame')}" data-conta="{s['data']}" data-modo="esame">{testo_conta(s['data'], 'esame') if i == 0 else ""}</span></p>
<p class="r-nota"{chiaro}><a href="#sedi-{SLUG_ENTE[e]}"{chiaro}>{n_sedi(n)} {e} {dove_sedi}</a></p>
</div>""")
    # 21/12/2026: la fonte delle date una volta per scheda, non sotto ogni voce (era lo stesso testo ripetuto)
    cal = {s["ente"]: s for s in locali}
    link_cal = [f'<a href="{escape(s["fonte"])}" rel="noopener"{chiaro}>{escape(e)}</a>' for e, s in cal.items()]
    fonte_date = ((f'<p class="r-nota"{chiaro}>Date dal calendario ufficiale {link_cal[0]}' if len(link_cal) == 1  # 27/12/2026: al singolare con un ente
                   else f'<p class="r-nota"{chiaro}>Date dal calendario ufficiale di ogni ente ({", ".join(link_cal)})')
                  + f', controllato il {data_breve(max(s["verificato_il"] for s in locali))}.</p>') if locali else ""
    con = sorted((s for s in tutte_locali if termine_iscrizione(s) and d(termine_iscrizione(s)) >= OGGI), key=lambda s: (termine_iscrizione(s), s["data"]))
    scad_tagliate = len(con) > RIQUADRO_VOCI
    con = con[:RIQUADRO_VOCI]
    scad = []
    for i, s in enumerate(con):
        t, e = termine_iscrizione(s), s["ente"]
        if s.get("scadenza"):
            nota = ""  # 21/12/2026: la nota sul termine nazionale è una sola, sotto le voci (nota_termini)
        else:
            nota = (f'<p class="r-nota">Ultimo giorno scritto da Roma Tre (iscrizioni aperte {dal_(s["iscrizioni_dal"])}{giorno_mese(s["iscrizioni_dal"])}): '
                    f'nei centri convenzionati chiedi al centro se ha un termine diverso. <a href="{COME_ISCRIVERSI[e][0]}" rel="noopener">Come ci si iscrive: pagina ufficiale {escape(e)}</a>.</p>')
        scad.append(f"""<div data-fino="{t}"{"" if i == 0 else " hidden"}>
<div class="r-data"><small>entro {il(t).strip()}</small>{" " if il(t).endswith(" ") else ""}{data_breve(t)}</div>
<div class="r-cosa">per l'esame {eb(e)} {del_(s['data'])}<strong>{giorno_mese(s['data'])}</strong></div>
<p style="margin:12px 0 0"><span class="conta {classe_conta(t, 'scad')}" data-conta="{t}" data-modo="scad">{testo_conta(t, 'scad') if i == 0 else ""}</span></p>
{nota}
</div>""")
    naz = list(dict.fromkeys(s["ente"] for s in con if s.get("scadenza")))
    nota_termini = (f'<p class="r-nota">È il termine scritto dall\'ente: la sede può chiudere prima, quindi chiedi conferma. Come ci si iscrive, sul sito ufficiale: '
                    + ", ".join(f'<a href="{COME_ISCRIVERSI[e][0]}" rel="noopener">{escape(e)}</a>' for e in naz) + '.</p>') if naz else ""
    senza = [e for e in ENTE if any(z["ente"] == e for z in mie) and not any(termine_iscrizione(s) for s in tutte_locali if s["ente"] == e)]
    if scad_tagliate:
        riserva = (f'<p data-riserva class="r-nota"{" hidden" if scad else ""}>Scadenze successive: '
                   '<a href="../../iscrizione/">scadenze a confronto</a>.</p>')
    else:
        riserva = (f'<p data-riserva class="r-nota"{" hidden" if scad else ""}>In questo momento nessun ente con sedi {a_(c)} ha un termine aperto '
                   'nel calendario: chiedi alla sede fino a quando accetta le iscrizioni.</p>')
    centro = (f'<p class="r-nota">{elenco_e(senza)}: nessun termine nazionale, la scadenza la decide ogni centro.</p>' if senza else "")
    return f"""<div class="risposta" id="prossimo-esame" style="margin-bottom:22px">
<div class="slot" data-slot><div class="r-et">{ic("cal")}Prossimo esame {a_(c)}</div>{"".join(esami)}
<p data-riserva class="r-nota"{chiaro}{" hidden" if esami else ""}>{f'Date successive: <a href="../../#date"{chiaro}>calendario completo</a>.' if tagliate else f"Nessuna nuova data pubblicata per ora dagli enti con sedi {a_(c)}."}</p>{fonte_date}</div>
<div class="slot" data-slot><div class="r-et">{ic("orologio")}Iscrizioni: prossima scadenza</div>{"".join(scad)}{riserva}{nota_termini}{centro}</div>
<div class="r-piede"><a href="#sedi">Vedi {'la sede' if len(mie) == 1 else f'le {len(mie)} sedi'} {ic("freccia")}</a></div>
</div>"""


# E4: testo proprio nelle 6 pagine città passate a zero visite da Google (Milano, Torino, Napoli, Genova, Parma, Bari): cosa serve
# per iscriversi lì, quali sedi ci sono, quanto costa, quando arrivano i risultati, errori comuni. Il testo è scritto a mano in
# dati/guida_citta.json e non contiene cifre: numeri, indirizzi, prezzi e nomi di sedi entrano solo dai segnaposto {…}, che li
# prendono dai dati del sito (sedi.json, enti.json, risultati.json, sessioni.json, cittadinanza.json, cpia.json) e ne registrano la
# fonte. Se un dato citato non c'è più (una sede tolta dall'elenco ufficiale, un prezzo cambiato) il paragrafo esce dalla pagina
# con un AVVISO: non resta online una frase non più vera. Nessun dato nuovo, nessuna data d'esame nel testo (le date stanno nelle
# schede in alto, che si aggiornano da sole).
GUIDA_CITTA = json.loads((DATI / "guida_citta.json").read_text(encoding="utf-8"))["citta"]
_RE_SEGNAPOSTO = re.compile(r"\{([^{}]+)\}")


class _ParagrafoSaltato(Exception):
    pass


def _norma_nome(t):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower())


def controlla_guida_citta():
    """Il testo scritto a mano non contiene cifre fuori dai segnaposto e parla solo di città del sito."""
    errori = []
    slug_citta = {c["slug"] for c in citta}
    for sl, g in GUIDA_CITTA.items():
        if sl not in slug_citta:
            errori.append(f"guida_citta.json: {sl} non è una città del sito")
        for blocco in g["blocchi"]:
            for testo in [blocco["titolo"]] + blocco["paragrafi"]:
                if re.search(r"\d", re.sub(r"\b(B1|A2|CELI 2 i)\b", "", _RE_SEGNAPOSTO.sub("", testo))):
                    errori.append(f"guida_citta.json: {sl}: una cifra fuori dai segnaposto in «{testo[:60]}…»")
    if errori:
        raise SystemExit("\n".join(errori))


def _guida_paragrafo(c, mie, testo, fonti):
    """Il paragrafo con i segnaposto risolti (HTML). fonti: {chiave: (nome, url, giorno ISO)} delle fonti dei dati usati.
    _ParagrafoSaltato se un dato citato non è (più) nei dati del sito."""
    prov = c["provincia"]

    def reg(nome, url, giorno):  # la stessa pagina citata due volte: resta il primo nome e il giorno di lettura più vecchio
        fonti[url] = (fonti[url][0], url, min(fonti[url][2], giorno)) if url in fonti else (nome, url, giorno)

    def lista(dove):  # "CILS", "CILS@Legnano", "tutte"
        e, _, comune = dove.partition("@")
        return [s for s in mie if (e == "tutte" or s["ente"] == e) and (not comune or s["citta"] == comune)]

    def fonte_sedi(e):
        if e != "tutte":
            x = [s for s in mie if s["ente"] == e]
            if x:
                reg(f"elenco ufficiale delle sedi {e}", x[0].get("fonte_pagina") or ENTE[e]["pagina_sedi"], min(s["verificato_il"] for s in x))
        else:
            for z in ENTE:
                fonte_sedi(z)

    def trova(e, nome):
        k = _norma_nome(nome)
        x = [s for s in mie if s["ente"] == e and _norma_nome(s["nome"]).startswith(k)]
        if not x:
            raise _ParagrafoSaltato(f"la sede {e} «{nome}» non è più nell'elenco ufficiale ({prov})")
        fonte_sedi(e)
        return x[0]

    def fonti_fatto(f, solo=None):
        for x in f["fonti"]:
            if solo is None or x["url"] == solo:
                reg(x["nome"], x["url"], f["verificato_il"])

    def uno(m):
        tipo, _, resto = m.group(1).partition(":")
        if tipo in ("n", "sedi"):  # {n:CILS} → 26; {sedi:PLIDA@Milano} → «5 sedi»
            x = lista(resto)
            if not x:
                raise _ParagrafoSaltato(f"nessuna sede per {resto} ({prov})")
            fonte_sedi(resto.partition("@")[0])
            return str(len(x)) if tipo == "n" else n_sedi(len(x))
        if tipo == "se":  # {se:PLIDA=1}: il paragrafo vale solo se il conto è questo
            dove, _, quante = resto.partition("=")
            if len(lista(dove)) != int(quante):
                raise _ParagrafoSaltato(f"le sedi {dove} non sono più {quante} ({prov})")
            return ""
        if tipo == "tuttein":  # {tuttein:PLIDA:Milano}: il paragrafo vale solo se tutte le sedi dell'ente sono in quel comune
            e, _, comune = resto.partition(":")
            if not lista(e) or len(lista(e)) != len(lista(f"{e}@{comune}")):
                raise _ParagrafoSaltato(f"le sedi {e} non sono più tutte a {comune}")
            fonte_sedi(e)
            return ""
        if tipo in ("sede", "esiste", "ind", "noind", "cap"):  # {sede:CELI:Università degli Studi di Milano|testo da mostrare}
            e, _, nome = resto.partition(":")
            nome, _, mostra = nome.partition("|")
            s = trova(e, nome)
            if tipo == "sede":
                return escape(mostra or nome)
            if tipo == "esiste":  # solo il controllo: la sede è ancora nell'elenco
                return ""
            if tipo == "noind":
                if s["indirizzo"].strip():
                    raise _ParagrafoSaltato(f"la sede {e} «{nome}» ha ora un indirizzo nell'elenco ufficiale")
                return ""
            v = (s["indirizzo"] if tipo == "ind" else s.get("cap", "")).strip().rstrip(" ,-")
            if not v:
                raise _ParagrafoSaltato(f"la sede {e} «{nome}» non ha più {'indirizzo' if tipo == 'ind' else 'CAP'} nell'elenco ufficiale")
            return escape(v[0].lower() + v[1:] if tipo == "ind" and re.match(r"(Via|Viale|Vico|Vicolo|Largo|Piazza|Piazzale|Corso|Strada|Parco) ", v) else v)
        if tipo == "comune":  # {comune:CILS:Legnano}
            e, _, nome = resto.partition(":")
            if not lista(f"{e}@{nome}"):
                raise _ParagrafoSaltato(f"nessuna sede {e} a {nome}")
            fonte_sedi(e)
            return escape(nome)
        if tipo == "costo":  # {costo:CILS} → «100 €»
            fonti_fatto(ENTE[resto]["fatti"]["costo"], ENTE[resto]["prezzo_url"])
            return f'{ENTE[resto]["prezzo_eur"]} €'
        if tipo in ("fatto", "ris", "passo"):  # {fatto:CELI:costo:90 €}: la cifra esce solo se è ancora nel testo con fonte di enti.json
            e, _, r2 = resto.partition(":")
            chiave, _, lettera = r2.partition(":")
            if tipo == "fatto":
                f = ENTE[e]["fatti"].get(chiave)
                dentro = f and lettera in f["testo"]
                if dentro:
                    fonti_fatto(f)
            elif tipo == "ris":  # {ris:CELI:ripeti:70%}: tabella di risultati.json
                R = RISULTATI["enti"][e]
                dentro = lettera in (R["tabella"].get(chiave) or "")
                fr = R["fonti"][R["fonte_risposta"]]
                reg(fr["nome"], fr["url"], fr.get("letta_il") or RISULTATI["verificato_il"])
            else:  # {passo:CILS:documenti medici}: passi di iscrizione di enti.json (qui chiave è la frase)
                lettera = r2
                P = ENTE[e].get("iscrizione_passi") or {"passi": []}
                dentro = False
                for p_ in P["passi"]:
                    if lettera in p_["x"]:
                        dentro = True
                        for x in p_["fonti"]:
                            reg(x["nome"], x["url"], P["verificato_il"])
            if not dentro:
                raise _ParagrafoSaltato(f"«{lettera}» non è più nei dati con fonte di {e} ({chiave})")
            return escape(lettera)
        if tipo == "nonscritto":  # {nonscritto:CERT.IT:risultati}: l'ente non pubblica il dato
            e, _, chiave = resto.partition(":")
            if ENTE[e]["fatti"].get(chiave):
                raise _ParagrafoSaltato(f"{e} ora pubblica «{chiave}»")
            reg(f"sito ufficiale {e}", ENTE[e]["sito"], ENTE[e].get("fatti_assenti_verificato_il") or max(x["verificato_il"] for x in ENTE[e]["fatti"].values()))
            return ""
        if tipo == "come":  # {come:PLIDA}: registra la pagina ufficiale «come ci si iscrive»
            reg(f"{COME_ISCRIVERSI[resto][1]}, come ci si iscrive", COME_ISCRIVERSI[resto][0], COME_ISCRIVERSI_LETTE)
            return ""
        if tipo == "plida_risultati":
            x = [s for s in sessioni_con_risultati("PLIDA") if d(s["data"]) >= OGGI]
            if not x:
                raise _ParagrafoSaltato("il calendario PLIDA non ha date dei risultati per le sessioni future")
            reg("calendario ufficiale PLIDA", x[0]["fonte"], min(s["verificato_il"] for s in x))
            return ""
        if tipo == "contributo":
            F = CITT["fonti"]["domanda"]
            reg(F["nome"], F["url"], F["verificato_il"])
            return f'{CITT["contributo_eur"]} €'
        if tipo == "cpia":  # {cpia:parma:SAN SECONDO PARMENSE}: il comune è tra le sedi del CPIA nell'anagrafe del Ministero
            sl, _, comune = resto.partition(":")
            dati_cpia = json.loads((DATI / "cpia.json").read_text(encoding="utf-8"))
            voce = next((x for x in dati_cpia["cpia"] if x["slug"] == sl), None)
            if not voce or not any(x["comune"] == comune for x in voce["sedi"]):
                raise _ParagrafoSaltato(f"{comune} non è tra le sedi del CPIA {sl} nell'anagrafe")
            A = dati_cpia["anagrafe"]
            reg(A["nome"], A["pagina"], A["letta_il"])
            return ""
        if tipo == "citta":  # {citta:CELI:reggio-emilia}: link a un'altra pagina città che ha sedi di quell'ente
            e, _, sl = resto.partition(":")
            x = next((z for z in citta if z["slug"] == sl), None)
            if not x or not any(s["ente"] == e for s in sedi_pagina(x)):
                raise _ParagrafoSaltato(f"la città {sl} non ha (più) sedi {e}")
            if not citta_indicizzata(x):  # 14/12/2026: la città non ha più una pagina, le sue sedi sono in /sedi/, nella provincia
                return f'<a href="../../sedi/#{ancora_sedi(x["provincia"])}">{escape(x["nome"])}</a>'
            return f'<a href="../{sl}/#sedi-{SLUG_ENTE[e]}">{escape(x["nome"])}</a>'
        if tipo == "link":  # {link:../../cpia/parma/|testo}
            href, _, txt = resto.partition("|")
            return f'<a href="{escape(href)}">{escape(txt)}</a>'
        raise SystemExit(f"guida_citta.json: segnaposto sconosciuto {{{m.group(1)}}}")

    pezzi, pos = [], 0
    for m in _RE_SEGNAPOSTO.finditer(testo):
        pezzi.append(escape(testo[pos:m.start()], quote=False))
        pezzi.append(uno(m))
        pos = m.end()
    pezzi.append(escape(testo[pos:], quote=False))
    return "".join(pezzi)


def guida_citta(c, mie):
    """Sezione «Iscriversi all'esame B1 a X» delle pagine in dati/guida_citta.json. "" per le altre città."""
    g = GUIDA_CITTA.get(c["slug"])
    if not g:
        return ""
    fonti, blocchi = {}, []
    for b in g["blocchi"]:
        paragrafi = []
        for testo in b["paragrafi"]:
            prova = dict(fonti)
            try:
                paragrafi.append(f"<p>{_guida_paragrafo(c, mie, testo, prova)}</p>")
                fonti = prova
            except _ParagrafoSaltato as e:
                print(f"AVVISO: guida di {c['nome']}, paragrafo tolto dalla pagina ({e}): «{testo[:50]}…». Aggiorna dati/guida_citta.json.")
        if paragrafi:
            if b["titolo"].startswith("Quanto costa"):  # 27/12/2026 (seconda revisione): qui il prezzo sta una volta sola, al posto della riga «Costo a X»
                paragrafi[-1] = paragrafi[-1][:-4] + ' <a href="../../costo/">Tutti i costi</a>.</p>'
                blocchi.append(f'<h3 id="costo">{escape(b["titolo"], quote=False)}</h3>' + "".join(paragrafi))
                continue
            blocchi.append(f'<h3>{escape(b["titolo"], quote=False)}</h3>' + "".join(paragrafi))
    if not blocchi:
        return ""
    per_giorno = {}
    for n, u, g_ in fonti.values():
        per_giorno.setdefault(g_, []).append(f'<a href="{escape(u)}" rel="noopener">{escape(n)}</a>')
    # una frase per giorno di lettura, sempre con «controllate il…» davanti (resta fuori dall'impronta del lastmod: _RE_CONTROLLO)
    elenco = " ".join(f'Fonti controllate {il_data(g_)}: {", ".join(v)}.' for g_, v in sorted(per_giorno.items(), reverse=True))
    return f"""<section>
<h2 id="iscriversi">{ic("matita")}{escape(g["titolo"], quote=False)}</h2>
{"".join(blocchi)}
<p class="small">{ic("doc")} {elenco}</p>
</section>"""

# ── 14/12/2026 (sera): testo locale nelle pagine città sotto le 300 parole proprie ────────────────────────────────────────────────
# AdSense ha rifiutato il sito per «contenuti di scarso valore»: le pagine città tenute avevano poco testo proprio. Per ogni città
# di dati/locale_citta.json la sezione «X in pratica» riporta solo fatti letti su una fonte: il sito della sede d'esame, la pagina
# «Cittadinanza» della Prefettura, l'anagrafe delle scuole del Ministero (sedi dei CPIA) e gli elenchi ufficiali già in sedi.json.
# Ogni blocco dichiara le sue fonti (nome, url, giorno della lettura) e la voce della città tiene le frasi copiate dalla fonte
# («citazioni»): raccolta/locale_citta.py --controlla le rilegge. Un blocco che parla di sedi degli elenchi ufficiali le dichiara
# in «sedi» (e, se serve, «n», «tutte_in», «senza»): se l'elenco cambia il blocco esce dalla pagina con un AVVISO, come nella guida.
LOCALE_CITTA = json.loads((DATI / "locale_citta.json").read_text(encoding="utf-8"))["citta"]
_RE_LINK_LOCALE = re.compile(r"\[\[([^\]|]+)\|([^\]]+)\]\]")


def controlla_locale_citta():
    """Fonti complete, citazioni legate a una fonte, niente email nel testo; ogni numero di almeno 2 cifre del testo sta in una
    citazione, in «dati» o in un indirizzo delle sedi della provincia (sedi.json)."""
    errori = []
    per_slug = {c["slug"]: c for c in citta}
    for sl, g in LOCALE_CITTA.items():
        if sl not in per_slug:
            errori.append(f"locale_citta.json: {sl} non è una città del sito")
            continue
        if sl in GUIDA_CITTA:
            errori.append(f"locale_citta.json: {sl} ha già la sezione di guida_citta.json")
        for k, f in g.get("fonti", {}).items():
            if f.get("da_sedi_json"):  # elenco ufficiale di un ente: indirizzo e giorno del controllo vengono da sedi.json
                if f["da_sedi_json"] not in ENTE or not f.get("nome"):
                    errori.append(f"locale_citta.json: {sl}: la fonte {k} non ha nome o non indica un ente")
            elif f.get("da_sessioni_json"):  # calendario ufficiale di un ente: indirizzo e giorno del controllo vengono da sessioni.json
                if not f.get("nome") or not any(x["ente"] == f["da_sessioni_json"] for x in sessioni):
                    errori.append(f"locale_citta.json: {sl}: la fonte {k} non ha nome o non indica un ente con sessioni")
            elif not f.get("nome") or not f.get("url", "").startswith("https://") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.get("letta_il", "")):
                errori.append(f"locale_citta.json: {sl}: la fonte {k} non ha nome, url https o data di lettura")
        for x in g.get("citazioni", []):
            if x.get("fonte") not in g.get("fonti", {}) or not x.get("testo"):
                errori.append(f"locale_citta.json: {sl}: citazione senza fonte o senza testo: {str(x)[:60]}")
        qui = [s for s in sedi if s["provincia"] == per_slug[sl]["provincia"]]
        cifre = [re.sub(r"\D", "", x["testo"]) for x in g.get("citazioni", [])] + [re.sub(r"\D", "", x) for x in g.get("dati", [])]
        cifre += [re.sub(r"\D", "", s["indirizzo"] + " " + s["nome"]) for s in qui]
        if not g.get("titolo") or not g.get("blocchi"):
            errori.append(f"locale_citta.json: {sl} senza titolo o senza blocchi")
        for b in g.get("blocchi", []):
            if not b.get("titolo") or not b.get("paragrafi") or not b.get("fonti") or any(k not in g.get("fonti", {}) for k in b.get("fonti", [])):
                errori.append(f"locale_citta.json: {sl}: blocco «{b.get('titolo', '')[:40]}» senza titolo, paragrafi o fonti valide")
            scadenze = [b.get("fino_al")] + [x.get("fino_al") for x in b.get("paragrafi", []) if isinstance(x, dict)]
            if any(x is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) for x in scadenze):
                errori.append(f"locale_citta.json: {sl}: «fino_al» non è una data AAAA-MM-GG nel blocco «{b.get('titolo', '')[:40]}»")
            for x in b.get("paragrafi", []):
                ses = x.get("sessione") if isinstance(x, dict) else None
                if isinstance(x, dict) and not x.get("testo"):
                    errori.append(f"locale_citta.json: {sl}: paragrafo senza testo nel blocco «{b.get('titolo', '')[:40]}»")
                if ses and not any(y["ente"] == ses["ente"] and y["data"] == ses["data"] and y.get("scadenza") == ses["scadenza"] for y in sessioni):
                    errori.append(f"locale_citta.json: {sl}: la sessione {ses['ente']} del {ses['data']} con scadenza {ses['scadenza']} non è (più) in sessioni.json")
                if ses and not any(g["fonti"].get(k, {}).get("da_sessioni_json") == ses["ente"] for k in b.get("fonti", [])):
                    errori.append(f"locale_citta.json: {sl}: il blocco «{b.get('titolo', '')[:40]}» parla del termine nazionale senza la fonte del calendario")
            for testo in [b.get("titolo", "")] + [_locale_testo(x) for x in b.get("paragrafi", [])]:
                if "@" in testo:
                    errori.append(f"locale_citta.json: {sl}: un indirizzo email nel testo «{testo[:50]}…»")
                for num in re.findall(r"\d[\d .:/-]*\d", testo):
                    for pezzo in re.findall(r"\d{2,}", num):
                        if not any(pezzo in x for x in cifre):
                            errori.append(f"locale_citta.json: {sl}: il numero {pezzo} di «{testo[:50]}…» non è nelle citazioni né nei dati")
    if errori:
        raise SystemExit("\n".join(errori))


def _locale_testo(x):
    """Testo di un paragrafo: una stringa, oppure un oggetto {"testo", "fino_al", "sessione"}."""
    return x["testo"] if isinstance(x, dict) else x


def _locale_blocco_vale(c, b, qui):
    """"" se il blocco non è scaduto («fino_al») e le sedi che cita sono ancora negli elenchi ufficiali; altrimenti il motivo per cui esce."""
    if b.get("fino_al") and date.fromisoformat(b["fino_al"]) < OGGI:
        return f"parlava di una scadenza del {data_breve(b['fino_al'])}, già passata"
    for e, nome in b.get("sedi", []):
        if not any(s["ente"] == e and _norma_nome(s["nome"]).startswith(_norma_nome(nome)) for s in qui):
            return f"la sede {e} «{nome}» non è più nell'elenco ufficiale"
    for e, quante in b.get("n", {}).items():
        if sum(1 for s in qui if e == "tutte" or s["ente"] == e) != quante:
            return f"le sedi {e} non sono più {quante}"
    if b.get("tutte_in") and any(s["citta"] != b["tutte_in"] for s in qui):
        return f"le sedi non sono più tutte a {b['tutte_in']}"
    for pezzo in b.get("senza", []):
        if any(_norma_nome(pezzo) in _norma_nome(s["nome"]) for s in qui):
            return f"negli elenchi ufficiali c'è ora una sede «{pezzo}»"
    return ""


def locale_citta(c):
    """Sezione «X in pratica» delle città di dati/locale_citta.json. "" per le altre."""
    g = LOCALE_CITTA.get(c["slug"])
    if not g:
        return ""
    qui = [s for s in sedi if s["provincia"] == c["provincia"]]
    blocchi, usate = [], []
    for b in g["blocchi"]:
        motivo = _locale_blocco_vale(c, b, qui)
        if motivo:
            print(f"AVVISO: testo locale di {c['nome']}, blocco «{b['titolo'][:40]}» tolto dalla pagina ({motivo}). Aggiorna dati/locale_citta.json.")
            continue
        # un paragrafo con «fino_al» già passato non esce; finché vale porta data-via, così il JS lo toglie il giorno dopo anche senza rigenerare
        scaduti = [x for x in b["paragrafi"] if isinstance(x, dict) and x.get("fino_al") and date.fromisoformat(x["fino_al"]) < OGGI]
        for x in scaduti:
            print(f"AVVISO: testo locale di {c['nome']}, blocco «{b['titolo'][:40]}»: tolto il paragrafo con la scadenza del {data_breve(x['fino_al'])}, già passata. Aggiorna dati/locale_citta.json.")
        vivi = [x for x in b["paragrafi"] if x not in scaduti]
        if not vivi:
            continue
        paragrafi = "".join(f"""<p{f' data-via="{x["fino_al"]}"' if isinstance(x, dict) and x.get("fino_al") else ''}>"""
                            + _RE_LINK_LOCALE.sub(lambda m: f'<a href="{escape(m.group(1))}">{m.group(2)}</a>', escape(_locale_testo(x), quote=False)) + "</p>"
                            for x in vivi)
        corpo = f'<h3>{escape(b["titolo"], quote=False)}</h3>{paragrafi}'
        blocchi.append(f'<div data-via="{b["fino_al"]}">{corpo}</div>' if b.get("fino_al") else corpo)
        usate += [k for k in b["fonti"] if k not in usate]
    if not blocchi:
        return ""
    per_giorno = {}
    for k in usate:
        f = g["fonti"][k]
        url, giorno = f.get("url"), f.get("letta_il")
        if f.get("da_sedi_json"):  # come nella guida: la pagina dell'elenco e il giorno del controllo più vecchio tra le sedi di qui
            x = [s for s in qui if s["ente"] == f["da_sedi_json"]]
            if not x:
                continue
            url, giorno = x[0].get("fonte_pagina") or ENTE[f["da_sedi_json"]]["pagina_sedi"], min(s["verificato_il"] for s in x)
        if f.get("da_sessioni_json"):  # calendario ufficiale dell'ente: indirizzo e giorno del controllo delle sue sessioni future
            x = [y for y in sessioni if y["ente"] == f["da_sessioni_json"] and date.fromisoformat(y["data"]) >= OGGI] or [y for y in sessioni if y["ente"] == f["da_sessioni_json"]]
            url, giorno = x[0]["fonte"], min(y["verificato_il"] for y in x)
        per_giorno.setdefault(giorno, []).append(f'<a href="{escape(url)}" rel="noopener">{escape(f["nome"])}</a>')
    # «lette il…» resta fuori dall'impronta del lastmod (_RE_CONTROLLO), come nella guida
    elenco = " ".join(f'Fonti lette {il_data(g_)}: {", ".join(v)}.' for g_, v in sorted(per_giorno.items(), reverse=True))
    return f"""<section>
<h2 id="in-pratica">{ic("pin")}{escape(g["titolo"], quote=False)}</h2>
{"".join(blocchi)}
<p class="small">{ic("doc")} {elenco}</p>
</section>
"""


NUMERI_PAROLA = {1: "una", 2: "due", 3: "tre", 4: "quattro", 5: "cinque", 6: "sei", 7: "sette", 8: "otto", 9: "nove", 10: "dieci"}
_RE_CPIA = re.compile(r"\bC\.?\s?P\.?\s?I\.?\s?A\b", re.I)
_RE_UNIVERSITA = re.compile(r"\b(Universit[àa]|University|Universitario|Ateneo)\b", re.I)


def _elenco(voci):
    voci = list(voci)
    return voci[0] if len(voci) == 1 else ", ".join(voci[:-1]) + " e " + voci[-1]


def _nomi_sedi(lista):
    conta = collections.Counter((s["nome"], s["ente"]) for s in lista)
    return _elenco(f"{escape(n)} ({e}{f', {k} sedi' if k > 1 else ''})" for (n, e), k in sorted(conta.items()))


def pratica_da_dati(c):
    """29/12/2026 (pacchetto finale, audit punto 4): sezione «X in pratica» per le città che non hanno né il testo locale
    (dati/locale_citta.json) né la guida (dati/guida_citta.json): oggi Roma, Bologna e Firenze. Solo fatti letti dai dati, nessuna
    affermazione locale scritta a mano: dove sono le sedi (sedi.json: comune ed ente di ogni sede), quante sono CPIA o università (dal
    nome ufficiale della sede), quali enti mancano in provincia e dove sono le loro sedi più vicine nella stessa regione."""
    if c["slug"] in LOCALE_CITTA or c["slug"] in GUIDA_CITTA or not c.get("capoluogo", True):
        return ""
    qui = [s for s in sedi if s["provincia"] == c["provincia"]]
    if len(qui) < 3:
        return ""
    nome, a_c = escape(c["nome"]), a_(c)
    in_c = [s for s in qui if nel_capoluogo(s, c)]
    fuori = collections.Counter(s["citta"] for s in qui if s not in in_c)
    per_ente = collections.Counter(s["ente"] for s in qui)
    blocchi = []
    # 1) dove sono
    righe_enti = _elenco(f"{n} {e}" for e, n in sorted(per_ente.items(), key=lambda x: (-x[1], x[0])))
    if fuori:
        altri = _elenco(f"{escape(t)} ({n})" for t, n in sorted(fuori.items(), key=lambda x: (-x[1], x[0])))
        dove = (f"In provincia di {escape(nome_provincia(c))} gli elenchi ufficiali dei quattro enti contano {n_sedi(len(qui))}: {righe_enti}. "
                f"Di queste, {len(in_c)} sono {a_c} e {len(qui) - len(in_c)} in {len(fuori)} {'comune' if len(fuori) == 1 else 'comuni'} della provincia: {altri}. "
                f"Chi abita fuori città può quindi cercare prima nel proprio comune, nell'elenco qui sotto.")
    else:
        dove = (f"In provincia di {escape(nome_provincia(c))} gli elenchi ufficiali dei quattro enti contano {n_sedi(len(qui))}: {righe_enti}. "
                f"Gli elenchi ufficiali le indicano tutte {a_c}.")
    in_c_ente = collections.Counter(s["ente"] for s in in_c)
    dettaglio = _elenco(f"{in_c_ente[e]} su {per_ente[e]} per il {e}" for e in sorted(per_ente, key=lambda e: -per_ente[e]))
    blocchi.append((f"Dove sono le {len(qui)} sedi", f"<p>{dove}</p>" + (f"<p>Nel solo comune di {nome} le sedi sono {dettaglio}.</p>" if fuori else "")))
    # 2) che tipo di sedi (dal nome ufficiale)
    cpia = [s for s in qui if _RE_CPIA.search(s["nome"])]
    univ = [s for s in qui if _RE_UNIVERSITA.search(s["nome"])]
    altre = len(qui) - len({id(s) for s in cpia + univ})
    tipo = []
    if cpia:
        tipo.append(f"{NUMERI_PAROLA.get(len(cpia), len(cpia))} {'ha' if len(cpia) == 1 else 'hanno'} nel nome «CPIA», cioè sono centri provinciali per "
                    f"l'istruzione degli adulti, scuole statali ({_nomi_sedi(cpia)})")
    if univ:
        tipo.append(f"{NUMERI_PAROLA.get(len(univ), len(univ))} {'è' if len(univ) == 1 else 'sono'} di un'università o di un istituto universitario "
                    f"({_nomi_sedi(univ)})")
    if tipo:
        blocchi.append(("Che sedi sono", f"<p>Dal nome scritto negli elenchi ufficiali, delle {len(qui)} sedi {'; '.join(tipo)}. Le altre {altre} sono gli altri "
                        f"centri autorizzati dagli enti, con nomi e forme diverse. Il prezzo (tranne il {ENTE['CILS']['prezzo_esame']}, "
                        f"{ENTE['CILS']['prezzo_eur']} € in ogni sede) e la scadenza d'iscrizione li decide ogni sede: chiedili prima di iscriverti. "
                        f"<a href=\"../../cpia/\">Cosa sono i CPIA e dove sono</a>.</p>"))
    # 3) enti che mancano in provincia: sedi dello stesso ente nella stessa regione
    regione = regione_di(c)
    mancano = [e for e in ENTE if e not in per_ente]
    righe = []
    for e in mancano:
        vicine = collections.Counter(s["provincia"] for s in sedi if s["ente"] == e and s.get("regione") == regione)
        if vicine:
            n_v = sum(vicine.values())
            righe.append(f"per il {e} non c'è nessuna sede in provincia; in {escape(regione)} {'ce n' + chr(39) + 'è una' if n_v == 1 else f'ce ne sono {n_v}'}, in provincia di "
                         + _elenco(f"{escape(p)} ({n})" for p, n in sorted(vicine.items(), key=lambda x: (-x[1], x[0]))))
        else:
            righe.append(f"per il {e} non c'è nessuna sede né in provincia né in {escape(regione)}")
    soli = [e for e, n in per_ente.items() if n == 1]
    for e in soli:
        s1 = next(s for s in qui if s["ente"] == e)
        righe.append(f"per il {e} c'è una sede sola, {escape(s1['nome'])} ({escape(s1['citta'])}): se non ha posto, l'alternativa è un altro ente")
    if righe:
        blocchi.append(("Gli enti con poche sedi", "<p>" + "; ".join(r[0].upper() + r[1:] if i == 0 else r for i, r in enumerate(righe))
                        + ". Per la cittadinanza vale il certificato B1 di ognuno dei quattro enti: "
                        "<a href=\"../../esempi/confronto/\">le differenze tra CILS, CELI, PLIDA e CERT.IT</a>.</p>"))
    corpo = "".join(f"<h3>{t}</h3>{p}" for t, p in blocchi)
    per_giorno = {}
    for e in sorted(per_ente):
        x = [s for s in qui if s["ente"] == e]
        url = x[0].get("fonte_pagina") or ENTE[e]["pagina_sedi"]
        per_giorno.setdefault(min(s["verificato_il"] for s in x), []).append(f'<a href="{escape(url)}" rel="noopener">elenco ufficiale delle sedi {e}</a>')
    for e in mancano:  # le cifre di un ente assente in provincia vengono dal suo elenco nazionale: anche lui tra le fonti, con la sua data
        x = [s for s in sedi if s["ente"] == e]
        if x:
            per_giorno.setdefault(max(s["verificato_il"] for s in x), []).append(
                f'<a href="{escape(ENTE[e]["pagina_sedi"])}" rel="noopener">elenco ufficiale delle sedi {e}</a>')
    elenco = " ".join(f'Fonti lette {il_data(g_)}: {", ".join(v)}.' for g_, v in sorted(per_giorno.items(), reverse=True))
    return f"""<section>
<h2 id="in-pratica">{ic("pin")}{nome} in pratica: dove sono le sedi e quali enti ci sono</h2>
{corpo}
<p class="small">{ic("doc")} {elenco} I conti sono nostri, sugli elenchi.</p>
</section>
"""


def pagina_citta(c, prossime):
    qui = [s for s in sedi if s["provincia"] == c["provincia"]]
    in_citta = [s for s in qui if nel_capoluogo(s, c)]
    prov = escape(nome_provincia(c))
    di_prov = di_(nome_provincia(c))
    in_prov = [s for s in qui if s not in in_citta]
    regione = regione_di(c)
    capoluogo = c.get("capoluogo", True)
    cap = None if capoluogo else next((x for x in citta if x["provincia"] == c["provincia"] and x.get("capoluogo", True)), None)
    # Dal 9/11/2026 la pagina di un comune che non è capoluogo parla solo delle sedi del comune (enti, date, domande); il resto della
    # provincia sta nella pagina del capoluogo. Senza pagina del capoluogo restano le sedi della provincia, come prima.
    solo_comune = not capoluogo and cap is not None
    locale = in_citta if solo_comune else qui
    # 26/11/2026: sessioni che nessuna sede di qui farà (avviso ufficiale della sede): fuori da «Prossimo esame», titolo e description
    avvisi_qui = avvisi_di(locale)
    saltate = sessioni_saltate(locale)
    tutte_le_sessioni = len(prossime)
    prossime = [s for s in prossime if (s["ente"], s["data"]) not in saltate]
    blocchi = []
    for e in enti_per_data(list(ENTE), prossime):
        lista = [s for s in in_citta if s["ente"] == e]
        tutte = (f'<a href="../../ente/{SLUG_ENTE[e]}/#{slug(regione)}">{escape(regione)}</a>' if regione else "")
        if lista:
            blocchi.append(f'<h3 id="sedi-{SLUG_ENTE[e]}">{eb(e)} {e} {a_(c)} ({len(lista)})</h3>{sedi_con_fonte(lista, tutte, corta=True)}')
        elif not solo_comune and any(s["ente"] == e for s in in_prov):
            blocchi.append(f'<h3 id="sedi-{SLUG_ENTE[e]}">{eb(e)} {e} in provincia {di_prov}</h3>'
                           f'{sedi_con_fonte([s for s in in_prov if s["ente"] == e], tutte, corta=True)}')
    mancano = [e for e in ENTE if not any(s["ente"] == e for s in locale)]
    if solo_comune:
        if in_prov:
            blocchi.append(f'<p>{"L\'altra sede" if len(in_prov) == 1 else f"Le altre {len(in_prov)} sedi"} della provincia {di_prov} '
                           f'{"è" if len(in_prov) == 1 else "sono"} nella pagina di {link_citta(cap, ancora="#sedi")}.</p>')
    else:
        altre_prov = [s for s in in_prov if any(x["ente"] == s["ente"] for x in in_citta)]
        if altre_prov:
            blocchi.append(f'<details><summary>Altre sedi in provincia {di_prov} ({len(altre_prov)}){ic("giu")}</summary>'
                           + "".join(f'<p><strong>{eb(e)} {e}</strong></p>{sedi_con_fonte([s for s in altre_prov if s["ente"] == e], corta=True)}'
                                     for e in ENTE if any(s["ente"] == e for s in altre_prov))  # 21/12/2026: una riga «Fonte» per ente
                           + '</details>')
    nota_mancano = ""
    if mancano and not regione:  # 21/12/2026: con la regione lo dicono già «altri enti vicino» e la domanda frequente
        dove_m = a_(c) if solo_comune else f"in provincia {di_prov}"
        nota_mancano = (f'<p class="small">{dove_m[0].upper() + dove_m[1:]} non risultano sedi {elenco_e(mancano)}: '
                        f'guarda le sedi vicine nelle pagine {elenco_e(f"<a href=\"../../ente/{SLUG_ENTE[e]}/#{ancora_regione(e, regione)}\">{e}</a>" for e in mancano)}.</p>')
    ordinate = sorted(citta_in_indice(), key=lambda x: x["nome"])
    vicine = [x for x in ordinate if x != c and regione and regione_di(x) == regione]
    altre = "".join(f'<a href="../{x["slug"]}/">{escape(x["nome"])}</a>'
                    for x in sorted(principali(), key=lambda x: x["nome"]) if x != c and x not in vicine)
    altre += f'<a href="../../sedi/">Tutte le sedi, provincia per provincia</a>'
    vicine_html = (f'<h3>{ic("pin")}In {escape(regione)}</h3><div class="altre">{"".join(f"<a href=\"../{x["slug"]}/\">{escape(x["nome"])}</a>" for x in vicine)}</div><h3>Altre città in Italia</h3>'
                   if vicine else "")
    mie = qui if capoluogo else in_citta  # le sedi che la pagina conta come sue
    enti_qui = [e for e in ENTE if any(s["ente"] == e for s in mie)]
    conteggio = ", ".join(f"{sum(1 for s in mie if s['ente'] == e)} {e}" for e in enti_qui)
    if capoluogo:
        dove = f"{"A" + a_(c)[1:]} e provincia {'c\'è' if len(mie) == 1 else 'ci sono'} <strong>{n_sedi(len(mie))}</strong>"
        in_piu = ""
    else:
        dove = f"{"A" + a_(c)[1:]} {'c\'è' if len(mie) == 1 else 'ci sono'} <strong>{n_sedi(len(mie))}</strong>"
        in_piu = (f" In provincia {di_prov} {'ce n\'è un\'altra' if len(in_prov) == 1 else f'ce ne sono altre {len(in_prov)}'}"
                  + (f', vedi anche la pagina di {link_citta(cap)}.' if cap else ".")) if in_prov else ""
    vicine_griglia = "".join(
        f'<a href="../{x["slug"]}/">{ic("pin")}<span>{escape(x["nome"])}<small>{n_sedi(sedi_di(x))}</small></span></a>' for x in citta_vicine(c))
    vicine_titolo = "Sedi nelle città vicine" if c["slug"] in VICINE else f"Sedi in altre città: {escape(regione)}"
    # Date (12/11/2026): le schede «ente per ente» (prossimi esami e termini degli enti con sedi qui) bastano; l'elenco completo
    # delle sessioni, uguale in tutte le 94 città, è solo nel calendario della home (prima c'era anche qui: testo ripetuto).
    enti_prov = [e for e in ENTE if any(s["ente"] == e for s in locale)]
    locali = [s for s in prossime if s["ente"] in enti_prov]
    # 12/11/2026 (revisione AdSense): in alto ci sono direttamente le schede «ente per ente» degli enti con sedi qui; la scheda unica
    # «Prossimo esame / Iscrizioni ancora aperte» ripeteva le stesse date (circa 200 parole uguali in ogni città) e resta solo in home.
    fonti_date = []
    for e in enti_per_data(enti_prov, prossime):
        s = next((x for x in locali if x["ente"] == e), None)
        if s:
            fonti_date.append(f'<a href="{escape(s["fonte"])}" rel="noopener">{e}</a>')
    controllo = max((s["verificato_il"] for s in locali), default=None)
    # 19/11/2026: una città può restare senza sessioni future (date tutte passate): niente elenco di fonti vuoto.
    nota_date = (f'<p class="small">{ic("doc")} ' + (f'Fonti: calendari ufficiali {elenco_e(fonti_date)}'
                 f'{", controllati il " + data_breve(controllo) if controllo else ""}. ' if fonti_date else '')
                 + f'<a href="../../#date">Calendario completo: tutte le {tutte_le_sessioni} sessioni di CILS, CELI, PLIDA e CERT.IT</a>.'
                 + (f' <a href="../../iscrizione/">{RIGA_ISCRIZIONE}</a>.' if c["slug"] in CITTA_ISCRIZIONE else "") + '</p>')
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Città", "../../#citta"), (c["nome"], None))}
<h1>Esame B1 per la cittadinanza {a_(c)}: {n_sedi(len(mie))}, date e scadenze {anni(prossime)}</h1>
{riquadro_prossimo(c, locali, mie) if c["slug"] in CITTA_RIQUADRO else ""}<p class="lead">{dove}: {conteggio}.{in_piu}
{passi_citta(c, enti_prov, locale, cap, len(in_prov))}</p>
{adesso_citta(c, locali, mie, in_citta)}<div id="date">
{date_citta(c, enti_prov, locali, tutte_le_sessioni, mie)}{"" if guida_con_costo(c) else costo_citta_riga(c, enti_prov)}{''.join(f'<div class="avviso" id="avviso-sedi">{ic("attenzione")}<div>{testo_avviso(a, False)}</div></div>' for a in avvisi_qui)}
</div>
</section>
<section>
<h2 id="sedi">{ic("edificio")}Sedi d'esame {a_(c)}</h2>
{"".join(blocchi) or "<p>Nessuna sede trovata nelle fonti ufficiali.</p>"}
{nota_mancano}{altri_enti_vicino(c, mancano, regione) if regione else ""}{nota_sede(c)}
{riga_sei_una_sede("../../", breve=True)}
</section>
{guida_citta(c, mie)}{locale_citta(c)}{pratica_da_dati(c)}{sezione_dopo_b1(c, breve=solo_comune)}"""
    # 27/12/2026 (piano di recupero 5.2): via le schede «Prossime date a X, ente per ente» (date nazionali ripetute in 27 pagine), il
    # riquadro «Preparati alla prova orale» e le domande frequenti fatte con lo stesso modello in ogni città (costo nazionale, enti che
    # mancano, dove si presenta la domanda): le stesse cose stanno nel calendario, in /costo/, nelle sedi vicine e nel blocco Prefettura.
    # 21/12/2026 (somiglianza tra pagine città): modulo «Avvisami» e navigazione (città vicine, guide, altre città) sono uguali o quasi in
    # tutte le pagine città e non sono il contenuto della pagina: stanno dopo il <main>, nella stessa colonna, come <aside> e <nav>.
    # Link e modulo restano identici a prima.
    dopo_main = f"""<div class="due">
<nav aria-label="Città vicine e guide">
{f'<section><h2 id="vicine">{ic("pin")}{vicine_titolo}</h2><div class="griglia">{vicine_griglia}</div></section>' if vicine_griglia else ""}
<section>
<h2 id="guide">{ic("info")}Prima e dopo l'esame: le guide</h2>
{link_guide("../../", dopo_b1=False)}
</section>
<section><h2>{ic("pin")}Altre città</h2>{vicine_html}<div class="altre">{altre}</div></section>
</nav>
<aside>
{modulo(c['nome'])}
</aside>
</div>"""
    # Titolo con la prossima data degli enti che hanno sedi qui: si aggiorna da solo a ogni rigenerazione (dati/sessioni.json).
    a_c = f"{'ad' if c['nome'][0] == 'A' else 'a'} {c['nome']}"  # come a_(), senza escape: titolo e description li passa escape() in pagina()
    p = prossima_di(prossime, enti_qui)
    dove_d = f"{a_c} e provincia" if capoluogo else a_c
    # 29/12/2026 (pacchetto finale, audit punto 6): titolo stabile, uguale all'H1 nel senso (numero di sedi da dati/sedi.json, anni delle
    # sessioni in programma), senza «prossima data»: la data resta nel riquadro in cima alla pagina.
    # Stessa forma in tutte le 27 città, senza « | EsameB1» (non ci sta in tutte): se il nome è lungo, senza «Esame» davanti.
    titolo = next(v for v in (f"Esame B1 cittadinanza {a_c}: {n_sedi(len(mie))}, date e scadenze {anni(prossime)}",
                              f"B1 cittadinanza {a_c}: {n_sedi(len(mie))}, date e scadenze {anni(prossime)}",
                              f"B1 cittadinanza {a_c}: {n_sedi(len(mie))}, date {anni(prossime)}") if len(unescape(v)) <= MAX_TITOLO)
    if p:
        prossimo_d = f"prossimo esame {il(p['data'])}{giorno_mese(p['data'])} ({p['ente']})"
    else:
        prossimo_d = "date d'esame"
    quante = f"{n_sedi(len(mie))} {enti_qui[0]}" if len(enti_qui) == 1 else f"{n_sedi(len(mie))} ({conteggio})"
    quali = f"{n_sedi(len(mie))} {enti_qui[0]}" if len(enti_qui) == 1 else f"{n_sedi(len(mie))} ({', '.join(enti_qui)})"
    descr = descrizione_pagina(
        f"Esame di italiano B1 per la cittadinanza {dove_d}: {quante}, {prossimo_d}, scadenze, costi e contatti.",
        f"Esame di italiano B1 per la cittadinanza {dove_d}: {quali}, {prossimo_d}, scadenze e contatti.",
        f"Esame B1 cittadinanza {dove_d}: {quali}, {prossimo_d}, scadenze e contatti delle sedi.",
        f"Esame B1 cittadinanza {dove_d}: {n_sedi(len(mie))}, {prossimo_d}, scadenze e contatti delle sedi.")
    pagina(f"citta/{c['slug']}/index.html", titolo, descr, corpo, None, dopo_main=dopo_main)  # 27/12/2026: senza FAQ, senza FAQPage


# Come la gente cerca ogni esame (Google, suggerimenti di ricerca del 12/10/2026).
NOME_RICERCA = {"CILS": "CILS B1 Cittadinanza", "CELI": "CELI B1 cittadinanza", "PLIDA": "PLIDA B1 per la cittadinanza",
                "CERT.IT": "CERT.IT B1 cittadinanza (Roma Tre)"}


SEDI_ELENCO_ENTE = 50


def pagina_ente(e, prossime):
    sigla = e["sigla"]
    sue = [s for s in sedi if s["ente"] == sigla]
    regioni = sorted({s["regione"] for s in sue})
    # 29/12/2026 (pacchetto finale, audit punto 9): al posto delle schede di tutte le sedi (fino a 376, 240 KB di pagina) il conto per
    # regione e provincia, con il link alla stessa provincia in /sedi/, dove ci sono indirizzi, telefoni e mappe. Fonte una volta.
    # Gli enti con poche sedi (fino a SEDI_ELENCO_ENTE: oggi CERT.IT, 32) tengono l'elenco completo, che pesa poco.
    def _prov(r):
        pr = collections.Counter(s["provincia"] for s in sue if s["regione"] == r)
        return " · ".join(f'<a href="../../sedi/#{ancora_sedi(p)}">{escape(p.split("/")[0])}</a> {n}' for p, n in sorted(pr.items()))
    # l'indice nazionale delle sedi dell'ente: per il CILS la pagina «Italia» che raccolta/raccogli.py legge (URL_SEDI_IT), per gli altri
    # la pagina delle sedi di dati/enti.json; non la pagina di una regione (indirizzo: raccolta/raccogli.py, «cils_italia»)
    fonte_el = "https://cils.unistrasi.it/1/84/68/Italia.htm" if sigla == "CILS" else e["pagina_sedi"]
    blocchi = ('<div class="tab-wrap"><table class="conf"><thead><tr><th scope="col">Regione</th><th scope="col">Sedi</th>'
               '<th scope="col">Province (sedi)</th></tr></thead><tbody>'
               + "".join(f'<tr id="{slug(r)}"><td><a href="../../sedi/#regione-{slug(r)}"><strong>{escape(r)}</strong></a></td>'
                         f'<td data-l="Sedi">{sum(1 for s in sue if s["regione"] == r)}</td><td data-l="Province">{_prov(r)}</td></tr>' for r in regioni)
               + f'</tbody></table></div><p>Indirizzi, telefoni, email e mappa di ogni sede: <a href="../../sedi/">sedi d\'esame B1, provincia per provincia</a>.</p>'
               f'<p class="small">{ic("doc")} Fonte: <a href="{escape(fonte_el)}" rel="noopener">elenco ufficiale delle sedi {escape(sigla)}</a>, '
               f'letto il {data_breve(max(s["verificato_il"] for s in sue))}.</p>') if len(sue) > SEDI_ELENCO_ENTE else "".join(
        f'<details id="{slug(r)}"><summary>{escape(r)} ({sum(1 for s in sue if s["regione"] == r)}){ic("giu")}</summary>'
        f'{sedi_con_fonte([s for s in sue if s["regione"] == r])}</details>'  # 27/12/2026: la fonte una volta per regione
        for r in regioni)
    date_ente = [s for s in prossime if s["ente"] == sigla]
    nome_r = NOME_RICERCA[sigla]
    breve = e.get("fatti", {}).get("costo", {}).get("breve", "")
    citta_ente = [(c, sum(1 for s in sedi_pagina(c) if s["ente"] == sigla)) for c in sorted(citta, key=lambda c: c["nome"])]
    citta_link = "".join(f'<a href="../../citta/{c["slug"]}/">{escape(c["nome"])} ({n})</a>' for c, n in citta_ente if n and citta_indicizzata(c))
    # 27/12/2026 (seconda revisione): i tempi dei risultati, tolti dalle domande frequenti, stanno nella scheda «Risultati» quando la
    # scheda non li dice già: CELI, l'eccezione del regolamento; PLIDA, le due date del calendario per la prossima sessione.
    rt = RISULTATI["enti"][sigla]
    rt_fonti = [{"nome": rt["fonti"][k]["nome"], "url": rt["fonti"][k]["url"]} for k in rt["voci"].get("tempi", {}).get("fonti", [])]
    agg = None
    if sigla == "CELI" and rt["voci"]["tempi"].get("testo"):
        agg = (escape(re.split(r"(?<=\.) ", rt["voci"]["tempi"]["testo"])[-1]), rt_fonti)
    elif sigla == "PLIDA":
        sp = next((x for x in date_ente if x.get("risultati_urgenti") and d(x["data"]) >= OGGI), None)
        if sp:
            agg = (f'Quando escono: il calendario PLIDA scrive due date per ogni sessione. Per l\'esame {del_(sp["data"])}{data_breve(sp["data"])}: '
                   f'risultati urgenti {il(sp["risultati_urgenti"])}{data_breve(sp["risultati_urgenti"])}, risultati ordinari '
                   f'{il(sp["risultati_ordinari"])}{data_breve(sp["risultati_ordinari"])}. Il calendario non spiega la differenza: chiedila al centro.', rt_fonti)
    fatti = "".join(scheda_fatto(e, k, bottone=("Vedi il tuo risultato" if k == "risultati" else "Apri la prova" if k == "esempi" else None),
                                 aggiunta=agg if k == "risultati" else None)
                    for k in VOCI_FATTI if k in e.get("fatti", {}) or k in ("costo", "risultati"))
    faq = faq_ente(e, date_ente, sue, regioni)  # 11/11/2026: domande frequenti con FAQPage (stesso testo visibile)
    faq_html = "".join(domanda(escape(q), escape(a)) for q, a in faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), (sigla, None))}
<span class="occhiello">{ic("scudo")}{escape(e['ente'])}</span>
<h1>{escape(nome_r)}: date, costo e sedi in Italia</h1>
<p class="lead">{escape(e['cittadinanza'])} {escape(e['iscrizione'])}</p>
<ul class="cifre"><li>{eb(sigla)}<span>{escape(e['nome'])}</span></li>
<li>{ic("web")}<a href="{escape(e['sito'])}" rel="noopener">sito ufficiale</a></li>
<li>{ic("cal")}<a href="{escape(e['pagina_date'])}" rel="noopener">calendario ufficiale</a></li>
<li>{ic("lista")}<a href="{escape(e['pagina_sedi'])}" rel="noopener">elenco ufficiale delle sedi</a></li>
<li>{ic("libro")}<a href="../../esempi/{SLUG_ENTE[sigla]}/">Prove d'esempio {escape(sigla)}</a></li>
<li>{ic("ok")}<a href="../../risultati/{SLUG_RISULTATI[sigla]}/">Risultati {escape(sigla)}</a></li></ul>
</section>
{cils_cittadinanza(prossime) if sigla == "CILS" else ""}<div class="due">
<section>
<h2 id="date">{ic("cal")}Prossime date {escape(sigla)} (livello B1)</h2>
{lista_sessioni(date_ente, con_filtri=False, fonte_unica=True) if date_ente else f"<p>{escape(senza_date(sigla))}</p>"}
</section>
<aside>{modulo()}</aside>
</div>
<section>
<h2 id="in-breve">{ic("info")}{escape(sigla)} B1 in breve: costo, durata, risultati</h2>
<div class="fatti">{fatti}</div>
<p><a href="../../esempi/{SLUG_ENTE[sigla]}/">{ic("libro")} Prove d'esempio {escape(sigla)}: PDF e audio ufficiali, com'è fatto l'esame prova per prova, punteggio per superare</a></p>{(chr(10) + f'<p><a href="../../esempi/celi-2/">{ic("archivio")} CELI 2 e CELI 2 i (B1): i file del CVCL, uno per uno</a></p>') if sigla == "CELI" else ""}
<p><a href="../../risultati/{SLUG_RISULTATI[sigla]}/">{ic("ok")} Risultati {escape(sigla)}: dove vederli, quando escono, punteggio e cosa fare se non superi</a></p>
</section>
<section>
<h2 id="iscrizione">{ic("lista")}Come ti iscrivi al {escape(sigla)} B1, passo per passo</h2>
<ol class="passi">{passi_iscrizione(e, date_ente, "../../")}</ol>
<p><a href="../../iscrizione/">{ic("orologio")} {RIGA_ISCRIZIONE}</a></p>
</section>
<section>
<h2 id="prepararsi">{ic("libro")}Come prepararti</h2>
<div class="griglia link3"><a href="../../esempi/{SLUG_ENTE[sigla]}/">{ic("libro")}<span>Prova d'esempio {escape(sigla)}<small>PDF e audio ufficiali, gratis</small></span></a><a href="../../esempi/simulazione/">{ic("orologio")}<span>Simulazione con il cronometro<small>le prove con i tempi veri</small></span></a><a href="../../esempi/prova-scritta/">{ic("matita")}<span>La prova scritta<small>tracce, parole, criteri</small></span></a><a href="../../esenzioni-e-domande/">{ic("voce")}<span>L'orale<small>com'è e quanto dura</small></span></a></div>
{libro_sito("../../", "libro-ente-" + SLUG_ENTE[sigla])}
</section>
<section>
<h2 id="sedi">{ic("edificio")}Sedi {escape(sigla)} in Italia ({len(sue)})</h2>
{f'<p class="small" style="margin:0 0 8px">Nelle città con una pagina dedicata (con le date e la lista email):</p><div class="altre" style="margin-bottom:18px">{citta_link}</div>' if citta_link else ""}
{blocchi}
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti sul {escape(sigla)} B1</h2>
{faq_html}
</section>"""
    periodo = f" {anni(date_ente)}" if date_ente else ""
    corto = nome_r.split(" (")[0]  # "CERT.IT B1 cittadinanza (Roma Tre)" → "CERT.IT B1 cittadinanza"
    p = prossima_di(date_ente)
    if p:  # titolo con la prossima data dell'ente: si aggiorna da solo a ogni rigenerazione
        titolo = titolo_pagina(*[f"{n}: prossima data {q}{s}" for n, q, s in (
            (nome_r, data_breve(p["data"]), f", {len(sue)} sedi"), (corto, data_breve(p["data"]), f", {len(sue)} sedi"),
            (nome_r, data_breve(p["data"]), ""), (corto, data_breve(p["data"]), ""), (corto, giorno_mese(p["data"]), ""))])
        prossimo = f"Prossimo esame {sigla} B1 {il(p['data'])}{data_breve(p['data'])}: {p['esami'][0]}."
        pc = next((x for x in date_ente if x["tipo"] == "cittadinanza"), None)  # es. CELI: prima il CELI 2, poi il CELI 2 i cittadinanza
        if pc and pc is not p:
            prossimo += f" {pc['esami'][0].replace(' (B1)', '')} {il(pc['data'])}{data_breve(pc['data'])}."
    else:
        titolo = titolo_pagina(f"{nome_r}: date, costo e {len(sue)} sedi", f"{corto}: date, costo e {len(sue)} sedi")
        prossimo = "Nessuna nuova data pubblicata per ora."
    costo_d = "costo deciso dal centro" if breve.startswith("lo decide") else f"costo {breve}" if breve else "costo"
    # 14/12/2026, solo CILS: la description dice che la pagina spiega quale certificato vale. Nessun termine d'iscrizione qui: scadrebbe tra una pubblicazione e l'altra.
    con_termine = ((f"{corto}: prossimo esame {il(p['data'])}{data_breve(p['data'])}. Quale certificato vale per la cittadinanza, "
                    f"costo {e['prezzo_eur']} €, risultati e {len(sue)} sedi.",) if sigla == "CILS" and p else ())
    descr = descrizione_pagina(*con_termine,
        f"{prossimo} Date{periodo}, scadenze, {costo_d}, durata, risultati e le {len(sue)} sedi {sigla} in Italia per regione.",
        f"{prossimo} Date, scadenze, {costo_d}, risultati e {len(sue)} sedi {sigla} per regione.",
        f"{prossimo} Scadenze, {costo_d} e {len(sue)} sedi {sigla} per regione.",
        f"{prossimo} Date, costo e {len(sue)} sedi {sigla} per regione.",
        f"{prossimo} Date{periodo}, scadenze, {costo_d}, risultati e {len(sue)} sedi {sigla} per regione.",
        f"{prossimo} Date, scadenze, costo, risultati e {len(sue)} sedi {sigla} per regione.")
    jsonld = jsonld_sessioni(date_ente) if date_ente else {"@context": "https://schema.org", "@graph": []}
    jsonld["@graph"].append(faq_jsonld([(escape(q), escape(a)) for q, a in faq]))
    pagina(f"ente/{SLUG_ENTE[sigla]}/index.html", titolo, descr, corpo, jsonld)


def come_funziona():
    righe = "".join(
        f"<tr><td>{eb(e['sigla'])}<br><span class='small'>{escape(e['ente'])}</span></td>"
        f"<td>{escape(e['cittadinanza'])}</td><td>{sum(1 for s in sedi if s['ente'] == e['sigla'])}</td>"
        f"<td><a href='../ente/{SLUG_ENTE[e['sigla']]}/'>date e sedi</a></td></tr>" for e in enti)
    # Fonti per "si può fare online?": FAQ PLIDA, regole del giorno d'esame CILS e CELI, svolgimento CERT.IT.
    online_fonti = []
    for e in enti:
        f = e.get("fatti", {}).get("nota" if e["sigla"] in ("PLIDA", "CERT.IT") else "documenti")
        if f:
            online_fonti.append(f["fonti"][0])
    online_link = " · ".join(f'<a href="{escape(x["url"])}" rel="noopener">{escape(x["nome"])}</a>' for x in online_fonti)
    faq = [
        ("Quanto dura in tutto l'esame B1?",
         "Lo scritto dura da 1 ora e 30 minuti (CERT.IT) a 2 ore e 20 minuti (CELI e PLIDA); il CILS B1 Cittadinanza circa 1 ora e 50 minuti. "
         'Poi c\'è l\'orale, di 10-15 minuti. <a href="#durata">I tempi di ogni prova</a>.'),
        ("Cosa devo portare il giorno dell'esame?",
         "Un documento d'identità valido. Al CILS serve una penna nera; al CELI una penna nera o blu, e telefono, dizionario e libri si consegnano all'ingresso. "
         "Per il PLIDA devi avere già un account sul sito dell'ente. La sede ti dice se serve altro."),
        ("Il B1 Cittadinanza è diverso dal B1 normale?",
         "CILS e CELI hanno un esame B1 pensato per la cittadinanza (CILS B1 Cittadinanza, CELI 2 i cittadinanza). Anche il B1 normale degli stessi enti, "
         'il PLIDA B1 e il CERT.IT B1 sono certificati di livello B1. <a href="../esempi/confronto/">I 4 esami a confronto</a>.'),
        ("Si può fare l'esame online?",
         "No. Tutti e quattro gli enti fanno l'esame in presenza, in una sede d'esame. A Roma Tre lo scritto del CERT.IT B1 si fa al computer, ma sempre in sede."),
        ("Dove trovo una prova d'esempio?",
         'Ogni ente pubblica gratis una prova d\'esempio ufficiale, con audio e soluzioni. <a href="../esempi/">Le prove d\'esempio ente per ente</a>.'),
    ]
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Come funziona", None))}
<h1>Esame B1 per la cittadinanza: come funziona, quanto dura, cosa portare</h1>
<p class="lead"><strong>L'esame B1 ha 4 prove: ascolto, lettura, scrittura e orale.</strong> Si fa solo in presenza, in una sede d'esame.
Lo scritto dura da 1 ora e 30 minuti a 2 ore e 20 minuti secondo l'ente, l'orale 10-15 minuti: al CILS di solito lo stesso giorno, per gli altri enti il giorno lo dice la sede.
Ci si iscrive presso la sede, che indica prezzo, documenti e scadenza. Qui sotto i dettagli di ogni ente, con le fonti.</p>
</section>
<h2>{ic("info")}Chi deve fare l'esame</h2>
<p>Dal 4 dicembre 2018 chi chiede la cittadinanza italiana <strong>per residenza o per matrimonio</strong> deve dimostrare di conoscere l'italiano
almeno al livello B1 (art. 9.1 della legge 91/1992). Si può farlo con un titolo di studio italiano oppure con un certificato di un ente riconosciuto.
Fonte: <a href="{PREFETTURA}" rel="noopener">Prefettura – Ministero dell'Interno</a>. Chi ha firmato l'accordo di integrazione o ha il permesso UE di lungo periodo è esente:
<a href="../esonero-test-italiano/">chi è esonerato, secondo la legge e il Ministero</a>. Per il tuo caso specifico chiedi alla Prefettura: questo sito non dà consulenza.</p>
<h2>{ic("scudo")}I 4 enti principali</h2>
<div class="tab-wrap"><table class="conf"><thead><tr><th>Ente</th><th>Esame per la cittadinanza</th><th>Sedi in Italia</th><th></th></tr></thead>
<tbody>{righe}</tbody></table></div>
<p class="small">Il Vademecum del Ministero dell'Interno (2025) elenca anche un quinto ente, l'Università per Stranieri «Dante Alighieri» di Reggio Calabria: <a href="../esonero-test-italiano/">quali certificati valgono, con le fonti</a>.</p>
<h2>{ic("lista")}Come ci si iscrive</h2>
<ol class="passi">
<li><span>Scegli una data dal <a href="../#date">calendario</a>.</span></li>
<li><span>Scegli una sede nella tua città (<a href="../#citta">elenco per città</a>).</span></li>
<li><span>Contatta la sede: ti dice costo, documenti e ultimo giorno per iscriverti. Alcune sedi chiudono le iscrizioni prima della scadenza nazionale.</span></li>
<li><span>Paga e conserva la ricevuta. Il giorno dell'esame porta un documento d'identità valido.</span></li>
</ol>
<h2 id="durata">{ic("orologio")}Quanto dura l'esame</h2>
<p>Prima c'è lo scritto (ascolto, lettura, scrittura), poi un orale di 10-15 minuti con un esaminatore: al CILS di solito lo stesso giorno, per gli altri enti il giorno lo dice la sede.</p>
{schede_per_ente("durata")}
<h2 id="documenti">{ic("doc")}Documenti e cosa portare</h2>
{schede_per_ente("documenti")}
<h2 id="online">{ic("attenzione")}Si può fare l'esame online?</h2>
<p><strong>No.</strong> L'esame si fa in presenza, in una sede d'esame: PLIDA lo scrive nelle sue FAQ ufficiali, CILS e CELI chiedono di presentarsi con un documento d'identità,
per CERT.IT l'orale si fa in presenza. A Roma Tre lo scritto del CERT.IT B1 si fa al computer, ma sempre in sede.</p>
<div class="fonte">{ic("doc")}<span>Fonti: {online_link}</span></div>
<h2 id="esempi">{ic("libro")}Esempi d'esame gratis (sito ufficiale)</h2>
<p>Ogni ente pubblica una prova d'esempio gratuita: è il modo migliore per capire com'è l'esame.</p>
{schede_per_ente("esempi", bottone="Apri la prova d'esempio")}
<p><a href="../esempi/">Le prove d'esempio ente per ente: cosa contengono (PDF, audio, soluzioni), com'è fatta la prova e come esercitarti</a> ·
<a href="../esempi/confronto/">CILS, CELI, PLIDA e CERT.IT a confronto: durata, prove e punteggio</a></p>
{riquadro_preparati("../")}
<h2>{ic("euro")}Costo e risultati</h2>
<p>CILS B1 Cittadinanza costa 100 €, CERT.IT B1 80 € a Roma Tre; per CELI e PLIDA il prezzo lo decide il centro. <a href="../costo/">Tutti i costi</a> ·
<a href="../risultati/">Quando arrivano i risultati</a>.</p>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{"".join(domanda(q, a) for q, a in faq)}
{modulo()}"""
    pagina("come-funziona/index.html", titolo_pagina("Esame B1 cittadinanza: come funziona, quanto dura, cosa portare"),
           descrizione_pagina(f"Le 4 prove dell'esame B1 per la cittadinanza (ascolto, lettura, scrittura, orale di 10-15 minuti), i {len(enti)} enti "
                              "principali, cosa portare, esempi gratis."), corpo,
           {"@context": "https://schema.org", "@graph": [faq_jsonld(faq)]})


def pagina_costo():
    cils = ENTE["CILS"]["prezzo_eur"]  # tassa ufficiale unica (dati/enti.json, con prezzo_url); CERT.IT: solo alla sede di Roma Tre
    certit = re.match(r"(\d+) €", ENTE["CERT.IT"]["fatti"]["costo"]["breve"]).group(1)
    chi = {"CILS": "l'ente: uguale in tutte le sedi", "CELI": "il centro d'esame", "PLIDA": "il centro PLIDA",
           "CERT.IT": "Roma Tre per la sua sede; il centro nelle sedi convenzionate"}
    righe = "".join(
        f'<tr><td>{eb(e["sigla"])}</td><td>{escape(e["fatti"]["costo"]["breve"])}</td><td>{chi[e["sigla"]]}</td>'
        f'<td><a href="{escape(e["fatti"]["costo"]["fonti"][0]["url"])}" rel="noopener">{escape(e["fatti"]["costo"]["fonti"][0]["nome"])}</a></td></tr>'
        for e in enti)
    ripeti = "".join(f'<li>{eb(e)}<span>{escape(RISULTATI["enti"][e]["tabella"]["ripeti"])}</span></li>' for e in ENTE)
    faq = [
        ("Il prezzo è uguale in tutta Italia?",
         f"Solo per il CILS B1 Cittadinanza: {cils} €, la stessa tassa in Italia e all'estero. Per CELI e PLIDA il prezzo lo decide il centro d'esame; "
         f"per CERT.IT B1 è {certit} € alla sede di Roma Tre, mentre nelle sedi convenzionate lo decide la sede."),
        ("Perché due sedi CELI chiedono prezzi diversi?",
         "Perché il prezzo lo fissa ogni centro, secondo l'accordo con l'Università per Stranieri di Perugia, e alcune sedi aggiungono spese amministrative. "
         "Esempio pubblicato: CELI 2 i cittadinanza 90 € all'Università degli Studi di Milano, cioè 65 € di tassa d'esame e 25 € di spese."),
        ("Il CILS B1 standard costa come il B1 Cittadinanza?",
         "Non per forza: il prezzo del CILS B1 standard lo indica la sede. Al Centro Linguistico dell'Università di Padova, per esempio, costa 90 €."),
        ("Se non supero l'esame, devo pagare di nuovo?",
         "Dipende dall'ente. Al CELI rifai entro 1 anno solo la parte non superata, con il 70% della tassa. Al CILS B1 Cittadinanza rifai tutto l'esame. "
         "Al PLIDA entro 18 mesi recuperi le abilità non superate. Il prezzo del nuovo esame o del recupero te lo dice la sede."),
        ("Quali altri costi ci sono per la cittadinanza?",
         f"Per la domanda di cittadinanza si paga un contributo di {CITT['contributo_eur']} € e servono gli estremi di una marca da bollo telematica, "
         'secondo la pagina del Ministero dell\'Interno. <a href="../cittadinanza/#come">Come si presenta la domanda</a>.'),
    ]
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Costo", None))}
<h1>Quanto costa l'esame B1 per la cittadinanza</h1>
<p class="lead"><strong>CILS B1 Cittadinanza costa {cils} € in tutte le sedi. CERT.IT B1 costa {certit} € alla sede di Roma Tre.</strong>
Per CELI e PLIDA il prezzo lo decide il centro d'esame: un esempio pubblicato è 90 € per il CELI 2 i cittadinanza all'Università degli Studi di Milano.
Le cifre sono quelle scritte dagli enti, con la fonte.</p>
</section>
<h2 id="in-breve">{ic("euro")}Il costo ente per ente, in breve</h2>
<div class="tab-wrap"><table class="conf"><thead><tr><th>Ente</th><th>Prezzo</th><th>Chi lo decide</th><th>Fonte</th></tr></thead>
<tbody>{righe}</tbody></table></div>
<h2 id="dettagli">{ic("doc")}I dettagli, con le fonti</h2>
{schede_per_ente("costo", breve=True)}
{avviso("Chiedi sempre alla sede il <strong>prezzo finale</strong> prima di pagare: alcune sedi aggiungono spese amministrative (all'Università degli Studi di Milano, per esempio, 25 € sui 90 € del CELI 2 i cittadinanza).")}
<h2 id="come-chiedere">{ic("lista")}Come sapere il prezzo della tua sede, passo per passo</h2>
<ol class="passi">
<li><span><strong>Trova la sede.</strong> Scegli la tua città nell'elenco qui sotto: per ogni sede trovi indirizzo, telefono, email e sito, quando l'ente li pubblica.</span></li>
<li><span><strong>Chiedi il prezzo finale.</strong> Domanda quanto costa la tassa d'esame, se ci sono spese amministrative e se il prezzo vale per il B1 Cittadinanza o per il B1 standard.</span></li>
<li><span><strong>Chiedi la scadenza.</strong> La sede può chiudere le iscrizioni prima del termine nazionale: controlla le <a href="../#date">prossime date</a>.</span></li>
<li><span><strong>Paga e conserva la ricevuta.</strong> Il giorno dell'esame porta un documento d'identità valido.</span></li>
</ol>
<h2 id="se-non-superi">{ic("ok")}Se non superi l'esame</h2>
<p>Ogni ente ha regole diverse per riprovare. Il costo del nuovo esame o del recupero lo indica la sede, tranne il CELI, che scrive il 70% della tassa.</p>
<ul class="note-scad">{ripeti}</ul>
<p class="small">Fonte: le pagine ufficiali degli enti, raccolte nella pagina <a href="../risultati/">risultati</a>.</p>
<div class="due">
<section>
<h2>{ic("pin")}Trova una sede e chiedi il prezzo</h2>
<p>Scegli la tua città: per ogni sede trovi i contatti pubblicati dall'ente.</p>
{citta_per_regione("../")}
<h2>{ic("info")}Domande frequenti</h2>
{"".join(domanda(q, a) for q, a in faq)}
<h2>{ic("lista")}Altre guide</h2>
{link_guide("../", salta="costo/")}
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../")}"""
    pagina("costo/index.html", titolo_pagina(f"Quanto costa l'esame B1 cittadinanza? CILS {cils} €, CELI e PLIDA"),
           descrizione_pagina(f"Esame B1 per la cittadinanza: CILS B1 Cittadinanza {cils} € in tutta Italia, CERT.IT B1 {certit} € a Roma Tre, "
                              "CELI e PLIDA a prezzo del centro. Fonti ufficiali."), corpo,
           {"@context": "https://schema.org", "@graph": [faq_jsonld(faq)]})


# ---------------------------------------------------------------- iscrizione (26/11/2026)
# /iscrizione/: le scadenze di iscrizione delle prossime sessioni B1, ente per ente (ricerca del 26/11/2026: «iscrizione» non era nel
# titolo di nessuna pagina). Tutto viene da dati/sessioni.json: quando una sessione passa, la pagina mostra le successive
# (a ogni rigenerazione; tra una rigenerazione e l'altra ci pensa il JS, come nelle pagine città: data-slot, data-via, data-chiude).
# Nessuna scadenza per città: le sedi decidono la propria, qui c'è solo la regola dell'ente. Etichetta dei clic del libro: libro-iscrizione.
GIORNI_ISCRIZIONE = 120  # la tabella mostra le sessioni dei prossimi 120 giorni e, in ogni caso, la prossima di ogni ente
CLIC_ISCRIZIONE = "libro-iscrizione"
CITTA_ISCRIZIONE = ("milano", "torino", "bologna", "parma", "verona", "roma", "bari", "brescia")  # le 8 pagine città più viste (GoatCounter 17/10-24/11/2026): una riga verso /iscrizione/
RIGA_ISCRIZIONE = "Scadenze di iscrizione di CILS, CELI, PLIDA e CERT.IT, a confronto"
COME_ISCRIVERSI = {  # pagine ufficiali «come ci si iscrive», lette il 26/11/2026 (per CERT.IT pagine HTML, mai i PDF: note legali di Roma Tre)
    "CILS": ("https://cils.unistrasi.it/1/88/71/Iscrizione_agli_esami_CILS.htm", "Università per Stranieri di Siena",
             "Devi rivolgerti alla sede dove vuoi fare l'esame: la contatti e segui le sue istruzioni. "
             "Per la sede di Siena l'Università pubblica istruzioni a parte."),
    "CELI": ("https://cvcl.unistrapg.it/pagine/iscrizione-esami-celi-000", "Università per Stranieri di Perugia",
             "Ti iscrivi presso uno dei centri d'esame convenzionati: consegni la scheda di iscrizione al centro, che ti dice la tassa e come pagare. "
             "Il calendario avvisa che i centri possono anticipare il termine delle iscrizioni."),
    "PLIDA": ("https://plida.dante.global/it/faq/", "Società Dante Alighieri",
              "Contatti un centro d'esame PLIDA: il centro ti dice come iscriverti, quando iscriverti e quanto costa. Prima devi aprire il tuo account "
              "sul sito PLIDA. Alcuni centri partecipano solo ad alcune sessioni: chiedi se la data c'è nella tua città."),
    "CERT.IT": ("https://certificazioneitaliano.uniroma3.it/gli-esami/iscrizione-agli-esami/", "Università Roma Tre",
                "Nei centri convenzionati ti iscrivi e paghi presso il centro scelto. Alla sede di Roma (Via Ostiense 123-129) ti iscrivi online: "
                "ti registri al portale dell'Università, prenoti l'esame, alleghi documento e codice fiscale e paghi la tassa entro i termini."),
}


def dal_(iso):
    return "dall'" if d(iso).day in (8, 11) else "dal "


def al_(iso):
    return "all'" if d(iso).day in (8, 11) else "al "


# Il B1 generale vale per la cittadinanza? PLIDA e CERT.IT: lo scrive l'ente (pagine lette il 26/11/2026). CELI 2: stessa fonte di
# /come-funziona/ (documento della Prefettura – Ministero dell'Interno, riletto il 26/11/2026: tra gli enti c'è «Università per stranieri di Perugia - CELI»).
VALE_CITTADINANZA = {
    "CELI": (PREFETTURA, "Prefettura – Ministero dell'Interno",
             "per il CELI 2, che è il B1 generale del CELI, il documento della Prefettura dice che la certificazione B1 si può prendere presso gli enti riconosciuti, tra cui l'Università per Stranieri di Perugia (CELI)"),
    "PLIDA": ("https://plida.dante.global/it/faq/", "domande frequenti PLIDA",
              "la Società Dante Alighieri scrive che il certificato PLIDA B1 è valido per richiedere la cittadinanza"),
    "CERT.IT": ("https://certificazioneitaliano.uniroma3.it/il-sistema-di-certificazione/livello-b1-livello-soglia/", "pagina del livello B1 di Roma Tre",
                "Roma Tre scrive che per chiedere la cittadinanza serve una conoscenza dell'italiano non inferiore al B1 e presenta il Certit B1 come esame di quel livello"),
}


def nome_esame(s):
    """Il primo esame della sessione senza le parentesi: «CELI 2 i cittadinanza», «CERT.IT B1»."""
    return s["esami"][0].replace(" (sessione A2/B1)", "").replace(" (B1)", "")


def sessioni_iscrizione(prossime):
    """Le sessioni della tabella: quelle dei prossimi GIORNI_ISCRIZIONE giorni più, se manca, la prossima di ogni ente."""
    scelte = [s for s in prossime if (d(s["data"]) - OGGI).days <= GIORNI_ISCRIZIONE]
    for e in ENTE:
        p = prossima_di(prossime, [e])
        if p and p not in scelte:
            scelte.append(p)
    return sorted(scelte, key=lambda s: (s["data"], s["ente"]))


def termine_iscrizione(s):
    """Ultimo giorno scritto dall'ente (ISO): il termine nazionale (CILS, CELI) o l'ultimo giorno scritto da Roma Tre (CERT.IT: la fonte non distingue tra le sedi). None per PLIDA."""
    return s.get("scadenza") or s.get("iscrizioni_al")


def cella_iscrizione(s):
    """La regola o la data, come la scrive l'ente, più la frase sulla sede."""
    if s.get("scadenza"):
        t = s["scadenza"]
        if d(t) < OGGI:
            return f'Termine nazionale passato {il(t)}{data_breve(t)}. Chiedi alla sede se accetta ancora iscrizioni.'
        return (f'<span data-chiude="{t}">Entro <strong>{il(t)}{data_breve(t)}</strong> (termine nazionale) '
                f'<span class="conta {classe_conta(t, "scad")}" data-conta="{t}" data-modo="scad">{testo_conta(t, "scad")}</span>'
                f'<span data-prima><br><span class="small">La sede può chiudere prima: chiedi conferma.</span></span></span>')
    if s.get("iscrizioni_al"):
        a, z = s["iscrizioni_dal"], s["iscrizioni_al"]
        centri = '<span data-prima><br><span class="small">Se ti iscrivi in un centro convenzionato, chiedi al centro se ha un termine diverso.</span></span>'
        if d(z) < OGGI:
            return f'Ultimo giorno scritto da Roma Tre passato {il(z)}{data_breve(z)}. Chiedi al centro se accetta ancora iscrizioni.'
        return (f'<span data-chiude="{z}">Roma Tre scrive: iscrizioni aperte <strong>{dal_(a)}{giorno_mese(a)} {al_(z)}{data_breve(z)}</strong> '
                f'<span class="conta {classe_conta(z, "scad")}" data-conta="{z}" data-modo="scad">{testo_conta(z, "scad")}</span>{centri}</span>')
    return ('<strong>Nessun termine nazionale</strong>: la scadenza la decide ogni centro.'
            '<br><span class="small">Chiedila al centro scelto quando lo contatti.</span>')


def iscrizione_chiusa(s):
    """True se l'ultimo giorno scritto dall'ente è già passato (la sessione esce dalla tabella e va nella riga «già chiuse»)."""
    return bool(termine_iscrizione(s)) and d(termine_iscrizione(s)) < OGGI


def tabella_iscrizione(righe):
    corpo = []
    for s in righe:
        if iscrizione_chiusa(s):
            continue
        e = s["ente"]
        citt = s["tipo"] == "cittadinanza"
        nome = nome_esame(s)
        if citt:
            offerto = f'<td data-l="Nome dell\'esame" class="si">{escape(nome)}<br><span class="small">esame dedicato alla cittadinanza</span></td>'
        else:
            vale = ", valido per la cittadinanza" if e in VALE_CITTADINANZA else ""
            offerto = f'<td data-l="Nome dell\'esame">{escape(nome)}<br><span class="small">B1 generale{vale}</span></td>'
        corpo.append(
            f'<tr data-via="{s["data"]}"><td>{eb(e)}<strong><time datetime="{s["data"]}">{data_breve(s["data"])}</time></strong></td>'
            f'{offerto}<td data-l="Iscrizione">{cella_iscrizione(s)}</td>'
            f'<td data-l="Fonte ufficiale"><a href="{escape(s["fonte"])}" rel="noopener">calendario {escape(e)}</a> · '
            f'<a href="{COME_ISCRIVERSI[e][0]}" rel="noopener">come iscriversi</a></td></tr>')
    return (('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Ente e data dell\'esame</th>'
            '<th scope="col">Nome dell\'esame</th><th scope="col">Iscrizione</th><th scope="col">Fonte ufficiale</th></tr></thead>'
            f'<tbody>{"".join(corpo)}</tbody></table></div>' if corpo else "") + "".join(
        f'<p class="small" data-via="{s["data"]}">{eb(s["ente"])} Esame {del_(s["data"])}{data_breve(s["data"])} ({escape(nome_esame(s))}): {cella_iscrizione(s)[0].lower()}{cella_iscrizione(s)[1:]}</p>'
        for s in righe if iscrizione_chiusa(s)))


def apertura_iscrizione(righe, da):
    """La frase d'apertura vista dal giorno «da» (ISO o date): il prossimo termine scritto da un ente, con ente, fonte e data del controllo.
    None se da quel giorno non c'è più nessun termine tra le sessioni della tabella."""
    da = d(da) if isinstance(da, str) else da
    aperte = sorted((s for s in righe if termine_iscrizione(s) and d(termine_iscrizione(s)) >= da), key=lambda s: (termine_iscrizione(s), s["data"]))
    if not aperte:
        return None
    s, poi = aperte[0], aperte[1:3]
    t = termine_iscrizione(s)

    def breve(x):
        if x.get("scadenza"):
            return f'{x["ente"]} {del_(x["data"])}{giorno_mese(x["data"])} entro {il(x["scadenza"])}{giorno_mese(x["scadenza"])}'
        return f'{x["ente"]} {del_(x["data"])}{giorno_mese(x["data"])} entro {il(x["iscrizioni_al"])}{giorno_mese(x["iscrizioni_al"])}'

    dove = "il termine nazionale" if s.get("scadenza") else "l'ultimo giorno scritto da Roma Tre"
    frase = (f'<strong>La prossima scadenza per iscriversi all\'esame B1 per la cittadinanza è {il(t)}{data_breve(t)}: è {dove} '
             f'per l\'esame {escape(s["ente"])} {del_(s["data"])}{data_breve(s["data"])}</strong> ({escape(nome_esame(s))}). '
             f'Fonte: <a href="{escape(s["fonte"])}" rel="noopener">calendario ufficiale {escape(s["ente"])}</a> '
             f'({COME_ISCRIVERSI[s["ente"]][1]}), controllato il {data_breve(s["verificato_il"])}.')
    if poi:
        frase += f' Poi: {elenco_e(breve(x) for x in poi)}.'
    if any(x["ente"] == "PLIDA" for x in righe):
        frase += " Per il PLIDA la scadenza la decide ogni centro."
    return t, frase + " Ogni sede può chiudere prima: chiedi sempre conferma alla sede."


def libro_iscrizione(rel, righe):
    """Riquadro del libro della pagina /iscrizione/: stessa struttura di riquadro_libro() (resta fuori dall'impronta del lastmod),
    etichetta dei clic propria. Nessun prezzo e nessuna promessa di superare l'esame."""
    con = next((s for s in righe if s.get("scadenza") and d(s["scadenza"]) >= OGGI), None)
    if con:
        sett = round((d(con["data"]) - d(con["scadenza"])).days / 7)
        tempo = (f'Tra la chiusura delle iscrizioni e l\'esame {escape(con["ente"])} {del_(con["data"])}{giorno_mese(con["data"])} '
                 f'passano circa {sett} settimane: conviene cominciare a prepararsi prima di iscriversi. ')
    else:
        tempo = ""
    attr = f'href="{LIBRO_URL}" rel="noopener" target="_blank" data-libro-proprio="si" data-goatcounter-click="esameb1.eu/clic/{CLIC_ISCRIZIONE}"'
    cop = (f'<a {attr} class="cop"><img src="{rel}{COPERTINA_LIBRO}" alt="Copertina del libro {LIBRO_TITOLO}" width="80" height="104" loading="lazy" '
           f'style="border-radius:4px;box-shadow:0 3px 10px rgba(0,0,0,.25)"></a>' if (RADICE / "assets" / COPERTINA_LIBRO).exists()
           else '<span class="bolla">' + ic("libro") + '</span>')
    return f"""<section class="card libro libro-top" id="libro">
<div class="modulo-testa">{cop}<div>
<h2>Ti iscrivi all'esame B1? Il libro per prepararti</h2>
<p class="small" style="margin:4px 0 0">{tempo}«{LIBRO_TITOLO}»: guida a tutti e 4 gli esami (CILS, CELI, PLIDA, CERT.IT), 4 simulazioni con soluzioni, modelli di email e orale.
Le tracce audio delle prove d'ascolto sono gratis sulla pagina <a href="{rel}audio-libro/">audio del libro</a>.</p></div></div>
<div class="azioni"><a class="btn" {attr}>{ic("libro")}Vedi il libro su Amazon</a></div>
</section>"""


def pagina_iscrizione(prossime):
    righe = sessioni_iscrizione(prossime)
    controllo = data_breve(max(s["verificato_il"] for s in righe))
    # frase d'apertura: una variante per ogni termine ancora aperto; il JS mostra la prima non scaduta (come le schede delle città)
    varianti, visti = [], set()
    for g in [OGGI] + sorted({d(termine_iscrizione(s)) for s in righe if termine_iscrizione(s) and d(termine_iscrizione(s)) >= OGGI}):
        a = apertura_iscrizione(righe, g)
        if a and a[0] not in visti:
            visti.add(a[0])
            varianti.append(a)
    riserva = ("In questo momento nessun ente ha un termine di iscrizione aperto tra le prossime sessioni: chiedi alla sede se accetta ancora iscrizioni "
               "e guarda nella tabella le date successive.")
    apertura = ("".join(f'<p class="lead" data-fino="{t}"{"" if i == 0 else " hidden"}>{f}</p>' for i, (t, f) in enumerate(varianti))
                + f'<p class="lead" data-riserva{" hidden" if varianti else ""}>{riserva}</p>')
    # mese nel titolo e nella description: quello della prima sessione con un termine scritto dall'ente ancora aperto (le date della
    # description sono di quelle sessioni); se non ce n'è nessuna, niente mese
    primo = next((s for s in righe if termine_iscrizione(s) and d(termine_iscrizione(s)) >= OGGI), None)
    stagione = f"{MESI[d(primo['data']).month - 1]} {d(primo['data']).year}" if primo else None
    nazionali = [s for s in righe if s.get("scadenza") and d(s["scadenza"]) >= OGGI]
    cils = next((s for s in nazionali if s["ente"] == "CILS"), None)
    celi = next((s for s in nazionali if s["ente"] == "CELI"), None)
    certit = next((s for s in righe if s.get("iscrizioni_al") and d(s["iscrizioni_al"]) >= OGGI), None)
    plida = next((s for s in righe if s["ente"] == "PLIDA"), None)
    faq = []
    if cils:
        faq.append((f"Quando scadono le iscrizioni al {cils['esami'][0]} {del_(cils['data'])}{data_breve(cils['data'])}?",
                    f"Il termine scritto dall'Università per Stranieri di Siena è {il(cils['scadenza'])}{data_breve(cils['scadenza'])}. "
                    "Ti iscrivi presso la sede d'esame, che può chiudere prima: chiedi alla sede il suo ultimo giorno."))
    if celi:
        faq.append((f"Quando scadono le iscrizioni al {celi['esami'][0].replace(' (B1)', '')} {del_(celi['data'])}{data_breve(celi['data'])}?",
                    f"Il termine scritto dall'Università per Stranieri di Perugia è {il(celi['scadenza'])}{data_breve(celi['scadenza'])}. "
                    "Il calendario ufficiale avvisa che i centri d'esame possono anticipare il termine presso le loro sedi."))
    if certit:
        faq.append((f"Quando ci si iscrive al CERT.IT B1 {del_(certit['data'])}{data_breve(certit['data'])}?",
                    f"Il sito di Roma Tre scrive: iscrizioni aperte {dal_(certit['iscrizioni_dal'])}{giorno_mese(certit['iscrizioni_dal'])} "
                    f"{al_(certit['iscrizioni_al'])}{data_breve(certit['iscrizioni_al'])}. Alla sede di Roma ti iscrivi online sul portale dell'Università; "
                    "nei centri convenzionati ti iscrivi e paghi presso il centro: chiedi al centro se ha un termine diverso."))
    if plida:
        faq.append((f"Qual è la scadenza per iscriversi al PLIDA B1 {del_(plida['data'])}{data_breve(plida['data'])}?",
                    "Non c'è una scadenza nazionale: il calendario PLIDA dà solo la data dell'esame. Secondo le domande frequenti della Società Dante Alighieri, "
                    "è il centro d'esame che ti dice come e quando iscriverti. Alcuni centri partecipano solo ad alcune sessioni."))
    faq += [
        ("Posso iscrivermi online all'esame B1 per la cittadinanza?",
         "Dipende dalla sede. Per CILS, CELI e PLIDA ti iscrivi presso la sede o il centro d'esame, che ti dice come fare. "
         "Per il PLIDA prima devi aprire il tuo account sul sito PLIDA. Per il CERT.IT alla sede di Roma Tre ti iscrivi online sul portale dell'Università. "
         "L'esame si fa sempre in presenza."),
        ("Perché non c'è la scadenza della mia città?",
         f"Perché ogni sede decide il proprio ultimo giorno e in Italia le sedi sono {len(sedi)}. Qui trovi solo quello che scrive l'ente, con la fonte: "
         "non scriviamo date che non abbiamo letto. Nell'elenco delle sedi, provincia per provincia, trovi i contatti delle sedi per chiedere la scadenza."),
    ]
    come = "".join(
        f'<li>{eb(e)}<span>{escape(COME_ISCRIVERSI[e][2])} <a href="{COME_ISCRIVERSI[e][0]}" rel="noopener">Fonte: {COME_ISCRIVERSI[e][1]}</a>. '
        f'<a href="../ente/{SLUG_ENTE[e]}/#iscrizione">{e}: i passi uno per uno</a>.</span></li>' for e in ENTE)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Iscrizione", None))}
<span class="occhiello">{ic("orologio")}Fonti ufficiali · controllato il {controllo}</span>
<h1>Iscrizione all'esame B1 per la cittadinanza: le scadenze di CILS, CELI, PLIDA e CERT.IT</h1>
<div data-slot>{apertura}</div>
</section>
<section>
<h2 id="scadenze">{ic("cal")}Scadenze di iscrizione, ente per ente</h2>
{tabella_iscrizione(righe)}
<p class="small">CILS e CELI hanno un esame con il nome «cittadinanza»; il B1 generale vale lo stesso:
{"; ".join(f'{v[2]} (<a href="{v[0]}" rel="noopener">{v[1]}</a>)' for v in VALE_CITTADINANZA.values())}.
<a href="../come-funziona/">Come funziona l'esame</a>. Le date d'esame sono le stesse in tutta Italia. <a href="../#date">Tutte le {len(prossime)} sessioni in calendario</a>.</p>
</section>
{libro_iscrizione("../", righe)}
<section>
<h2 id="adesso">{ic("lista")}Cosa fare adesso</h2>
<ol class="passi">
<li><span><strong>Scegli l'ente e la sede.</strong> Cerca la tua città nell'<a href="#citta">elenco qui sotto</a>: per ogni sede trovi i contatti pubblicati dall'ente.</span></li>
<li><span><strong>Chiedi alla sede il suo ultimo giorno.</strong> La sede può chiudere le iscrizioni prima del termine dell'ente. Chiedi anche il <a href="../costo/">prezzo</a> e i documenti.</span></li>
<li><span><strong>Iscriviti e paga.</strong> L'iscrizione si fa presso la sede, non su questo sito. Conserva la ricevuta.</span></li>
<li><span><strong>Preparati.</strong> Fai una <a href="../esempi/">prova d'esempio ufficiale</a> con i tempi veri.</span></li>
</ol>
</section>
{avviso("Le date di questa pagina sono quelle scritte dagli enti. <strong>La scadenza della tua sede può essere diversa: prima di iscriverti chiedi sempre conferma alla sede.</strong>")}
<section>
<h2 id="come">{ic("doc")}Come ci si iscrive, ente per ente</h2>
<ul class="note-scad">{come}</ul>
<div class="fonte">{ic("doc")}<span>Pagine ufficiali dei 4 enti, controllate il {controllo}.</span></div>
</section>
<div class="due">
<section>
<h2 id="citta">{ic("pin")}Trova la sede e chiedi la sua scadenza</h2>
<p>Scegli la tua città: per ogni sede trovi indirizzo, telefono, email e sito, quando l'ente li pubblica.</p>
{citta_per_regione("../")}
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{"".join(domanda(q, a) for q, a in faq)}
<h2>{ic("lista")}Altre guide</h2>
{link_guide("../")}
</section>
<aside>{modulo()}</aside>
</div>"""
    quando = []
    if cils:
        quando.append(f"CILS entro {il(cils['scadenza'])}{giorno_mese(cils['scadenza'])}")
    if celi:
        quando.append(f"CELI entro {il(celi['scadenza'])}{giorno_mese(celi['scadenza'])}")
    if certit:
        stesso_mese = certit["iscrizioni_dal"][:7] == certit["iscrizioni_al"][:7]
        inizio = d(certit["iscrizioni_dal"]).day if stesso_mese else giorno_mese(certit["iscrizioni_dal"])
        quando.append(f"CERT.IT {dal_(certit['iscrizioni_dal'])}{inizio} {al_(certit['iscrizioni_al'])}{giorno_mese(certit['iscrizioni_al'])}")
    elenco = ", ".join(quando)
    pagina("iscrizione/index.html",
           titolo_pagina(stagione and f"Iscrizione esame B1 cittadinanza: scadenze {stagione}", "Iscrizione esame B1 cittadinanza: scadenze ente per ente"),
           descrizione_pagina(elenco and f"Iscrizione all'esame B1 per la cittadinanza: {elenco}. PLIDA: decide il centro. Fonti ufficiali.",
                              elenco and f"Iscrizione esame B1 cittadinanza: {elenco}. PLIDA: decide il centro. Fonti ufficiali.",
                              elenco and f"Iscrizione esame B1 cittadinanza: {elenco}. PLIDA: decide il centro.",
                              elenco and f"Iscrizione esame B1 cittadinanza: {elenco}.",
                              "Iscrizione all'esame B1 per la cittadinanza: le scadenze di CILS, CELI, PLIDA e CERT.IT scritte dagli enti, con le fonti ufficiali."),
           corpo, {"@context": "https://schema.org", "@graph": [faq_jsonld(faq)]})


# ---------------------------------------------------------------- risultati (indice + una pagina per ente, dal 30/10/2026)
# Dati in dati/risultati.json: solo fatti scritti dall'ente su pagine o documenti ufficiali, con la data di lettura.
# Se l'ente non scrive un dato (tempi CERT.IT, pagina dei risultati CERT.IT; PLIDA scrive le date nel calendario dal 2027) la pagina lo dice e non dà numeri.
# L'anno nel titolo delle pagine dei risultati. Dal 14/12/2026 è l'anno della prima sessione ancora da fare (dati/sessioni.json):
# con tutte le sessioni 2026 già fatte, le date e i risultati di cui parlano le pagine sono del 2027 (prima era l'anno di oggi,
# e a dicembre il titolo diceva 2026 sopra un contenuto tutto 2027). Senza sessioni future resta l'anno di oggi.
ANNO_RIS = min((d(s["data"]).year for s in future(sessioni)), default=OGGI.year)


def con_mail(testo_html):
    """Gli indirizzi email ufficiali citati nel testo (già con escape) diventano link mailto."""
    return re.sub(r"[\w.-]+@[\w-]+(?:\.[\w-]+)*\.it", lambda m: f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>', testo_html)


def fonte_ris(r, chiavi, parola="Fonte"):
    link = " · ".join(f'<a href="{escape(r["fonti"][k]["url"])}" rel="noopener">{escape(r["fonti"][k]["nome"])}</a>' for k in chiavi)
    # una fonte letta dopo le altre (es. calendario PLIDA 2027, 19/11/2026) porta la sua data in "letta_il"
    quando = data_breve(max([RISULTATI["verificato_il"]] + [r["fonti"][k]["letta_il"] for k in chiavi if r["fonti"][k].get("letta_il")]))
    if parola == "Fonti lette":
        return f'<div class="fonte">{ic("doc")}<span>Fonti lette il {quando}: {link}</span></div>'
    una = len(chiavi) == 1
    return f'<div class="fonte">{ic("doc")}<span>{"Fonte" if una else "Fonti"}: {link} · {"letta" if una else "lette"} il {quando}</span></div>'


def sessioni_con_risultati(sigla):
    """Sessioni di un ente per cui il calendario ufficiale scrive le date dei risultati (PLIDA dal calendario 2027):
    in sessioni.json hanno i campi risultati_urgenti e risultati_ordinari, copiati dal calendario."""
    return sorted((s for s in sessioni if s["ente"] == sigla and s.get("risultati_ordinari")), key=lambda s: s["data"])


def tabella_date_risultati(sigla):
    """Tabella «sessione → date dei risultati» come le scrive il calendario ufficiale, con fonte e giorno di lettura. "" se non ci sono."""
    righe = sessioni_con_risultati(sigla)
    if not righe:
        return ""
    corpo = "".join(
        f'<tr><td data-l="Sessione"><strong>{data_breve(s["data"])}</strong><br><span class="small">{escape(", ".join(s["esami"]))}</span></td>'
        f'<td data-l="Risultati urgenti"><time datetime="{s["risultati_urgenti"]}">{data_breve(s["risultati_urgenti"])}</time></td>'
        f'<td data-l="Risultati ordinari"><time datetime="{s["risultati_ordinari"]}">{data_breve(s["risultati_ordinari"])}</time></td></tr>' for s in righe)
    fonti = {s["fonte"] for s in righe}
    letto = max(s["verificato_il"] for s in righe)
    link = " · ".join(f'<a href="{escape(u)}" rel="noopener">calendario ufficiale {escape(sigla)}</a>' for u in sorted(fonti))
    return ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Sessione</th><th scope="col">Risultati urgenti</th>'
            f'<th scope="col">Risultati ordinari</th></tr></thead><tbody>{corpo}</tbody></table></div>'
            f'<div class="fonte">{ic("doc")}<span>Date copiate dal {link} · letto {il_data(letto)}</span></div>')


def tabella_risultati(rel, colonne):
    """Tabella "risposta rapida" per ente. colonne: "dove" (dove vederli, cosa serve, tempi) o "esito" (punteggio, se non superi)."""
    righe = []
    for e in enti:
        s = e["sigla"]
        r = RISULTATI["enti"][s]
        t = r["tabella"]
        guida = f'<a class="ris-guida" href="{rel}{r["slug"]}/">Risultati {escape(s)} {ic("freccia")}</a>'
        if colonne == "dove":
            tempi = escape(t["tempi"]) if t.get("tempi") else '<span class="small">non scritto dall\'ente</span>'
            celle = (f'<td data-l="Dove vedi il risultato">{escape(t["dove"])}</td><td data-l="Cosa ti serve">{escape(t["serve"])}</td>'
                     f'<td data-l="Quanto tempo (scritto dall\'ente)">{tempi}</td>')
        else:
            celle = f'<td data-l="Per superare">{escape(t["superare"])}</td><td data-l="Se non superi">{escape(t["ripeti"])}</td>'
        righe.append(f'<tr><td>{eb(s)}<strong>{escape(r["esame"])}</strong><br>{guida}</td>{celle}</tr>')
    testa = ('<th scope="col">Ente</th><th scope="col">Dove vedi il risultato</th><th scope="col">Cosa ti serve</th><th scope="col">Quanto tempo (scritto dall\'ente)</th>'
             if colonne == "dove" else '<th scope="col">Ente</th><th scope="col">Per superare</th><th scope="col">Se non superi una parte</th>')
    return f'<div class="tab-wrap ris-tab"><table class="conf"><thead><tr>{testa}</tr></thead><tbody>{"".join(righe)}</tbody></table></div>'


def faq_ris(faq):
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    return jsonld, "".join(domanda(escape(q), con_mail(escape(a))) for q, a in faq)


def pagina_risultati(prossime):
    """Indice: risposta rapida ente per ente in alto (tabella), poi punteggio e cosa fare se non superi, le 4 guide, date e domande."""
    v = data_breve(RISULTATI["verificato_il"])
    R = RISULTATI["enti"]
    fonti = " · ".join(f'<a href="{escape(R[s]["fonti"][R[s]["fonte_risposta"]]["url"])}" rel="noopener">{escape(s)}</a>' for s in ENTE)
    guide = "".join(
        f'<a href="{R[s]["slug"]}/">{ic("ok")}<span>Risultati {escape(R[s]["esame"])}<small>{escape(R[s]["titolo"])}</small></span></a>' for s in ENTE)
    faq = [
        ("Dove vedo i risultati dell'esame B1 per la cittadinanza?",
         "Dipende dall'ente. CILS: online nella pagina «Il mio risultato» dell'Università per Stranieri di Siena, con matricola e data di nascita. "
         "CELI: online nell'area riservata del CVCL di Perugia, con matricola e data di nascita, o al centro d'esame. PLIDA: online su "
         "certificazioneplida.dante.global, con l'email e la password del tuo account. CERT.IT: il sito di Roma Tre non lo spiega, chiedi alla sede."),
        ("Quando escono i risultati dell'esame B1?",
         "CILS: circa 3 mesi dopo l'esame. CELI: circa 90 giorni lavorativi da quando le prove arrivano a Perugia. PLIDA: nelle date scritte nel calendario "
         "degli esami 2027, sessione per sessione. CERT.IT non scrive i tempi nelle pagine ufficiali che abbiamo letto: chiedi al centro d'esame."),
        ("Il risultato arriva il giorno dell'esame?",
         "Per CILS e CELI no. Per il CILS tutte le prove, anche l'orale registrato, sono valutate dal Centro CILS di Siena. Per il CELI lo scritto è corretto "
         "dal CVCL di Perugia e la commissione dell'orale non comunica il punteggio al candidato. PLIDA: no, il calendario 2027 scrive le date dei risultati alcune settimane dopo ogni sessione. "
         "CERT.IT non lo scrive nelle pagine che abbiamo letto."),
        ("Quale punteggio serve per superare l'esame B1?",
         "CILS: la sufficienza in ogni abilità. CELI 2 i cittadinanza: almeno 72 punti su 120 nello scritto, almeno 11 nell'orale e almeno 92 su 160 in tutto. "
         "PLIDA B1: almeno 18 punti su 30 in ogni abilità. CERT.IT B1: il 60% dei punti nello scritto e il 60% nell'orale."),
        ("Se non supero l'esame, devo rifare tutto?",
         "Dipende dall'ente. CILS B1 Cittadinanza: sì, rifai tutto. CELI: entro un anno rifai solo lo scritto o solo l'orale, pagando il 70% della tassa. "
         "PLIDA: entro 18 mesi recuperi solo le abilità non superate (da 1 a 3). CERT.IT: per il B1 il sito non lo dice, chiedi alla sede."),
        ("Il certificato B1 scade?",
         "L'Università per Stranieri di Siena scrive che oggi il certificato CILS non ha scadenza; l'Università per Stranieri di Perugia scrive che i "
         "certificati CELI non hanno scadenza. Per PLIDA e CERT.IT non l'abbiamo trovato scritto nelle pagine lette."),
    ]
    jsonld, faq_html = faq_ris(faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Risultati", None))}
<span class="occhiello">{ic("ok")}Fonti ufficiali degli enti · lette il {v}</span>
<h1>Risultati dell'esame B1 per la cittadinanza {ANNO_RIS}: dove vederli, ente per ente</h1>
<p class="lead">CILS e CELI pubblicano il risultato online con numero di matricola e data di nascita (CILS circa 3 mesi dopo l'esame, CELI circa 90 giorni lavorativi dopo l'arrivo delle prove a Perugia),
PLIDA nel tuo account online, mentre il sito CERT.IT non spiega dove vederlo. Fonti: pagine ufficiali {fonti}, lette il {v}.</p>
</section>
{in_evidenza(prossime, "", "../iscrizione/", "../dopo-esame/")}
<section>
<h2 id="dove">{ic("ok")}Risposta rapida: dove vedi il risultato</h2>
{tabella_risultati("", "dove")}
<p class="small">«Non scritto dall'ente»: l'ente non indica i tempi nelle pagine ufficiali che abbiamo letto. Non scriviamo tempi che l'ente non ha scritto: chiedi al centro dove hai fatto l'esame.</p>
{"".join(f'<h3 id="date-risultati-{SLUG_RISULTATI[x]}">{escape(x)}: le date dei risultati scritte nel calendario</h3>' + tabella_date_risultati(x) for x in ENTE if sessioni_con_risultati(x))}
</section>
<section>
<h2 id="punteggio">{ic("lista")}Punteggio per superare e cosa fare se non superi</h2>
{tabella_risultati("", "esito")}
</section>
<section>
<h2 id="guide">{ic("info")}Le guide ente per ente</h2>
<p>Passo per passo dove vedere il risultato, il certificato, il punteggio, cosa fare se non superi, le prossime date e le domande frequenti.</p>
<div class="griglia link3">{guide}</div>
<p><a href="../dopo-esame/">{ic("doc")} Dopo il risultato: il certificato, quando aspettarsi il risultato sessione per sessione e se scade</a> ·
<a href="../dopo-esame/non-superato/">esame non superato: cosa si rifà con ogni ente</a></p>
</section>
<div class="due">
<section>
<h2 id="date">{ic("cal")}Devi rifare l'esame? Le prossime date</h2>
{lista_sessioni(prossime[:6], con_filtri=False)}
<p><a href="../#date">Tutte le date</a></p>
</section>
<aside>{modulo()}</aside>
</div>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../", salta="risultati/")}
</section>"""
    pagina("risultati/index.html", titolo_pagina(f"Risultati B1 cittadinanza {ANNO_RIS}: CILS, CELI, PLIDA, CERT.IT"),
           descrizione_pagina("Dove vedere i risultati dell'esame B1 cittadinanza: CILS circa 3 mesi, CELI circa 90 giorni lavorativi, "
                              "PLIDA nel tuo account, CERT.IT dalla sede."), corpo, jsonld)


def pagina_risultati_ente(e, prossime):
    s = e["sigla"]
    r = RISULTATI["enti"][s]
    voci = r["voci"]
    f0 = r["fonti"][r["fonte_risposta"]]
    v = data_breve(max(RISULTATI["verificato_il"], f0.get("letta_il", "")))  # la fonte della risposta può avere una lettura più recente (letta_il)
    # 15/12/2026: se una voce usa fonti rilette dopo (CERT.IT, punti di ogni sezione), l'occhiello dice tutte e due le date (il calendario PLIDA ha la sua riga)
    ultima = max([x.get("letta_il", "") for k_, x in r["fonti"].items() if k_ != "calendario" and any(k_ in vv.get("fonti", []) for vv in voci.values())] or [""])
    v_occhiello = v if not ultima or data_breve(ultima) == v or ultima < max(RISULTATI["verificato_il"], f0.get("letta_il", "")) else f"{v} e il {data_breve(ultima)}"
    t = r["tabella"]
    bott = r["bottone"]
    # in breve: tre schede
    tempi_b = t["tempi"] if t.get("tempi") else "L'ente non lo scrive"
    breve = (f'<div class="fatti">'
             f'<div class="fatto"><div class="f-et">{ic("web")}<span>Dove</span></div><p>{escape(t["dove"])}</p></div>'
             f'<div class="fatto"><div class="f-et">{ic("orologio")}<span>Quanto tempo</span></div>'
             + (f'<div class="f-breve">{escape(tempi_b)}</div>' if len(tempi_b) <= 28 else f'<p><strong>{escape(tempi_b)}</strong></p>') + '</div>'
             f'<div class="fatto"><div class="f-et">{ic("scudo")}<span>Cosa ti serve</span></div><p>{escape(t["serve"][0].upper() + t["serve"][1:])}.</p></div></div>')
    # dove
    dv = voci["dove"]
    if dv.get("passi"):
        passi = []
        for i, x in enumerate(dv["passi"]):
            extra = f' <a href="{escape(bott["url"])}" rel="noopener">Apri la pagina ufficiale</a>' if i == 0 else ""
            passi.append(f"<li><span>{con_mail(escape(x))}{extra}</span></li>")
        dove_html = f'<ol class="passi">{"".join(passi)}</ol>'
    else:
        dove_html = f'<p>{con_mail(escape(dv["testo"]))}</p>'
    if dv.get("nota"):
        dove_html += f'<p class="ris-nota">{con_mail(escape(dv["nota"]))}</p>'
    nome_ente = escape(e["ente"])

    def sezione(chiave, id_, icona, titolo, vuoto):
        x = voci.get(chiave)
        if not x:
            return ""
        # 25/12/2026: "testo_risultati" (CELI, punteggio con le soglie citate dai criteri) solo in questa pagina; le altre pagine usano "testo"
        testo = f'<p>{con_mail(escape(x.get("testo_risultati") or x["testo"]))}</p>' if x.get("testo") else f"<p>{vuoto}</p>"
        extra = tabella_date_risultati(s) if chiave == "tempi" else ""  # date dei risultati scritte nel calendario (PLIDA 2027)
        # 15/12/2026: voci con i punti di ogni sezione ("righe": sezione, numero di prove, punti), un elenco ("lista") e paragrafi finali ("dopo")
        if x.get("righe"):
            extra += ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Sezione</th><th scope="col">Prove</th>'
                      '<th scope="col">Punti</th></tr></thead><tbody>'
                      + "".join(f'<tr><td data-l="Sezione"><strong>{escape(a_)}</strong></td><td data-l="Prove">{b_} prove</td><td data-l="Punti">{c_} punti</td></tr>'
                                for a_, b_, c_ in x["righe"]) + "</tbody></table></div>")
        if x.get("lista"):
            extra += '<ul class="passi-lista">' + "".join(f"<li>{con_mail(escape(v_))}</li>" for v_ in x["lista"]) + "</ul>"
        extra += "".join(f"<p>{con_mail(escape(v_))}</p>" for v_ in x.get("dopo", []))
        if chiave == "non_superato":  # 25/12/2026, seconda revisione: 2 frasi e il link alla pagina che tiene tutte le regole dei 4 enti
            testo = f'<p>{con_mail(escape(" ".join(re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý])", x["testo"])[:2])))}</p>'
            extra = (f'<p><a href="../../dopo-esame/non-superato/#{r["slug"]}">Esame {escape(s)} non superato: cosa rifai, entro quando e quanto costa</a></p>')
        return f'<section class="ris-sez"><h2 id="{id_}">{ic(icona)}{titolo}</h2>{testo}{extra}{fonte_ris(r, x["fonti"], "Fonti lette" if not x.get("testo") else "Fonte")}</section>'

    tempi_vuoto = (f"Nelle pagine ufficiali che abbiamo letto, {escape(s)} ({nome_ente}) non scrive dopo quanto tempo escono i risultati. "
                   "Non diamo tempi che l'ente non ha scritto: chiedi al centro dove hai fatto l'esame.")
    cert_vuoto = f"Il sito ufficiale {escape(s)} non spiega quando e come ricevi il certificato: chiedilo alla sede dove hai fatto l'esame."
    # 25/12/2026, seconda revisione (/risultati/celi/): «quando escono» sta nella risposta in alto, le sessioni nel blocco breve sotto
    tempi_in_risposta = s == "CELI"
    sezioni = "".join([
        "" if tempi_in_risposta else sezione("tempi", "quando", "orologio", f"Quando escono i risultati {escape(s)}", tempi_vuoto),
        sezione("lettere", "lettere", "lista", "Come si legge il risultato", ""),
        sezione("certificato", "certificato", "doc", f"Il certificato {escape(s)}", cert_vuoto),
        sezione("punteggio", "punteggio", "ok", "Quale punteggio serve per superare", ""),
        sezione("punti", "punti", "lista", f"I punti del {escape(r['esame'])}, sezione per sezione", ""),
        sezione("parti", "parti", "lista", f"Com'è fatto il {escape(r['esame'])}, parte per parte", ""),  # 25/12/2026: CELI 2 i (dati/risultati.json)
        sezione("non_superato", "non-superato", "attenzione", "Se non hai superato l'esame", ""),
        sezione("chiedere", "chiedere", "mail", "Cosa scrivere quando chiedi il risultato", ""),
        sezione("usare", "usare", "scudo", "Prima di usare il certificato per la cittadinanza", ""),
        sezione("prove", "prove", "archivio", "Vedere le prove e fare ricorso", ""),
        sezione("chiarimenti", "chiarimenti", "mail", "Domande sul risultato", ""),
    ])
    date_ente = [x for x in prossime if x["ente"] == s]
    date_html = (date_brevi(date_ente[:2]) if date_ente
                 else "<p>Nessuna data futura pubblicata dall'ente per ora. Controlliamo il calendario ufficiale ogni settimana.</p>")
    ultima_html, faq_ultima = dopo_sessione_cils(prossime) if s == "CILS" else ("", [])  # 14/12/2026: l'ultima sessione fatta
    jsonld, faq_html = faq_ris(faq_ultima + r["faq"])
    fc = r["fonti"].get("calendario")  # calendario con le date dei risultati (PLIDA 2027): fonte e giorno di lettura suoi
    fonte_calendario = (f' Date dei risultati: <a href="{escape(fc["url"])}" rel="noopener">{escape(fc["nome"])}</a>, letto {il_data(fc["letta_il"])} '
                        f'(<a href="#quando">le date sessione per sessione</a>).' if fc else "")
    altri = "".join(f'<a href="../{RISULTATI["enti"][x]["slug"]}/">Risultati {escape(x)}</a>' for x in ENTE if x != s)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Risultati", "../"), (s, None))}
<span class="occhiello">{ic("scudo")}{nome_ente} · fonti lette il {v_occhiello}</span>
<h1>Risultati {escape(r["esame"])}: {escape(r["titolo"])}</h1>
<p class="lead">{con_mail(escape(r["risposta"]))}{(" " + escape(voci["tempi"]["testo"].split(". ", 1)[1])) if tempi_in_risposta else ""} Fonte: <a href="{escape(f0["url"])}" rel="noopener">{escape(f0["nome"])}</a>, letta il {v}.{fonte_calendario}</p>
<div class="azioni"><a class="btn" href="{escape(bott["url"])}" rel="noopener">{ic("freccia")}{escape(bott["testo"])}</a><a class="btn btn-2" href="#date">{ic("cal")}Prossime date {escape(s)}</a></div>
</section>
{in_evidenza_breve(prossime, s, "../../iscrizione/") if tempi_in_risposta else in_evidenza(prossime, "../", "../../iscrizione/", "../../dopo-esame/", sigle=[s])}
{ultima_html}<section class="ris-sez" aria-label="In breve">{breve}</section>
<section class="ris-sez">
<h2 id="dove">{ic("web")}Dove e come vedi il risultato</h2>
{dove_html}
{fonte_ris(r, dv["fonti"])}
</section>
{sezioni}
<section class="ris-sez">
<p><a href="../../dopo-esame/{r["slug"]}/">{ic("doc")} Dopo l'esame {escape(s)}: il certificato, la validità, i tempi sessione per sessione e le regole del recupero, con le frasi dell'ente</a></p>
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti sui risultati {escape(s)}</h2>
{faq_html}
</section>"""
    # 25/12/2026 (Search Console: /risultati/celi/ «Scansionata, ma attualmente non indicizzata»; somiglianza con /risultati/ e
    # /dopo-esame/<ente>/): elenco delle prossime date, modulo «Avvisami» e navigazione (altri enti, guide) dopo il <main>, come nelle
    # pagine città e di /esempi/ e in /dopo-esame/<ente>/. Seconda revisione (25/12/2026): le prossime 2 date (le altre in /ente/<x>/),
    # 4 guide e il modulo senza la riga di presentazione.
    dopo_main = f"""<div class="due">
<div>
<section>
<h2 id="date">{ic("cal")}Prossime date {escape(s)} (livello B1)</h2>
{date_html}
<p><a href="../../ente/{SLUG_ENTE[s]}/">{escape(NOME_RICERCA[s])}: tutte le date, il costo e le sedi</a></p>
</section>
<nav aria-label="Altri enti e guide">
<section>
<h2>{ic("ok")}Risultati degli altri enti</h2>
<div class="altre"><a href="../">Tutti gli enti a confronto</a>{altri}</div>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../../", solo=("costo/", "come-funziona/", "esempi/"))}
</section>
</nav>
</div>
<aside>{modulo(breve=True)}</aside>
</div>"""
    dove_desc = {True: "con email e password", False: "con matricola e data di nascita", None: "chiedendo alla sede"}[t.get("login")]
    tempi_desc = f"Escono {t['tempi']}" if t.get("tempi") else "L'ente non scrive i tempi"
    base_desc = f"Dove vedere i risultati {r['esame']} ({dove_desc}). {tempi_desc}."
    att = cils_in_attesa() if s == "CILS" else []
    if att:  # description con l'ultima sessione fatta e il giorno atteso (conto nostro sulla regola dell'ente): si aggiorna da sola
        z, a = att[0]
        desc_ultima = (f"Risultati CILS {del_(z['data'])}{data_breve(z['data'])}: attesi intorno {al_(a.isoformat())}{data_breve(a.isoformat())} (circa 3 mesi). "
                       "Dove vederli con matricola e data di nascita e cosa fare dopo.",
                       f"Risultati CILS {del_(z['data'])}{data_breve(z['data'])}: attesi intorno {al_(a.isoformat())}{data_breve(a.isoformat())}. Dove vederli e cosa fare dopo.")
    else:
        desc_ultima = ()
    pagina(f"risultati/{r['slug']}/index.html",
           titolo_pagina(f"Risultati {s} B1 cittadinanza {ANNO_RIS}: {r['titolo']}"),
           descrizione_pagina(*desc_ultima, f"{base_desc} Certificato, punteggio minimo e cosa fare se non superi, con le fonti ufficiali.",
                              f"{base_desc} Certificato, punteggio minimo e cosa fare se non superi.",
                              f"{base_desc} Punteggio minimo e cosa fare se non superi.",
                              f"{base_desc} Punteggio e cosa fare se non superi.", base_desc), corpo, jsonld, dopo_main=dopo_main)


def tabella_prove():
    """Tabella delle 4 prove con i tempi di ogni ente (dati/enti.json → fatti.durata.prove, con le stesse fonti della durata)."""
    colonne = ["ascolto", "lettura", "scrittura", "orale"]
    righe = []
    for e in enti:
        f = e["fatti"]["durata"]
        celle, fatte = [], set()
        for col in colonne:
            if col in fatte:
                continue
            parte = next(p for p in f["prove"]["parti"] if col in p["prove"])
            fatte |= set(parte["prove"])
            celle.append(f'<td{f" colspan=\"{len(parte['prove'])}\"" if len(parte["prove"]) > 1 else ""}>{escape(parte["tempo"])}</td>')
        righe.append(f"<tr><td><strong>{eb(e['sigla'])}</strong><br><span class='small'>{escape(e.get('prezzo_esame') or NOME_RICERCA[e['sigla']])}</span></td>"
                     f"{''.join(celle)}<td><strong>{escape(f['prove']['totale'])}</strong></td></tr>")
    fonti = " · ".join(f'<a href="{escape(x["url"])}" rel="noopener">{escape(e["sigla"])}: {escape(x["nome"])}</a>'
                       for e in enti for x in e["fatti"]["durata"]["fonti"][:1])
    return (f'<div class="tab-wrap"><table class="conf"><thead><tr><th>Esame</th><th>Ascolto</th><th>Lettura</th><th>Scrittura</th><th>Orale</th><th>In tutto</th></tr></thead>'
            f'<tbody>{"".join(righe)}</tbody></table></div>'
            f'<div class="fonte">{ic("doc")}<span>Fonti: {fonti} · controllato il {data_breve(max(e["fatti"]["durata"]["verificato_il"] for e in enti))}</span></div>')


def pagina_esenzioni():
    """Esenzioni dall'esame B1 (art. 9.1 legge 91/1992), prove, orale, durata, domande. Ogni affermazione ha la sua fonte ufficiale."""
    fonte_minint = f'<a href="{MININT_DOMANDA}" rel="noopener">Ministero dell\'Interno, «Cittadinanza: invia la tua domanda»</a>'
    fonte_pdf = f'<a href="{PREFETTURA}" rel="noopener">nota della Prefettura sul certificato B1</a>'
    verifica = "controllato il 21 ottobre 2026"

    # Dal 31/10/2026 i casi di esonero, con tutte le fonti, sono nella pagina /esonero-test-italiano/: qui solo il riassunto.
    fonte_esonero = (f'<a href="{escape(esoneri["fonti"]["legge91"]["url"])}" rel="noopener">art. 9.1 della legge 91/1992</a> · '
                     f'<a href="{escape(esoneri["fonti"]["vademecum"]["url"])}" rel="noopener">Vademecum del Ministero dell\'Interno (aprile 2025)</a>')
    esenti = f"""<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:8px">
<li>{ic("ok")}<span>chi ha firmato l'<strong>accordo di integrazione</strong> (art. 4-bis del Testo unico sull'immigrazione)</span></li>
<li>{ic("ok")}<span>chi ha il <strong>permesso di soggiorno UE per soggiornanti di lungo periodo</strong> (la «carta di soggiorno»)</span></li>
<li>{ic("ok")}<span>chi ha <strong>gravi limitazioni</strong> nell'imparare la lingua per età, malattia o disabilità, con certificato di una struttura sanitaria pubblica (sentenza n. 25/2025 della Corte costituzionale)</span></li>
<li>{ic("doc")}<span>al posto del certificato vale un <strong>titolo di studio</strong> in lingua italiana di una scuola pubblica o paritaria, dalla scuola media in su</span></li>
</ul>
<div class="fonte">{ic("doc")}<span>Fonti: {fonte_esonero} · lette il {data_breve(esoneri["verificato_il"])}</span></div>
<p><a class="btn btn-2" href="../esonero-test-italiano/">{ic("scudo")}Chi è esonerato: tutti i casi, i documenti e le fonti</a></p>"""

    esempi = "".join(
        f'<li><span>{eb(e["sigla"])} <a href="{escape(e["fatti"]["esempi"]["url"])}" rel="noopener">{escape(e["fatti"]["esempi"]["testo"])}</a></span></li>'
        for e in enti)

    faq = [
        ("Chi è esente dall'esame B1 per la cittadinanza?",
         "Secondo la legge e le istruzioni del Ministero dell'Interno, non deve presentare il certificato chi ha firmato l'accordo di integrazione (art. 4-bis del Testo unico "
         "sull'immigrazione) e chi ha il permesso di soggiorno UE per soggiornanti di lungo periodo. Dal 2025 (sentenza n. 25 della Corte costituzionale) è esonerato anche chi ha "
         "gravi limitazioni nell'imparare la lingua, certificate da una struttura sanitaria pubblica. Per tutti gli altri serve un certificato di livello almeno B1 "
         "di un ente riconosciuto, oppure un titolo di studio in italiano di un istituto pubblico o paritario. La Prefettura valuta ogni caso. Tutti i casi sono nella pagina «Chi è esonerato»."),
        ("Ho un diploma o una laurea italiana: devo fare l'esame B1?",
         "Secondo la norma (art. 9.1 della legge 91/1992) al posto del certificato vale un titolo di studio rilasciato da un istituto di istruzione pubblico o "
         "paritario riconosciuto dal Ministero dell'Istruzione e dal Ministero degli Affari Esteri. La Prefettura di Milano indica l'autocertificazione per i titoli "
         "di enti pubblici e la copia autenticata per quelli di istituti paritari o privati. Chiedi conferma alla tua Prefettura prima di inviare la domanda."),
        ("Com'è l'orale dell'esame B1 per la cittadinanza?",
         "Dura da 10 minuti (CILS, CERT.IT) a 15 minuti circa (PLIDA). CILS: breve presentazione personale e dialogo con l'esaminatore. CELI 2 i: presentarsi, "
         "descrivere immagini, domande interculturali e di educazione civica, role play. CERT.IT: intervista, simulazione di ruolo e monologo. "
         "L'orale si fa in presenza; per CILS di solito nel pomeriggio dello stesso giorno dello scritto, per gli altri enti il giorno lo dice la sede."),
        ("Quanto dura l'esame B1 per la cittadinanza?",
         "In tutto da 1 ora e 40 minuti (CERT.IT) a 2 ore e 30 minuti (CELI 2 i cittadinanza). CILS B1 Cittadinanza circa 2 ore, PLIDA B1 circa 2 ore e 35 minuti. "
         "Lo scritto (ascolto, lettura, scrittura) viene prima; per CILS l'orale è di solito nel pomeriggio dello stesso giorno, per gli altri enti chiedi alla sede."),
        ("Quali domande ci sono nell'esame B1?",
         "Non esiste una lista di domande da imparare: le prove cambiano a ogni sessione. Ogni ente pubblica gratis una prova d'esempio ufficiale con audio e "
         "soluzioni; CELI pubblica anche le domande dell'orale. Gli argomenti sono quelli della vita quotidiana: casa, lavoro, servizi, salute, messaggi e email."),
        ("Quando arrivano i risultati?",
         "Dipende dall'ente: CILS circa 3 mesi dopo l'esame, CELI circa 90 giorni lavorativi, PLIDA online nel proprio account. I tempi e dove vederli sono nella pagina Risultati."),
    ]
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    faq_html = "".join(domanda(escape(q), escape(a)) for q, a in faq[:-1]) + domanda(
        escape(faq[-1][0]), escape(faq[-1][1]).replace("nella pagina Risultati", 'nella <a href="../risultati/">pagina Risultati</a>'))

    nota_consulenza = ("Questo sito non dà consulenza sulla pratica di cittadinanza. Ogni domanda la valuta la Prefettura: per il tuo caso chiedi lì, "
                       f'oppure leggi la <a href="{MININT_CITTADINANZA}" rel="noopener">pagina del Ministero dell\'Interno</a>.')
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Orale e domande", None))}
<span class="occhiello">{ic("scudo")}Con le fonti ufficiali</span>
<h1>Esame B1 per la cittadinanza: com'è l'orale, quanto dura, che domande ci sono (e chi è esente)</h1>
<p class="lead">Secondo i documenti ufficiali di CILS, CELI, PLIDA, CERT.IT e del Ministero dell'Interno (letti l'ultima volta il {data_breve(max([esoneri["verificato_il"]] + [e["fatti"]["durata"]["verificato_il"] for e in enti]))}): com'è fatto l'esame, com'è l'orale ente per ente, quanto dura e dove vedere domande vere. In breve anche chi è esente. Accanto a ogni risposta c'è la fonte ufficiale.</p>
</section>
{avviso(nota_consulenza)}
<div class="due">
<section>
<h2 id="esenzioni">{ic("scudo")}Chi è esente dall'esame B1, in breve</h2>
<p>Dal 4 dicembre 2018 chi chiede la cittadinanza per residenza o per matrimonio deve avere una conoscenza dell'italiano almeno di livello B1.
Lo dice l'<strong>art. 9.1 della legge 91/1992</strong>, inserito dal decreto-legge 113/2018 (il «decreto sicurezza»), convertito dalla legge 132/2018.
Non deve presentare il certificato:</p>
{esenti}
<h3>Tutti gli altri: serve il certificato</h3>
<p>Chi non rientra nei casi sopra deve allegare alla domanda un certificato di livello almeno B1 di un ente riconosciuto: CILS, CELI, PLIDA, CERT.IT (i 4 enti principali) o l'Università per Stranieri «Dante Alighieri» di Reggio Calabria, che il Vademecum del Ministero elenca come quinto ente.
La nota della Prefettura aggiunge che la certificazione si può conseguire anche presso i CPIA (Centri provinciali per l'istruzione degli adulti): molti CPIA sono sedi d'esame degli enti,
li trovi nell'<a href="../#citta">elenco per città</a>.</p>
<div class="fonte">{ic("doc")}<span>Fonti: {fonte_pdf} · {fonte_minint} · <a href="{DLCI_RESIDENZA}" rel="noopener">Dipartimento per le libertà civili, cittadinanza per residenza</a> ·
<a href="{NORMATTIVA_91}" rel="noopener">testo della legge 91/1992 su Normattiva</a> · {verifica}</span></div>
</section>
<aside>{modulo()}</aside>
</div>
<section>
<h2 id="prove">{ic("lista")}Com'è fatto l'esame: le 4 prove</h2>
<p>Tutti e quattro gli esami hanno le stesse prove: <strong>ascolto, lettura, scrittura e orale</strong>. Cambiano i tempi e il modo di contare i punti.</p>
{tabella_prove()}
</section>
<section>
<h2 id="orale">{ic("voce")}L'orale: come funziona</h2>
<p>L'orale si fa in presenza, con un esaminatore. Ecco cosa chiede ogni ente e quanto dura.</p>
{schede_per_ente("orale")}
</section>
<section>
<h2 id="durata">{ic("orologio")}Quanto dura l'esame</h2>
<p>Lo scritto dura da 1 ora e 30 minuti (CERT.IT) a 2 ore e 20 minuti (CELI e PLIDA); poi c'è l'orale di 10-15 minuti. I tempi di ogni prova sono nella tabella sopra;
cosa portare il giorno dell'esame è in <a href="../come-funziona/#durata">Come funziona</a>.</p>
</section>
<section>
<h2 id="domande">{ic("libro")}Le domande dell'esame: dove vedere esempi veri</h2>
<p>Non esiste una lista di domande da imparare a memoria: le prove cambiano a ogni sessione. Il modo migliore per capire com'è l'esame è la prova d'esempio ufficiale, gratis:</p>
<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:10px">{esempi}</ul>
<p class="small">Gli argomenti sono quelli della vita di ogni giorno: casa, lavoro, servizi, salute, messaggi ed email. <a href="../esempi/">Tutte le prove d'esempio, ente per ente, con cosa contengono</a> ·
<a href="../esempi/confronto/">i 4 esami a confronto</a>.</p>
</section>
<section>
<h2>{ic("info")}Risultati, costo, come iscriversi</h2>
{link_guide("../", salta="esenzioni-e-domande/")}
</section>
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
</section>"""
    pagina("esenzioni-e-domande/index.html",
           titolo_pagina("Esame B1 cittadinanza: orale, durata, domande ed esenzioni"),
           descrizione_pagina("Esame B1 per la cittadinanza: com'è l'orale di CILS, CELI, PLIDA e CERT.IT, quanto dura ogni prova, che domande ci sono "
                              "e, in breve, chi è esente."), corpo, jsonld)


# ---------------------------------------------------------------- prove d'esempio: indice /esempi/, una pagina per ente, confronto (dal 31/10/2026)
# Dati in dati/esempi.json (file ufficiali, struttura dell'esame, consigli, domande frequenti, frasi citate) e, per punteggio e
# recupero, dati/risultati.json. Controllo ripetibile dei link e delle frasi citate: raccolta/esempi.py. I file restano sui siti
# degli enti: solo link (CERT.IT nemmeno quelli: note legali di Roma Tre sul deep linking). /esempi-esame-b1/ → /esempi/ (301).
ICONA_FILE = {"PDF": "doc", "MP3": "cuffie", "ZIP": "archivio"}
ES = {e["sigla"]: e for e in esempi["enti"]}
TITOLI_ESEMPI = {  # (titolo della pagina, h1): parole cercate su Google il 31/10/2026 ("cils b1 cittadinanza pdf", "celi b1 cittadinanza esempio"...)
    "CILS": ("CILS B1 Cittadinanza: prove d'esame PDF, audio e chiavi",
             "CILS B1 Cittadinanza: l'esempio d'esame ufficiale, PDF e audio"),
    "CELI": ("Esempio esame CELI B1 cittadinanza (CELI 2 i): PDF, audio, orale",
             "CELI 2 i cittadinanza (B1): gli esempi d'esame ufficiali, PDF, audio e orale"),
    "PLIDA": ("PLIDA B1 esempio: prova d'esame PDF, audio e soluzioni",
              "PLIDA B1: la prova d'esempio ufficiale, PDF, audio e soluzioni"),
    "CERT.IT": ("CERT.IT B1 esempio d'esame: com'è fatto, PDF e audio ufficiali",
                "CERT.IT B1: l'esempio d'esame ufficiale e com'è fatto l'esame"),
}


# ---------------------------------------------------------------- formato «citabile» (27/11/2026)
# Scheda: studio-business/schede/2026-11-27-esameb1-citabile.md. Origine: esperimento di Visa Income
# (studio-business/intelaiatura/esperimento-citazioni-2026-10-31.md): le pagine con data di aggiornamento visibile, dateModified e
# un riquadro di dati ufficiali con fonte e data hanno ricevuto più visite da ChatGPT. Qui lo stesso formato va sulle pagine
# elencate in dati/citabile.json (quelle dove ChatGPT manda già lettori). Il testo NON è scritto pagina per pagina: tre regole
# (ente_b1, indice_b1, file) leggono i dati che il sito ha già, ognuno con la sua fonte ufficiale e la sua data di controllo.
# Non cambiano titolo, description, H1 e indirizzo. Per spegnere tutto: "attivo": false in dati/citabile.json.
CITABILE = json.loads((DATI / "citabile.json").read_text(encoding="utf-8"))
CITABILI = CITABILE["pagine"] if CITABILE.get("attivo") else {}
_DATI_FILE_CIT = {k: json.loads((DATI / f"{k}.json").read_text(encoding="utf-8")) for k in ("esempi_livelli", "esempi_ufficiali", "dopo_esame")}
CIT_SEGNA = "9999-12-31"  # segnaposto della data: extra() ci scrive la data del registro lastmod (la stessa della sitemap)
_RE_CIT_DATA = re.compile(r'<time class="cit-agg"[^>]*>[^<]*</time>|"dateModified": "[^"]*"')  # fuori dall'impronta: è la data stessa
CSS_CIT = (".cit{margin:18px 0 8px}.cit h2{margin:0 0 6px;font-size:1.2rem}.cit-data{font-size:.85rem;color:var(--ink-3);margin:0 0 10px}"
           ".cit-frase{margin:0 0 12px}.cit table.conf{min-width:0}.cit .cit-f{font-size:.82rem;color:var(--ink-3)}"
           ".cit td:first-child{font-weight:650}.cit-tutti summary{cursor:pointer;font-weight:650;color:var(--brand-ink);padding:8px 12px;min-height:32px}"
           ".cit-tutti[open] summary{margin-bottom:8px}"
           "@media (max-width:640px){.cit table.conf,.cit tbody{display:block}.cit thead{display:none}"
           ".cit tr{display:block;padding:10px 12px;border-bottom:1px solid var(--line)}.cit tbody tr:last-child{border-bottom:0}"
           ".cit table.conf td{display:block;border:0;padding:2px 0}"
           ".cit td[data-l]::before{content:attr(data-l) \": \";color:var(--ink-3);font-size:.85rem;font-weight:400}}")


# Su telefono la tabella è chiusa (un tocco la apre), così i file e i riquadri sotto non scendono troppo; su schermo largo è aperta.
JS_CIT = "(function(){var d=document.querySelector('.cit-tutti');if(d&&window.matchMedia&&matchMedia('(min-width:641px)').matches)d.open=true;})();"


def conta_file(lista):
    """«9 file (8 PDF e 1 MP3)» da un elenco di file dei dati: una voce dell'elenco = un file, come nel resto della pagina."""
    per = {}
    for f in lista:
        per[f["formato"]] = per.get(f["formato"], 0) + 1
    return f"{len(lista)} file ({' e '.join(f'{per[k]} {k}' for k in ('ZIP', 'PDF', 'MP3') if k in per)})"


def _punto(t):
    return t if t.endswith((".", "!", "?")) else t + "."


def _maiuscola(t):
    return t[0].upper() + t[1:]


def _cit_esempio(e):
    """(testo, fonti, data) dell'esempio d'esame ufficiale di un ente B1 (dati/esempi.json)."""
    if e.get("link_diretti", True):
        testo = f"Gratis, senza registrazione: {conta_file(e['file'])} sul sito dell'ente."
    else:
        testo = "Gratis, sulla pagina ufficiale dell'ente (da qui non mettiamo link diretti ai file)."
    return testo, [e["pagina"]], v_esempi(e)


def _cit_fatto(s, chiave):
    """(testo, fonti, data) di un fatto di dati/enti.json; se l'ente non pubblica il dato lo dice, come scheda_fatto()."""
    en = ENTE[s]
    f = en["fatti"].get(chiave)
    if not f:
        v = en.get("fatti_assenti_verificato_il") or max(x["verificato_il"] for x in en["fatti"].values())
        return (f"Il sito ufficiale {s} non lo indica: chiedilo alla sede d'esame.", [{"nome": f"sito ufficiale {s}", "url": en["sito"]}], v)
    return f["testo"], f["fonti"], f["verificato_il"]


def _cit_risultati(s, voce, campo):
    r = RISULTATI["enti"][s]
    return _punto(_maiuscola(r["tabella"][campo])), [r["fonti"][k] for k in r["voci"][voce]["fonti"]], RISULTATI["verificato_il"]


def _senza_doppi(fonti):
    """Le fonti senza ripetizioni: un indirizzo, un link."""
    viste = {}
    for f in fonti:
        viste.setdefault(f["url"], f)  # resta il primo nome
    return list(viste.values())


def _cit_cella_fonte(fonti, giorno):
    return f'<td class="cit-f" data-l="Fonte">{link_fonti(_senza_doppi(fonti))} · controllato il {data_breve(giorno)}</td>'


def _senza_nome(testo, esame):
    """Toglie il nome dell'esame ripetuto: in testa («CELI 2 i: scritto…») o tra parentesi in coda («100 € (B1 Cittadinanza)»)."""
    m = re.match(r"([^:.]{1,30}): ", testo)
    if m and m.group(1) in esame:
        testo = testo[m.end():]
    m = re.search(r" \(([^()]+)\)$", testo)
    if m and m.group(1) in esame:
        testo = testo[:m.start()]
    return testo


def _minuscola(t):
    return t if len(t) > 1 and (t[1].isupper() or t[1].isdigit()) else t[0].lower() + t[1:]


def _ente_e_sigla(s):
    return f"{ENTE[s]['ente']} ({s})"


def cit_ente_b1(voce):
    """Pagina di un esame B1: una riga per dato (esempio, durata, punteggio, recupero, costo, risultati)."""
    s = voce["ente"]
    esame = ES[s]["esame"]
    durata = ENTE[s]["fatti"]["durata"]
    t = RISULTATI["enti"][s]["tabella"]
    righe = [("Esempio d'esame ufficiale", *_cit_esempio(ES[s])),
             ("Quanto dura l'esame", _punto(_maiuscola(durata["prove"]["totale"])), durata["fonti"], durata["verificato_il"]),
             ("Per superare", *_cit_risultati(s, "punteggio", "superare")),
             ("Se non superi una parte", *_cit_risultati(s, "non_superato", "ripeti")),
             ("Quanto costa", *_cit_fatto(s, "costo")),
             ("Quando escono i risultati", *_cit_fatto(s, "risultati"))]
    superare = _senza_nome(t["superare"], esame)
    superare = ("il " if re.match(r"\d+ ?%", superare) else "") + superare
    # costo prima del recupero; se il prezzo breve vale per una versione dell'esame («100 € (B1 Cittadinanza)») la frase lo dice
    breve = ENTE[s]["fatti"]["costo"]["breve"]
    m = re.search(r"^(.*) \(([^()]+)\)$", breve)
    if m and m.group(2) in esame:
        costo = f"Il {m.group(2)} costa {m.group(1)}."
    else:
        costo = f"{'Costa' if breve[0].isdigit() else 'Il prezzo'} {_punto(breve)}"
    ripeti = t["ripeti"]
    if "non lo dice" in ripeti:  # l'ente non scrive la regola: frase intera, senza «Se non superi una parte,» davanti
        recupero = "Il sito non dice cosa succede se non superi una parte" + (": " + ripeti.split(": ", 1)[1] if ": " in ripeti else ".")
    else:
        recupero = "Se non superi una parte, " + _minuscola(_senza_nome(ripeti, esame))
    frase = (f"In breve: il {escape(esame)} dura {escape(durata['prove']['totale'])}. Per superare serve {escape(_punto(superare))} "
             f"{escape(costo)} {escape(_punto(recupero))}")
    corpo = "".join(f'<tr><td>{escape(n)}</td><td data-l="{escape(esame)}">{escape(x)}</td>{_cit_cella_fonte(f, g)}</tr>' for n, x, f, g in righe)
    tabella = ('<thead><tr><th scope="col">Dato</th><th scope="col">' + escape(esame) + '</th><th scope="col">Fonte ufficiale e data del controllo</th></tr></thead>'
               f"<tbody>{corpo}</tbody>")
    return f"{escape(esame)}: i dati ufficiali in breve", frase, tabella, [f for r in righe for f in r[2]], _ente_e_sigla(s)


def cit_indice_b1(voce):
    """Indice degli esempi B1: una riga per ente (esempio, durata, costo, risultati), con le fonti di tutti e quattro i dati."""
    corpo, fonti, parti = "", [], []
    for s in ENTE:
        e, en = ES[s], ENTE[s]
        durata, costo = en["fatti"]["durata"], en["fatti"]["costo"]
        ris = en["fatti"].get("risultati")
        t_es, f_es, g_es = _cit_esempio(e)
        _, f_ris, g_ris = _cit_fatto(s, "risultati")
        f_riga = _senza_doppi(f_es + durata["fonti"] + costo["fonti"][:1] + f_ris)  # costo: solo la fonte del prezzo breve scritto nella riga
        fonti += f_riga
        parti.append(f"{e['esame']}, {conta_file(e['file']) if e.get('link_diretti', True) else 'file sulla pagina ufficiale'}")
        corpo += (f'<tr><td><a href="{SLUG_ENTE[s]}/">{escape(e["esame"])}</a></td><td data-l="Esempio ufficiale">{escape(t_es)}</td>'
                  f'<td data-l="Durata">{escape(durata["prove"]["totale"])}</td><td data-l="Costo">{escape(costo["breve"])}</td>'
                  f'<td data-l="Risultati">{escape(ris["breve"]) if ris else "il sito ufficiale non lo indica"}</td>'
                  f'{_cit_cella_fonte(f_riga, min(g_es, durata["verificato_il"], costo["verificato_il"], g_ris))}</tr>')
    frase = f"In breve: {len(ENTE)} enti pubblicano gratis un esempio ufficiale dell'esame B1. Sono {escape('; '.join(parti))}."
    tabella = ('<thead><tr><th scope="col">Esame</th><th scope="col">Esempio ufficiale</th><th scope="col">Durata</th><th scope="col">Costo</th>'
               f'<th scope="col">Risultati</th><th scope="col">Fonti ufficiali e data del controllo</th></tr></thead><tbody>{corpo}</tbody>')
    return "Esempi d'esame B1: i dati ufficiali in breve", frase, tabella, fonti, elenco_e([_ente_e_sigla(s) for s in ENTE])


def cit_file(voce):
    """Pagine degli altri livelli: una riga per gruppo di file ufficiali (dati/esempi_livelli.json o dati/dopo_esame.json).
    La frase non ripete il primo paragrafo della pagina (che conta i file esame per esame): dice il totale dei link diretti e per
    quali esami il link porta alla pagina dell'ente. Con un solo gruppo non c'è frase: basta la riga."""
    corpo, fonti, enti_, n_diretti, con, senza = "", [], [], 0, [], []
    for g in voce["gruppi"]:
        D_ = _DATI_FILE_CIT[g["dati"]]
        if g["dati"] in ("esempi_livelli", "esempi_ufficiali"):
            gr = D_["gruppi"][g["gruppo"]]
            lista, esame, fonte, diretti, ente = gr["file"], gr["esame"], D_["fonti"][gr["fonte"]], gr.get("link_diretti", True), gr["ente"]
        else:  # dopo_esame: l'elenco dei file è la voce stessa; il nome dell'esame e l'ente sono scritti in citabile.json
            lista, esame, fonte, diretti, ente = D_["esempi"][g["gruppo"]], g["esame"], D_["fonti"][g["gruppo"]], True, g["ente"]
        if diretti:
            testo = f"{_maiuscola(conta_file(lista))} con link diretto in questa pagina, gratis."
            n_diretti += len(lista)
            con.append(esame)
        else:
            testo = "I file si scaricano dalla pagina ufficiale dell'ente: da qui non c'è un link diretto."
            senza.append(esame)
        fonti.append(fonte)
        enti_ += [ente] if ente not in enti_ else []
        corpo += f'<tr><td>{escape(esame)}</td><td data-l="File ufficiali">{escape(testo)}</td>{_cit_cella_fonte([fonte], D_[voce.get("data", "verificato_il")])}</tr>'
    frase = ""
    if len(voce["gruppi"]) > 1:
        if con:
            frase = f"In breve: {n_diretti} file ufficiali gratis con link diretto ({escape(elenco_e(con))})"
            frase += f"; per {escape(elenco_e(senza))} il link porta alla pagina ufficiale dell'ente." if senza else "."
        else:  # nessun gruppo con link diretti (pagine CELI di genera_ufficiali.py)
            frase = f"In breve: per {escape(elenco_e(senza))} i file si scaricano dalla pagina ufficiale dell'ente."
    tabella = ('<thead><tr><th scope="col">Esame</th><th scope="col">File ufficiali</th><th scope="col">Fonte ufficiale e data del controllo</th></tr></thead>'
               f"<tbody>{corpo}</tbody>")
    return f"Prove d'esempio {voce['nome']}: i dati ufficiali in breve", frase, tabella, fonti, elenco_e([_ente_e_sigla(x) for x in enti_])


REGOLE_CIT = {"ente_b1": cit_ente_b1, "indice_b1": cit_indice_b1, "file": cit_file}


def riquadro_citabile(percorso_pagina, al_posto=False):
    """(riquadro HTML, indirizzi delle fonti) per una pagina di dati/citabile.json. al_posto=True: il riquadro prende il posto di un
    blocco di contenuto della pagina (classe «cit card»: conta come blocco per il riquadro del Pass, che resta dove era);
    altrimenti classe «card cit», che fine_primo_blocco_di_contenuto() salta come gli altri riquadri.
    Tabella con una riga sola: sempre aperta, senza il comando per aprirla."""
    voce = CITABILI[percorso_pagina]
    titolo, frase, tabella, fonti, dati_di = REGOLE_CIT[voce["regola"]](voce)
    classe = "cit card" if al_posto else "card cit"
    n_righe = tabella.count("<tr>") - 1
    tab = f'<div class="tab-wrap"><table class="conf">{tabella}</table></div>'
    if n_righe > 1:
        tab = f'<details class="cit-tutti"><summary>Tutti i dati, con le fonti ufficiali ({n_righe})</summary>{tab}</details><script>{JS_CIT}</script>'
    return (f'<section class="{classe}" id="dati-ufficiali" aria-label="Dati ufficiali in breve"><style>{CSS_CIT}</style>'
            f'<h2>{ic("ok")}{escape(titolo)}</h2>'
            f'<p class="cit-data">Pagina aggiornata il <time class="cit-agg" datetime="{CIT_SEGNA}">{CIT_SEGNA}</time> · Dati: {escape(dati_di)} · '
            'fonti ufficiali e date dei controlli nella tabella</p>'
            + (f'<p class="cit-frase">{frase}</p>' if frase else "") + f"{tab}</section>"), list(dict.fromkeys(f["url"] for f in fonti))


def fine_blocco_titolo(corpo):
    """Indice subito dopo la fine della prima <section> di primo livello (il titolo della pagina)."""
    prof = 0
    for m in _RE_BLOCCHI.finditer(corpo):
        prof += -1 if m.group(1) else 1
        if prof == 0 and m.group(1):
            return m.end()
    raise SystemExit("riquadro citabile: la pagina non ha un blocco del titolo")


def scrivi_date_citabili(date_):
    """Dopo il registro lastmod: scrive nelle pagine citabili la data dell'ultima modifica vera (visibile e in dateModified)."""
    for u in CITABILI:
        f = file_di(u)
        h = f.read_text(encoding="utf-8")
        if h.count(CIT_SEGNA) != 3:
            raise SystemExit(f"{u}: il segnaposto della data del riquadro citabile deve comparire 3 volte, trovato {h.count(CIT_SEGNA)}")
        f.write_text(h.replace(f'datetime="{CIT_SEGNA}">{CIT_SEGNA}<', f'datetime="{date_[u]}">{data_breve(date_[u])}<').replace(CIT_SEGNA, date_[u]), encoding="utf-8")


def peso(byte):
    """Dimensione in unità decimali, alla maniera italiana: 168 KB, 39,5 MB."""
    if byte < 1_000_000:
        return f"{round(byte / 1000)} KB"
    return f"{byte / 1_000_000:.1f} MB".replace(".", ",")


def host(url):
    return re.sub(r"^https?://(www\.)?([^/]+).*$", r"\2", url)


def link_fonti(lista):
    return " · ".join(f'<a href="{escape(x["url"])}" rel="noopener">{escape(x["nome"])}</a>' for x in lista)


def riga_file(f):
    """Una riga dell'elenco dei file. Senza "url" (ente che non vuole link diretti ai file): solo il nome, niente link."""
    dim = (f'{f["numero"]} × ' if f.get("numero") else "") + peso(f["byte"])
    dettagli = [escape(dim)] + ([f'{f["pagine"]} pag.'] if f.get("pagine") else []) + [escape(f["data"])]
    nome = (f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>' if f.get("url")
            else f'<span class="nome">{escape(f["nome"])}</span>')
    return (f'<li><span class="fi">{ic(ICONA_FILE[f["formato"]])}</span>'
            f'<div>{nome}<span class="cosa">{escape(f["contenuto"][0].upper() + f["contenuto"][1:])}.</span></div>'
            f'<div class="meta"><strong>{f["formato"]}</strong><span>{" · ".join(dettagli)}</span></div></li>')


def v_esempi(e):
    """Data dell'ultimo controllo riuscito degli esempi di un ente (raccolta/esempi.py): la sua, se c'è (dal 25/11/2026), o quella generale."""
    return e.get("verificato_il") or esempi["verificato_il"]


def controllo_esempi():
    """«controllate il X» per l'indice /esempi/: una data sola se è uguale per tutti gli enti, altrimenti ente per ente."""
    date_ = {}
    for e in esempi["enti"]:
        date_.setdefault(v_esempi(e), []).append(e["sigla"])
    if len(date_) == 1:
        return f"controllate il {data_breve(next(iter(date_)))}"
    return "; ".join(f"{elenco_e(date_[g])} {'controllato' if len(date_[g]) == 1 else 'controllati'} il {data_breve(g)}" for g in sorted(date_, reverse=True))


def blocco_file(e):
    """I file ufficiali di un ente (link diretti) o, per CERT.IT, cosa trovi sulla pagina ufficiale (senza link ai file)."""
    v = data_breve(v_esempi(e))
    n = len(e["file"])
    if e.get("link_diretti", True):
        host_file = " o ".join(escape(h) for h in dict.fromkeys(host(f["url"]) for f in e["file"]))
        nota = f"Ogni link apre il file sul sito {host_file}. Data: ultima modifica del file sul server dell'ente, o data scritta nel file."
        controllo = f"File sul sito {host_file} · link controllati il {v}"
    else:
        nota = escape(e["senza_link_diretti"])
        controllo = f"Pagina ufficiale e file controllati il {v}"
    return (f'<p class="small" style="margin:0">{nota}</p><ul class="file-lista">{"".join(riga_file(f) for f in e["file"])}</ul>'
            f'<div class="fonte">{ic("doc")}<span>{controllo}</span></div>')


def tabella_struttura(e):
    """Prova per prova: cosa devi fare, tempo, punti (dati/esempi.json → prove). Su mobile ogni riga diventa una scheda."""
    righe = "".join(
        f'<tr><td><strong>{escape(p["nome"])}</strong></td><td data-l="Cosa devi fare">{escape(p["cosa"])}</td>'
        f'<td data-l="Tempo">{escape(p["tempo"])}</td><td data-l="Punti">{escape(p["punti"])}</td></tr>' for p in e["prove"])
    return ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Prova</th><th scope="col">Cosa devi fare</th>'
            f'<th scope="col">Tempo</th><th scope="col">Punti</th></tr></thead><tbody>{righe}</tbody></table></div>')


def fonte_risultati(s, chiave):
    """Fonte di una voce di dati/risultati.json (punteggio, non_superato), con la data di lettura."""
    r = RISULTATI["enti"][s]
    lista = [r["fonti"][k] for k in r["voci"][chiave]["fonti"]]
    return f'<div class="fonte">{ic("doc")}<span>{"Fonte" if len(lista) == 1 else "Fonti"}: {link_fonti(lista)} · {"letta" if len(lista) == 1 else "lette"} il {data_breve(RISULTATI["verificato_il"])}</span></div>'


def date_ente_html(prossime, s, rel):
    date_e = [x for x in prossime if x["ente"] == s]
    corpo = (lista_sessioni(date_e[:6], con_filtri=False) if date_e
             else "<p>Nessuna data futura pubblicata dall'ente per ora. Controlliamo il calendario ufficiale ogni settimana.</p>")
    return corpo + f'<p><a href="{rel}ente/{SLUG_ENTE[s]}/">{escape(NOME_RICERCA[s])}: tutte le date, il costo e le sedi</a></p>'


def faq_html_e_jsonld(faq):
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    return jsonld, "".join(domanda(escape(q), escape(a)) for q, a in faq)


def pagina_esempi(prossime):
    """Indice /esempi/: cosa pubblica ogni ente, durata e punteggio in breve, come esercitarti, condizioni d'uso, domande."""
    v = data_breve(max(v_esempi(e) for e in esempi["enti"]))
    vai = "".join(
        f'<a class="es-{e["sigla"].replace(".", "")}" id="{SLUG_ENTE[e["sigla"]]}" href="{SLUG_ENTE[e["sigla"]]}/"><span class="ri">{eb(e["sigla"])}{ic("freccia")}</span>'
        f'<span>{escape(e["esame"])}</span><small>{f"{len(e['file'])} file" if e.get("link_diretti", True) else "dalla pagina ufficiale"} · '
        f'{escape(e["materiali"]["audio"])}</small></a>' for e in esempi["enti"])

    def cella(x):
        return f'<td class="{"no" if x.startswith("no") else "si"}">{escape(x)}</td>'
    righe = "".join(
        f'<tr><td>{eb(e["sigla"])}<br><a href="{SLUG_ENTE[e["sigla"]]}/">{escape(e["esame"])}</a></td>'
        + "".join(cella(e["materiali"][k]) for k in ("audio", "soluzioni", "trascrizioni", "orale"))
        + f'<td>{escape(e["aggiornato"])}</td></tr>' for e in esempi["enti"])
    tabella = (f'<div class="tab-wrap es-tab"><table class="conf"><thead><tr><th>Esame</th><th>Audio</th><th>Soluzioni</th><th>Trascrizione dell\'audio</th>'
               f'<th>Orale</th><th>File del</th></tr></thead><tbody>{righe}</tbody></table></div>')
    breve = "".join(
        f'<tr><td>{eb(s)}<strong>{escape(ES[s]["esame"])}</strong><br><a class="ris-guida" href="{SLUG_ENTE[s]}/">Esempio e prove {escape(s)} {ic("freccia")}</a></td>'
        f'<td data-l="Quanto dura">{escape(ENTE[s]["fatti"]["durata"]["prove"]["totale"])}</td>'
        f'<td data-l="Per superare">{escape(RISULTATI["enti"][s]["tabella"]["superare"])}</td>'
        f'<td data-l="Se non superi una parte">{escape(RISULTATI["enti"][s]["tabella"]["ripeti"])}</td></tr>' for s in ENTE)
    tab_breve = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Quanto dura</th>'
                 f'<th scope="col">Per superare</th><th scope="col">Se non superi una parte</th></tr></thead><tbody>{breve}</tbody></table></div>')

    # Consigli presi dai documenti ufficiali degli enti (ognuno con la sua fonte).
    cils_svolg = "https://cils.unistrasi.it/1/94/28/Come_si_svolgono_gli_esami_CILS.htm"
    quaderno_plida = ES["PLIDA"]["fonti_prova"][0]
    certit_pag = ES["CERT.IT"]["fonti_prova"][0]
    consigli = [
        ("Fai la prova intera, con i tempi veri e nell'ordine dell'esame",
         "All'esame CILS si comincia con l'ascolto, poi la lettura, poi la scrittura; l'orale è di solito nel pomeriggio. "
         "PLIDA scrive il tempo all'inizio di ogni prova e non permette appunti, dizionari, libri né telefono: allenati allo stesso modo.",
         [{"nome": "CILS, come si svolgono gli esami", "url": cils_svolg}, quaderno_plida]),
        ("Ascolta ogni audio due volte, non di più",
         "Nel CILS B1 Cittadinanza ogni testo dell'ascolto si sente due volte; nel CERT.IT B1 lo dicono le consegne delle prove di ascolto 1 e 2. "
         "Dopo la prova controlla con la trascrizione (CILS, CELI e PLIDA la pubblicano) le parti che non hai capito.",
         [ES["CILS"]["fonti_prova"][0], certit_pag]),
        ("Segna le risposte sul foglio delle risposte, con la penna giusta",
         "Stampa il foglio delle risposte ufficiale. CILS accetta solo la penna nera; PLIDA chiede una penna non cancellabile blu o nera, niente matita né bianchetto, "
         "e dà 10 minuti alla fine per copiare le risposte sul foglio. Poi correggi con le chiavi.",
         [{"nome": "CILS, come si svolgono gli esami", "url": cils_svolg}, quaderno_plida]),
        ("Nella scrittura conta le parole e rileggi con i criteri ufficiali",
         "Ogni ente chiede un numero preciso di parole: CILS un'email di 80-120, CELI 40-50 e 80-90, PLIDA 110-150 e 70-100, CERT.IT testi brevi (50-80 parole negli esempi della pagina B1). "
         "I criteri di valutazione dicono cosa conta: per CILS efficacia comunicativa, correttezza, lessico, ortografia. PLIDA pubblica anche una prova di scrittura commentata.",
         [{"nome": "criteri di valutazione CILS (PDF)", "url": ES["CILS"]["fonti_prova"][1]["url"]}, ES["CELI"]["fonti_prova"][0], quaderno_plida, certit_pag]),
        ("Prepara l'orale ad alta voce, cominciando da te",
         "Tutti e quattro gli orali cominciano con una presentazione: CILS circa 1 minuto partendo da una lista di domande, PLIDA circa 2 minuti (non valutati) sui tuoi progetti di studio o lavoro, "
         "CELI e CERT.IT con domande su di te. "
         "Poi esercitati sulle tracce ufficiali: le immagini e le domande dell'input orale CELI, la prova del candidato PLIDA (3 minuti di preparazione, con appunti), il «Parlato» CERT.IT.",
         [ES["CILS"]["fonti_prova"][0], quaderno_plida, ES["CELI"]["fonti_prova"][0], {"nome": "input orale CELI 2 i (PDF)", "url": ES["CELI"]["file"][2]["url"]}, certit_pag]),
    ]
    passi = "".join(
        f'<li><div><strong>{t}</strong><p>{escape(x)}</p><div class="fonte">{ic("doc")}<span>Fonte: {link_fonti(f)}</span></div></div></li>'
        for t, x, f in consigli)
    uso = "".join(f'<li><span><strong>{escape(u["ente"])}</strong>: {escape(u["testo"])} (<a href="{escape(u["url"])}" rel="noopener">fonte</a>).</span></li>' for u in esempi["uso"])

    faq = [
        ("Dove trovo gli esempi ufficiali dell'esame B1 per la cittadinanza?",
         "Ogni ente li pubblica gratis sul suo sito: CILS (Università per Stranieri di Siena) alla pagina «Prove Liv. B1 c», CELI (Università per Stranieri di Perugia) alla pagina «Esami CELI immigrati», "
         "PLIDA (Società Dante Alighieri) alla pagina «Preparati all'esame», CERT.IT (Università Roma Tre) in fondo alla pagina «Livello B1». Si scaricano senza registrazione (controllato il " + v + ")."),
        ("C'è una simulazione dell'esame B1 per la cittadinanza?",
         "Gli enti pubblicano prove d'esempio complete, con audio e soluzioni: stampale e falle con i tempi veri (nella nostra pagina «Simulazione» c'è un cronometro con i minuti di ogni esame). "
         "Nelle pagine ufficiali che abbiamo controllato non c'è un test interattivo online gratuito. A pagamento, l'Università per Stranieri di Siena organizza esercitazioni online CILS "
         f"con tutor ({ES['CILS']['esercitazioni']['costo_eur']} €). Il CERT.IT B1 a Roma Tre si fa al computer (nei centri convenzionati chiedi alla sede), ma sempre in sede."),
        ("L'esame B1 per la cittadinanza è difficile?",
         "Dipende da quanto sei preparato. Il livello B1 chiede di capire i punti principali di testi chiari sulla vita di tutti i giorni e di farsi capire: il sillabo CILS parla di "
         "una produzione «comunicativamente efficace, anche se contiene errori». Per superarlo servono il 60% dei punti nello scritto e nell'orale del CERT.IT, almeno 18 su 30 in ogni abilità "
         "del PLIDA, almeno 72 su 120 nello scritto del CELI 2 i, più un minimo nell'orale. Per capire il tuo livello fai una prova d'esempio ufficiale e correggila con le chiavi."),
        ("Le prove d'esempio hanno le soluzioni e l'audio?",
         "Sì, tutte e quattro. CILS: chiavi, MP3 e trascrizione. CELI: chiavi, MP3 e trascrizione dentro i due zip. PLIDA: soluzioni, trascrizioni e MP3 nello zip. "
         "CERT.IT: chiavi e 3 file MP3; nei file pubblicati non c'è la trascrizione dell'audio."),
        ("Le domande dell'esame sono le stesse degli esempi?",
         "No. Le prove cambiano a ogni sessione: gli esempi servono a capire com'è fatto l'esame (tipo di domande, tempi, punti), non a imparare le risposte a memoria."),
    ]
    jsonld, faq_html = faq_html_e_jsonld(faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Prove d'esempio", None))}
<span class="occhiello">{ic("libro")}Fonti ufficiali · ultimo controllo il {v}</span>
<h1>Esempi d'esame B1 per la cittadinanza: le prove ufficiali gratis, PDF e audio</h1>
<p class="lead">Secondo le pagine ufficiali dei 4 enti ({controllo_esempi()}), CILS, CELI, PLIDA e CERT.IT pubblicano gratis una prova d'esempio del B1 con audio e soluzioni.
Le prove d'esempio si scaricano e si fanno online, a casa; l'esame vero invece si fa in presenza, in una sede d'esame (<a href="../come-funziona/#online">fonti</a>). Scegli l'ente: per ognuno trovi i link ai file ufficiali (per CERT.IT la pagina dell'ente), com'è fatta ogni prova, quanto dura e quanti punti servono.</p>
<nav class="es-vai" aria-label="Esempi ente per ente">{vai}</nav>
<p>{ic("matita")} In più, scritta da noi (non ufficiale): <a href="../{PV.PERCORSO}">prova B1 online gratis, con correzione automatica e spiegazioni</a>.</p>
</section>
{segnaposto_piu_usate("esempi")}
{avviso("I file sono degli enti e restano sui loro siti: qui ci sono solo i link e una descrizione. Sono protetti dal diritto d'autore: scaricali per studiare, ma non ricaricarli su altri siti. <a href=\"#uso\">Le condizioni d'uso</a>.")}
<section>
<h2 id="confronto">{ic("lista")}Cosa trovi negli esempi, ente per ente</h2>
{tabella}
</section>
<section>
<h2 id="durata">{ic("orologio")}Durata e punteggio, in breve</h2>
<p>Tutti e quattro gli esami hanno ascolto, lettura, scrittura e orale. Cambiano i tempi, il modo di contare i punti e cosa succede se non superi una parte.</p>
{tab_breve}
<p><a href="confronto/">{ic("lista")} I 4 esami a confronto, prova per prova: tipo di domande, parole da scrivere, orale</a></p>
<div class="griglia link3"><a href="simulazione/">{ic("orologio")}<span>Simulazione con il cronometro<small>le prove ufficiali con i tempi veri</small></span></a><a href="prova-scritta/">{ic("matita")}<span>La prova scritta<small>tracce, parole, criteri e contaparole</small></span></a><a href="ascolto/">{ic("cuffie")}<span>L'ascolto<small>gli audio MP3 ufficiali, con domande e chiavi</small></span></a><a href="prova-orale/">{ic("voce")}<span>La prova orale<small>le tracce e i file ufficiali, parte per parte</small></span></a></div>
<div class="fonte">{ic("doc")}<span>Fonti: i documenti ufficiali citati in ogni pagina ente · durata da sillabi e descrizioni (somma dei tempi delle prove, se l'ente non dà il totale) · punteggi letti il {data_breve(RISULTATI["verificato_il"])}</span></div>
</section>
<div class="due">
<section>
<h2 id="esercitarti">{ic("ok")}Come esercitarti</h2>
<p>Cinque consigli presi dai documenti ufficiali degli enti.</p>
<ol class="passi">{passi}</ol>
{libro_dopo("esempi/")}
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../", gratis="#confronto", libro=False)}
<section>
<h2 id="esonero">{ic("scudo")}Devi davvero fare l'esame?</h2>
<p>Non tutti devono presentare il certificato B1 per la cittadinanza: per esempio chi ha il permesso di soggiorno UE per soggiornanti di lungo periodo o ha firmato l'accordo di integrazione.
<a href="../esonero-test-italiano/">Chi è esonerato dal B1 e dal test A2 per la carta di soggiorno, con le fonti</a>.</p>
<p>Hai deciso di farlo? <a href="../iscrizione/">{RIGA_ISCRIZIONE}</a>.</p>
</section>
<section>
<h2 id="uso">{ic("scudo")}Condizioni d'uso dei materiali</h2>
<p>Le prove d'esempio si scaricano gratis dai siti degli enti per prepararsi all'esame, ma non sono materiali liberi:</p>
<ul>{uso}<li><span><strong>CELI</strong>: sul sito del CVCL non abbiamo trovato una nota specifica; valgono le regole generali del diritto d'autore.</span></li></ul>
<p>Se sei un insegnante e vuoi usarle in classe, condividi il link alla pagina ufficiale; per altri usi chiedi all'ente.</p>
<div class="fonte">{ic("doc")}<span>Note lette il 26 ottobre 2026.</span></div>
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2 id="altri-livelli">{ic("libro")}Ti serve un altro livello?</h2>
<div class="altre"><a href="cils-b1-standard/">CILS B1 standard (non Cittadinanza)</a><a href="celi-2/">CELI 2 e CELI 2 i (B1): i file del CVCL</a><a href="a2/">Prove d'esempio A2 (carta di soggiorno)</a><a href="b2/">Prove d'esempio B2</a><a href="../dopo-esame/">Dopo l'esame: certificato e tempi</a></div>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../", salta="esempi/", dopo_b1=False)}
</section>
{riquadro_libro()}"""
    pagina("esempi/index.html",
           # 29/12/2026 (audit punto 8): il titolo non promette un test online (la pagina è l'elenco dei file ufficiali); uguale all'H1 nel senso
           titolo_pagina("Esempi d'esame B1 cittadinanza: prove ufficiali gratis, PDF e audio", "Esempi d'esame B1 cittadinanza: prove ufficiali, PDF e audio"),
           descrizione_pagina("Test di italiano B1 per la cittadinanza online: prove ufficiali gratuite (CILS, CELI 2 i, PLIDA, CERT.IT) con PDF, audio e "
                              "soluzioni. Durata e punteggio."), corpo, jsonld)


def esercitazioni_html(e):
    """Esercitazioni online ufficiali a pagamento (oggi solo CILS, dati/esempi.json → esercitazioni)."""
    x = e.get("esercitazioni")
    if not x:
        return ""
    v = il(x["verificato_il"]) + data_breve(x["verificato_il"])
    return f"""
<section>
<h2 id="esercitazioni">{ic("scudo")}Esercitazioni online ufficiali, con tutor</h2>
<p>{escape(x["cosa"])} Costo: <strong>{x["costo_eur"]} €</strong>. {escape(x["nota"])}</p>
<p class="small">{escape(x["ultime"])} Le date del prossimo turno non erano ancora pubblicate {v}.</p>
<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(x["url"])}" rel="noopener">Università per Stranieri di Siena, esercitazioni online CILS</a> · letta {v}</span></div>
</section>"""


def altre_prove_cils(v):
    """Sotto i file di /esempi/cils/ (25/11/2026): le sessioni passate del B1 Cittadinanza non sono pubblicate; il B1 standard è un altro esame."""
    return (f'<p class="ris-nota"><strong>Prove di altre sessioni.</strong> Il {v} sulla pagina ufficiale c\'è un solo esempio del B1 Cittadinanza, quello qui sopra: '
            "prove delle sessioni passate di questo esame, sulle pagine ufficiali controllate, non ce ne sono. "
            "Pubblica invece la sessione di giugno 2017 del CILS B1 standard, che è un altro esame: "
            '<a href="../cils-b1-standard/">i file del CILS B1 standard e cosa cambia</a>.</p>')


def pagina_esempi_ente(e, prossime):
    """/esempi/<ente>/: file ufficiali, struttura prova per prova, punteggio per superare, recupero, come usare l'esempio, date, domande."""
    s = e["sigla"]
    sl = SLUG_ENTE[s]
    v = data_breve(v_esempi(e))
    en = ENTE[s]
    t = RISULTATI["enti"][s]["tabella"]
    voci = RISULTATI["enti"][s]["voci"]
    totale = en["fatti"]["durata"]["prove"]["totale"]
    nome_pagina = e["pagina"]["nome"].split(", ")[0]
    formati = sorted({f["formato"] for f in e["file"]}, key=["PDF", "MP3", "ZIP"].index)
    if e.get("link_diretti", True):
        prima = (f"Secondo la pagina ufficiale «{escape(nome_pagina)}» ({escape(en['ente'])}), controllata il {v}, l'esempio d'esame del {escape(e['esame'])} "
                 f"è gratis e si scarica senza registrazione: {len(e['file'])} file ({', '.join(formati)}).")
    else:
        prima = (f"Secondo la pagina ufficiale «{escape(nome_pagina)}» ({escape(en['ente'])}), controllata il {v}, l'esempio d'esame del {escape(e['esame'])} "
                 "è gratis e si scarica in fondo a quella pagina: uno zip con 4 PDF e 3 file audio.")
    breve = (f'<div class="fatti">'
             f'<div class="fatto"><div class="f-et">{ic("orologio")}<span>Quanto dura</span></div><p><strong>{escape(totale[0].upper() + totale[1:])}</strong></p></div>'
             f'<div class="fatto"><div class="f-et">{ic("ok")}<span>Per superare</span></div><p>{escape(t["superare"][0].upper() + t["superare"][1:])}</p></div>'
             f'<div class="fatto"><div class="f-et">{ic("attenzione")}<span>Se non superi una parte</span></div><p>{escape(t["ripeti"])}</p></div></div>')
    passi = "".join(
        f'<li><div><strong>{escape(c["t"])}</strong><p>{escape(c["x"])}</p><div class="fonte">{ic("doc")}<span>Fonte: {link_fonti(c["fonti"])}</span></div></div></li>'
        for c in e["come_usare"])
    jsonld, faq_html = faq_html_e_jsonld(e["faq"])
    altri = "".join(f'<a href="../{SLUG_ENTE[x]}/">Esempio {escape(x)}</a>' for x in ENTE if x != s)
    titolo_file = "I file ufficiali" if e.get("link_diretti", True) else "Cosa trovi sulla pagina ufficiale"
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Prove d'esempio", "../"), (s, None))}
<span class="occhiello">{ic("libro")}{escape(en["ente"])} · controllato il {v}</span>
<h1>{escape(TITOLI_ESEMPI[s][1])}</h1>
<p class="lead">{prima} Qui sotto trovi cosa c'è nei file, com'è fatto l'esame prova per prova e quanti punti servono per superarlo.</p>
<div class="azioni"><a class="btn" href="{escape(e["pagina"]["url"])}" rel="noopener">{ic("freccia")}Pagina ufficiale {escape(s)}</a><a class="btn btn-2" href="#file">{ic("archivio")}{titolo_file}</a></div>
</section>
{"<!--cit-->" if f"esempi/{sl}/" in CITABILI else f'<section class="ris-sez" aria-label="In breve">{breve}</section>'}
{prepararsi_cils(prossime) if s == "CILS" else ""}<section>
<h2 id="file">{ic("archivio")}{titolo_file}</h2>
<div class="es-card es-{s.replace(".", "")}">{blocco_file(e)}</div>{altre_prove_cils(v) if s == "CILS" else ""}
</section>
{libro_dopo(f"esempi/{sl}/")}
<section>
<h2 id="prove">{ic("lista")}Com'è fatto l'esame {escape(e["esame"])}, prova per prova</h2>
{tabella_struttura(e)}
<p class="ris-nota">{escape(e["nota_prove"])} In tutto: {escape(totale)}.</p>
<div class="fonte">{ic("doc")}<span>{"Fonte" if len(e["fonti_struttura"]) == 1 else "Fonti"}: {link_fonti(e["fonti_struttura"])} · controllato il {v}</span></div>
</section>
<section class="ris-sez">
<h2 id="punteggio">{ic("ok")}Quanti punti servono per superare</h2>
<p>{con_mail(escape(voci["punteggio"]["testo"]))}</p>
{fonte_risultati(s, "punteggio")}
</section>
<section class="ris-sez">
<h2 id="non-superato">{ic("attenzione")}Se non superi una parte</h2>
<p>{con_mail(escape(voci["non_superato"]["testo"]))}</p>
{fonte_risultati(s, "non_superato")}
<p><a href="../../risultati/{SLUG_RISULTATI[s]}/">Risultati {escape(s)}: dove vederli e quando escono</a></p>
</section>
<section>
<h2 id="come-usare">{ic("matita")}Come usare questo esempio</h2>
<ol class="passi">{passi}</ol>
<p><a href="../simulazione/">{ic("orologio")} Fai la simulazione con il cronometro</a> · <a href="../prova-scritta/#{sl}">{ic("matita")} La prova scritta {escape(s)}: tracce, criteri e contaparole</a></p>
</section>{esercitazioni_html(e)}
<div class="due">
<section>
<h2 id="date">{ic("cal")}Prossime date {escape(s)} (livello B1)</h2>
{date_ente_html(prossime, s, "../../")}
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../../", gratis="#file")}
<section>
<h2 id="domande">{ic("info")}Domande frequenti sull'esempio {escape(s)}</h2>
{faq_html}
</section>
<section>
<h2>{ic("libro")}Esempi degli altri enti</h2>
<div class="altre"><a href="../">Tutti gli esempi</a>{altri}{'<a href="../cils-b1-standard/">CILS B1 standard</a>' if s == "CILS" else ""}{'<a href="../celi-2/">CELI 2 e CELI 2 i: i file del CVCL, uno per uno</a>' if s == "CELI" else ""}<a href="../confronto/">I 4 esami a confronto</a><a href="../../esonero-test-italiano/">Chi è esonerato</a></div>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../../", salta="esempi/", dopo_b1=False)}
</section>"""
    n = len(e["file"])
    sup = t["superare"]
    descr = descrizione_pagina(
        f"{e['esame']}: esempio d'esame ufficiale gratis ({n} file: {', '.join(formati)}), com'è fatta ogni prova, durata e punteggio per superare: {sup}.",
        f"{e['esame']}: esempio d'esame ufficiale gratis ({', '.join(formati)}), com'è fatta ogni prova e punteggio per superare: {sup}.",
        f"{e['esame']}: esempio d'esame ufficiale gratis, com'è fatta ogni prova, quanto dura e punteggio per superare: {sup}.",
        f"{e['esame']}: esempio d'esame ufficiale gratis ({', '.join(formati)}), prove, durata, punteggio per superare e cosa fare se non superi.")
    pagina(f"esempi/{sl}/index.html", titolo_pagina(TITOLI_ESEMPI[s][0]), descr, corpo, jsonld)


def pagina_confronto(prossime):
    """/esempi/confronto/: i 4 esami B1 a confronto (durata, prove, scrittura, orale, punteggio, recupero, costo, sedi)."""
    v = data_breve(esempi["verificato_il"])
    vr = data_breve(RISULTATI["verificato_il"])
    righe_breve = []
    for s in ENTE:
        en = ENTE[s]
        orale = next(p for p in ES[s]["prove"] if p["nome"] in ("Orale", "Parlare"))
        p = prossima_di(prossime, [s])
        prossimo = f'{data_breve(p["data"])}' if p else "nessuna data nuova pubblicata"
        righe_breve.append(
            f'<tr><td>{eb(s)}<strong>{escape(ES[s]["esame"])}</strong><br><a class="ris-guida" href="../{SLUG_ENTE[s]}/">Esempio {escape(s)} {ic("freccia")}</a></td>'
            f'<td data-l="Quanto dura">{escape(en["fatti"]["durata"]["prove"]["totale"])}</td>'
            f'<td data-l="Orale">{escape(orale["tempo"])}</td>'
            f'<td data-l="Per superare">{escape(RISULTATI["enti"][s]["tabella"]["superare"])}</td>'
            f'<td data-l="Se non superi una parte">{escape(RISULTATI["enti"][s]["tabella"]["ripeti"])}</td>'
            f'<td data-l="Costo">{escape(en["fatti"]["costo"]["breve"])}</td>'
            f'<td data-l="Prossima data B1">{escape(prossimo)}<br><span class="small">{sum(1 for x in sedi if x["ente"] == s)} sedi in Italia</span></td></tr>')
    tab_breve = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Quanto dura</th><th scope="col">Orale</th>'
                 '<th scope="col">Per superare</th><th scope="col">Se non superi una parte</th><th scope="col">Costo</th><th scope="col">Prossima data B1</th></tr></thead>'
                 f'<tbody>{"".join(righe_breve)}</tbody></table></div>')

    def prova_di(s, *nomi):
        p = next(x for x in ES[s]["prove"] if x["nome"].split(" (")[0] in nomi)
        return f'{escape(p["cosa"])} <span class="small">({escape(p["tempo"])})</span>'
    colonne = [("Ascolto", ("Ascolto", "Ascoltare")), ("Lettura", ("Lettura", "Lettura e grammatica", "Leggere")),
               ("Scrittura", ("Scrittura", "Scrivere")), ("Orale", ("Orale", "Parlare"))]
    righe_prove = "".join(
        f'<tr><td>{eb(s)}<strong>{escape(ES[s]["esame"])}</strong></td>'
        + "".join(f'<td data-l="{c}">{prova_di(s, *nomi)}</td>' for c, nomi in colonne) + "</tr>" for s in ENTE)
    tab_prove = ('<div class="tab-wrap ris-tab cf-tab"><table class="conf"><thead><tr><th scope="col">Esame</th>'
                 + "".join(f'<th scope="col">{c}</th>' for c, _ in colonne) + f'</tr></thead><tbody>{righe_prove}</tbody></table></div>')
    fonti_tutte = " · ".join(f'{escape(s)}: {link_fonti(ES[s]["fonti_struttura"][:1])}' for s in ENTE)
    citt = "".join(f'<li><span>{eb(s)} {escape(ENTE[s]["cittadinanza"])}</span></li>' for s in ENTE)
    vade = esoneri["fonti"]["vademecum"]
    faq = [
        ("Qual è l'esame B1 più facile per la cittadinanza?",
         "Nessun ente dice che il suo esame è più facile, e non lo diciamo noi. Gli esami sono diversi: CILS B1 Cittadinanza ha una sola email da scrivere ma non permette di rifare solo una parte; "
         "PLIDA chiede 18 punti su 30 in ogni abilità e permette di recuperare le abilità non superate per 18 mesi; CELI 2 i ha un orale con domande di educazione civica; "
         "CERT.IT a Roma Tre si fa al computer. Il modo migliore per scegliere è fare due prove d'esempio ufficiali e vedere dove vai meglio."),
        ("Che differenza c'è tra CILS, CELI e PLIDA?",
         "Tutti e tre hanno ascolto, lettura, scrittura e orale. Cambiano i tempi (CILS circa 2 ore, CELI 2 i 2 ore e 30 minuti, PLIDA circa 2 ore e 35 minuti), le prove di scrittura "
         "(CILS un'email di 80-120 parole; CELI risposte brevi, un'email di 40-50 e un messaggio di 80-90; PLIDA due testi di 110-150 e 70-100), l'orale e le regole se non superi una parte."),
        ("Quanto dura l'esame B1 per la cittadinanza?",
         "Sommando i tempi delle prove scritti dagli enti: CERT.IT 1 ora e 40 minuti, CILS B1 Cittadinanza circa 2 ore, CELI 2 i 2 ore e 30 minuti (dato dell'ente), PLIDA B1 circa 2 ore e 35 minuti. "
         "L'orale dura da 10 a 15 minuti e di solito si fa dopo lo scritto."),
        ("Posso rifare solo la parte che non ho superato?",
         "Dipende dall'ente. CILS B1 Cittadinanza: no, si rifà tutto l'esame. CELI: entro un anno rifai solo lo scritto o solo l'orale, pagando il 70% della tassa. "
         "PLIDA: entro 18 mesi recuperi da 1 a 3 abilità, anche in un altro centro. CERT.IT: il sito non lo dice per il B1, chiedi alla sede."),
        ("Per la cittadinanza vale qualunque dei 4 esami?",
         "Il Vademecum del Ministero dell'Interno (aprile 2025) elenca come enti certificatori riconosciuti l'Università per Stranieri di Siena (CILS), l'Università per Stranieri di Perugia (CELI), "
         "l'Università Roma Tre (CERT.IT), la Società Dante Alighieri (PLIDA) e l'Università per Stranieri «Dante Alighieri» di Reggio Calabria (che questo sito non tratta). Il certificato deve essere almeno di livello B1. Per il tuo caso chiedi alla Prefettura."),
    ]
    jsonld, faq_html = faq_html_e_jsonld(faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Prove d'esempio", "../"), ("Confronto", None))}
<span class="occhiello">{ic("lista")}Fonti ufficiali · controllato il {v}</span>
<h1>CILS, CELI, PLIDA o CERT.IT: l'esame B1 per la cittadinanza a confronto</h1>
<p class="lead">Secondo i documenti ufficiali dei 4 enti (sillabi, descrizioni dell'esame e pagine del livello B1, controllati il {v}), tutti e quattro gli esami hanno ascolto, lettura, scrittura e orale.
Cambiano la durata, il tipo di domande, il punteggio per superare e cosa succede se non superi una parte.</p>
</section>
<section>
<h2 id="in-breve">{ic("orologio")}In breve: durata, punteggio, recupero, costo</h2>
{tab_breve}
<div class="fonte">{ic("doc")}<span>Fonti: durata da sillabi e descrizioni ufficiali (somma dei tempi delle prove, se l'ente non dà il totale); punteggi e recupero dalle pagine e dai regolamenti degli enti, letti il {vr}; costo dalle pagine ufficiali (<a href="../../costo/">tutti i costi</a>); date e sedi dal nostro <a href="../../#date">calendario</a>.</span></div>
</section>
<section>
<h2 id="prove">{ic("lista")}Prova per prova: cosa devi fare</h2>
<p>Le stesse quattro abilità, ma domande diverse. Nel CELI 2 i lettura e scrittura si fanno insieme in 2 ore; nel CERT.IT ascolto, lettura e scrittura in 90 minuti in tutto.</p>
{tab_prove}
<div class="fonte">{ic("doc")}<span>Fonti: {fonti_tutte} · controllato il {v}</span></div>
</section>
<section>
<h2 id="differenze">{ic("info")}Le differenze che contano</h2>
<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:10px">
<li>{ic("attenzione")}<span><strong>Se non superi una parte.</strong> CILS B1 Cittadinanza: rifai tutto. CELI: rifai solo lo scritto o solo l'orale entro un anno (70% della tassa). PLIDA: recuperi fino a 3 abilità entro 18 mesi, anche in un altro centro. CERT.IT: il sito non lo dice per il B1.</span></li>
<li>{ic("matita")}<span><strong>Scrittura.</strong> CILS: un'email di 80-120 parole. CELI 2 i: 4 risposte brevi, un'email di 40-50 parole, un messaggio di 80-90. PLIDA: due testi di 110-150 e 70-100 parole. CERT.IT: due testi di 50-80 parole.</span></li>
<li>{ic("voce")}<span><strong>Orale.</strong> CILS: presentazione e dialogo, circa 10 minuti. CELI 2 i: 5 compiti in 10-12 minuti, con domande di educazione civica. PLIDA: interazione (anche con un altro candidato) e monologo, circa 15 minuti. CERT.IT: intervista, simulazione di ruolo e monologo in 10 minuti.</span></li>
<li>{ic("web")}<span><strong>Su carta o al computer.</strong> A Roma Tre lo scritto del CERT.IT B1 si fa al computer; negli esempi degli altri enti le risposte si scrivono sul foglio delle risposte.</span></li>
</ul>
<h3>Esame «cittadinanza» o B1 normale?</h3>
<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:8px">{citt}</ul>
</section>
<section>
<h2 id="scegliere">{ic("ok")}Come scegliere</h2>
<p>Nessun ente scrive che il suo esame è più facile, e non lo diciamo noi. Per decidere guarda tre cose: <strong>la data</strong> (quale sessione arriva prima, con l'iscrizione ancora aperta),
<strong>la sede</strong> (quale ente ha una sede vicino a te) e <strong>il tipo di prove</strong>: fai la prova d'esempio di due enti con i tempi veri e scegli quella in cui vai meglio.
Il <a href="{escape(vade["url"])}" rel="noopener">Vademecum del Ministero dell'Interno</a> elenca gli enti certificatori riconosciuti: ci sono tutti e quattro, più l'Università per Stranieri «Dante Alighieri» di Reggio Calabria.</p>
<div class="altre">{"".join(f'<a href="../{SLUG_ENTE[s]}/">Esempio {escape(s)}</a>' for s in ENTE)}<a href="../../#date">Tutte le date</a><a href="../../#citta">Sedi per città</a></div>
</section>
<div class="due">
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../../", gratis="../")}
<section>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../../", salta="esempi/confronto/", dopo_b1=False)}
</section>"""
    pagina("esempi/confronto/index.html",
           titolo_pagina("CILS, CELI, PLIDA o CERT.IT? Differenze dell'esame B1"),
           descrizione_pagina("CILS, CELI, PLIDA e CERT.IT a confronto: durata dell'esame B1 per la cittadinanza, prove, orale, punteggio per superare, "
                              "recupero e costo, con le fonti."), corpo, jsonld)


# ---------------------------------------------------------------- simulazione con cronometro e prova scritta (11/11/2026)
# Motivo: GoatCounter 28/10-3/11 → 4/11-10/11 (somma dei due host): sezione /esempi/ da 35 a 88 visite, 37 delle quali da chatgpt.com.
# Suggerimenti Google (it/it, 11/11/2026): «esame b1 cittadinanza simulazione», «simulazione esame cils b1 cittadinanza», «cils b1 cittadinanza
# simulazione pdf», «plida b1 simulazione», «celi 2 simulazione»; «esame b1 cittadinanza prova scritta», «cils b1 cittadinanza produzione
# scritta (esempi)», «plida b1 prova scritta / scrivere / produzione scritta», «celi 2 prova scritta». Dati in dati/esempi.json
# («simulazione», «scrittura», «esercitazioni», «corso_online»), frasi controllate da raccolta/esempi.py.
JS_CRONO = """
(function(){
  var box=document.getElementById('crono');if(!box)return;
  var dati=JSON.parse(box.getAttribute('data-fasi')),T=JSON.parse(box.getAttribute('data-testi'));
  var bott=box.querySelectorAll('[data-ente]'),lista=box.querySelector('.crono-fasi'),
      tempo=box.querySelector('.crono-tempo'),fase=box.querySelector('.crono-fase'),nota=box.querySelector('.crono-nota'),
      stato=box.querySelector('.crono-stato'),bAvvia=box.querySelector('[data-azione=avvia]'),bAvanti=box.querySelector('[data-azione=avanti]'),
      bAzzera=box.querySelector('[data-azione=azzera]');
  var ente=bott[0].getAttribute('data-ente'),i=0,resto=0,fine=0,timer=null,finito=false;
  function fasi(){return dati[ente];}
  function fmt(s){s=Math.max(0,Math.ceil(s));var m=Math.floor(s/60),r=s%60;return (m<10?'0':'')+m+':'+(r<10?'0':'')+r;}
  function disegna(){
    var f=fasi();
    lista.innerHTML='';
    f.forEach(function(x,k){var li=document.createElement('li');if(k<i||finito)li.className='fatta';else if(k===i)li.className='ora';
      var a=document.createElement('span');a.textContent=x.n;var b=document.createElement('span');b.textContent=x.t;li.appendChild(a);li.appendChild(b);lista.appendChild(li);});
    if(finito){fase.textContent=T.finito;nota.textContent=T.correggi;tempo.textContent='00:00';}
    else{fase.textContent=T.fase.replace('{i}',i+1).replace('{n}',f.length)+': '+f[i].n;nota.textContent=f[i].x;tempo.textContent=fmt(resto);}
    bAvvia.textContent=timer?T.pausa:(resto<f[Math.min(i,f.length-1)].m*60&&!finito&&resto>0?T.riprendi:T.avvia);
    bAvvia.disabled=finito;bAvanti.disabled=finito;
  }
  function ferma(){if(timer){clearInterval(timer);timer=null;}}
  function tick(){resto=(fine-Date.now())/1000;if(resto<=0){resto=0;ferma();stato.textContent=T.scaduto;try{if(navigator.vibrate)navigator.vibrate(400);}catch(e){}}
    tempo.textContent=fmt(resto);if(!timer)disegna();}
  function azzera(){ferma();i=0;finito=false;resto=fasi()[0].m*60;stato.textContent='';disegna();}
  bAvvia.addEventListener('click',function(){
    if(timer){ferma();resto=(fine-Date.now())/1000;disegna();return;}
    if(resto<=0)return;fine=Date.now()+resto*1000;timer=setInterval(tick,250);stato.textContent='';disegna();});
  bAvanti.addEventListener('click',function(){var corre=!!timer;ferma();stato.textContent='';
    if(i>=fasi().length-1){finito=true;resto=0;disegna();return;}
    i++;resto=fasi()[i].m*60;if(corre){fine=Date.now()+resto*1000;timer=setInterval(tick,250);}disegna();});
  bAzzera.addEventListener('click',azzera);
  bott.forEach(function(b){b.addEventListener('click',function(){
    bott.forEach(function(x){x.setAttribute('aria-pressed','false');});b.setAttribute('aria-pressed','true');ente=b.getAttribute('data-ente');azzera();});});
  azzera();
})();
"""

JS_PAROLE = """
(function(){
  var box=document.getElementById('contaparole');if(!box)return;
  var C=JSON.parse(box.getAttribute('data-compiti')),T=JSON.parse(box.getAttribute('data-testi'));
  var sel=box.querySelector('select'),area=box.querySelector('textarea'),num=box.querySelector('.cp-numero'),esito=box.querySelector('.conta-esito');
  function conta(t){var p=t.trim().split(/\\s+/);return p.filter(function(w){return /[0-9A-Za-z\\u00C0-\\u024F]/.test(w);}).length;}
  function aggiorna(){
    var c=C[sel.value],n=conta(area.value);
    num.textContent=n;esito.className='conta-esito';
    if(!n){esito.textContent=T.vuoto.replace('{min}',c.min).replace('{max}',c.max);return;}
    if(n<c.min){esito.textContent=(c.min-n===1&&T.sotto1?T.sotto1:T.sotto.replace('{n}',c.min-n))+(c.annulla?' '+T.annulla:'');esito.classList.add('no');}
    else if(n>c.max){esito.textContent=(n-c.max===1&&T.sopra1?T.sopra1:T.sopra.replace('{n}',n-c.max));esito.classList.add('no');}
    else{esito.textContent=T.ok.replace('{min}',c.min).replace('{max}',c.max);esito.classList.add('si');}
  }
  sel.addEventListener('change',aggiorna);area.addEventListener('input',aggiorna);aggiorna();
})();
"""

ORDINE_ENTI = ["CILS", "CELI", "PLIDA", "CERT.IT"]


def il_data(iso):
    """«il 31 ottobre 2026», «l'11 novembre 2026»."""
    return il(iso) + data_breve(iso)


def etichetta_fase(f):
    """«30 min circa», «10-12 min», «2 ore»: il tempo della fase come lo scrive l'ente."""
    if f.get("tempo"):
        return f["tempo"]
    m = f["min"]
    base = f"{m // 60} ore" if m >= 120 and m % 60 == 0 else f"{m} min"
    return base + (" circa" if f.get("circa") else "")


def dati_crono():
    """Fasi del cronometro per il JS: {sigla: [{n: nome, m: minuti, t: etichetta, x: nota}]}."""
    return {s: [{"n": f["nome"], "m": f["min"], "t": etichetta_fase(f), "x": f["nota"]} for f in ES[s]["simulazione"]["fasi"]] for s in ORDINE_ENTI}


def crono_html(testi, etichetta_gruppo, noscript, fasi=None):
    """Cronometro della simulazione (stato iniziale scritto nell'HTML: il primo ente, la prima fase). fasi: versione tradotta (genera_en)."""
    fasi = fasi or dati_crono()
    primo = fasi[ORDINE_ENTI[0]]
    bott = "".join(f'<button type="button" data-ente="{escape(s)}" aria-pressed="{"true" if k == 0 else "false"}">{escape(s)}</button>'
                   for k, s in enumerate(ORDINE_ENTI))
    righe = "".join(f'<li class="{"ora" if k == 0 else ""}"><span>{escape(f["n"])}</span><span>{escape(f["t"])}</span></li>' for k, f in enumerate(primo))
    return f"""<div class="card crono" id="crono" data-fasi="{escape(json.dumps(fasi, ensure_ascii=False))}" data-testi="{escape(json.dumps(testi, ensure_ascii=False))}">
<div class="chips" role="group" aria-label="{escape(etichetta_gruppo)}">{bott}</div>
<p class="crono-fase">{escape(testi["fase"].replace("{i}", "1").replace("{n}", str(len(primo))))}: {escape(primo[0]["n"])}</p>
<div class="crono-tempo" role="timer">{primo[0]["m"]:02d}:00</div>
<p class="crono-nota">{escape(primo[0]["x"])}</p>
<div class="azioni"><button class="btn" type="button" data-azione="avvia">{ic("orologio")}{escape(testi["avvia"])}</button><button class="btn btn-2" type="button" data-azione="avanti">{escape(testi["avanti"])}</button><button class="btn btn-2" type="button" data-azione="azzera">{escape(testi["ricomincia"])}</button></div>
<p class="crono-stato small" aria-live="polite"></p>
<ol class="crono-fasi">{righe}</ol>
<noscript><p class="small">{escape(noscript)}</p></noscript>
</div>"""


TESTI_CRONO = {"avvia": "Avvia", "pausa": "Pausa", "riprendi": "Riprendi", "avanti": "Fase successiva", "ricomincia": "Ricomincia",
               "fase": "Fase {i} di {n}", "scaduto": "Tempo finito: passa alla fase successiva.",
               "finito": "Simulazione finita", "correggi": "Ora correggi ascolto e lettura con le chiavi ufficiali, scrittura e orale con i criteri di valutazione."}


def date_prossime_enti(prossime, rel):
    """Tabella breve: prossima data B1 e scadenza di ogni ente (dal calendario)."""
    righe = []
    for s in ORDINE_ENTI:
        p = prossima_di(prossime, [s])
        if p:
            if not p.get("scadenza"):
                sc = "la fissa il centro" if s == "PLIDA" else "chiedi alla sede"
            else:
                sc = data_breve(p["scadenza"]) + ("" if d(p["scadenza"]) >= OGGI else " (termine passato)")
            righe.append(f'<tr><td>{eb(s)}<a href="{rel}ente/{SLUG_ENTE[s]}/">{escape(NOME_RICERCA[s])}</a></td><td data-l="Prossimo esame">{escape(data_breve(p["data"]))}</td>'
                         f'<td data-l="Iscrizioni entro">{escape(sc)}</td></tr>')
        else:
            righe.append(f'<tr><td>{eb(s)}<a href="{rel}ente/{SLUG_ENTE[s]}/">{escape(NOME_RICERCA[s])}</a></td><td data-l="Prossimo esame">nessuna data nuova pubblicata</td><td data-l="Iscrizioni entro">-</td></tr>')
    return ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Prossimo esame</th><th scope="col">Iscrizioni entro</th></tr></thead>'
            f'<tbody>{"".join(righe)}</tbody></table></div><p class="small">Le scadenze sono quelle nazionali dell\'ente: le sedi possono chiudere prima. <a href="{rel}#date">Tutte le date</a>.</p>')


def pagina_simulazione(prossime):
    """/esempi/simulazione/: la prova d'esempio ufficiale con i tempi veri (cronometro), come correggersi, simulazioni ufficiali a pagamento."""
    v = il_data(max(ES[s]["simulazione"]["verificato_il"] for s in ORDINE_ENTI))
    durate = {s: ENTE[s]["fatti"]["durata"]["prove"]["totale"].split(" (")[0] for s in ORDINE_ENTI}
    es_c = ES["CILS"]["esercitazioni"]
    copec = ES["PLIDA"]["corso_online"]
    righe = []
    for s in ORDINE_ENTI:
        e = ES[s]
        n = e["simulazione"]["prove_complete"]
        fasi = " → ".join(f'{escape(f["nome"])} <span class="small">({escape(etichetta_fase(f))})</span>' for f in e["simulazione"]["fasi"])
        righe.append(f'<tr><td>{eb(s)}<strong>{escape(e["esame"])}</strong><br><a class="ris-guida" href="../{SLUG_ENTE[s]}/">Prova d\'esempio {escape(s)} {ic("freccia")}</a></td>'
                     f'<td data-l="Prove complete gratis">{n} ({escape(e["materiali"]["audio"])})</td>'
                     f'<td data-l="Le prove, in ordine">{fasi}</td>'
                     f'<td data-l="In tutto">{escape(durate[s])}{" più 10 min per copiare le risposte" if s == "PLIDA" else ""}</td></tr>')
    tab = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Prove complete gratis</th>'
           f'<th scope="col">Le prove, in ordine</th><th scope="col">In tutto</th></tr></thead><tbody>{"".join(righe)}</tbody></table></div>')
    fonti_fasi = " · ".join(f'{escape(s)}: {link_fonti(ES[s]["simulazione"]["fonti"])}' for s in ORDINE_ENTI)
    ordini = "".join(f'<li><span>{eb(s)} {escape(ES[s]["simulazione"]["ordine"])}</span></li>' for s in ORDINE_ENTI)
    T = {s: RISULTATI["enti"][s]["tabella"] for s in ORDINE_ENTI}
    correggi = [
        ("CILS", "Ascolto e lettura con le «Chiavi»: nelle prove a scelta multipla ogni risposta giusta vale 1 punto, nel vero/falso 0,5. Ogni abilità vale 12 punti. "
                 "Scrittura e orale con i criteri di valutazione: per la scrittura efficacia comunicativa (fino a 3), adeguatezza stilistica (1), grammatica (4), lessico (3), ortografia e punteggiatura (1). "
                 "Il numero minimo di punti per la sufficienza non è scritto nelle pagine ufficiali che abbiamo letto.",
         [{"nome": "criteri di valutazione B1 Cittadinanza (PDF)", "url": ES["CILS"]["fonti_prova"][1]["url"]}]),
        ("CELI", f"Le chiavi e la trascrizione sono dentro i due zip ufficiali. Per superare: {T['CELI']['superare'].replace('CELI 2 i: ', '')}.",
         [ES["CELI"]["fonti_prova"][1]]),
        ("PLIDA", f"Le soluzioni sono nello zip; il valore di ogni risposta è scritto all'inizio di ogni parte. Per superare: {T['PLIDA']['superare']}. "
                  "Per la scrittura c'è anche una prova commentata dagli esperti PLIDA, parametro per parametro.",
         [ES["PLIDA"]["fonti_prova"][0], {"nome": "prova di scrittura commentata (PDF)", "url": ES["PLIDA"]["scrittura"]["fonti"][2]["url"]}]),
        ("CERT.IT", f"Le chiavi sono nello zip della pagina ufficiale. Punti: ascolto 20, lettura 30, scrittura 20, orale 30. Per superare: {T['CERT.IT']['superare']}.",
         [ES["CERT.IT"]["fonti_prova"][0]]),
    ]
    correggi_html = "".join(f'<li><div><strong>{eb(s)} {escape(ES[s]["esame"])}</strong><p>{escape(x)}</p><div class="fonte">{ic("doc")}<span>Fonte: {link_fonti(f)}</span></div></div></li>'
                            for s, x, f in correggi)
    consigli = [
        ("Stampa tutto prima di cominciare", "Quaderno o fascicolo, foglio delle risposte e, per CILS e PLIDA, la traccia della scrittura. Tieni il telefono lontano: all'esame non si usa, e nemmeno dizionari o appunti (PLIDA, CELI)."),
        ("Usa la penna giusta", "CILS: solo penna nera. CELI: nera o blu. PLIDA: penna non cancellabile blu o nera, anche per gli appunti, niente matita né bianchetto."),
        ("Non fermare l'audio", "Nel CILS le pause per rispondere sono già nel file audio e ogni testo si ascolta due volte; anche nel CERT.IT ogni testo si ascolta due volte."),
        ("Fai l'orale ad alta voce, cronometrato", "Registrati con il telefono: presentati (circa 1 minuto nel CILS, circa 2 nel PLIDA) e poi rispondi alle domande della traccia ufficiale."),
    ]
    consigli_html = "".join(f'<li><div><strong>{escape(t)}</strong><p>{escape(x)}</p></div></li>' for t, x in consigli)
    fonti_consigli = link_fonti([{"nome": "CILS, come si svolgono gli esami", "url": "https://cils.unistrasi.it/1/94/28/Come_si_svolgono_gli_esami_CILS.htm"},
                                 ES["PLIDA"]["fonti_prova"][0], {"nome": "regolamento degli esami CELI", "url": ENTE["CELI"]["fatti"]["documenti"]["fonti"][0]["url"]},
                                 ES["CILS"]["fonti_prova"][0], ES["CERT.IT"]["fonti_prova"][0]])
    faq = [
        ("Esiste una simulazione online ufficiale dell'esame B1 per la cittadinanza?",
         f"Gratis no: gli enti pubblicano prove d'esempio da stampare, con audio e soluzioni. A pagamento, l'Università per Stranieri di Siena organizza le «{es_c['nome']}»: "
         f"{es_c['costo_eur']} €, con 3 esempi del CILS B1 Cittadinanza (livello B1 C) e la correzione di un tutor; non valgono per il certificato. "
         "Per il PLIDA B1 la Società Dante Alighieri propone COPEC, un corso online in autoapprendimento."),
        ("Quanto dura una simulazione completa?",
         f"Quanto l'esame vero: CILS B1 Cittadinanza {durate['CILS']}, CELI 2 i {durate['CELI']}, PLIDA B1 {durate['PLIDA']}, CERT.IT B1 {durate['CERT.IT']}. "
         "Se non hai tutto quel tempo, fai lo scritto in un giorno e l'orale in un altro, ma ogni prova con i suoi minuti."),
        ("Dove trovo la simulazione dell'esame B1 in PDF?",
         "Sono le prove d'esempio ufficiali: CILS alla pagina «Prove Liv. B1 c», CELI alla pagina «Esami CELI immigrati», PLIDA nella sezione «Scarica i materiali» di «Preparati all'esame», "
         "CERT.IT in fondo alla pagina «Livello B1». Nelle nostre pagine «Prove d'esempio» trovi i link ente per ente."),
        ("Come capisco se sono pronto per l'esame?",
         "Correggi la simulazione con le chiavi e i criteri ufficiali e guarda le soglie: PLIDA almeno 18 su 30 in ogni abilità; CERT.IT il 60% nello scritto e il 60% nell'orale; "
         "CELI 2 i almeno 72 su 120 nello scritto, 11 nell'orale e 92 su 160 in tutto; CILS la sufficienza in ogni abilità (12 punti al massimo ciascuna, soglia in punti non pubblicata)."),
        ("Posso fare la simulazione al computer?",
         "I file ufficiali sono PDF da stampare e audio MP3. A Roma Tre lo scritto del CERT.IT B1 si fa al computer; per gli altri esami le risposte si scrivono sul foglio delle risposte. "
         "Il cronometro di questa pagina funziona sul telefono e sul computer."),
    ]
    jsonld, faq_html = faq_html_e_jsonld(faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Prove d'esempio", "../"), ("Simulazione", None))}
<span class="occhiello">{ic("orologio")}Fonti ufficiali · controllato {v}</span>
<h1>Simulazione dell'esame B1 per la cittadinanza, con i tempi veri</h1>
<p class="lead">Secondo i documenti ufficiali dei 4 enti, controllati {v}, l'esame dura {escape(durate["CILS"])} (CILS B1 Cittadinanza), {escape(durate["CELI"])} (CELI 2 i), {escape(durate["PLIDA"])} (PLIDA B1) e {escape(durate["CERT.IT"])} (CERT.IT B1).
Per una simulazione ti servono la prova d'esempio ufficiale del tuo ente e questi tempi: scegli l'esame e avvia il cronometro, prova dopo prova.</p>
<div class="azioni"><a class="btn" href="#cronometro">{ic("orologio")}Vai al cronometro</a><a class="btn btn-2" href="../">{ic("libro")}Prove d'esempio ufficiali</a></div>
</section>
<section>
<h2 id="cronometro">{ic("orologio")}Il cronometro della simulazione</h2>
<p>Prima scarica e stampa la prova d'esempio del tuo ente. Poi scegli l'esame: le prove sono nell'ordine e con i minuti scritti dall'ente. Il cronometro non salva niente e non manda dati.</p>
{crono_html(TESTI_CRONO, "Scegli l'esame", "Il cronometro funziona con JavaScript attivo: senza, usa i tempi della tabella qui sotto.")}
</section>
<section>
<h2 id="cosa-serve">{ic("lista")}Cosa ti serve, ente per ente</h2>
{tab}
<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:8px">{ordini}</ul>
<div class="fonte">{ic("doc")}<span>Fonti: {fonti_fasi} · controllato {v}</span></div>
</section>
<div class="due">
<section>
<h2 id="correggere">{ic("ok")}Come correggere la simulazione</h2>
<ol class="passi">{correggi_html}</ol>
</section>
<aside>{modulo()}</aside>
</div>
<section>
<h2 id="consigli">{ic("matita")}Fai la simulazione come all'esame</h2>
<ol class="passi">{consigli_html}</ol>
<div class="fonte">{ic("doc")}<span>Fonti: {fonti_consigli}</span></div>
</section>
<section>
<h2 id="ufficiali">{ic("scudo")}Simulazioni ufficiali con correzione (a pagamento)</h2>
<div class="fatti">
<div class="fatto"><div class="f-et">{eb("CILS")}<span>{escape(es_c["nome"])}</span></div><p><strong>{es_c["costo_eur"]} €</strong>. {escape(es_c["cosa"])} {escape(es_c["nota"])}</p>
<p class="small">{escape(es_c["ultime"])} Le date del prossimo turno non erano ancora pubblicate {il_data(es_c["verificato_il"])}.</p>
<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(es_c["url"])}" rel="noopener">Università per Stranieri di Siena, esercitazioni online CILS</a> · letta {il_data(es_c["verificato_il"])}</span></div></div>
<div class="fatto"><div class="f-et">{eb("PLIDA")}<span>{escape(copec["nome"])}</span></div><p>{escape(copec["testo"])} Il prezzo non è scritto su quella pagina.</p>
<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(copec["url"])}" rel="noopener">PLIDA, Preparati all'esame</a> · letta {il_data(es_c["verificato_il"])}</span></div></div>
</div>
<p>Per CELI e CERT.IT chiedi al centro d'esame se organizza simulazioni o corsi di preparazione.</p>
</section>
{riquadro_preparati("../../", gratis="../")}
<section>
<h2 id="date">{ic("cal")}Le prossime date</h2>
{date_prossime_enti(prossime, "../../")}
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2>{ic("libro")}Prepara le singole prove</h2>
<div class="altre"><a href="../prova-scritta/">La prova scritta: tracce, parole, criteri</a><a href="../confronto/">I 4 esami a confronto</a>{"".join(f'<a href="../{SLUG_ENTE[s]}/">Esempio {escape(s)}</a>' for s in ORDINE_ENTI)}</div>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../../", salta="esempi/", dopo_b1=False)}
</section>
{riquadro_libro("../../")}
<script>{JS_CRONO}</script>"""
    pagina("esempi/simulazione/index.html",
           titolo_pagina("Simulazione esame B1 cittadinanza: prove ufficiali e cronometro"),
           descrizione_pagina("Simulazione dell'esame B1 cittadinanza con le prove ufficiali CILS, CELI, PLIDA e CERT.IT: cronometro con i tempi veri e "
                              "come correggerti."), corpo, jsonld)


TESTI_PAROLE = {"vuoto": "Scrivi o incolla il tuo testo: qui servono da {min} a {max} parole.",
                "sotto": "Mancano {n} parole per arrivare al minimo.", "sotto1": "Manca 1 parola per arrivare al minimo.", "annulla": "Nel PLIDA, sotto il minimo la prova viene annullata.",
                "sopra": "Hai {n} parole oltre il massimo: accorcia il testo.", "sopra1": "Hai 1 parola oltre il massimo: accorcia il testo.", "ok": "Sei dentro i limiti: da {min} a {max} parole."}


def compiti_scrittura():
    """Compiti di scrittura per il contaparole: {id: {nome, min, max, annulla}}."""
    out = {}
    for s in ORDINE_ENTI:
        for c in ES[s]["scrittura"]["compiti"]:
            out[c["id"]] = {"nome": f'{s}: {c["nome"]}', "min": c["min"], "max": c["max"], "annulla": s == "PLIDA"}
    return out


def contaparole_html(testi, etichette):
    """Contaparole (il conteggio separa le parole con gli spazi: «l'albergo» conta 1: conteggio prudente)."""
    compiti = compiti_scrittura()
    opzioni = "".join(f'<option value="{escape(k)}">{escape(c["nome"])} ({c["min"]}-{c["max"]} {etichette["parole"]})</option>' for k, c in compiti.items())
    primo = next(iter(compiti.values()))
    return f"""<div class="card contaparole form" id="contaparole" data-compiti="{escape(json.dumps(compiti, ensure_ascii=False))}" data-testi="{escape(json.dumps(testi, ensure_ascii=False))}">
<label>{escape(etichette["compito"])}<select>{opzioni}</select></label>
<label>{escape(etichette["testo"])}<textarea rows="9" spellcheck="false" autocomplete="off"></textarea></label>
<p class="cp-riga"><span class="cp-numero" aria-live="polite">0</span> <span>{escape(etichette["parole"])}</span></p>
<p class="conta-esito" aria-live="polite">{escape(testi["vuoto"].replace("{min}", str(primo["min"])).replace("{max}", str(primo["max"])))}</p>
<p class="small">{escape(etichette["nota"])}</p>
</div>"""


def pagina_prova_scritta(prossime):
    """/esempi/prova-scritta/: la produzione scritta dei 4 esami (compiti, parole, tempo, punti, criteri, tracce degli esempi ufficiali) e il contaparole."""
    v = il_data(max(ES[s]["scrittura"]["verificato_il"] for s in ORDINE_ENTI))
    righe = []
    for s in ORDINE_ENTI:
        w = ES[s]["scrittura"]
        cosa = "<br>".join(f'{escape(c["nome"])}: <strong>{c["min"]}-{c["max"]} parole</strong>' for c in w["compiti"])
        righe.append(f'<tr><td>{eb(s)}<strong>{escape(ES[s]["esame"])}</strong></td><td data-l="Cosa scrivi">{cosa}</td>'
                     f'<td data-l="Tempo">{escape(w["tempo"])}</td><td data-l="Punti">{escape(w["punti"])}</td></tr>')
    tab = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Esame</th><th scope="col">Cosa scrivi</th>'
           f'<th scope="col">Tempo</th><th scope="col">Punti</th></tr></thead><tbody>{"".join(righe)}</tbody></table></div>')
    schede = []
    for s in ORDINE_ENTI:
        w = ES[s]["scrittura"]
        compiti = "".join(f'<li><span><strong>{escape(c["nome"])} ({c["min"]}-{c["max"]} parole).</strong> {escape(c["cosa"])}</span></li>' for c in w["compiti"])
        criteri = ("<h3>Come si valuta</h3><ul class=\"uff\">" + "".join(f'<li>{ic("ok")}<span>{escape(n)}: <b>{escape(p)}</b></span></li>' for n, p in w["criteri"]) + "</ul>"
                   if w["criteri"] else "<h3>Come si valuta</h3>")
        criteri += f'<p class="small">{escape(w["nota_criteri"])}</p>' if w.get("nota_criteri") else ""
        tracce = ("<h3>Le tracce dell'esempio ufficiale</h3>" + "".join(f'<p class="citaz">{escape(t)}</p>' for t in w["tracce"])) if w["tracce"] else ""
        annullata = (f'<div class="avviso">{ic("attenzione")}<div><strong>Quando la prova scritta PLIDA viene annullata.</strong> Secondo il Quaderno delle specifiche, se: '
                     + " ".join(escape(x) for x in w["annullata"]) + "</div></div>") if w.get("annullata") else ""
        regole = "".join(f'<li>{ic("info")}<span>{escape(x)}</span></li>' for x in w["regole"])
        schede.append(f"""<section class="card es-card es-{s.replace(".", "")}" id="{SLUG_ENTE[s]}">
<h2>{eb(s)} {escape(ES[s]["esame"])}: la prova scritta</h2>
<p>{escape(w["tempo"][0].upper() + w["tempo"][1:])} · {escape(w["punti"])}</p>
<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:8px">{compiti}</ul>
{tracce}
{criteri}
{annullata}
<ul class="uff">{regole}</ul>
<div class="fonte">{ic("doc")}<span>{"Fonte" if len(w["fonti"]) == 1 else "Fonti"}: {link_fonti(w["fonti"])} · controllato {il_data(w["verificato_il"])}</span></div>
<p><a href="../{SLUG_ENTE[s]}/">{ic("libro")} Prova d'esempio {escape(s)}: tutti i file ufficiali</a></p>
</section>""")
    faq = [
        ("Quante parole bisogna scrivere nella prova scritta del B1 per la cittadinanza?",
         "Dipende dall'ente. CILS B1 Cittadinanza: un'email di 80-120 parole. CELI 2 i: 4 risposte brevi di 8-15 parole, un'email formale di 40-50 parole e un messaggio informale di 80-90. "
         "PLIDA B1: due testi, di 110-150 e di 70-100 parole. CERT.IT B1: due testi di 50-80 parole."),
        ("Cosa succede se scrivo meno parole del minimo?",
         "Nel PLIDA la prova scritta viene annullata se una delle due parti ha meno parole del minimo: lo scrive il Quaderno delle specifiche, e nel conteggio entrano anche le parole di una sola lettera. "
         "Per CILS, CELI e CERT.IT nei documenti che abbiamo letto non c'è una regola scritta su cosa succede: resta comunque dentro i limiti indicati nella traccia."),
        ("Come viene valutata la scrittura del CILS B1 Cittadinanza?",
         "Con 12 punti al massimo: efficacia comunicativa fino a 3, adeguatezza stilistica fino a 1, correttezza morfosintattica fino a 4, adeguatezza e ricchezza lessicale fino a 3, "
         "ortografia e punteggiatura fino a 1 (criteri di valutazione ufficiali)."),
        ("Che tipo di testo devo scrivere?",
         "Testi della vita di tutti i giorni. Nel CILS un'email per chiedere informazioni o risolvere un problema (nell'esempio: al proprietario di casa o al dirigente scolastico); "
         "nel PLIDA una recensione o un post guidati da una scaletta; nel CERT.IT un messaggio nel gruppo WhatsApp del condominio o una lettera di reclamo; nel CELI 2 i risposte a un blog, un'email formale e un messaggio informale."),
        ("Posso usare il dizionario nella prova scritta?",
         "No nel PLIDA: non si può usare nessun materiale di aiuto (appunti, dizionari, libri). Al CELI telefono, dizionario e libri si consegnano all'ingresso. Per CILS e CERT.IT chiedi alla sede le regole del giorno d'esame."),
    ]
    jsonld, faq_html = faq_html_e_jsonld(faq)
    etichette = {"compito": "Quale prova stai scrivendo?", "testo": "Il tuo testo", "parole": "parole",
                 "nota": "Le parole si contano separandole con gli spazi: «l'albergo» conta come 1 parola. È un conteggio prudente: l'ente non spiega come conta le parole con l'apostrofo, i numeri e le date. Il testo resta sul tuo telefono o computer: non lo salviamo e non lo mandiamo da nessuna parte."}
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../../"), ("Prove d'esempio", "../"), ("Prova scritta", None))}
<span class="occhiello">{ic("matita")}Fonti ufficiali · controllato {v}</span>
<h1>La prova scritta dell'esame B1 per la cittadinanza: cosa scrivere, quante parole, come si valuta</h1>
<p class="lead">Secondo i documenti ufficiali dei 4 enti, controllati {v}, nella prova scritta del B1 per la cittadinanza scrivi testi brevi della vita di tutti i giorni:
un'email di 80-120 parole nel CILS B1 Cittadinanza, tre testi brevi nel CELI 2 i, due testi di 110-150 e 70-100 parole nel PLIDA B1, due testi di 50-80 parole nel CERT.IT B1.</p>
<div class="azioni"><a class="btn" href="#contaparole-sez">{ic("matita")}Conta le parole del tuo testo</a><a class="btn btn-2" href="../simulazione/">{ic("orologio")}Simulazione con il cronometro</a></div>
</section>
<section>
<h2 id="in-breve">{ic("lista")}La prova scritta dei 4 esami, in breve</h2>
{tab}
</section>
<section>
<h2 id="contaparole-sez">{ic("matita")}Contaparole: sei dentro i limiti?</h2>
<p>Scegli la prova, scrivi o incolla il tuo testo: vedi subito quante parole hai e quante ne mancano.</p>
{contaparole_html(TESTI_PAROLE, etichette)}
</section>
{"".join(schede)}
<div class="due">
<section>
<h2 id="esercitarti">{ic("ok")}Come esercitarti</h2>
<ol class="passi">
<li><div><strong>Scrivi con il tempo dell'esame</strong><p>40 minuti per l'email del CILS, 60 per le due parti del PLIDA. Nel CELI e nel CERT.IT il tempo è insieme ad altre prove: dividilo prima di cominciare.</p></div></li>
<li><div><strong>Segui tutti i punti della traccia</strong><p>Le tracce dicono cosa scrivere (per esempio: spiega perché, chiedi se, racconta con chi). Nei criteri PLIDA il primo parametro è proprio «contenuto e svolgimento del compito».</p></div></li>
<li><div><strong>Conta le parole e rileggi</strong><p>Usa il contaparole qui sopra, poi rileggi con i criteri del tuo ente: grammatica, lessico, ortografia e punteggiatura.</p></div></li>
<li><div><strong>Fatti correggere</strong><p>Il sillabo CILS dice che al livello B1 la produzione scritta è «comunicativamente efficace, anche se contiene errori»: un insegnante ti aiuta a capire quali errori contano davvero.</p></div></li>
</ol>
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../../", gratis="../", scritto=True)}
<section>
<h2 id="date">{ic("cal")}Le prossime date</h2>
{date_prossime_enti(prossime, "../../")}
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2>{ic("libro")}Prepara le altre prove</h2>
<div class="altre"><a href="../simulazione/">Simulazione con il cronometro</a><a href="../confronto/">I 4 esami a confronto</a><a href="../../esenzioni-e-domande/">L'orale</a>{"".join(f'<a href="../{SLUG_ENTE[s]}/">Esempio {escape(s)}</a>' for s in ORDINE_ENTI)}</div>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../../", salta="esempi/", dopo_b1=False)}
</section>
<script>{JS_PAROLE}</script>"""
    pagina("esempi/prova-scritta/index.html",
           titolo_pagina("Prova scritta esame B1 cittadinanza: tracce, parole e criteri"),
           descrizione_pagina("Prova scritta dell'esame B1 cittadinanza: cosa scrivere nel CILS, CELI, PLIDA e CERT.IT, quante parole, tempo, criteri "
                              "e contaparole."), corpo, jsonld)


# ---------------------------------------------------------------- pagine ente: come ti iscrivi e domande frequenti (11/11/2026)
# GoatCounter: /ente/cils/ da 9 a 29 visite in una settimana (25 da Google). Suggerimenti Google (it/it, 11/11/2026): «iscrizione cils b1
# cittadinanza (milano)», «cils b1 cittadinanza dove farlo», «cils b1 cittadinanza costo / durata / sedi / quando / certificato».
def passi_iscrizione(e, date_ente, rel):
    """I passi dall'iscrizione al risultato, ognuno con la sua fonte: passi propri dell'ente (enti.json → iscrizione_passi) + dati comuni."""
    s = e["sigla"]
    fatti = e["fatti"]
    ip = e.get("iscrizione_passi", {})
    pagine_uff = [{"nome": f"calendario ufficiale {s}", "url": e["pagina_date"]}, {"nome": f"elenco ufficiale delle sedi {s}", "url": e["pagina_sedi"]}]
    passi = []
    propri = ip.get("passi", [])
    if not any(p["t"].startswith("Scegli l'esame") for p in propri):
        fonte_scelta = pagine_uff[:1] + ([{"nome": ES[s]["pagina"]["nome"].split(", ")[0], "url": ES[s]["pagina"]["url"]}] if s == "CELI" else [])
        passi.append(("Scegli l'esame giusto", escape(e["cittadinanza"]), fonte_scelta))
    if propri:
        passi += [(p["t"], escape(p["x"]), p["fonti"]) for p in propri]
    else:
        passi.append(("Trova il centro e iscriviti", escape(f'{e["iscrizione"]} {fatti["costo"]["testo"]}'), fatti["costo"]["fonti"]))
    p = next((x for x in date_ente if x.get("scadenza") and d(x["scadenza"]) >= OGGI), None)
    if p:
        passi.append(("Iscriviti prima della scadenza",
                      f'Prossima scadenza: <strong>{escape(data_breve(p["scadenza"]))}</strong> per l\'esame {del_(p["data"])}{escape(data_breve(p["data"]))}: '
                      f'{escape(", ".join(p["esami"]))}. {escape(p.get("nota_scadenza") or "Le sedi possono chiudere prima.")}',
                      [{"nome": f"calendario ufficiale {s}", "url": p["fonte"]}]))
    elif date_ente:
        passi.append(("Chiedi la scadenza al centro", "Il calendario ufficiale non indica una scadenza nazionale delle iscrizioni: chiedila al centro quando lo contatti.",
                      [{"nome": f"calendario ufficiale {s}", "url": date_ente[0]["fonte"]}]))
    # 27/12/2026 (revisione della fase 1): «cosa portare» e «risultati» stanno già nelle schede «in breve» della pagina; qui un passo solo
    # se dice qualcosa di diverso (il giorno dell'esame scritto in modo diverso dalla scheda dei documenti)
    giorno = ip.get("giorno")
    if giorno and giorno["x"].strip() != fatti.get("documenti", {}).get("testo", "").strip():
        passi.append((giorno["t"], escape(giorno["x"]), giorno["fonti"]))
    return "".join(f'<li><div><strong>{escape(tt)}</strong><p>{x}</p><div class="fonte">{ic("doc")}<span>{"Fonte" if len(f) == 1 else "Fonti"}: {link_fonti(f)}</span></div></div></li>'
                   for tt, x, f in passi)


def faq_ente(e, date_ente, sue, regioni):
    """Domande frequenti della pagina ente: risposte prese dagli stessi dati della pagina (date, costo, durata, iscrizione, risultati, recupero, sedi)."""
    s = e["sigla"]
    nome = NOME_RICERCA[s].split(" (")[0]
    fatti = e["fatti"]
    p = prossima_di(date_ente)
    if p:
        r_data = f'{il(p["data"])}{data_breve(p["data"])}: {", ".join(p["esami"])}.'
        r_data = r_data[0].upper() + r_data[1:]
        pc = next((x for x in date_ente if x["tipo"] == "cittadinanza"), None)  # es. CELI: prima il CELI 2, poi il CELI 2 i cittadinanza
        if pc and pc is not p:
            r_data += f' Il prossimo {pc["esami"][0]} è {il(pc["data"])}{data_breve(pc["data"])}.'
            p = pc
        if p.get("scadenza") and d(p["scadenza"]) >= OGGI:
            r_data += f' Iscrizioni entro {il(p["scadenza"])}{data_breve(p["scadenza"])}. {p.get("nota_scadenza") or "Le sedi possono chiudere prima."}'
        elif not p.get("scadenza"):
            r_data += " Il calendario ufficiale non indica una scadenza nazionale delle iscrizioni: chiedila al centro."
        else:
            r_data += " Il termine nazionale delle iscrizioni è passato: chiedi alla sede se accetta ancora iscrizioni, oppure guarda le date successive."
    else:
        r_data = senza_date(s)
    # 27/12/2026: i tempi dei risultati stanno nella scheda «Risultati» della pagina (non più nelle domande frequenti)
    faq = [
        # 27/12/2026 (revisione della fase 1): costo, durata e tempi dei risultati sono già nelle schede «in breve»: qui non si ripetono
        (f"Quando è il prossimo esame {nome}?", r_data),
        (f"Come ci si iscrive al {s} B1?", e["iscrizione"] + (" " + e["iscrizione_passi"]["passi"][0]["x"] if s == "PLIDA" else "")),
        ("Se non supero una parte, devo rifare tutto l'esame?", RISULTATI["enti"][s]["voci"]["non_superato"]["testo"]),
        (f"Quante sedi {s} ci sono in Italia?",
         f"{len(sue)} sedi in {len(regioni)} regioni, secondo l'elenco ufficiale dell'ente (controllato {il_data(max(x['verificato_il'] for x in sue))}). Più in basso le trovi regione per regione."),
    ]
    return faq


def pagina_esonero():
    """/esonero-test-italiano/: chi è esonerato dal certificato B1 per la cittadinanza e dal test A2 per il permesso UE di lungo periodo.
    Solo regole lette nelle fonti ufficiali di dati/esoneri.json (frasi controllate da raccolta/esempi.py). Decide la Prefettura/Questura."""
    F = esoneri["fonti"]
    v = data_breve(esoneri["verificato_il"])

    def a(chiave, testo=None):
        return f'<a href="{escape(F[chiave]["url"])}" rel="noopener">{escape(testo or F[chiave]["nome"])}</a>'

    def fonte(*chiavi):
        return f'<div class="fonte">{ic("doc")}<span>{"Fonte" if len(chiavi) == 1 else "Fonti"}: {" · ".join(a(k) for k in chiavi)} · {"letta" if len(chiavi) == 1 else "lette"} il {v}</span></div>'

    def scheda(icona, titolo, testo, *chiavi):
        return (f'<div class="fatto"><div class="f-et">{ic(icona)}<span>{titolo}</span></div><p>{testo}</p>{fonte(*chiavi)}</div>')

    citt = '<div class="fatti">' + scheda(
        "ok", "Chi ha firmato l'accordo di integrazione",
        "È escluso dall'obbligo chi ha sottoscritto l'accordo di integrazione (art. 4-bis del Testo unico sull'immigrazione). Il Vademecum del Ministero precisa: "
        "sono le persone entrate in Italia con il ricongiungimento o la coesione familiare, che lo dimostrano con l'attestazione della Prefettura (Sportello unico) "
        "e scrivono nella domanda gli estremi dell'accordo.", "legge91", "vademecum") + scheda(
        "ok", "Chi ha il permesso UE per soggiornanti di lungo periodo",
        "È escluso chi ha il permesso di soggiorno UE per soggiornanti di lungo periodo (la «carta di soggiorno»). Secondo il Vademecum vale anche il vecchio permesso «CE» "
        "per soggiornanti di lungo periodo, se rilasciato dal 9 dicembre 2010, quando è entrato in vigore il test di italiano.", "legge91", "vademecum") + scheda(
        "info", "Chi ha gravi limitazioni nell'imparare la lingua",
        "Con la sentenza n. 25 del 2025 la Corte costituzionale ha esonerato chi ha gravi limitazioni alla capacità di imparare la lingua per l'età, per malattie o per disabilità. "
        "Serve un certificato di una <strong>struttura sanitaria pubblica</strong>: secondo il Ministero non basta il certificato del medico di base. "
        "Chi vive in Italia e ha un certificato medico straniero deve aggiungere quello di una struttura sanitaria pubblica italiana; chi vive all'estero presenta il certificato "
        "straniero tradotto e legalizzato.", "corte25", "circ14605", "vademecum") + scheda(
        "doc", "Al posto del certificato: un titolo di studio in italiano",
        "Chi non è esonerato può presentare, al posto del certificato B1, un titolo di studio di un istituto pubblico o paritario riconosciuto, dalla scuola secondaria di primo grado "
        "(la scuola media) in su, preso <strong>in lingua italiana</strong>. Se il titolo viene da un ente pubblico basta l'autocertificazione con gli estremi; se viene da un istituto "
        "paritario o privato serve una copia autenticata.", "legge91", "vademecum") + "</div>"

    devono = f"""<ul class="cifre" style="flex-direction:column;align-items:flex-start;gap:8px">
<li>{ic("attenzione")}<span>i <strong>cittadini dell'Unione europea</strong>;</span></li>
<li>{ic("attenzione")}<span>chi ha la <strong>carta di soggiorno per familiare</strong> o coniuge di cittadino italiano o dell'Unione: non è il permesso UE per soggiornanti di lungo periodo;</span></li>
<li>{ic("attenzione")}<span>i cittadini britannici e i loro familiari con la carta di soggiorno dell'Accordo di recesso («Brexit»).</span></li>
</ul>"""

    a2_non = '<div class="fatti">' + scheda(
        "ok", "Figli sotto i 14 anni",
        "Il decreto non si applica ai figli minori di 14 anni, anche nati fuori dal matrimonio, del richiedente e del coniuge.", "dm2021") + scheda(
        "info", "Gravi limitazioni certificate",
        "Non fa il test chi ha gravi limitazioni nell'imparare la lingua per età, malattie o handicap, con certificato di una struttura sanitaria pubblica, "
        "da allegare alla domanda di permesso.", "dm2021") + scheda(
        "doc", "Chi ha già un certificato almeno A2",
        "Un certificato di livello A2 o superiore di un ente riconosciuto: l'allegato A del decreto elenca Università Roma Tre (CERT.IT), Università per Stranieri di Perugia (CELI), "
        "Università per Stranieri di Siena (CILS), Società Dante Alighieri (PLIDA) e Università per Stranieri «Dante Alighieri» di Reggio Calabria. "
        "Quindi anche il certificato B1 fatto per la cittadinanza.", "dm2021") + scheda(
        "doc", "Corso al CPIA o accordo di integrazione con livello A2",
        "Chi ha fatto un corso di italiano in un CPIA (Centro provinciale per l'istruzione degli adulti) e ha un titolo finale almeno A2; "
        "chi ha avuto riconosciuto il livello A2 nei crediti dell'accordo di integrazione.", "dm2021") + scheda(
        "doc", "Diploma o università in Italia",
        "Chi ha il diploma di scuola secondaria di primo o secondo grado (scuola media o superiore) di una scuola italiana o di un CPIA, "
        "chi è iscritto a un'università italiana, o fa in Italia un dottorato o un master universitario.", "dm2021") + scheda(
        "doc", "Alcuni lavoratori",
        "Chi è entrato in Italia ed è dirigente o lavoratore altamente qualificato, professore universitario o ricercatore, traduttore o interprete, "
        "giornalista accreditato (art. 27, comma 1, lettere a, c, d e q del Testo unico).", "dm2021", "minint_test") + scheda(
        "scudo", "Protezione internazionale e ricerca",
        "Secondo l'art. 9 del Testo unico il test non si applica a chi ha la protezione internazionale e non è richiesto per il permesso rilasciato per attività di ricerca "
        "presso università ed enti vigilati dal Ministero dell'Università.", "tu9") + "</div>"

    righe = [
        ("Accordo di integrazione firmato", "Esonerato", "Fa il test, salvo livello A2 riconosciuto nei crediti dell'accordo"),
        ("Permesso UE per soggiornanti di lungo periodo", "Esonerato", "Non serve: è il permesso che già hai"),
        ("Gravi limitazioni certificate da una struttura sanitaria pubblica", "Esonerato", "Esonerato"),
        ("Certificato di italiano A2 di un ente riconosciuto", "Non basta: serve almeno B1", "Non fa il test"),
        ("Certificato B1 di un ente riconosciuto", "Vale", "Non fa il test"),
        ("Diploma di scuola media o superiore italiana", "Vale al posto del certificato (titolo in italiano)", "Non fa il test"),
        ("Figlio sotto i 14 anni", "Non trattato nelle fonti lette", "Non fa il test"),
        ("Cittadino dell'Unione europea o familiare con carta di soggiorno per familiare", "Deve avere il B1", "Non trattato nelle fonti lette"),
    ]
    tab = ('<div class="tab-wrap ris-tab"><table class="conf"><thead><tr><th scope="col">Il tuo caso</th><th scope="col">Cittadinanza (certificato B1)</th>'
           '<th scope="col">Carta di soggiorno (test A2)</th></tr></thead><tbody>'
           + "".join(f'<tr><td><strong>{escape(c)}</strong></td><td data-l="Cittadinanza (B1)">{escape(b1)}</td><td data-l="Carta di soggiorno (A2)">{escape(a2)}</td></tr>'
                     for c, b1, a2 in righe) + "</tbody></table></div>")

    faq = [
        ("Chi è esonerato dall'esame B1 per la cittadinanza?",
         "Secondo l'art. 9.1 della legge 91/1992 e il Vademecum del Ministero dell'Interno: chi ha firmato l'accordo di integrazione, chi ha il permesso di soggiorno UE per soggiornanti "
         "di lungo periodo (anche il vecchio permesso CE rilasciato dal 9 dicembre 2010) e, dal 2025, chi ha gravi limitazioni nell'imparare la lingua certificate da una struttura sanitaria pubblica. "
         "Al posto del certificato vale un titolo di studio in italiano di una scuola pubblica o paritaria, dalla scuola media in su. Decide la Prefettura."),
        ("Ho la carta di soggiorno: devo fare l'esame B1 per la cittadinanza?",
         "Se la tua carta è il permesso di soggiorno UE per soggiornanti di lungo periodo, la legge ti esclude dall'obbligo del certificato. Non vale per la carta di soggiorno per familiare "
         "di cittadino italiano o dell'Unione: in quel caso il Ministero chiede il B1."),
        ("Con un certificato medico posso non fare l'esame B1?",
         "Sì, se il certificato è di una struttura sanitaria pubblica e attesta gravi limitazioni nell'imparare la lingua per età, malattie o disabilità (sentenza n. 25/2025 della Corte costituzionale). "
         "Il Ministero dell'Interno (circolare n. 14605 del 13 marzo 2025) scrive che non basta il certificato del medico di base."),
        ("Ho un diploma italiano: devo fare l'esame B1?",
         "No, se è un titolo di una scuola pubblica o paritaria, dalla scuola media in su, preso in lingua italiana: vale al posto del certificato. Per un titolo di un ente pubblico basta "
         "l'autocertificazione; per un istituto paritario o privato serve la copia autenticata."),
        ("Chi non deve fare il test di italiano A2 per la carta di soggiorno?",
         "Secondo il decreto del Ministro dell'Interno del 7 dicembre 2021: i figli sotto i 14 anni, chi ha gravi limitazioni certificate da una struttura sanitaria pubblica, chi ha un certificato "
         "almeno A2 di un ente riconosciuto, chi ha un titolo A2 di un corso al CPIA o il livello A2 nei crediti dell'accordo di integrazione, chi ha un diploma di scuola media o superiore italiana "
         "o studia in un'università italiana, e alcuni lavoratori entrati con l'art. 27 del Testo unico. Il Testo unico esclude anche chi ha la protezione internazionale."),
        ("Il certificato B1 vale anche per la carta di soggiorno?",
         "Sì: il decreto del 7 dicembre 2021 esonera dal test chi ha un certificato di livello almeno A2 di uno degli enti dell'allegato A (Roma Tre, Stranieri di Perugia, Stranieri di Siena, "
         "Società Dante Alighieri, Stranieri «Dante Alighieri» di Reggio Calabria). Il certificato si allega in copia autentica."),
        ("Se non supero il test A2, quando posso rifarlo?",
         "Il Ministero dell'Interno scrive che puoi chiedere di ripetere il test con la stessa procedura online, ma solo dopo 90 giorni dalla data dell'esame precedente."),
    ]
    jsonld, faq_html = faq_html_e_jsonld(faq)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Chi è esonerato", None))}
<span class="occhiello">{ic("scudo")}Legge, decreti e Ministero · letti il {v}</span>
<h1>Chi è esonerato dal test di italiano: cittadinanza (B1) e carta di soggiorno (A2)</h1>
<p class="lead">Secondo l'art. 9.1 della legge 91/1992 (testo in vigore letto su Normattiva il {v}) e il Vademecum del Ministero dell'Interno (circolare n. 20475 del 23 aprile 2025),
per la cittadinanza non deve presentare il certificato B1 chi ha firmato l'accordo di integrazione, chi ha il permesso UE per soggiornanti di lungo periodo e chi ha gravi limitazioni certificate
da una struttura sanitaria pubblica. Per la carta di soggiorno il test A2 della Prefettura non serve, per esempio, a chi ha già un certificato almeno A2 o un diploma italiano (decreto del Ministro dell'Interno 7 dicembre 2021).</p>
<nav class="es-vai" aria-label="Vai alla sezione"><a href="#cittadinanza"><span class="ri"><strong>Cittadinanza</strong>{ic("giu")}</span><span>Esame B1</span><small>chi è esonerato, titolo di studio</small></a>
<a href="#carta-di-soggiorno"><span class="ri"><strong>Carta di soggiorno</strong>{ic("giu")}</span><span>Test A2 della Prefettura</span><small>chi non lo fa, come funziona</small></a></nav>
</section>
{avviso("Questa pagina riassume le regole scritte nelle fonti ufficiali, ma <strong>decide sempre l'ufficio</strong>: la Prefettura per la cittadinanza, la Questura per il permesso UE di lungo periodo. Questo sito non dà consulenza: per il tuo caso chiedi a loro o a un patronato.")}
<section>
<h2 id="riepilogo">{ic("lista")}Riepilogo: il tuo caso</h2>
{tab}
<div class="fonte">{ic("doc")}<span>Fonti: {a("legge91")} · {a("vademecum")} · {a("dm2021")} · lette il {v}. Le righe sono spiegate più sotto, con le fonti di ogni regola.</span></div>
</section>
<div class="due">
<section>
<h2 id="cittadinanza">{ic("scudo")}Cittadinanza: chi non deve presentare il certificato B1</h2>
<p>Dal 4 dicembre 2018 chi chiede la cittadinanza per matrimonio o per residenza (articoli 5 e 9 della legge 91/1992) deve avere una conoscenza dell'italiano almeno di livello B1.
La legge e il Ministero dell'Interno escludono questi casi:</p>
{citt}
<h3>Chi deve avere comunque il B1</h3>
<p>Secondo il Vademecum del Ministero restano obbligati:</p>
{devono}
<h3>Quali certificati valgono</h3>
<p>Un certificato almeno B1 di un ente certificatore riconosciuto. Il Vademecum elenca: Università per Stranieri di Siena (CILS), Università per Stranieri di Perugia (CELI),
Università Roma Tre (CERT.IT), Società Dante Alighieri (PLIDA) e Università per Stranieri «Dante Alighieri» di Reggio Calabria. Il certificato si può prendere anche nei CPIA.
<strong>Non valgono</strong> i certificati dei corsi di qualificazione professionale regionali.</p>
{fonte("vademecum", "domanda")}
<p><a href="../#date">Date dell'esame B1</a> · <a href="../esempi/">Prove d'esempio ufficiali</a> · <a href="../esempi/confronto/">I 4 esami a confronto</a></p>
</section>
<aside>{modulo()}</aside>
</div>
<section>
<h2 id="carta-di-soggiorno">{ic("doc")}Carta di soggiorno: il test di italiano A2</h2>
<p>Per avere il permesso di soggiorno UE per soggiornanti di lungo periodo (la «carta di soggiorno») bisogna superare un test di conoscenza dell'italiano (art. 9, comma 2-bis, del Testo unico).
Il livello richiesto è l'<strong>A2</strong>: capire frasi ed espressioni di uso frequente. Le regole sono nel decreto del Ministro dell'Interno del 7 dicembre 2021, che ha sostituito
il decreto del 4 giugno 2010 (alcune pagine di Prefetture e del Ministero citano ancora quello del 2010: i casi di esonero sono scritti allo stesso modo).</p>
{fonte("tu9", "dm2021")}
<h3>Come funziona il test</h3>
<ol class="passi">
<li><span>Fai la domanda online alla Prefettura della provincia dove abiti, sul {a("portale", "Portale Servizi del Ministero dell'Interno")}.</span></li>
<li><span>La Prefettura ti convoca entro 60 giorni, con giorno, ora e luogo.</span></li>
<li><span>Il test si fa al computer; se lo chiedi, su carta. Controlla che tu capisca brevi testi e sappia interagire. Per esempio la Prefettura di Lecco descrive tre prove: comprensione orale (25 minuti), comprensione scritta (25 minuti) e interazione scritta (10 minuti).</span></li>
<li><span>Per superarlo serve almeno l'<strong>80%</strong> del punteggio. Il risultato va alla Questura, che rilascia il permesso se ci sono gli altri requisiti.</span></li>
<li><span>Se non lo superi puoi rifarlo con una nuova domanda: secondo il Ministero solo dopo 90 giorni dall'esame precedente.</span></li>
</ol>
{fonte("dm2021", "minint_test", "lecco")}
<p><a href="../test-italiano-a2/">Il test A2 passo per passo: prenotazione, prove, risultato</a> · <a href="../carta-di-soggiorno/">requisiti e documenti della carta di soggiorno</a></p>
<h3 id="a2-esonero">Chi non fa il test A2</h3>
{a2_non}
<p class="ris-nota">Con il certificato, il titolo del CPIA o il diploma alleghi alla domanda di permesso una copia autentica; per l'accordo di integrazione o il lavoro dell'art. 27 basta una dichiarazione.
Dal 2025 il Ministero dell'Università tiene un elenco degli enti certificatori: i cinque enti del decreto sono inseriti per un anno, poi controllati ({a("mur959", "decreto n. 959 del 14 novembre 2025")}).</p>
</section>
<section>
<h2 id="due-usi">{ic("ok")}Un certificato, due usi</h2>
<p>Chi ha il permesso UE per soggiornanti di lungo periodo è esonerato dal B1 per la cittadinanza. E chi ha già un certificato B1 di un ente riconosciuto non deve fare il test A2 per la carta di soggiorno:
il decreto chiede un certificato «non inferiore» all'A2.</p>
{fonte("legge91", "dm2021")}
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2>{ic("info")}Altre domande</h2>
{link_guide("../", salta="esonero-test-italiano/", dopo_b1=False)}
</section>"""
    pagina("esonero-test-italiano/index.html",
           titolo_pagina("Esonero test di italiano: cittadinanza B1 e carta di soggiorno"),
           descrizione_pagina("Chi non deve fare l'esame B1 per la cittadinanza o il test A2 per la carta di soggiorno: accordo di integrazione, permesso UE, "
                              "certificato medico, diploma."), corpo, jsonld)


# ---------------------------------------------------------------- reddito per il ricongiungimento familiare (dal 30/10/2026)
def euro(x):
    """Decimal → «10.651,68 €» (due decimali, punto per le migliaia, virgola per i decimali)."""
    s = f"{x.quantize(Decimal('0.01')):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def tabella_ricongiungimento():
    """Righe della tabella: (familiari, reddito annuo, al mese su 12, al mese su 13). Regola dell'art. 29 c. 3 lett. b) del Testo unico:
    assegno sociale annuo + metà dell'assegno sociale per ogni familiare. Importi esatti al centesimo (l'assegno annuo è pari)."""
    a = RICONG["assegno_sociale"]
    annuo = Decimal(a["annuo"])
    righe = []
    for n in RICONG["familiari"]:
        tot = annuo + annuo / 2 * n
        righe.append((n, tot, tot / 12, tot / 13))
    return righe


def controlli_ricongiungimento():
    """Controlli dei dati del ricongiungimento: fonte e data, annuo = mensile × mensilità, numeri della tabella. Avviso dal nuovo anno."""
    a, r = RICONG["assegno_sociale"], RICONG["regola"]
    errori = []
    for voce in (a, r, RICONG["sportello"]):
        if not voce.get("url") or not voce.get("verificato_il"):
            errori.append(f"ricongiungimento.json: voce senza url o verificato_il: {voce.get('fonte') or voce.get('norma') or voce.get('nome')}")
    if Decimal(a["mensile"]) * a["mensilita"] != Decimal(a["annuo"]):
        errori.append(f"ricongiungimento.json: {a['mensile']} × {a['mensilita']} non fa {a['annuo']}")
    if a["anno"] != RICONG["anno"]:
        errori.append("ricongiungimento.json: anno dell'assegno sociale diverso da «anno»")
    righe = tabella_ricongiungimento()
    if [n for n, *_ in righe] != list(range(1, len(righe) + 1)) or any(righe[i][1] >= righe[i + 1][1] for i in range(len(righe) - 1)):
        errori.append("ricongiungimento.json: tabella dei familiari non in ordine")
    if righe[0][1] != Decimal(a["annuo"]) * Decimal("1.5"):
        errori.append("ricongiungimento: riga di 1 familiare diversa da 1,5 volte l'assegno sociale")
    if errori:
        raise SystemExit("ERRORI NEI DATI:\n" + "\n".join(errori))
    if OGGI.year > RICONG["anno"]:
        print(f"AVVISO: dati/ricongiungimento.json usa l'assegno sociale {RICONG['anno']}: aggiornarlo con la circolare INPS del {OGGI.year} "
              "(vedi NOTE.md, «Reddito per il ricongiungimento»).", file=sys.stderr)


def pagina_ricongiungimento():
    """Reddito minimo per il ricongiungimento familiare (art. 29 c. 3 lett. b del Testo unico immigrazione) con l'assegno sociale INPS dell'anno.
    Nessun riquadro «Preparati alla prova orale»: la pagina non riguarda l'esame. Nessun consiglio sul caso personale."""
    a, r, sp = RICONG["assegno_sociale"], RICONG["regola"], RICONG["sportello"]
    anno = RICONG["anno"]
    mens, annuo = Decimal(a["mensile"]), Decimal(a["annuo"])
    meta = annuo / 2
    doppio = annuo * 2
    righe = tabella_ricongiungimento()
    uno = righe[0]
    tre = next(x for x in righe if x[0] == 3)
    quattro = next(x for x in righe if x[0] == 4)
    verifica = f"controllato il {data_breve(a['verificato_il'])}"
    data_v = data_breve(a["verificato_il"])
    fonte_inps = f'<a href="{escape(a["url"])}" rel="noopener">INPS, circolare n. 153 del 19 dicembre 2025</a>'
    fonte_tab = f'<a href="{escape(a["url_allegato"])}" rel="noopener">allegato n. 2, tabella A (PDF)</a>'
    fonte_legge = f'<a href="{escape(r["url"])}" rel="noopener">art. 29 del Testo unico immigrazione (d.lgs. 286/1998) su Normattiva</a>'
    fonte_sui = f'<a href="{escape(sp["url"])}" rel="noopener">{escape(sp["nome"])}</a>'

    def chi(n):
        return {1: "per esempio moglie, marito o 1 figlio", 2: "per esempio moglie e 1 figlio, o 2 figli",
                3: "per esempio moglie e 2 figli", 4: "per esempio moglie e 3 figli", 5: "per esempio moglie e 4 figli"}.get(n, "")

    righe_html = "".join(
        f'<tr><td><strong>{n} {"familiare" if n == 1 else "familiari"}</strong><br><span class="small">{chi(n)}</span></td>'
        f'<td data-l="Persone in famiglia, con te">{n + 1} persone</td><td data-l="All\'anno"><strong>{euro(tot)}</strong></td>'
        f'<td data-l="Al mese, su 12 mesi">{euro(m12)}</td><td data-l="Al mese, su 13 mensilità">{euro(m13)}</td></tr>'
        for n, tot, m12, m13 in righe)
    righe_html += (f'<tr><td><strong>2 o più figli sotto i 14 anni</strong><br><span class="small">regola speciale della legge, vedi sotto</span></td>'
                   f'<td class="rc-vuota">–</td><td data-l="All\'anno"><strong>{euro(doppio)}</strong></td>'
                   f'<td data-l="Al mese, su 12 mesi">{euro(doppio / 12)}</td><td data-l="Al mese, su 13 mensilità">{euro(doppio / 13)}</td></tr>')
    tabella = (f'<div class="tab-wrap rc-tab"><table class="conf"><caption class="small">Reddito minimo {anno} per il ricongiungimento familiare, '
               f'con l\'assegno sociale {anno} di {euro(annuo)} l\'anno</caption>'
               '<thead><tr><th scope="col">Familiari da far venire</th><th scope="col">Persone in famiglia, con te</th><th scope="col">Reddito minimo all\'anno</th>'
               '<th scope="col">Al mese, su 12 mesi</th><th scope="col">Al mese, su 13 mensilità</th></tr></thead>'
               f'<tbody>{righe_html}</tbody></table></div>'
               f'<div class="fonte">{ic("doc")}<span>Fonti: assegno sociale {anno}: {fonte_inps}, {fonte_tab} · regola: {fonte_legge} · {verifica}</span></div>')

    risposta_breve = (f"Nel {anno} per il ricongiungimento familiare serve un reddito di almeno {euro(uno[1])} l'anno con 1 familiare, "
                      f"più {euro(meta)} per ogni familiare in più. È l'assegno sociale {anno} ({euro(annuo)} l'anno, circolare INPS n. 153 del 19/12/2025) "
                      f"aumentato della metà per ogni familiare, come dice l'art. 29 del Testo unico immigrazione. Dati controllati il {data_v}.")

    faq = [
        (f"Quanto reddito serve per il ricongiungimento familiare nel {anno}?",
         f"Serve un reddito annuo di almeno {euro(uno[1])} per 1 familiare, {euro(righe[1][1])} per 2, {euro(tre[1])} per 3, {euro(quattro[1])} per 4 "
         f"e {euro(righe[4][1])} per 5. Il calcolo è l'assegno sociale {anno} ({euro(annuo)} l'anno, fonte INPS) più la metà ({euro(meta)}) "
         "per ogni familiare da far venire (art. 29 del Testo unico immigrazione)."),
        ("Qual è il reddito minimo per il ricongiungimento della moglie (o del marito) o di 1 figlio?",
         f"Per 1 familiare servono almeno {euro(uno[1])} l'anno, cioè circa {euro(uno[2])} al mese su 12 mesi. "
         f"Per la moglie e 1 figlio (2 familiari) servono {euro(righe[1][1])} l'anno."),
        (f"Quanto reddito serve per il ricongiungimento familiare per 4 persone nel {anno}?",
         f"Dipende da come conti. Se 4 persone sono tutta la famiglia, tu compreso (per esempio tu, moglie e 2 figli), i familiari da far venire sono 3: "
         f"servono {euro(tre[1])} l'anno. Se i familiari da far venire sono 4, servono {euro(quattro[1])} l'anno."),
        ("Qual è la tabella del reddito per il ricongiungimento familiare?",
         f"1 familiare {euro(uno[1])}; 2 familiari {euro(righe[1][1])}; 3 familiari {euro(tre[1])}; 4 familiari {euro(quattro[1])}; "
         f"5 familiari {euro(righe[4][1])}; 2 o più figli sotto i 14 anni: almeno {euro(doppio)}, il doppio dell'assegno sociale. Importi annui {anno}."),
        ("Il reddito di mia moglie o di altri familiari conta?",
         "Sì, se vivono già con te in Italia: la legge dice che si tiene conto anche del reddito annuo complessivo dei familiari conviventi. "
         "Il reddito deve venire da fonti lecite. Quali documenti presentare te lo dice lo Sportello unico per l'immigrazione."),
        ("Dove si fa la domanda di ricongiungimento familiare?",
         "Allo Sportello unico per l'immigrazione della Prefettura della provincia dove vivi, online, sul Portale Servizi del Ministero dell'Interno "
         "(accesso con SPID o CIE). Per legge il nulla osta va rilasciato entro 150 giorni dalla richiesta."),
        (f"L'importo cambia nel {anno + 1}?",
         f"Sì: l'assegno sociale cambia ogni anno dal 1° gennaio e l'INPS pubblica il nuovo importo in una circolare (quello del {anno} è uscito il 19 dicembre "
         f"{anno - 1}). Quando uscirà l'importo {anno + 1} aggiorneremo questa pagina."),
    ]
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in faq]}
    faq_html = "".join(domanda(escape(q), escape(t)) for q, t in faq)

    nota = ("Questa pagina spiega la regola e fa i conti, ma non è una consulenza legale. Decide lo Sportello unico per l'immigrazione della Prefettura: "
            "<strong>per il tuo caso chiedi allo Sportello unico o a un patronato.</strong>")
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Reddito per il ricongiungimento familiare", None))}
<span class="occhiello">{ic("euro")}Con le fonti ufficiali · {data_v}</span>
<h1>Reddito minimo per il ricongiungimento familiare {anno}</h1>
<p class="lead">{escape(risposta_breve)}</p>
<div class="risposta">
<div class="slot"><div class="r-et">{ic("euro")}Con 1 familiare</div>
<div class="r-data">{euro(uno[1])} <small>l'anno</small></div>
<div class="r-cosa">moglie, marito o 1 figlio · circa {euro(uno[2])} al mese su 12 mesi</div></div>
<div class="slot"><div class="r-et">{ic("lista")}Per ogni familiare in più</div>
<div class="r-data">+ {euro(meta)}</div>
<div class="r-cosa">è la metà dell'assegno sociale {anno} ({euro(annuo)} l'anno)</div>
<p class="r-nota">2 o più figli sotto i 14 anni: almeno {euro(doppio)} l'anno.</p></div>
<div class="r-piede"><a href="#tabella">Tabella per numero di familiari {ic("freccia")}</a><span>{ic("doc")}Fonti: INPS e Testo unico immigrazione</span></div>
</div>
</section>
{avviso(nota)}
<section>
<h2 id="tabella">{ic("euro")}Tabella {anno}: reddito minimo per numero di familiari</h2>
<p>Nella prima colonna conti solo i familiari che vuoi far venire in Italia. Nella seconda ci sei anche tu: per esempio «4 persone» sono tu, tua moglie e 2 figli, cioè 3 familiari da far venire.</p>
{tabella}
<p class="small">Per 6 o più familiari: {euro(annuo)} + {euro(meta)} per ogni familiare. La legge parla di reddito <strong>annuo</strong>: le colonne «al mese» sono solo un aiuto per confrontare con lo stipendio.</p>
</section>
<section>
<h2 id="calcolo">{ic("lista")}Come si calcola</h2>
<ol class="passi">
<li><div><strong>L'assegno sociale {anno} è {euro(mens)} al mese, per 13 mensilità: {euro(mens)} × 13 = {euro(annuo)} l'anno.</strong>
<p>L'importo annuo è nella tabella dell'INPS («Importi annui»), accanto a quello mensile. Nel {anno - 1} era {euro(Decimal(a["anno_precedente"]["mensile"]))} al mese, {euro(Decimal(a["anno_precedente"]["annuo"]))} l'anno.</p>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_inps}, {fonte_tab} · {verifica}</span></div></div></li>
<li><div><strong>Per ogni familiare si aggiunge la metà: {euro(meta)}.</strong>
<p>La legge chiede un reddito annuo «non inferiore all'importo annuo dell'assegno sociale aumentato della metà dell'importo dell'assegno sociale per ogni familiare da ricongiungere».</p>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_legge}, comma 3, lettera b) · {verifica}</span></div></div></li>
<li><div><strong>Esempio: moglie e 2 figli = 3 familiari: {euro(annuo)} + 3 × {euro(meta)} = {euro(tre[1])} l'anno.</strong>
<p>Al mese fa {euro(tre[2])} se dividi per 12 mesi, {euro(tre[3])} se dividi per 13 (per chi riceve anche la tredicesima).</p></div></li>
</ol>
<h3 id="figli-14">Due o più figli sotto i 14 anni</h3>
<p>La legge aggiunge: «per il ricongiungimento di due o più figli di età inferiore agli anni quattordici è richiesto, in ogni caso, un reddito non inferiore al doppio dell'importo annuo dell'assegno sociale».
Il doppio dell'assegno sociale {anno} è <strong>{euro(doppio)}</strong>. Se insieme ai figli arrivano altri familiari, o se i figli sono 3 o più, come si applicano le due regole lo decide lo Sportello unico: chiedi lì.</p>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_legge}, comma 3, lettera b) · {verifica}</span></div>
</section>
<section>
<h2 id="reddito">{ic("info")}Cosa conta come reddito</h2>
<p>La legge chiede un reddito annuo «derivante da fonti lecite» e dice che <strong>si somma anche il reddito dei familiari che vivono già con te</strong>
(«si tiene conto anche del reddito annuo complessivo dei familiari conviventi con il richiedente»). Quali documenti valgono per dimostrarlo, e di quale anno,
te lo dice lo Sportello unico della tua Prefettura. Un esempio: <a href="../ricongiungimento-familiare-documenti/#reddito">i documenti del reddito chiesti dalla Prefettura di Firenze</a>.</p>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_legge}, comma 3, lettera b) · {verifica}</span></div>
</section>
<section>
<h2 id="chi">{ic("ok")}Chi puoi far venire</h2>
<p>Secondo il Ministero dell'Interno può chiedere il ricongiungimento chi è regolarmente in Italia con un <strong>permesso di soggiorno di almeno un anno</strong>, per:</p>
<ul>
<li>il coniuge maggiorenne, non separato legalmente;</li>
<li>i figli minorenni non sposati, con il consenso dell'altro genitore;</li>
<li>i figli maggiorenni a carico, per invalidità totale;</li>
<li>i genitori a carico, se non hanno altri figli nel Paese di origine, oppure con più di 65 anni se gli altri figli non possono mantenerli per gravi motivi di salute.</li>
</ul>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_sui} · {verifica}</span></div>
<p>Il testo dell'art. 28 del Testo unico in vigore dall'11 dicembre 2024 chiede anche, per il coniuge, i figli maggiorenni e i genitori, <strong>2 anni di soggiorno legale in Italia senza interruzioni</strong>
(non vale per chi ha la protezione internazionale). <a href="../ricongiungimento-familiare/">Chi può chiederlo, per quali familiari e come funziona il nulla osta: la guida al ricongiungimento familiare</a>.</p>
</section>
<section>
<h2 id="domanda">{ic("edificio")}Dove si fa la domanda</h2>
<p>La domanda di <strong>nulla osta al ricongiungimento</strong> si manda online allo <strong>Sportello unico per l'immigrazione</strong> della Prefettura della provincia dove vivi,
con i documenti su reddito e alloggio. Si compila sul <a href="{escape(sp["portale_url"])}" rel="noopener">Portale Servizi del Ministero dell'Interno</a>, con SPID o CIE.
Per legge il nulla osta va rilasciato entro 150 giorni dalla richiesta.</p>
<div class="fonte">{ic("doc")}<span>Fonti: {fonte_sui} · <a href="{escape(sp["portale_url"])}" rel="noopener">Portale Servizi – Sportello unico</a> · {fonte_legge}, commi 7 e 8 · {verifica}</span></div>
<p><a href="../ricongiungimento-familiare/#domanda">La domanda passo per passo</a> · <a href="../ricongiungimento-familiare-documenti/">i documenti da allegare (modelli S2 e S3, idoneità alloggiativa)</a> ·
<a href="../ricongiungimento-familiare/#controllo">come si controlla il nulla osta online</a> · <a href="../permesso-soggiorno-motivi-familiari/">il permesso per motivi familiari dopo l'arrivo</a></p>
<h3 id="alloggio">Alloggio idoneo</h3>
<p>Oltre al reddito serve un <strong>alloggio</strong> che rispetti i requisiti igienico-sanitari e di idoneità abitativa, controllati dagli uffici del Comune
(contano anche quante persone ci vivranno). Per un figlio sotto i 14 anni che arriva con uno dei genitori basta il consenso di chi è titolare della casa dove abiterà.
<a href="../idoneita-alloggiativa/">Il certificato di idoneità alloggiativa: metri quadri per persona, costi e tempi nei Comuni</a>.</p>
<div class="fonte">{ic("doc")}<span>Fonte: {fonte_legge}, comma 3, lettera a) · {verifica}</span></div>
<p class="small">Per chi ha lo status di rifugiato i requisiti di reddito e di alloggio non si applicano (<a href="{escape(r["url_29bis"])}" rel="noopener">art. 29-bis del Testo unico</a>).</p>
</section>
<section>
<h2 id="2027">{ic("cal")}Cosa cambia a gennaio {anno + 1}</h2>
<p>L'assegno sociale cambia ogni anno dal 1° gennaio, e con lui tutti gli importi di questa pagina. L'importo {anno} l'INPS l'ha pubblicato nella circolare del 19 dicembre {anno - 1}.
Quando uscirà l'importo {anno + 1} <strong>aggiorneremo la pagina</strong> con la nuova tabella. Quale anno conta per la tua domanda te lo dice lo Sportello unico.</p>
</section>
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<div class="due">
<section>
<h2 id="esame">{ic("scudo")}E l'esame di italiano?</h2>
<p>Questa pagina riguarda il reddito per il ricongiungimento. Se un giorno chiederai la <strong>cittadinanza italiana</strong>, servirà un certificato di italiano
almeno B1 (con alcune esenzioni): <a href="../esonero-test-italiano/">chi è esonerato</a>, <a href="../#date">tutte le date d'esame</a>, <a href="../#citta">sedi per città</a>.</p>
</section>
<aside>{modulo()}</aside>
</div>"""
    titolo = titolo_pagina(f"Reddito ricongiungimento familiare {anno}: tabella")
    pagina("reddito-ricongiungimento-familiare/index.html", titolo,
           descrizione_pagina(f"Reddito minimo per il ricongiungimento familiare {anno}: {euro(uno[1])} l'anno con 1 familiare, + {euro(meta)} "
                              "per ogni familiare. Tabella da 1 a 5, fonti INPS."), corpo, jsonld)


# ---------------------------------------------------------------- decreto flussi: click day (dal 4/11/2026)
FLUSSI = json.loads((DATI / "flussi.json").read_text(encoding="utf-8"))  # date, quote e fonti ufficiali; controllo dal vivo: raccolta/flussi.py
GIORNI_CLICK = [(1, 12), (2, 9), (2, 16), (2, 18)]  # DPCM 2/10/2025, art. 8 c. 2: stessi giorni per il 2026, il 2027 e il 2028


def punti(n):
    """165850 → «165.850»."""
    return f"{n:,}".replace(",", ".")


def controlli_flussi():
    """Dati del decreto flussi: ogni fonte con url, data di lettura e impronta; ogni dato con fonti note; date nei giorni
    del DPCM e nell'ordine giusto; quote che tornano con i totali. Avviso quando l'anno è finito (serve il 2028)."""
    F, errori = FLUSSI, []
    anno = F["anno"]
    for k, f in F["fonti"].items():
        if not f.get("url") or not f.get("letta_il") or len(f.get("impronta", "")) != 16 or not f.get("breve"):
            errori.append(f"flussi.json: fonte {k} senza url, letta_il, impronta o nome breve")
    citate = {c["fonte"] for c in F["citazioni"]}
    for k in F["fonti"]:
        if k not in citate:
            errori.append(f"flussi.json: nessuna frase citata dalla fonte {k}")
    for c in F["citazioni"]:
        if c["fonte"] not in F["fonti"] or not c["testo"].strip():
            errori.append(f"flussi.json: citazione senza fonte nota: {c}")
    voci = F["click_day"] + [F["precompilazione"], F["riapertura"], F["termine"], F["quote"]]
    for v in voci:
        if not v.get("fonti") or any(k not in F["fonti"] for k in v["fonti"]):
            errori.append(f"flussi.json: dato senza fonti note: {v.get('chi') or v.get('dal') or v.get('data') or 'quote'}")
    giorni = [(d(c["data"]).month, d(c["data"]).day) for c in F["click_day"]]
    if giorni != GIORNI_CLICK or any(d(c["data"]).year != anno for c in F["click_day"]):
        errori.append(f"flussi.json: click day diversi dai giorni del DPCM (12/1, 9/2, 16/2, 18/2 del {anno}): {giorni}")
    pre, ria = F["precompilazione"], F["riapertura"]
    if not (d(pre["dal"]) < d(pre["al"]) < d(ria["dal"]) <= d(ria["al"]) < d(F["click_day"][0]["data"])):
        errori.append("flussi.json: precompilazione e riapertura devono finire prima del primo click day")
    if F["termine"]["data"] != f"{anno}-12-31":
        errori.append("flussi.json: il termine delle domande è il 31 dicembre dell'anno")
    q = F["quote"]
    for parte in ("non_stagionale", "stagionale", "autonomo"):
        if sum(n for _, n in q[parte]["voci"]) != q[parte]["totale"]:
            errori.append(f"flussi.json: le quote {parte} non fanno {q[parte]['totale']}")
    if q["non_stagionale"]["totale"] + q["stagionale"]["totale"] + q["autonomo"]["totale"] != q["totale"]:
        errori.append("flussi.json: le tre quote non fanno il totale")
    testi = " ".join(c["testo"] for c in F["citazioni"])
    for n in (q["totale"], q["non_stagionale"]["totale"], q["stagionale"]["totale"], q["autonomo"]["totale"], 14000, 47000):
        if punti(n) not in testi:
            errori.append(f"flussi.json: il numero {punti(n)} non è in nessuna frase citata")
    for c in F["click_day"]:
        x = d(c["data"])
        if f"{x.day} {MESI[x.month - 1]} {x.year}" not in testi:
            errori.append(f"flussi.json: la data {c['data']} non è in nessuna frase citata")
    if len(F["paesi"]) != 38:
        errori.append(f"flussi.json: i Paesi del DPCM (art. 6 c. 2 lett. a) sono 38, non {len(F['paesi'])}")
    if errori:
        raise SystemExit("ERRORI NEI DATI:\n" + "\n".join(errori))
    if OGGI > d(F["termine"]["data"]):
        print(f"AVVISO: dati/flussi.json è del {anno}: aggiornarlo con la circolare congiunta per il {anno + 1} (vedi NOTE.md, «Decreto flussi»).",
              file=sys.stderr)
    vecchie = [k for k, f in F["fonti"].items() if (OGGI - d(f["letta_il"])).days > 45]
    if vecchie:
        print(f"AVVISO: dati/flussi.json: fonti lette più di 45 giorni fa ({', '.join(vecchie)}): python3 esameb1/raccolta/flussi.py --salva",
              file=sys.stderr)


def pagina_flussi():
    """Date dei click day del decreto flussi, quote, precompilazione, chi fa la domanda, documenti, cosa succede dopo.
    Solo fonti ufficiali; nessun consiglio sul caso personale; niente riquadro «Preparati» né link di affiliazione."""
    F = FLUSSI
    anno = F["anno"]
    fo, q = F["fonti"], F["quote"]
    pre, ria, ter = F["precompilazione"], F["riapertura"], F["termine"]
    cd = F["click_day"]
    portale = f'<a href="{escape(F["portale"]["url"])}" rel="noopener">Portale Servizi ALI</a>'

    def a(k):
        return f'<a href="{escape(fo[k]["url"])}" rel="noopener">{escape(fo[k]["breve"])}</a>'

    def fonte(*chiavi):
        lette = sorted({fo[k]["letta_il"] for k in chiavi})
        return (f'<div class="fonte">{ic("doc")}<span>{"Fonti" if len(chiavi) > 1 else "Fonte"}: {" · ".join(a(k) for k in chiavi)}'
                f' · {"lette" if len(chiavi) > 1 else "letta"} il {data_breve(lette[-1])}</span></div>')

    def gm(iso):
        x = d(iso)
        return f"{x.day} {MESI[x.month - 1]}"

    letta = data_breve(max(f["letta_il"] for f in fo.values()))
    circ = "circolare congiunta n. 7185 del 1° ottobre 2026"
    elenco_date = "; ".join(f"{gm(c['data'])} ({c['breve']})" for c in cd)
    risposta_breve = (f"I click day del decreto flussi {anno} sono il {gm(cd[0]['data'])} (lavoro stagionale agricolo), il {gm(cd[1]['data'])} "
                      f"(stagionale turistico), il {gm(cd[2]['data'])} (non stagionale) e il {gm(cd[3]['data'])} {anno} (assistenza familiare), "
                      f"sempre dalle ore 9:00: lo dice la {circ} dei Ministeri dell'Interno, del Lavoro, dell'Agricoltura e del Turismo. "
                      f"Le quote {anno} sono {punti(q['totale'])}. Fonti lette il {letta}.")

    # scheda in cima: precompilazione e prossimo click day (il JS nasconde le voci passate)
    def voci_slot(voci):
        out, vista = [], False
        for fino, html_v in voci:
            vis = not vista and d(fino) >= OGGI
            vista = vista or vis
            out.append(f'<div data-fino="{fino}"{"" if vis else " hidden"}>{html_v}</div>')
        return "".join(out), vista

    def conta(iso, modo):
        g = (d(iso) - OGGI).days
        testo = testo_conta(iso, modo) if g >= 0 else ""
        return f'<p style="margin:12px 0 0"><span class="conta {classe_conta(iso, modo) if g >= 0 else ""}" data-conta="{iso}" data-modo="{modo}">{testo}</span></p>'

    s1, v1 = voci_slot([
        (pre["al"], f'<div class="r-data"><small>fino al</small> {data_breve(pre["al"])}</div>'
                    f'<div class="r-cosa">precompilazione delle domande sul Portale ALI, fino alle ore {pre["ora_al"]}</div>{conta(pre["al"], "scad")}'),
        (ria["al"], f'<div class="r-data">{d(ria["dal"]).day}-{data_breve(ria["al"])}</div>'
                    f'<div class="r-cosa">riapertura solo per completare e salvare le domande già precompilate (niente domande nuove)</div>{conta(ria["al"], "scad")}'),
    ])
    s2, v2 = voci_slot([(c["data"], f'<div class="r-data">{gm(c["data"])} <small>{d(c["data"]).year}, ore {c["ora"]}</small></div>'
                                    f'<div class="r-cosa">{escape(c["chi"])} · modello {escape(c["modello"])}</div>{conta(c["data"], "esame")}')
                        for c in cd]
                       + [(ter["data"], f'<div class="r-data"><small>fino al</small> {data_breve(ter["data"])}</div>'
                                        '<div class="r-cosa">i click day sono passati: le domande si possono inviare fino a questa data, se ci sono ancora quote</div>')])
    riserva1 = (f'<p data-riserva class="r-nota"{" hidden" if v1 else ""}>La precompilazione {anno} è chiusa: nei click day si inviano solo le domande '
                'già precompilate. Le domande nuove si compilano dal giorno dopo il click day.</p>')
    riserva2 = (f'<p data-riserva class="r-nota"{" hidden" if v2 else ""}>Il decreto flussi {anno} è chiuso. Le date {anno + 1} le scriveremo qui '
                'quando i Ministeri pubblicheranno la circolare.</p>')

    def scheda_cd(c):
        passato = d(c["data"]) < OGGI
        tag = f'<span class="tag">{ic("ok")}passato</span>' if passato else ""
        return (f'<div class="fatto"><div class="f-et">{ic("cal")}<span>{escape(c["chi"])}</span>{tag}</div>'
                f'<p class="f-breve"><time datetime="{c["data"]}T09:00">{data_lunga(c["data"])}</time></p>'
                f'<p>Dalle ore {c["ora"]}. Modello di domanda: <strong>{escape(c["modello"])}</strong>.</p>'
                f'<p>Quote: {escape(c["quote"])}.</p>{fonte(*c["fonti"])}</div>')

    def tab_quote(parte, titolo):
        p = q[parte]
        righe = "".join(f'<tr><td>{escape(t)}</td><td data-l="Quote {anno}"><strong>{punti(n)}</strong></td></tr>' for t, n in p["voci"])
        return (f'<div class="tab-wrap rc-tab"><table class="conf"><caption class="small">{titolo}: {punti(p["totale"])} quote nel {anno}</caption>'
                f'<thead><tr><th scope="col">Per chi</th><th scope="col">Quote {anno}</th></tr></thead>'
                f'<tbody>{righe}<tr><td><strong>Totale</strong></td><td data-l="Totale"><strong>{punti(p["totale"])}</strong></td></tr></tbody></table></div>')

    paesi = ", ".join(F["paesi"])
    faq = [
        (f"Quali sono le date dei click day {anno}?",
         f"Dalle ore 9:00 del {gm(cd[0]['data'])} {anno} per il lavoro stagionale agricolo (modello C-Stag agricolo), del {gm(cd[1]['data'])} per lo stagionale "
         f"turistico (C-Stag turistico), del {gm(cd[2]['data'])} per il lavoro non stagionale (B2020) e del {gm(cd[3]['data'])} per l'assistenza familiare (A-bis). "
         f"Le domande si possono inviare fino al 31 dicembre {anno}, se ci sono ancora quote. Fonte: {circ}."),
        (f"Quando si fa la precompilazione del decreto flussi {anno}?",
         f"Dalle ore 9:00 del {data_breve(pre['dal'])} alle ore 20:00 del {data_breve(pre['al'])}, sul Portale Servizi ALI del Ministero dell'Interno, anche nei giorni "
         f"festivi. Dal {gm(ria['dal'])} al {data_breve(ria['al'])} il portale riapre solo per completare e salvare le domande già iniziate. "
         "Senza precompilazione non si può inviare la domanda nel click day."),
        (f"Quando è il click day {anno} per colf e badanti?",
         f"Per il lavoro domestico nel settore dell'assistenza familiare il click day è il {gm(cd[3]['data'])} {anno}, dalle ore 9:00, con il modello A-bis. "
         f"Le quote sono {punti(14000)}. Per il 2026-2028 questa quota è riservata ai rapporti di lavoro domestico; le altre assunzioni nella sanità e "
         f"nell'assistenza sociale usano il modello B2020 (click day del {gm(cd[2]['data'])}). Fuori dalle quote, e quindi senza click day, dal 1° gennaio 2026 "
         "il Portale ALI permette il modello A-BIS fuori quota per l'assistenza a grandi anziani, persone con disabilità e bambini fino a sei anni "
         "(art. 2, comma 2, del decreto-legge 145/2024)."),
        (f"Quante sono le quote del decreto flussi {anno}?",
         f"{punti(q['totale'])} in tutto: {punti(q['non_stagionale']['totale'])} per lavoro subordinato non stagionale (di cui {punti(14000)} per l'assistenza "
         f"familiare), {punti(q['stagionale']['totale'])} per lavoro stagionale nell'agricoltura e nel turismo e {punti(q['autonomo']['totale'])} per lavoro autonomo. "
         "Le stabilisce il DPCM 2 ottobre 2025 per il triennio 2026-2028."),
        ("Chi presenta la domanda nel click day?",
         "Il datore di lavoro in Italia, da solo oppure tramite un'associazione di categoria o un professionista abilitato (per esempio un consulente del lavoro). "
         "Il lavoratore straniero, che deve vivere all'estero, non fa la domanda di nulla osta: dopo il nulla osta chiede il visto al consolato italiano. "
         "Chi fa la domanda come privato può presentarne al massimo 3 per ogni anno."),
        (f"Quali documenti servono per il decreto flussi {anno}?",
         "Il datore di lavoro deve avere SPID o CIE per entrare nel Portale ALI e una PEC registrata in INI-PEC (imprese) o INAD (persone e altri enti). "
         "Per il lavoro non stagionale, anche domestico, serve prima la verifica al Centro per l'impiego. Per tutti i settori serve l'asseverazione, "
         "salvo alcune eccezioni. La documentazione sull'alloggio e l'asseverazione vanno firmate digitalmente; ogni file al massimo 2 MB."),
        (f"Quali sono i requisiti di reddito del datore di lavoro?",
         "Per i settori diversi dall'assistenza familiare: reddito imponibile o fatturato di almeno 30.000 € l'anno. Per il lavoro domestico: almeno 20.000 € "
         "se il datore vive da solo, 27.000 € se in famiglia ci sono più persone conviventi. Il requisito non si chiede al datore con patologie o disabilità "
         "che ne limitano l'autosufficienza, che assume chi lo assiste. Sono le regole della circolare n. 8047 del 16 ottobre 2025."),
        (f"Per quali Paesi valgono le quote riservate del decreto flussi {anno}?",
         f"L'elenco di 38 Paesi del DPCM ({paesi}) vale per le {punti(25000)} quote riservate del lavoro non stagionale e, insieme ai Paesi con nuovi accordi, "
         f"per tutto il lavoro stagionale. Il Kenya, dal {anno}, è tra i Paesi con nuovi accordi (Memorandum d'intesa del 2 luglio 2026), non nell'elenco dei 38. "
         f"Per l'assistenza familiare ({punti(14000)}), per apolidi e rifugiati ({punti(300)}) e per le {punti(10900)} quote non riservate il DPCM non fissa "
         "un elenco di Paesi."),
        ("Come funziona il click day?",
         "Dalle 9:00 del giorno fissato si inviano, dal Portale ALI, solo le domande già precompilate. Le quote si assegnano per provincia, nell'ordine di invio "
         "delle domande. Se la domanda non rientra nelle quote, nell'area riservata compare la scritta «La pratica risulta al momento non in quota». "
         "Inviare la domanda non basta: il nulla osta arriva solo se la domanda entra nelle quote e supera i controlli."),
        ("Quando esce il nulla osta?",
         "Lo Sportello unico per l'immigrazione lo rilascia entro 60 giorni per il lavoro non stagionale ed entro 20 giorni per lo stagionale, dalla data in cui "
         "la domanda è stata messa nelle quote. Per i lavoratori del Bangladesh, del Pakistan, dello Sri Lanka e del Marocco serve sempre il parere della Questura "
         "e il nulla osta non esce in automatico."),
    ]
    jsonld = faq_jsonld(faq)
    jsonld["@context"] = "https://schema.org"
    faq_html = "".join(domanda(escape(qq), escape(t)) for qq, t in faq)

    righe_fonti = "".join(
        f'<tr><td><a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a></td>'
        f'<td data-l="Letta il">{data_breve(f["letta_il"])}</td><td data-l="Impronta"><code>{escape(f["impronta"])}</code></td></tr>'
        for f in fo.values())
    nota = ("Questa pagina riporta le date e le regole scritte nei documenti ufficiali. <strong>Non è una consulenza legale</strong> e non sostituisce "
            "il Portale ALI. Per il tuo caso chiedi allo Sportello unico per l'immigrazione della Prefettura, a un'associazione di categoria o a un patronato.")
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), (f"Decreto flussi {anno}: click day", None))}
<span class="occhiello">{ic("cal")}Con le fonti ufficiali · lette il {letta}</span>
<h1>Decreto flussi {anno}: le date dei click day</h1>
<p class="lead">{escape(risposta_breve)}</p>
<div class="risposta">
<div class="slot" data-slot><div class="r-et">{ic("orologio")}Precompilazione</div>{s1}{riserva1}</div>
<div class="slot" data-slot><div class="r-et">{ic("cal")}Prossimo click day</div>{s2}{riserva2}</div>
<div class="r-piede"><a href="#date">Tutte le date {ic("freccia")}</a><span>{ic("doc")}Fonte: circolare congiunta del 1° ottobre 2026</span></div>
</div>
</section>
{avviso(nota)}
<section>
<h2 id="date">{ic("cal")}Le 4 date dei click day {anno}</h2>
<p>Ogni data vale per un tipo di lavoro e un modello di domanda. Le domande si inviano dalle <strong>ore 9:00</strong> e si possono inviare fino al
<strong>{data_breve(ter["data"])}</strong>, finché ci sono quote.</p>
<div class="fatti">{"".join(scheda_cd(c) for c in cd)}</div>
<p class="small">I giorni (12 gennaio, 9, 16 e 18 febbraio) sono fissati dal DPCM per tutti e tre gli anni 2026, 2027 e 2028. La circolare del 1° ottobre 2026
non fissa un click day per le {punti(q["autonomo"]["totale"])} quote di lavoro autonomo. Le domande non entrate in quota entro il 30 giugno {anno + 1},
e i nulla osta a cui entro quella data non è seguito il visto, vengono archiviati (sei mesi dopo il 31 dicembre {anno}, art. 8 del DPCM).</p>
{fonte("circolare_2027", "dpcm", "im_flussi2027")}
</section>
<section>
<h2 id="precompilazione">{ic("orologio")}Prima del click day: la precompilazione</h2>
<p>Nel click day <strong>si inviano solo le domande già precompilate</strong>. In quei giorni non si possono cambiare né compilare domande nuove;
le domande nuove si compilano dal giorno dopo il click day.</p>
<ul>
<li><strong>Precompilazione:</strong> dalle ore {pre["ora_dal"]} del {data_breve(pre["dal"])} alle ore {pre["ora_al"]} del {data_breve(pre["al"])}, anche nei giorni festivi.</li>
<li><strong>Riapertura:</strong> dalle ore {ria["ora_dal"]} del {gm(ria["dal"])} alle ore {ria["ora_al"]} del {data_breve(ria["al"])}, solo per vedere i dati arrivati dopo,
completare e <strong>salvare</strong> le domande già inserite (la domanda deve passare da «da completare» a «da inviare»). Niente domande nuove.</li>
</ul>
{fonte("circolare_2027", "im_flussi2027", "lavoro_notizia")}
</section>
<section>
<h2 id="chi">{ic("edificio")}Chi presenta la domanda</h2>
<p>La domanda di <strong>nulla osta al lavoro</strong> la presenta il <strong>datore di lavoro</strong> in Italia, da solo oppure tramite un'associazione di categoria
o un professionista abilitato (per esempio un consulente del lavoro). Le quote sono per <strong>cittadini stranieri che vivono all'estero</strong>:
il lavoratore non fa la domanda di nulla osta, ma dopo chiede il visto al consolato italiano.</p>
<ul>
<li>Chi presenta la domanda come <strong>privato</strong> può farne al massimo <strong>3</strong> per ogni anno (2026, 2027, 2028). Il limite non vale per le associazioni di categoria, i professionisti abilitati e le agenzie per il lavoro.</li>
<li>Il Ministero dell'Interno ricorda che si può fare tutto online da soli, oppure con l'aiuto degli enti o dei patronati abilitati.</li>
</ul>
{fonte("circolare_2025", "im_flussi2027", "interno_procedure")}
</section>
<section>
<h2 id="documenti">{ic("lista")}Cosa serve al datore di lavoro</h2>
<ol class="passi">
<li><div><strong>SPID o CIE</strong> per entrare nel {portale} («Area riservata» → «Sportello Unico Immigrazione» → «Compila domande Decreto Flussi 2026-2028/Click Day»).</div></li>
<li><div><strong>Una PEC registrata</strong> in INI-PEC (imprese iscritte al Registro delle imprese) o in INAD (persone fisiche e altri enti): lì arriva il codice di
attivazione della domanda e poi tutte le comunicazioni dello Sportello unico.</div></li>
<li><div><strong>Verifica al Centro per l'impiego</strong> (solo lavoro non stagionale, anche domestico): prima della domanda il datore chiede al Centro per l'impiego
se c'è un lavoratore già in Italia, con il modulo del Ministero del Lavoro. Se entro 8 giorni il Centro non segnala lavoratori disponibili, la verifica si considera fatta (con esito negativo).</div></li>
<li><div><strong>Asseverazione</strong>: un professionista abilitato o un'organizzazione dei datori di lavoro certifica che il contratto rispetta le regole.
Non serve se la domanda la manda un'organizzazione che ha firmato il protocollo con il Ministero del Lavoro, né per il datore non autosufficiente che assume chi lo assiste (al suo posto serve il certificato del medico di base o di una struttura pubblica).</div></li>
<li><div><strong>Reddito</strong>: almeno 30.000 € l'anno (reddito imponibile o fatturato) per i settori diversi dall'assistenza familiare; per il lavoro domestico
almeno 20.000 € se il datore vive da solo, 27.000 € con più familiari conviventi.</div></li>
<li><div><strong>Alloggio</strong>: la documentazione sull'alloggio del lavoratore e l'asseverazione vanno <strong>firmate digitalmente</strong>; ogni file al massimo 2 MB.
Se il lavoratore alloggia in un albergo o in un'altra struttura ricettiva, o nei dormitori stabili di un cantiere, la circolare del 1° ottobre 2026 rimanda alle indicazioni
della circolare del Ministero dell'Interno n. 9859 del 15 dicembre 2025.</div></li>
</ol>
<p class="small">Sono le regole della circolare del 16 ottobre 2025 (e della sua rettifica del 30 ottobre 2025, circ. n. 8524) e del manuale del portale, che per il {anno}
restano valide dove la circolare del 1° ottobre 2026 non dice altro. Il manuale con tutti i passaggi è nel {portale}, alla voce «Manuale».</p>
<p class="small"><strong>Assistenza tecnica:</strong> dal 22 ottobre 2026 le richieste all'help desk del Portale ALI si mandano per e-mail a
<a href="mailto:assistenza.dlci@interno.it">assistenza.dlci@interno.it</a>, seguendo le istruzioni della pagina di assistenza del portale; i vecchi moduli
non sono più disponibili. Il servizio è attivo dal lunedì al venerdì dalle 8:00 alle 20:00 e il sabato dalle 8:00 alle 14:00.</p>
{fonte("circolare_2025", "circolare_rettifica", "im_precompilazione", "circolare_2027", "portale_ali", "im_flussi2027")}
</section>
<section>
<h2 id="quote">{ic("lista")}Le quote {anno}: {punti(q["totale"])} ingressi</h2>
<p>Il DPCM 2 ottobre 2025 fissa le quote per tre anni. Per il {anno}: <strong>{punti(q["non_stagionale"]["totale"])}</strong> per lavoro subordinato non stagionale
(di cui <strong>{punti(14000)}</strong> per l'assistenza familiare), <strong>{punti(q["stagionale"]["totale"])}</strong> per lavoro stagionale nell'agricoltura e nel turismo,
<strong>{punti(q["autonomo"]["totale"])}</strong> per lavoro autonomo.</p>
{tab_quote("non_stagionale", "Lavoro subordinato non stagionale")}
{tab_quote("stagionale", "Lavoro stagionale (agricoltura e turismo)")}
{tab_quote("autonomo", "Lavoro autonomo")}
<h3 id="paesi">Quali Paesi</h3>
<p>Il DPCM elenca 38 Paesi: {escape(paesi)}. L'elenco vale per le <strong>{punti(25000)} quote riservate</strong> del lavoro non stagionale e per il lavoro stagionale.
Altre quote sono per i Paesi con accordi che entrano in vigore nel triennio (l'elenco è sui siti dei Ministeri): <strong>dal {anno} tra questi c'è il Kenya</strong>
(Memorandum d'intesa del 2 luglio 2026). Per il lavoro stagionale valgono solo i cittadini dei 38 Paesi e dei Paesi con nuovi accordi (come il Kenya).
Per l'assistenza familiare ({punti(14000)}), per apolidi e rifugiati ({punti(300)}) e per le {punti(10900)} quote non riservate il DPCM non fissa un elenco di Paesi.</p>
{fonte("dpcm", "circolare_2025", "circolare_2027")}
</section>
<section>
<h2 id="dopo">{ic("ok")}Dopo il click day: nulla osta, visto, permesso di soggiorno</h2>
<ol class="passi">
<li><div><strong>Le quote si assegnano per provincia, nell'ordine di invio.</strong> Nell'area riservata del portale il datore vede lo stato della domanda;
se non è rientrata compare «La pratica risulta al momento non in quota». Inviare la domanda nel click day quindi non basta per avere il nulla osta.</div></li>
<li><div><strong>Nulla osta</strong> dello Sportello unico per l'immigrazione: entro 60 giorni (lavoro non stagionale) o 20 giorni (stagionale) da quando la domanda entra nelle quote.
Per i lavoratori del Bangladesh, del Pakistan, dello Sri Lanka e del Marocco serve sempre il parere della Questura: il nulla osta non esce in automatico.</div></li>
<li><div><strong>Conferma e visto.</strong> Quando il consolato ha finito i controlli sulla domanda di visto, il datore ha <strong>15 giorni</strong> per confermare
(novità: prima erano 7); senza conferma la richiesta si considera rifiutata. Poi il consolato rilascia il visto.</div></li>
<li><div><strong>In Italia: contratto di soggiorno e permesso.</strong> Entro <strong>15 giorni</strong> dall'arrivo (prima erano 8) datore e lavoratore firmano il contratto di soggiorno;
il datore lo manda online allo Sportello unico, che avvia la richiesta del <strong>permesso di soggiorno</strong>. Il lavoratore può iniziare a lavorare subito: in quel caso il datore fa da solo la comunicazione obbligatoria di assunzione (per il lavoro domestico all'INPS).</div></li>
</ol>
{fonte("circolare_2025", "circolare_2027")}
</section>
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<section>
<h2 id="fonti">{ic("doc")}Fonti ufficiali usate</h2>
<p class="small">Ogni fonte è stata scaricata e letta il giorno indicato. L'impronta è un codice calcolato dal testo della fonte: se il documento cambia, cambia
anche l'impronta e noi ricontrolliamo la pagina.</p>
<div class="tab-wrap rc-tab"><table class="conf"><thead><tr><th scope="col">Fonte</th><th scope="col">Letta il</th><th scope="col">Impronta</th></tr></thead>
<tbody>{righe_fonti}</tbody></table></div>
</section>
<section>
<h2 id="poi">{ic("scudo")}E poi?</h2>
<p>Il decreto flussi riguarda l'ingresso per lavoro. Una volta in Italia con il permesso di soggiorno, negli anni possono servirti altre pratiche:
il <a href="../reddito-ricongiungimento-familiare/">ricongiungimento familiare</a> (con il reddito minimo), la carta di soggiorno (permesso UE di lungo periodo),
che chiede un test di italiano A2 (<a href="../esonero-test-italiano/">chi è esonerato</a>), e più avanti la <a href="../cittadinanza/">cittadinanza italiana</a>,
che chiede un certificato di italiano almeno B1: <a href="../#date">tutte le date d'esame</a> e <a href="../#citta">sedi per città</a>.</p>
</section>"""
    titolo = titolo_pagina(f"Decreto flussi {anno}: date dei click day e quote", f"Click day {anno}: date del decreto flussi")
    desc = descrizione_pagina(
        f"Click day decreto flussi {anno}: {gm(cd[0]['data'])} (agricoli), {gm(cd[1]['data'])} (turismo), {gm(cd[2]['data'])} (non stagionali), "
        f"{gm(cd[3]['data'])} (assistenza familiare). Quote, fonti.",
        f"Click day {anno}: {elenco_date}.")
    pagina("decreto-flussi-click-day/index.html", titolo, desc, corpo, jsonld)


# ---------------------------------------------------------------- redditi minimi (dal 31/10/2026)
REDDITI = json.loads((DATI / "redditi.json").read_text(encoding="utf-8"))  # soglie della cittadinanza e regola della carta di soggiorno, con fonti


def cent(x):
    """«8263.31» → 826331 centesimi (interi: Python e JS fanno gli stessi conti)."""
    return int((Decimal(str(x)) * 100).to_integral_value())


def euro_c(c):
    return euro(Decimal(c) / 100)


def calcola_redditi(coniuge, figli, reddito):
    """Confronto reddito/soglie, tutto in centesimi. coniuge: bool; figli: figli (o familiari) a carico; reddito: centesimi l'anno.
    Cittadinanza (Vademecum del Ministero): 8.263,31 da solo, 11.362,05 con coniuge a carico, + 516,00 per figlio o familiare a carico.
    Carta di soggiorno (art. 9 TU): assegno sociale annuo; per la richiesta anche per i familiari, + metà assegno per familiare (art. 29 c. 3 b).
    Stessa logica della funzione JS calcolaRedditi della pagina (controllo in raccolta/redditi.py)."""
    c = REDDITI["cittadinanza"]
    annuo = cent(RICONG["assegno_sociale"]["annuo"])
    familiari = (1 if coniuge else 0) + figli
    soglie = {"cittadinanza": cent(c["con_coniuge"] if coniuge else c["solo"]) + cent(c["per_figlio"]) * figli,
              "carta_solo": annuo, "carta_famiglia": annuo + annuo // 2 * familiari}
    return {k: {"soglia": v, "sopra": reddito >= v, "differenza": reddito - v} for k, v in soglie.items()} | {"familiari": familiari}


JS_REDDITI = """/*calcolo-inizio*/
function calcolaRedditi(coniuge, figli, reddito){
  var S=%s;
  var familiari=(coniuge?1:0)+figli;
  var soglie={cittadinanza:(coniuge?S.conCon:S.solo)+S.figlio*figli, carta_solo:S.annuo, carta_famiglia:S.annuo+Math.floor(S.annuo/2)*familiari};
  var r={};
  for(var k in soglie){r[k]={soglia:soglie[k],sopra:reddito>=soglie[k],differenza:reddito-soglie[k]};}
  r.familiari=familiari;
  return r;
}
/*calcolo-fine*/
(function(){
  var f=document.getElementById('calc-redditi');if(!f)return;
  function eur(c){var n=Math.abs(c),e=Math.floor(n/100),d=String(n%%100).padStart(2,'0');return e.toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')+','+d+' \\u20ac';}
  function leggiEuro(t){t=String(t||'').replace(/[\\s\\u20ac]/g,'');if(!t)return null;
    if(/,\\d{1,2}$/.test(t)){t=t.replace(/\\./g,'').replace(',','.');}else if(/\\.\\d{1,2}$/.test(t)&&t.split('.').length===2){}else{t=t.replace(/[.,]/g,'');}
    var v=Number(t);return isFinite(v)&&v>=0?Math.round(v*100):null;}
  var out=document.getElementById('calc-esito');
  function riga(id,titolo,x,chi){var el=out.querySelector('[data-r="'+id+'"]');if(!el)return;
    el.hidden=false;el.className='c-riga '+(x.sopra?'si':'no');
    el.querySelector('.c-tit').textContent=titolo;
    el.querySelector('.c-soglia').textContent='Soglia: '+eur(x.soglia)+' l\\u2019anno';
    el.querySelector('.c-esito').textContent=x.sopra?('Sei sopra la soglia di '+eur(x.differenza)+'.'):('Sei sotto la soglia: mancano '+eur(-x.differenza)+'.');
    el.querySelector('.c-chi').textContent=chi;}
  function calcola(ev){if(ev)ev.preventDefault();
    var coniuge=f.coniuge.checked,figli=Math.max(0,Math.min(20,parseInt(f.figli.value,10)||0));
    var reddito=leggiEuro(f.reddito.value),err=f.querySelector('[data-errore]');
    if(reddito===null){err.hidden=false;out.hidden=true;return;}
    err.hidden=true;out.hidden=false;
    var r=calcolaRedditi(coniuge,figli,reddito);
    riga('cittadinanza','Cittadinanza italiana per residenza',r.cittadinanza,'Decide la Prefettura: guarda il reddito imponibile IRPEF degli ultimi 3 anni.');
    riga('carta_solo','Carta di soggiorno (permesso UE di lungo periodo), solo per te',r.carta_solo,'Decide la Questura.');
    var fam=out.querySelector('[data-r="carta_famiglia"]');
    if(r.familiari>0){riga('carta_famiglia','Carta di soggiorno anche per '+(r.familiari===1?'1 familiare':r.familiari+' familiari'),r.carta_famiglia,'Decide la Questura.');}else{fam.hidden=true;}
    out.querySelector('[data-quattordici]').hidden=figli<2;
  }
  f.addEventListener('submit',calcola);
  f.addEventListener('change',function(){if(f.reddito.value)calcola();});
})();"""


def pagina_redditi():
    """Redditi minimi per stranieri: cittadinanza per residenza (soglie del Ministero) e carta di soggiorno (assegno sociale), con calcolatore.
    Il ricongiungimento ha la sua pagina: qui solo il collegamento. Nessun riquadro «Preparati»: la pagina non riguarda l'esame."""
    c, ca = REDDITI["cittadinanza"], REDDITI["carta_soggiorno"]
    F = {**c["fonti"], **ca["fonti"]}
    a = RICONG["assegno_sociale"]
    anno = RICONG["anno"]
    solo, con, fig = cent(c["solo"]), cent(c["con_coniuge"]), cent(c["per_figlio"])
    annuo = cent(a["annuo"])
    meta = annuo // 2
    data_v = data_breve(min(f["verificato_il"] for f in F.values()))

    def fonte(*chiavi, extra=""):
        link = " · ".join(f'<a href="{escape(F[k]["url"])}" rel="noopener">{escape(F[k]["breve"])}</a>' for k in chiavi)
        return f'<div class="fonte">{ic("doc")}<span>Fonte: {link}{extra} · controllato il {data_breve(max(F[k]["verificato_il"] for k in chiavi))}</span></div>'

    fonte_inps = (f' · assegno sociale {anno}: <a href="{escape(a["url"])}" rel="noopener">INPS, circolare n. 153 del 19/12/2025</a> '
                  f'(<a href="{escape(a["url_allegato"])}" rel="noopener">tabella A</a>)')
    # tabella cittadinanza: 0-4 figli, da solo / con coniuge (stessi numeri del PDF della Prefettura, controllati in redditi.py)
    righe_c = "".join(
        f'<tr><td><strong>{n} {"figlio" if n == 1 else "figli"} a carico</strong></td>'
        f'<td data-l="Senza coniuge">{euro_c(calcola_redditi(False, n, 0)["cittadinanza"]["soglia"])}</td>'
        f'<td data-l="Con coniuge a carico">{euro_c(calcola_redditi(True, n, 0)["cittadinanza"]["soglia"])}</td></tr>' for n in range(0, 5))
    tab_c = (f'<div class="tab-wrap rc-tab"><table class="conf"><caption class="small">Reddito imponibile minimo all\'anno per la cittadinanza per residenza</caption>'
             '<thead><tr><th scope="col">Figli (o altri familiari) a carico</th><th scope="col">Senza coniuge</th><th scope="col">Con coniuge a carico</th></tr></thead>'
             f'<tbody>{righe_c}</tbody></table></div>')
    righe_k = "".join(
        f'<tr><td><strong>{"solo per te" if n == 0 else ("te e 1 familiare" if n == 1 else f"te e {n} familiari")}</strong></td>'
        f'<td data-l="Persone">{n + 1} {"persona" if n == 0 else "persone"}</td><td data-l="All\'anno"><strong>{euro_c(annuo + meta * n)}</strong></td>'
        f'<td data-l="Al mese, su 12">{euro_c(round((annuo + meta * n) / 12))}</td></tr>' for n in range(0, 6))
    tab_k = (f'<div class="tab-wrap rc-tab"><table class="conf"><caption class="small">Reddito minimo {anno} per la carta di soggiorno (permesso UE di lungo periodo)</caption>'
             '<thead><tr><th scope="col">Per chi chiedi la carta</th><th scope="col">Persone</th><th scope="col">Reddito minimo all\'anno</th><th scope="col">Al mese, su 12 mesi</th></tr></thead>'
             f'<tbody>{righe_k}</tbody></table></div>')
    ex3a, ex3b = calcola_redditi(True, 1, 0)["cittadinanza"]["soglia"], calcola_redditi(False, 2, 0)["cittadinanza"]["soglia"]
    ex4a = calcola_redditi(True, 2, 0)["cittadinanza"]["soglia"]
    js_soglie = json.dumps({"solo": solo, "conCon": con, "figlio": fig, "annuo": annuo})
    faq = [
        (f"Qual è il reddito minimo per la cittadinanza italiana nel {anno}?",
         f"Per la cittadinanza per residenza servono almeno {euro_c(solo)} l'anno di reddito imponibile se sei solo, {euro_c(con)} con il coniuge a carico, "
         f"più {euro_c(fig)} per ogni figlio o familiare a carico. Sono le soglie scritte dal Ministero dell'Interno nel Vademecum del 23 aprile 2025; "
         "non cambiano ogni anno."),
        ("Il reddito per la cittadinanza è lordo o netto?",
         "Conta il reddito imponibile IRPEF dichiarato in Italia. Per il modello 730 è il «Reddito imponibile» nel Prospetto di liquidazione, come scrive la Prefettura. "
         "Non è lo stipendio netto in busta paga."),
        ("Quanto reddito serve per la cittadinanza per 3 o 4 persone?",
         f"3 persone: con coniuge e 1 figlio a carico {euro_c(ex3a)}, oppure da solo con 2 figli a carico {euro_c(ex3b)}. "
         f"4 persone (tu, coniuge e 2 figli a carico): {euro_c(ex4a)}. Sono importi all'anno."),
        ("Conta il reddito del coniuge o del convivente?",
         "Sì per il coniuge, la parte unita civilmente e gli altri familiari dell'art. 433 del Codice civile. "
         "Il Vademecum del Ministero dice che non conta il reddito del convivente senza un legame giuridico, anche con figli, né quello del coniuge che vive all'estero. "
         "Conta invece il convivente con un contratto di convivenza."),
        ("Cosa succede se il reddito della cittadinanza è insufficiente in un anno?",
         "Secondo il Vademecum la Prefettura può valutare «in via equitativa» un calo di reddito in un solo anno o seguito da un lavoro stabile. "
         "La domanda con reddito sotto le soglie, invece, può essere rifiutata subito online. Il reddito va mantenuto fino al giuramento."),
        (f"Quanto reddito serve per la carta di soggiorno nel {anno}?",
         f"Almeno l'assegno sociale {anno}: {euro_c(annuo)} l'anno solo per te. Se chiedi la carta anche per i familiari si aggiunge la metà "
         f"({euro_c(meta)}) per ognuno: per 4 persone (tu e 3 familiari) {euro_c(annuo + meta * 3)}. Decide la Questura."),
        ("Le soglie cambiano nel 2027?",
         f"Quelle della cittadinanza no: sono fisse in euro dal 1995. Quelle della carta di soggiorno sì, perché seguono l'assegno sociale, che l'INPS aggiorna ogni gennaio: "
         "aggiorneremo la pagina con il nuovo importo."),
    ]
    faq_html = "".join(domanda(escape(q), escape(t)) for q, t in faq)
    jsonld = {"@context": "https://schema.org"} | faq_jsonld([(escape(q), escape(t)) for q, t in faq])
    lead = (f"Per la cittadinanza italiana per residenza serve un reddito imponibile di almeno {euro_c(solo)} l'anno se sei solo, {euro_c(con)} con il coniuge a carico "
            f"e {euro_c(fig)} in più per ogni figlio a carico: lo scrive il Ministero dell'Interno nel Vademecum del 23 aprile 2025 (letto il {data_v}). "
            f"Per la carta di soggiorno serve almeno l'assegno sociale {anno}, {euro_c(annuo)} l'anno (art. 9 del Testo unico immigrazione).")
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Redditi minimi per stranieri", None))}
<span class="occhiello">{ic("euro")}Con le fonti ufficiali · {data_v}</span>
<h1>Reddito minimo per la cittadinanza italiana e la carta di soggiorno {anno}</h1>
<p class="lead">{escape(lead)}</p>
<div class="risposta">
<div class="slot"><div class="r-et">{ic("scudo")}Cittadinanza (Prefettura)</div>
<div class="r-data">{euro_c(solo)} <small>l'anno</small></div>
<div class="r-cosa">da solo · {euro_c(con)} con coniuge a carico · + {euro_c(fig)} per figlio</div></div>
<div class="slot"><div class="r-et">{ic("doc")}Carta di soggiorno (Questura)</div>
<div class="r-data">{euro_c(annuo)} <small>l'anno</small></div>
<div class="r-cosa">solo per te · + {euro_c(meta)} per ogni familiare</div></div>
<div class="r-piede"><a href="#calcola">Fai il conto con la tua famiglia {ic("freccia")}</a><span>{ic("doc")}Fonti: Ministero dell'Interno, Prefettura, Testo unico, INPS</span></div>
</div>
</section>
{avviso("Questa pagina confronta il tuo reddito con le soglie ufficiali, ma non è una consulenza. <strong>Per la cittadinanza decide la Prefettura, per la carta di soggiorno decide la Questura.</strong> Per il tuo caso chiedi a loro o a un patronato.")}
<section>
<h2 id="calcola">{ic("lista")}Calcola: sei sopra o sotto le soglie?</h2>
<form class="form calc card" id="calc-redditi" novalidate>
<label class="check"><input type="checkbox" name="coniuge"><span>Ho il coniuge (o la parte unita civilmente) fiscalmente a carico</span></label>
<p class="small">Se il coniuge ha un suo reddito e non è a carico, non spuntare la casella: il suo reddito imponibile si somma al tuo nel campo qui sotto (la soglia più alta vale solo «in presenza del coniuge a carico», scrive il Vademecum).</p>
<label>Figli (o altri familiari) a carico<input type="number" name="figli" min="0" max="20" value="0" inputmode="numeric"></label>
<label>Reddito imponibile della famiglia all'anno, in euro<input type="text" name="reddito" inputmode="decimal" placeholder="per esempio 12.500" autocomplete="off"></label>
<button class="btn" type="submit">{ic("euro")}Confronta con le soglie</button>
<p class="errore" data-errore hidden>Scrivi il reddito in euro, per esempio 12.500 o 12500,50.</p>
</form>
<div class="calc-esito" id="calc-esito" aria-live="polite" hidden>
<div data-r="cittadinanza" hidden><div class="c-tit"></div><div class="c-soglia"></div><div class="c-esito"></div><div class="c-chi small"></div></div>
<div data-r="carta_solo" hidden><div class="c-tit"></div><div class="c-soglia"></div><div class="c-esito"></div><div class="c-chi small"></div></div>
<div data-r="carta_famiglia" hidden><div class="c-tit"></div><div class="c-soglia"></div><div class="c-esito"></div><div class="c-chi small"></div></div>
<p class="small" data-quattordici hidden>Con 2 o più figli sotto i 14 anni, per il ricongiungimento la legge chiede almeno {euro_c(annuo * 2)} l'anno: per la carta di soggiorno chiedi alla Questura se vale anche per te.</p>
<p class="small">Il calcolo usa solo le soglie ufficiali. Non sa se il tuo reddito è «imponibile», di quali anni è, né se i documenti vanno bene: <strong>decide la Prefettura (cittadinanza) o la Questura (carta di soggiorno)</strong>.</p>
</div>
<p class="small">Il calcolo resta nel tuo browser: non salviamo nulla.</p>
</section>
<section>
<h2 id="cittadinanza">{ic("scudo")}Cittadinanza per residenza: quanto reddito serve</h2>
<p>Il Ministero dell'Interno usa come soglia i limiti di reddito per l'esenzione dal ticket sanitario dei pensionati: <strong>{euro_c(solo)}</strong> per chi è solo,
<strong>{euro_c(con)}</strong> con il coniuge a carico e <strong>{euro_c(fig)} in più</strong> per ogni figlio o familiare a carico ({escape(c["norma"])}).</p>
{fonte("vademecum", "pdf_prefettura")}
{tab_c}
<p class="small">Per 5 o più figli: aggiungi {euro_c(fig)} per ogni figlio. I numeri della tabella sono gli stessi del PDF della Prefettura.</p>
<h3 id="quale-reddito">Quale reddito conta: lordo o netto?</h3>
<p>Contano <strong>solo i redditi imponibili IRPEF dichiarati in Italia</strong> negli <strong>ultimi 3 anni</strong>; quelli all'estero non contano. Nel modello 730 è il «Reddito imponibile» del Prospetto di liquidazione;
nel modello Redditi PF e nella Certificazione Unica la Prefettura spiega quali righe sommare. Nella domanda si scrivono i codici ricevuta delle dichiarazioni.</p>
{fonte("pdf_prefettura", "vademecum")}
<h3 id="famiglia">Il reddito della famiglia</h3>
<p>Si può sommare il reddito dei familiari dell'art. 433 del Codice civile che sono nello stato di famiglia: coniuge (o parte unita civilmente, o convivente con contratto scritto di convivenza), figli, genitori, generi e nuore, suoceri, fratelli e sorelle.
<strong>Non contano</strong>, secondo il Vademecum: il convivente senza legame giuridico (anche con figli in comune), il patrigno o la matrigna, il coniuge che vive all'estero.</p>
{fonte("vademecum", "pdf_prefettura")}
<h3 id="non-conta">Cosa non conta come reddito</h3>
<ul>
<li>il reddito o la pensione di cittadinanza;</li>
<li>i soldi sul conto corrente;</li>
<li>la pensione presa e tassata all'estero;</li>
<li>la disoccupazione (NASpI), anche se è tassata.</li>
</ul>
<p>Contano invece, tra gli altri: lavoro, pensioni italiane (anche di invalidità), rendite INAIL continuative, redditi della parte unita civilmente.</p>
{fonte("vademecum")}
<h3 id="anni">Se un anno è andato male</h3>
<p>Se il reddito scende in un solo anno, o poi arriva un lavoro stabile, il Vademecum dice che la Prefettura può valutare il calo «in via equitativa». Ma se il reddito dichiarato è sotto le soglie la domanda può essere <strong>rifiutata subito online</strong>,
e il reddito va <strong>mantenuto fino al giuramento</strong>: la Prefettura lo ricontrolla prima del decreto.</p>
{fonte("vademecum", "pdf_prefettura")}
</section>
<section>
<h2 id="carta-di-soggiorno">{ic("doc")}Carta di soggiorno (permesso UE di lungo periodo): quanto reddito serve</h2>
<p>La legge chiede almeno <strong>5 anni</strong> di permesso di soggiorno e un reddito <strong>non inferiore all'assegno sociale</strong>: nel {anno} sono <strong>{euro_c(annuo)} l'anno</strong>.
Se chiedi la carta anche per i familiari, il reddito deve seguire le regole del ricongiungimento: assegno sociale <strong>+ {euro_c(meta)} per ogni familiare</strong>. Serve anche un alloggio idoneo.</p>
{fonte("tu9", extra=fonte_inps)}
{tab_k}
<p class="small">«Al mese» è solo un aiuto per confrontare: la legge parla di reddito annuo. Quali documenti e quale reddito valgono lo decide la Questura. Per la carta serve anche il test di italiano A2, con alcune esenzioni: <a href="../esonero-test-italiano/">chi è esonerato</a>. <a href="../carta-di-soggiorno/">Requisiti, documenti e costi della carta di soggiorno</a>.</p>
</section>
<section>
<h2 id="altre-guide">{ic("pin")}Dopo il reddito</h2>
<div class="griglia link3"><a href="../cittadinanza/">{ic("edificio")}<span>Domanda di cittadinanza, prefettura per prefettura<small>ufficio, contatti, contributo di 250 €</small></span></a>
<a href="../esonero-test-italiano/">{ic("scudo")}<span>Chi è esonerato dal B1 e dal test A2<small>con le fonti</small></span></a></div>
</section>
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<div class="due">
<section>
<h2 id="esame">{ic("cal")}E l'esame di italiano?</h2>
<p>Per la cittadinanza per residenza serve anche un certificato di italiano almeno B1 (con alcune esenzioni). Trovi <a href="../#date">tutte le date d'esame</a>, le <a href="../#citta">sedi per città</a>
e <a href="../cittadinanza/">come si presenta la domanda nella tua Prefettura</a>.</p>
</section>
<aside>{modulo()}</aside>
</div>
<script>{JS_REDDITI % js_soglie}</script>"""
    titolo = titolo_pagina(f"Reddito minimo cittadinanza italiana {anno}: tabella e calcolo",
                           f"Reddito minimo cittadinanza {anno}: tabella e calcolo")
    descr = descrizione_pagina(
        f"Reddito minimo per la cittadinanza italiana {anno}: {euro_c(solo)} da solo, {euro_c(con)} con coniuge, + {euro_c(fig)} per figlio. "
        f"Carta di soggiorno: {euro_c(annuo)}. Calcolatore.",
        f"Reddito minimo cittadinanza {anno}: {euro_c(solo)} da solo, {euro_c(con)} con coniuge, + {euro_c(fig)} per figlio. Carta di soggiorno {euro_c(annuo)}.")
    pagina("reddito-minimo-cittadinanza/index.html", titolo, descr, corpo, jsonld)


# ---------------------------------------------------------------- domanda di cittadinanza, prefettura per prefettura (dal 31/10/2026)
PREF = {r["slug"]: r for r in json.loads((DATI / "prefetture.json").read_text(encoding="utf-8"))["prefetture"]}  # raccolta/prefetture.py
for _r in PREF.values():
    for _a in _r.get("allegati", []):
        _a["titolo"] = ripulisci_testo(_a["titolo"])
PREF_LOC = json.loads((DATI / "prefetture_locali.json").read_text(encoding="utf-8"))  # punti locali scelti a mano, con la frase esatta
CITT = json.loads((DATI / "cittadinanza.json").read_text(encoding="utf-8"))  # dati nazionali (Ministero), con fonti
SIGLE = {"agrigento": "ag", "alessandria": "al", "ancona": "an", "aosta": "ao", "arezzo": "ar", "ascoli-piceno": "ap", "asti": "at", "avellino": "av",
         "bari": "ba", "barletta-andria-trani": "bt", "belluno": "bl", "benevento": "bn", "bergamo": "bg", "biella": "bi", "bologna": "bo", "bolzano": "bz",
         "brescia": "bs", "brindisi": "br", "cagliari": "ca", "caltanissetta": "cl", "campobasso": "cb", "caserta": "ce", "catania": "ct", "catanzaro": "cz",
         "chieti": "ch", "como": "co", "cosenza": "cs", "cremona": "cr", "crotone": "kr", "cuneo": "cn", "enna": "en", "fermo": "fm", "ferrara": "fe",
         "firenze": "fi", "foggia": "fg", "forli-cesena": "fc", "frosinone": "fr", "genova": "ge", "gorizia": "go", "grosseto": "gr", "imperia": "im",
         "isernia": "is", "laquila": "aq", "latina": "lt", "lecce": "le", "lecco": "lc", "livorno": "li", "lodi": "lo", "lucca": "lu", "macerata": "mc",
         "mantova": "mn", "massa-carrara": "ms", "matera": "mt", "messina": "me", "milano": "mi", "modena": "mo", "monza-e-brianza": "mb", "napoli": "na",
         "novara": "no", "nuoro": "nu", "oristano": "or", "padova": "pd", "palermo": "pa", "parma": "pr", "pavia": "pv", "perugia": "pg", "pesaro-urbino": "pu",
         "pescara": "pe", "piacenza": "pc", "pisa": "pi", "pistoia": "pt", "pordenone": "pn", "potenza": "pz", "prato": "po", "ragusa": "rg", "ravenna": "ra",
         "reggio-calabria": "rc", "reggio-emilia": "re", "rieti": "ri", "rimini": "rn", "roma": "rm", "rovigo": "ro", "salerno": "sa", "sassari": "ss",
         "savona": "sv", "siena": "si", "siracusa": "sr", "sondrio": "so", "spezia": "sp", "taranto": "ta", "teramo": "te", "terni": "tr", "torino": "to",
         "trapani": "tp", "trento": "tn", "treviso": "tv", "trieste": "ts", "udine": "ud", "varese": "va", "venezia": "ve", "verbano-cusio-ossola": "vb",
         "vercelli": "vc", "verona": "vr", "vibo-valentia": "vv", "vicenza": "vi", "viterbo": "vt"}
URL_PREF = {"laquila": "l-aquila", "spezia": "la-spezia"}  # indirizzo della nostra pagina, se diverso dallo slug del Ministero
PROV_PREF = {"Monza e della Brianza": "monza-e-brianza", "Reggio nell'Emilia": "reggio-emilia", "Pesaro e Urbino": "pesaro-urbino",
             "La Spezia": "spezia", "L'Aquila": "laquila"}


def pref_url(sl):
    return URL_PREF.get(sl, sl)


def pref_di(provincia):
    """Slug della prefettura per la provincia scritta in citta.json/sedi.json ("Bolzano/Bozen" → "bolzano")."""
    sl = PROV_PREF.get(provincia, slug(provincia))
    return sl if sl in PREF else None


def pref_pratica(sl):
    """Prefettura che tratta davvero la pratica di cittadinanza. Di regola è quella della provincia; se la sua pagina scrive che la
    materia la tratta un'altra (dati/prefetture_locali.json, 'istruttoria_altrove': Monza e della Brianza → Milano), è quell'altra."""
    return PREF_LOC.get("istruttoria_altrove", {}).get(sl, {}).get("prefettura", sl)


def nota_istruttoria(sl, corta=False):
    """Frase con la fonte per le province di 'istruttoria_altrove'; vuota per tutte le altre."""
    a = PREF_LOC.get("istruttoria_altrove", {}).get(sl)
    if not a:
        return ""
    qui, la = PREF[sl]["nome"], PREF[a["prefettura"]]["nome"]
    if corta:
        return f" La Prefettura {di_(qui)} scrive sulla sua pagina che la materia la tratta la Prefettura {di_(la)}; a lei resta {a['resta']}."
    return (f'<p><strong>Perché {la} e non {qui}:</strong> la Prefettura {di_(qui)} scrive sulla sua <a href="{escape(a["url"])}" rel="noopener">pagina «Cittadinanza»</a> '
            f'(letta il {data_breve(a["letta_il"])}) che la materia la tratta la Prefettura {di_(la)}. Alla Prefettura {di_(qui)} resta {a["resta"]}.</p>')


def controlla_istruttoria_altrove():
    for sl, a in PREF_LOC.get("istruttoria_altrove", {}).items():
        if sl not in PREF or a.get("prefettura") not in PREF or a["prefettura"] == sl:
            raise SystemExit(f"prefetture_locali.json, istruttoria_altrove/{sl}: prefettura sconosciuta")
        if not a.get("url", "").startswith("https://") or not a.get("letta_il") or not a.get("citazioni") or not a.get("resta"):
            raise SystemExit(f"prefetture_locali.json, istruttoria_altrove/{sl}: servono url, letta_il, resta e citazioni")
        if not any(PREF[a["prefettura"]]["nome"] in c for c in a["citazioni"]):
            raise SystemExit(f"prefetture_locali.json, istruttoria_altrove/{sl}: nessuna citazione nomina la Prefettura {di_(PREF[a['prefettura']]['nome'])}")


def ha_pagina_pref(sl):
    return sl in PREF_LOC["prefetture"] and len(punti_validi(sl)) >= 2  # 21/12/2026: senza i punti scaduti


def caselle_proprie(sl):
    """Caselle scritte sulla pagina della Prefettura che sono sue (nome o sigla della provincia nell'indirizzo): niente caselle di altre prefetture
    copiate per errore, niente caselle del Ministero (quelle nazionali sono nella pagina indice)."""
    r = PREF[sl]
    nome = re.sub(r"[^a-z]", "", norma_luogo(r["nome"]))
    tutte = [m for v in r.get("rubrica", {}).values() for m in re.findall(r"[\w.+-]+@[\w.-]+", v)] + r.get("email_testo", [])
    proprie = []
    for m in dict.fromkeys(x.lower() for x in tutte):
        loc = m.split("@")[0].replace("_", "").replace("-", "").replace(".", "")
        if "pecdlci" in m or loc.startswith(("depenalizzazione", "sanzioni", "patenti", "elettorale", "antimafia", "contenzioso")):
            continue  # caselle del Ministero o di altri uffici della Prefettura (non la cittadinanza)
        if nome[:6] in loc or loc.endswith("pref" + SIGLE[sl]) or loc.endswith("comgov" + SIGLE[sl]):
            proprie.append(m)
    return proprie


def data_it(testo):
    """«Martedì 22 Settembre 2026, ore 08:50» → «22 settembre 2026» (vuoto se non si legge)."""
    m = re.search(r"(\d{1,2}) (\w+) (\d{4})", testo or "")
    if not m or m.group(2).lower() not in MESI:
        return ""
    return f"{int(m.group(1))} {m.group(2).lower()} {m.group(3)}"


def fonte_citt(*chiavi):
    F = CITT["fonti"]
    link = " · ".join(f'<a href="{escape(F[k]["url"])}" rel="noopener">{escape(F[k]["nome"])}</a>' for k in chiavi)
    return f'<div class="fonte">{ic("doc")}<span>Fonte: {link} · controllato il {data_breve(max(F[k]["verificato_il"] for k in chiavi))}</span></div>'


def come_domanda(rel):
    """Come si presenta la domanda, in breve (dati nazionali del Ministero): uguale per tutte le prefetture, quindi corto e con link all'indice."""
    F = CITT["fonti"]
    return f"""<ol class="passi">
<li><div><strong>Domanda solo online</strong>, sul <a href="{escape(F["portale"]["url"])}" rel="noopener">Portale Servizi del Ministero dell'Interno</a> (ALI Cittadinanza), con <strong>SPID o CIE</strong>.</div></li>
<li><div><strong>Documenti da allegare</strong>: documento di riconoscimento, atto di nascita e certificato penale del Paese di origine, certificato di italiano almeno <a href="{rel}#date">B1</a> (salvo <a href="{rel}esonero-test-italiano/">esoneri</a>), ricevuta del contributo, estremi della marca da bollo telematica.</div></li>
<li><div><strong>Contributo di {CITT["contributo_eur"]} €</strong>: si allega la ricevuta del pagamento.</div></li>
<li><div><strong>Reddito</strong>: servono almeno le <a href="{rel}reddito-minimo-cittadinanza/">soglie del Ministero</a> negli ultimi 3 anni (per residenza).</div></li>
<li><div><strong>Dopo l'invio</strong>: la pratica ha un numero K10; lo stato si vede online con le stesse credenziali. <a href="{rel}pratica-cittadinanza/">Stato della pratica, decreto e giuramento</a> · <a href="{rel}cittadinanza-per-matrimonio/">domanda per matrimonio</a>.</div></li>
</ol>
{fonte_citt("domanda", "consulta")}"""


# Indirizzi scritti dalle Prefetture che il 31/10/2026 non rispondevano dal server (nessuna risposta, non un rifiuto):
# si mostrano come testo, non come link. Ricontrollare e togliere da qui quando rispondono.
NON_RAGGIUNGIBILI = {"http://www.utgvenezia.it/booking/", "https://prenotazioni.utgroma.it/"}
TIPI_CONTATTO = {"email": ("mail", "Email"), "pec": ("mail", "PEC"), "telefono": ("tel", "Telefono"), "orari": ("orologio", "Orari"),
                 "ricevimento": ("orologio", "Ricevimento"), "indirizzo": ("pin", "Indirizzo"), "prenotazione": ("cal", "Prenotazione")}


def contatti_di(sl):
    """[(tipo, valore, nota)]: scelti a mano (con la frase esatta) se ci sono, altrimenti i campi d'ufficio raccolti dalla pagina."""
    loc = PREF_LOC["prefetture"].get(sl, {})
    if loc.get("contatti"):
        return [(c["tipo"], c["valore"], c.get("nota", "")) for c in loc["contatti"]]
    rub = PREF[sl].get("rubrica", {})
    out = [(t, rub[k], "") for k, t in (("Ricevimento", "ricevimento"), ("Orari", "orari"), ("Telefoni", "telefono"), ("Telefono", "telefono"),
                                         ("Ubicazione", "indirizzo"))
           if rub.get(k) and rub[k].strip().lower() not in ("orario", "orari")]  # «Ricevimento: Orario» è solo un'etichetta della pagina
    return out + [("pec" if "pec" in m.split("@")[1] else "email", m, "") for m in caselle_proprie(sl)]


def contatti_pref(sl):
    html_r = []
    for tipo, val, nota in contatti_di(sl):
        icona, et = TIPI_CONTATTO[tipo]
        if tipo in ("email", "pec"):
            v = f'<a href="mailto:{escape(val)}">{escape(val)}</a>'
        elif tipo == "prenotazione" and val.startswith("http") and val not in NON_RAGGIUNGIBILI:
            v = f'<a href="{escape(val)}" rel="noopener">{escape(val)}</a>'
        else:
            v = escape(val)
        html_r.append(f'<li>{ic(icona)}<span><b>{et}:</b> {v}{f" <span class=small>({escape(nota)})</span>" if nota else ""}</span></li>')
    return "".join(html_r)


def nome_file(t):
    t = re.sub(r"\.(pdf|docx?|rtf|odt)$", "", t.strip(), flags=re.I).replace("_", " ").replace("-", " ").strip()
    return (t[:1].upper() + t[1:]) if t else "Allegato"


def citta_della_pref(sl):
    return [c for c in citta if pref_di(c["provincia"]) == sl]


def ancora_pref(sl):
    """Ancora della Prefettura nella pagina /cittadinanza/ (14/12/2026): il blocco «cosa scrive la Prefettura» se c'è, altrimenti la riga dell'elenco."""
    return f"prefettura-{pref_url(sl)}" if ha_pagina_pref(sl) else pref_url(sl)


def blocco_prefettura(sl):
    """Blocco di una Prefettura dentro /cittadinanza/ (14/12/2026: prima era una pagina a sé, /cittadinanza/<slug>/, ora rinviata qui con un 301).
    Solo quello che la Prefettura scrive sulla sua pagina: contatti, punti locali con la frase citata, moduli, domande scelte a mano.
    Come si presenta la domanda è scritto una volta sola, in cima alla pagina."""
    r, loc = PREF[sl], PREF_LOC["prefetture"][sl]
    nome = r["nome"]
    di = f"di {nome}"
    agg = data_it(r.get("ultimo_aggiornamento", ""))
    letto = data_breve(r["letto_il"])
    url = r["url"]
    fonte_pref = (f'<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(url)}" rel="noopener">Prefettura {escape(di)}, pagina «Cittadinanza»</a>'
                  f'{f" (aggiornata il {agg})" if agg else ""} · letta il {letto}</span></div>')
    punti = []
    for pnt in loc["punti"]:
        if punto_scaduto(pnt):  # 21/12/2026: date o termini già passati (vedi punto_scaduto)
            print(f"AVVISO: Prefettura {di}, punto «{pnt['titolo'][:50]}»: date già passate, non esce. Rileggi la pagina e aggiorna dati/prefetture_locali.json.")
            continue
        u = pnt.get("url") or url
        nome_fonte = pnt.get("fonte") or "pagina «Cittadinanza»"
        cit = "".join(f'<p class="citaz">«{escape(c)}»</p>' for c in pnt["citazioni"][:1])
        via = f' data-via="{pnt["fino_al"]}"' if pnt.get("fino_al") else ""
        # 29/12/2026 (pacchetto finale, audit punto 3): la riga «Fonte … letta il …» sotto ogni punto ripeteva la fonte del blocco. Resta
        # solo quando il punto viene da un'altra pagina della Prefettura (con il suo link); la data di lettura è una, nella fonte del blocco.
        altra_f = (f'<div class="fonte">{ic("doc")}<span>Fonte: <a href="{escape(u)}" rel="noopener">Prefettura {escape(di)}, {escape(nome_fonte)}</a></span></div>'
                   if u != url else "")
        punti.append(f'<div class="fatto"{via}><div class="f-et">{ic(pnt.get("icona", "info"))}<span>{escape(pnt["titolo"])}</span></div><p>{pnt["testo"]}</p>{cit}'
                     f'{altra_f}</div>')
    allegati = "".join(f'<li>{ic("doc")}<a href="{escape(a["url"])}" rel="noopener">{escape(nome_file(a["titolo"]))}</a></li>'
                       for a in r.get("allegati", []) if a["titolo"].strip() and a.get("stato") == 200)  # solo i file che rispondono 200
    cc = [c for c in citta_della_pref(sl) if citta_indicizzata(c)]
    sedi_prov = [s for s in sedi if pref_di(s["provincia"]) == sl]
    if sedi_prov:
        dove = (", ".join(f'<a href="../citta/{c["slug"]}/">esame B1 {a_(c)}</a>' for c in cc) if cc else
                f'<a href="../sedi/#{ancora_sedi(sedi_prov[0]["provincia"])}">le sedi della provincia, con indirizzi e contatti</a>')
        esame = f"<p>In provincia {escape(di)} ci sono <strong>{n_sedi(len(sedi_prov))}</strong> dove fare l'esame B1 per la cittadinanza: {dove}.</p>"
    else:
        esame = ""
    contatti = contatti_pref(sl)
    faq_html = "".join(domanda(escape(q), escape(a)) for q, a in (tuple(x) for x in loc.get("faq", [])))
    return f"""<article class="pref-blocco" id="{ancora_pref(sl)}">
<h3>{ic("edificio")}Prefettura {escape(di)}</h3>
<p>Secondo la <a href="{escape(url)}" rel="noopener">pagina «Cittadinanza» della Prefettura {escape(di)}</a>, {loc["lead"]}</p>
{f'<ul class="uff">{contatti}</ul>' if contatti else f'<p>La pagina della Prefettura non indica contatti specifici dell\'ufficio: usa la <a href="{escape(url)}" rel="noopener">pagina ufficiale</a>.</p>'}
{f'<p class="small">{loc["nota_contatti"]}</p>' if loc.get("nota_contatti") else ""}
{fonte_pref}
<div class="fatti locali">{"".join(punti)}</div>
{f'<details><summary>Moduli e documenti sulla pagina della Prefettura {escape(di)}{ic("giu")}</summary><ul class="uff">{allegati}</ul></details>' if allegati else ""}
{faq_html}
{esame}
<p class="small"><a href="#locali">Torna all'elenco delle Prefetture con informazioni locali</a></p>
</article>"""


def pagina_cittadinanza(prossime):
    """Indice /cittadinanza/: come si fa la domanda (dati nazionali con fonte) e le 106 prefetture per regione, con i contatti scritti
    da ognuna (solo caselle d'ufficio della Prefettura stessa) e il link alla pagina locale dove c'è qualcosa di locale da dire."""
    F, po = CITT["fonti"], CITT["polo_orienta"]
    letto = data_breve(max(f["verificato_il"] for f in F.values()))
    regioni = {}
    for sl, r in sorted(PREF.items(), key=lambda x: x[1]["nome"]):
        regioni.setdefault(r["regione"], []).append(sl)
    blocchi = []
    for reg in sorted(regioni):
        righe = []
        for sl in regioni[reg]:
            r = PREF[sl]
            nome = escape(r["nome"])
            cella_nome = (f'<a href="#{ancora_pref(sl)}"><strong>{nome}</strong></a>' if ha_pagina_pref(sl) else f"<strong>{nome}</strong>")
            if r["stato"] == 200:
                cc = contatti_di(sl)  # scelti a mano se ci sono, altrimenti i campi d'ufficio della pagina
                mail = "<br>".join(f'<a href="mailto:{escape(v)}">{escape(v)}</a>' for t, v, _ in cc if t in ("email", "pec")) or '<span class="small">non indicata</span>'
                quando = "<br>".join(escape(v) for t, v, _ in cc if t in ("orari", "ricevimento")) or '<span class="small">non indicato</span>'
                agg = data_it(r.get("ultimo_aggiornamento", ""))
                uff = f'<a href="{escape(r["url"])}" rel="noopener">pagina ufficiale</a>{f"<br><span class=small>{agg}</span>" if agg else ""}'
            else:
                mail, quando = '<span class="small">–</span>', '<span class="small">–</span>'
                uff = f'<a href="https://prefettura.interno.gov.it/it/prefetture" rel="noopener">elenco delle Prefetture</a><br><span class="small">pagina Cittadinanza non raggiungibile il {data_breve(r["letto_il"])}</span>'
            loc = f'<a href="#{ancora_pref(sl)}">Cosa scrive la Prefettura</a>' if ha_pagina_pref(sl) else '<span class="small">nulla di locale in più</span>'
            if pref_pratica(sl) != sl:  # 14/12/2026: la pagina di questa Prefettura dice che la pratica la tratta un'altra
                loc = (f'<span class="small">la pagina ufficiale scrive che la materia la tratta la</span> '
                       f'<a href="#{ancora_pref(pref_pratica(sl))}">Prefettura {di_(PREF[pref_pratica(sl)]["nome"])}</a>')
            righe.append(f'<tr id="{pref_url(sl)}"><td>{cella_nome}</td><td data-l="Email e PEC">{mail}</td><td data-l="Ricevimento">{quando}</td>'
                         f'<td data-l="Fonte e sua data">{uff}</td><td data-l="Qui">{loc}</td></tr>')
        blocchi.append(f'<h3 id="{slug(reg)}">{escape(reg)}</h3><div class="tab-wrap rc-tab pref-tab"><table class="conf">'
                       '<thead><tr><th scope="col">Prefettura</th><th scope="col">Email e PEC dell\'ufficio</th><th scope="col">Ricevimento</th><th scope="col">Fonte (data di aggiornamento scritta sulla pagina)</th><th scope="col">Qui</th></tr></thead>'
                       f'<tbody>{"".join(righe)}</tbody></table></div>')
    con_pagina = [sl for sl in PREF if ha_pagina_pref(sl)]
    lette = sum(1 for r in PREF.values() if r["stato"] == 200)
    griglia = "".join(f'<a href="#{ancora_pref(sl)}">{ic("edificio")}<span>{escape(PREF[sl]["nome"])}<small>Prefettura, cittadinanza</small></span></a>'
                      for sl in sorted(con_pagina, key=lambda x: PREF[x]["nome"]))
    faq = [
        ("Dove si presenta la domanda di cittadinanza italiana?",
         "Solo online, sul Portale Servizi del Ministero dell'Interno (ALI Cittadinanza), con SPID o CIE. La domanda poi la segue la Prefettura della provincia dove abiti."),
        ("Quanto costa la domanda di cittadinanza?",
         f"Il contributo è di {CITT['contributo_eur']} €: nella domanda si allega la ricevuta del pagamento. Servono anche gli estremi della marca da bollo telematica."),
        ("Quanto tempo ci vuole per la cittadinanza?",
         "Per le domande dal 20 dicembre 2020 la legge (art. 9-ter della legge 91/1992) fissa il termine in 24 mesi, prorogabili fino al massimo di 36 mesi dalla data della domanda, "
         "come scrive anche il Dipartimento per le libertà civili e l'immigrazione. È un termine di legge, non una previsione sulla tua pratica."),
        ("Come controllo lo stato della mia pratica di cittadinanza?",
         "Online, nel servizio del Ministero, con le stesse credenziali usate per la domanda. C'è anche il contact center Polo Orienta: "
         f"{po['telefono']}, {po['giorni']}, con il numero K10 della domanda."),
        ("Qual è la PEC per la cittadinanza?",
         f"Il Ministero indica {CITT['pec_ministero']}, con il numero della pratica (K10) nell'oggetto. Molte Prefetture indicano anche una loro PEC: la trovi nell'elenco qui sotto."),
        ("Serve l'esame B1 per la cittadinanza?",
         "Sì, per residenza e per matrimonio serve un certificato di italiano almeno B1, salvo alcuni esoneri (per esempio chi ha il permesso UE di lungo periodo o un titolo di studio italiano)."),
    ]
    faq_html = "".join(domanda(escape(q), escape(t)) for q, t in faq)
    jsonld = {"@context": "https://schema.org"} | faq_jsonld([(escape(q), escape(t)) for q, t in faq])
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Domanda di cittadinanza", None))}
<span class="occhiello">{ic("edificio")}Dopo l'esame B1 · fonti lette il {letto}</span>
<h1>Domanda di cittadinanza italiana, prefettura per prefettura</h1>
<p class="lead">La domanda di cittadinanza si manda solo online, sul Portale Servizi del Ministero dell'Interno con SPID o CIE, e costa {CITT["contributo_eur"]} € di contributo: lo scrive il Ministero dell'Interno (pagina letta il {letto}).
Qui sotto, per ognuna delle {len(PREF)} Prefetture, i contatti dell'ufficio cittadinanza scritti sulla sua pagina ufficiale.</p>
<p class="pref-vai"><strong>Vai alla Prefettura di</strong> {" · ".join(f'<a href="#{ancora_pref(sl)}">{escape(PREF[sl]["nome"])}</a>' for sl in sorted(con_pagina, key=lambda x: PREF[x]["nome"]))} · <a href="#elenco">tutte le {len(PREF)}</a></p>
<style>.pref-vai{{font-size:.95rem;line-height:2}}.pref-vai a{{white-space:nowrap}}</style>
<div class="risposta">
<div class="slot"><div class="r-et">{ic("web")}Dove</div><div class="r-data">Online <small>SPID o CIE</small></div><div class="r-cosa">Portale Servizi del Ministero dell'Interno</div></div>
<div class="slot"><div class="r-et">{ic("euro")}Quanto costa</div><div class="r-data">{CITT["contributo_eur"]} € <small>contributo</small></div><div class="r-cosa">più la marca da bollo telematica</div></div>
<div class="r-piede"><a href="#elenco">Trova la tua Prefettura {ic("freccia")}</a><span>{ic("doc")}Fonti: Ministero dell'Interno e Prefetture</span></div>
</div>
</section>
{avviso("Questo sito non è del Ministero né delle Prefetture e non dà consulenza sulla pratica. <strong>Decide la Prefettura.</strong> Per il tuo caso scrivi all'ufficio cittadinanza o chiedi a un patronato.")}
<section>
<h2 id="come">{ic("lista")}Come si presenta la domanda</h2>
{come_domanda("../")}
<p>Prima di inviarla controlla il <a href="../reddito-minimo-cittadinanza/">reddito minimo</a> (con il calcolatore) e il <a href="../#date">certificato B1</a>.</p>
</section>
<section>
<h2 id="dopo">{ic("orologio")}Dopo la domanda: tempi e stato della pratica</h2>
<ul>
<li><strong>Tempi:</strong> per le domande dal 20 dicembre 2020 la legge fissa il termine in <strong>24 mesi, prorogabili fino al massimo di 36</strong> dalla data di presentazione della domanda (<a href="{escape(F["legge"]["url"])}" rel="noopener">art. 9-ter della legge 91/1992</a>). È un termine di legge, non una previsione: la durata reale della tua pratica può essere diversa.</li>
<li><strong>Stato della pratica:</strong> si vede online, con le stesse credenziali usate per la domanda.</li>
<li><strong>Comunicazioni:</strong> il Ministero indica la PEC <a href="mailto:{CITT["pec_ministero"]}">{CITT["pec_ministero"]}</a>, una sola domanda per messaggio, con il numero K10 nell'oggetto; allegati in PDF, TIFF o JPEG fino a 5 MB l'uno e 15 MB in tutto.</li>
<li><strong>Polo Orienta</strong> (contact center del Ministero): tel. {po["telefono"]}, {po["giorni"]}, PEC <a href="mailto:{po["pec"]}">{po["pec"]}</a>. Tieni pronto il numero K10 e un documento.</li>
</ul>
{fonte_citt("legge", "residenza", "domanda", "consulta")}
</section>
<section>
<h2 id="elenco">{ic("pin")}Le {len(PREF)} Prefetture: contatti dell'ufficio cittadinanza</h2>
<p>Email e PEC sono quelle che ogni Prefettura scrive sulla sua pagina «Cittadinanza» ({lette} pagine lette il {data_breve(max(r["letto_il"] for r in PREF.values()))}); mostriamo solo le caselle d'ufficio della Prefettura stessa. «Non indicata»: la pagina non la scrive, usa il link alla pagina ufficiale.</p>
<div class="altre">{"".join(f'<a href="#{slug(r)}">{escape(r)}</a>' for r in sorted(regioni))}</div>
{"".join(blocchi)}
{fonte_citt("elenco")}
</section>
<section>
<h2 id="locali">{ic("edificio")}Cosa scrivono {len(con_pagina)} Prefetture sulla loro pagina</h2>
<p>Per queste {len(con_pagina)} Prefetture abbiamo letto la pagina «Cittadinanza» e riportato quello che scrivono di loro: contatti, orari, avvisi, regole sui documenti.
Ogni punto ha la frase della Prefettura tra virgolette, il link alla fonte e il giorno della lettura. Quello che vale in tutta Italia è scritto una volta sola, <a href="#come">in cima alla pagina</a>.</p>
<div class="griglia">{griglia}</div>
<style>.pref-blocco{{margin:26px 0 0;padding-top:18px;border-top:2px solid var(--line-2);min-width:0}}.pref-blocco h3{{margin-top:0}}</style>
{"".join(blocco_prefettura(sl) for sl in sorted(con_pagina, key=lambda x: PREF[x]["nome"]))}
</section>
<section>
<h2>{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<div class="due">
<section>
<h2 id="esame">{ic("cal")}Non hai ancora il B1?</h2>
<p>Trovi <a href="../#date">tutte le date d'esame</a>, le <a href="../#citta">sedi per città</a>, <a href="../costo/">quanto costa</a> e <a href="../esonero-test-italiano/">chi è esonerato</a>.</p>
</section>
<aside>{modulo()}</aside>
</div>
{riquadro_preparati("../")}"""
    titolo = titolo_pagina("Domanda di cittadinanza: prefettura per prefettura, contatti",
                           "Domanda di cittadinanza: le 106 prefetture e i contatti")
    descr = descrizione_pagina(f"Domanda di cittadinanza italiana: online con SPID, contributo di {CITT['contributo_eur']} €, termine di legge 24-36 mesi. "
                               "Email e PEC dell'ufficio cittadinanza di ogni Prefettura.",
                               f"Domanda di cittadinanza: online con SPID, contributo di {CITT['contributo_eur']} €, termine di legge 24-36 mesi. "
                               "Email e PEC dell'ufficio cittadinanza di ogni Prefettura.")
    pagina("cittadinanza/index.html", titolo, descr, corpo, jsonld)


# ---------------------------------------------------------------- chi siamo e come lavoriamo (9/11/2026)
# Nessun dato personale del gestore (nome, indirizzo, telefono, partita IVA, IBAN) in queste pagine.
def modulo_segnala(contatti=False):
    """Modulo Netlify «segnalazioni». contatti=True (pagina /contatti/, 25/11/2026): stesso modulo e stessi campi, con il titolo «Scrivici»."""
    testa = ("Scrivici", "Un errore da correggere, una domanda sul sito, una richiesta sui tuoi dati: scrivi qui.") if contatti else (
        "Segnala un errore", "Una data sbagliata, una sede chiusa, un link che non funziona: scrivici cosa hai visto. Controlliamo sulla fonte ufficiale e correggiamo.")
    return f"""<section class="card" id="{'scrivici' if contatti else 'segnala'}">
<div class="modulo-testa"><span class="bolla">{ic("mail" if contatti else "attenzione")}</span><div>
<h2>{testa[0]}</h2>
<p class="small" style="margin:4px 0 0">{testa[1]}</p></div></div>
<form class="form segnala" name="segnalazioni" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="segnalazioni">
<input type="hidden" name="source" value="">
<p class="hp"><label>Non compilare <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>Pagina o città (facoltativo)<input type="text" name="pagina" maxlength="200" placeholder="per esempio: pagina di Torino"></label>
<label>{"Il tuo messaggio" if contatti else "Cosa è sbagliato"}<textarea name="messaggio" required maxlength="3000"></textarea></label>
<label>Link alla fonte corretta (facoltativo)<input type="url" name="fonte" maxlength="500" placeholder="https://"></label>
<label>La tua email, se vuoi una risposta (facoltativo)<input type="email" name="email" autocomplete="email"></label>
<p class="small" style="margin:0">Usiamo questi dati solo per {"leggere il messaggio" if contatti else "controllare la segnalazione"} e, se lasci l'email, per risponderti. <a href="/privacy.html">Privacy</a>.</p>
<button class="btn" type="submit">{ic("mail")}{"Invia il messaggio" if contatti else "Invia la segnalazione"}</button>
<p class="errore" data-errore hidden>Non è stato possibile inviare. Riprova tra poco.</p>
</form>
<div class="ok" data-ok hidden>{ic("ok")}<span><strong>Grazie!</strong> {"Abbiamo ricevuto il tuo messaggio." if contatti else "Controlliamo la segnalazione sulla fonte ufficiale."}</span></div>
</section>"""


def testo_pubblicita():
    """Come si mantiene il sito: AdSense e link di affiliazione, solo se sono accesi (monetizzazione.json, dati/affiliati.json)."""
    parti = []
    if MON.adsense_attivo(SITO_ID):
        parti.append("<li><span><strong>Pubblicità di Google AdSense.</strong> Google sceglie e mostra gli annunci in modo automatico, con il tuo consenso "
                     f"dove la legge lo chiede. Non mostriamo annunci nelle pagine con poco testo. Gli annunci non cambiano mai date, sedi o costi. "
                     f'<a href="../privacy.html">Cookie e consenso nella privacy</a>.</span></li>')
    aff = []
    if url_affiliato("italki"):
        aff.append("lezioni di italiano su italki")
    if url_affiliato("amazon"):
        aff.append("libri su Amazon.it")
    if aff:
        parti.append(f"<li><span><strong>Link di affiliazione</strong> ({elenco_e(aff)}), solo nel riquadro «Preparati alla prova orale» "
                     "(nelle pagine sulla scrittura si chiama «Fatti correggere i testi»). Nelle pagine delle città il riquadro non ha link di affiliazione. "
                     "Se compri dopo aver cliccato, possiamo ricevere una commissione, senza costi in più per te. Accanto c'è sempre il link alle prove "
                     "d'esempio ufficiali, che sono gratis. I link sono segnalati con la frase «Alcuni link sono di affiliazione»"
                     f'{" e, per Amazon, con la frase richiesta dal programma di affiliazione" if url_affiliato("amazon") else ""}.</span></li>')
    # 5/12/2026 (controllo delle pagine di fiducia, studio AdSense del 5/12): il libro in vendita è dichiarato anche qui
    parti.append(f"<li><span><strong>Il libro «{LIBRO_TITOLO}».</strong> È il libro di chi gestisce questo sito e si compra su Amazon: "
                 "c'è un solo riquadro del libro per pagina, solo nelle pagine dove ci si prepara al B1, e porta ad Amazon con un link diretto, "
                 'senza codice di affiliazione, oppure alla <a href="../libro/">pagina del libro</a> su questo sito. Il prezzo lo mostra Amazon. '
                 f'Le tracce audio del libro sono gratis nella pagina <a href="../audio-libro/">audio del libro</a>. '
                 "Tutte le pagine del sito restano gratuite: il libro non serve per leggerle.</span></li>")
    return ('<p>Il sito è gratuito e si mantiene così:</p><ul class="passi-lista">' + "".join(parti) + "</ul>"
            "<p>Nessun ente, scuola o sede paga per comparire nel sito o per avere più spazio.</p>")


# Audio del libro (12/11/2026): le 17 tracce delle prove di ascolto del libro «Esame B1 Cittadinanza Italiana» (Guide EsameB1).
# Il libro stampa l'indirizzo esameb1.eu/audio-libro. File sorgente in esameb1/audio-libro/ (main() li copia in sito/audio-libro/),
# titoli e durate in dati/audio_libro.json. Pagina per chi ha il libro: noindex, fuori sitemap, senza AdSense, fuori dal menu.
AUDIO_LIBRO = json.loads((DATI / "audio_libro.json").read_text(encoding="utf-8"))
CARTELLA_AUDIO = RADICE / "audio-libro"


def file_audio(n):
    return f"traccia-{n:02d}.mp3"


def durata(s):
    return f"{s // 60}:{s % 60:02d}"


def pagina_audio_libro():
    tracce = AUDIO_LIBRO["tracce"]
    mancano = [file_audio(t["numero"]) for t in tracce if not (CARTELLA_AUDIO / file_audio(t["numero"])).exists()]
    if mancano or [t["numero"] for t in tracce] != list(range(1, len(tracce) + 1)):
        raise SystemExit(f"audio-libro: tracce mancanti o fuori ordine: {mancano}")
    righe = []
    for t in tracce:
        f = file_audio(t["numero"])
        byte = (CARTELLA_AUDIO / f).stat().st_size
        righe.append(
            f'<li id="traccia-{t["numero"]:02d}"><span class="fi">{ic("cuffie")}</span>'
            f'<div><span class="nome">Traccia {t["numero"]:02d}</span><span class="cosa">{escape(t["titolo"])}</span>'
            f'<audio controls preload="none" src="../audio-libro/{f}" style="display:block;width:100%;max-width:520px;margin-top:8px">'
            f'<a href="../audio-libro/{f}">Ascolta la traccia {t["numero"]:02d}</a></audio></div>'
            f'<div class="meta"><strong>MP3</strong><span>{durata(t["durata_s"])} min · {peso(byte)}</span>'
            f'<a href="../audio-libro/{f}" download aria-label="Scarica la traccia {t["numero"]:02d} in MP3">Scarica</a></div></li>')
    totale = sum(t["durata_s"] for t in tracce)
    mb = sum((CARTELLA_AUDIO / file_audio(t["numero"])).stat().st_size for t in tracce)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Audio del libro", None))}
<h1>Audio del libro «Esame B1 Cittadinanza Italiana»</h1>
<p class="lead">Qui trovi le <strong>{len(tracce)} tracce audio</strong> delle prove di ascolto del libro «Esame B1 Cittadinanza Italiana» (Guide EsameB1).
Sono gratuite: puoi ascoltarle da questa pagina o scaricarle in MP3.</p>
</section>
{avviso("<strong>Le voci sono sintetiche</strong>: le tracce sono lette da una voce generata al computer, non da persone. L'italiano è chiaro, "
        "ma l'intonazione può essere meno naturale di quella delle prove d'esame registrate.")}
<h2 id="come">{ic("info")}Come usarle</h2>
<ul class="passi-lista">
<li><span>Ogni esercizio del libro indica il numero della traccia. Il libro chiede di ascoltare ogni traccia <strong>due volte</strong>: la prima per capire il senso generale, la seconda per controllare le risposte.</span></li>
<li><span>Nelle tracce con più dialoghi, testi, messaggi o notizie, la voce dice il numero prima di ognuno e tra l'uno e l'altro c'è una pausa per rispondere.</span></li>
<li><span>I testi scritti delle tracce e le soluzioni sono nel libro.</span></li>
</ul>
<h2 id="tracce">{ic("cuffie")}Le {len(tracce)} tracce</h2>
<p class="small" style="margin:0">{len(tracce)} file MP3, circa {round(totale / 60)} minuti e {peso(mb)} in tutto.</p>
<ul class="file-lista">{"".join(righe)}</ul>
<h2 id="altro">{ic("doc")}Per esercitarti ancora</h2>
<p>Le prove d'esempio pubblicate dagli enti (CILS, CELI, PLIDA, CERT.IT), con audio e soluzioni, sono nella pagina <a href="../esempi/">Prove d'esempio</a>.
Le date e le sedi dell'esame sono nel <a href="../#date">calendario</a>.</p>"""
    pagina("audio-libro/index.html", titolo_pagina("Audio del libro «Esame B1 Cittadinanza Italiana»"),
           descrizione_pagina("Le 17 tracce audio delle prove di ascolto del libro «Esame B1 Cittadinanza Italiana»: da ascoltare o scaricare in MP3, "
                              "gratis. Voce sintetica."), corpo, indicizza=False)


# Audio del libro A2 (30/12/2026): le 40 tracce del libro «Test Italiano A2 Permesso di Soggiorno». Il QR del libro porta a
# esameb1.eu/audio-a2: l'indirizzo non cambia mai. Titoli dal file dei testi (audio-a2-sorgente/A2_testi_audio.txt), durate in
# dati/audio_a2.json (misurate sui file), MP3 in esameb1/audio-a2/ (main() li copia in sito/audio-a2/). Come /audio-libro/:
# noindex, fuori sitemap, senza AdSense e fuori dal menu. Niente testi delle tracce e niente soluzioni (rovinano l'esercizio).
# Àncore #t01 … #t40: i QR del libro puntano a esameb1.eu/audio-a2#tNN, non cambiarle.
CARTELLA_AUDIO_A2 = RADICE / "audio-a2"
# finché i 40 MP3 non sono pronti dati/audio_a2.json non esiste e la pagina non si genera; dopo, ogni file mancante ferma la generazione
AUDIO_A2 = json.loads((DATI / "audio_a2.json").read_text(encoding="utf-8")) if (DATI / "audio_a2.json").exists() else None


def struttura_audio_a2():
    """[(numero, titolo simulazione, [(traccia, titolo, file)])] dal file dei testi: 20 simulazioni da 2 tracce."""
    testo = (RADICE / "audio-a2-sorgente" / "A2_testi_audio.txt").read_text(encoding="utf-8")
    sim = []
    for riga in testo.splitlines():
        m = re.match(r"^#+ SIMULAZIONE (\d+)\. (.+?)\s*$", riga)
        if m:
            sim.append((int(m.group(1)), m.group(2), []))
            continue
        m = re.match(r"^=== Traccia (\d+) \(file: (a2-traccia-\d+\.mp3)\) - (.+?)\s*$", riga)
        if m:
            sim[-1][2].append((int(m.group(1)), m.group(3), m.group(2)))
    attese = [(k, [2 * k - 1, 2 * k]) for k in range(1, 21)]
    if [(n, [t[0] for t in tr]) for n, _, tr in sim] != attese:
        raise SystemExit("audio-a2: servono 20 simulazioni con le tracce 1-2, 3-4 … 39-40")
    for _, _, tr in sim:
        for n, _, f in tr:
            if f != f"a2-traccia-{n:02d}.mp3" or not (CARTELLA_AUDIO_A2 / f).exists():
                raise SystemExit(f"audio-a2: manca {f}")
    return sim


def pagina_audio_a2():
    if AUDIO_A2 is None:
        print("audio-a2: dati/audio_a2.json non c'è ancora, pagina non generata")
        return
    sim = struttura_audio_a2()
    dur = {t["numero"]: t["durata_s"] for t in AUDIO_A2["tracce"]}
    if sorted(dur) != list(range(1, 41)):
        raise SystemExit("audio-a2: dati/audio_a2.json deve avere le durate delle 40 tracce")
    indice = "".join(f'<li><a href="#simulazione-{n}">Simulazione {n}. {escape(t)}</a> <span class="small">(tracce {2 * n - 1:02d}-{2 * n:02d})</span></li>' for n, t, _ in sim)
    blocchi = []
    for n, titolo_sim, tr in sim:
        righe = []
        for k, t, f in tr:
            byte = (CARTELLA_AUDIO_A2 / f).stat().st_size
            righe.append(
                f'<li id="t{k:02d}" style="display:block;padding:14px 0;border-top:1px solid var(--linea,#ddd)">'
                f'<div style="display:flex;align-items:baseline;gap:12px"><span style="font-size:2.4rem;font-weight:800;line-height:1;min-width:3.2rem">{k:02d}</span>'
                f'<span style="font-weight:600">{escape(t)}</span></div>'
                f'<audio controls preload="none" aria-label="Traccia {k:02d}: {escape(t)}" src="../audio-a2/{f}" style="display:block;width:100%;height:54px;margin-top:10px">'
                f'<a href="../audio-a2/{f}">Ascolta la traccia {k:02d}</a></audio>'
                f'<p class="small" style="margin:6px 0 0">{durata(dur[k])} min · {peso(byte)} · '
                f'<a href="../audio-a2/{f}" download aria-label="Scarica la traccia {k:02d} in MP3">Scarica la traccia {k:02d} (MP3)</a></p></li>')
        blocchi.append(f'<h2 id="simulazione-{n}">Simulazione {n}. {escape(titolo_sim)}</h2>'
                       f'<ul style="list-style:none;padding:0;margin:0">{"".join(righe)}</ul>'
                       f'<p class="small" style="margin:4px 0 18px"><a href="#indice">Torna all\'indice</a></p>')
    totale = sum(dur.values())
    corpo = f"""<section class="hero">
<h1>Audio del libro Test Italiano A2 Permesso di Soggiorno</h1>
<p class="lead">Le 40 tracce delle 20 simulazioni del libro, due per simulazione. Si ascoltano qui o si scaricano in MP3, gratis. In ogni traccia il testo si sente due volte, con 10 secondi di pausa in mezzo.</p>
<p><strong>Le voci sono sintetiche. Ascolta ogni traccia due volte, come al test.</strong></p>
</section>
<h2 id="indice">Indice delle simulazioni</h2>
<ul style="list-style:none;padding-left:0;line-height:1.9">{indice}</ul>
<p class="small">40 file MP3, circa {round(totale / 60)} minuti in tutto.</p>
{"".join(blocchi)}
<script>/* QR del libro: esameb1.eu/audio-a2#tNN. Ripete il salto alla traccia a pagina caricata (i lettori audio cambiano l'altezza). */
addEventListener("load",function(){{var e=location.hash&&document.getElementById(location.hash.slice(1));if(e)setTimeout(function(){{e.scrollIntoView()}},50)}});</script>"""
    pagina("audio-a2/index.html", titolo_pagina("Audio del libro Test Italiano A2 Permesso di Soggiorno"),
           descrizione_pagina("Le 40 tracce audio del libro «Test Italiano A2 Permesso di Soggiorno»: 20 simulazioni, da ascoltare o "
                              "scaricare in MP3, gratis. Voce sintetica."), corpo, indicizza=False)


def pagina_libro():
    """27/12/2026 (piano di recupero 5.11): pagina /libro/, in indice. Cosa c'è nel libro e per chi è, solo con i fatti già nel repository:
    le 4 simulazioni (una per ente) e le 17 tracce audio di dati/audio_libro.json (titoli e durate), la guida ai 4 esami, i modelli di email
    e orale (testi dei riquadri del libro), la voce sintetica e le «due volte» della pagina degli audio. Niente prezzo (lo mostra Amazon),
    niente promesse, niente recensioni, nessun nome di persona. L'unico link ad Amazon con il pulsante grande del sito è qui."""
    tracce = AUDIO_LIBRO["tracce"]
    iniziali = [t for t in tracce if not t["titolo"].startswith("Simulazione")]
    righe = []
    for sigla, n in sorted(SIMULAZIONI_LIBRO.items(), key=lambda x: x[1]):
        sue = [t for t in tracce if t["titolo"].startswith(f"Simulazione {n} (")]
        prove = len(sue)
        righe.append(f'<tr><td>Simulazione {n}</td><td>{eb(sigla)} <a href="../esempi/{SLUG_ENTE[sigla]}/">esempio ufficiale {escape(sigla)}</a></td>'
                     f'<td>{prove} {"prova" if prove == 1 else "prove"} d\'ascolto (tracce {sue[0]["numero"]:02d}-{sue[-1]["numero"]:02d})</td>'
                     f'<td>{durata(sum(t["durata_s"] for t in sue))} min</td></tr>')
    totale = sum(t["durata_s"] for t in tracce)
    elenco_iniziali = "".join(f"<li><span>Traccia {t['numero']:02d}: {escape(t['titolo'])}.</span></li>" for t in iniziali)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Il libro", None))}
<span class="occhiello">{ic("libro")}Il libro di chi cura questo sito</span>
<h1>Il libro «{LIBRO_TITOLO}»: cosa c'è dentro e per chi è</h1>
<p class="lead">«{LIBRO_TITOLO}» è un libro di esercitazione per l'esame di italiano B1 per la cittadinanza, scritto da chi cura {NOME}. È in italiano
e si compra su Amazon, in versione cartacea. Il sito resta gratuito: per leggere le pagine il libro non serve.</p>
</section>
<section>
<h2 id="dentro">{ic("lista")}Cosa c'è dentro</h2>
<ul class="passi-lista">
<li><span><strong>Una guida a tutti e 4 gli esami</strong> (CILS, CELI, PLIDA, CERT.IT).</span></li>
<li><span><strong>{len(SIMULAZIONI_LIBRO)} simulazioni, una per ente, con le soluzioni.</strong> Ogni simulazione è sull'esame del suo ente: si può fare
dopo l'esempio ufficiale gratuito dello stesso ente (link nella tabella qui sotto).</span></li>
<li><span><strong>Modelli per l'email e per l'orale</strong>, da confrontare con i propri testi.</span></li>
<li><span><strong>{len(tracce)} tracce audio</strong> per le prove d'ascolto, circa {round(totale / 60)} minuti in tutto, gratis su questo sito.</span></li>
</ul>
<h3 id="simulazioni">Le {len(SIMULAZIONI_LIBRO)} simulazioni e il loro ascolto</h3>
<div class="tab-wrap"><table class="conf">
<thead><tr><th scope="col">Nel libro</th><th scope="col">Ente (e la sua prova ufficiale gratis)</th><th scope="col">Ascolto</th><th scope="col">Audio</th></tr></thead>
<tbody>{"".join(righe)}</tbody></table></div>
<p class="small">Numeri delle prove e durate contati sui file audio del libro (dati/audio_libro.json).</p>
<p>Prima delle simulazioni ci sono {len(iniziali)} ascolti brevi, per abituarsi alla voce e al ritmo:</p>
<ul class="passi-lista">{elenco_iniziali}</ul>
</section>
<section>
<h2 id="per-chi">{ic("ok")}Per chi è, e per chi no</h2>
<ul class="passi-lista">
<li><span><strong>È per chi prepara il B1 per la cittadinanza</strong> con uno dei 4 enti e ha già fatto la prova ufficiale gratuita del suo ente: il libro dà
una simulazione in più sul modello di ogni ente, con le soluzioni per correggersi da soli.</span></li>
<li><span><strong>Non è per altri livelli.</strong> Se ti serve l'A2 (per la carta di soggiorno) o un B2, il libro non è fatto per quegli esami:
le prove ufficiali degli altri livelli sono nella pagina <a href="../esempi/">prove d'esempio</a>.</span></li>
<li><span><strong>Non è una prova ufficiale</strong> e non sostituisce le prove d'esempio degli enti, che sono gratis. Non garantisce il risultato dell'esame.</span></li>
</ul>
</section>
<section>
<h2 id="audio">{ic("cuffie")}L'audio</h2>
<p>Le {len(tracce)} tracce si ascoltano o si scaricano gratis nella pagina <a href="../audio-libro/">audio del libro</a>: il libro stampa quell'indirizzo.
Il libro chiede di ascoltare ogni traccia due volte, la prima per il senso generale e la seconda per controllare le risposte.
Le voci sono sintetiche, generate al computer: l'italiano è chiaro, ma l'intonazione può essere meno naturale di quella delle prove registrate dagli enti.</p>
</section>
<section>
<h2 id="come-usarlo">{ic("matita")}Come usarlo insieme alle prove ufficiali</h2>
<ol class="passi">
<li><span><strong>Fai prima la prova ufficiale del tuo ente</strong>, gratis: <a href="../esempi/">prove d'esempio di CILS, CELI, PLIDA e CERT.IT</a>.</span></li>
<li><span><strong>Poi la simulazione del libro dello stesso ente</strong>, con un cronometro accanto: c'è quello della <a href="../esempi/simulazione/">simulazione con le prove in ordine</a>.</span></li>
<li><span><strong>Correggi con le soluzioni</strong> e rifai le parti dove hai sbagliato di più. Per la scrittura e l'orale confronta i tuoi testi con i modelli.</span></li>
</ol>
</section>
{re.sub(r'<h2>.*?</h2>\n<p class="small".*?</p>', '<h2>Dove si compra</h2><p class="small" style="margin:4px 0 0">Su Amazon: il link porta alla scheda del libro, '
          'senza codice di affiliazione. Il prezzo lo mostra Amazon. <a href="../come-lavoriamo/#pubblicita">Come si mantiene il sito</a>.</p>',
          riquadro_libro("../").replace("clic/libro-esempi", "clic/libro-pagina"), count=1, flags=re.S)}"""
    pagina("libro/index.html", titolo_pagina(f"Libro «{LIBRO_TITOLO}»: cosa c'è dentro", f"Il libro «{LIBRO_TITOLO}»"),
           descrizione_pagina(f"Il libro «{LIBRO_TITOLO}» di chi cura {NOME}: {len(SIMULAZIONI_LIBRO)} simulazioni con soluzioni, una per ente, "
                              f"modelli di email e orale, {len(tracce)} tracce audio gratis."), corpo)


def chi_siamo():
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Chi siamo", None))}
<h1>Chi siamo</h1>
<p class="lead"><strong>{NOME} è un progetto informativo indipendente e gratuito.</strong> Raccoglie in un solo posto le date, le scadenze e le sedi
dell'esame di italiano B1 per la cittadinanza, prese dalle fonti ufficiali.</p>
<p>{chi_cura_breve()} Come raccogliamo i dati e come sono fatte le pagine: <a href="../come-lavoriamo/">Come lavoriamo</a>.</p>
</section>
<h2 id="perche">{ic("info")}Perché esiste questo sito</h2>
<p>Chi chiede la cittadinanza italiana per residenza o per matrimonio deve presentare un certificato di italiano almeno B1. Le date, le sedi e le regole
sono divise tra i siti di quattro enti, del Ministero dell'Interno e di {len(PREF)} Prefetture, spesso in PDF difficili da leggere. {NOME} mette queste informazioni
in un solo posto, in italiano semplice, con il link alla fonte accanto a ogni dato. Il sito è online da ottobre 2026.</p>
<h2 id="cosa-trovi">{ic("lista")}Cosa trovi</h2>
<ul class="passi-lista">
<li><span>Le <a href="../#date">date d'esame</a> di CILS, CELI, PLIDA e CERT.IT ({len(future(sessioni))} sessioni in programma) e le scadenze per iscriversi.</span></li>
<li><span>{len(sedi)} sedi d'esame in Italia, divise per <a href="../sedi/">provincia</a> e per ente, con i contatti pubblicati dagli enti.</span></li>
<li><span>Le guide su <a href="../costo/">costo</a>, <a href="../come-funziona/">come si svolge l'esame</a>, <a href="../risultati/">risultati</a>,
<a href="../esempi/">prove d'esempio ufficiali</a> ed <a href="../esonero-test-italiano/">esoneri</a>.</span></li>
<li><span>Il passo dopo l'esame: la <a href="../cittadinanza/">domanda di cittadinanza</a>, Prefettura per Prefettura, e il <a href="../reddito-minimo-cittadinanza/">reddito minimo</a>.</span></li>
<li><span>Le guide principali anche <a href="../en/" hreflang="en">in inglese</a>, per chi legge meglio l'inglese.</span></li>
<li><span>Il nostro libro di simulazioni d'esame: <a href="../libro/">cosa c'è dentro e per chi è</a>.</span></li>
</ul>
<h2 id="cosa-non-facciamo">{ic("attenzione")}Cosa non facciamo</h2>
<ul class="passi-lista">
<li><span><strong>Non siamo un ente certificatore</strong> e non siamo affiliati a CILS (Università per Stranieri di Siena), CELI (Università per Stranieri di Perugia),
PLIDA (Società Dante Alighieri) o CERT.IT (Università Roma Tre). CILS, CELI, PLIDA e CERT.IT sono marchi dei rispettivi enti.</span></li>
<li><span><strong>Non siamo un ufficio pubblico</strong>: non abbiamo legami con il Ministero dell'Interno, le Prefetture o le Questure.</span></li>
<li><span><strong>Non vendiamo esami e non raccogliamo iscrizioni</strong>: ci si iscrive presso la sede d'esame.</span></li>
<li><span><strong>Non diamo consulenza</strong> sulla pratica di cittadinanza o sul permesso di soggiorno: per il tuo caso decide la Prefettura o la Questura.</span></li>
</ul>
<h2 id="pubblicita">{ic("euro")}Pubblicità e indipendenza</h2>
{testo_pubblicita()}
<h2 id="contatti">{ic("mail")}Contatti</h2>
<p>Per scriverci c'è la pagina <a href="../contatti/">Contatti</a>. Per segnalare un errore o chiedere una correzione usa il <a href="../come-lavoriamo/#segnala">modulo «Segnala un errore»</a>.
Per lasciarci la tua email per le date nuove c'è il modulo <a href="../#avvisami">della lista email</a> (non è un avviso automatico). Non rispondiamo a domande sulla singola
pratica di cittadinanza: per quelle scrivi alla tua Prefettura (trovi i contatti nella pagina <a href="../cittadinanza/">domanda di cittadinanza</a>).</p>
<p>{("Altri siti dello stesso gestore: " + "; ".join(f'<a href="{u}" rel="noopener">{n}</a> ({d.rstrip(".")})' for u, n, d in ALTRI_SITI) + ". ") if ALTRI_SITI else ""}<a href="../come-lavoriamo/">Come raccogliamo e controlliamo i dati</a>.</p>
<p>Lavori in una sede d'esame? Se nella scheda della tua sede un indirizzo o un contatto è cambiato, <a href="../contatti/#sedi">scrivici dalla pagina dei contatti</a>: lo correggiamo gratis.</p>"""
    pagina("chi-siamo/index.html", titolo_pagina("Chi siamo: un sito indipendente sull'esame B1 cittadinanza"),
           descrizione_pagina(f"{NOME} è un sito informativo indipendente e gratuito: date, sedi e regole dell'esame B1 per la cittadinanza, "
                              "dalle fonti ufficiali."), corpo)


def contatti():
    """Pagina «Contatti» (25/11/2026, STRATEGIA-RECUPERO azione 6): il canale è il modulo Netlify «segnalazioni», lo stesso di
    «Segnala un errore». Nessun dato personale: chi pubblica il sito è descritto come in «Chi siamo»."""
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Contatti", None))}
<h1>Contatti</h1>
<p class="lead"><strong>Per scrivere a {NOME} usa il modulo in questa pagina.</strong> Il messaggio arriva a chi gestisce il sito,
non agli enti d'esame e non alla Prefettura.</p>
</section>
<div class="due">
<section>
<h2 id="per-cosa">{ic("mail")}Per cosa puoi scriverci</h2>
<ul class="passi-lista">
<li><span><strong>Un errore sul sito</strong>: una data sbagliata, una sede chiusa, un costo cambiato, un link che non funziona.
Se puoi, aggiungi il link alla fonte ufficiale: controlliamo lì e correggiamo.</span></li>
<li><span><strong>Una domanda sul sito</strong>: come leggiamo le fonti, perché una città o una sede non c'è.
Il metodo è spiegato nella pagina <a href="../come-lavoriamo/">Come lavoriamo</a>.</span></li>
<li id="sedi"><span><strong>I dati di una sede d'esame</strong>: se lavori in una sede e nella sua scheda l'indirizzo, il telefono, l'email o il sito sono cambiati, scrivici quale sede è e che cosa correggere.
Aggiungi il link alla pagina ufficiale dove il dato è scritto: controlliamo lì e correggiamo. È gratis, e la scheda non cambia posto nell'<a href="../sedi/">elenco delle sedi</a>.</span></li>
<li><span><strong>I tuoi dati</strong>: se sei nella <a href="../#avvisami">lista email per le nuove date</a> e vuoi cancellarti o sapere quali dati abbiamo.
I tuoi diritti sono nella <a href="../privacy.html">informativa privacy</a>.</span></li>
</ul>
<h2 id="non-qui">{ic("attenzione")}Per cosa devi scrivere ad altri</h2>
<ul class="passi-lista">
<li><span><strong>Iscriversi all'esame</strong>: ci si iscrive presso la sede d'esame, non su questo sito. Trovi le sedi e i loro contatti nell'<a href="../sedi/">elenco delle sedi, provincia per provincia</a>.</span></li>
<li><span><strong>Il risultato dell'esame o il certificato</strong>: li dà l'ente. Vedi <a href="../risultati/">dove si vedono i risultati, ente per ente</a>.</span></li>
<li><span><strong>La tua pratica di cittadinanza o il permesso di soggiorno</strong>: decide la Prefettura o la Questura. I contatti degli uffici cittadinanza sono nella pagina
<a href="../cittadinanza/">domanda di cittadinanza</a>. Non diamo consulenza sul singolo caso.</span></li>
</ul>
<h2 id="chi">{ic("info")}Chi riceve il messaggio</h2>
<p>{NOME} è un progetto informativo indipendente e gratuito, online da ottobre 2026. Non è un ente certificatore e non è un ufficio pubblico.
<a href="../chi-siamo/">Chi siamo</a> ·
<a href="../come-lavoriamo/">come raccogliamo e controlliamo i dati</a>.</p>
</section>
<aside>
{modulo_segnala(contatti=True)}
</aside>
</div>"""
    pagina("contatti/index.html", titolo_pagina("Contatti: come scrivere a EsameB1"),
           descrizione_pagina(f"Come scrivere a {NOME}: il modulo per segnalare un errore, fare una domanda sul sito o chiedere dei tuoi dati. "
                              "Per l'esame e la pratica: a chi rivolgersi."), corpo)


def chi_cura_breve():
    """Per /chi-siamo/, dove il primo paragrafo dice già che il progetto è indipendente: solo chi lo cura."""
    chi = f"{escape(CURATORE)}, autore" if CURATORE else "l'autore"
    return f"Lo cura {chi} del libro di preparazione «{LIBRO_TITOLO}» (<a href=\"../libro/\">cosa c'è nel libro</a>)."


def chi_cura():
    """Frase su chi cura il sito (29/12/2026, audit punto 1). Senza CURATORE nessun nome: che il libro sia di chi cura il sito è già scritto
    in /libro/ e nei riquadri del libro («Il libro di chi cura questo sito»)."""
    chi = f"curato da {escape(CURATORE)}, autore" if CURATORE else "curato dall'autore"
    return (f"{NOME} è un progetto indipendente, {chi} del libro di preparazione «{LIBRO_TITOLO}» "
            f"(<a href=\"../libro/\">cosa c'è nel libro</a>).")


def come_lavoriamo():
    n_pref = len(PREF)
    corpo = f"""<section class="hero">
{briciole(("EsameB1", "../"), ("Come lavoriamo", None))}
<h1>Come lavoriamo: fonti, aggiornamenti e correzioni</h1>
<p class="lead"><strong>Ogni dato del sito viene da una fonte ufficiale e porta accanto il link e la data in cui l'abbiamo controllato.</strong>
Se un ente non pubblica un dato, lo scriviamo e ti rimandiamo alla sede: non mettiamo cifre o date stimate.</p>
<p><span class="dati">{ic("scudo")}Ultimo controllo dei dati: {verificato_ultimo()}.</span></p>
</section>
<h2 id="chi">{ic("info")}Chi cura il sito</h2>
<p>{chi_cura()} Non è un ente certificatore, non è un ufficio pubblico e non ha legami con CILS, CELI, PLIDA, CERT.IT, il Ministero dell'Interno
o le Prefetture. Il sito è online da ottobre 2026 ed è gratuito; come si mantiene è spiegato più sotto, in «Pubblicità e indipendenza». <a href="../chi-siamo/">Chi siamo</a>.</p>
<h2 id="fonti">{ic("doc")}Da dove prendiamo i dati</h2>
<ul class="passi-lista">
<li><span><strong>Enti certificatori</strong>: le date, le sedi, i costi, la durata e i risultati vengono dai siti ufficiali di
<a href="{escape(ENTE["CILS"]["sito"])}" rel="noopener">CILS</a> (Università per Stranieri di Siena),
<a href="{escape(ENTE["CELI"]["sito"])}" rel="noopener">CELI</a> (Università per Stranieri di Perugia),
<a href="{escape(ENTE["PLIDA"]["sito"])}" rel="noopener">PLIDA</a> (Società Dante Alighieri) e
<a href="{escape(ENTE["CERT.IT"]["sito"])}" rel="noopener">CERT.IT</a> (Università Roma Tre): calendari, elenchi dei centri, regolamenti, sillabi e prove d'esempio.</span></li>
<li><span><strong>Ministero dell'Interno</strong>: come si presenta la domanda di cittadinanza, il contributo, i tempi e gli esoneri, dalle pagine del Ministero
e del Dipartimento per le libertà civili e l'immigrazione.</span></li>
<li><span><strong>Prefetture</strong>: le pagine «Cittadinanza» delle {n_pref} Prefetture, con contatti e indicazioni locali. Quando una Prefettura scrive una regola
in modo diverso dalle altre, riportiamo la sua frase e il link.</span></li>
<li><span><strong>Leggi e altri enti pubblici</strong>: Normattiva e Gazzetta Ufficiale per il testo delle leggi, l'INPS per l'assegno sociale (usato per i redditi minimi),
il Ministero del Lavoro per il decreto flussi.</span></li>
</ul>
<p>Le sedi le legge un programma dagli elenchi ufficiali degli enti; le date d'esame sono copiate una per una dal calendario ufficiale nei file
dei dati, con il link e la data di controllo. Non usiamo forum o gruppi social come fonte; quando un dato viene dal sito di una sede d'esame
(per esempio un prezzo), lo scriviamo accanto al dato.</p>
<h2 id="pagine">{ic("lista")}Come sono fatte le pagine</h2>
<ul class="passi-lista">
<li><span><strong>Dati prima del testo.</strong> Date, scadenze, sedi, costi e regole stanno in file di dati: per ogni voce c'è il link alla fonte ufficiale,
la data in cui l'abbiamo letta e, quando riportiamo una regola, la frase della fonte tra virgolette.</span></li>
<li><span><strong>Programma e controlli.</strong> Le pagine sono generate da un programma a partire dai dati qui sopra. I testi sono scritti con strumenti
automatici di scrittura; cifre, date, citazioni e link li controlla un programma: prima di ogni pubblicazione eseguiamo questi controlli.</span></li>
<li><span><strong>Le fonti stanno in pagina.</strong> Accanto a ogni dato c'è il link alla fonte; la data del controllo è scritta la prima volta che la fonte compare nella pagina.</span></li>
</ul>
<h2 id="aggiornamenti">{ic("cal")}Ogni quanto aggiorniamo</h2>
<ol class="passi">
<li><span><strong>Ogni settimana.</strong> Rileggiamo gli elenchi delle sedi, controlliamo se le pagine dei calendari ufficiali sono cambiate e verifichiamo
che i link alle prove d'esempio funzionino. Se esce una data nuova la aggiungiamo, con la fonte.</span></li>
<li><span><strong>Ogni mese.</strong> Rileggiamo le pagine «Cittadinanza» delle Prefetture e controlliamo che le frasi citate siano ancora lì.</span></li>
<li><span><strong>Ogni anno, a gennaio.</strong> Aggiorniamo gli importi che cambiano con l'anno, come l'assegno sociale dell'INPS.</span></li>
<li><span><strong>Ogni giorno, da solo.</strong> Il calendario nel tuo browser nasconde gli esami già passati e le scadenze già chiuse, anche tra un aggiornamento e l'altro.</span></li>
</ol>
<h2 id="regole">{ic("scudo")}Le nostre regole</h2>
<ul class="passi-lista">
<li><span>Ogni data, sede e prezzo ha il link alla fonte e la data di controllo.</span></li>
<li><span>Niente dati «probabili»: se l'ente non scrive i tempi dei risultati o il prezzo, la pagina lo dice.</span></li>
<li><span>Quando citiamo una regola, la attribuiamo a chi la scrive («secondo la Prefettura di…»): decide sempre l'ufficio competente.</span></li>
<li><span>Non copiamo i testi d'esame: per le prove d'esempio ci sono solo i link ai file sui siti degli enti.</span></li>
<li><span>Italiano semplice, frasi corte: molti lettori stanno ancora imparando la lingua.</span></li>
</ul>
<h2 id="correzioni">{ic("ok")}Come correggiamo gli errori</h2>
<ol class="passi">
<li><span><strong>Ci scrivi</strong> con il modulo qui sotto: basta dire cosa è sbagliato e, se puoi, dove hai letto il dato giusto.</span></li>
<li><span><strong>Controlliamo sulla fonte ufficiale</strong> (il sito dell'ente, della Prefettura o del Ministero), non sulla segnalazione da sola.</span></li>
<li><span><strong>Correggiamo il dato</strong> e la pagina mostra la nuova data di controllo. La correzione esce con l'aggiornamento settimanale del sito.</span></li>
<li><span><strong>Se la fonte ufficiale si contraddice</strong>, lo scriviamo in pagina e ti diciamo a chi chiedere conferma.</span></li>
</ol>
{avviso("Anche con questi controlli, una sede può cambiare scadenza o prezzo senza aggiornare subito il suo sito. <strong>Prima di iscriverti, chiedi sempre conferma alla sede.</strong>")}
<h2 id="pubblicita">{ic("euro")}Pubblicità e indipendenza</h2>
{testo_pubblicita()}
<p>{NOME} non è affiliato agli enti certificatori, al Ministero dell'Interno o alle Prefetture. <a href="../chi-siamo/">Chi siamo</a>.</p>
{modulo_segnala()}"""
    pagina("come-lavoriamo/index.html", titolo_pagina("Come lavoriamo: fonti, aggiornamenti e correzioni"),
           descrizione_pagina("Da dove vengono date, sedi e costi dell'esame B1 su EsameB1: enti certificatori, Ministero dell'Interno, Prefetture. "
                              "Aggiornamenti e correzioni."), corpo)


def privacy():
    # Cookie, link di affiliazione e pubblicità: con AdSense acceso (monetizzazione.json) o con link di affiliazione, il testo
    # comune di monetizzazione.py (GoatCounter senza cookie, pubblicità con il consenso di Google); altrimenti il testo di oggi.
    cookie = MON.privacy_cookie("it", SITO_ID, ci_sono_affiliati()) or """<h2>Cookie e contatore visite</h2><p>Questo sito non usa cookie di profilazione. Per contare le visite usiamo <a href="https://www.goatcounter.com/" rel="noopener">GoatCounter</a>, un contatore rispettoso della privacy: non usa cookie e non salva nulla nel browser, non crea profili e non conserva l'indirizzo IP, la firma completa del browser né altri identificativi. Tiene solo numeri aggregati (pagina, ora o giorno, browser, Paese, larghezza dello schermo) su server nell'Unione europea e non cede nulla a terzi; vedi l'<a href="https://www.goatcounter.com/help/privacy" rel="noopener">informativa privacy di GoatCounter</a>.</p>"""
    corpo = f"""<section class="hero">{briciole(("EsameB1", "./"), ("Privacy", None))}<h1>Informativa privacy</h1><p class="small">Ultimo aggiornamento: dicembre 2026</p></section>
<h2>Chi tratta i dati</h2><p>Titolare del trattamento è Massimiliano Cori (Italia), che gestisce {NOME} come progetto indipendente. Puoi scriverci rispondendo a qualsiasi email che ti mandiamo.</p>
<h2>Quali dati raccogliamo</h2><p>Solo se ti iscrivi alla lista email (modulo «Lista email per le nuove date»): la tua email, la città e l'ente che scegli, e la pagina o il link da cui arrivi (per capire quali canali funzionano).</p>
<p>Fino al 27 dicembre 2026 il sito aveva un riquadro per lasciare l'email in attesa di un possibile libro «CILS B1 Cittadinanza». Il riquadro è stato tolto. Per le email lasciate lì vale quello che era scritto: le usiamo solo per una email quando esce il libro, poi le cancelliamo; se entro il 10 gennaio 2027 decidiamo di non farlo, le cancelliamo entro il 15 gennaio 2027 senza scrivere.</p>
<p>Se usi il modulo "Segnala un errore" o il modulo della pagina <a href="contatti/">Contatti</a> (è lo stesso modulo): il testo che scrivi, la pagina e il link che indichi e, solo se la lasci, la tua email. Li usiamo solo per controllare e correggere il dato segnalato e, se lasci l'email, per risponderti; la base giuridica è il nostro legittimo interesse a correggere gli errori del sito (art. 6.1.f GDPR). Non ti iscriviamo alla lista email e cancelliamo la segnalazione quando l'abbiamo gestita.</p>
<h2>Perché</h2><p>Per scriverti quando un ente pubblica nuove date dell'esame B1, se lo facciamo: non è un servizio automatico. La base giuridica è il tuo consenso (art. 6.1.a GDPR), che puoi ritirare quando vuoi chiedendo la cancellazione.</p>
<h2>Chi li gestisce per noi</h2><p>Il sito e il modulo sono ospitati da Netlify, Inc., che conserva i dati del modulo per nostro conto. Netlify può trattare i dati fuori dall'UE con le garanzie previste dal GDPR (clausole contrattuali standard). Non vendiamo né cediamo i tuoi dati.</p>
{cookie}{PRIVACY_AMAZON if url_affiliato("amazon") else ""}
<h2>Per quanto tempo</h2><p>Finché resti nella lista email. Le segnalazioni le cancelliamo dopo averle gestite. Se chiedi la cancellazione, cancelliamo i tuoi dati.</p>
<h2>I tuoi diritti</h2><p>Puoi chiedere accesso, correzione, cancellazione, limitazione, portabilità e opposizione (artt. 15-22 GDPR) e puoi fare reclamo al Garante per la protezione dei dati personali (<a href="https://www.garanteprivacy.it" rel="noopener">garanteprivacy.it</a>).</p>"""
    pagina("privacy.html", "Privacy | EsameB1", "Informativa privacy del sito EsameB1.", corpo)



def rinvii_vecchi_host_diretti():
    """29/12/2026 (controllo di Massimiliano sul vecchio indirizzo): i vecchi indirizzi esameb1.netlify.app di pagine
    tolte facevano due 301 (vecchio host -> stesso percorso su esameb1.eu -> pagina che lo sostituisce). Per ogni rinvio
    301 del sito si aggiunge, prima della regola generale del vecchio host, la stessa regola sul vecchio host (e sull'host
    di prova del ramo) verso la pagina finale su esameb1.eu: un solo 301, senza tappe."""
    toml = (SITO / "netlify.toml").read_text(encoding="utf-8")
    regole = re.findall(r'\[\[redirects\]\]\n  from = "(/[^"]*)"\n  to = "(/[^"]*)"\n  status = 301\n  force = true\n', toml)
    host = ["https://esameb1.netlify.app", "https://ccr-b7fd6b9e-n096cr--esameb1.netlify.app"]
    blocco = "# 29/12/2026: vecchi indirizzi di pagine tolte o unite -> pagina finale su esameb1.eu con un solo 301.\n" + "".join(
        f'[[redirects]]\n  from = "{h}{da}"\n  to = "{URL_SITO}{a}"\n  status = 301\n  force = true\n\n' for h in host for da, a in regole)
    segno = "# Dominio proprio dall'8/11/2026"
    assert toml.count(segno) == 1 and regole
    (SITO / "netlify.toml").write_text(toml.replace(segno, blocco + segno), encoding="utf-8")

def extra(urls):
    (SITO / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL_SITO}/sitemap.xml\n")
    (SITO / f"{CHIAVE_INDEXNOW}.txt").write_text(CHIAVE_INDEXNOW)  # file chiave IndexNow: non in sitemap, non linkato
    MON.scrivi_ads_txt(SITO_ID, SITO)  # sito/ads.txt solo con AdSense acceso (monetizzazione.json)
    date_ = date_lastmod(urls)   # prima dei blocchi «più usate»: la data viene dal contenuto della pagina
    scrivi_date_citabili(date_)  # 27/11/2026: «Pagina aggiornata il» e dateModified delle pagine citabili = data del registro
    scrivi_piu_usate(urls)
    scrivi_sitemap(urls, date_)
    (SITO / "netlify.toml").write_text("""[build]
  publish = "."
  command = ""
  # Pubblica solo se è cambiato qualcosa in esameb1/sito (ogni pubblicazione consuma crediti Netlify).
  ignore = "git diff --quiet $CACHED_COMMIT_REF $COMMIT_REF -- ."

# 30/12/2026: unica eccezione al 301 del vecchio indirizzo: la sitemap dei vecchi URL resta leggibile su esameb1.netlify.app,
# così Search Console (proprietà del vecchio indirizzo) fa rileggere a Google i vecchi URL e trova i 301 giusti.
[[redirects]]
  from = "https://esameb1.netlify.app/sitemap-vecchi-indirizzi.xml"
  to = "/sitemap-vecchi-indirizzi.xml"
  status = 200
  force = true

[[headers]]
  for = "/sitemap-vecchi-indirizzi.xml"
  [headers.values]
    X-Robots-Tag = "noindex"

# Dominio proprio dall'8/11/2026: il vecchio indirizzo esameb1.netlify.app porta al nuovo, pagina per pagina.
[[redirects]]
  from = "https://esameb1.netlify.app/*"
  to = "https://esameb1.eu/:splat"
  status = 301
  force = true

[[redirects]]
  from = "https://ccr-b7fd6b9e-n096cr--esameb1.netlify.app/*"
  to = "https://esameb1.eu/:splat"
  status = 301
  force = true

# La pagina delle prove d'esempio è diventata la sezione /esempi/ (31/10/2026): il vecchio indirizzo resta valido.
[[redirects]]
  from = "/esempi-esame-b1"
  to = "/esempi/"
  status = 301
  force = true

[[redirects]]
  from = "/esempi-esame-b1/*"
  to = "/esempi/"
  status = 301
  force = true

# Pagine di comuni unite alla pagina del capoluogo (12/11/2026, CITTA_UNITE in genera.py): il vecchio indirizzo resta valido.
""" + "".join(f'[[redirects]]\n  from = "/citta/{v}/*"\n  to = "/{rinvio_finale(f"citta/{n}/")}"\n  status = 301\n  force = true\n\n'
              f'[[redirects]]\n  from = "/citta/{v}"\n  to = "/{rinvio_finale(f"citta/{n}/")}"\n  status = 301\n  force = true\n\n' for v, n in sorted(CITTA_UNITE.items())) + """# Struttura del 14/12/2026 (dati/struttura.json, «rinvii»): pagine città con poche visite, pagine delle singole Prefetture, pagine dei
# singoli CPIA e /per-le-scuole/ non esistono più; ogni vecchio indirizzo rinvia alla pagina che ne ha preso il contenuto.
# Ordine: prima i percorsi più lunghi (18/12/2026): Netlify usa la prima regola che corrisponde, e «/uk/*» prima di
# «/uk/vartist-ispytu-b1/*» mandava tutto alla home. verifica.py simula l'ordine.
# Netlify non documenta i rinvii verso un'ancora (#): si rinvia alla pagina, che ha in cima l'indice per arrivare alla sezione.
""" + "".join(f'[[redirects]]\n  from = "/{da}*"\n  to = "/{a}"\n  status = 301\n  force = true\n\n'
              f'[[redirects]]\n  from = "/{da.rstrip("/")}"\n  to = "/{a}"\n  status = 301\n  force = true\n\n' for da, a in sorted(RINVII.items(), key=lambda kv: (-len(kv[0]), kv[0]))) + """# 27/12/2026 (dati/struttura.json, «tolte_410»): pagine tolte senza una pagina che ne prenda il posto: 410 «pagina tolta».
""" + "".join(f'[[redirects]]\n  from = "/{da}*"\n  to = "/pagina-tolta.html"\n  status = 410\n  force = true\n\n'
              f'[[redirects]]\n  from = "/{da.rstrip("/")}"\n  to = "/pagina-tolta.html"\n  status = 410\n  force = true\n\n' for da in TOLTE_410) + """[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    X-Frame-Options = "DENY"
    Permissions-Policy = "camera=(), microphone=(), geolocation=()"

# Tracce audio del libro (12/11/2026): cache lunga, fuori dai risultati di ricerca. Se una traccia cambia, cambiarle nome.
""" + "".join(f'[[headers]]\n  for = "/audio-libro/{file_audio(t["numero"])}"\n  [headers.values]\n'
              f'    Cache-Control = "public, max-age=31536000"\n    X-Robots-Tag = "noindex"\n\n' for t in AUDIO_LIBRO["tracce"])
              + "".join(f'[[headers]]\n  for = "/audio-a2/a2-traccia-{n:02d}.mp3"\n  [headers.values]\n'
              f'    Cache-Control = "public, max-age=86400"\n    X-Robots-Tag = "noindex"\n\n' for n in (range(1, 41) if AUDIO_A2 is not None else [])))
    rinvii_vecchi_host_diretti()  # 29/12/2026: un solo 301 dai vecchi indirizzi .netlify.app alla pagina finale
    pagina("404.html", "Pagina non trovata | EsameB1", "Pagina non trovata.",
           '<section class="hero"><span class="occhiello">Errore 404</span><h1>Pagina non trovata</h1><p class="lead">Torna al <a href="/">calendario delle date</a>.</p>'
           f'<div class="azioni"><a class="btn" href="/">{ic("cal")}Vedi tutte le date</a><a class="btn btn-2" href="/#citta">{ic("pin")}Sedi per città</a></div></section>',
           base="/", indicizza=False)  # 29/12/2026 (audit punto 10): la 404 fuori dall'indice
    pagina("pagina-tolta.html", "Pagina tolta | EsameB1", "Questa pagina è stata tolta dal sito.",  # 27/12/2026: risposta 410 (netlify.toml)
           '<section class="hero"><span class="occhiello">Pagina tolta</span><h1>Questa pagina non c\'è più</h1><p class="lead">L\'abbiamo tolta: '
           'parlava di un tema lontano dall\'esame di italiano B1 per la cittadinanza. Date, sedi e regole dell\'esame sono nella '
           '<a href="/">pagina iniziale</a>.</p></section>', base="/", indicizza=False)
    tolte = soglia_parole_proprie()  # a sito finito (dopo i blocchi «più usate»), 26/11/2026: via lo script AdSense dalle pagine con poche parole proprie e dalle privacy
    print(f"Pagine senza AdSense per la soglia di {MIN_PAROLE_PROPRIE_ADSENSE} parole proprie, la somiglianza da {MAX_SOMIGLIANZA_ADSENSE} o perché privacy: {len(tolte)}: "
          + ", ".join(f"{u} ({n})" for u, n in tolte))


def controlli(prossime):
    errori = []
    for s in sessioni:
        if not s.get("fonte") or not s.get("verificato_il"):
            errori.append(f"sessione senza fonte: {s}")
        if s.get("scadenza") and d(s["scadenza"]) >= d(s["data"]):
            errori.append(f"scadenza non prima dell'esame: {s['ente']} {s['data']}")
        if ("iscrizioni_dal" in s) != ("iscrizioni_al" in s) or ("iscrizioni_al" in s and not d(s["iscrizioni_dal"]) < d(s["iscrizioni_al"]) < d(s["data"])):
            errori.append(f"finestra delle iscrizioni incoerente: {s['ente']} {s['data']}")
    for s in sedi:
        if not s.get("fonte") or not s.get("citta"):
            errori.append(f"sede incompleta: {s['ente']} {s['nome']}")
    for c in citta:
        if not sedi_di(c):
            errori.append(f"città senza sedi: {c['nome']}")
    if not prossime:
        # Controllo voluto: senza nessuna data futura dei 4 enti i dati sono vecchi. Ci si ferma qui, prima di toccare sito/,
        # così resta online l'ultima versione buona. Un solo ente (o una città) senza date future invece non ferma nulla.
        errori.append("nessuna sessione futura in dati/sessioni.json: rileggere i calendari ufficiali (NOTE.md, «Routine settimanale») "
                      "e aggiungere le nuove sessioni; il sito non è stato toccato")
    # date dei risultati scritte nel calendario (PLIDA 2027): quelle nel testo di risultati.json devono essere quelle di sessioni.json
    for sg, r in RISULTATI["enti"].items():
        con_ris = sessioni_con_risultati(sg)
        if con_ris and not (r["tabella"].get("tempi") and r["voci"]["tempi"].get("testo") and r["fonti"].get("calendario", {}).get("letta_il")):
            errori.append(f"risultati.json: {sg} ha date dei risultati in sessioni.json ma tempi o fonte «calendario» mancanti")
        testo_faq = " ".join(a for _, a in r["faq"])
        for s in con_ris:
            if d(s["risultati_urgenti"]) <= d(s["data"]) or d(s["risultati_ordinari"]) < d(s["risultati_urgenti"]):
                errori.append(f"sessioni.json: date dei risultati incoerenti: {sg} {s['data']}")
            for g in (s["data"], s["risultati_urgenti"], s["risultati_ordinari"]):
                if data_breve(g) not in testo_faq:
                    errori.append(f"risultati.json: nelle domande frequenti {sg} manca la data {data_breve(g)} (sessione {s['data']})")
    for e in enti:  # avvisi, non errori (19/11/2026): il sito dice che i calendari si controllano ogni settimana
        v = controllo_calendario(e["sigla"])
        if not any(s["ente"] == e["sigla"] for s in prossime):
            print(f"AVVISO: {e['sigla']} non ha sessioni future in dati/sessioni.json: le pagine dicono «nessuna data nuova pubblicata». "
                  f"Rileggere il calendario ufficiale: {e['pagina_date']}")
        if v and (OGGI - d(v)).days > 10:
            print(f"AVVISO: calendario {e['sigla']} letto l'ultima volta il {data_breve(v)} ({(OGGI - d(v)).days} giorni fa): "
                  f"rileggerlo e aggiornare verificato_il in dati/sessioni.json")
    # sezione /cittadinanza/ e redditi (31/10/2026): ogni punto e contatto locale con la frase della fonte; fonti con data
    for sl, p in PREF_LOC["prefetture"].items():
        if sl not in PREF:
            errori.append(f"prefetture_locali.json: prefettura sconosciuta {sl}")
        for x in p.get("punti", []) + p.get("contatti", []):
            if not x.get("citazioni"):
                errori.append(f"prefetture_locali.json: {sl}: voce senza citazione: {x.get('titolo') or x.get('valore')}")
        for x in p.get("contatti", []):
            if x["tipo"] not in TIPI_CONTATTO:
                errori.append(f"prefetture_locali.json: {sl}: tipo di contatto sconosciuto {x['tipo']}")
    for f in list(CITT["fonti"].values()) + list(REDDITI["cittadinanza"]["fonti"].values()) + list(REDDITI["carta_soggiorno"]["fonti"].values()):
        if not f.get("url") or not f.get("verificato_il"):
            errori.append(f"fonte senza url o data: {f.get('nome')}")
    c = REDDITI["cittadinanza"]
    for caso in c["casi_pdf"]:  # la tabella del PDF della Prefettura deve coincidere con la formula
        if calcola_redditi(caso["coniuge"], caso["figli"], 0)["cittadinanza"]["soglia"] != cent(caso["importo"]):
            errori.append(f"redditi.json: caso {caso} diverso dalla formula")
    if errori:
        raise SystemExit("ERRORI NEI DATI:\n" + "\n".join(errori))


def main():
    prossime = sorted(future(sessioni), key=lambda s: (s["data"], s["ente"]))
    controlli(prossime)
    controlli_ricongiungimento()
    controlli_flussi()
    controlla_note_citta()
    controlla_guida_citta()
    controlla_locale_citta()
    controlla_istruttoria_altrove()
    controlla_adesso()
    controlla_struttura()
    if SITO.exists():
        conserva = {p.name: p.read_bytes() for p in SITO.glob("google*.html")}  # verifica Search Console
        shutil.rmtree(SITO)
    else:
        conserva = {}
    SITO.mkdir()
    shutil.copy(RADICE / "assets" / "og.png", SITO / "og.png")
    if (RADICE / "assets" / COPERTINA_LIBRO).exists():
        shutil.copy(RADICE / "assets" / COPERTINA_LIBRO, SITO / COPERTINA_LIBRO)
    shutil.copytree(RADICE / "assets" / "fonts", SITO / "fonts")  # Figtree (SIL OFL), servito dal sito stesso
    (SITO / "audio-libro").mkdir()  # tracce del libro (12/11/2026): solo gli MP3, non lo script che li genera
    for t in AUDIO_LIBRO["tracce"]:
        shutil.copy(CARTELLA_AUDIO / file_audio(t["numero"]), SITO / "audio-libro" / file_audio(t["numero"]))
    if AUDIO_A2 is not None:  # tracce del libro A2 (30/12/2026)
        (SITO / "audio-a2").mkdir()
        for n in range(1, 41):
            shutil.copy(CARTELLA_AUDIO_A2 / f"a2-traccia-{n:02d}.mp3", SITO / "audio-a2" / f"a2-traccia-{n:02d}.mp3")
    for nome, contenuto in conserva.items():
        (SITO / nome).write_bytes(contenuto)
    home(prossime)
    urls = [""]
    for c in citta:
        if citta_indicizzata(c):  # 14/12/2026: solo le città di dati/struttura.json; le altre stanno in /sedi/ (301 dal vecchio indirizzo)
            pagina_citta(c, prossime)
            urls.append(f"citta/{c['slug']}/")
    urls += SD.genera(sys.modules[__name__], prossime)  # 14/12/2026: /sedi/, tutte le sedi d'esame per regione e provincia (genera_sedi.py)
    for e in enti:
        pagina_ente(e, prossime)
        urls.append(f"ente/{SLUG_ENTE[e['sigla']]}/")
    come_funziona()
    urls.append("come-funziona/")
    pagina_costo()
    urls.append("costo/")
    pagina_iscrizione(prossime)  # 26/11/2026
    urls.append("iscrizione/")
    pagina_risultati(prossime)
    urls.append("risultati/")
    for e in enti:
        pagina_risultati_ente(e, prossime)
        urls.append(f"risultati/{SLUG_RISULTATI[e['sigla']]}/")
    pagina_esenzioni()
    urls.append("esenzioni-e-domande/")
    pagina_esempi(prossime)
    urls.append("esempi/")
    for e in esempi["enti"]:
        pagina_esempi_ente(e, prossime)
        urls.append(f"esempi/{SLUG_ENTE[e['sigla']]}/")
    pagina_confronto(prossime)
    urls.append("esempi/confronto/")
    pagina_simulazione(prossime)  # 11/11/2026
    urls.append("esempi/simulazione/")
    pagina_prova_scritta(prossime)  # 11/11/2026
    urls.append("esempi/prova-scritta/")
    pagina_esonero()
    urls.append("esonero-test-italiano/")
    # 29/12/2026 (pacchetto finale, audit punto 2): /reddito-ricongiungimento-familiare/ non si genera più (rinvio 301 a /carta-di-soggiorno/);
    # i dati dell'assegno sociale (dati/ricongiungimento.json) restano: li usa il calcolatore dei redditi.
    # 27/12/2026 (piano di recupero, azione 7): /decreto-flussi-click-day/ non si genera più; rinvio 301 in dati/struttura.json
    pagina_redditi()
    urls.append("reddito-minimo-cittadinanza/")
    pagina_cittadinanza(prossime)
    urls.append("cittadinanza/")
    urls += DP.genera(sys.modules[__name__], prossime)  # 15/11/2026: /dopo-esame/ (indice, 4 enti, non superato) ed /esempi/a2/, /esempi/b2/ (genera_dopo.py)
    urls += PV.genera(sys.modules[__name__])  # 26/11/2026: /prova-b1-online/, prova gratuita scritta da noi (genera_prova.py)
    urls += LV.genera(sys.modules[__name__], prossime)  # 25/11/2026: /esempi/cils-b1-standard/, /esempi/a1/, /esempi/c1/, /esempi/c2/ (genera_livelli.py); 26/11/2026: /esempi/ascolto/, /esempi/prova-orale/, /esempi/celi-2/
    urls += UF.genera(sys.modules[__name__], prossime)  # 5/12/2026: /esempi/cils-b2/, celi-3/, plida-b2/, cils-a2/, celi-1/, plida-a2/ (genera_ufficiali.py)
    urls += CP.genera(sys.modules[__name__], prossime)  # 20/11/2026: /cpia/ e una pagina per CPIA (genera_cpia.py)
    urls += GU.genera(sys.modules[__name__])  # 4 guide del 13/11/2026, 3 sul ricongiungimento familiare e 1 sull'idoneità alloggiativa del 14/11/2026 (genera_guide.py)
    pagina_libro()  # 27/12/2026 (piano di recupero 5.11)
    urls.append("libro/")
    chi_siamo()
    urls.append("chi-siamo/")
    come_lavoriamo()
    urls.append("come-lavoriamo/")
    contatti()
    urls.append("contatti/")
    privacy()
    urls.append("privacy.html")
    pagina_audio_libro()  # noindex: non va in sitemap
    pagina_audio_a2()  # 30/12/2026: QR del libro A2; noindex, fuori sitemap
    urls += EN.genera(sys.modules[__name__], prossime)  # sezione inglese /en/ (genera_en.py)
    urls += LG.genera(sys.modules[__name__], prossime) if "uk" in LG.ORDINE else []  # sezioni /uk/ e /ro/ (tolte il 18/12/2026) (genera_lingue.py, pagine in genera_lingue_pagine.py)
    extra(urls)
    n_en = EN.controlli(sys.modules[__name__])  # cifre /en/ = cifre italiane, link tra le lingue
    n_l = LG.controlli(sys.modules[__name__]) if "uk" in LG.ORDINE else {"uk": 0, "ro": 0}  # 18/12/2026: /uk/ e /ro/ tolte
    DP.controlli(sys.modules[__name__])  # frasi tra «» = frasi citate, ricerche misurate, FAQ visibili
    PV.controlli(sys.modules[__name__])  # prova B1 online: 24 domande, avviso «non ufficiale», un solo riquadro del Pass
    LV.controlli(sys.modules[__name__])  # esempi per livello: frasi tra «» = frasi citate, FAQ visibili, file solo sui siti degli enti, riquadro del libro
    UF.controlli(sys.modules[__name__])  # esempi ufficiali per ente e livello: stessi controlli
    SD.controlli(sys.modules[__name__])  # /sedi/: una scheda per sede, un'ancora per provincia, note locali delle città senza pagina
    CP.controlli(sys.modules[__name__])  # pagine CPIA: frasi tra «» = frasi citate, sedi dell'anagrafe, titolo = ricerca misurata, riquadro del libro
    GU.controlli(sys.modules[__name__])  # cifre delle 4 guide nelle frasi citate, FAQ visibili  # cifre /uk/ e /ro/, hreflang reciproci su tutto il sito, calcolatore identico in 4 lingue
    print(f"Struttura del 14/12/2026: {len(CITTA_TENUTE)} pagine città, {len(RINVII)} indirizzi tolti con rinvio 301 (dati/struttura.json)")
    print(f"Sito generato in {SITO}: {len(urls)} pagine in sitemap ({n_en} in inglese, {n_l['uk']} in ucraino, {n_l['ro']} in rumeno, controllate), "
          f"{len(prossime)} sessioni future, {len(sedi)} sedi.")


if __name__ == "__main__":
    main()
