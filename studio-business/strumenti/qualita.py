#!/usr/bin/env python3
"""Controlli anti-errore della rete (29/12/2026).

Due controlli obbligatori, oltre a genera/verifica di ogni sito:

  python3 studio-business/strumenti/qualita.py contenuto <sito>      # PRIMA di pubblicare
  python3 studio-business/strumenti/qualita.py contenuto <sito> --salva   # dopo una pubblicazione riuscita
  python3 studio-business/strumenti/qualita.py live <sito>           # DOPO ogni pubblicazione (online)

<sito> = esameb1 | visaincome | beforeyoufly | ccnl | paytax

«contenuto» misura il testo come lo vede Google: cifre mascherate (una frase uguale
con un numero diverso NON conta come propria). Parole proprie = parole che stanno in
gruppi di 5 parole che compaiono in meno di 3 pagine del sito. Confronta con la base
salvata e blocca se il lotto peggiora il sito o se una pagina nuova è uno stampo.

«live» legge il sito online con un client semplice: ogni URL della sitemap risponde 200
senza rinvii e ha canonical su sé stessa; vecchio indirizzo netlify.app e indirizzo di
ramo fanno UN solo 301 verso la stessa pagina sul dominio; le pagine tolte fanno UN solo
301 verso una pagina che risponde 200.
"""
import collections, datetime as dt, glob, html, itertools, json, os, re, sys, time
import urllib.error, urllib.request

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(RADICE, "studio-business", "strumenti", "qualita_base.json")
UA = "Python-urllib/3 (client semplice, nessun browser)"
RAMO = "ccr-b7fd6b9e-n096cr"
SITI = {
    "esameb1": ("esameb1.eu", "esameb1"),
    "visaincome": ("visaincomechecker.com", "visa-income-checker"),
    "beforeyoufly": ("before-you-fly.com", "before-you-fly"),
    "ccnl": ("pagaccnl.com", "paga-ccnl"),
    "paytax": ("payrolltaxbystate.com", "payroll-tax-by-state"),
}
# Soglie (misura severa, cifre mascherate)
NUOVA_MIN_PROPRIE = 250   # una pagina nuova deve avere almeno 250 parole proprie
DEBOLE = 150              # pagina debole: meno di 150 parole proprie
COPPIA = 0.6              # somiglianza oltre cui due pagine sono lo stesso stampo
TITOLO_MAX, DESCR_MAX = 65, 160

MESI = {m: i + 1 for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split())}
MESI.update({m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())})
RE_DATA = re.compile(r"\b(\d{1,2}) (" + "|".join(MESI) + r") (20\d\d)\b", re.I)
RE_PROSSIMA = re.compile(r"\b(next|upcoming|prossim[aoie])\s+(date|dates|session|sessions|round|exam|due date|deadline|return|data|date|sessione|sessioni|turno|scadenza|esame)\b[^.]{0,30}$", re.I)
RE_DATATA = re.compile(r"\b(controllat[oaie] il|lett[oaie] il|verificat[oaie] il|checked on|read on|verified on|last checked)\b", re.I)


def pagine(sito):
    # QUALITA_SITI=<cartella> legge i siti da una copia (es. lo stato pubblicato estratto con git archive)
    cart = os.path.join(os.environ.get("QUALITA_SITI", RADICE), sito, "sito")
    out = {}
    for f in sorted(glob.glob(cart + "/**/*.html", recursive=True)):
        rel = f[len(cart):]
        url = rel[: -len("index.html")] if rel.endswith("index.html") else rel
        t = open(f, encoding="utf-8").read()
        rob = re.search(r'<meta name="robots" content="([^"]*)"', t)
        if (rob and "noindex" in rob.group(1)) or url.endswith("404.html") or 'http-equiv="refresh"' in t:
            continue
        corpo = t[t.find("<body"):]
        corpo = re.sub(r"<(script|style)\b.*?</\1>", " ", corpo, flags=re.S)
        m = re.search(r"<main\b.*?</main>", corpo, re.S)
        testo = m.group(0) if m else corpo
        testo = re.sub(r"<nav\b.*?</nav>", " ", testo, flags=re.S)
        testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", testo))).strip()
        tit = re.search(r"<title>(.*?)</title>", t, re.S)
        des = re.search(r'<meta name="description" content="([^"]*)"', t)
        out[url] = {
            "testo": testo,
            "titolo": html.unescape(tit.group(1)).strip() if tit else "",
            "descr": html.unescape(des.group(1)) if des else "",
            "faqpage": len(re.findall(r'"@type"\s*:\s*"FAQPage"', t)),
        }
    return out


