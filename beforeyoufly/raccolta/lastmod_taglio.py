#!/usr/bin/env python3
"""Before You Fly — lastmod dopo il taglio del 5/12/2026 (strumento usato una volta, tenuto per poter rifare il conto).

Il taglio ha tolto dalle pagine rimaste i link (e le righe di elenco) verso le pagine uscite. Su quelle pagine non è stato scritto
niente di nuovo: la data della sitemap deve restare quella dell'ultimo vero cambio di contenuto. genera.py però confronta l'impronta
del testo, che cambia anche quando sparisce un link.

Regola, una sola: se il testo di oggi di una pagina si ottiene da quello di prima SOLO togliendo parole (nessuna parola nuova, nessuna
parola spostata), la pagina tiene la data di prima e nel registro entra la nuova impronta. In ogni altro caso (testo riscritto, pagina
nuova) vale la data che genera.py ha già messo. Il confronto si fa sul testo dell'impronta (genera.testo_impronta: testo principale
senza blocchi di link, riquadri di affiliazione e date).

Uso (dalla radice del repository), DOPO una generazione fatta con il registro di prima:
    python3 -I beforeyoufly/raccolta/lastmod_taglio.py --sito-prima=DIR --registro-prima=FILE [--prova]
DIR = copia di beforeyoufly/sito/ com'era prima del taglio; FILE = dati/lastmod.json di prima (git show HEAD:beforeyoufly/dati/lastmod.json).
Poi si rigenera: le sitemap prendono le date dal registro.
"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import genera as G  # noqa: E402


def solo_tolte(prima, dopo):
    """True se la lista di parole «dopo» è «prima» con alcune parole tolte (stesso ordine, nessuna parola nuova)."""
    it = iter(prima)
    return all(any(x == y for y in it) for x in dopo)


def main():
    arg = dict(a.lstrip("-").split("=", 1) for a in sys.argv[1:] if "=" in a)
    prova = "--prova" in sys.argv
    sito_prima, reg_prima = Path(arg["sito-prima"]), json.loads(Path(arg["registro-prima"]).read_text(encoding="utf-8"))["pagine"]
    f_reg = G.REGISTRO_LASTMOD
    R = json.loads(f_reg.read_text(encoding="utf-8"))
    reg = R["pagine"]
    tenute, cambiate, nuove = [], [], []
    for u, voce in sorted(reg.items()):
        f = G.SITO / (u if u.endswith(".html") else u + "index.html")
        if not f.is_file():
            continue
        vp = reg_prima.get(u)
        fp = sito_prima / (u if u.endswith(".html") else u + "index.html")
        if not vp or not fp.is_file():
            nuove.append(u)
            continue
        if voce[0] == vp[0]:
            continue  # data già uguale a prima
        dopo = G.testo_impronta(f.read_text(encoding="utf-8"))
        if G.impronta_contenuto(f.read_text(encoding="utf-8")) != voce[1]:
            raise SystemExit(f"{u}: il registro non ha l'impronta della pagina sul sito: prima va rigenerato il sito")
        if solo_tolte(G.testo_impronta(fp.read_text(encoding="utf-8")).split(), dopo.split()):
            reg[u] = [vp[0], voce[1]] + list(voce[2:])
            tenute.append(u)
        else:
            cambiate.append(u)
    print(f"lastmod dopo il taglio: {len(tenute)} pagine tengono la data di prima (solo parole tolte), {len(cambiate)} hanno testo nuovo "
          f"e prendono la data della generazione, {len(nuove)} non c'erano prima")
    print("testo nuovo:", ", ".join(cambiate))
    if not prova:
        R["pagine"] = dict(sorted(reg.items()))
        f_reg.write_text(json.dumps(R, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
