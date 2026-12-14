"""Pagina /sedi/ di EsameB1 (14/12/2026): tutte le sedi d'esame B1 in una pagina sola, per regione e provincia.

Perché: il 14/12/2026 AdSense ha rifiutato il sito per «contenuti di scarso valore». Più di metà delle pagine erano pagine città
con la stessa struttura e poche parole proprie. Da quel giorno hanno una pagina solo le città di dati/struttura.json
(«citta_tenute»); le sedi di tutte le altre province si leggono qui, e i vecchi indirizzi /citta/<slug>/ rinviano qui con un 301.

Dati: solo dati/sedi.json (elenchi ufficiali di CILS, CELI, PLIDA e CERT.IT, con la fonte su ogni scheda), dati/sessioni.json per le
prossime date, dati/enti.json per i costi, dati/note_citta.json per le note locali delle città che non hanno più una pagina.
Nessun dato nuovo e nessuna deduzione: come scegliere la sede è scritto con le stesse regole già usate nelle pagine città.

Ancore: ogni provincia ha id = G.ancora_sedi(provincia) (per esempio /sedi/#arezzo); ogni regione id = "regione-" + slug.
Il campo «Cerca» filtra le schede nel browser (nessun dato esce dalla pagina); senza JavaScript la pagina è completa.
Chiamato da main() di genera.py: genera(G, prossime) e controlli(G)."""
import re
from html import escape, unescape

PERCORSO = "sedi/"
SENZA_PROVINCIA = "provincia-non-scritta"

CSS = (".sd-cerca{scroll-margin-top:76px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0 6px}"
       ".sd-cerca input{font:inherit;font-size:1rem;padding:11px 12px;min-height:48px;border:1.5px solid var(--line-2);border-radius:10px;"
       "background:var(--surface);color:var(--ink);flex:1 1 260px;min-width:0;max-width:520px}"
       ".sd-indice{display:grid;gap:10px 18px;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));margin:12px 0 0;padding:0;list-style:none}"
       ".sd-indice li{min-width:0}.sd-indice b{display:block}.sd-indice a{white-space:nowrap}.sd-indice span{font-size:.92rem;line-height:1.9}"
       ".sd-prov{margin:22px 0 0;padding-top:14px;border-top:1px solid var(--line-2);min-width:0}.sd-prov h3{margin:0 0 4px}"
       ".sd-prov>p{margin:4px 0 10px}.sd-nota{border-left:4px solid var(--brand);padding:2px 0 2px 14px;margin:14px 0 0}.sd-nota h4{margin:0 0 4px}"
       ".sd-tab td:first-child{font-weight:700}"
       ".sd-nomi{list-style:none;padding:0;margin:0 0 12px;display:grid;gap:6px 18px;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr))}"
       ".sd-nomi li{min-width:0;overflow-wrap:anywhere;font-size:.95rem;padding:4px 0}")
# Filtro nel browser: nasconde le schede che non contengono il testo scritto e le province rimaste vuote. Il nome di provincia e regione conta per tutte le sue schede.
JS = ("(function(){var c=document.getElementById('sd-cerca'),e=document.getElementById('sd-esito');if(!c)return;"
      "function n(t){return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}"
      "var P=[].slice.call(document.querySelectorAll('.sd-prov')).map(function(p){return{p:p,t:n(p.getAttribute('data-nome')),"
      "s:[].slice.call(p.querySelectorAll('.sedi>li,.sd-nomi>li')).map(function(l){return{l:l,t:n(l.textContent)}})}});"
      "function f(){var q=n(c.value.trim()),v=0;P.forEach(function(x){var tutta=!q||x.t.indexOf(q)>=0,k=0;"
      "x.s.forEach(function(s){var ok=tutta||s.t.indexOf(q)>=0;s.l.hidden=!ok;if(ok)k++});x.p.hidden=!k;v+=k});"
      "[].forEach.call(document.querySelectorAll('.sd-guida'),function(g){g.hidden=!!q});"
      "[].forEach.call(document.querySelectorAll('.sd-reg'),function(r){r.hidden=!r.querySelector('.sd-prov:not([hidden])')});"
      "var p1=document.querySelector('.sd-prov:not([hidden])');if(p1&&!p1.id)p1.id='sd-primo';"
      "e.innerHTML=q?(v?v+(v==1?' sede trovata':' sedi trovate')+' · <a>vedi i risultati ↓</a>'"
      "   :'Nessuna sede trovata: prova con il nome della provincia.'):'';var a=e.querySelector('a');if(a)a.setAttribute('hr'+'ef','#'+p1.id);"
      "var b=c.parentNode;if(q&&b.getBoundingClientRect().top>90)b.scrollIntoView()}"
      "c.addEventListener('input',f);})();")


