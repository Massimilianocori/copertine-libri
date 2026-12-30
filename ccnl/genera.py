"""Genera il sito statico "Paga CCNL" (italiano) in ccnl/sito/: minimi contrattuali e paga oraria per contratto e livello.

Uso (dalla radice del repository):
    python3 ccnl/raccolta/fonti.py      # scarica le fonti ufficiali -> raccolta/_grezzi/, dati/fonti.json, dati/cnel_monitor.json
    python3 ccnl/raccolta/estrai.py     # estrae e incrocia le cifre -> dati/estratti.json, dati/contratti.json
    python3 ccnl/raccolta/domanda.py    # ricerche vere (autocompletamento) -> dati/domanda.json
    python3 -I ccnl/raccolta/volumi.py elenco.txt   # volumi di ricerca misurati -> dati/volumi-AAAA-MM-GG.json (titoli e FAQ)
    python3 ccnl/genera.py              # pagine in ccnl/sito/
    python3 ccnl/verifica.py            # controlli (--browser per Playwright)

Si pubblicano solo le cifre "pubblicabili" di dati/contratti.json: somma delle parti uguale al totale stampato e seconda
fonte uguale al centesimo. Tutti gli importi sono lordi e minimi. Niente netto, niente consigli. Nessun dato personale.
"""
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from html import escape, unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent
DATI = RADICE / "dati"
SITO = RADICE / "sito"
sys.path.insert(0, str(RADICE))
sys.path.append(str(RADICE.parent / "studio-business" / "strumenti"))
import monetizzazione as MON  # noqa: E402
import stile  # noqa: E402
import genera_annuncio as AN  # noqa: E402  prova di domanda «Paga CCNL per chi assume» (27/11/2026): strumento, guida, Pro, API
import genera_inverno as INV  # noqa: E402  pacchetto d'inverno (27/11/2026): preavviso e tredicesima per contratto, con il calcolo

URL_SITO = "https://pagaccnl.com"  # unico punto da cambiare se il nome del sito su Netlify è diverso
NOME = "Paga CCNL"
GOOGLE_VERIFICA = "btXTQU_vAoe1K9f3q-43GisAXTiyKQCYcShozNhrAgI"
GOOGLE_VERIFICA_2 = "fCopHfbOO5n6WfdF7-ZnrX4BCGXMGDkT_Qfsb4lKR4o"  # Search Console, tag della proprietà nuova (12/11/2026 sera): non rimuoverlo  # Search Console (stesso account degli altri siti)
GOATCOUNTER_URL = "https://rete-siti.goatcounter.com/count"  # contatore condiviso della rete, senza cookie
SCRIPT_CONTATORE = ('<script>window.goatcounter={path:function(p){return location.host+p}}</script>'
                    f'<script data-goatcounter="{GOATCOUNTER_URL}" async src="https://gc.zgo.at/count.js"></script>')
CHIAVE_INDEXNOW = "b5a26a844a465f58552debee2c8a0114"  # = CHIAVE in studio-business/strumenti/indexnow.py
SITO_ID = "ccnl"  # nome del sito in monetizzazione.json
MIN_PAROLE_ADSENSE = 400  # come EsameB1: niente pubblicità nelle pagine noindex o con poco testo
# Qualità per AdSense (5/12/2026, studio-business/STUDIO-ADSENSE-RECUPERO-2026-12-05.md). Seconda soglia, misurata a sito finito
# (cancello_pubblicita(), chiamata da main()): lo script resta solo nelle pagine con almeno MIN_PAROLE_PROPRIE_ADSENSE «parole proprie»
# e con somiglianza sotto MAX_SOMIGLIANZA_ADSENSE con ogni altra pagina della stessa sezione. Una parola è propria se non sta in un
# gruppo di 5 parole di fila presente in 3 o più pagine del sito e non sta dentro una citazione (<blockquote>, <q>); si conta il testo
# del <main> senza briciole, menu, script, stili, icone e menu a tendina. Somiglianza = quota di gruppi di 5 parole in comune.
# La privacy è una pagina di servizio: sempre senza script. Al posto dello script: MON.SEGNO_SENZA_ADSENSE.
MIN_PAROLE_PROPRIE_ADSENSE = 200
MAX_SOMIGLIANZA_ADSENSE = 0.6
SENZA_PUBBLICITA = {"privacy/", "contatti/"}  # pagine di servizio: sempre senza script AdSense (contatti/ dal 6/12/2026)
HOST_VECCHIO = "https://paga-ccnl.netlify.app"
HOST_RAMO = "https://ccr-b7fd6b9e-n096cr--paga-ccnl.netlify.app"  # indirizzo di prova del ramo (stesso progetto Netlify)


def carica(nome):
    return json.loads((DATI / nome).read_text(encoding="utf-8"))


META = carica("contratti_meta.json")
C = META["contratti"]
RIS = carica("contratti.json")["contratti"]
EST = carica("estratti.json")
_F = carica("fonti.json")
FONTI_DEF, FONTI = _F["definizioni"], _F["fonti"]
PAGINE_UFF = _F["pagine"]
FAQ = carica("faq.json")["faq"]
DOMANDA = carica("domanda.json")
# Domanda misurata: volumi medi mensili di ricerca su Google in Italia (raccolta/volumi.py -> dati/volumi-AAAA-MM-GG.json, il file più recente).
# MISURE = frase -> volume, contando anche le «simili» restituite dallo strumento (misurate anch'esse); le frasi in 404 non ci sono.
# Una frase decide un titolo o una FAQ solo con almeno MIN_VOLUME ricerche al mese. Volume di una pagina = la frase più cercata, mai la somma.
FILE_VOLUMI = sorted(DATI.glob("volumi-*.json"))[-1]
VOLUMI = carica(FILE_VOLUMI.name)
MISURE = {q: x["volume"] for q, x in VOLUMI["frasi"].items() if x.get("volume") is not None}
for _x in VOLUMI["frasi"].values():
    for _s, _vv in (_x.get("simili") or {}).items():
        if _vv is not None:
            MISURE.setdefault(_s, _vv)
MIN_VOLUME = 100
TITOLI_MISURATI = {}  # percorso -> titolo, h1, frase misurata e volume (scritto in dati/titoli_misurati.json, controllato da verifica.py)
# Data di controllo mostrata nelle pagine (29/12/2026): è la data in cui le fonti sono state davvero lette (dati/fonti.json, letto_il,
# scritto da raccolta/fonti.py), non un campo scritto a mano. CONTROLLO = la lettura più vecchia tra tutte le fonti; accanto a una cifra
# la data è quella delle sue due fonti (data_controllo). contratti_meta.json → controllato_il deve coincidere (verifica.py lo controlla).
CONTROLLO = min(date.fromisoformat(_es["letto_il"]) for _es in FONTI.values())


def data_controllo(ids):
    """Data in cui sono state lette le fonti indicate (la più vecchia): è la data «Controllato il» accanto alle cifre."""
    return min(date.fromisoformat(FONTI[i]["letto_il"]) for i in ([ids] if isinstance(ids, str) else ids))


# CCNL_OGGI=2027-01-02 python3 ccnl/genera.py: prova di una data futura (solo per i controlli, non per pubblicare)
# Pagine livello tolte il 5/12/2026 (stesso studio): deboli e mai o quasi mai visitate. ELENCO CONGELATO in dati/rimozione.json
# (regola scritta lì). Il noindex non basta: chi rivede il sito per AdSense vede tutte le pagine online. Che cosa fa genera.py:
#   - main() non scrive le pagine dell'elenco; le cifre di quei livelli restano nelle tabelle di home, contratto, preavviso,
#     tredicesima e nello strumento per l'annuncio;
#   - pagina() toglie da ogni pagina i link interni verso le pagine tolte (senza_link_tolti): la voce esce dagli elenchi dei livelli,
#     nelle tabelle resta il nome senza link. Togliere un link non è un cambio di contenuto: il lastmod resta quello di prima se
#     l'impronta della pagina CON i link è quella del registro (IMPRONTE_ALT, date_lastmod);
#   - extra() scrive sito/_redirects: per ogni pagina tolta due righe 301 verso l'indice del contratto (vecchio indirizzo
#     netlify.app -> arrivo, in un salto solo; dominio -> arrivo). Netlify legge _redirects prima delle regole di netlify.toml.
RINVII = {p_: v_["rinvio"] for p_, v_ in carica("rimozione.json")["rimosse"].items()}   # pagina tolta -> arrivo del 301
TOLTE = set(RINVII)
IMPRONTE_ALT = {}   # percorso -> impronta della stessa pagina con i link verso le pagine tolte
_RE_LISTA_LIVELLI = re.compile(r'(?:<h2 id="(?:altri|livelli)">[^<]*</h2>|<p>[^<]*(?:<a\b[^>]*>[^<]*</a>[^<]*)*</p>)?<ul class="livelli">(.*?)</ul>', re.S)
_RE_VOCE_LISTA = re.compile(r'<li><a href="/([^"]*)"[^>]*>.*?</a></li>', re.S)
_RE_A_INTERNO = re.compile(r'<a href="/([a-z0-9-]+/[a-z0-9-]+/)"[^>]*>(.*?)</a>', re.S)


def ha_pagina(cid, L):
    return f"{C[cid]['slug']}/{L['slug']}/" not in TOLTE


def senza_link_tolti(testo):
    """La pagina senza link interni verso le pagine tolte: negli elenchi dei livelli la voce esce (e se non resta nessun altro
    livello esce tutto l'elenco con il suo titolo), altrove resta il testo senza link."""
    def lista(m):
        voci = [v.group(0) for v in _RE_VOCE_LISTA.finditer(m.group(1)) if v.group(1) not in TOLTE]
        if not [v for v in voci if 'aria-current="page"' not in v]:
            return ""
        return m.group(0).replace(m.group(1), "".join(voci))
    testo = _RE_LISTA_LIVELLI.sub(lista, testo)
    return _RE_A_INTERNO.sub(lambda m: m.group(2) if m.group(1) in TOLTE else m.group(0), testo)


OGGI = date.fromisoformat(os.environ["CCNL_OGGI"]) if os.environ.get("CCNL_OGGI") else date.today()
ORDINE = ["terziario", "metalmeccanici", "multiservizi", "logistica", "domestico"]

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def h(x):
    return escape(str(x), quote=True)


def data_lunga(d):
    if isinstance(d, str):
        d = date.fromisoformat(d)
    g = "1°" if d.day == 1 else str(d.day)
    return f"{g} {MESI[d.month - 1]} {d.year}"


def D(x):
    return Decimal(str(x))


def arr(x):
    return D(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def euro(x, simbolo=True):
    x = arr(x)
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if x < 0 else "") + s + (" €" if simbolo else "")


def cent(x):
    return int(arr(x) * 100)


def da_cent(n):
    return Decimal(n) / 100