def misura(P):
    tok = {u: re.findall(r"\S+", re.sub(r"\d[\d.,']*", "#", d["testo"].lower())) for u, d in P.items()}
    gr = {u: [tuple(w[i:i + 5]) for i in range(len(w) - 4)] for u, w in tok.items()}
    df = collections.Counter(g for u in gr for g in set(gr[u]))
    proprie = {}
    for u, w in tok.items():
        buone = set()
        for i, g in enumerate(gr[u]):
            if df[g] < 3:
                buone.update(range(i, i + 5))
        proprie[u] = len(buone)
    S = {u: set(g) for u, g in gr.items()}
    mx = {u: (0.0, "") for u in P}
    coppie = []
    urls = list(P)
    for a, b in itertools.combinations(urls, 2):
        sa, sb = S[a], S[b]
        if not sa or not sb:
            continue
        inter = len(sa & sb)
        if not inter:
            continue
        j = inter / len(sa | sb)
        if j > mx[a][0]:
            mx[a] = (j, b)
        if j > mx[b][0]:
            mx[b] = (j, a)
        if j > COPPIA:
            coppie.append((round(j, 3), a, b))
    return proprie, mx, coppie


def scadute(P, oggi):
    trovate = []
    for u, d in P.items():
        t = d["testo"]
        for m in RE_DATA.finditer(t):
            try:
                g = dt.date(int(m.group(3)), MESI[m.group(2).lower()], int(m.group(1)))
            except ValueError:
                continue
            prima = t[max(0, m.start() - 70):m.start()]
            # «non erano ancora pubblicate il 10 dicembre» è una data di lettura, non una data prossima
            if re.search(r"\b(il|on|al|as of|since|dal|del)\s*$", prima, re.I):
                continue
            if g < oggi and RE_PROSSIMA.search(prima):
                trovate.append((u, m.group(0)))
    return trovate


def contenuto(sito, salva):
    P = pagine(sito)
    proprie, mx, coppie = misura(P)
    oggi = dt.date.today()
    deboli = sorted(u for u in P if proprie[u] < DEBOLE)
    datate = sum(len(RE_DATATA.findall(d["testo"])) for d in P.values())
    faq = sum(d["faqpage"] for d in P.values())
    tit_lunghi = sorted(u for u, d in P.items() if len(d["titolo"]) > TITOLO_MAX)
    descr_lunghe = sorted(u for u, d in P.items() if len(d["descr"]) > DESCR_MAX)
    vecchie = scadute(P, oggi)
    ora = {
        "data": oggi.isoformat(), "pagine": len(P), "deboli": len(deboli), "coppie": len(coppie),
        "frasi_datate": datate, "faqpage": faq, "titoli_lunghi": len(tit_lunghi),
        "url": sorted(P),
    }
    base_tutte = json.load(open(BASE, encoding="utf-8")) if os.path.exists(BASE) else {}
    base = base_tutte.get(sito)
    errori, avvisi = [], []
    if base:
        nuove = [u for u in P if u not in set(base["url"])]
        for u in nuove:
            if proprie[u] < NUOVA_MIN_PROPRIE:
                errori.append(f"pagina nuova {u}: {proprie[u]} parole proprie (minimo {NUOVA_MIN_PROPRIE}): unirla a una pagina esistente o non pubblicarla")
            if mx[u][0] > COPPIA:
                errori.append(f"pagina nuova {u}: uguale per {mx[u][0]:.2f} a {mx[u][1]} (stampo)")
        if len(deboli) > base["deboli"]:
            errori.append(f"pagine deboli (< {DEBOLE} parole proprie) salite da {base['deboli']} a {len(deboli)}")
        if len(coppie) > base["coppie"]:
            errori.append(f"coppie di pagine stampo (> {COPPIA}) salite da {base['coppie']} a {len(coppie)}")
        if datate > base["frasi_datate"] * 1.1 + 5:
            errori.append(f"frasi «controllato il» salite da {base['frasi_datate']} a {datate}")
        if len(tit_lunghi) > base["titoli_lunghi"]:
            avvisi.append(f"titoli oltre {TITOLO_MAX} caratteri saliti da {base['titoli_lunghi']} a {len(tit_lunghi)}")
    else:
        avvisi.append("nessuna base salvata: questo è il punto di partenza (salvalo con --salva)")
    if faq and base and faq > base.get("faqpage", 0):
        errori.append(f"FAQPage nei dati strutturati saliti a {faq} (Google non lo mostra più: non aggiungerne)")
    elif faq:
        avvisi.append(f"FAQPage nei dati strutturati: {faq} (da togliere nel prossimo lotto di qualità)")
    for u, d in vecchie[:20]:
        errori.append(f"data passata presentata come prossima in {u}: «{d}»")
    print(f"== {sito}: {len(P)} pagine indicizzabili")
    print(f"   pagine deboli (< {DEBOLE} parole proprie, cifre mascherate): {len(deboli)}")
    print(f"   coppie stampo (> {COPPIA}): {len(coppie)}")
    print(f"   frasi datate: {datate} · FAQPage: {faq} · titoli > {TITOLO_MAX}: {len(tit_lunghi)} · descrizioni > {DESCR_MAX}: {len(descr_lunghe)}")
    if base:
        print(f"   base del {base['data']}: pagine {base['pagine']}, deboli {base['deboli']}, coppie {base['coppie']}, frasi datate {base['frasi_datate']}")
    peggiori = sorted(P, key=lambda u: proprie[u])[:8]
    print("   più deboli: " + ", ".join(f"{u} {proprie[u]}" for u in peggiori))
    for a in avvisi:
        print("   AVVISO", a)
    for e in errori:
        print("   ERRORE", e)
    print(f"   {len(errori)} errori")
    if salva and not errori:
        base_tutte[sito] = ora
        with open(BASE, "w", encoding="utf-8") as f:
            json.dump(base_tutte, f, ensure_ascii=False, indent=1, sort_keys=True)
        print("   base salvata")
    return 1 if errori else 0


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