def conteggio(G, lista):
    return ", ".join(f"{sum(1 for s in lista if s['ente'] == e)} {e}" for e in G.ENTE if any(s["ente"] == e for s in lista))


def gruppi(G):
    """{regione: {provincia: [sedi]}} in ordine alfabetico; la sede senza provincia nell'elenco ufficiale va in fondo, a parte."""
    reg = {}
    senza = []
    for s in G.sedi:
        if not s.get("provincia") or not s.get("regione"):
            senza.append(s)
            continue
        reg.setdefault(s["regione"], {}).setdefault(s["provincia"], []).append(s)
    ordina = lambda lista: sorted(lista, key=lambda s: (G.norma_luogo(s["citta"]), G.ORDINE_ENTI.index(s["ente"]), s["nome"]))  # noqa: E731
    return {r: {p: ordina(reg[r][p]) for p in sorted(reg[r], key=G.norma_luogo)} for r in sorted(reg, key=G.norma_luogo)}, ordina(senza)


def nome_prov(p):
    """Nome da mostrare: "Bolzano/Bozen" e "Valle d'Aosta/Vallée d'Aoste" restano come li scrive l'elenco."""
    return p


def nota_locale(G, c):
    """Nota «Da sapere» di una città che non ha più una pagina (dati/note_citta.json): stesse frasi e stesse fonti di prima."""
    n = G.NOTE_CITTA.get(c["slug"])
    if not n:
        return ""
    fonti = "; ".join(f'<a href="{escape(f["url"])}" rel="noopener">{escape(f["nome"])}</a>, letta il {G.data_breve(f["letta_il"])}' for f in n["fonti"])
    return (f'<div class="sd-nota"><h4>{G.ic("info")}Da sapere {G.a_(c)}</h4>' + "".join(f"<p>{escape(x)}</p>" for x in n["frasi"])
            + f'<p class="small">{"Fonte" if len(n["fonti"]) == 1 else "Fonti"}: {fonti}.</p></div>')


def pagina_della_sede(G, s):
    """La pagina città che ha già la scheda completa di questa sede (tutta la provincia per un capoluogo, il solo comune per le
    altre città), o None. Per queste sedi /sedi/ scrive solo nome e comune e rimanda alla pagina: la scheda non si ripete due volte."""
    return next((c for c in G.citta if G.citta_indicizzata(c) and s in G.sedi_pagina(c)), None)


def riga_breve(G, s, c):
    return (f'<li class="s-{s["ente"].replace(".", "")}">{G.eb(s["ente"])} <strong>{escape(s["nome"])}</strong>, {escape(s["citta"])} · '
            f'<a href="../citta/{c["slug"]}/#sedi-{G.SLUG_ENTE[s["ente"]]}">indirizzo e contatti</a></li>')


def elenco_sedi(G, lista):
    """Schede complete per le sedi che non hanno una pagina città; righe brevi (nome, comune, link) per le altre."""
    brevi = [(s, pagina_della_sede(G, s)) for s in lista]
    piene = [s for s, c in brevi if not c]
    brevi = [(s, c) for s, c in brevi if c]
    return ((f'<ul class="sd-nomi">{"".join(riga_breve(G, s, c) for s, c in brevi)}</ul>' if brevi else "")
            + (f'<ul class="sedi">{"".join(G.scheda_sede(s) for s in piene)}</ul>' if piene else ""))


def blocco_provincia(G, provincia, lista):
    citta_qui = [c for c in G.citta if c["provincia"] == provincia]
    con_pagina = [c for c in citta_qui if G.citta_indicizzata(c)]
    righe = []
    if con_pagina:
        righe.append("Indirizzi, contatti e prossime date ente per ente: " + ", ".join(f'<a href="../citta/{c["slug"]}/">esame B1 {G.a_(c)}</a>' for c in con_pagina) + ".")
    sl = G.pref_di(provincia)
    if sl:
        sp = G.pref_pratica(sl)  # 14/12/2026: la Prefettura che tratta la pratica (Monza e della Brianza → Milano, dati/prefetture_locali.json)
        righe.append(f'Dopo l\'esame: <a href="../cittadinanza/#{G.ancora_pref(sp)}">ufficio cittadinanza della Prefettura {G.di_(G.PREF[sp]["nome"])}</a>'
                     + (f' (lo scrive la Prefettura {G.di_(G.PREF[sl]["nome"])} sulla sua pagina)' if sp != sl else "") + ".")
    comuni = list(dict.fromkeys(s["citta"] for s in lista))
    dove = (f" {'nel comune' if len(comuni) == 1 else 'in ' + str(len(comuni)) + ' comuni'}" if len(lista) > 1 else "")
    note = "".join(nota_locale(G, c) for c in citta_qui if not G.citta_indicizzata(c))
    return (f'<div class="sd-prov" id="{G.ancora_sedi(provincia)}" data-nome="{escape(provincia)} {escape(lista[0]["regione"])}">'
            f'<h3>{escape(nome_prov(provincia))} <small>({G.n_sedi(len(lista))})</small></h3>'
            f'<p class="small">{conteggio(G, lista)}{dove}. {" ".join(righe)}</p>'
            f'{elenco_sedi(G, lista)}{note}</div>')