def prorata(mensile, ore, ore_norm):
    """Mensile per un orario ridotto, arrotondato al centesimo con il mezzo verso l'alto (interi, come in APP_JS)."""
    c = cent(mensile)
    return da_cent((2 * c * ore + ore_norm) // (2 * ore_norm))


def orario52(oraria, ore):
    """Lavoro domestico a ore: paga oraria × ore settimanali × 52 ÷ 12 (chiarimento a verbale n. 1)."""
    c = cent(oraria)
    return da_cent((2 * c * ore * 52 + 12) // 24)


def div(x, n):
    return arr(D(x) / D(n))


# ---------------------------------------------------------------- dati per livello
def tranche_livello(cid, lid):
    for L in RIS[cid]["livelli"]:
        if L["id"] == lid:
            return L["tranche"]
    raise KeyError((cid, lid))


def stato_livello(cid, L):
    """(tranche mostrata, tranche passate pubblicabili, tranche future, tranche sospese).

    Di norma la tranche mostrata è quella in vigore oggi. Se la tranche in vigore non è pubblicabile perché il totale
    stampato non è la somma delle voci (voci uguali nelle due fonti) o perché la cifra è scritta in una fonte sola
    (metalmeccanici di giugno 2027 e 2028 prima del decreto), la pagina non sparisce e il sito non si ferma: resta
    l'ultima tranche verificata e quella scartata finisce tra le «sospese», che la pagina dichiara con una nota in alto.
    Se invece la seconda fonte riporta un importo diverso (seconda_fonte_ok falso), il livello resta senza pagina come prima."""
    tr = tranche_livello(cid, L["id"])
    passate = [t for t in tr if t["dal"] <= OGGI.isoformat()]
    future = [t for t in tr if t["dal"] > OGGI.isoformat()]
    sospese = []
    while len(passate) > 1 and not passate[-1]["pubblicabile"] and passate[-1].get("seconda_fonte_ok") is not False:
        sospese.insert(0, passate.pop())
    cur = passate[-1] if passate else None
    if not (cur and cur["pubblicabile"]):
        sospese = []
    return cur, [t for t in passate[:-1] if t["pubblicabile"]], future, sospese


def livelli_pubblicati(cid):
    out = []
    for L in C[cid]["livelli"]:
        cur = stato_livello(cid, L)[0]
        if cur and cur["pubblicabile"]:
            out.append(L)
    return out


def totale(t):
    if t.get("totale"):
        return D(t["totale"])
    return D(t["parti"][0][1])  # domestico: minimo mensile del convivente


def valori(cid, L):
    """Tutte le cifre di una pagina livello, calcolate qui una volta sola (verifica.py le ricalcola)."""
    m = C[cid]
    cur, storico, future, sospese = stato_livello(cid, L)
    v = {"cur": cur, "storico": storico, "future": future, "dal": cur["dal"], "sospese": sospese}
    if cid == "domestico":
        tab = cur["tabelle"]
        v["oraria"] = D(tab["C_oraria"])
        v["conv"] = D(tab["A_mensile"])
        v["ind"] = D(tab["A_indennita"]) if tab.get("A_indennita") else None
        v["mensile"] = v["conv"]
        v["conv_tot"] = v["conv"] + (v["ind"] or 0)
        v["annuo_conv"] = v["conv_tot"] * 13
        v["conv_txt"] = euro(v["conv"]) + (f" + {euro(v['ind'])}" if v["ind"] else "")
        v["tab"] = tab
        v["ore_norm"] = 40
        v["p"] = {o: orario52(v["oraria"], o) for o in (10, 20, 25, 30, 40)}
        v["giornaliera_conv"] = div(v["conv_tot"], 26)
        return v
    v["mensile"] = totale(cur)
    v["ore_norm"] = m["ore"]["valore"]
    v["oraria"] = div(v["mensile"], m["divisore_orario"]["valore"])
    v["giornaliera"] = div(v["mensile"], m["divisore_giornaliero"]["valore"]) if m.get("divisore_giornaliero") else None
    if m.get("divisore_giornaliero") and m["divisore_giornaliero"].get("valore_alt"):
        v["giornaliera_alt"] = div(v["mensile"], m["divisore_giornaliero"]["valore_alt"])
    v["annuo"] = v["mensile"] * m["mensilita"]["valore"]
    v["p"] = {o: prorata(v["mensile"], o, v["ore_norm"]) for o in sorted({20, 24, 30, v["ore_norm"]})}
    fut_ok = [t for t in future if t["pubblicabile"]]
    v["prossima"] = fut_ok[0] if fut_ok else None
    return v


# ---------------------------------------------------------------- terza situazione: voci verificate, totale calcolato (29/12/2026)
# Oltre a «verificata» (somma = totale stampato e seconda fonte uguale) e «sospesa» (resta l'ultima verificata con la nota), una riga in
# vigore della logistica può avere le due voci (minimo contrattuale ed EPA) uguali nel contratto e nelle tabelle del Ministero, ma un
# totale stampato nel contratto che non è la loro somma (dal 1/1/2027: il totale usa già il minimo di giugno 2027). In questa situazione
# la pagina livello e le tabelle di contratto e home mostrano le due voci e la loro somma, sempre con l'etichetta «somma delle due voci
# (conto nostro)» e la nota sul totale stampato diverso, con le due fonti: mai come cifra ufficiale. FAQ, strumento per l'annuncio,
# preavviso, tredicesima e API restano come prima (valori(): la riga è sospesa, nessuna cifra pronta).
ETICHETTA_SOMMA = "somma delle due voci (conto nostro)"


def voci_verificate(v):
    """(tranche in vigore sospesa, somma delle sue voci) se le voci sono confermate dalle due fonti; altrimenti None."""
    if not v.get("sospese"):
        return None
    t = v["sospese"][-1]
    if t.get("parti") and t.get("seconda_fonte_ok") and t.get("totale"):
        return t, sum(D(x) for _, x in t["parti"])
    return None


def valori_pagina(cid, L):
    """Cifre per la pagina livello e per le tabelle di contratto e home: valori(), oppure, nella terza situazione (logistica), le
    stesse cifre calcolate sulla somma delle due voci, con calcolata=True e la riga ufficiale in voci (verifica.py le ricalcola)."""
    v = valori(cid, L)
    x = voci_verificate(v) if cid == "logistica" else None
    if not x:
        return v
    t, somma = x
    m = C[cid]
    w = dict(v)
    w.update(calcolata=True, voci=t, somma=somma, ultimo=v, mensile=somma, dal=t["dal"],
             oraria=div(somma, m["divisore_orario"]["valore"]), annuo=somma * m["mensilita"]["valore"],
             giornaliera=div(somma, m["divisore_giornaliero"]["valore"]) if m.get("divisore_giornaliero") else None,
             p={o: prorata(somma, o, v["ore_norm"]) for o in sorted({20, 24, 30, v["ore_norm"]})})
    if m.get("divisore_giornaliero") and m["divisore_giornaliero"].get("valore_alt"):
        w["giornaliera_alt"] = div(somma, m["divisore_giornaliero"]["valore_alt"])
    return w


# ---------------------------------------------------------------- cifre che scattano a una data (senza rigenerare)
# Le tabelle cambiano a date già scritte nei contratti (es. logistica 1/1/2027). Se quel giorno nessuno rigenera il sito, la
# pagina mostrerebbe come «in vigore» il minimo vecchio. Per questo la pagina contiene già oggi anche il pezzo del giorno dello
# scatto, nascosto: lo script del browser (stile.APP_JS) lo mostra da quella data (ora di Roma) e nasconde quello vecchio.
# Vale per il prossimo scatto di ogni livello; i pezzi nascosti stanno tra <!--dal:AAAA-MM-GG--> e <!--/dal--> (verifica.py li controlla).
def al_giorno(giorno, fn, *a):
    """Esegue fn come se oggi fosse `giorno` (stesse regole di pubblicazione, nessuna cifra nuova)."""
    global OGGI
    prima = OGGI
    OGGI = date.fromisoformat(giorno) if isinstance(giorno, str) else giorno
    try:
        return fn(*a)
    finally:
        OGGI = prima


def prossimo_scatto(cid, L):
    """Data ISO della prossima tranche del livello (pubblicabile o no), oppure None."""
    fut = stato_livello(cid, L)[2]
    return fut[0]["dal"] if fut else None


def _marca(html_, attr):
    return re.sub(r"^<(\w+)", lambda m: f"<{m.group(1)} {attr}", html_, count=1)


def dal_giorno(giorno, html_):
    """Pezzo nascosto che il browser mostra dal giorno indicato."""
    return f'<!--dal:{giorno}-->{_marca(html_, f"data-dal=\"{giorno}\" hidden")}<!--/dal-->' if html_ else ""


def fino_al(giorno, html_):
    """Pezzo visibile che il browser nasconde dal giorno indicato."""
    return _marca(html_, f'data-fino="{giorno}"')


def poi(giorno, ora, dopo):
    """Testo di una cella che dal giorno indicato diventa `dopo` (solo testo)."""
    return ora if ora == dopo else f'<span data-poi="{giorno}" data-poi-v="{h(dopo)}">{ora}</span>'


def scatto_tabella(cid, pub, vs):
    """Per la tabella di un contratto: (data del prossimo scatto, valori di ogni livello a quella data, nota nascosta).
    La nota c'è solo se da quel giorno qualche riga resta sull'ultimo minimo verificato (tabella nuova non pubblicabile)."""
    date_s = sorted({d for d in (prossimo_scatto(cid, L) for L in pub) if d})
    if not date_s or cid == "domestico":
        return None, vs, ""
    g = date_s[0]
    vs2 = [al_giorno(g, valori_pagina, cid, L) for L in pub]
    nuove = [L for L, v, v2 in zip(pub, vs, vs2) if v2["sospese"] and not v["sospese"]]
    avv = ""
    calc = [L for L, v, v2 in zip(pub, vs, vs2) if v2.get("calcolata") and not v.get("calcolata")]
    if calc:
        avv = dal_giorno(g, nota(f'<strong>Dal {data_lunga(g)}, totale calcolato da noi.</strong> Per {len(calc)} livelli la tabella del {data_lunga(g)} ha le due voci '
                                 '(minimo contrattuale ed EPA) uguali nel contratto e nelle tabelle del Ministero, ma il totale stampato nel contratto non è la loro '
                                 f'somma. Le righe con † mostrano la {ETICHETTA_SOMMA}, non una cifra stampata: le voci e il totale stampato sono nelle pagine '
                                 'dei livelli che ne hanno una (nome con il link).', "", "alert"))
    elif nuove:
        avv = dal_giorno(g, nota(f'<strong>Cifre da aggiornare dal {data_lunga(g)}.</strong> Per {len(nuove)} livelli la tabella del {data_lunga(g)} non passa i nostri '
                                 'controlli: le righe con l\'asterisco mostrano l\'ultimo minimo verificato e il minimo in vigore oggi è più alto. '
                                 'I dettagli sono nelle pagine dei livelli che ne hanno una (nome con il link).', "", "alert"))
    return g, vs2, avv


def celle_scatto(g, v, v2):
    """Celle «minimo al mese», «paga oraria», «in vigore dal» che cambiano da sole il giorno g."""
    quando = lambda x: data_lunga(x["dal"]) + (" †" if x.get("calcolata") else " *" if x["sospese"] else "")  # noqa: E731
    if not g:
        return euro(v["mensile"]), euro(v["oraria"]), quando(v)
    return poi(g, euro(v["mensile"]), euro(v2["mensile"])), poi(g, euro(v["oraria"]), euro(v2["oraria"])), poi(g, quando(v), quando(v2))


def ancora_livello(L):
    """id della riga del livello nella tabella dell'indice: «livello-5-livello», «livello-a3» (lo slug «livello-a3» non si ripete)."""
    return L["slug"] if L["slug"].startswith("livello-") else f"livello-{L['slug']}"


def arrivo_rinvio(p_):
    """Arrivo del 301 di una pagina tolta: l'indice del contratto con l'ancora della riga del livello, se la riga c'è."""
    a = RINVII[p_]
    seg = p_.rstrip("/").split("/")[-1]
    anc = seg if seg.startswith("livello-") else f"livello-{seg}"
    f = SITO / a / "index.html"
    return f"{a}#{anc}" if f.exists() and f'id="{anc}"' in f.read_text(encoding="utf-8") else a


def pagina_url(cid, L=None):
    return f"{C[cid]['slug']}/" + (f"{L['slug']}/" if L else "")


# ---------------------------------------------------------------- segnaposto delle FAQ
def segnaposto(testo):
    def sost(mm):
        cid, lid, campo = mm.group(1), mm.group(2), mm.group(3)
        if cid == "domestico" and domestico_vecchio():
            # gennaio, prima della tabella nuova: le pagine dicono «Tabella dell'anno prima», le risposte pronte (testo e JSON-LD) no
            raise LookupError("lavoro domestico: tabella dell'anno prima")
        if cid == "domestico" and lid == "unico":
            if campo == "e":
                return euro(EST["domestico"]["A"]["unico"]["E_mensile"])
            raise KeyError(campo)
        L = next(x for x in C[cid]["livelli"] if x["id"] == lid)
        fissa = re.fullmatch(r"mensile_(\d{4})(\d\d)(\d\d)", campo)
        if fissa:
            # cifra di una data precisa (risposte su un aumento già avvenuto): la tranche di quella data, se pubblicabile
            dt = "-".join(fissa.groups())
            t = next((t for t in tranche_livello(cid, lid) if t["dal"] == dt and t["pubblicabile"]), None)
            if t is None:
                raise KeyError(f"{cid}/{lid}: nessuna cifra pubblicabile dal {dt}")
            return euro(totale(t))
        v = valori(cid, L)
        if v.get("sospese"):
            # il livello mostra l'ultimo minimo verificato con la nota «Cifra da aggiornare»: nessuna FAQ lo presenta come in vigore
            raise LookupError(f"{cid}/{lid}: riga in vigore sospesa")
        if campo in ("mensile", "oraria", "giornaliera", "annuo", "conv", "ind", "annuo_conv", "conv_tot"):
            return euro(v[campo])
        if campo == "dal":
            return data_lunga(v["dal"])
        if re.fullmatch(r"p\d+", campo):
            return euro(v["p"][int(campo[1:])])
        if campo.startswith("prossimo_") and not v.get("prossima"):
            raise LookupError(f"{cid}/{lid}: nessun aumento futuro verificato")
        if campo == "prossimo_mensile":
            return euro(totale(v["prossima"]))
        if campo == "prossimo_dal":
            return data_lunga(v["prossima"]["dal"])
        if campo == "tab_b":
            return euro(v["tab"]["B_mensile"])
        if campo == "d_auto":
            return euro(v["tab"]["D_autosuff"])
        if campo == "d_non":
            return euro(v["tab"]["D_non_autosuff"])
        raise KeyError(campo)
    return re.sub(r"\{([a-z]+)/([a-z0-9_]+):([a-z0-9_]+)\}", sost, testo)


# ---------------------------------------------------------------- fonti numerate
def url_fonte(fid):
    """Indirizzo da dare al lettore. I file dell'archivio del CNEL non hanno un link diretto che si apre (l'indirizzo del file
    risponde 403 senza la firma temporanea che il sito del CNEL aggiunge): si rimanda alla pagina dell'archivio, dove il
    documento si trova sotto il codice del contratto (scritto accanto al link)."""
    if FONTI_DEF[fid].get("cnel"):
        return PAGINE_UFF["cnel_archivio"]["url"]
    return FONTI[fid]["url"]


def nota_cnel(fid):
    if not FONTI_DEF[fid].get("cnel"):
        return ""
    cod = next((m["codice_cnel"] for m in C.values() if f'"{fid}"' in json.dumps(m)), None)
    return (' <span class="small">Si scarica dall\'archivio CNEL' + (f', codice {cod}' if cod else "") + '.</span>')


class Rimandi:
    def __init__(self):
        self.ordine = []

    def ref(self, ids):
        if isinstance(ids, str):
            ids = [ids]
        nums = []
        for i in ids:
            if i not in FONTI_DEF:
                raise SystemExit(f"fonte sconosciuta: {i}")
            if i not in self.ordine:
                self.ordine.append(i)
            nums.append(self.ordine.index(i) + 1)
        if not nums:
            return ""
        return '<sup class="ref">' + ",".join(f'<a href="#f{n}" aria-label="fonte {n}">[{n}]</a>' for n in sorted(set(nums))) + "</sup>"

    def elenco(self):
        if not self.ordine:
            return ""
        voci = []
        for n, i in enumerate(self.ordine, 1):
            f, es = FONTI_DEF[i], FONTI[i]
            voci.append(f'<li id="f{n}"><a href="{h(url_fonte(i))}" rel="noopener">{h(f["titolo"])}</a> · {h(f["chi"])}.{nota_cnel(i)} '
                        f'<span class="small">Letto il {data_lunga(es["letto_il"])}.</span></li>')
        return (f'<section class="fonti-box" aria-labelledby="fonti-h"><h2 id="fonti-h">{ico("doc")}Fonti</h2><ol>{"".join(voci)}</ol>'
                f'<p class="small">Controllato il {data_lunga(data_controllo(self.ordine))}. Come leggiamo e confrontiamo le fonti: <a href="/come-lavoriamo/">come lavoriamo</a>.</p></section>')


# ---------------------------------------------------------------- risorse
def _impronta(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:10]


CSS = re.sub(r"\n", "", stile.CSS)
SPRITE = ('<svg xmlns="http://www.w3.org/2000/svg">' + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in stile.ICONE.items()) + "</svg>\n")
APP_JS = stile.APP_JS.strip() + "\n"
ASSET = {f"site.{_impronta(CSS)}.css": CSS, f"app.{_impronta(APP_JS)}.js": APP_JS,
         f"favicon.{_impronta(stile.FAVICON_SVG)}.svg": stile.FAVICON_SVG, f"icons.{_impronta(SPRITE)}.svg": SPRITE}
CSS_FILE, JS_FILE, FAVICON_FILE, ICONS_FILE = ASSET
LOGO = f'<img src="/assets/{FAVICON_FILE}" width="34" height="34" alt="">'


def ico(nome, cls="ico"):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="/assets/{ICONS_FILE}#i-{nome}"/></svg>'


# ---------------------------------------------------------------- scheletro
URLS = []
AD = '<div class="ad-slot" aria-hidden="true"></div>'
MENU = [("terziario-commercio/", "Commercio"), ("metalmeccanici-industria/", "Metalmeccanici"), ("multiservizi-pulizie/", "Multiservizi"),
        ("logistica-trasporto-merci/", "Logistica"), ("colf-badanti/", "Colf e badanti"), ("annuncio-di-lavoro/", "Per chi assume"),
        ("come-lavoriamo/", "Come lavoriamo")]
DISCLAIMER = ("<strong>Importi lordi minimi del contratto nazionale.</strong> Non comprendono scatti di anzianità, superminimi, premi, indennità "
              "aziendali, straordinari e contratti integrativi, e sono prima di contributi e tasse: il netto non lo calcoliamo. Sono informazioni "
              "generali, non consulenza: per il tuo caso chiedi a un consulente del lavoro, al sindacato o a un patronato.")


def parole_principali(corpo):
    t = re.sub(r"<(form|script|style|svg)\b.*?</\1>", " ", corpo, flags=re.S | re.I)
    t = unescape(re.sub(r"<[^>]+>", " ", t))
    return len(re.findall(r"\w+", t))


def menu_html(percorso):
    return "".join(f'<a href="/{u}"' + (' aria-current="page"' if percorso.startswith(u) else "") + f">{h(t)}</a>" for u, t in MENU)


def pagina(percorso, titolo, descrizione, corpo, testata="", briciole=None, jsonld=None, indicizza=True, file=None):
    file = file or (percorso + "index.html" if percorso else "index.html")
    url_pag = f"{URL_SITO}/{percorso}"
    if indicizza:
        URLS.append(percorso)
    ld = list(jsonld or [])
    bc = ""
    if briciole:
        voci = [{"@type": "ListItem", "position": i, "name": n, "item": f"{URL_SITO}/{p}"} for i, (n, p) in enumerate(briciole, 1)]
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": voci})
        bc = ('<nav class="briciole" aria-label="Percorso">' + " › ".join([f'<a href="/{p}">{h(n)}</a>' for n, p in briciole[:-1]] + [h(briciole[-1][0])]) + "</nav>")
    testata = testata.replace("{bc}", bc)
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    con_pub = indicizza and percorso not in SENZA_PUBBLICITA and parole_principali(testata + corpo) >= MIN_PAROLE_ADSENSE
    adsense = MON.script_adsense(SITO_ID, con_pub)
    corpo_tr = corpo + MON.riga_trasparenza(corpo, "it")
    contratti_piede = "".join(f'<li><a href="/{C[c]["slug"]}/">{h(C[c]["nome_breve"])}</a></li>' for c in ORDINE)
    testo = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="{GOOGLE_VERIFICA}">
<meta name="google-site-verification" content="{GOOGLE_VERIFICA_2}">{adsense}
<title>{h(titolo)}</title>
<meta name="description" content="{h(descrizione)}">
{f'<link rel="canonical" href="{url_pag}">' if indicizza else '<meta name="robots" content="noindex, follow">'}
<meta property="og:title" content="{h(titolo)}">
<meta property="og:description" content="{h(descrizione)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url_pag}">
<meta property="og:site_name" content="{NOME}">
<meta property="og:locale" content="it_IT">
<meta property="og:image" content="{URL_SITO}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#14233A">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/{FAVICON_FILE}" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/public-sans.woff2" as="font" type="font/woff2" crossorigin>
<script>{stile.TEMA_JS}</script>
<link rel="stylesheet" href="/assets/{CSS_FILE}">
{ld_html}
</head>
<body>
<a class="skip" href="#main">Vai al contenuto</a>
<header class="top"><div class="wrap">
<a class="logo" href="/">{LOGO}<span>Paga <b>CCNL</b></span></a>
<nav class="menu" aria-label="Principale">{menu_html(percorso)}</nav>
<button type="button" class="tema" data-tema aria-label="Tema chiaro o scuro">{ico("moon", "ico i-moon")}{ico("sun", "ico i-sun")}</button>
<details class="nav-m"><summary aria-label="Menu">{ico("menu")}</summary><nav aria-label="Principale">{menu_html(percorso)}</nav></details>
</div></header>
<main id="main">
{testata}
<div class="wrap">
{corpo_tr}
<p class="disclaimer">{DISCLAIMER}</p>
</div>
</main>
<footer><div class="wrap">
<div class="f-grid"><div>
<a class="logo" href="/">{LOGO}<span>Paga <b>CCNL</b></span></a>
<p><strong>{NOME}</strong> riporta i minimi dei contratti collettivi nazionali per livello, con la paga oraria calcolata con il divisore scritto
nel contratto. Ogni cifra viene da due fonti ufficiali confrontate al centesimo. È un sito indipendente: non è del CNEL, del Ministero del Lavoro,
di un sindacato o di un'associazione di imprese.</p>
</div><div>
<h2>Contratti</h2><ul>{contratti_piede}<li><a href="/colf-badanti/">Colf e badanti: guida per le famiglie</a></li>
<li><a href="/{INV.P_PRE}">Preavviso di dimissioni e licenziamento</a></li><li><a href="/{INV.P_TRE}">Tredicesima: calcolo per livello</a></li></ul>
</div><div>
<h2>Per chi assume</h2><ul><li><a href="/{AN.P_STRUMENTO}">Retribuzione per l'annuncio di lavoro</a></li><li><a href="/{AN.P_GUIDA}">Cosa scrivere nell'annuncio</a></li>
</ul>
</div><div>
<h2>Il sito</h2><ul><li><a href="/come-lavoriamo/">Come lavoriamo</a></li><li><a href="/come-lavoriamo/#segnala">Segnala un errore</a></li>
<li><a href="/chi-siamo/">Chi siamo</a></li><li><a href="/contatti/">Contatti</a></li><li><a href="/privacy/">Privacy</a></li></ul>
</div></div>
<p class="f-base">Importi lordi minimi, senza scatti, superminimi e integrativi. Informazioni generali, non consulenza del lavoro. I testi ufficiali
dei contratti sono nell'<a href="https://www.cnel.it/Archivio-Contratti" rel="noopener">archivio del CNEL</a>.</p>
</div></footer>
<script src="/assets/{JS_FILE}" defer></script>
{SCRIPT_CONTATORE}
</body>
</html>
"""
    con_link = testo
    testo = senza_link_tolti(testo)   # 5/12/2026: nessun link interno verso le pagine tolte (dati/rimozione.json)
    if indicizza:
        IMPRONTE[percorso] = impronta_contenuto(testo)
        if con_link != testo:
            IMPRONTE_ALT[percorso] = impronta_contenuto(con_link)
    dest = SITO / file
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(testo, encoding="utf-8")


# ---------------------------------------------------------------- lastmod vero per ogni pagina della sitemap (27/11/2026)
# Stesso metodo di Visa Income ed EsameB1 (studio-business/PIANO-VISITE-VISA-CCNL-2026-11-27.md, B1). Il registro dati/lastmod.json
# tiene per ogni pagina la data dell'ultima modifica del contenuto e la sua impronta: titolo, descrizione, JSON-LD e <main>.
# Fuori dall'impronta: menu, piede e CSS (uguali in tutte le pagine), le date di controllo e di lettura delle fonti (cambiano a ogni
# giro mensile anche se le cifre restano uguali), i nomi dei file in /assets/ (cambiano con il CSS) e i riquadri di rimando
# (annuncio di lavoro; preavviso e tredicesima).
# A ogni generazione: impronta uguale -> la data resta; diversa o pagina nuova -> data di oggi. Con CCNL_OGGI (prova di una data
# futura) il registro non si riscrive.
REGISTRO_LASTMOD = DATI / "lastmod.json"
IMPRONTE = {}
_RE_RIQUADRO = re.compile(r"<!--(annuncio|inverno)-->.*?<!--/\1-->", re.S)  # riquadri di rimando: annuncio di lavoro, preavviso e tredicesima
_RE_DATA_CONTROLLO = re.compile(r"(Controllato il|controllate il|Letto il|Ultimo aggiornamento:) (?:1°|\d{1,2}) [a-z]+ \d{4}")
_RE_ASSET = re.compile(r"(/assets/[a-z]+)\.[0-9a-f]{10}\.")


def impronta_contenuto(testo):
    date_c = {CONTROLLO.isoformat(), data_lunga(CONTROLLO)}
    for es in list(FONTI.values()) + list(PAGINE_UFF.values()):
        date_c |= {es["letto_il"], data_lunga(es["letto_il"])}
    testo = _RE_RIQUADRO.sub("", testo)
    testo = _RE_DATA_CONTROLLO.sub(r"\1 {data}", testo)
    testo = _RE_ASSET.sub(r"\1.", testo)
    for d_ in sorted(date_c, key=len, reverse=True):
        testo = testo.replace(d_, "{data}")
    tit = re.search(r"<title>(.*?)</title>", testo, re.S)
    des = re.search(r'<meta name="description" content="(.*?)">', testo, re.S)
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', testo, re.S)
    main_ = re.search(r'<main id="main">(.*?)</main>', testo, re.S)
    pezzi = [tit.group(1) if tit else "", des.group(1) if des else ""] + ld + [main_.group(1) if main_ else ""]
    return hashlib.sha256("\n".join(pezzi).encode("utf-8")).hexdigest()[:20]


def date_lastmod():
    reg = json.loads(REGISTRO_LASTMOD.read_text(encoding="utf-8"))["pagine"] if REGISTRO_LASTMOD.exists() else {}
    oggi = OGGI.isoformat()
    # 5/12/2026: tolti solo link verso pagine tolte -> il contenuto è quello di prima, la data non si muove (IMPRONTE_ALT)
    nuovo = {u: [reg[u][0] if u in reg and reg[u][1] in (IMPRONTE[u], IMPRONTE_ALT.get(u)) else oggi, IMPRONTE[u]] for u in URLS}
    if not os.environ.get("CCNL_OGGI"):
        REGISTRO_LASTMOD.write_text(json.dumps({
            "_nota": "Scritto da genera.py: percorso -> [data dell'ultima modifica del contenuto, impronta]. Non modificare a mano.",
            "pagine": dict(sorted(nuovo.items()))}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    return {u: v[0] for u, v in nuovo.items()}


def banda(eyebrow, titolo, sub, extra="", corta=False, icona="euro"):
    return f"""<section class="band{' corta' if corta else ''}"><div class="wrap band-in">{{bc}}
<p class="eyebrow">{ico(icona)}{h(eyebrow)}</p>
<h1>{h(titolo)}</h1>
<p class="sub">{sub}</p>{extra}
</div></section>"""


def faq_blocco(pid, rim, titolo="Domande frequenti"):
    voci = [x for x in FAQ if x["pagina"] == pid]
    if not voci:
        return "", None
    blocchi, ld, fine_tutte = [], [], []
    for x in voci:
        try:
            a = segnaposto(x["a"])
        except LookupError as e:
            # la risposta cita un aumento futuro che non c'è più (data passata) o un livello con la riga in vigore sospesa:
            # la domanda si salta finché non si riscrive in faq.json (o finché la riga torna pubblicabile)
            print(f"AVVISO: FAQ saltata «{x['q'][:50]}» ({e})", file=sys.stderr)
            continue
        blocco = f'<div class="faq"><h3>{h(x["q"])}</h3><p>{h(a)}{rim.ref(x["fonti"])}</p></div>'
        # 29/12/2026: se una cifra della risposta cambia al prossimo scatto, la risposta visibile cambia da sola quel giorno (data-dal /
        # data-fino, come le cifre in alto); se da quel giorno la risposta non si può più dare, sparisce. Il JSON-LD resta quello del giorno
        # della costruzione: cambia solo rigenerando.
        g = min((d_ for d_ in (prossimo_scatto(c_, L_) for c_, l_ in set(re.findall(r"\{([a-z]+)/([a-z0-9_]+):", x["a"])) if c_ != "domestico"
                                for L_ in C[c_]["livelli"] if L_["id"] == l_) if d_), default=None)
        if "{domestico/" in x["a"] and capodanno_domestico():
            g = min(g, capodanno_domestico()) if g else capodanno_domestico()
        if g:
            try:
                a2 = al_giorno(g, segnaposto, x["a"])
            except (LookupError, KeyError):
                a2 = None
            if a2 is None:
                blocco = fino_al(g, blocco)
            elif a2 != a:
                blocco = fino_al(g, blocco) + dal_giorno(g, f'<div class="faq"><h3>{h(x["q"])}</h3><p>{h(a2)}{rim.ref(x["fonti"])}</p></div>')
        blocchi.append(blocco)
        fine_tutte.append(g if g and a2 is None else None)
        ld.append({"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": a}})
    if not blocchi:
        return "", None
    html_ = f'<h2 id="faq">{h(titolo)}</h2><p class="small">Domande che le persone cercano davvero su Google, con la risposta presa dalle fonti.</p>' + "".join(blocchi)
    if fine_tutte and None not in fine_tutte and len(set(fine_tutte)) == 1:
        html_ = fino_al(fine_tutte[0], f'<div>{html_}</div>')   # 29/12/2026: nessuna risposta resta da quel giorno: sparisce anche il titolo
    return html_, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": ld}


def calcolatore(v, modo, mensilita, titolo, etichetta, max_ore, nota):
    """Riquadro del calcolo per ore settimanali (solo lordo). modo: prorata | orario52."""
    base = v["oraria"] if modo == "orario52" else v["mensile"]
    ore_def = 20 if modo == "orario52" else (30 if v["ore_norm"] >= 30 else v["ore_norm"])
    chips = [10, 20, 25, 30, 40] if modo == "orario52" else sorted({20, 24, 30, v["ore_norm"]})
    out = orario52(base, ore_def) if modo == "orario52" else prorata(base, ore_def, v["ore_norm"])
    return f"""<section class="card calc" data-calc data-modo="{modo}" data-cent="{cent(base)}" data-ore-normali="{v['ore_norm']}" data-mensilita="{mensilita}" aria-labelledby="calc-h">
<div class="calc-h"><h2 id="calc-h">{ico("calc")}{h(titolo)}</h2><span class="pill">Lordo</span></div>
<div class="calc-g"><div class="calc-in">
<label>{h(etichetta)}<input name="ore" type="number" inputmode="numeric" min="1" max="{max_ore}" step="1" value="{ore_def}"></label>
<div class="chips" role="group" aria-label="Ore settimanali">{"".join(f'<button type="button" data-ore="{o}" aria-pressed="{str(o == ore_def).lower()}">{o} ore</button>' for o in chips)}</div>
</div><div class="calc-out" aria-live="polite">
<div class="esito"><span>Minimo lordo al mese</span><b data-out>{euro(out)}</b></div>
<div class="esito sec"><span>Lordo in un anno ({mensilita} mensilità)</span><b data-out-annuo>{euro(out * mensilita)}</b></div>
</div></div>
<p class="calc-f">{nota}</p>
</section>"""


def tabella(intest, righe, caption="", num=None, classi=None, ids=None):
    num = num if num is not None else list(range(1, len(intest)))
    th = "".join(f'<th scope="col"{" class=\"n\"" if i in num else ""}>{x}</th>' for i, x in enumerate(intest))
    body = ""
    for k, r in enumerate(righe):
        cl = f' class="{classi[k]}"' if classi and classi[k] else ""
        cl += f' id="{ids[k]}"' if ids and ids[k] else ""
        body += f"<tr{cl}>" + "".join(f'<td{" class=\"n\"" if i in num else ""}>{x}</td>' for i, x in enumerate(r)) + "</tr>"
    cap = f"<caption>{caption}</caption>" if caption else ""
    return f'<div class="tab"><table class="dati">{cap}<thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def nota(testo, tipo="info", icona="info"):
    return f'<div class="nota {tipo}">{ico(icona)}<p>{testo}</p></div>'


def voci_txt(t):
    return ", ".join(f"{n.split(' (')[0] if n.split(' (')[0].isupper() else n.split(' (')[0].lower()} {euro(x)}" for n, x in t["parti"])


def nota_sospesa(cid, v):
    """Nota in alto quando la tranche in vigore non è pubblicabile e la pagina mostra l'ultima verificata."""
    if not v.get("sospese"):
        return ""
    t = v["sospese"][-1]
    if not (t.get("parti") and t.get("seconda_fonte_ok")):
        return nota(f'<strong>Cifra da aggiornare.</strong> Dal {data_lunga(t["dal"])} il contratto prevede un minimo più alto, ma la cifra nuova è scritta in una sola '
                    f'fonte: la pubblichiamo quando una seconda fonte ufficiale la conferma. Qui sotto resta l\'ultimo minimo verificato, del {data_lunga(v["dal"])}: '
                    'quello in vigore oggi è più alto.', "", "alert")
    somma = sum(D(x) for _, x in t["parti"])
    return nota(f'<strong>Cifra da aggiornare.</strong> Dal {data_lunga(t["dal"])} il contratto prevede: {h(voci_txt(t))} (voci uguali nel contratto e nelle '
                f'tabelle del Ministero). Il totale stampato nel contratto, {euro(t["totale"])}, non è però la somma di queste voci ({euro(somma)}): per la nostra regola '
                f'non lo pubblichiamo come minimo. Qui sotto resta l\'ultimo minimo verificato, del {data_lunga(v["dal"])}: quello in vigore oggi è più alto.', "", "alert")


def nota_calcolata(v, rim, oggi=None):
    """Nota della terza situazione: le due voci con le due fonti, la loro somma come conto nostro, il totale stampato diverso.
    oggi: valori mostrati nel resto della pagina, per il pezzo nascosto che il browser mostra dal giorno della tabella nuova."""
    t = v["voci"]
    fa, fb = C["logistica"]["fonte_a"], C["logistica"]["fonte_b"]
    b = t["fonte_b"]
    testo = (f'<strong>Totale calcolato da noi.</strong> Dal {data_lunga(t["dal"])} il contratto e le tabelle del Ministero riportano le stesse due voci: '
             f'{h(voci_txt(t))}{rim.ref([fa, fb])}. La loro somma, {euro(v["mensile"])}, è la {ETICHETTA_SOMMA}: la tabella del contratto stampa come totale '
             f'{euro(t["totale"])}, che non è la somma delle due voci{rim.ref(fa)}; il Ministero riporta le voci in importi annui (base {euro(b["annuo_base"])}, '
             f'EPA {euro(b["annuo_epa"])}){rim.ref(fb)}. La somma quindi non è una cifra stampata, e il totale stampato non torna con le voci: '
             'quando una fonte ufficiale chiarisce il totale, lo riportiamo qui.')
    if oggi:
        testo += (f' Il resto della pagina usa ancora la tabella precedente ({euro(oggi["mensile"])} al mese, dal {data_lunga(oggi["dal"])}) '
                  'fino al prossimo aggiornamento.')
    else:
        testo += f' L\'ultimo totale verificato, dal {data_lunga(v["ultimo"]["dal"])}, era {euro(v["ultimo"]["mensile"])}.'
    return nota(testo, "", "alert")


def domestico_vecchio():
    """True quando la tabella del lavoro domestico caricata è di un anno precedente (la nuova esce a gennaio)."""
    L0 = C["domestico"]["livelli"][0]
    return OGGI.year > date.fromisoformat(stato_livello("domestico", L0)[0]["dal"]).year


def capodanno_domestico():
    """29/12/2026: data ISO dalla quale la tabella caricata del lavoro domestico diventa «dell'anno prima», se arriva prima della prossima
    costruzione (1° gennaio prossimo, se la tabella nuova non è già nei dati); None se è già così o se non succede."""
    if domestico_vecchio():
        return None
    cap = date(OGGI.year + 1, 1, 1)
    return cap.isoformat() if al_giorno(cap, domestico_vecchio) else None


def dom_dicitura(ora, vecchia):
    """Parole che cambiano quando la tabella del lavoro domestico diventa dell'anno prima: subito, o dal 1° gennaio con data-poi."""
    if domestico_vecchio():
        return vecchia
    cap = capodanno_domestico()
    return poi(cap, ora, vecchia) if cap else ora


def nota_domestico():
    if not domestico_vecchio():
        # la tabella nuova esce a gennaio: dal 1° gennaio il browser mostra da solo la nota «Tabella dell'anno prima»
        capodanno = date(OGGI.year + 1, 1, 1)
        if not al_giorno(capodanno, domestico_vecchio):
            return ""  # la tabella dell'anno nuovo è già nei dati: nessuna nota da preparare
        return dal_giorno(capodanno.isoformat(), al_giorno(capodanno, nota_domestico))
    anno = date.fromisoformat(stato_livello("domestico", C["domestico"]["livelli"][0])[0]["dal"]).year
    return nota(f'<strong>Cifre del {anno}, non quelle in vigore oggi.</strong> Dal 1° gennaio {OGGI.year} i minimi sono più alti (aumento del contratto '
                f'più adeguamento ISTAT), ma la tabella ufficiale del {OGGI.year} non è pubblicata o non l\'abbiamo ancora letta: la carichiamo quando '
                f'il Ministero del Lavoro la pubblica e la copia depositata al CNEL la conferma.', "", "alert")


def nome_corto(L):
    return re.sub(r"\s*\(.*?\)", "", L["nome"]).replace(", ", " ")


def misurata(*frasi):
    """(frase, volume) della frase più cercata tra quelle date, se ha almeno MIN_VOLUME ricerche al mese; altrimenti (None, 0)."""
    m = max(((f, MISURE[f]) for f in frasi if MISURE.get(f, 0) >= MIN_VOLUME), key=lambda x: x[1], default=(None, 0))
    return m


def num_livello(L):
    """«4» per «4° livello», «quadro» per il Quadro (come si scrive nelle ricerche)."""
    return "quadro" if L["id"] == "q" else re.match(r"\d", L["nome"]).group(0)


# Lavoro domestico: nome usato nel titolo solo se è vero per il livello (profili dell'art. 9 in contratti_meta.json) e misurato.
# A e B: lavori domestici (pulizie, collaboratore familiare generico) -> «colf». BS, CS, DS: assistenza a persone -> «badante».
# C (cuoco) e D (maggiordomo, governante...) restano «colf e badanti» anche se «badante livello c» è cercato: lo spiega una FAQ.
NOME_DOMESTICO = {"a": "colf", "b": "colf", "bs": "badante", "cs": "badante", "ds": "badante"}


def scelta_livello(cid, L):
    """Titolo, h1 e frase misurata della pagina livello. Il modello del titolo segue la forma più cercata del contratto
    (misurata il 13/11/2026); la frase registrata è quella del livello, se ha volume."""
    m = C[cid]
    anno = date.fromisoformat(valori_pagina(cid, L)["dal"]).year
    frase, vol = None, 0
    if cid == "domestico":
        nl = L["nome"][0].lower() + L["nome"][1:]
        nome = NOME_DOMESTICO.get(L["id"])
        if nome:
            frase, vol = misurata(f"{nome} livello {L['id']}", f"livello {L['id']} {nome}", f"stipendio {nome} livello {L['id']}")
        if frase:
            sigla = L["id"].upper()
            esteso = re.sub(r"^Livello ", "", L["nome"])  # «C Super (CS)»
            h1 = f"{nome.capitalize()} livello {esteso}" if sigla != esteso else f"{nome.capitalize()} livello {sigla}"
            cands = [(f"{nome.capitalize()} livello {sigla}: paga oraria e stipendio {anno}", h1)]
        else:
            cands = [(f"{m['nome_titolo']} {nl}: paga oraria e stipendio {anno}", None), (f"{m['nome_titolo']} {nl}: paga e stipendio {anno}", None)]
    elif cid == "terziario":
        n = num_livello(L)
        frase, vol = misurata(f"ccnl commercio {n} livello" if n != "quadro" else "ccnl commercio quadro",
                              f"stipendio {n} livello commercio", f"{n} livello commercio")
        nome = "quadro" if n == "quadro" else L["nome"]
        cands = [(f"CCNL commercio {nome}: stipendio minimo e paga oraria {anno}", None)]
    elif cid == "metalmeccanici":
        frase, vol = misurata(f"livello {L['id']} metalmeccanico", f"ccnl metalmeccanici {L['id']}")
        cands = [(f"Livello {L['id'].upper()} metalmeccanico: stipendio minimo e paga oraria {anno}", None)]
    elif cid == "multiservizi":
        n = num_livello(L)
        frase, vol = misurata(f"ccnl multiservizi {n} livello")  # le forme più lunghe («contratto…», «…part time») non stanno nel titolo
        nome = "quadro" if n == "quadro" else L["nome"]
        cands = [(f"CCNL multiservizi {nome}: paga oraria e minimo {anno}", None)]
    else:  # logistica: nessuna forma per livello misurata (tutte 404 il 13/11/2026), titolo di prima
        cands = [(f"{L['nome']} {m['nome_titolo']}: paga oraria e minimo {anno}", None), (f"{nome_corto(L)} {m['nome_titolo']}: paga oraria e minimo {anno}", None),
                 (f"{nome_corto(L)} {m['nome_titolo']}: minimo {anno}", None)]
    for t, h1 in cands:
        if len(t) <= 65:
            return {"titolo": t, "h1": h1 or t.split(":")[0], "frase": frase, "volume": vol}
    raise SystemExit(f"titolo troppo lungo: {cands[-1][0]}")


def registra_titolo(percorso, titolo, h1, frase, volume):
    if frase and (frase not in MISURE or MISURE[frase] != volume or volume < MIN_VOLUME):
        raise SystemExit(f"{percorso}: frase «{frase}» senza il volume misurato")
    TITOLI_MISURATI[percorso] = {"titolo": titolo, "h1": h1, "frase": frase, "volume": volume}


def descr_livello(cid, L, v):
    m = C[cid]
    if cid == "domestico":
        cv = (f"{euro(v['conv_tot'])} al mese convivente con l'indennità di funzione" if v["ind"] else f"{euro(v['conv'])} al mese convivente")
        nome = NOME_DOMESTICO.get(L["id"]) if scelta_livello(cid, L)["frase"] else None
        anno = date.fromisoformat(v["dal"]).year  # anno della tabella mostrata, non quello di oggi
        if nome:
            cands = [f"{nome.capitalize()} livello {L['id'].upper()} nel {anno}: {euro(v['oraria'])} l'ora per chi lavora a ore, {cv}. Calcolo per ore e fonti ufficiali.",
                     f"{nome.capitalize()} livello {L['id'].upper()} {anno}: {euro(v['oraria'])} l'ora non convivente, {cv}. Calcolo per ore e fonti."]
        else:
            cands = [f"{L['nome']} del lavoro domestico nel {anno}: {euro(v['oraria'])} l'ora non convivente, {cv}. Calcolo per ore e fonti ufficiali.",
                     f"{L['nome']} colf e badanti {anno}: {euro(v['oraria'])} l'ora, {cv}. Calcolo per ore e fonti."]
    elif v.get("calcolata"):
        testa = scelta_livello(cid, L)["h1"]
        cands = [f"{testa}: dal {data_lunga(v['dal'])} minimo ed EPA fanno {euro(v['mensile'])} al mese (somma delle due voci, conto nostro); il totale stampato è diverso.",
                 f"{nome_corto(L)} {m['nome_titolo']}: dal {data_lunga(v['dal'])} minimo ed EPA fanno {euro(v['mensile'])} (somma nostra delle due voci)."]
    elif v["sospese"]:
        # riga in vigore sospesa («Cifra da aggiornare»): la descrizione non presenta l'ultimo minimo verificato come quello di oggi
        testa = scelta_livello(cid, L)["h1"]
        cands = [f"{testa}: ultimo minimo verificato {euro(v['mensile'])} lordi al mese (dal {data_lunga(v['dal'])}); quello in vigore oggi è più alto. Fonti ufficiali.",
                 f"{nome_corto(L)} {m['nome_titolo']}: ultimo minimo verificato {euro(v['mensile'])} (dal {data_lunga(v['dal'])}); oggi è più alto."]
    elif cid in ("terziario", "metalmeccanici"):
        testa = scelta_livello(cid, L)["h1"]
        mens = m["mensilita"]["valore"]
        cands = [f"{testa}: stipendio minimo {euro(v['mensile'])} lordi al mese dal {data_lunga(v['dal'])}, {euro(v['oraria'])} l'ora (divisore {m['divisore_orario']['valore']}), {mens} mensilità e part time.",
                 f"{testa}: stipendio minimo {euro(v['mensile'])} lordi al mese dal {data_lunga(v['dal'])}, {euro(v['oraria'])} l'ora, part time e aumenti."]
    else:
        cands = [f"{L['nome']} del CCNL {m['nome_breve'].lower()}: minimo {euro(v['mensile'])} dal {data_lunga(v['dal'])}, {euro(v['oraria'])} l'ora (divisore {m['divisore_orario']['valore']}), part time e aumenti.",
                 f"{nome_corto(L)} CCNL {m['nome_breve'].lower()}: {euro(v['mensile'])} al mese dal {data_lunga(v['dal'])}, {euro(v['oraria'])} l'ora, part time e aumenti.",
                 f"{nome_corto(L)} {m['nome_titolo']}: {euro(v['mensile'])} al mese, {euro(v['oraria'])} l'ora, part time e aumenti."]
    for t in cands:
        if 70 <= len(t) <= 160:
            return t
    raise SystemExit(f"descrizione fuori misura: {cands}")


# ---------------------------------------------------------------- chi è inquadrato (testo del contratto, dati/contratti_meta.json → inquadramento)
# Il testo viene da raccolta/declaratorie.py, copiato dal documento ufficiale; verifica.py controlla che ogni citazione sia nel testo grezzo.
# Note nostre della vecchia citazione breve che dicono qualcosa in più del testo citato (parametro della pagina, indennità fuori dal minimo).
NOTE_DA_TENERE = {("multiservizi", "2"), ("multiservizi", "q"), ("logistica", "q"), ("logistica", "i_p110"), ("logistica", "i_p116"),
                  ("logistica", "l_p110"), ("logistica", "l_p116"), ("logistica", "l_p119")}


def _gli(n):
    """Articolo davanti a un numero scritto in cifre: «gli 8», «gli 11», «i 9»."""
    return "gli" if str(n).startswith(("8", "11")) else "i"


def _dove(t):
    """Riferimento da mettere tra parentesi: le parentesi interne diventano virgole."""
    return re.sub(r"\s*\(([^()]*)\)", r", \1", t)


def _parametro(pr):
    """Valore del parametro scritto come nel contratto: «201», «132,5»."""
    v = pr["valore"]
    return str(int(v)) if float(v).is_integer() else str(v).replace(".", ",")


def _testo_q(x):
    return x["testo"] if isinstance(x, dict) else x


def _lista(voci, tag="ul"):
    return f'<{tag}>' + "".join(f"<li>{h(_testo_q(x))}</li>" for x in voci) + f"</{tag}>"


def _q(t):
    """Testo del contratto citato dentro una frase: <q> lo tiene fuori dal conteggio delle parole nostre (cancello della pubblicità)."""
    return f"<q>{h(_testo_q(t))}</q>"


def citazione(paragrafi, dopo=""):
    """Testo del contratto a blocchi: sempre dentro <blockquote>, così il cancello della pubblicità non lo conta come testo nostro."""
    return '<blockquote class="legge">' + "".join(f"<p>{h(_testo_q(p))}</p>" for p in paragrafi) + dopo + "</blockquote>"


# 29/12/2026 (revisione indipendente del 29/12): nella pagina livello resta solo la declaratoria del livello, citata, al massimo
# MAX_PAROLE_DECLARATORIA parole con il rimando all'articolo. Gli elenchi lunghi dei profili (per esempio i 34 dell'art. 115 del commercio)
# non si copiano più in ogni pagina: passano in UNA tabella «profilo → livello» nella pagina del contratto (tabella_profili), con
# etichette brevi tagliate dal testo del contratto (etichette_profilo). Periodo di prova, note a verbale, norme transitorie e passaggi
# restano nel documento ufficiale (link nelle fonti). verifica.py ritrova ogni pezzo citato e ogni etichetta nel testo ufficiale.
MAX_PAROLE_DECLARATORIA = 100


def _taglia_parole(t, k):
    """L'inizio di t entro k parole, tagliato all'ultimo punto, punto e virgola, due punti o virgola; None se non c'è un taglio utile."""
    parole = t.split()
    if len(parole) <= k:
        return t
    pezzo = " ".join(parole[:k])
    for seg in (". ", "; ", ": ", ", "):
        pos = pezzo.rfind(seg.strip())
        if pos > len(pezzo) // 3:
            return pezzo[:pos].rstrip(" ,;:")
    return None


def declaratoria_breve(q):
    """Pezzi del contratto che descrivono il livello, in tutto al massimo MAX_PAROLE_DECLARATORIA parole: i paragrafi della declaratoria
    (con le alternative che la completano) o, se il livello non ne ha una (lavoro domestico AS, BS, CS, DS), i profili dell'art. 9.
    Un paragrafo che non sta nel limite è tagliato a fine frase o a un segno di punteggiatura e chiuso da «[…]»."""
    pezzi = [_testo_q(x) for x in q.get("declaratoria", [])] + [_testo_q(x) for x in q.get("alternative", [])]
    if not pezzi:
        pezzi = [_testo_q(e) for g in q.get("profili", []) for e in g["esempi"]]
    out, n = [], 0
    for t in pezzi:
        w = len(t.split())
        if n + w <= MAX_PAROLE_DECLARATORIA:
            out.append(t)
            n += w
            continue
        if MAX_PAROLE_DECLARATORIA - n >= 20:
            cut = _taglia_parole(t, MAX_PAROLE_DECLARATORIA - n)
            if cut:
                out.append(cut + " […]")
        elif not out:
            out.append(_taglia_parole(t, MAX_PAROLE_DECLARATORIA) + " […]")
        break
    return out


def inquadramento_html(cid, L, rim):
    """Sezione «Chi è inquadrato»: la declaratoria del livello citata (<blockquote>), il parametro e l'aggancio sono testo nostro."""
    q = L.get("inquadramento")
    out = '<h2 id="chi">Chi è inquadrato a questo livello</h2>'
    if not q:
        return out + ('<p>Nel testo del contratto che abbiamo non c\'è una descrizione di questo livello: per questo non riportiamo mansioni '
                      'né esempi.</p>')
    r = rim.ref(q["fonte"])
    nome = L["nome"][0].lower() + L["nome"][1:] if cid == "domestico" else L["nome"]
    par = q.get("parametro")
    dove = h(_dove(q["dove"]))
    pezzi = declaratoria_breve(q)
    solo_profili = not q.get("declaratoria") and not q.get("alternative")
    if q.get("lettera") and q.get("qualifica"):
        testa = f'Personale viaggiante, qualifica {q["qualifica"]}, lettera {q["lettera"]}' + (f' (parametro {h(_parametro(par))})' if par else "")
        out += f'<p>{testa}. Il contratto ({dove}) descrive così questi conducenti:{r}</p>'
    elif q.get("campo"):
        out += f'<p>Il contratto ({dove}) mette il {h(nome)} nel {_q(q["campo"])} e lo descrive così:{r}</p>'
    elif solo_profili:
        out += (f'<p>Il contratto ({dove}) non ha una descrizione a parte per il {h(nome)}: indica '
                f'{"il profilo che vi appartiene" if len(pezzi) == 1 else "i profili che vi appartengono"}.{r}</p>')
    elif par:
        out += f'<p>Parametro {h(_parametro(par))} nella scala del contratto. Il testo ({dove}) descrive così il {h(nome)}:{r}</p>'
    else:
        out += f'<p>Il testo del contratto ({dove}) descrive così il {h(nome)}:{r}</p>'
    out += (citazione([], _lista(pezzi)) if solo_profili else citazione(pezzi))
    if any(p_.endswith("[…]") for p_ in pezzi):
        out += f'<p class="small">Il testo continua nel documento ufficiale ({dove}).{r}</p>'
    if q.get("profili") and not solo_profili:
        n = len(etichette_livello(q))
        out += (f'<p>Gli esempi di mansioni che il contratto mette a questo livello ({n}) sono nella tabella '
                f'<a href="/{pagina_url(cid)}#profili">profilo → livello</a> della pagina del contratto, insieme a quelli degli altri livelli.</p>')
    dec = L.get("declaratoria") or {}
    if dec.get("nota") and (cid, L["id"]) in NOTE_DA_TENERE:
        nota = dec["nota"]
        if L["id"].startswith(("i_", "l_")) and "Questa pagina riguarda" in nota:
            nota = nota[nota.index("Questa pagina riguarda"):]
        out += f'<p class="small">{h(nota)}{rim.ref(dec["fonte"])}</p>'
    return out


_RE_PARENTESI = re.compile(r"\s*\([^()]*\)")


_PAROLE_VUOTE = {"che", "quali", "quale", "di", "del", "della", "delle", "dei", "degli", "a", "al", "alla", "ai", "per", "con", "in", "e", "ed", "o",
                 "il", "lo", "la", "i", "gli", "le", "cui", "da", "gestisce"}


def _accorcia(x):
    """Un pezzo di etichetta entro 12 parole: taglio alla prima virgola o a un trattino, se il pezzo resta sensato; altrimenti
    le prime parole fino a 10 con «…». Il pezzo non finisce mai con una parola vuota («che», «di»…)."""
    parole = x.split()
    if len(parole) <= 12:
        return x
    for sep in (",", " – ", " - "):
        if sep in x:
            cand = x.split(sep)[0].strip()
            if sep != ",":
                cand = sep.join(y for y in x.split(sep)[:2]).strip() if len(cand.split()) < 3 else cand
            if 2 <= len(cand.split()) <= 12 and cand.split()[-1].lower() not in _PAROLE_VUOTE:
                return cand
    corte = parole[:10]
    while corte and corte[-1].lower().strip(",;:") in _PAROLE_VUOTE:
        corte.pop()
    return " ".join(corte).rstrip(" ,;:-–") + "…"


def etichette_profilo(t):
    """Etichette brevi di un profilo del contratto, fatte solo di parole del suo testo (nessuna parola nostra dentro l'etichetta): la
    parte prima della definizione («Addetto alle pulizie. Svolge…», «pompista specializzato: attende…»), senza parentesi, divisa ai
    punti e virgola; dove il testo è un elenco dopo i due punti («operai qualificati quali: elettricisti, falegnami…») ogni voce
    dell'elenco diventa un'etichetta. Un pezzo oltre 12 parole si accorcia (_accorcia)."""
    t = re.split(r"\.\s+(?=[A-ZÀ-Ú])", t, maxsplit=1)[0]
    testa, due, coda = t.partition(":")
    testa = _RE_PARENTESI.sub("", testa).strip()
    pezzi = None
    if due:
        voci = [x.strip(" .") for x in re.split(r"[,;]", _RE_PARENTESI.sub("", coda)) if x.strip(" .")]
        vuota = testa.split()[-1].lower() in _PAROLE_VUOTE if testa.split() else False
        if voci and all(len(x.split()) <= 6 for x in voci) and (len(testa.split()) > 6 or vuota):
            voci = [re.sub(r"^(?:e|ed|o)\s+", "", x) for x in voci]
            pezzi = voci if len(testa.split()) > 6 else [f"{testa} {x}" for x in voci]
    if pezzi is None:
        pezzi = testa.split(";")
    out = []
    for x in pezzi:
        x = _accorcia(_RE_PARENTESI.sub("", x).strip(" .,;:-–"))
        if not x:
            continue
        x = x[0].upper() + x[1:]
        if x not in out:
            out.append(x)
    return out


def etichette_livello(q):
    out = []
    for g in q.get("profili", []):
        for e in g["esempi"]:
            for x in etichette_profilo(_testo_q(e)):
                if x.lower().startswith("altre qualifiche di valore equivalente"):   # 29/12/2026: frase di chiusura dell'elenco, non un profilo
                    continue
                if x not in out:
                    out.append(x)
    return out


def tabella_profili(cid, rim):
    """Pagina del contratto: una sola tabella «profilo → livello» con le etichette brevi di tutti i profili del contratto, in ordine
    alfabetico. Il livello è un link alla sua pagina, o alla sua riga nella tabella dei minimi qui sopra se la pagina non c'è."""
    import unicodedata
    righe, fonti, dove = [], [], []
    for L in C[cid]["livelli"]:
        q = L.get("inquadramento") or {}
        if not q.get("profili"):
            continue
        fonti.append(q["fonte"])
        dove.append(_dove(q["dove"]))
        pubblicato = L in livelli_pubblicati(cid)
        if pubblicato and ha_pagina(cid, L):
            cella = f'<a href="/{pagina_url(cid, L)}">{h(L["nome"])}</a>'
        elif pubblicato:
            cella = f'<a href="#{ancora_livello(L)}">{h(L["nome"])}</a>'
        else:
            cella = h(L["nome"]) + ' <span class="small">(cifra non pubblicata)</span>'
        for x in etichette_livello(q):
            righe.append((x, cella))
    if not righe:
        return ""
    chiave = lambda r: unicodedata.normalize("NFD", r[0].lower()).encode("ascii", "ignore").decode()  # noqa: E731
    righe.sort(key=chiave)
    dove = list(dict.fromkeys(dove))
    out = '<h2 id="profili">Profilo → livello: in quale livello è una mansione</h2>'
    out += (f'<p>I {len(righe)} profili che il contratto usa come esempi ({h(", ".join(dove))}), in ordine alfabetico, con il livello in cui li mette. '
            f'L\'etichetta è l\'inizio del testo del contratto, accorciato: la descrizione completa di ogni profilo è nel documento ufficiale.'
            f'{rim.ref(list(dict.fromkeys(fonti)))}</p>')
    out += (f'<details class="profili"><summary>Mostra la tabella dei {len(righe)} profili</summary>'
            + tabella(["Profilo (in breve)", "Livello"], [(h(a), b) for a, b in righe], num=[]) + '</details>')
    return out


def posto_e_vicini_dom(L, v):
    """Lavoro domestico: posto del livello per paga oraria e differenze con i livelli vicini della tabella (dati del sito)."""
    pub = livelli_pubblicati("domestico")
    vals = {x["id"]: valori("domestico", x)["oraria"] for x in pub}
    k = sorted(pub, key=lambda x: vals[x["id"]]).index(L) + 1
    parti = []
    for x in vicini("domestico", L):
        if x:
            d_ = vals[x["id"]] - v["oraria"]
            parti.append(f'il {h(x["nome"][0].lower() + x["nome"][1:])} ha {euro(abs(d_))} l\'ora {"in più" if d_ > 0 else "in meno"}')
    return (f'<p>Con {euro(v["oraria"])} l\'ora il {h(L["nome"][0].lower() + L["nome"][1:])} è il {k}° {"degli" if _gli(len(pub)) == "gli" else "dei"} {len(pub)} livelli per paga oraria, dal più basso.'
            + (" Nella tabella, " + " e ".join(parti) + "." if parti else "") + "</p>")


def posto_e_vicini(cid, L, v):
    """Due frasi vere prese dai dati del sito: posto del livello per minimo mensile e differenze con i livelli vicini della tabella."""
    pub = [x for x in livelli_pubblicati(cid) if x.get("gruppo_nome") == L.get("gruppo_nome")]
    vals = {x["id"]: valori_pagina(cid, x)["mensile"] for x in pub}
    ordine = sorted(pub, key=lambda x: vals[x["id"]])
    k = ordine.index(L) + 1
    g = f' del gruppo «{h(L["gruppo_nome"])}»' if L.get("gruppo_nome") else ""
    # 29/12/2026: nella terza situazione le cifre confrontate sono somme delle due voci calcolate da noi, non totali verificati
    suff = (" della tabella, dove il minimo è la somma delle due voci calcolata da noi" if any(valori_pagina(cid, x).get("calcolata") for x in pub)
            else " con le cifre verificate")
    if k == 1:
        pos = f"il minimo più basso tra {_gli(len(pub))} {len(pub)} livelli{g}{suff}"
    elif k == len(pub):
        pos = f"il minimo più alto tra {_gli(len(pub))} {len(pub)} livelli{g}{suff}"
    else:
        pos = f"il {k}° minimo dal basso tra {_gli(len(pub))} {len(pub)} livelli{g}{suff}"
    pre, dopo = vicini(cid, L)
    parti = []
    for x in (pre, dopo):
        if not x:
            continue
        d_ = vals[x["id"]] - v["mensile"]
        pr = (x.get("inquadramento") or {}).get("parametro")
        pp = f' (parametro {h(_parametro(pr))})' if pr else ""
        parti.append(f'il {h(x["nome"])}{pp} ha {euro(abs(d_))} al mese {"in più" if d_ > 0 else "in meno"}')
    frase = f'<p>Con {euro(v["mensile"])} il {h(L["nome"])} ha {pos}.'
    if parti:
        frase += " Nella tabella, " + " e ".join(parti) + "."
    return frase + "</p>"


# ---------------------------------------------------------------- pagina livello (contratti con divisore)
def vicini(cid, L):
    pub = livelli_pubblicati(cid)
    i = pub.index(L)
    gruppo = L.get("gruppo_nome")
    pre = [x for x in pub[:i] if x.get("gruppo_nome") == gruppo]
    dopo = [x for x in pub[i + 1:] if x.get("gruppo_nome") == gruppo]
    return (pre[-1] if pre else None), (dopo[0] if dopo else None)


def pagina_livello(cid, L):
    m = C[cid]
    v = valori_pagina(cid, L)
    rim = Rimandi()
    fa, fb = m["fonte_a"], m["fonte_b"]
    cur = v["cur"]
    div_o, div_g = m["divisore_orario"], m.get("divisore_giornaliero")
    mens = m["mensilita"]["valore"]
    # cifre in alto
    def cifre_html(v):
        if v.get("calcolata"):
            t = v["voci"]
            voci = "".join(f'<div class="cifra"><b>{euro(x)}</b><span>{h(n.split(" (")[0] if n.split(" (")[0].isupper() else n.split(" (")[0].lower())}, '
                           'voce del contratto e del Ministero</span></div>' for n, x in t["parti"])
            return (f'<div class="card cifre pull">'
                    f'<div class="cifra main"><b>{euro(v["mensile"])}</b><span>{ETICHETTA_SOMMA}, al mese dal {data_lunga(v["dal"])}</span></div>'
                    + voci +
                    f'<div class="cifra"><b>{euro(t["totale"])}</b><span>totale stampato nella tabella del contratto: non è la somma delle voci</span></div>'
                    f'<p class="asof">{ico("check")} Voci uguali in due fonti ufficiali{rim.ref([fa, fb])}; la somma è un conto nostro. '
                    f'Controllato il {data_lunga(data_controllo([fa, fb]))}.</p></div>')
        return (f'<div class="card cifre pull">'
                f'<div class="cifra main"><b>{euro(v["mensile"])}</b><span>minimo lordo al mese, dal {data_lunga(v["dal"])}</span></div>'
                f'<div class="cifra"><b>{euro(v["oraria"])}</b><span>paga oraria lorda (÷ {div_o["valore"]})</span></div>'
                + (f'<div class="cifra"><b>{euro(v["giornaliera"])}</b><span>paga giornaliera (÷ {div_g["valore"]})</span></div>' if v.get("giornaliera") else
                   f'<div class="cifra"><b>{m["ore"]["valore"]} ore</b><span>orario settimanale del contratto</span></div>')
                + f'<div class="cifra"><b>{euro(v["annuo"])}</b><span>minimo lordo annuo ({mens} mensilità)</span></div>'
                f'<p class="asof">{ico("check")} Stessa cifra in due fonti ufficiali{rim.ref([fa, fb])}. Controllato il {data_lunga(data_controllo([fa, fb]))}.</p></div>')
    cifre = cifre_html(v)
    corpo = cifre + (nota_calcolata(v, rim) if v.get("calcolata") else nota_sospesa(cid, v))
    # prossimo scatto: il pezzo del giorno della nuova tabella è già nella pagina, nascosto fino a quella data
    scatto = prossimo_scatto(cid, L)
    cambia_posto = False
    if scatto:
        v2 = al_giorno(scatto, valori_pagina, cid, L)
        cambia_posto = (v2.get("calcolata") and not v["sospese"]) or (not v2["sospese"] and (not v["sospese"] or v.get("calcolata")))
        if v2.get("calcolata") and not v["sospese"]:
            # voci verificate, totale calcolato: da quel giorno in alto le due voci e la loro somma (conto nostro), con la nota
            corpo = fino_al(scatto, cifre) + dal_giorno(scatto, cifre_html(v2)) + dal_giorno(scatto, nota_calcolata(v2, rim, v))
        elif v2["sospese"] and not v["sospese"]:
            # la tabella nuova non passa i controlli: da quel giorno compare la nota «Cifra da aggiornare» (la cifra in alto resta l'ultima verificata)
            corpo = cifre + dal_giorno(scatto, nota_sospesa(cid, v2))
        elif not v2["sospese"] and (not v["sospese"] or v.get("calcolata")):
            fine = date.fromisoformat(scatto) - timedelta(days=1)
            prima = f'la {ETICHETTA_SOMMA} della tabella precedente' if v.get("calcolata") else "la tabella precedente"
            avviso_scatto = nota(f'<strong>Minimo aggiornato dal {data_lunga(scatto)}.</strong> Il resto della pagina usa ancora {prima} '
                                 f'({euro(v["mensile"])} al mese, fino al {data_lunga(fine)}) fino al prossimo aggiornamento.', "", "alert")
            corpo = (fino_al(scatto, cifre) + fino_al(scatto, nota_calcolata(v, rim)) if v.get("calcolata") else fino_al(scatto, cifre)) \
                + dal_giorno(scatto, cifre_html(v2)) + dal_giorno(scatto, avviso_scatto)
    if cambia_posto:
        # 29/12/2026: anche la frase sul posto del livello cambia da sola il giorno della tabella nuova (stesso meccanismo delle cifre)
        p_ora, p_poi = posto_e_vicini(cid, L, v), al_giorno(scatto, posto_e_vicini, cid, L, v2)
        corpo += p_ora if p_ora == p_poi else fino_al(scatto, p_ora) + dal_giorno(scatto, p_poi)
    else:
        corpo += posto_e_vicini(cid, L, v)
    corpo += inquadramento_html(cid, L, rim)
    # voci
    corpo += f'<h2 id="voci">Le voci del minimo mensile</h2>'
    def voci_html(v):
      corpo = ""
      if v.get("calcolata"):
        t_ = v["voci"]
        corpo += f'<p>Tabella del contratto dal {data_lunga(v["dal"])}.{rim.ref([fa, fb])}</p>'
        corpo += tabella(["Voce", "Importo mensile"], [(h(n), euro(x)) for n, x in t_["parti"]] +
                         [(f"<strong>{ETICHETTA_SOMMA.capitalize()}</strong>", f"<strong>{euro(v['mensile'])}</strong>"),
                          ("Totale stampato nella tabella del contratto", euro(t_["totale"]))])
        b_ = t_["fonte_b"]
        corpo += (f'<p class="small">{ico("check")} Controllo: le due voci sono uguali nel contratto e negli importi annui del Ministero '
                  f'(base {euro(b_["annuo_base"])}, EPA {euro(b_["annuo_epa"])}, divisi per 12).{rim.ref([fa, fb])} Il totale stampato nel contratto, '
                  f'{euro(t_["totale"])}, non è la loro somma ({euro(v["mensile"])}): per questo il minimo di questa pagina è la {ETICHETTA_SOMMA}, '
                  f'non una cifra stampata in una delle due fonti.{rim.ref(fa)}</p>')
      else:
        righe = [(h(n), euro(x)) for n, x in v["cur"]["parti"]]
        corpo += f'<p>{"Ultima tabella verificata, dal" if v["sospese"] else "Tabella in vigore dal"} {data_lunga(v["dal"])}.{rim.ref(fa)}</p>'
        t = tabella(["Voce", "Importo mensile"], righe + [("<strong>Totale</strong>", f"<strong>{euro(v['mensile'])}</strong>")])
        corpo += t + verifica_frase(cid, L, v["cur"], rim)
      return corpo

    def cambia(ora, dopo, tag="div"):
        """29/12/2026: pezzo che il giorno della tabella nuova lascia il posto alla sua versione con le cifre nuove (data-fino / data-dal)."""
        if not cambia_posto or ora == dopo:
            return ora
        return fino_al(scatto, f"<{tag}>{ora}</{tag}>") + dal_giorno(scatto, f"<{tag}>{dopo}</{tag}>")
    corpo += cambia(voci_html(v), voci_html(v2) if cambia_posto else "")
    if cid == "terziario":
        corpo += f'<p class="small">{h(m["terzo_elemento"]["testo"])}{rim.ref(fa)}</p>'
    if cid == "multiservizi" and cur.get("edr"):
        corpo += (f'<p class="small">Le tabelle dell\'accordo stampano a parte anche l\'E.D.R. di {euro(cur["edr"])} al mese (elemento distinto della retribuzione), '
                  f'che qui non è sommato al minimo.{rim.ref(fb)}</p>')
    if cid == "logistica":
        corpo += (f'<p class="small">{h(m["edr"]["testo"])}{rim.ref(m["edr"]["fonte"])}</p>')
    if cid == "metalmeccanici":
        corpo += ('<p class="small">Nel minimo tabellare è già compresa l\'ex indennità di contingenza (art. 5). Non sono compresi gli scatti biennali, '
                  f'l\'elemento perequativo e i 250 euro l\'anno di strumenti di welfare previsti dal rinnovo.{rim.ref(["cnel_157071", "fm_accordo_2025"])}</p>')
    # paga oraria e giornaliera
    # i divisori sono spiegati una volta nella pagina del contratto (#regole): qui solo i conti del livello
    corpo += '<h2 id="oraria">Paga oraria e giornaliera</h2>'
    if v.get("calcolata"):
        corpo += f'<p>Le cifre qui sotto partono dalla {ETICHETTA_SOMMA}, {euro(v["mensile"])} al mese.</p>'
    corpo += f'<div class="formula">{euro(v["mensile"])} ÷ {div_o["valore"]} = <strong>{euro(v["oraria"])}</strong> l\'ora{rim.ref(div_o["fonte"])}</div>'
    if v.get("giornaliera"):
        extra5 = (f'<small>Con il divisore {div_g["valore_alt"]}: {euro(v["mensile"])} ÷ {div_g["valore_alt"]} = {euro(v["giornaliera_alt"])}.</small>' if v.get("giornaliera_alt") else "")
        corpo += f'<div class="formula">{euro(v["mensile"])} ÷ {div_g["valore"]} = <strong>{euro(v["giornaliera"])}</strong> al giorno{rim.ref(div_g["fonte"])}{extra5}</div>'
    corpo += f'<p>Quale divisore usare: <a href="/{pagina_url(cid)}#regole">regole del contratto</a>.</p>'
    # calcolatore
    corpo += calcolatore(v, "prorata", mens, "Part time: il minimo per le tue ore", "Ore settimanali", v["ore_norm"],
                         f"Minimo × ore ÷ {v['ore_norm']}. Il calcolo avviene nel tuo browser.")
    corpo += AD
    righe_p = [(f"{o} ore" + (" (tempo pieno)" if o == v["ore_norm"] else ""), euro(x), euro(x * mens)) for o, x in v["p"].items()]
    corpo += '<h2 id="part-time">Il minimo a 20, 24, 30 ore e a tempo pieno</h2>'
    corpo += tabella(["Ore settimanali", "Minimo al mese", f"In un anno ({mens} mensilità)"], righe_p)
    # annuo
    corpo += '<h2 id="annuo">Minimo lordo annuo</h2>'
    corpo += (f'<div class="formula">{euro(v["mensile"])} × {mens} = <strong>{euro(v["annuo"])}</strong>'
              f'<small>{mens} mensilità: {h(m["mensilita"]["dove"])}{rim.ref(m["mensilita"]["fonte"])}</small></div>')
    corpo += AN.riquadro(sys.modules[__name__], cid, L) + INV.riquadro(sys.modules[__name__], cid, L)
    # aumenti futuri e storico
    corpo += aumenti_html(cid, L, v, rim)
    # vicini
    pre, dopo = vicini(cid, L)
    if pre or dopo:
        rr, cl = [], []
        for x, qui in [(pre, False), (L, True), (dopo, False)]:
            if not x:
                continue
            vx = valori_pagina(cid, x)
            nome = h(x["nome"]) if qui else f'<a href="/{pagina_url(cid, x)}">{h(x["nome"])}</a>'
            diff = "" if qui else (("+" if vx["mensile"] > v["mensile"] else "") + euro(vx["mensile"] - v["mensile"]))
            rr.append((nome, euro(vx["mensile"]), euro(vx["oraria"]), diff))
            cl.append("qui" if qui else "")
        corpo += '<h2 id="vicini">Confronto con i livelli vicini</h2>'
        corpo += tabella(["Livello", "Minimo al mese", "Paga oraria", "Differenza al mese"], rr, classi=cl)
    # con una tranche sospesa le risposte pronte (testo e JSON-LD) direbbero una cifra superata: non si pubblicano
    faq_html, faq_ld = ("", None) if v["sospese"] else faq_blocco(f"{cid}/{L['id']}", rim)
    corpo += faq_html
    corpo += f'<h2 id="altri">Gli altri livelli del contratto</h2>' + lista_livelli(cid, L)
    corpo += rim.elenco()
    sc = scelta_livello(cid, L)
    titolo = sc["titolo"]
    registra_titolo(pagina_url(cid, L), titolo, sc["h1"], sc["frase"], sc["volume"])
    if v.get("calcolata"):
        sub = (f'Dal <strong>{data_lunga(v["dal"])}</strong>: {h(voci_txt(v["voci"]))}, in tutto {euro(v["mensile"])} al mese, {ETICHETTA_SOMMA}; '
               f'il totale stampato nel contratto è diverso. {h(m["nome"])}, codice CNEL {m["codice_cnel"]}.')
    else:
        sub = (f'{"Ultimo minimo verificato, dal" if v["sospese"] else "Minimo in vigore dal"} <strong>{data_lunga(v["dal"])}</strong>: {euro(v["mensile"])} lordi al mese, {euro(v["oraria"])} l\'ora. '
               f'{h(m["nome"])}, codice CNEL {m["codice_cnel"]}.')
    if cambia_posto:
        # 29/12/2026: anche la riga sotto il titolo cambia da sola il giorno della tabella nuova
        if v2.get("calcolata"):
            sub2 = (f'Dal <strong>{data_lunga(v2["dal"])}</strong>: {h(voci_txt(v2["voci"]))}, in tutto {euro(v2["mensile"])} al mese, {ETICHETTA_SOMMA}; '
                    f'il totale stampato nel contratto è diverso. {h(m["nome"])}, codice CNEL {m["codice_cnel"]}.')
        else:
            sub2 = (f'Minimo in vigore dal <strong>{data_lunga(v2["dal"])}</strong>: {euro(v2["mensile"])} lordi al mese, {euro(v2["oraria"])} l\'ora. '
                    f'{h(m["nome"])}, codice CNEL {m["codice_cnel"]}.')
        sub = cambia(sub, sub2, "span")
    testata = banda(m["nome_breve"], sc["h1"], sub)
    ld = [x for x in [faq_ld] if x]
    pagina(pagina_url(cid, L), titolo, descr_livello(cid, L, v), corpo, testata,
           briciole=[("Home", ""), (m["nome_breve"], pagina_url(cid)), (L["nome"], pagina_url(cid, L))], jsonld=ld)


def articolo_contratto(cid):
    return {"terziario": "nel CCNL terziario", "metalmeccanici": "nel CCNL metalmeccanici", "multiservizi": "nel CCNL multiservizi",
            "logistica": "nel CCNL logistica"}[cid]


def pulisci_citazione(t):
    return re.sub(r"(\w)- (\w)", r"\1\2", t).replace("ﬁ", "fi").replace("ﬂ", "fl")


def verifica_frase(cid, L, t, rim):
    fa, fb = C[cid]["fonte_a"], C[cid]["fonte_b"]
    b = t["fonte_b"]
    if cid == "terziario":
        s = (f'Controllo: somma delle voci = totale stampato ({euro(t["totale"])}). Filcams CGIL: stessa paga base ({euro(b["paga_base"])}) e contingenza '
             f'({euro(b["contingenza"])}); il suo totale, {euro(b["totale"])}, comprende anche il terzo elemento nazionale.')
    elif cid == "metalmeccanici":
        s = (f'Controllo: retribuzione tabellare annua del Ministero ({euro(t["fonte_a"]["annuo"])}) ÷ 12 = {euro(t["fonte_a"]["mensile"])}; '
             f'l\'accordo di rinnovo del 22 novembre 2025 stampa lo stesso minimo dal 1° giugno 2026.')
    elif cid == "multiservizi":
        s = (f'Controllo: importi annui del Ministero (tabellare {euro(t["fonte_a"]["annuo_tabellare"])}, contingenza {euro(t["fonte_a"]["annuo_contingenza"])}) '
             f'÷ 12 = voci qui sopra; l\'accordo del 6 agosto 2025 stampa la stessa retribuzione base ({euro(b["base"])}).')
    elif cid == "logistica":
        s = (f'Controllo: minimo + EPA = totale stampato nel contratto ({euro(t["totale"])}); importi annui del Ministero '
             f'(base {euro(b["annuo_base"])}, EPA {euro(b["annuo_epa"])}) ÷ 12 = stesse cifre.')
    return f'<p class="small">{ico("check")} {h(s)}{rim.ref([fa, fb])}</p>'


def aumenti_html(cid, L, v, rim):
    m = C[cid]
    fa, fb = m["fonte_a"], m["fonte_b"]
    out = '<h2 id="aumenti">Aumenti già firmati</h2>'
    fut = v["future"]
    pub = [t for t in fut if t["pubblicabile"]]
    # 29/12/2026: il giorno del prossimo scatto le etichette «(in vigore)» passano da sole alla riga nuova (data-poi), senza rigenerare
    sc_ = prossimo_scatto(cid, L)
    v2_ = al_giorno(sc_, valori_pagina, cid, L) if sc_ else None
    nuova_ok = bool(v2_) and not v["sospese"] and not v2_["sospese"] and not v2_.get("calcolata")
    nuova_calc = bool(v2_) and not v["sospese"] and bool(v2_.get("calcolata"))
    if pub:
        righe, prec = [], v["mensile"]
        for t in pub:
            tot = totale(t)
            righe.append((poi(sc_, data_lunga(t["dal"]), data_lunga(t["dal"]) + " (in vigore)") if nuova_ok and t["dal"] == sc_ else data_lunga(t["dal"]), euro(tot), "+" + euro(tot - prec), euro(div(tot, m["divisore_orario"]["valore"]))))
            prec = tot
        out += f'<p>Prossimi minimi già fissati.{rim.ref([fa, fb])}</p>'
        out += tabella(["Dal", "Minimo al mese", "Aumento", "Paga oraria"], righe)
    escl = [t for t in fut if not t["pubblicabile"]]
    for t in escl:
        if cid == "metalmeccanici":
            continue
        if t.get("seconda_fonte_ok") and t.get("parti"):
            out += nota(f'Dal {data_lunga(t["dal"])} il contratto prevede: {h(voci_txt(t))} (voci uguali nel contratto e nelle tabelle del Ministero). '
                        f'Il totale stampato nel contratto, {euro(t["totale"])}, non è però la somma di queste voci '
                        f'(somma delle due voci, conto nostro: {euro(sum(D(x) for _, x in t["parti"]))}): per questo non lo mettiamo nella tabella qui sopra.', "", "alert")
        else:
            out += nota(f'Dal {data_lunga(t["dal"])} il contratto prevede un altro importo, ma la riga non passa i nostri controlli '
                        f'({h("; ".join(t["motivi"]))}): la pubblichiamo quando una fonte ufficiale la chiarisce.', "", "alert")
    if m.get("aumenti_futuri"):
        out += f'<p>{h(m["aumenti_futuri"]["testo"])}{rim.ref(m["aumenti_futuri"]["fonte"])}</p>'
    if not pub and not m.get("aumenti_futuri"):
        out += f'<p>Nessun altro aumento è scritto nel contratto fino alla scadenza ({data_lunga(m["testo"]["scadenza"])}).</p>'
    else:
        out += f'<p class="small">Scadenza del contratto: {data_lunga(m["testo"]["scadenza"])}.</p>'
    if v["storico"] or v.get("calcolata"):
        righe = [(data_lunga(t["dal"]), euro(totale(t)), euro(div(totale(t), m["divisore_orario"]["valore"]))) for t in v["storico"]]
        if v.get("calcolata"):
            u = v["ultimo"]
            righe += [(data_lunga(u["dal"]) + " (ultimo totale verificato)", euro(u["mensile"]), euro(u["oraria"])),
                      (data_lunga(v["dal"]) + " (somma delle due voci, conto nostro)", euro(v["mensile"]), euro(v["oraria"]))]
        else:
            et_ = data_lunga(v["dal"]) + (" (ultimo verificato)" if v["sospese"] else " (in vigore)")
            if nuova_ok:
                et_ = poi(sc_, et_, data_lunga(v["dal"]))
            elif nuova_calc:
                et_ = poi(sc_, et_, data_lunga(v["dal"]) + " (ultimo totale verificato)")
            righe += [(et_, euro(v["mensile"]), euro(v["oraria"]))]
        out += f'<h3>I minimi precedenti</h3>' + tabella(["Dal", "Minimo al mese", "Paga oraria"], righe)
    return out


def lista_livelli(cid, L=None):
    return '<ul class="livelli">' + "".join(
        f'<li><a href="/{pagina_url(cid, x)}"' + (' aria-current="page"' if L and x["id"] == L["id"] else "") + f'>{h(x["nome"])}</a></li>'
        for x in livelli_pubblicati(cid)) + "</ul>"


def documento_ufficiale(cid, rim):
    m = C[cid]
    fonti = [m["testo"]["fonte"], m["fonte_a"], m["fonte_b"]]
    voci = []
    for f in dict.fromkeys(fonti):
        voci.append(f'<li><a href="{h(url_fonte(f))}" rel="noopener">{h(FONTI_DEF[f]["titolo"])}</a> ({h(FONTI_DEF[f]["chi"])}){nota_cnel(f)}</li>')
    return f'<h2 id="documenti">I documenti ufficiali</h2><div class="testo"><ul>{"".join(voci)}</ul></div>'


# ---------------------------------------------------------------- pagina livello del lavoro domestico
def pagina_domestico(L):
    cid, m = "domestico", C["domestico"]
    v = valori(cid, L)
    tab = v["tab"]
    rim = Rimandi()
    fa, fb = m["fonte_a"], m["fonte_b"]
    ind = v["ind"]
    anno_t = dom_dicitura("", f' {date.fromisoformat(v["dal"]).year}')   # tabella dell'anno prima: l'anno accanto a ogni cifra (dal 1° gennaio da solo)
    cifre = (f'<div class="card cifre pull">'
             f'<div class="cifra main"><b>{euro(v["oraria"])}</b><span>paga oraria lorda{anno_t}, chi non convive (tabella C)</span></div>'
             f'<div class="cifra"><b>{euro(v["conv"])}</b><span>minimo mensile{anno_t}, chi convive (tabella A)</span></div>'
             + (f'<div class="cifra"><b>{euro(ind)}</b><span>indennità di funzione al mese (livelli D e DS)</span></div>' if ind else
                f'<div class="cifra"><b>{euro(v["p"][20])}</b><span>al mese a 20 ore settimanali, chi non convive</span></div>')
             + f'<div class="cifra"><b>{euro(v["annuo_conv"])}</b><span>minimo annuo da convivente (13 mensilità)</span></div>'
             f'<p class="asof">{ico("check")} Tabella {dom_dicitura("in vigore dal", "con decorrenza")} {data_lunga(v["dal"])}, uguale nelle due copie ufficiali{rim.ref([fa, fb])}. Controllato il {data_lunga(data_controllo([fa, fb]))}.</p></div>')
    corpo = cifre + nota_domestico()
    corpo += posto_e_vicini_dom(L, v)
    corpo += inquadramento_html(cid, L, rim)
    corpo += '<h2 id="tabelle">Le cifre del 2026 per questo livello</h2>'
    corpo += f'<p>Tutte le voci della tabella ufficiale per il {h(L["nome"][0].lower() + L["nome"][1:])}, decorrenza {data_lunga(v["dal"])} (aggiornamento ISTAT dell\'1,00% e prima rata di aumento del contratto).{rim.ref(fa)}</p>'
    righe = [("Convivente: minimo mensile (tabella A, art. 14 c. 1 lett. a)", euro(tab["A_mensile"]))]
    if ind:
        righe.append(("Convivente: indennità di funzione mensile (tabella A, art. 34)", euro(ind)))
        righe.append(("Convivente: minimo più indennità (somma nostra delle due voci stampate)", euro(v["conv_tot"])))
    if tab.get("B_mensile"):
        righe.append(("Convivente fino a 30 ore settimanali: mensile (tabella B, art. 14 c. 2)", euro(tab["B_mensile"])))
    righe.append(("Non convivente: paga oraria (tabella C, art. 14 c. 1 lett. b)", euro(tab["C_oraria"])))
    if tab.get("D_autosuff"):
        righe.append(("Assistenza notturna a persone autosufficienti: mensile (tabella D, art. 10)", euro(tab["D_autosuff"])))
    if tab.get("D_non_autosuff"):
        righe.append(("Assistenza notturna a persone non autosufficienti: mensile (tabella D, art. 10)", euro(tab["D_non_autosuff"])))
    if tab.get("G_oraria"):
        righe.append(("Sostituzione nei riposi del titolare: paga oraria (tabella G, art. 14 c. 9)", euro(tab["G_oraria"])))
    if tab.get("H_mensile"):
        righe.append(("Baby sitter con bambini sotto i 6 anni: indennità mensile (tabella H, art. 34 c. 3)", euro(tab["H_mensile"])))
        righe.append(("Stessa indennità per chi è in tabella B / all'ora", f'{euro(tab["H_mensile_tab_b"])} / {euro(tab["H_oraria"])}'))
    if tab.get("I_mensile"):
        righe.append(("Assistenza a più persone non autosufficienti: indennità mensile / oraria (tabella I, art. 34 c. 4)", f'{euro(tab["I_mensile"])} / {euro(tab["I_oraria"])}'))
    if tab.get("L_mensile"):
        righe.append(("Certificazione UNI 11766: indennità mensile (tabella L, art. 34 c. 7)", euro(tab["L_mensile"])))
    corpo += tabella(["Voce", "Importo"], righe)
    corpo += (f'<p class="small">{ico("check")} Controllo: la tabella pubblicata dal Ministero del Lavoro e quella depositata al CNEL con il verbale '
              f'dell\'11 febbraio 2026 hanno le stesse {sum(1 for x in tab.values() if x)} cifre per questo livello, al centesimo.{rim.ref([fa, fb])}</p>')
    # calcolo a ore
    corpo += '<h2 id="ore">Chi non convive: il mensile per le ore settimanali</h2>'
    corpo += (f'<div class="formula">{euro(v["oraria"])} × ore settimanali × 52 ÷ 12 = minimo al mese'
              f'<small>Il contratto calcola la paga mensile a ore così: «paga oraria per numero di ore lavorate nella settimana per 52:12» (chiarimenti a verbale, punto 1).{rim.ref("cnel_245143")}</small></div>')
    corpo += calcolatore(v, "orario52", 13, "Colf o badante a ore: il minimo al mese", "Ore a settimana (massimo 40)", 40,
                         "Lordo, senza contributi INPS, ferie, TFR e vitto. Tredicesima compresa nel totale annuo (13 mensilità, art. 39). "
                         "Il calcolo avviene nel tuo browser.")
    corpo += AD
    righe_p = [(f"{o} ore", euro(x), euro(x * 13)) for o, x in v["p"].items()]
    corpo += tabella(["Ore a settimana", "Minimo al mese", "In un anno (13 mensilità)"], righe_p)
    # convivente
    corpo += '<h2 id="convivente">Chi convive con la famiglia</h2>'
    corpo += (f'<p>{euro(v["conv"])} al mese' + (f' più {euro(ind)} di indennità di funzione' if ind else "") +
              f' per un orario fino a 10 ore al giorno non consecutive e 54 ore a settimana ({h(m["ore"]["dove"])}).{rim.ref(m["ore"]["fonte"])} '
              f'Vitto e alloggio non dati: {euro(tab["F_totale"] if tab.get("F_totale") else EST["domestico"]["A"]["BS"]["F_totale"])} al giorno '
              f'(tabella F).{rim.ref(fa)} Le regole per chi convive sono nella <a href="/colf-badanti/">guida per le famiglie</a>.</p>')
    corpo += (f'<div class="formula">{euro(v["conv_tot"])} ÷ 26 = <strong>{euro(v["giornaliera_conv"])}</strong> al giorno'
              f'<small>Chiarimenti a verbale, punto 1.{rim.ref("cnel_245143")}</small></div>')
    corpo += (f'<div class="formula">{euro(v["conv_tot"])} × 13 = <strong>{euro(v["annuo_conv"])}</strong> l\'anno'
              f'<small>13 mensilità (art. 39).{rim.ref("cnel_245143")}</small></div>')
    corpo += AN.riquadro(sys.modules[__name__], cid, L) + INV.riquadro(sys.modules[__name__], cid, L)
    # aumenti
    corpo += '<h2 id="aumenti">Aumenti già firmati</h2>'
    corpo += f'<p>{h(m["aumenti_futuri"]["testo"])}{rim.ref(m["aumenti_futuri"]["fonte"])}</p>'
    corpo += f'<p class="small">Il contratto è in vigore dal {data_lunga(m["testo"]["decorrenza"])} al {data_lunga(m["testo"]["scadenza"])}. La tabella con le cifre del 2027 la pubblica il Ministero all\'inizio dell\'anno.</p>'
    pre, dopo = vicini(cid, L)
    rr, cl = [], []
    for x, qui in [(pre, False), (L, True), (dopo, False)]:
        if not x:
            continue
        vx = valori(cid, x)
        nome = h(x["nome"]) if qui else f'<a href="/{pagina_url(cid, x)}">{h(x["nome"])}</a>'
        rr.append((nome, euro(vx["oraria"]), vx["conv_txt"]))
        cl.append("qui" if qui else "")
    corpo += '<h2 id="vicini">Confronto con i livelli vicini</h2>' + tabella(["Livello", "Paga oraria (non convivente)", "Mensile (convivente)"], rr, classi=cl)
    corpo += ('<p>Contributi INPS e Cassa Colf, ferie e TFR non sono in queste cifre e qui non li calcoliamo: la <a href="/colf-badanti/">guida per le famiglie</a> '
              'li ricorda come costi che si aggiungono e spiega orari, vitto e alloggio e notturno.</p>')
    faq_html, faq_ld = faq_blocco(f"{cid}/{L['id']}", rim)
    corpo += faq_html
    corpo += '<h2 id="altri">Gli altri livelli</h2>' + lista_livelli(cid, L)
    corpo += rim.elenco()
    sc = scelta_livello(cid, L)
    titolo = sc["titolo"]
    registra_titolo(pagina_url(cid, L), titolo, sc["h1"], sc["frase"], sc["volume"])
    cap_ = capodanno_domestico()
    sub = ((f"Cifre del {date.fromisoformat(v['dal']).year}: la tabella del {OGGI.year} non è ancora pubblicata o letta. " if domestico_vecchio() else
            dal_giorno(cap_, f"<span>Cifre del {date.fromisoformat(v['dal']).year}: la tabella del {cap_[:4]} non è ancora pubblicata o letta. </span>") if cap_ else "") +
           f'Tabella ufficiale {dom_dicitura("in vigore dal", "con decorrenza")} <strong>{data_lunga(v["dal"])}</strong>: {euro(v["oraria"])} l\'ora per chi non convive, '
           + (f'{euro(v["conv_tot"])} al mese per chi convive ({euro(v["conv"])} più {euro(ind)} di indennità di funzione).' if ind else f'{euro(v["conv"])} al mese per chi convive.')
           + f' CCNL lavoro domestico, codice CNEL {m["codice_cnel"]}.')
    testata = banda("Colf e badanti", sc["h1"], sub)
    pagina(pagina_url(cid, L), titolo, descr_livello(cid, L, v), corpo, testata,
           briciole=[("Home", ""), (m["nome_breve"], pagina_url(cid)), (L["nome"], pagina_url(cid, L))], jsonld=[x for x in [faq_ld] if x])


# ---------------------------------------------------------------- pagina contratto
def pagina_contratto(cid):
    m = C[cid]
    rim = Rimandi()
    fa, fb = m["fonte_a"], m["fonte_b"]
    pub = livelli_pubblicati(cid)
    corpo = ""
    if cid == "domestico":
        vs = [valori(cid, L) for L in pub]
        corpo += (f'<div class="card cifre pull"><div class="cifra main"><b>{euro(vs[0]["oraria"])} – {euro(vs[-1]["oraria"])}</b><span>paga oraria, chi non convive</span></div>'
                  f'<div class="cifra"><b>{euro(vs[0]["conv"])} – {euro(vs[-1]["conv"])}</b><span>minimo mensile, chi convive</span></div>'
                  f'<div class="cifra"><b>13</b><span>mensilità (art. 39)</span></div><div class="cifra"><b>54 / 40 ore</b><span>orario massimo settimanale, convivente / non</span></div>'
                  f'<p class="asof">{ico("check")} Tabella {dom_dicitura("in vigore dal", "con decorrenza")} {data_lunga(vs[0]["dal"])}, uguale nelle due copie ufficiali{rim.ref([fa, fb])}.</p></div>')
        corpo += nota_domestico()
        righe = [(f'<a href="/{pagina_url(cid, L)}">{h(L["nome"])}</a>', euro(v["oraria"]), euro(v["conv"]) + (f" + {euro(v['ind'])}" if v["ind"] else ""),
                  euro(v["p"][20])) for L, v in zip(pub, vs)]
        corpo += '<h2 id="tabella">Minimi 2026 per livello</h2>'
        corpo += f'<p>{h(m["nota_fonti"])}{rim.ref([fa, fb])}</p>'
        corpo += tabella(["Livello", "Paga oraria (non convivente)", "Mensile (convivente)", "A 20 ore settimanali"], righe,
                         ids=[ancora_livello(L) for L in pub])
        corpo += ('<p class="small">Per i livelli D e DS la tabella stampa a parte l\'indennità di funzione, che fa parte della retribuzione minima '
                  f'(art. 34, comma 2): le due cifre vanno sommate.{rim.ref("cnel_245143")}</p>')
        corpo += '<p>Chi assume trova orari, vitto e alloggio, notturno e tredicesima nella <a href="/colf-badanti/">guida per le famiglie</a>.</p>'
        corpo += tabella_profili(cid, rim)
    else:
        vs = [valori_pagina(cid, L) for L in pub]
        corpo += (f'<div class="card cifre pull"><div class="cifra main"><b>{len(pub)}</b><span>livelli con le cifre verificate</span></div>'
                  f'<div class="cifra"><b>÷ {m["divisore_orario"]["valore"]}</b><span>divisore orario ({h(m["divisore_orario"]["dove"].split(" del CCNL")[0])})</span></div>'
                  f'<div class="cifra"><b>{m["mensilita"]["valore"]}</b><span>mensilità ({h(m["mensilita"]["dove"].split(" del CCNL")[0])})</span></div>'
                  f'<div class="cifra"><b>{m["ore"]["valore"]} ore</b><span>orario settimanale normale</span></div>'
                  f'<p class="asof">{ico("check")} Ogni cifra è uguale in due fonti ufficiali{rim.ref([fa, fb])}'
                  + ("; nelle righe con † sono uguali le due voci e la somma è un conto nostro" if any(v.get("calcolata") for v in vs) else
                     # 29/12/2026: se le righe con † arrivano allo scatto, la frase cambia da sola quel giorno
                     dal_giorno(g_i, "<span>; nelle righe con † sono uguali le due voci e la somma è un conto nostro</span>")
                     if (g_i := scatto_tabella(cid, pub, vs)[0]) and any(al_giorno(g_i, valori_pagina, cid, L).get("calcolata") for L in pub) else "")
                  + f'. Controllato il {data_lunga(data_controllo([fa, fb]))}.</p></div>')
        corpo += '<h2 id="tabella">Minimi in vigore oggi, livello per livello</h2>'
        corpo += f'<p>{h(m["nota_fonti"])}{rim.ref([fa, fb, m["testo"]["fonte"]])}</p>'
        calc = [(L, v) for L, v in zip(pub, vs) if v.get("calcolata")]
        sosp = [(L, v) for L, v in zip(pub, vs) if v["sospese"] and not v.get("calcolata")]
        if calc:
            t0 = calc[0][1]["voci"]
            corpo += nota(f'<strong>Totale calcolato da noi.</strong> Per {len(calc)} livelli ({h(calc[0][0].get("gruppo_nome") or "vedi la tabella").lower()}) la tabella del '
                          f'{data_lunga(t0["dal"])} ha le due voci, minimo contrattuale ed EPA, uguali nel contratto e nelle tabelle del Ministero{rim.ref([fa, fb])}, ma il totale '
                          f'stampato nel contratto non è la loro somma{rim.ref(fa)}. Le righe con † mostrano la {ETICHETTA_SOMMA}, non una cifra stampata in una delle due '
                          'fonti; le voci e il totale stampato sono nelle pagine dei livelli che ne hanno una (nome con il link).', "", "alert")
        if sosp:
            t0 = sosp[0][1]["sospese"][-1]
            corpo += nota(f'<strong>Cifre da aggiornare.</strong> Per {len(sosp)} livelli ({h(sosp[0][0].get("gruppo_nome") or "vedi la tabella").lower()}) la riga del '
                          f'{data_lunga(t0["dal"])} non passa i controlli: le voci sono uguali nel contratto e nelle tabelle del Ministero, ma il totale stampato '
                          'nel contratto non è la loro somma. Nella tabella resta l\'ultimo minimo verificato, segnato con un asterisco; il minimo in vigore oggi '
                          'è più alto. Le voci sono nelle pagine dei livelli che ne hanno una (nome con il link).', "", "alert")
        g_sc, vs2, avv_sc = scatto_tabella(cid, pub, vs)
        corpo += avv_sc
        gruppi = list(dict.fromkeys(L.get("gruppo_nome", "") for L in pub))
        for g in gruppi:
            nel_gruppo = [(L, v, v2) for L, v, v2 in zip(pub, vs, vs2) if L.get("gruppo_nome", "") == g]
            righe = [(f'<a href="/{pagina_url(cid, L)}">{h(L["nome"])}</a>', *celle_scatto(g_sc, v, v2)) for L, v, v2 in nel_gruppo]
            if g:
                corpo += f"<h3>{h(g)}</h3>"
            corpo += tabella(["Livello", "Minimo al mese", "Paga oraria", "In vigore dal"], righe, ids=[ancora_livello(L) for L, _, _ in nel_gruppo])
        if cid == "logistica":
            corpo += f'<p class="small">{h(m["edr"]["testo"])}{rim.ref(m["edr"]["fonte"])}</p>'
        if m.get("extra_tabella"):
            rr = []
            for x in m["extra_tabella"]:
                t = [t for t in tranche_livello_extra(cid, x["chiave"])]
                if t:
                    rr.append((h(x["nome"]), euro(t[0]["totale"])))
            if rr:
                corpo += ('<p class="small">Gli operatori di vendita hanno una tabella a parte nello stesso contratto; qui riportiamo solo il minimo mensile, '
                          f'confrontato con Filcams, senza pagina dedicata.{rim.ref([fa, fb])}</p>' + tabella(["Categoria", "Minimo al mese"], rr))
        corpo += calendario(cid, pub, rim)
        corpo += tabella_profili(cid, rim)
    corpo += AN.riquadro(sys.modules[__name__], cid) + INV.riquadro(sys.modules[__name__], cid)
    corpo += AD
    # regole
    corpo += '<h2 id="regole">Le regole del contratto usate per i calcoli</h2><div class="testo"><ul>'
    if m.get("divisore_orario"):
        d_ = m["divisore_orario"]
        corpo += (f'<li><strong>Paga oraria</strong>: minimo mensile diviso {d_["valore"]} ({h(d_["dove"])}).{rim.ref(d_["fonte"])}'
                  + (f' Per chi ha un orario normale diverso il contratto usa {h(d_["altri"])}.' if d_.get("altri") else "")
                  + ' È la paga oraria del contratto, non quella effettiva: serve per calcolare ore di permesso, straordinari e trattenute.</li>')
    if m.get("divisore_giornaliero"):
        d_ = m["divisore_giornaliero"]
        corpo += f'<li><strong>Paga giornaliera</strong>: {h(d_.get("nota") or "minimo mensile diviso " + str(d_["valore"]))} ({h(d_["dove"])}).{rim.ref(d_["fonte"])}</li>'
    elif m.get("nota_giornaliera"):
        corpo += f'<li><strong>Paga giornaliera</strong>: {h(m["nota_giornaliera"])}</li>'
    corpo += f'<li><strong>Mensilità</strong>: {m["mensilita"]["valore"]} ({h(m["mensilita"]["dove"])}).{rim.ref(m["mensilita"]["fonte"])}</li>'
    corpo += f'<li><strong>Orario</strong>: {h(m["ore"]["testo"])} ({h(m["ore"]["dove"])}).{rim.ref(m["ore"]["fonte"])}</li>'
    corpo += (f'<li><strong>Durata</strong>: testo depositato al CNEL con codice {m["codice_cnel"]}, in vigore dal {data_lunga(m["testo"]["decorrenza"])} '
              f'al {data_lunga(m["testo"]["scadenza"])}. Firmatari: {h(m["firmatari"])}.{rim.ref(m["testo"]["fonte"])}</li></ul></div>')
    if m.get("aumenti_futuri"):
        corpo += f'<h2 id="aumenti">Aumenti già firmati</h2><p>{h(m["aumenti_futuri"]["testo"])}{rim.ref(m["aumenti_futuri"]["fonte"])}</p>'
    corpo += esclusi_html(cid)
    faq_html, faq_ld = faq_blocco(cid, rim)
    corpo += faq_html
    corpo += documento_ufficiale(cid, rim) + rim.elenco()
    # titolo, h1 e frase misurata (13/11/2026): la frase più cercata che il titolo contiene per intero
    titolo, h1, frase = {
        "terziario": ("CCNL commercio 2026: tabelle retributive, livelli e paga oraria", "Tabelle retributive del CCNL commercio 2026",
                      "ccnl commercio tabelle retributive"),
        "metalmeccanici": ("CCNL metalmeccanici 2026: livelli e tabelle retributive", "Livelli e tabelle retributive dei metalmeccanici 2026",
                           "livelli metalmeccanici"),
        "multiservizi": ("CCNL multiservizi e pulizie 2026: livelli e paga oraria", "CCNL multiservizi e pulizie 2026", "ccnl pulizie multiservizi"),
        "logistica": ("CCNL logistica e trasporti 2026: livelli, minimi e paga oraria", "CCNL logistica e trasporti 2026", "ccnl logistica e trasporti"),
        "domestico": ("CCNL lavoro domestico 2026: livelli e minimi di colf e badanti", "CCNL lavoro domestico 2026: colf e badanti", "ccnl lavoro domestico"),
    }[cid]
    registra_titolo(pagina_url(cid), titolo, h1, frase, MISURE.get(frase, 0))
    descr = {"terziario": "Tabelle retributive del CCNL commercio (terziario Confcommercio): minimi per livello dal 1° novembre 2026 e da febbraio 2027, divisore 168, 14 mensilità.",
             "metalmeccanici": "Livelli e tabelle retributive del CCNL metalmeccanici: minimi dal 1° giugno 2026 da D1 ad A1, paga oraria con divisore 173 e tredicesima.",
             "multiservizi": "CCNL multiservizi e pulizie: livelli e paga oraria (divisore 173) dal 1° ottobre 2026, tutte le rate fino al 2029, 14 mensilità. Fonti ufficiali.",
             "logistica": "CCNL logistica, trasporto merci e spedizione: minimi ed EPA per livello dal 1° gennaio 2026, paga oraria (divisore 168), magazzino, autisti e rider.",
             "domestico": "CCNL lavoro domestico 2026: livelli di colf e badanti, paga oraria per chi lavora a ore e minimo mensile per chi convive. Tabella ufficiale."}[cid]
    sub = {"domestico": f"Tabella ufficiale {dom_dicitura('in vigore dal', 'con decorrenza')} 1° gennaio 2026, livello per livello, per chi convive e per chi lavora a ore."}.get(
        cid, f"{h(m['nome'])}: minimo mensile, paga oraria e aumenti già firmati per ogni livello. Codice CNEL {m['codice_cnel']}.")
    testata = banda(f"CCNL · codice CNEL {m['codice_cnel']}", h1, sub)
    pagina(pagina_url(cid), titolo, descr, corpo, testata, briciole=[("Home", ""), (m["nome_breve"], pagina_url(cid))], jsonld=[x for x in [faq_ld] if x])


def tranche_livello_extra(cid, chiave):
    """Operatori di vendita del terziario: stessa coppia di controlli, solo per la tabella della pagina contratto."""
    a = EST["terziario"]["A"]
    b = EST["terziario"]["B"]
    out = []
    for dt in sorted(a):
        if dt > OGGI.isoformat():
            continue
        ra, rb = a[dt].get(chiave), b.get(dt, {}).get(chiave)
        if not ra or not rb:
            continue
        somma = D(ra["paga_base"]) + D(ra["altri_elementi"]) + D(ra["contingenza_edr"]) == D(ra["totale"])
        uguale = (ra["paga_base"], ra["contingenza_edr"], ra["totale"]) == (rb["paga_base"], rb["contingenza"], rb["totale"])
        if somma and uguale:
            out = [{"dal": dt, "totale": ra["totale"]}]
    return out


def calendario(cid, pub, rim):
    m = C[cid]
    date_f = sorted({t["dal"] for L in pub for t in valori(cid, L)["future"] if t["pubblicabile"]})
    if not date_f:
        return ""
    intest = ["Livello", "Oggi"] + [data_lunga(d_) for d_ in date_f]
    righe = []
    segna = lambda x: euro(x["mensile"]) + (" †" if x.get("calcolata") else " *" if x["sospese"] else "")  # noqa: E731
    g_sc = scatto_tabella(cid, pub, [valori_pagina(cid, L) for L in pub])[0]
    for L in pub:
        v = valori_pagina(cid, L)
        per = {t["dal"]: t for t in v["future"]}
        # 29/12/2026: la colonna «Oggi» cambia da sola il giorno del prossimo scatto (data-poi), senza rigenerare
        oggi_c = poi(g_sc, segna(v), segna(al_giorno(g_sc, valori_pagina, cid, L))) if g_sc else segna(v)
        righe.append([f'<a href="/{pagina_url(cid, L)}">{h(L["nome"])}</a>', oggi_c] +
                     [euro(totale(per[d_])) if d_ in per and per[d_]["pubblicabile"] else "—" for d_ in date_f])
    out = '<h2 id="calendario">Calendario degli aumenti già firmati</h2>'
    out += f'<p>Minimo mensile di ogni livello alle date già scritte nel contratto. Il trattino indica una cifra che non pubblichiamo (vedi sotto).{rim.ref([m["fonte_a"], m["fonte_b"]])}</p>'
    return out + tabella(intest, righe)


def voci_calcolabili(cid, L, t):
    """Tranche non pubblicabile della logistica che le pagine mostrano come voci e loro somma (conto nostro) da quel giorno:
    livello pubblicato e terza situazione di valori_pagina() alla data della tranche."""
    if cid != "logistica" or t["pubblicabile"] or L not in livelli_pubblicati(cid):
        return False
    w = al_giorno(t["dal"], valori_pagina, cid, L)
    return bool(w.get("calcolata")) and w["voci"]["dal"] == t["dal"]


def esclusi_html(cid):
    righe = []
    calc = False
    for L in C[cid]["livelli"]:
        for t in tranche_livello(cid, L["id"]):
            if not t["pubblicabile"] and not (cid == "metalmeccanici" and t["dal"] > OGGI.isoformat()):
                if voci_calcolabili(cid, L, t):
                    # 29/12/2026: riga non pubblicata come totale, ma le voci e la loro somma sono nelle pagine: si dice così, non «resta fuori»
                    calc = True
                    motivo = (f'totale stampato {euro(D(t["totale"]))} diverso dalla somma delle voci: pubblichiamo le due voci e la loro somma, '
                              f'{euro(sum(D(x) for _, x in t["parti"]))}, conto nostro, non il totale stampato')
                    righe.append((h(L["nome"]), data_lunga(t["dal"]), h(motivo)))
                else:
                    righe.append((h(L["nome"]), data_lunga(t["dal"]), h("; ".join(t["motivi"]))))
    if not righe:
        return ('<h2 id="esclusi">Cifre escluse</h2><p>Per questo contratto tutte le cifre lette hanno passato i due controlli: la somma delle voci '
                'e il confronto con la seconda fonte.</p>')
    return ('<h2 id="esclusi">Cifre che non pubblichiamo</h2><p>Queste righe sono nei documenti ufficiali ma non passano i nostri controlli. Non le correggiamo '
            'a mano e non le stimiamo.'
            + (' Dove le due voci sono uguali nelle due fonti e solo il totale stampato non torna, pubblichiamo le voci e la loro somma, conto nostro; '
               'le altre righe' if calc else ' Queste righe')
            + ' restano fuori finché una fonte ufficiale non le chiarisce.</p>'
            + tabella(["Livello", "Dal", "Motivo"], righe, num=[]))


# ---------------------------------------------------------------- guida per le famiglie
def colf_badanti():
    m = C["domestico"]
    rim = Rimandi()
    fa, fb = m["fonte_a"], m["fonte_b"]
    A = EST["domestico"]["A"]
    pub = livelli_pubblicati("domestico")
    vs = {L["id"]: valori("domestico", L) for L in pub}
    corpo = (f'<div class="card cifre pull"><div class="cifra main"><b>{euro(vs["b"]["oraria"])}</b><span>l\'ora per una colf di livello B a ore</span></div>'
             f'<div class="cifra"><b>{euro(vs["cs"]["conv"])}</b><span>al mese per una badante convivente CS</span></div>'
             f'<div class="cifra"><b>{euro(A["BS"]["F_totale"])}</b><span>al giorno per vitto e alloggio non dati</span></div>'
             f'<div class="cifra"><b>13</b><span>mensilità: c\'è la tredicesima</span></div>'
             f'<p class="asof">{ico("check")} Tabella ufficiale {dom_dicitura("in vigore dal", "con decorrenza")} 1° gennaio 2026{rim.ref([fa, fb])}.</p></div>')
    corpo += nota_domestico()
    corpo += '<h2 id="livello">1. Scegliere il livello giusto</h2>'
    corpo += f'<p>Il livello dipende da cosa fa la persona, non da quante ore lavora. Il contratto (art. 9) indica questi profili.{rim.ref("cnel_245143")}</p>'
    righe = [(f'<a href="/{pagina_url("domestico", L)}">{h(L["nome"])}</a>', h("; ".join(L["declaratoria"]["profili"][:3])), euro(vs[L["id"]]["oraria"]), vs[L["id"]]["conv_txt"])
             for L in pub]
    corpo += tabella(["Livello", "Esempi di profili", "All'ora (non convivente)", "Al mese (convivente)"], righe, num=[2, 3])
    corpo += '<h2 id="orario">2. Convivente o a ore: cosa cambia</h2><div class="testo"><ul>'
    corpo += (f'<li><strong>Convivente</strong>: stipendio mensile fisso (tabella A) per un orario fino a 10 ore al giorno non consecutive e 54 a settimana, '
              f'con vitto e alloggio e almeno 11 ore di riposo consecutivo al giorno (art. 14).{rim.ref("cnel_245143")}</li>')
    corpo += (f'<li><strong>Convivente fino a 30 ore</strong>: per i livelli B, BS e C c\'è una tabella apposita (tabella B): {euro(A["B"]["B_mensile"])}, '
              f'{euro(A["BS"]["B_mensile"])} e {euro(A["C"]["B_mensile"])} al mese.{rim.ref(fa)}</li>')
    corpo += (f'<li><strong>Non convivente (a ore)</strong>: paga oraria (tabella C) per un massimo di 8 ore al giorno e 40 a settimana. Il mensile si calcola '
              f'come paga oraria × ore a settimana × 52 ÷ 12.{rim.ref("cnel_245143")}</li></ul></div>')
    # calcolatore con scelta del livello: un riquadro di esempio (livello B) con link alle altre pagine
    corpo += calcolatore(vs["b"], "orario52", 13, "Colf di livello B a ore: il minimo al mese", "Ore a settimana (massimo 40)", 40,
                         f'Esempio con il livello B ({euro(vs["b"]["oraria"])} l\'ora). Lordo, senza contributi.')
    corpo += AD
    rr = [(f'<a href="/{pagina_url("domestico", L)}">{h(L["nome"])}</a>', euro(vs[L["id"]]["p"][10]), euro(vs[L["id"]]["p"][20]), euro(vs[L["id"]]["p"][30])) for L in pub]
    corpo += '<h3>Minimo mensile a ore, per livello</h3>' + tabella(["Livello", "10 ore", "20 ore", "30 ore"], rr)
    corpo += '<h2 id="vitto">3. Vitto e alloggio</h2>'
    f_ = A["BS"]
    corpo += (f'<p>Per chi convive, vitto e alloggio fanno parte della retribuzione. Se non vengono dati, si pagano in denaro con i valori della tabella F '
              f'(uguali per tutti i livelli).{rim.ref([fa, fb])}</p>')
    corpo += tabella(["Voce", "Valore al giorno"], [("Pranzo o colazione", euro(f_["F_pranzo"])), ("Cena", euro(f_["F_cena"])), ("Alloggio", euro(f_["F_alloggio"])),
                                                     ("<strong>Totale stampato</strong>", f'<strong>{euro(f_["F_totale"])}</strong>')],
                     caption=f'Controllo: {euro(f_["F_pranzo"])} + {euro(f_["F_cena"])} + {euro(f_["F_alloggio"])} = {euro(f_["F_totale"])}, come il totale stampato.')
    corpo += (f'<p>Chi lavora almeno 6 ore al giorno con presenza continuativa ha diritto al pasto o, se non è dato, al suo valore (art. 14, comma 8).{rim.ref("cnel_245143")}</p>')
    corpo += '<h2 id="notte">4. Notte e sostituzioni</h2><div class="testo"><ul>'
    corpo += (f'<li><strong>Assistenza notturna discontinua</strong> tra le 20 e le 8 (art. 10, tabella D): {euro(A["BS"]["D_autosuff"])} al mese per persone '
              f'autosufficienti (livello BS); {euro(A["CS"]["D_non_autosuff"])} (CS) e {euro(A["DS"]["D_non_autosuff"])} (DS) per persone non autosufficienti.{rim.ref(fa)}</li>')
    corpo += (f'<li><strong>Sola presenza notturna</strong> tra le 21 e le 8, con riposo completo (art. 11, tabella E): {euro(A["unico"]["E_mensile"])} al mese, livello unico.{rim.ref(fa)}</li>')
    corpo += (f'<li><strong>Sostituzione nei riposi</strong> della badante titolare di livello CS o DS (art. 14, comma 9, tabella G): {euro(A["CS"]["G_oraria"])} '
              f'e {euro(A["DS"]["G_oraria"])} l\'ora.{rim.ref(fa)}</li></ul></div>')
    corpo += '<h2 id="indennita">5. Indennità che si aggiungono</h2><div class="testo"><ul>'
    corpo += (f'<li>Baby sitter (livello BS) con bambini sotto i 6 anni: {euro(A["BS"]["H_mensile"])} al mese (tabella H, art. 34 c. 3).{rim.ref(fa)}</li>'
              f'<li>Badante CS o DS che assiste più persone non autosufficienti: {euro(A["CS"]["I_mensile"])} al mese (tabella I, art. 34 c. 4).{rim.ref(fa)}</li>'
              f'<li>Livelli B, BS e CS con certificazione UNI 11766: {euro(A["B"]["L_mensile"])} al mese (tabella L, art. 34 c. 7).{rim.ref(fa)}</li>'
              f'<li>Livelli D e DS: indennità di funzione di {euro(A["D"]["A_indennita"])} al mese, che fa parte del minimo (art. 34 c. 2).{rim.ref([fa, "cnel_245143"])}</li></ul></div>')
    corpo += '<h2 id="tredicesima">6. Tredicesima e aumenti</h2>'
    corpo += (f'<p>A dicembre spetta una mensilità in più, che comprende anche il valore di vitto e alloggio; chi ha lavorato meno di un anno ne riceve '
              f'tanti dodicesimi quanti sono i mesi (art. 39).{rim.ref("cnel_245143")} {h(m["aumenti_futuri"]["testo"])}{rim.ref(m["aumenti_futuri"]["fonte"])}</p>')
    corpo += nota("Queste sono le cifre minime della retribuzione. Il costo per la famiglia è più alto: si aggiungono i contributi INPS e Cassa Colf (trimestrali), "
                  "le ferie, il TFR e le eventuali festività lavorate. Qui non li calcoliamo.", "", "alert")
    faq_html, faq_ld = faq_blocco("colf-badanti", rim)
    corpo += faq_html
    corpo += f'<h2 id="livelli">Le pagine dei livelli</h2>' + lista_livelli("domestico")
    corpo += documento_ufficiale("domestico", rim) + rim.elenco()
    titolo = "Stipendio badante convivente e paga oraria colf 2026"
    registra_titolo("colf-badanti/", titolo, "Stipendio di badanti e colf nel 2026", "stipendio badante convivente", MISURE.get("stipendio badante convivente", 0))
    testata = banda("Guida per le famiglie", "Stipendio di badanti e colf nel 2026",
                    "Per chi assume: livello, convivenza o ore, vitto e alloggio, notte e tredicesima, con le cifre della tabella ufficiale 2026.", icona="home")
    pagina("colf-badanti/", titolo, "Stipendio minimo 2026 di badanti conviventi e paga oraria di colf e badanti a ore, livello per livello: vitto e alloggio, notte e tredicesima.",
           corpo, testata, briciole=[("Home", ""), ("Colf e badanti", "colf-badanti/")], jsonld=[x for x in [faq_ld] if x])


# ---------------------------------------------------------------- home
SINONIMI = {"terziario": "commercio terziario confcommercio distribuzione servizi negozio commessa",
            "metalmeccanici": "metalmeccanici metalmeccanico industria federmeccanica operaio",
            "multiservizi": "multiservizi pulizie pulizia servizi integrati",
            "logistica": "logistica trasporto merci spedizione autista magazziniere driver rider",
            "domestico": "colf badante badanti baby sitter lavoro domestico"}


def chiavi_livello(L):
    n = L["nome"].lower()
    extra = []
    m_ = re.match(r"(\d)° livello", n)
    if m_:
        extra += [f"{m_.group(1)} livello", f"livello {m_.group(1)}", ["", "primo", "secondo", "terzo", "quarto", "quinto", "sesto", "settimo"][int(m_.group(1))]]
    m_ = re.match(r"livello ([a-z]+\d?)", n)
    if m_:
        extra.append(m_.group(1))
    return n + " " + " ".join(extra)


def home():
    rim = Rimandi()
    blocchi = ""
    n = 0
    da_agg = da_calc = False
    avvisi_sc = ""
    for cid in ORDINE:
        m = C[cid]
        righe = ""
        pub = livelli_pubblicati(cid)
        vs = [valori_pagina(cid, L) for L in pub]
        g_sc, vs2, avv_sc = scatto_tabella(cid, pub, vs)
        avvisi_sc += avv_sc
        for L, v, v2 in zip(pub, vs, vs2):
            n += 1
            if cid == "domestico":
                cifra, ora, quando = v["conv_txt"] + ' <span class="small">convivente</span>', euro(v["oraria"]), data_lunga(v["dal"])
            else:
                cifra, ora, quando = celle_scatto(g_sc, v, v2)
            if v.get("calcolata"):
                da_calc = True
            elif v.get("sospese"):
                da_agg = True
            righe += (f'<tr data-riga="{h(SINONIMI[cid] + " " + chiavi_livello(L))}"><td><a href="/{pagina_url(cid, L)}">{h(L["nome"])}</a></td>'
                      f'<td class="n">{cifra}</td><td class="n">{ora}</td><td class="n nascondi-m">{quando}</td></tr>')
        div_ = f'divisore {m["divisore_orario"]["valore"]}' if m.get("divisore_orario") else "paga oraria da tabella"
        blocchi += (f'<section data-blocco><div class="contratto-h"><h2 id="{cid}"><a href="/{pagina_url(cid)}">{h(m["nome_breve"])}</a></h2>'
                    f'<span class="small">CNEL {m["codice_cnel"]} · {div_}</span></div>'
                    f'<div class="tab"><table class="dati"><thead><tr><th scope="col">Livello</th><th scope="col" class="n">Minimo al mese</th>'
                    f'<th scope="col" class="n">Paga oraria</th><th scope="col" class="n nascondi-m">In vigore dal</th></tr></thead><tbody>{righe}</tbody></table></div></section>')
    cerca = ('<form class="cerca" role="search" onsubmit="return false"><label for="q" class="hp">Cerca contratto o livello</label>'
             '<input id="q" type="search" data-cerca placeholder="Cerca: commercio 4 livello, C3, badante CS…" autocomplete="off"></form>')
    testata = banda("Minimi contrattuali 2026", "Tabelle retributive CCNL: paga oraria e minimo per livello",
                    f"Le cifre di <strong>{n} livelli</strong> di 5 contratti nazionali, ognuna confrontata al centesimo su due fonti ufficiali. Lordo, senza netto né stime.",
                    extra=cerca)
    corpo = (f'<div class="card pull"><p style="margin:0">Scrivi il tuo contratto e il livello per filtrare la tabella. Dove il nome del livello è un link, la sua pagina ha le voci del minimo, '
             f'la formula della paga oraria con l\'articolo del contratto, il calcolo per 20, 24, 30 ore e gli aumenti già firmati; per gli altri livelli le cifre sono in questa tabella.</p></div>')
    if da_agg:
        corpo += nota('<strong>Cifre da aggiornare.</strong> Le righe con l\'asterisco mostrano l\'ultimo minimo verificato: la tabella più recente del contratto '
                      'non passa i nostri controlli e il minimo in vigore oggi è più alto. I dettagli sono nelle pagine dei livelli che ne hanno una (nome con il link).', "", "alert")
    if da_calc:
        corpo += nota(f'<strong>Totale calcolato da noi.</strong> Le righe con † (logistica) mostrano la {ETICHETTA_SOMMA}: minimo contrattuale ed EPA sono '
                      'uguali nel contratto e nelle tabelle del Ministero, ma il totale stampato nel contratto non è la loro somma. Voci e totale stampato sono '
                      'nelle pagine dei livelli che ne hanno una (nome con il link).', "", "alert")
    corpo += avvisi_sc
    corpo += nota_domestico()
    corpo += blocchi + '<p class="vuoto-ricerca" data-vuoto hidden>Nessun livello trovato. Prova con il nome del contratto (commercio, metalmeccanici, multiservizi, logistica, colf).</p>'
    corpo += AN.riquadro(sys.modules[__name__])
    corpo += AD
    corpo += '<h2 id="come">Come leggiamo le cifre</h2><div class="testo">'
    corpo += (f'<p>Per ogni contratto usiamo due fonti indipendenti: il testo depositato al CNEL e le tabelle del Ministero del Lavoro, oppure l\'accordo pubblicato '
              f'da una delle parti firmatarie. Una cifra entra nel sito solo se le voci sommano al totale stampato e se la seconda fonte riporta lo stesso importo. '
              f'Se qualcosa non torna, la riga resta fuori e lo scriviamo nella pagina del contratto.{rim.ref(["cnel_246574", "filcams_minimi", "min_dd94_impiegati", "min_dd25_operai", "min_dd135", "min_domestico_2026"])}</p>'
              f'<p>La paga oraria si ottiene dividendo il minimo mensile per il divisore che il contratto scrive in un articolo preciso: 168 nel commercio e nella logistica, '
              f'173 nei metalmeccanici e nel multiservizi. Per colf e badanti a ore la paga oraria è già nella tabella ufficiale.</p>'
              f'<p>Le cifre sono lorde e minime: niente netto, niente scatti di anzianità o superminimi. Per chi assume una colf o una badante c\'è una '
              f'<a href="/colf-badanti/">guida per le famiglie</a>.</p></div>')
    corpo += '<h2 id="contratti">I contratti</h2><ul class="griglia">' + "".join(
        f'<li><a href="/{pagina_url(c)}"><b>{h(C[c]["nome_breve"])}</b><span>{h(C[c]["nome"])}</span><span>{len(livelli_pubblicati(c))} livelli · CNEL {C[c]["codice_cnel"]}</span></a></li>'
        for c in ORDINE) + '<li><a href="/colf-badanti/"><b>Colf e badanti</b><span>Guida per le famiglie che assumono</span><span>orari, vitto, notte, tredicesima</span></a></li></ul>'
    faq_html, faq_ld = faq_blocco("home", rim)
    corpo += faq_html + rim.elenco()
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NOME, "url": URL_SITO + "/", "inLanguage": "it"}] + ([faq_ld] if faq_ld else [])
    registra_titolo("", "Tabelle retributive CCNL 2026: minimi e paga oraria per livello", "Tabelle retributive CCNL: paga oraria e minimo per livello",
                    "tabelle retributive ccnl", MISURE.get("tabelle retributive ccnl", 0))
    pagina("", "Tabelle retributive CCNL 2026: minimi e paga oraria per livello",
           "Tabelle retributive 2026 e paga oraria per livello: commercio, metalmeccanici, multiservizi, logistica, colf e badanti. Due fonti ufficiali per ogni cifra.",
           corpo, testata.replace("{bc}", ""), jsonld=ld)