APRI = urllib.request.build_opener(NoRedirect)


def leggi(url):
    for tent in range(3):
        try:
            r = APRI.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30)
            return r.status, r.headers.get("Location"), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429 and tent < 2:
                time.sleep(5)
                continue
            return e.code, e.headers.get("Location"), ""
        except Exception as e:
            if tent == 2:
                return 0, None, str(e)
            time.sleep(3)


def url_sitemap(host):
    vista, da_leggere, out = set(), [f"https://{host}/sitemap.xml"], []
    while da_leggere:
        s = da_leggere.pop()
        if s in vista:
            continue
        vista.add(s)
        st, _, corpo = leggi(s)
        if st != 200:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", corpo)
        if "<sitemapindex" in corpo:
            da_leggere += locs
        else:
            out += locs
    return sorted(set(out))


def tolte(sito):
    cart = os.path.join(os.environ.get("QUALITA_SITI", RADICE), sito, "sito")
    regole = []
    p = os.path.join(cart, "_redirects")
    if os.path.exists(p):
        for r in open(p, encoding="utf-8"):
            x = r.split()
            if len(x) >= 3 and x[0].startswith("/") and "*" not in x[0] and x[2].startswith("301"):
                regole.append(x[0])
    p = os.path.join(cart, "netlify.toml")
    if os.path.exists(p):
        regole += re.findall(r'from = "(/[^"*]+)"\s*\n\s*to = "[^"]+"\s*\n\s*status = 301', open(p, encoding="utf-8").read())
    return sorted(set(regole))


def live(sito):
    host, nome = SITI[sito]
    errori = []
    urls = url_sitemap(host)
    if not urls:
        print(f"== {sito}: sitemap non leggibile su {host}")
        return 1
    for u in urls:
        st, loc, corpo = leggi(u)
        if st != 200:
            errori.append(f"sitemap {u}: risponde {st} {loc or ''}")
            continue
        c = re.search(r'<link rel="canonical" href="([^"]+)"', corpo)
        if c and c.group(1) != u:
            errori.append(f"sitemap {u}: canonical su {c.group(1)}")
        time.sleep(0.15)
    campione = [u.split(host, 1)[1] for u in urls[:: max(1, len(urls) // 15)]][:15]
    rimosse = tolte(sito)
    campione_tolte = rimosse[:: max(1, len(rimosse) // 20)][:20]
    for h in (f"{nome}.netlify.app", f"{RAMO}--{nome}.netlify.app"):
        for p in campione + campione_tolte:
            st, loc, _ = leggi(f"https://{h}{p}")
            if st != 301 or not loc or not loc.startswith(f"https://{host}/"):
                errori.append(f"{h}{p}: {st} {loc or ''} (atteso un 301 verso https://{host}/...)")
                continue
            st2, loc2, _ = leggi(loc)
            if st2 != 200:
                errori.append(f"{h}{p} → {loc}: {st2} {loc2 or ''} (più di un salto o pagina non viva)")
            elif p in campione and loc.rstrip("/") != f"https://{host}{p}".rstrip("/"):
                errori.append(f"{h}{p} → {loc}: non è la stessa pagina")
            time.sleep(0.15)
    for p in campione_tolte:
        st, loc, _ = leggi(f"https://{host}{p}")
        if st != 301:
            errori.append(f"pagina tolta {p}: risponde {st} (atteso 301)")
            continue
        st2, loc2, _ = leggi(loc if loc.startswith("http") else f"https://{host}{loc}")
        if st2 != 200:
            errori.append(f"pagina tolta {p} → {loc}: {st2} {loc2 or ''} (due salti o destinazione non viva)")
        time.sleep(0.15)
    print(f"== {sito} online: {len(urls)} URL in sitemap, {len(campione)} pagine e {len(campione_tolte)} tolte provate su vecchio indirizzo e ramo")
    for e in errori[:40]:
        print("   ERRORE", e)
    print(f"   {len(errori)} errori")
    return 1 if errori else 0


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("contenuto", "live") or sys.argv[2] not in SITI:
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == "contenuto":
        sys.exit(contenuto(sys.argv[2], "--salva" in sys.argv))
    sys.exit(live(sys.argv[2]))