def pagina(G, prossime):
    ic = G.ic
    reg, senza = gruppi(G)
    n = len(G.sedi)
    n_prov = sum(len(p) for p in reg.values())
    controllo = G.data_breve(max(s["verificato_il"] for s in G.sedi))
    per_ente = {e: sum(1 for s in G.sedi if s["ente"] == e) for e in G.ENTE}
    elenchi = G.elenco_e([f'<a href="../ente/{G.SLUG_ENTE[e]}/">{e}</a> ({per_ente[e]})' for e in G.ENTE])
    indice = "".join(
        f'<li><b><a href="#regione-{G.slug(r)}">{escape(r)}</a> ({sum(len(x) for x in reg[r].values())})</b><span>'
        + " · ".join(f'<a href="#{G.ancora_sedi(p)}">{escape(nome_prov(p))}</a> {len(reg[r][p])}' for p in reg[r]) + "</span></li>" for r in reg)
    blocchi = "".join(
        f'<section class="sd-reg"><h2 id="regione-{G.slug(r)}">{ic("pin")}{escape(r)} <small>({G.n_sedi(sum(len(x) for x in reg[r].values()))})</small></h2>'
        + "".join(blocco_provincia(G, p, reg[r][p]) for p in reg[r]) + "</section>" for r in reg)
    if senza:
        blocchi += (f'<section class="sd-reg"><h2 id="{SENZA_PROVINCIA}">{ic("attenzione")}Provincia non scritta nell\'elenco ufficiale <small>({G.n_sedi(len(senza))})</small></h2>'
                    f'<div class="sd-prov" data-nome=""><p class="small">Per {"questa sede" if len(senza) == 1 else "queste sedi"} l\'elenco ufficiale dell\'ente non scrive la provincia in modo che possiamo leggerla: '
                    f'la scheda riporta l\'indirizzo così com\'è scritto nella fonte.</p><ul class="sedi">{"".join(G.scheda_sede(s) for s in senza)}</ul></div></section>')
    prossima = [s for e in G.ENTE for s in [G.prossima_di(prossime, [e])] if s]
    prossima.sort(key=lambda s: (s["data"], s["ente"]))
    righe_enti = "".join(
        f'<tr><td>{G.eb(e)} {e}</td><td data-l="Sedi">{per_ente[e]}</td>'
        f'<td data-l="Costo">{escape(G.costo_breve(e)[0].upper() + G.costo_breve(e)[1:])}</td>'
        f'<td data-l="Elenco ufficiale"><a href="../ente/{G.SLUG_ENTE[e]}/">sedi {e} per regione</a></td></tr>' for e in G.ENTE)
    citta_pagina = sorted(G.citta_in_indice(), key=lambda c: c["nome"])
    faq = [
        ("Quante sedi d'esame B1 per la cittadinanza ci sono in Italia?",
         f"Negli elenchi ufficiali dei 4 enti, letti il {controllo}, le sedi in Italia sono {n}: {conteggio(G, G.sedi)}. Sono in {n_prov} province di {len(reg)} regioni."),
        ("Come mi iscrivo all'esame in una di queste sedi?",
         "Ci si iscrive presso la sede d'esame, non su questo sito. Scegli una sede, contattala con il telefono, l'email o il sito scritti nella scheda e chiedi costo, documenti e scadenza."),
        ("Le date dell'esame cambiano da sede a sede?",
         "No: le date d'esame di ogni ente sono le stesse in tutta Italia. Cambia la scadenza per iscriversi, che ogni sede può fissare prima del termine nazionale. "
         "L'elenco ufficiale dice che una sede è dell'ente, non in quali sessioni fa l'esame B1 per la cittadinanza: chiedilo alla sede."),
        ("Quanto costa l'esame B1?", G.frase_costi(list(G.ENTE))),
    ]
    jsonld, faq_html = G.faq_html_e_jsonld(faq)
    corpo = f"""<section class="hero">
<style>{CSS}</style>
{G.briciole(("EsameB1", "../"), ("Sedi d'esame", None))}
<span class="occhiello">{ic("scudo")}Elenchi ufficiali di CILS, CELI, PLIDA e CERT.IT · letti il {controllo}</span>
<h1>Sedi d'esame B1 per la cittadinanza in Italia, provincia per provincia</h1>
<p class="lead">Negli elenchi ufficiali dei 4 enti le sedi dove fare l'esame di italiano B1 sono <strong>{n}</strong>, in {n_prov} province di {len(reg)} regioni: {elenchi}.
In questa pagina le trovi tutte, divise per regione e provincia. Ogni scheda ha indirizzo, contatti e il link all'elenco ufficiale da cui viene;
per le {len(G.citta_in_indice())} città che hanno una pagina loro qui c'è il nome di ogni sede, e la scheda completa è in quella pagina.</p>
<div class="sd-cerca"><label for="sd-cerca"><strong>Cerca</strong> un comune, una provincia o il nome di una sede</label>
<input type="search" id="sd-cerca" autocomplete="off" placeholder="per esempio: Arezzo"></div>
<p class="small" id="sd-esito" aria-live="polite"></p>
<div class="azioni sd-guida"><a class="btn" href="#indice">{ic("pin")}Vai alla tua provincia</a><a class="btn btn-2" href="#scegliere">{ic("info")}Come scegliere la sede</a></div>
</section>
{G.avviso("Questo sito non è una sede d'esame e non raccoglie iscrizioni. <strong>Prima di iscriverti chiedi sempre conferma alla sede</strong>: date, scadenza, costo e documenti.")}
<section class="sd-guida">
<h2 id="scegliere">{ic("info")}Come scegliere la sede</h2>
<ol>
<li><strong>Scegli l'ente, o lasciati guidare dalla sede più vicina.</strong> Per la cittadinanza serve un certificato di italiano almeno di livello B1 di un ente riconosciuto: CILS, CELI, PLIDA e CERT.IT valgono tutti e quattro.
Le differenze tra gli esami sono nella pagina <a href="../esempi/confronto/">CILS, CELI, PLIDA e CERT.IT a confronto</a>.</li>
<li><strong>Guarda la data.</strong> Ogni ente ha il suo calendario, uguale in tutta Italia: una sede CILS e una sede CELI della stessa città fanno l'esame in giorni diversi.
Il <a href="../#date">calendario completo</a> ha tutte le {len(prossime)} sessioni in programma.</li>
<li><strong>Chiedi alla sede se fa quella sessione.</strong> L'elenco ufficiale dice che una sede è dell'ente, non in quali sessioni fa l'esame B1 per la cittadinanza: alcune sedi non fanno tutte le sessioni.</li>
<li><strong>Chiedi la scadenza della sede.</strong> Il termine scritto dall'ente è quello nazionale: ogni sede può chiudere le iscrizioni prima. Le scadenze nazionali sono nella pagina <a href="../iscrizione/">{G.RIGA_ISCRIZIONE.lower()}</a>.</li>
<li><strong>Chiedi il costo.</strong> {G.frase_costi(list(G.ENTE))} <a href="../costo/">Tutti i costi, con le fonti</a>.</li>
<li><strong>Iscriviti presso la sede.</strong> Telefono, email e sito sono nella scheda, come li scrive l'ente. Su questo sito non ci si iscrive.</li>
</ol>
<div class="tab-wrap ris-tab sd-tab"><table class="conf"><thead><tr><th scope="col">Ente</th><th scope="col">Sedi in Italia</th><th scope="col">Costo</th><th scope="col">Elenco ufficiale</th></tr></thead>
<tbody>{righe_enti}</tbody></table></div>
<p class="small">{ic("doc")} Sedi contate negli elenchi ufficiali dei 4 enti, letti il {controllo}. I costi vengono dalle pagine ufficiali indicate nella pagina <a href="../costo/">Costo</a>.</p>
</section>
<section class="sd-guida">
<h2 id="prossime">{ic("cal")}Il prossimo esame di ogni ente</h2>
{G.lista_sessioni(prossima, con_filtri=False)}
<p><a href="../#date">Tutte le date</a> · <a href="../iscrizione/">Scadenze di iscrizione</a> · <a href="../come-funziona/">Come funziona l'esame</a></p>
</section>
<section class="sd-guida">
<h2 id="indice">{ic("lista")}Regioni e province</h2>
<p>Il numero accanto a ogni provincia è quello delle sedi. Per {len(citta_pagina)} città c'è anche una pagina con le prossime date ente per ente:
{", ".join(f'<a href="../citta/{c["slug"]}/">{escape(c["nome"])}</a>' for c in citta_pagina)}.</p>
<ul class="sd-indice">{indice}</ul>
</section>
{blocchi}
<section>
{G.riga_sei_una_sede("../")}
<p class="small">{ic("doc")} Come raccogliamo gli elenchi e ogni quanto li rileggiamo: <a href="../come-lavoriamo/">come lavoriamo</a>. Hai visto un errore? <a href="../come-lavoriamo/#segnala">Segnalalo</a>.</p>
</section>
<section>
<h2 id="domande">{ic("info")}Domande frequenti</h2>
{faq_html}
</section>
<div class="due">
<section>
<h2 id="guide">{ic("info")}Prima e dopo l'esame: le guide</h2>
{G.link_guide("../")}
</section>
<aside>{G.modulo()}</aside>
</div>
<script>{JS}</script>"""
    G.pagina(f"{PERCORSO}index.html", G.titolo_pagina(f"Sedi esame B1 cittadinanza: {n} sedi, provincia per provincia",
                                                     "Sedi esame B1 cittadinanza, provincia per provincia"),
             G.descrizione_pagina(f"Tutte le {n} sedi d'esame B1 per la cittadinanza in Italia, per regione e provincia: indirizzo, telefono, email e sito "
                                  "dagli elenchi ufficiali CILS, CELI, PLIDA e CERT.IT.",
                                  f"Le {n} sedi d'esame B1 per la cittadinanza in Italia, per regione e provincia, dagli elenchi ufficiali CILS, CELI, PLIDA e CERT.IT."),
             corpo, {"@context": "https://schema.org"} | jsonld)