# ---------------------------------------------------------------- pagine del sito
MODULO = """<form name="segnalazioni" method="POST" data-netlify="true" netlify-honeypot="bot-field" class="form card">
<input type="hidden" name="form-name" value="segnalazioni">
<p class="hp"><label>Lascia vuoto questo campo <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>Pagina o cifra<input type="text" name="pagina" required maxlength="300" placeholder="Per esempio /terziario-commercio/5-livello/"></label>
<label>Cosa non torna?<textarea name="messaggio" required rows="5" maxlength="3000"></textarea></label>
<label>Fonte ufficiale (facoltativa)<input type="url" name="fonte" maxlength="500" placeholder="https://"></label>
<label>La tua email (facoltativa, solo se vuoi una risposta)<input type="email" name="email" maxlength="200" autocomplete="email"></label>
<label class="check"><input type="checkbox" name="consenso" value="si" required><span>Accetto che il messaggio, e l'email se l'ho scritta, siano conservati per controllare e rispondere alla segnalazione (vedi la <a href="/privacy/#segnalazioni">privacy</a>).</span></label>
<button type="submit" class="btn">Invia la segnalazione</button>
</form>"""


def come_lavoriamo():
    rim = Rimandi()
    tot = pub = 0
    for cid in RIS:
        for L in RIS[cid]["livelli"]:
            for t in L["tranche"]:
                tot += 1
                pub += t["pubblicabile"]
    ncorr = len(carica("correzioni_ocr.json")["correzioni"])
    corpo = (f'<div class="card pull"><p style="margin:0"><strong>Ogni cifra del sito viene da due fonti ufficiali e deve essere uguale in entrambe, al centesimo.</strong> '
             f'Il {data_lunga(CONTROLLO)} abbiamo letto {len(FONTI)} documenti ufficiali e confrontato {tot} righe di tabella (livello per data): '
             f'{pub} hanno passato i controlli, {tot - pub} restano fuori con il motivo scritto.</p>'
             '<p style="margin:10px 0 0">Le pagine sono generate da un programma a partire dai dati; cifre, date e link li controlla un programma prima di ogni pubblicazione.</p></div>')
    corpo += '<h2 id="regola">La regola: somma e seconda fonte</h2><div class="testo"><ol>'
    corpo += ('<li><strong>La somma.</strong> Quando la tabella stampa le voci (paga base, contingenza, elemento d\'area…) e il totale, le voci devono sommare al totale. '
              'Se non tornano, la riga non si pubblica, anche se l\'errore è di pochi centesimi.</li>'
              '<li><strong>La seconda fonte.</strong> La stessa cifra deve comparire in un secondo documento indipendente: per esempio il testo del contratto e la '
              'tabella del Ministero del Lavoro. Le tabelle del Ministero danno importi annui: li dividiamo per 12 e controlliamo che la divisione sia esatta.</li>'
              '<li><strong>Le regole di calcolo.</strong> Divisore orario, divisore giornaliero, mensilità e orario vengono da una frase precisa del contratto, '
              'che i nostri controlli ritrovano nel testo ufficiale a ogni aggiornamento.</li></ol></div>')
    corpo += '<h2 id="contratti">Le due fonti di ogni contratto</h2>'
    rr = [(f'<a href="/{pagina_url(c)}">{h(C[c]["nome_breve"])}</a>', h(FONTI_DEF[C[c]["fonte_a"]]["titolo"]) + rim.ref(C[c]["fonte_a"]),
           h(FONTI_DEF[C[c]["fonte_b"]]["titolo"]) + rim.ref(C[c]["fonte_b"])) for c in ORDINE]
    corpo += tabella(["Contratto", "Fonte A", "Fonte B"], rr, num=[])
    corpo += '<h2 id="ocr">Quando il documento è una scansione</h2><div class="testo">'
    corpo += (f'<p>Alcuni documenti sono scansioni o usano caratteri che non si estraggono come testo (le tabelle del testo unico del commercio, l\'accordo dei '
              f'metalmeccanici del 22 novembre 2025, l\'accordo integrativo del multiservizi). Li leggiamo con un programma di lettura ottica (in italiano). '
              f'Dove la lettura sbaglia una cifra, la correggiamo guardando l\'immagine della pagina e lo annotiamo: oggi sono {ncorr} valori, tutti nell\'accordo del '
              f'multiservizi. Anche i valori corretti devono poi passare la somma e il confronto con la seconda fonte.{rim.ref(["cnel_246574", "fm_accordo_2025", "cnel_234752"])}</p></div>')
    corpo += '<h2 id="esclusi">Cosa abbiamo lasciato fuori</h2><div class="testo"><ul>'
    corpo += ('<li><strong>Logistica, livello F2 (viaggiante)</strong>: nel testo del contratto minimo più EPA non danno il totale stampato (6 centesimi di differenza a ogni data).</li>'
              '<li><strong>Logistica, personale non viaggiante dal 1° gennaio 2027</strong>: i totali stampati usano già il minimo di giugno 2027; le voci coincidono con il Ministero ma il totale no.</li>'
              '<li><strong>Logistica, livello L nei primi 6 mesi</strong>: il Ministero stampa un elemento d\'area diverso da quello del contratto.</li>'
              '<li><strong>Metalmeccanici, minimi di giugno 2027 e 2028</strong>: sono solo nell\'accordo di rinnovo e possono salire con l\'inflazione; li pubblichiamo quando arriva il decreto del Ministero.</li>'
              '<li><strong>Multiservizi, 2° livello con parametro 115</strong>: compare nelle tabelle del Ministero ma l\'accordo non ne stampa il minimo.</li>'
              '<li><strong>Il netto in busta paga</strong>: dipende da detrazioni, addizionali e situazione familiare. Non lo stimiamo.</li></ul></div>')
    corpo += '<h2 id="fonti-elenco">I documenti letti</h2>'
    rr = []
    for fid, f in FONTI_DEF.items():
        es = FONTI[fid]
        rr.append((f'<a href="{h(url_fonte(fid))}" rel="noopener">{h(f["titolo"])}</a>', h(f["chi"]), str(es.get("pagine") or "pagina web"),
                   data_lunga(es["letto_il"]), f'<code>{es["sha256"][:12]}</code>'))
    corpo += tabella(["Documento", "Chi lo pubblica", "Pagine", "Letto il", "Impronta"], rr, num=[2],
                     caption="L'impronta (SHA-256, prime 12 cifre) identifica il file letto: se il documento cambia, cambia l'impronta e lo ricontrolliamo.")
    corpo += ('<p class="small">I documenti dell\'archivio del CNEL non hanno un indirizzo diretto che resta valido: il link porta alla pagina dell\'archivio dei contratti, '
              'dove il file si trova sotto il codice del contratto (H501, H011, C011, K511, I100).</p>')
    corpo += '<h2 id="aggiornamenti">Ogni quanto aggiorniamo</h2><div class="testo"><ul>'
    corpo += ('<li><strong>Ogni mese</strong> rileggiamo il file aperto dell\'archivio del CNEL e guardiamo se per uno dei contratti seguiti è stato depositato un accordo nuovo; '
              'rileggiamo anche le pagine di settore del Ministero del Lavoro.</li>'
              '<li><strong>A gennaio</strong> arriva la nuova tabella del lavoro domestico; <strong>a giugno</strong> l\'adeguamento dei metalmeccanici e poi il decreto del Ministero.</li>'
              '<li>Gli aumenti già firmati sono caricati con la loro data: la pagina mostra il nuovo minimo dal giorno in cui entra in vigore, alla prima pubblicazione utile.</li>'
              '<li>Se una tabella nuova entra in vigore ma non passa i controlli, la pagina non mostra una cifra non verificata: resta l\'ultimo minimo verificato, '
              'con una nota in alto che dice da quando è superato e quali voci risultano dalle fonti.</li></ul></div>')
    corpo += ('<h2 id="segnala">Segnala un errore</h2><p>Hai trovato una cifra che non coincide con il documento ufficiale? Scrivici la pagina e, se puoi, il link alla fonte. '
              'Controlliamo sulla fonte ufficiale, non sulla segnalazione da sola. L\'email è facoltativa.</p>' + MODULO)
    corpo += rim.elenco()
    testata = banda("Come lavoriamo", "Come leggiamo e controlliamo le cifre", "Due fonti ufficiali per ogni importo, la somma delle voci, la lettura delle scansioni e cosa resta fuori.", corta=True, icona="shield")
    pagina("come-lavoriamo/", "Come lavoriamo: fonti, controlli e correzioni | Paga CCNL",
           "Come Paga CCNL legge i minimi dei contratti: due fonti ufficiali per ogni cifra, controllo delle somme, lettura delle scansioni e cifre escluse.",
           corpo, testata, briciole=[("Home", ""), ("Come lavoriamo", "come-lavoriamo/")])


# Pagina «Contatti» (6/12/2026, revisione AdSense: il sito non aveva una pagina di contatto). Modulo Netlify «contatti» con lo stesso
# schema di «Segnala un errore» (data-netlify, campo trappola bot-field, consenso obbligatorio, email facoltativa). Nessun indirizzo
# email, telefono o nome in pagina. Pagina di servizio: in indice e in sitemap, sempre senza script AdSense (SENZA_PUBBLICITA).
MODULO_CONTATTI = """<form name="contatti" method="POST" data-netlify="true" netlify-honeypot="bot-field" class="form card" data-lista="contatti-ok" id="modulo">
<input type="hidden" name="form-name" value="contatti">
<p class="hp"><label>Lascia vuoto questo campo <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>Di cosa si tratta<select name="motivo" required><option value="errore">Un errore in una cifra o in una pagina</option>
<option value="domanda-dati">Una domanda sui dati o sulle fonti</option><option value="privacy">I miei dati personali</option>
<option value="altro">Altro sul sito</option></select></label>
<label>Il tuo messaggio<textarea name="messaggio" required rows="6" maxlength="3000"></textarea></label>
<label>Pagina del sito (facoltativa)<input type="text" name="pagina" maxlength="300" placeholder="Per esempio /terziario-commercio/5-livello/"></label>
<label>La tua email (facoltativa, solo se vuoi una risposta)<input type="email" name="email" maxlength="200" autocomplete="email"></label>
<label class="check"><input type="checkbox" name="consenso" value="si" required><span>Accetto che il messaggio, e l'email se l'ho scritta, siano conservati per leggere e rispondere al messaggio (vedi la <a href="/privacy/#contatti">privacy</a>).</span></label>
<p class="small" data-errore hidden style="margin:0;color:var(--warm-ink);font-weight:700">Invio non riuscito. Riprova tra poco.</p>
<button type="submit" class="btn">Invia il messaggio</button>
</form>
<div class="nota ok" id="contatti-ok" tabindex="-1" hidden>""" + ico("check") + """<p><strong>Messaggio inviato.</strong> Leggiamo tutti i messaggi, ma non possiamo garantire una risposta.</p></div>"""