def genera(G, prossime):
    pagina(G, prossime)
    return [PERCORSO]


def controlli(G):
    """Sulla pagina scritta: una scheda per ogni sede di dati/sedi.json, né una di più né una di meno; un'ancora per ogni provincia
    (e una sola); ogni indirizzo /citta/<slug>/ tolto ha la sua provincia qui; il numero scritto è quello dei dati; nessun riquadro
    del libro e nessun link sponsorizzato; domande del JSON-LD visibili."""
    h = (G.SITO / PERCORSO / "index.html").read_text(encoding="utf-8")
    main = h[h.find("<main"):h.find("</main>")]
    e = []
    schede = re.findall(r'<li class="s-[A-Z]+">', main)
    if len(schede) != len(G.sedi):
        e.append(f"{len(schede)} schede e righe per {len(G.sedi)} sedi dei dati")
    for s in G.sedi:  # ogni sede: scheda completa qui, oppure riga breve qui e scheda completa nella pagina città indicata
        c = pagina_della_sede(G, s)
        if c and escape(s["nome"]) not in (G.SITO / "citta" / c["slug"] / "index.html").read_text(encoding="utf-8"):
            e.append(f"la sede {s['nome']} ha solo la riga breve, ma la pagina {c['slug']} non ha la sua scheda")
    ids = re.findall(r'\bid="([^"]+)"', h)
    doppi = sorted({i for i in ids if ids.count(i) > 1})
    if doppi:
        e.append(f"ancore doppie: {doppi}")
    for p in {s["provincia"] for s in G.sedi if s.get("provincia")}:
        if ids.count(G.ancora_sedi(p)) != 1:
            e.append(f"manca l'ancora della provincia {p}")
    for c in G.citta:
        if not G.citta_indicizzata(c) and G.ancora_sedi(c["provincia"]) not in ids:
            e.append(f"la città tolta {c['slug']} non ha la sua provincia in /sedi/")
    testo = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", main)))
    if f"sono {len(G.sedi)} ," not in testo.replace("  ", " ") and f"sono {len(G.sedi)}," not in testo:
        e.append("il numero delle sedi scritto in pagina non è quello dei dati")
    if 'data-libro-proprio="si"' in main or "sponsored" in main:
        e.append("riquadro del libro o link sponsorizzato nella pagina delle sedi")
    for sl, n in G.NOTE_CITTA.items():
        c = next(x for x in G.citta if x["slug"] == sl)
        if not G.citta_indicizzata(c) and any(escape(x) not in main for x in n["frasi"]):
            e.append(f"la nota locale di {sl} (dati/note_citta.json) non è in pagina")
    if e:
        raise SystemExit("ERRORI NELLA PAGINA /sedi/ (genera_sedi.py):\n" + "\n".join(e))