def contatti():
    corpo = ('<div class="card pull testo"><p><strong>Per scrivere a Paga CCNL usa il modulo di questa pagina.</strong> Il messaggio arriva a chi gestisce il sito: '
             'non al CNEL, non al Ministero del Lavoro, non a un sindacato e non al tuo datore di lavoro.</p></div>'
             '<h2 id="per-cosa">Per cosa puoi scriverci</h2><div class="testo"><ul>'
             '<li><strong>Un errore</strong>: una cifra che non coincide con il documento ufficiale, un livello sbagliato, un link che non funziona. '
             'Se puoi, scrivi la pagina e il link alla fonte: controlliamo sulla fonte ufficiale, non sul messaggio da solo.</li>'
             '<li><strong>Una domanda sui dati</strong>: da quale documento viene una cifra, perché un contratto o un livello non c\'è, come calcoliamo la paga oraria. '
             'Il metodo è spiegato in <a href="/come-lavoriamo/">Come lavoriamo</a>.</li>'
             '<li><strong>I tuoi dati</strong>: se hai usato uno dei moduli del sito e vuoi sapere quali dati abbiamo o farli cancellare.</li></ul></div>'
             '<h2 id="cosa-non">Cosa non possiamo fare</h2><div class="testo"><p>Paga CCNL dà informazioni generali sui minimi dei contratti. '
             '<strong>Non è consulenza legale, né consulenza del lavoro o sulla busta paga</strong>: non controlliamo il tuo cedolino, non diciamo quale contratto o '
             'livello vale nel tuo caso e non calcoliamo il netto. Per il tuo caso rivolgiti a un consulente del lavoro, a un patronato o al sindacato.</p></div>'
             '<h2 id="risposta">La risposta</h2><div class="testo"><p>Leggiamo tutti i messaggi, ma <strong>non possiamo garantire una risposta</strong> né i tempi. '
             'Se lasci l\'email la usiamo solo per rispondere a questo messaggio. Quando una segnalazione è giusta, correggiamo la pagina e lo scriviamo nella pagina stessa.</p></div>'
             '<h2 id="scrivici">Scrivici</h2>' + MODULO_CONTATTI +
             '<p class="small">Cosa succede ai dati del modulo e per quanto tempo li teniamo: <a href="/privacy/#contatti">privacy</a>. '
             'Per una cifra sbagliata puoi usare anche il modulo <a href="/come-lavoriamo/#segnala">«Segnala un errore»</a>.</p>'
             f'<script>{AN.JS_MODULI}</script>')  # invio senza cambiare pagina e messaggio «inviato» (senza JavaScript: invio normale di Netlify)
    testata = banda("Contatti", "Contatti", "Un modulo per segnalare errori e fare domande sui dati del sito.", corta=True, icona="info")
    pagina("contatti/", "Contatti | Paga CCNL",
           "Come scrivere a Paga CCNL: il modulo per segnalare un errore o fare una domanda sui dati. Non è consulenza legale o sulla busta paga.",
           corpo, testata, briciole=[("Home", ""), ("Contatti", "contatti/")])


def chi_siamo():
    corpo = ('<div class="card pull testo"><p><strong>Paga CCNL è un sito informativo indipendente e gratuito.</strong> Mette in pagine semplici i minimi dei contratti '
             'collettivi nazionali, livello per livello, con la paga oraria calcolata come dice il contratto e il link ai documenti ufficiali.</p></div>'
             '<h2>Perché esiste</h2><div class="testo"><p>Le tabelle dei minimi stanno in PDF di centinaia di pagine, spesso scansionati, oppure nelle tabelle del costo '
             'del lavoro del Ministero, scritte in importi annui. Chi cerca «quanto prende un 4° livello a 30 ore» o «paga oraria colf 2026» trova cifre diverse da '
             'un sito all\'altro. Qui ogni cifra ha accanto le sue due fonti.</p></div>'
             '<h2>Cosa non siamo</h2><div class="testo"><ul><li>Non siamo il CNEL, il Ministero del Lavoro, un sindacato o un\'associazione di imprese, e non siamo '
             'legati a nessuno di loro.</li><li>Non facciamo consulenza del lavoro e non calcoliamo il netto in busta paga.</li><li>Non raccogliamo dati di chi legge, '
             'a parte i moduli facoltativi: quello per segnalare un errore, quello della pagina <a href="/contatti/">Contatti</a> e quelli della lista d\'attesa per professionisti.</li></ul></div>'
             '<h2>Come si sostiene</h2><div class="testo"><p>Il sito può mostrare pubblicità di Google AdSense. La pubblicità non cambia nessuna cifra e nessuno '
             'paga per comparire.</p><p>Stiamo valutando una versione a pagamento <a href="/per-consulenti-e-aziende/">per consulenti e aziende</a>: oggi non è in vendita, '
             'e le pagine dei livelli restano gratuite.</p><p>Paga CCNL fa parte di una piccola rete di siti informativi gratuiti dello stesso gestore. Come controlliamo le cifre: '
             '<a href="/come-lavoriamo/">come lavoriamo</a>.</p></div>')
    testata = banda("Chi siamo", "Chi siamo", "Un sito indipendente che rende leggibili i minimi dei contratti nazionali.", corta=True, icona="info")
    pagina("chi-siamo/", "Chi siamo | Paga CCNL", "Paga CCNL è un sito indipendente e gratuito con i minimi dei contratti nazionali per livello, presi da due fonti ufficiali.",
           corpo, testata, briciole=[("Home", ""), ("Chi siamo", "chi-siamo/")])


PRIVACY_AGGIORNATA = date(2026, 12, 6)  # ultima modifica del testo della privacy (6/12/2026: modulo della pagina Contatti)


def privacy():
    cookie = MON.privacy_cookie("it", SITO_ID) or ('<h2>Cookie e contatore visite</h2><p>Per contare le visite usiamo GoatCounter, che non usa cookie. '
                                                  'Il sito non usa cookie di profilazione e non mostra pubblicità.</p>')
    corpo = ('<div class="card pull testo"><p>Questa pagina spiega quali dati tratta Paga CCNL (pagaccnl.com). In breve: pochissimi.</p></div>'
             '<div class="testo"><h2>Chi tratta i dati</h2><p>Titolare del trattamento è Massimiliano Cori (Italia), che gestisce Paga CCNL come progetto indipendente. '
             'Puoi scriverci con il modulo della pagina <a href="/contatti/">Contatti</a> o con il modulo <a href="/come-lavoriamo/#segnala">«Segnala un errore»</a>, '
             'anche per le richieste sui tuoi dati.</p>'
             '<h2>Il calcolo in pagina</h2><p>Il calcolo per ore settimanali avviene nel tuo browser: le ore che scrivi non vengono inviate né salvate. '
             'Il sito ricorda nel browser solo la scelta del tema chiaro o scuro (memoria locale).</p>'
             f'{cookie}'
             '<h2>Hosting</h2><p>Il sito è ospitato da Netlify, Inc., che tratta dati tecnici (come l\'indirizzo IP) per consegnare le pagine e proteggere il servizio. '
             'Netlify può trattare i dati fuori dall\'UE con le garanzie previste dal GDPR (clausole contrattuali standard). Non vendiamo né cediamo i tuoi dati.</p>'
             '<h2 id="segnalazioni">Modulo «Segnala un errore»</h2><p>Se usi il modulo riceviamo la pagina che indichi, il messaggio, il link alla fonte e, solo se la scrivi, '
             'la tua email. Il modulo è gestito da Netlify Forms per nostro conto. Usiamo questi dati solo per controllare la segnalazione e, se hai lasciato l\'email, '
             'risponderti; li cancelliamo quando la segnalazione è chiusa. La base giuridica è il consenso dato con la casella del modulo (art. 6.1.a GDPR), che puoi ritirare quando vuoi: '
             'per chiedere la cancellazione basta un\'altra segnalazione. Non ci sono account né newsletter.</p>'
             '<h2 id="contatti">Modulo della pagina «Contatti»</h2><p>Se usi il modulo della pagina <a href="/contatti/">Contatti</a> riceviamo l\'argomento che scegli, '
             'il messaggio, la pagina che indichi e, solo se la scrivi, la tua email. Il modulo è gestito da Netlify Forms per nostro conto. Usiamo questi dati solo per '
             'leggere il messaggio, controllare quello che segnali e, se hai lasciato l\'email, risponderti. Li cancelliamo quando la richiesta è chiusa, e comunque entro '
             '12 mesi dall\'invio. La base giuridica è il consenso dato con la casella del modulo (art. 6.1.a GDPR), che puoi ritirare quando vuoi con un altro messaggio.</p>'
             f'{AN.PRIVACY}'
             '<h2>I tuoi diritti</h2><p>Puoi chiedere accesso, correzione, cancellazione, limitazione, portabilità e opposizione (artt. 15-22 GDPR) e fare reclamo al Garante per la protezione dei dati '
             'personali (<a href="https://www.garanteprivacy.it" rel="noopener">garanteprivacy.it</a>).</p>'
             f'<h2>Modifiche</h2><p>Aggiorniamo questa pagina quando il sito cambia. Ultimo aggiornamento: {data_lunga(max(AN.AGGIORNATO, PRIVACY_AGGIORNATA))}.</p></div>')
    breve = MON.privacy_breve("it", SITO_ID) or "Cosa raccogliamo (pochissimo) e come funziona il contatore delle visite."
    testata = banda("Privacy", "Privacy", h(breve), corta=True, icona="lock")
    pagina("privacy/", "Privacy | Paga CCNL", "Privacy di Paga CCNL: calcolo nel browser, contatore delle visite senza cookie e pubblicità di Google solo con il tuo consenso.",
           corpo, testata, briciole=[("Home", ""), ("Privacy", "privacy/")])


def pagina_404():
    corpo = ('<div class="card pull"><p>La pagina che cerchi non esiste. Torna alla <a href="/">tabella di tutti i livelli</a> oppure scegli un contratto.</p></div>'
             '<ul class="griglia" style="margin-top:20px">' + "".join(f'<li><a href="/{pagina_url(c)}"><b>{h(C[c]["nome_breve"])}</b><span>CNEL {C[c]["codice_cnel"]}</span></a></li>' for c in ORDINE) + "</ul>")
    testata = banda("Errore 404", "Pagina non trovata", "Questo indirizzo non ha una pagina.", corta=True, icona="alert")
    pagina("", "Pagina non trovata | Paga CCNL", "Pagina non trovata.", corpo, testata.replace("{bc}", ""), indicizza=False, file="404.html")


_RE_FUORI_MISURA = re.compile(r"<(nav|script|style|svg|select|blockquote|q)\b.*?</\1>", re.S | re.I)


def misura_sito():
    """{file: (parole proprie, somiglianza con la pagina più simile della stessa sezione)} per le pagine HTML di sito/
    (misura dello studio del 5/12/2026, citazioni escluse). Sezione = prima cartella; le pagine di primo livello stanno insieme."""
    from collections import Counter
    parole = {}
    for f in sorted(SITO.rglob("*.html")):
        m = re.search(r"<main[^>]*>(.*?)</main>", f.read_text(encoding="utf-8"), re.S)
        if m:
            parole[f] = re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", _RE_FUORI_MISURA.sub(" ", m.group(1)))).lower())
    gruppi = {f: [tuple(w[i:i + 5]) for i in range(len(w) - 4)] for f, w in parole.items()}
    insiemi = {f: set(g) for f, g in gruppi.items()}
    in_quante = Counter(g for gg in insiemi.values() for g in gg)
    sezione = lambda f: f.relative_to(SITO).parts[0] if len(f.relative_to(SITO).parts) > 2 else ""   # noqa: E731
    out = {}
    for f, w in parole.items():
        comune = [False] * len(w)
        for i, g in enumerate(gruppi[f]):
            if in_quante[g] >= 3:
                comune[i:i + 5] = [True] * 5
        simile = 0.0
        for q, b in insiemi.items():
            if q != f and sezione(q) == sezione(f) and insiemi[f] and b:
                x = len(insiemi[f] & b)
                simile = max(simile, x / (len(insiemi[f]) + len(b) - x))
        out[f] = (comune.count(False), round(simile, 3))
    return out


def cancello_pubblicita():
    """A sito finito: toglie lo script AdSense dalle pagine sotto MIN_PAROLE_PROPRIE_ADSENSE parole proprie o con somiglianza da
    MAX_SOMIGLIANZA_ADSENSE in su (tocca solo quella riga del <head>: l'impronta del lastmod non la vede). Scrive
    dati/cancello_pubblicita.json con la misura di ogni pagina. Restituisce [(pagina, parole proprie, somiglianza)] tolte."""
    tag = MON.tag_adsense(SITO_ID)
    misura, tolte = {}, []
    for f, (n, s_) in misura_sito().items():
        nome = f.relative_to(SITO).as_posix()
        t = f.read_text(encoding="utf-8")
        testa = t[:t.find("</head>")]
        if tag and tag in testa and (n < MIN_PAROLE_PROPRIE_ADSENSE or s_ >= MAX_SOMIGLIANZA_ADSENSE):
            f.write_text(t.replace("\n" + tag, "\n" + MON.SEGNO_SENZA_ADSENSE, 1), encoding="utf-8")
            tolte.append((nome, n, s_))
            testa = ""
        misura[nome] = {"parole_proprie": n, "somiglianza": s_, "adsense": bool(tag) and tag in testa}
    (DATI / "cancello_pubblicita.json").write_text(json.dumps({
        "_nota": ("Scritto da genera.py (cancello_pubblicita): parole proprie (citazioni escluse) e somiglianza di ogni pagina, e se la pagina ha lo "
                  "script AdSense. Sotto la soglia, privacy e 404: senza script. verifica.py rifà la misura. Non modificare a mano."),
        "soglia_parole_proprie": MIN_PAROLE_PROPRIE_ADSENSE, "soglia_somiglianza": MAX_SOMIGLIANZA_ADSENSE, "pagine": misura}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return tolte


def extra():
    (SITO / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL_SITO}/sitemap.xml\n", encoding="utf-8")
    (SITO / f"{CHIAVE_INDEXNOW}.txt").write_text(CHIAVE_INDEXNOW, encoding="utf-8")
    MON.scrivi_ads_txt(SITO_ID, SITO)
    date_ = date_lastmod()
    voci = "".join(f"<url><loc>{URL_SITO}/{u}</loc><lastmod>{date_[u]}</lastmod></url>" for u in URLS)
    (SITO / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{voci}</urlset>\n', encoding="utf-8")
    righe = []   # 5/12/2026: 301 delle pagine tolte, prima il vecchio indirizzo (un salto solo), poi il dominio
    # 29/12/2026: anche l'indirizzo di prova del ramo (HOST_RAMO) va dritto alla pagina finale sul dominio, con un salto solo: le righe
    # assolute stanno prima di quella relativa (Netlify legge _redirects prima di netlify.toml), come esameb1/genera.py rinvii_vecchi_host_diretti()
    for p_ in sorted(RINVII):
        a_ = arrivo_rinvio(p_)   # 29/12/2026: con l'ancora della riga del livello nell'indice, come beforeyoufly
        righe += [f"{HOST_VECCHIO}/{p_} {URL_SITO}/{a_} 301!", f"{HOST_RAMO}/{p_} {URL_SITO}/{a_} 301!", f"/{p_} /{a_} 301"]
    (SITO / "_redirects").write_text("\n".join(righe) + "\n", encoding="utf-8")
    _vecchi = json.loads((DATI / "vecchi_indirizzi.json").read_text(encoding="utf-8"))  # 30/12/2026
    (SITO / "sitemap-vecchi-indirizzi.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{_vecchi['host']}{escape(p)}</loc></url>\n" for p in _vecchi["percorsi"]) + "</urlset>\n", encoding="utf-8")
    (SITO / "netlify.toml").write_text("""[build]
  publish = "."
  command = ""
  # Pubblica solo se è cambiato qualcosa in ccnl/sito (ogni pubblicazione consuma crediti Netlify).
  # Impostazioni del sito su Netlify: Base directory = ccnl/sito, Build command vuoto, Publish directory = "."
  ignore = "git diff --quiet $CACHED_COMMIT_REF $COMMIT_REF -- ."

# 30/12/2026: unica eccezione al 301 del vecchio indirizzo: la sitemap dei vecchi URL resta leggibile su paga-ccnl.netlify.app,
# così Search Console (proprietà del vecchio indirizzo) fa rileggere a Google i vecchi URL e trova i 301 verso il dominio.
[[redirects]]
  from = "https://paga-ccnl.netlify.app/sitemap-vecchi-indirizzi.xml"
  to = "/sitemap-vecchi-indirizzi.xml"
  status = 200
  force = true

[[headers]]
  for = "/sitemap-vecchi-indirizzi.xml"
  [headers.values]
    X-Robots-Tag = "noindex"

# Dominio proprio dal 13/11/2026: il vecchio indirizzo paga-ccnl.netlify.app porta al nuovo, pagina per pagina.
[[redirects]]
  from = "https://paga-ccnl.netlify.app/*"
  to = "https://pagaccnl.com/:splat"
  status = 301
  force = true

[[redirects]]
  from = "https://ccr-b7fd6b9e-n096cr--paga-ccnl.netlify.app/*"
  to = "https://pagaccnl.com/:splat"
  status = 301
  force = true

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    X-Frame-Options = "DENY"
    Permissions-Policy = "camera=(), microphone=(), geolocation=()"

[[headers]]
  for = "/assets/*"
  [headers.values]
    Cache-Control = "public, max-age=604800"
""", encoding="utf-8")


def copia_grafica():
    (SITO / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for f in (RADICE / "grafica" / "fonts").glob("*.woff2"):
        shutil.copy(f, SITO / "assets" / "fonts" / f.name)
    og = RADICE / "grafica" / "og.png"
    if og.exists():
        shutil.copy(og, SITO / "assets" / "og.png")
    for nome, t in ASSET.items():
        (SITO / "assets" / nome).write_text(t, encoding="utf-8")


def controlli():
    err = []
    for fid, es in FONTI.items():
        if es.get("http") != 200:
            err.append(f"fonte {fid}: HTTP {es.get('http')}")
        manca = [c for c, ok in es.get("trovate", {}).items() if not ok]
        if manca:
            err.append(f"fonte {fid}: frasi non trovate {manca}")
    avvisi = []
    for cid in C:
        for L in C[cid]["livelli"]:
            cur, _, _, sospese = stato_livello(cid, L)
            if cur is None:
                err.append(f"{cid}/{L['id']}: nessuna tabella in vigore")
            # una data di aumento esclusa che entra in vigore non ferma più il sito: la pagina resta sull'ultima cifra verificata
            # con una nota in alto (se le voci sono confermate dalle due fonti) oppure sparisce (se la seconda fonte non coincide)
            if sospese:
                avvisi.append(f"{cid}/{L['id']}: dal {sospese[-1]['dal']} la tabella in vigore non passa i controlli; la pagina mostra l'ultimo minimo verificato ({cur['dal']}) con la nota")
            elif cur and not cur["pubblicabile"] and cur["dal"] > CONTROLLO.isoformat():
                avvisi.append(f"{cid}/{L['id']}: dal {cur['dal']} la tabella in vigore non passa i controlli ({'; '.join(cur['motivi'])}): pagina non pubblicata")
    if domestico_vecchio():
        avvisi.append(f"lavoro domestico: manca la tabella del {OGGI.year}; le pagine mostrano quella dell'anno prima con la nota (NOTE.md)")
    if avvisi:
        print("AVVISI (il sito si genera lo stesso):\n" + "\n".join(sorted(set(avvisi))), file=sys.stderr)
    if err:
        raise SystemExit("ERRORI NEI DATI:\n" + "\n".join(err))


def main():
    controlli()
    conserva = {}
    if SITO.exists():
        conserva = {p.name: p.read_bytes() for p in SITO.glob("google*.html")}
        shutil.rmtree(SITO)
    SITO.mkdir()
    for nome, contenuto in conserva.items():
        (SITO / nome).write_bytes(contenuto)
    copia_grafica()
    home()
    for cid in ORDINE:
        pagina_contratto(cid)
        for L in livelli_pubblicati(cid):
            if ha_pagina(cid, L):   # 5/12/2026: le pagine dell'elenco dati/rimozione.json non si scrivono più
                (pagina_domestico if cid == "domestico" else lambda x: pagina_livello(cid, x))(L)
    colf_badanti()
    AN.genera(sys.modules[__name__])  # 27/11/2026: /annuncio-di-lavoro/, /annuncio-di-lavoro/cosa-scrivere/, /per-consulenti-e-aziende/, /api/
    INV.genera(sys.modules[__name__])  # 27/11/2026: /preavviso/ e /tredicesima/, indice più una pagina per contratto
    come_lavoriamo()
    chi_siamo()
    contatti()
    privacy()
    pagina_404()
    extra()
    (DATI / "titoli_misurati.json").write_text(json.dumps({
        "_nota": ("Scritto da genera.py: per ogni pagina il titolo, l'h1 e la frase misurata che li ha decisi (volume mensile in Italia dal file "
                  f"{FILE_VOLUMI.name}). frase null = nessuna forma misurata per quella pagina: titolo con il modello del contratto o quello di prima. "
                  "verifica.py controlla che titolo e h1 siano quelli delle pagine e che la frase abbia quel volume nel file."),
        "file_volumi": FILE_VOLUMI.name, "min_volume": MIN_VOLUME, "pagine": TITOLI_MISURATI}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    non_esistono = sorted(p_ for p_ in TOLTE if p_ not in {pagina_url(c, L) for c in ORDINE for L in C[c]["livelli"]})
    if non_esistono or any(a not in URLS for a in RINVII.values()):
        raise SystemExit(f"rimozione.json: pagine sconosciute {non_esistono} oppure arrivo di un 301 che non è una pagina in indice")
    tolte = cancello_pubblicita()
    print(f"Pagine in indice senza AdSense (meno di {MIN_PAROLE_PROPRIE_ADSENSE} parole proprie o somiglianza da {MAX_SOMIGLIANZA_ADSENSE}): {len(tolte)}:"
          + "".join(f" {u} ({n}; {s_})" for u, n, s_ in tolte))
    n_liv = sum(1 for c in ORDINE for L in livelli_pubblicati(c) if ha_pagina(c, L))
    print(f"Sito generato in {SITO}: {len(URLS)} pagine indicizzabili + 404 ({n_liv} pagine livello, {len(TOLTE)} tolte con 301). Fonti controllate il {data_lunga(CONTROLLO)}.")


if __name__ == "__main__":
    main()
