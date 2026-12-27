# EsameB1 (esameb1.eu): recovery plan after the November 2026 core-update demotion

Written 27/12/2026. Read-only audit: no file in the repository was changed, nothing was committed or published.
I measured the pages in `esameb1/sito/` as generated today (107 URLs in the sitemap, last regeneration 26/12). The numbers describe the **current** site. That site is already very different from the one Google judged during 10–24/11.

---

## 0. Bottom line (blunt)

1. **Most of the obvious "scaled content + affiliate" profile has already been removed since the drop.** On 13–15/11 the site had about 232 URLs: 94 city pages with about 71 % template text, 106 Prefettura pages, 12 CPIA pages, /uk/ and /ro/, italki and Amazon-search affiliate boxes on 93 pages, and the direct book box on 108 pages. Today it has 107 URLs, 27 city pages with a median template share of 35 %, no affiliate links, and book links on 33 pages. Google has not re-scored the site since then, and core-update demotions normally lift only at a later core update. So a recovery cannot come from more cutting. It has to come from **what the remaining pages offer that nobody else does, who stands behind them, and stability.**
2. **The pages that used to bring traffic (cities, home, /ente/cils/, /en/b1-exam-dates/) are still mostly aggregations of public official data.** That data is national dates, official centre lists and Prefettura pages, and much of it appears 2–3 times on our own site (city page + /ente/ + /sedi/ + /cittadinanza/). Few of these facts were gathered first-hand. Against the people-first question "does it provide original information… substantial value compared with other pages in search results", the honest answer for most city pages is **"convenient, but not original"**.
3. **Nobody is named as responsible.** The site is "un progetto indipendente" run by "chi gestisce questo sito". At the same time it publishes 7 immigration-law guides (permits, family reunification, housing certificate, decreto flussi) that were added after search-volume research. Google's own questions call this out directly ("lots of content on many different topics in hopes that some of it might perform well", "entered a niche without real expertise mainly for search traffic").
4. **The site has been in constant structural churn since 8/11.** It has seen a domain move (still "in corso" in Search Console after 7 weeks), 232 → 130 → 107 pages, 103 + 21 redirects, and mass rewrites on 13/11, 14/12, 18/12, 21/12 and 26/12. The next changes must be **one consolidated release, then a freeze**.
5. Book promotion today is moderate (80 Amazon links on 33 pages, 2 links per box). The real problems are **placement and relevance**, not volume: a B1 citizenship book is pushed on A1/A2/B2/C1/C2 sample pages and on "after the exam" pages, it sits at the very top of /ente/cils/, and a "fake-door" pre-order box for a CILS book that does not exist yet is on 3 of the top-traffic pages.

---

## 1. Method and how to read the numbers

- **Pages:** the 107 `<loc>` of the 6 sub-sitemaps (`sitemap-altre`, `-citta`, `-en`, `-esempi`, `-risultati`, `-dopo-esame`). All of them are indexable: no `noindex` meta. `/audio-libro/` is noindex and not in the sitemap.
- **Words in `<main>`:** visible text of `<main>` without `nav`, `script`, `style`, `svg`, `select` and `form`.
- **Own words:** words of `<main>` not covered by any 5-word sequence that appears on ≥ 3 sitemap pages. This is the same definition as the site's own audit (`genera.py: parole_proprie_sito`).
- **Max similarity (Dice):** 2·|A∩B|/(|A|+|B|) on the **multiset of words** of `<main>`, against every other sitemap page (no length filter), as requested. Calibration matters: two unrelated Italian pages of this site already score a median of **0.37** (p90 0.56), because function words dominate. So 0.60–0.76 means "same family of page", not "copy". For templating I also give the **max 5-gram Jaccard** (shared 5-word sequences), which is close to 0 for unrelated text.
- **Template share (cities):** the share of a city page's words that sit inside 5-grams found on ≥ 14 of the 27 city pages.
- **Book boxes:** `libro-top`, `libro-mini`, `libro-dopo` and `card libro`. The CILS fake-door box (`#libro-cils`, no Amazon link) is marked `*`. **Amazon links** are every `href` to amazon.it (cover + button = 2 per box). **Forms** are `<form>` elements (Avvisami, error report, CILS fake-door). **Ad slots:** there are no manual `<ins class="adsbygoogle">` slots anywhere. The only ad code is the AdSense auto-ads script in `<head>` on 102 of 107 pages. AdSense is not approved, so no ads are served, and ads are not a factor today.
- **Visits:** GoatCounter 17/10–24/11, all sources (`dati/piu_usate.json`). This is the last per-page list in the repo; it mixes Google and ChatGPT.
- Scripts and raw output: `/tmp/claude-0/s/024923439736/scratchpad/an/` (`inv.py`, `inv.json`, `rep.py`, `base.py`, `table.md`, `citytab.md`).

### Site totals today

| Measure | Value |
|---|---|
| Sitemap pages | 107 (27 city, 4 ente, 23 esempi, 5 risultati, 6 dopo-esame, 17 EN, 25 other) |
| Words in `<main>` | 224,320; own words 130,126 (58 %) |
| Pages whose most-similar page is above 0.70 Dice | 24 (esempi 14, cities 8, dopo-esame/ + risultati/ 2) |
| Amazon links | 80 on 33 pages (home, 4 ente, 23 esempi, 5 dopo-esame); 0 on city pages |
| Forms | 101 on 96 pages (Avvisami almost everywhere) |
| AdSense auto-ads script | 102 pages; 0 manual slots |
| FAQ (FAQPage JSON-LD questions) | 417 questions in total; 106 on esempi, 75 on cities |
| `Person` / author markup | **0 pages** |

### State at the drop vs today

| | 13–15/11/2026 (judged by the core update) | 27/12/2026 |
|---|---|---|
| URLs | ~232 | 107 |
| City pages | 94 (13 in noindex), template text ~71 % (NOTE.md, 12/11) | 27, template share median 35 % (17–44 %) |
| Prefettura / CPIA pages | 106 + 12 single pages | merged into /cittadinanza/ and /cpia/ (14/12) |
| Affiliate links | italki + Amazon search box on 93 pages | none (18/12) |
| Own book | box with direct Amazon link on 108 pages (from 15/11), top-right on home, inside «Preparati» on city/ente/esempi | 33 pages, 0 on cities |
| Other languages | /en/, /uk/, /ro/ | /en/ only (17 pages) |

**Consequence:** the inventory below is the base for the *next* evaluation. Its weak points are different from the ones that caused the drop.

---

## 2. Inventory: every indexable page

Ordered by group, then by past visits. A `*` in the book column means the CILS fake-door box ("Avvisami quando esce", collects emails for an unpublished CILS book).

| Page | Visits 17/10–24/11 (all sources) | Words in main | Own words | Own % | Max Dice (bag of words) – with | Max 5-gram Jaccard | Book boxes | Amazon links | Forms | AdSense script | FAQ (JSON-LD) | What is unique on the page |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| / | 304 | 2927 | 987 | 34 | 0.59 – iscrizione/ | 0.16 | 1 | 2 | 1 | yes | 10 | Calendar of all 19 B1 sessions of the 4 bodies + national deadlines + expected result dates (aggregation, our own 'conto nostro'); 10 FAQ |
| citta/milano/ | 155 | 3174 | 1644 | 52 | 0.59 – citta/torino/ | 0.14 | 0 | 0 | 1 | yes | 2 | 39 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida; CPIA |
| citta/torino/ | 52 | 1954 | 916 | 47 | 0.70 – citta/bari/ | 0.20 | 0 | 0 | 1 | yes | 3 | 18 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida; CPIA |
| citta/bologna/ | 48 | 1051 | 312 | 30 | 0.68 – citta/verona/ | 0.23 | 0 | 0 | 1 | yes | 3 | 12 sedi (copy of official lists, also on /ente/); Prefettura quotes; NO local text block |
| citta/parma/ | 47 | 1511 | 620 | 41 | 0.67 – citta/bari/ | 0.20 | 0 | 0 | 1 | yes | 3 | 4 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida; CPIA |
| citta/verona/ | 46 | 1252 | 479 | 38 | 0.70 – citta/como/ | 0.23 | 0 | 0 | 1 | yes | 3 | 9 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale; CPIA |
| citta/roma/ | 41 | 1960 | 1059 | 54 | 0.55 – citta/brescia/ | 0.17 | 0 | 0 | 1 | yes | 2 | 57 sedi (copy of official lists, also on /ente/); Prefettura quotes; NO local text block |
| citta/bari/ | 39 | 1783 | 807 | 45 | 0.70 – citta/torino/ | 0.20 | 0 | 0 | 1 | yes | 3 | 13 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida |
| citta/brescia/ | 39 | 1451 | 537 | 37 | 0.71 – citta/monza/ | 0.22 | 0 | 0 | 1 | yes | 2 | 8 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale; CPIA |
| citta/genova/ | 30 | 1727 | 838 | 49 | 0.66 – citta/napoli/ | 0.17 | 0 | 0 | 1 | yes | 2 | 11 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida |
| citta/como/ | 28 | 1156 | 462 | 40 | 0.72 – citta/lecco/ | 0.22 | 0 | 0 | 1 | yes | 3 | 4 sedi (copy of official lists, also on /ente/); no Prefettura block; local text: locale |
| citta/napoli/ | 27 | 1910 | 974 | 51 | 0.66 – citta/genova/ | 0.17 | 0 | 0 | 1 | yes | 2 | 23 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: guida |
| citta/udine/ | 24 | 1165 | 509 | 44 | 0.69 – citta/prato/ | 0.22 | 0 | 0 | 1 | yes | 3 | 6 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/modena/ | 19 | 1174 | 608 | 52 | 0.68 – citta/alessandria/ | 0.19 | 0 | 0 | 1 | yes | 3 | 9 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale; CPIA |
| citta/monza/ | 17 | 1402 | 514 | 37 | 0.71 – citta/brescia/ | 0.22 | 0 | 0 | 1 | yes | 3 | 8 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/catania/ | 16 | 1320 | 706 | 53 | 0.65 – citta/venezia/ | 0.15 | 0 | 0 | 1 | yes | 3 | 11 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/prato/ | 16 | 1084 | 478 | 44 | 0.69 – citta/udine/ | 0.22 | 0 | 0 | 1 | yes | 3 | 4 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/macerata/ | 15 | 1256 | 587 | 47 | 0.68 – citta/udine/ | 0.21 | 0 | 0 | 1 | yes | 3 | 11 sedi (copy of official lists, also on /ente/); no Prefettura block; local text: locale |
| citta/reggio-emilia/ | 15 | 1172 | 452 | 39 | 0.67 – citta/bergamo/ | 0.22 | 0 | 0 | 1 | yes | 3 | 5 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/bergamo/ | 14 | 1421 | 563 | 40 | 0.71 – citta/brescia/ | 0.22 | 0 | 0 | 1 | yes | 3 | 6 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/busto-arsizio/ | 14 | 1060 | 458 | 43 | 0.69 – citta/crema/ | 0.20 | 0 | 0 | 1 | yes | 3 | 3 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale+note |
| citta/perugia/ | 14 | 1332 | 581 | 44 | 0.68 – citta/bergamo/ | 0.20 | 0 | 0 | 1 | yes | 3 | 10 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/venezia/ | 13 | 1260 | 580 | 46 | 0.68 – citta/verona/ | 0.21 | 0 | 0 | 1 | yes | 3 | 8 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/alessandria/ | 11 | 1203 | 607 | 50 | 0.68 – citta/lecco/ | 0.20 | 0 | 0 | 1 | yes | 3 | 4 sedi (copy of official lists, also on /ente/); no Prefettura block; local text: locale+note |
| citta/crema/ | 10 | 911 | 453 | 50 | 0.69 – citta/busto-arsizio/ | 0.19 | 0 | 0 | 1 | yes | 3 | ? sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale+note |
| citta/lecco/ | 10 | 1110 | 444 | 40 | 0.72 – citta/como/ | 0.22 | 0 | 0 | 1 | yes | 3 | 4 sedi (copy of official lists, also on /ente/); Prefettura quotes; local text: locale |
| citta/vicenza/ | 10 | 1250 | 523 | 42 | 0.65 – citta/reggio-emilia/ | 0.19 | 0 | 0 | 1 | yes | 2 | 14 sedi (copy of official lists, also on /ente/); no Prefettura block; local text: locale; CPIA |
| citta/firenze/ | 6 | 1449 | 770 | 53 | 0.60 – citta/udine/ | 0.19 | 0 | 0 | 1 | yes | 3 | 28 sedi (copy of official lists, also on /ente/); Prefettura quotes; NO local text block |
| ente/cils/ | 84 | 10214 | 5853 | 57 | 0.61 – sedi/ | 0.20 | 3* | 2 | 2 | yes | 7 | 377 sedi (copy of official list, bulk of words) + 6 sessions + B1 C vs standard table + result-date estimates; CILS fake-door book box |
| ente/plida/ | 36 | 3203 | 1700 | 53 | 0.46 – ente/certit/ | 0.07 | 1 | 2 | 1 | yes | 7 | 81 sedi (copy) + PLIDA facts |
| ente/celi/ | 23 | 4810 | 2129 | 44 | 0.46 – ente/plida/ | 0.09 | 1 | 2 | 1 | yes | 7 | 155 sedi (copy of official list) + CELI facts |
| ente/certit/ | 9 | 2117 | 789 | 37 | 0.55 – esempi/certit/ | 0.13 | 1 | 2 | 1 | yes | 7 | 32 sedi (copy) + CERT.IT facts |
| en/b1-exam-dates/ | 39 | 2348 | 1583 | 67 | 0.58 – en/ | 0.23 | 0 | 0 | 1 | yes | 0 | 19-session table in English (only EN aggregation of all 4 bodies) |
| risultati/ | 26 | 1753 | 457 | 26 | 0.76 – dopo-esame/ | 0.17 | 0 | 0 | 1 | yes | 6 | Where/when results per body; overlaps dopo-esame/ |
| risultati/cils/ | 19 | 1928 | 853 | 44 | 0.60 – risultati/ | 0.07 | 2* | 0 | 2 | yes | 9 | 3 Dec 2026 session section + where/when; CILS fake-door box |
| risultati/plida/ | 4 | 945 | 469 | 50 | 0.61 – dopo-esame/plida/ | 0.07 | 0 | 0 | 1 | yes | 7 | PLIDA result dates from calendar |
| risultati/cert-it/ | 2 | 1225 | 708 | 58 | 0.65 – dopo-esame/cert-it/ | 0.05 | 0 | 0 | 1 | yes | 4 | What Roma Tre does/doesn't publish |
| risultati/celi/ | 1 | 1124 | 588 | 52 | 0.60 – dopo-esame/celi/ | 0.05 | 0 | 0 | 1 | yes | 4 | Where to see CELI results, reading the result |
| dopo-esame/ | 1 | 1803 | 697 | 39 | 0.76 – risultati/ | 0.17 | 0 | 0 | 1 | yes | 5 | Certificate/retake overview; overlaps risultati/ (dice 0.76) |
| dopo-esame/celi/ | 0 | 1090 | 545 | 50 | 0.60 – risultati/celi/ | 0.10 | 1 | 2 | 1 | yes | 2 | Overlaps risultati/celi/ |
| dopo-esame/cert-it/ | 0 | 1176 | 579 | 49 | 0.65 – risultati/cert-it/ | 0.07 | 1 | 2 | 1 | yes | 1 | Overlaps risultati/cert-it/ |
| dopo-esame/cils/ | 0 | 1218 | 608 | 50 | 0.60 – risultati/cils/ | 0.10 | 1 | 2 | 1 | yes | 5 | Overlaps risultati/cils/ |
| dopo-esame/non-superato/ | 0 | 2329 | 979 | 42 | 0.64 – risultati/ | 0.14 | 1 | 2 | 1 | yes | 5 | Retake rules per body side by side (useful, distinct) |
| dopo-esame/plida/ | 0 | 1405 | 729 | 52 | 0.61 – risultati/plida/ | 0.06 | 1 | 2 | 1 | yes | 2 | Overlaps risultati/plida/; PLIDA partial-retake detail |
| esempi/cils/ | 143 | 2444 | 876 | 36 | 0.67 – esempi/cils-b1-standard/ | 0.11 | 4* | 4 | 2 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/ | 91 | 2269 | 1126 | 50 | 0.67 – esempi/simulazione/ | 0.08 | 2 | 4 | 1 | yes | 5 | Index of official sample files (sizes, pages, dates) + how to practise; 2 book boxes |
| esempi/plida/ | 53 | 1497 | 407 | 27 | 0.62 – esempi/certit/ | 0.14 | 2 | 4 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/celi/ | 39 | 1879 | 596 | 32 | 0.62 – esempi/cils/ | 0.14 | 2 | 4 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/b2/ | 18 | 1388 | 474 | 34 | 0.71 – esempi/a2/ | 0.24 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/confronto/ | 13 | 1781 | 809 | 45 | 0.64 – esempi/simulazione/ | 0.10 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/certit/ | 10 | 1595 | 446 | 28 | 0.62 – esempi/plida/ | 0.13 | 2 | 4 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/a2/ | 8 | 1687 | 565 | 33 | 0.71 – esempi/b2/ | 0.24 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/prova-scritta/ | 3 | 1914 | 1426 | 75 | 0.61 – esempi/confronto/ | 0.07 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/simulazione/ | 2 | 1686 | 1029 | 61 | 0.67 – esempi/ | 0.08 | 2 | 4 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/a1/ | 0 | 2536 | 918 | 36 | 0.74 – esempi/c1/ | 0.27 | 1 | 2 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/ascolto/ | 0 | 2931 | 1728 | 59 | 0.71 – esempi/prova-orale/ | 0.18 | 1 | 2 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/c1/ | 0 | 2396 | 879 | 37 | 0.75 – esempi/c2/ | 0.34 | 1 | 2 | 1 | no | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/c2/ | 0 | 1647 | 398 | 24 | 0.75 – esempi/c1/ | 0.34 | 1 | 2 | 1 | no | 3 | Curated index of official sample files for this level/body + how-to |
| esempi/celi-1/ | 0 | 1766 | 892 | 51 | 0.72 – esempi/celi-3/ | 0.26 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/celi-2/ | 0 | 3296 | 1972 | 60 | 0.62 – esempi/ascolto/ | 0.14 | 1 | 2 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/celi-3/ | 0 | 1357 | 609 | 45 | 0.72 – esempi/celi-1/ | 0.26 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/cils-a2/ | 0 | 1890 | 860 | 46 | 0.72 – esempi/cils-b2/ | 0.18 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/cils-b1-standard/ | 0 | 1783 | 847 | 48 | 0.73 – esempi/cils-b2/ | 0.12 | 2 | 4 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| esempi/cils-b2/ | 0 | 1585 | 755 | 48 | 0.73 – esempi/cils-b1-standard/ | 0.18 | 1 | 2 | 1 | yes | 5 | Curated index of official sample files for this level/body + how-to |
| esempi/plida-a2/ | 0 | 1796 | 1109 | 62 | 0.74 – esempi/plida-b2/ | 0.17 | 1 | 2 | 1 | yes | 6 | Curated index of official sample files for this level/body + how-to |
| esempi/plida-b2/ | 0 | 1844 | 1144 | 62 | 0.74 – esempi/plida-a2/ | 0.17 | 1 | 2 | 1 | yes | 6 | Curated index of official sample files for this level/body + how-to |
| esempi/prova-orale/ | 0 | 2542 | 1344 | 53 | 0.71 – esempi/ascolto/ | 0.18 | 1 | 2 | 1 | yes | 4 | Curated index of official sample files for this level/body + how-to |
| costo/ | 62 | 1063 | 411 | 39 | 0.58 – iscrizione/ | 0.09 | 0 | 0 | 1 | yes | 5 | Official fees (CILS 100 €, CERT.IT 80 € Roma Tre) + real centre example (UniMi 90 €) |
| come-funziona/ | 50 | 1384 | 507 | 37 | 0.63 – esenzioni-e-domande/ | 0.08 | 0 | 0 | 1 | yes | 5 | Exam structure per body from official syllabi; generic |
| esenzioni-e-domande/ | 11 | 1625 | 780 | 48 | 0.63 – come-funziona/ | 0.08 | 0 | 0 | 1 | yes | 6 | Exemptions (art. 9.1) + test timings; overlaps come-funziona |
| cittadinanza/ | 8 | 14778 | 11525 | 78 | 0.36 – cpia/ | 0.04 | 0 | 0 | 1 | yes | 6 | 106 Prefettura contacts + verbatim local rules of 30 Prefetture, dated (rare, curated) |
| reddito-minimo-cittadinanza/ | 8 | 1582 | 1228 | 78 | 0.58 – reddito-ricongiungimento-familiare/ | 0.04 | 0 | 0 | 2 | yes | 7 | INPS-based thresholds + calculator (computed, also on many sites) |
| esonero-test-italiano/ | 7 | 2463 | 1416 | 57 | 0.55 – test-italiano-a2/ | 0.05 | 0 | 0 | 1 | yes | 7 | Exemptions B1 + A2 side by side |
| cittadinanza-per-matrimonio/ | 1 | 1243 | 783 | 63 | 0.51 – pratica-cittadinanza/ | 0.06 | 0 | 0 | 1 | yes | 5 | Law/Ministry summary; generic |
| cpia/ | 1 | 10071 | 8662 | 86 | 0.36 – cittadinanza/ | 0.05 | 0 | 0 | 1 | yes | 4 | 12 CPIA with quotes from their sites + MIUR open-data addresses (rare) |
| idoneita-alloggiativa/ | 1 | 5022 | 4236 | 84 | 0.58 – ricongiungimento-familiare/ | 0.06 | 0 | 0 | 0 | yes | 14 | Costs/times in 5 Comuni (some unique); off-core YMYL |
| carta-di-soggiorno/ | 0 | 1710 | 1097 | 64 | 0.56 – permesso-soggiorno-motivi-familiari/ | 0.05 | 0 | 0 | 0 | yes | 4 | Summary of Questura/Ministry rules + costs; nothing first-hand; off-core YMYL |
| chi-siamo/ | 0 | 544 | 448 | 82 | 0.57 – come-lavoriamo/ | 0.13 | 0 | 0 | 0 | yes | 0 | Anonymous ('chi gestisce questo sito'); stale claim of Ukrainian/Romanian guides (removed 18/12) |
| come-lavoriamo/ | 0 | 743 | 678 | 91 | 0.57 – chi-siamo/ | 0.13 | 0 | 0 | 1 | yes | 0 | Editorial/sourcing policy (good trust page) |
| contatti/ | 0 | 335 | 313 | 93 | 0.52 – chi-siamo/ | 0.03 | 0 | 0 | 1 | no | 0 | Form; no legal identity |
| decreto-flussi-click-day/ | 0 | 3306 | 3230 | 98 | 0.43 – ricongiungimento-familiare/ | 0.00 | 0 | 0 | 0 | yes | 10 | 2027 click-day dates/quotas (work visas): unrelated to B1 |
| iscrizione/ | 0 | 1642 | 960 | 58 | 0.59 – risultati/ | 0.09 | 0 | 0 | 1 | yes | 6 | Deadlines of 4 bodies compared + how to register per body |
| permesso-soggiorno-motivi-familiari/ | 0 | 2782 | 2199 | 79 | 0.62 – ricongiungimento-familiare/ | 0.06 | 0 | 0 | 0 | yes | 7 | Law summary; off-core YMYL |
| pratica-cittadinanza/ | 0 | 1530 | 938 | 61 | 0.51 – cittadinanza-per-matrimonio/ | 0.06 | 0 | 0 | 0 | yes | 5 | K10 status, decree, oath; next step after B1 |
| privacy.html | 0 | 651 | 646 | 99 | 0.41 – come-lavoriamo/ | 0.00 | 0 | 0 | 0 | no | 0 | service page |
| prova-b1-online/ | 0 | 2800 | 2404 | 86 | 0.52 – esempi/cils/ | 0.04 | 0 | 0 | 0 | yes | 5 | ORIGINAL: 24 self-written questions with auto-correction |
| reddito-ricongiungimento-familiare/ | 0 | 1733 | 1205 | 70 | 0.58 – reddito-minimo-cittadinanza/ | 0.04 | 0 | 0 | 1 | yes | 7 | INPS assegno sociale table 2026; off-core but Jan peak |
| ricongiungimento-familiare-documenti/ | 0 | 2945 | 2171 | 74 | 0.63 – ricongiungimento-familiare/ | 0.08 | 0 | 0 | 0 | yes | 7 | Firenze Prefettura document list; off-core YMYL |
| ricongiungimento-familiare/ | 0 | 3700 | 2517 | 68 | 0.63 – ricongiungimento-familiare-documenti/ | 0.08 | 0 | 0 | 0 | yes | 9 | Art. 29 summary; off-core YMYL |
| sedi/ | 0 | 16209 | 10898 | 67 | 0.61 – ente/cils/ | 0.20 | 0 | 0 | 1 | yes | 4 | Searchable 645 sedi by province (aggregation of 4 official lists: useful tool) |
| test-italiano-a2/ | 0 | 2223 | 1651 | 74 | 0.55 – esonero-test-italiano/ | 0.03 | 0 | 0 | 1 | yes | 4 | A2 Prefettura test procedure + CPIA quotes |
| en/ | 28 | 1267 | 815 | 64 | 0.58 – en/italian-b1-exam-for-citizenship/ | 0.23 | 0 | 0 | 1 | yes | 5 | EN hub; translation of IT data |
| en/italian-b1-exam-for-citizenship/ | 8 | 982 | 511 | 52 | 0.60 – en/b1-practice-test/ | 0.12 | 0 | 0 | 1 | yes | 4 | EN explainer |
| en/b1-practice-test/ | 4 | 1176 | 831 | 71 | 0.60 – en/italian-b1-exam-for-citizenship/ | 0.11 | 0 | 0 | 1 | yes | 3 | Timer + links to official papers |
| en/sample-papers/ | 4 | 745 | 439 | 59 | 0.55 – en/b1-exam-results/ | 0.14 | 0 | 0 | 1 | yes | 0 | EN index of official sample files |
| en/apply-italian-citizenship-by-residence/ | 3 | 903 | 619 | 69 | 0.54 – en/italian-b1-exam-for-citizenship/ | 0.11 | 0 | 0 | 1 | yes | 4 | EN translation of /cittadinanza/ steps |
| en/b1-exam-results/ | 3 | 720 | 375 | 52 | 0.61 – en/plida/ | 0.21 | 0 | 0 | 1 | yes | 0 | EN summary of /risultati/ |
| en/cils/ | 3 | 1253 | 743 | 59 | 0.69 – en/celi/ | 0.14 | 0 | 0 | 1 | yes | 0 | EN translation of ente/cils |
| en/language-test-exemptions/ | 3 | 1527 | 898 | 59 | 0.55 – en/carta-di-soggiorno-requirements/ | 0.14 | 0 | 0 | 1 | yes | 0 | EN exemptions summary |
| en/carta-di-soggiorno-requirements/ | 2 | 804 | 372 | 46 | 0.68 – en/family-reunification-income/ | 0.17 | 0 | 0 | 1 | yes | 0 | EN translation; off-core |
| en/celi/ | 2 | 1233 | 701 | 57 | 0.69 – en/cils/ | 0.14 | 0 | 0 | 1 | yes | 0 | EN translation of ente/celi |
| en/family-reunification-income/ | 2 | 836 | 454 | 54 | 0.68 – en/carta-di-soggiorno-requirements/ | 0.17 | 0 | 0 | 1 | yes | 0 | INPS table in EN; off-core |
| en/plida/ | 2 | 1101 | 611 | 55 | 0.68 – en/cils/ | 0.21 | 0 | 0 | 1 | yes | 0 | EN translation of ente/plida |
| en/b1-exam-cost/ | 1 | 966 | 621 | 64 | 0.59 – en/italian-b1-exam-for-citizenship/ | 0.13 | 0 | 0 | 1 | yes | 0 | EN version of /costo/ with worked example |
| en/income-requirement-italian-citizenship/ | 1 | 1381 | 981 | 71 | 0.60 – en/carta-di-soggiorno-requirements/ | 0.17 | 0 | 0 | 2 | yes | 5 | Calculator + thresholds (EN) |
| en/cert-it/ | 0 | 1184 | 773 | 65 | 0.65 – en/cils/ | 0.14 | 0 | 0 | 1 | yes | 0 | EN translation of ente/certit |
| en/privacy/ | 0 | 536 | 536 | 100 | 0.32 – en/b1-exam-results/ | 0.00 | 0 | 0 | 0 | no | 0 | service page |

### 2b. City pages: template share

| City | Visits 17/10–24/11 | Words | Own words | Template share (5-grams on ≥14 of 27 city pages) | Max Dice – with |
|---|---:|---:|---:|---:|---|
| citta/milano/ | 155 | 3174 | 1644 | 17 % | 0.59 – citta/torino/ |
| citta/torino/ | 52 | 1954 | 916 | 25 % | 0.70 – citta/bari/ |
| citta/bologna/ | 48 | 1051 | 312 | 42 % | 0.68 – citta/verona/ |
| citta/parma/ | 47 | 1511 | 620 | 30 % | 0.67 – citta/bari/ |
| citta/verona/ | 46 | 1252 | 479 | 40 % | 0.70 – citta/como/ |
| citta/roma/ | 41 | 1960 | 1059 | 22 % | 0.55 – citta/brescia/ |
| citta/bari/ | 39 | 1783 | 807 | 27 % | 0.70 – citta/torino/ |
| citta/brescia/ | 39 | 1451 | 537 | 33 % | 0.71 – citta/monza/ |
| citta/genova/ | 30 | 1727 | 838 | 25 % | 0.66 – citta/napoli/ |
| citta/como/ | 28 | 1156 | 462 | 38 % | 0.72 – citta/lecco/ |
| citta/napoli/ | 27 | 1910 | 974 | 23 % | 0.66 – citta/genova/ |
| citta/udine/ | 24 | 1165 | 509 | 42 % | 0.69 – citta/prato/ |
| citta/modena/ | 19 | 1174 | 608 | 35 % | 0.68 – citta/alessandria/ |
| citta/monza/ | 17 | 1402 | 514 | 32 % | 0.71 – citta/brescia/ |
| citta/catania/ | 16 | 1320 | 706 | 31 % | 0.65 – citta/venezia/ |
| citta/prato/ | 16 | 1084 | 478 | 44 % | 0.69 – citta/udine/ |
| citta/reggio-emilia/ | 15 | 1172 | 452 | 38 % | 0.67 – citta/bergamo/ |
| citta/macerata/ | 15 | 1256 | 587 | 39 % | 0.68 – citta/udine/ |
| citta/bergamo/ | 14 | 1421 | 563 | 31 % | 0.71 – citta/brescia/ |
| citta/perugia/ | 14 | 1332 | 581 | 34 % | 0.68 – citta/bergamo/ |
| citta/busto-arsizio/ | 14 | 1060 | 458 | 43 % | 0.69 – citta/crema/ |
| citta/venezia/ | 13 | 1260 | 580 | 39 % | 0.68 – citta/verona/ |
| citta/alessandria/ | 11 | 1203 | 607 | 35 % | 0.68 – citta/lecco/ |
| citta/vicenza/ | 10 | 1250 | 523 | 37 % | 0.65 – citta/reggio-emilia/ |
| citta/lecco/ | 10 | 1110 | 444 | 39 % | 0.72 – citta/como/ |
| citta/crema/ | 10 | 911 | 453 | 38 % | 0.69 – citta/busto-arsizio/ |
| citta/firenze/ | 6 | 1449 | 770 | 31 % | 0.60 – citta/udine/ |

Reading the city table: the more a city page is just the skeleton, the higher its template share. Bologna (42 %, 312 own words) and Verona (40 %) were the 3rd and 5th city by visits, and they are the weakest top pages on the site. Milano (17 %) has the longest hand-written guide plus the "cosa fare adesso" table. Torino, Parma, Bari, Genova and Napoli have shorter hand-written guides (template 23–30 %). Roma (22 %) and Napoli (23 %) are long mainly because they have many sedi.

---

## 3. Each group against Google's people-first questions

Scale: ✔ = yes, ~ = partly, ✘ = no. The questions: (a) original information, research or analysis; (b) substantial value compared with the other pages in results; (c) would someone bookmark it or recommend it; (d) clear who wrote it, with first-hand expertise; (e) no excessive self-promotion and not made mainly for search.

| Group (pages) | a | b | c | d | e | Blunt verdict |
|---|---|---|---|---|---|---|
| **Home** (1) | ~ | ✔ | ✔ | ✘ | ~ | The 19-session calendar of all 4 bodies with deadlines and expected result dates is the best thing on the site: the official bodies publish it on 4 separate sites, partly in PDF. It is weakened by 10 generic FAQs, a "Novità · libro – Compralo su Amazon" box (top right on desktop) and no named author. Worth keeping and sharpening. |
| **Cities** (27) | ~ | ~ | ~ | ✘ | ✔ | Same 9-section skeleton on 27 pages. The national dates (identical on every page), the national CILS price, 2 FAQs (26 pages), the "Preparati alla prova orale" paragraph (47 pages) and "Dopo il B1: la Prefettura di X" frame are all repeated. What is local is (1) the centre list, a copy of the official lists that also appears on /ente/ and /sedi/, and (2) the Prefettura quotes, which also appear on /cittadinanza/. Only 6 cities have a hand-written guide (numbers filled from our own data) and 18 have a short "X in pratica" block that cites 1–2 centre or CPIA websites. Bologna and Roma have neither. A reader in Milano gets real convenience. A reader in Bologna gets the official list plus the national calendar. Not a doorway, but **low information gain**. |
| **Ente** (4) | ~ | ✔ | ✔ | ✘ | ~ | Good factual pages: the B1 C vs standard decision table on /ente/cils/, retake rules and result timing. But 60–75 % of the words are the official centre list again. "Fonte: … controllato il 13 dicembre 2026" is repeated under every date row (28 % of sentences on /ente/cils/ are source or hedge lines). The book box is the first element of `<main>` on /ente/cils/ (position 0.00), and the CILS fake-door box is there too. |
| **EN** (17) | ~ | ~ | ~ | ✘ | ✔ | Proper translations with hreflang, not thin (median 621 own words). Real but small demand (EN 5 % of pre-drop Google visits; /en/b1-exam-dates/ 39 visits in 5 weeks, every other EN page ≤ 8). 4 EN pages mirror off-core immigration topics. |
| **Esempi** (23) | ~ | ✔ | ✔ | ✘ | ✘ for non-B1 | Curated index of official sample files (sizes, pages, dates, how to use them). This is the ChatGPT magnet (90–160 visits/week) and the only place the book actually sells (47 clicks / 1,226 visits, 3.8 %). Two problems. (1) 11 pages for levels that are not B1 citizenship (A1, A2, B2, C1, C2, CILS-A2/B2, PLIDA-A2/B2, CELI 1/3) all carry the **B1 citizenship book**: that is self-promotion out of context. (2) They share 13 disclaimer sentences, and C1/C2 have the highest 5-gram overlap on the site (0.34). |
| **Risultati + Dopo-esame** (11) | ~ | ~ | ~ | ✘ | ~ | Two clusters answer the same query family ("when do results come / certificate / if I fail"). /dopo-esame/ ↔ /risultati/ Dice 0.76 (the highest on the site), and every /dopo-esame/<ente>/ has its /risultati/<ente>/ twin. Only /dopo-esame/non-superato/ is distinct. The book is pushed to people who have *already* taken the exam. |
| **Exam guides** (costo, come-funziona, iscrizione, esenzioni-e-domande, sedi, prova-b1-online, test-italiano-a2, esonero-test-italiano, cpia) | ✔/~ | ✔ | ✔ | ✘ | ✔ | Mostly solid. **/prova-b1-online/ is the only fully original content on the site** (24 self-written questions with automatic correction). /sedi/ (645 centres searchable) and /cpia/ (CPIA quotes + MIUR open data) are useful tools. |
| **Citizenship next step** (cittadinanza, cittadinanza-per-matrimonio, pratica-cittadinanza, reddito-minimo-cittadinanza) | ~ | ~ | ~ | ✘ | ✔ | On the user's path after B1, so legitimate scope. /cittadinanza/ (106 Prefettura contacts + verbatim local rules of 30) is rare curated data. Pure YMYL: legal information with nobody named as responsible. |
| **Immigration law** (carta-di-soggiorno, ricongiungimento-familiare, -documenti, reddito-ricongiungimento-familiare, permesso-soggiorno-motivi-familiari, idoneita-alloggiativa, decreto-flussi-click-day) | ✘ | ✘ | ✘ | ✘ | ✘ | 21,198 words, high "own" share only because nothing else on the site talks about it. About 1 visit in total in Oct–Nov. The topics were chosen from search volumes (`volumi-2026-12-05.json`: permesso di soggiorno 823k, ricongiungimento 9.9k, idoneità 8.1k, decreto flussi 14.8k) and compete with ministries, Questure, patronati and lawyers. Linked from the **footer of 92 pages**, so the navigation itself tells Google that "EsameB1" is a general immigration site. This is exactly the pattern Google's questions describe ("many different topics in hopes some perform", "entered a niche without real expertise mainly for search traffic"). |
| **Trust pages** (chi-siamo, come-lavoriamo, contatti, privacy) | – | – | – | ✘ | ✔ | /come-lavoriamo/ is a good editorial policy. /chi-siamo/ names no person and still claims guides in "ucraino e rumeno" (removed 18/12). /contatti/ has a form only, with no legal identity. There is no `Person` markup anywhere. The book (by "Guide EsameB1", synthetic-voice audio) has no visible human author either. |

---

## 4. Scaled and templated patterns found (with counts)

1. **City skeleton.** 27 pages × the same 9 H2 blocks. Template share median 35 % (range 17–44 %). City↔city Dice median 0.62 (max 0.72) vs 0.36 city↔other Italian pages. 55 sentences of ≥ 8 words appear on ≥ 10 pages; the worst ones are in cities:
   - "Cosa portare, quanto dura e quando arriva il risultato" (27/27), "Prima di pagare chiedi alla sede il prezzo finale" (27), "La pratica la segue la Prefettura di X" (27), "Le N sedi CILS in provincia fanno pagare la stessa tassa nazionale…" (24), "No, negli elenchi ufficiali non ce ne sono" (21), "I fatti di questa parte vengono da una fonte ufficiale…" (18).
   - FAQ "Quanto costa l'esame B1 a X?" and "Dopo l'esame, dove presento la domanda a X?" on 26 pages each; "Ci sono sedi CERT.IT in provincia di X?" on 9.
   - National dates block "Prossime date a X, ente per ente": the same dates on 27 pages + home + 4 ente + 11 esempi/risultati pages.
2. **Repeated blocks across sections.** "Preparati alla prova orale" (2 identical sentences) on 47 pages. The Avvisami form copy on 30 IT + 16 EN pages (101 forms on 96 pages). The book mini-box text on 25 pages. "Informazioni, non consulenza…" and "I file sono degli enti… non ricaricarli" on 13 esempi pages. Date rows each followed by "Fonte: calendario ufficiale X · controllato il …" on 11+ pages.
3. **The same data published 2–3 times on our own site.** Centre lists: city page + /ente/<x>/ + /sedi/. Prefettura text: city page + /cittadinanza/ (checked: the Bologna Prefettura sentence appears on both). National calendar: home + 27 cities + 4 ente + en/b1-exam-dates + iscrizione.
4. **Book calls to action.** 80 Amazon links on 33 pages. 7 pages carry 2 boxes (4 links): esempi/, cils, celi, certit, plida, cils-b1-standard, simulazione. 11 non-B1 pages and 4 post-exam pages carry a B1 prep book. The CILS fake-door email box is on /ente/cils/, /risultati/cils/ and /esempi/cils/: three of the six biggest Google landing pages.
5. **Thin English duplicates.** None are thin (EN median 621 own words). But /en/celi/, /en/plida/, /en/cert-it/ and /en/cils/ are translations of the ente pages with ≤ 3 visits each. /en/family-reunification-income/ and /en/carta-di-soggiorno-requirements/ mirror off-core IT pages (Dice 0.68 with each other).
6. **Boilerplate written for auditors, not readers.** Sentences like "Questa parte riassume, per Milano, dati che il sito ha già con la fonte: non aggiunge prezzi o date nostre", "I fatti di questa parte vengono da una fonte ufficiale o dal sito della sede" (18 cities), and 17–28 % source or hedge sentences on ente, risultati and immigration pages. Sourcing is good. Meta-commentary about our own method on every page reads as machine-made.

---

## 5. Recommendation per group

Data files are in `esameb1/dati/`. "Effort" is hands-on hours (reading sources + editing JSON + generator), excluding review.

### 5.1 Home (/) — IMPROVE (3 h)
- Keep the calendar first, as it is. Add one line above it: the next **registration deadline** of each body (CILS 18/1, CERT.IT 21/1, CELI 22/1). That is the January intent.
- Move the book box below "Dal certificato alla cittadinanza: i passi". Label it as the author's own book and link it to the new /libro/ page (5.11), not straight to Amazon. One box only.
- Cut the 10 FAQs to 4 that are only answered here. The others live on /costo/, /come-funziona/, /risultati/ and /esenzioni-e-domande/.
- Add "Aggiornato il … – cosa è cambiato". Generate it from `sessioni.json` `verificato_il` plus a manual changelog, for example "13/12: date CERT.IT 2027 confermate". This is the "ongoing curation" AdSense asked for, and it is true.
- Title: "Esame B1 cittadinanza 2027: date CILS, CELI, PLIDA, CERT.IT e scadenze" instead of leading with PLIDA 10 febbraio (the least-searched body). Change it once, in the release.

### 5.2 City pages (27) — IMPROVE the top 12, KEEP the other 15 as they are

Top 12 (visits Oct–Nov ≥ 24): Milano 155, Torino 52, Bologna 48, Parma 47, Verona 46, Roma 41, Bari 39, Brescia 39, Genova 30, Como 28, Napoli 27, Udine 24. They carried about 2/3 of pre-drop Google visits.

What to **add** (the only thing that creates information gain): a table **"Sede per sede: cosa abbiamo verificato"** for each city.
- For each centre, one row: which 2027 sessions it says it runs; its own registration deadline; total price (exam fee + any fee); how to register (email, form, in person); minimum number of candidates; website URL; date read.
- Take it from the centres' own websites or bandi, the way `note_citta.json` already does for Crema (CPIA Cremona: exam only with ≥ 8 candidates, 100 € tariff, quoted) and `guida_citta.json` does for Milano (UniMi bando 90 € = 65 + 25).
- Start from `sedi.json` (645 centres with email and phone; the website can usually be derived from the email domain). Cap it at the 10–15 centres per city that publish anything. Write "non pubblica nulla: chiedi" where they publish nothing. That is still information.
- Wherever a centre's own page supplies them, include **past local facts**: when it closed registrations for the 3/12/2026 session, cancelled sessions (`avvisi_sedi.json` already has the CPIA Vicenza case).
- **Bologna, Torino, Bari, Genova, Napoli, Roma**: the CPIA entries in `cpia.json → non_letti` (Bologna "CPIA 2 metropolitano", Torino and others) are the obvious first reads, since "cpia + city" has search demand (cpia verona 5,400, cpia milano 2,900, cpia 2 torino 1,600, `volumi-2026-12-05.json`).
- Bologna, Roma and Bari have no `locale_citta` or `note_citta` block. Write at least the "X in pratica" block, as for the other 18.

What to **remove or shrink** on all 27 (code change in `genera.py`, one pass):
- "Prossime date a X, ente per ente" (national dates repeated): reduce to the summary card at the top plus a link to the calendar. The summary card already gives next exam + next deadline.
- The two templated FAQs on 26 pages ("Quanto costa…", "Dopo l'esame dove presento…"): drop them, or keep them only where the answer is local (a centre's own price, the Prefettura's own rule).
- The "Preparati alla prova orale" paragraph: remove it from cities (it is on 47 pages).
- Audit sentences ("I fatti di questa parte vengono da…", "Questa parte riassume… non aggiunge prezzi o date nostre"): replace them with a single source line per block.

Target for the top 12: **≥ 900 own words and ≤ 20 % template share** (today Bologna 312 / 42 %, Verona 479 / 40 %, Como 462 / 38 %, Udine 509 / 42 %). Grow **real local rows**, not words.

Do not create new city pages, and do not remove the 15 smaller ones now. They passed the 14/12 visit threshold; another cut is churn.

Effort: about 2.5 h per city × 12 = 30 h of reading + 4 h code. **Impact: highest.** These pages carried ≈ 134 of 211 weekly Google visits before the drop (GoatCounter 2–8/11).

### 5.3 Ente pages (4) — IMPROVE (3 h)
- Move the book box out of first position on /ente/cils/ (now 0.00 of `<main>`; on celi 0.14, plida 0.18, certit 0.34) to after "Come prepararti", the one place where it answers the reader's question. Link it to /libro/.
- End the CILS fake-door on its own schedule (`LIBRO_CILS_DECISIONE` 10/1/2027, emails deleted by 15/1): remove it from all 3 pages in the release. If the CILS book is made, it gets a section on /libro/, not a box on landing pages.
- Show the source once per table, not under every date row (6 repetitions of "Fonte: calendario ufficiale CILS · controllato il 13 dicembre 2026").
- Add the original data that only this site can collect: **actual result-publication dates per past session** (start logging them now; see 5.5) next to the "conto nostro" estimate. Add a short list of the centres in the top cities that publish their own calendar or price, with links to the 5.2 tables.
- Keep the centre list, collapsed by region, and link each region to the city pages.

### 5.4 /en/ (17) — IMPROVE 2, MERGE 4, follow IT decisions for 2
- KEEP and IMPROVE **/en/b1-exam-dates/** (19 Google visits in the fortnight before the drop): put the deadlines next to each date, as in 5.1, and add the "which exam to book if you are applying by marriage / from abroad" decision the EN audience asks. Also keep /en/, /en/italian-b1-exam-for-citizenship/, /en/sample-papers/, /en/b1-practice-test/, /en/b1-exam-cost/, /en/b1-exam-results/, /en/language-test-exemptions/, /en/apply-italian-citizenship-by-residence/ and /en/income-requirement-italian-citizenship/ as they are.
- MERGE /en/cils/, /en/celi/, /en/plida/ and /en/cert-it/ (≤ 3 visits each) into /en/italian-b1-exam-for-citizenship/ with one section per body and anchors `#cils` etc. 301 each to its anchor, and point the hreflang of /ente/<x>/ to that URL. Effort 3 h; impact low (tidy-up), so do it only inside the same release.
- /en/family-reunification-income/ and /en/carta-di-soggiorno-requirements/: same decision as their IT pages (5.8).

### 5.5 Risultati (5) + Dopo-esame (6) — MERGE (5 h)
- 301 /dopo-esame/cils/ → /risultati/cils/, /dopo-esame/celi/ → /risultati/celi/, /dopo-esame/plida/ → /risultati/plida/, /dopo-esame/cert-it/ → /risultati/cert-it/, and /dopo-esame/ → /risultati/. Move the certificate and validity sections into the target pages.
- KEEP /dopo-esame/non-superato/ (distinct: retake rules of the 4 bodies side by side).
- Net: 11 → 6 pages, and the highest-similarity pair on the site (0.76) is gone.
- Add a one-question form on each /risultati/<ente>/: **"Hai ricevuto il risultato? Sessione, sede, giorno in cui è uscito."** Publish the aggregated days ("sessione CILS 3/12/2026: primi risultati visti il …, N segnalazioni") once there are ≥ 3 reports. That is first-party data no competitor has, and it feeds 5.3.
- Remove the book box from the merged post-exam content. Keep it only on /dopo-esame/non-superato/ (people who failed do need preparation).
- Timing: the CILS 3/12 results are due around early March and the February sessions' results around May. Do the merge in the January release so the targets are settled before those peaks.

### 5.6 Esempi (23) — IMPROVE, MERGE C1 + C2, do not touch URLs or titles
- Rule kept: these pages are the ChatGPT channel and the book's sales channel. **Same URLs, same tables, same titles.**
- **Remove the book box from the 11 non-B1 pages** (a1, a2, b2, c1, c2, cils-a2, cils-b2, plida-a2, plida-b2, celi-1, celi-3). On a2 and celi-1 an A2/carta di soggiorno link fits better.
- On the 7 B1 pages with 2 boxes, keep **one**: the one after the exercise. `CLIC_LIBRO_DOPO` shows that is where clicks happen.
- MERGE /esempi/c2/ into /esempi/c1/ ("C1 e C2", anchor `#c2`, 301). 5-gram Jaccard 0.34 (the highest on the site), both carry a similarity cap and are kept without AdSense, and neither level matters for citizenship. 2 h.
- Show the 13 shared disclaimers once, as a single line with a link to /come-lavoriamo/.
- Biggest upgrade: see 5.12 (original practice from the book).

### 5.7 Exam guides — KEEP, with 2 small IMPROVEs
- /costo/: add a "prezzi pubblicati dalle sedi" table built from what the 5.2 reading collects (centre, total price, date, link). It turns a generic page into the only price survey of B1 centres. 1 h on top of 5.2.
- /prova-b1-online/: see 5.12.
- /sedi/, /cpia/, /iscrizione/, /come-funziona/, /esenzioni-e-domande/, /test-italiano-a2/, /esonero-test-italiano/: KEEP.

### 5.8 Immigration-law cluster (7 pages, 21,198 words, ≈ 1 visit Oct–Nov; several pages created 14–20/11, so the window is partial) — MERGE and REMOVE
- **Remove from the footer of all pages** the links to decreto flussi, idoneità alloggiativa, permesso per motivi familiari and ricongiungimento familiare (they are on 92 pages). Keep the footer to the B1 → citizenship path.
- MERGE /ricongiungimento-familiare-documenti/, /permesso-soggiorno-motivi-familiari/ and /idoneita-alloggiativa/ into /ricongiungimento-familiare/, with anchors and 301s, keeping the INPS table link. Alternative if the owner does not want the topic at all: noindex the whole family cluster and keep it out of the sitemap.
- KEEP /reddito-ricongiungimento-familiare/: the INPS table, with a January update due for 2027.
- **REMOVE /decreto-flussi-click-day/**: work visas for employers have nothing to do with an Italian exam. Serve 410, or 301 to the home only if it has backlinks; 0 visits in the period.
- KEEP /carta-di-soggiorno/: it is the A2-test / B1-exemption bridge, but trim it to that angle.
- The EN mirrors follow: /en/family-reunification-income/ → noindex, or merge into /en/income-requirement-italian-citizenship/.
- Effort 5 h. Impact: no traffic loss. A medium site-level effect: a clearer site purpose, and less unowned YMYL.

### 5.9 Citizenship next-step pages (4) — KEEP, add responsibility
- KEEP /cittadinanza/, /pratica-cittadinanza/, /cittadinanza-per-matrimonio/ and /reddito-minimo-cittadinanza/.
- Each gets a byline + "ultima revisione" + "chi ha controllato" (5.10).
- On /cittadinanza/, add a jump list of the 106 Prefetture so the 14,778-word page is usable.

### 5.10 Trust pages and authorship — IMPROVE (3–4 h; site-wide impact)
- /chi-siamo/: a **real named person** (the owner, who wrote the book), with what they actually did. For example: wrote the book; read the 4 bodies' regulations; checks the calendars weekly; X centres contacted.
  - Only claims that are true. If there is no teaching qualification, do not imply one.
  - If an L2 Italian teacher (DITALS/CEDILS) or a CILS/CELI examiner can review the esempi pages and /prova-b1-online/, name them as reviewer with the date. That is the strongest legitimate expertise signal available.
- Byline on guides ("Di <nome>, autore di «Esame B1 Cittadinanza Italiana» · ultima revisione <data>"), plus an `author` `Person` in the JSON-LD with the same name as on the Amazon book page. Right now the book's author is "Guide EsameB1" and the audio is a synthetic voice. Give the book a human author on the site too.
- /contatti/: a legal identity (titolare; P.IVA if one exists). That is normal for an Italian site with ads and products.
- Fix the stale "inglese, ucraino e rumeno" sentence on /chi-siamo/.

### 5.11 Book promotion policy (site-wide) — how much, where
Constraint: the book must sell from organic traffic, without the site looking like an affiliate doorway.

| Where | Today | Proposed |
|---|---|---|
| New **/libro/** page (indexable) | – | Table of contents, one full sample simulation or a 4–6-page sample, the 17 audio tracks (link to /audio-libro/: keep that URL, it is printed in the book), who wrote it, "è il libro di chi cura questo sito", price shown by Amazon. The **only** page with a big Amazon button. |
| Home | 1 box top-right, "Compralo su Amazon" | 1 box below the steps, links to /libro/ |
| 12 B1 esempi pages (esempi/, cils, celi, plida, certit, celi-2, cils-b1-standard, ascolto, prova-orale, prova-scritta, simulazione, confronto) | 1–2 boxes, direct Amazon | 1 box after the exercise, direct Amazon (this is where it sells) |
| 4 ente pages | box near the top | 1 box after "Come prepararti", links to /libro/ |
| /dopo-esame/non-superato/ | box | keep 1 box |
| 11 non-B1 esempi + 4 post-exam pages | box | **none** |
| Cities, guides, EN | none | none |
| CILS fake-door (3 pages) | email box | removed after 10/1 |

Result: Amazon links go from 80 on 33 pages to about 26 on 13 pages (12 esempi + /libro/). 19 pages still show the book (incl. /libro/). Every box sits where the reader's task is "prepare for B1".

Measure: book clicks per 100 visits on the 12 B1 esempi pages (baseline 3.8 %) and copies sold. If clicks fall by more than a third for 4 weeks, give the ente boxes direct links again. Do not put boxes back on non-B1 pages.

### 5.12 Original practice material — NEW content on existing URLs (8–12 h; high impact)
- The owner owns the book's content: 4 simulations with solutions, email and oral models, 17 audio tracks. Publishing **one complete simulation** online, under the same rules as /prova-b1-online/ (interactive, corrected), is the single biggest "original information" lever available. It is also a try-before-you-buy that sells the other three.
- Extend /prova-b1-online/ (24 questions, no listening part today) with a listening section that uses 2–3 of the book's audio tracks. Keep the same URL.
- Link this from /esempi/ and /esempi/simulazione/. Do not create new URLs beyond /libro/.

### 5.13 Avvisami forms — IMPROVE (3 h + 1 h/month)
- The form promises "Ti scriviamo quando esce una nuova sessione o quando una scadenza sta per chiudere" on 96 pages. There is no trace in the repo of an alert ever being sent (NOTE.md: "da costruire quando ci sono iscritti"; about 32 subscribers by 4/11).
- **Send the alert for the 18–22/1 deadlines now**, then each time a calendar changes. Otherwise remove the promise. A broken promise on 96 pages is a trust problem. A kept one creates return visits and brand searches, which is "genuine user interest".
- Keep the form only on the home, 27 cities, 4 ente pages, /iscrizione/ and /en/b1-exam-dates/ (about 34 pages). Remove it from esempi, risultati and the guides.

### 5.14 Internal linking
- The footer becomes the B1 → citizenship path only (see 5.8).
- Each ente region accordion links to the city pages of that region (partly there already).
- Each city links to its CPIA section on /cpia/ and to its Prefettura anchor on /cittadinanza/, instead of repeating that text.
- The home "Le pagine più usate" block is built from Oct–Nov visits (`piu_usate.json`). Leave it, but do not refresh it weekly (no churn).
- No links between the network's sites (already none on EsameB1 pages; keep it that way).

### 5.15 Technical hygiene (prerequisite, 0.5 h)
- The 301 from the Netlify branch host (`ccr-…--esameb1.netlify.app` serves a full 200 copy of the site) is in `genera.py` (commit 4c51fac5c, 27/12) but **not yet in `sito/netlify.toml`**. It ships with the next regeneration and deploy.
- After the release, resubmit the sitemap once and request indexing for: home, the top 12 cities, the 4 ente pages, /risultati/cils/, /en/b1-exam-dates/ and /libro/.
- Do not cancel the Change of Address. Do not touch the 301s from esameb1.netlify.app.

---

## 6. Prioritized action list

Ordered by expected effect on the pages that used to bring Google traffic. "At stake" = their Google visits per week before the drop (GoatCounter, week 2–8/11; site total 211/week; today about 50/week or less). No action has a guaranteed effect: a site-level demotion is reassessed at the next core update ("several months", Google). These are ranked bets, not forecasts.

| # | Action | Pages | Effort | At stake (Google visits/week pre-drop) | Expected impact | Key numbers |
|---|---|---|---|---|---|---|
| 0 | **Release rule + hygiene**: everything below in ≤ 2 deploys (≈ 10/1 and ≈ 31/1), then freeze structure ≥ 8 weeks or until a core update completes; deploy the branch-host 301; resubmit the sitemap; fix the stale /chi-siamo/ sentence | all | 1 h | protects all | prerequisite | 5+ mass changes since 8/11; Change of Address still "in corso" |
| 1 | **Top-12 city pages: "sede per sede" verified table + local blocks; cut the national/FAQ/oral boilerplate on all 27** | 27 (12 deep) | 34 h | ≈ 134 (64 %) | **High** | template median 35 % → ≤ 20 %; Bologna 312 own words / 42 %; only 6/27 have a hand-written guide; facts read on centres' own sites cover at most 1–2 centres per city (0 for Bologna, Roma) |
| 2 | **Named author + reviewer + `Person` markup + legal identity on /contatti/** | all, esp. YMYL | 4 h (+ reviewer) | all | **High (site-wide)** | 0 pages with an author; book author "Guide EsameB1" |
| 3 | **Book: /libro/ page; boxes only where the task is B1 prep; nothing above the fold; end the CILS fake-door** | 33 → 19 (incl. /libro/) | 5 h | home 34 + ente 27 | **Medium–High** | Amazon links 80/33 pages → ≈ 26/13; box at 0.00 on /ente/cils/; fake-door on 3 top pages |
| 4 | **Home: deadlines first, 1 book box lower, 4 FAQs, real changelog, title by CILS/all bodies** | 1 | 3 h | 34 (16 %) | Medium–High | 10 FAQ; 53 Google visits in 2 weeks before the drop |
| 5 | **Ente pages: source line once, original result-date log, links to city centre tables** | 4 | 3 h | 27 (13 %) | Medium | /ente/cils/ 28 % source or hedge sentences; 377-centre list is most of 10,214 words |
| 6 | **Publish one full book simulation + listening on /prova-b1-online/** | 2–3 | 10 h | esempi (ChatGPT 90–160/wk) + site-wide | **Medium–High** | the only self-written practice content today = 24 questions |
| 7 | **Topic focus: footer cleaned; merge the family cluster 4 → 1(+1); remove decreto flussi; EN mirrors follow** | 9 | 5 h | ≈ 0 direct | Medium (site-wide) | 21,198 words, ≈ 1 visit Oct–Nov; footer link on 92 pages |
| 8 | **Merge dopo-esame/* → risultati/*; "when did your result arrive?" form** | 11 → 6 | 5 h | risultati ≈ 6 (seasonal) | Low–Medium | Dice 0.76 pair removed; first-party result dates by March |
| 9 | **Avvisami: send the January alerts; form on ≈ 34 pages instead of 96** | 96 | 3 h + 1 h/month | indirect | Low–Medium (trust, returns) | 101 forms; ≈ 32 subscribers never emailed |
| 10 | **5 real links**: ask the centres and CPIA you contact for #1 to check their row and link their city page; ask patronati and associations listing exam dates | off-site | 5 h | all | possibly the largest, unquantifiable | 7-week-old domain, no external links |
| 11 | Esempi: C1 + C2 merge; one book box per B1 page; disclaimers once | 23 | 3 h | ChatGPT channel | Low | j5 0.34; 13 repeated disclaimers |
| 12 | EN: merge 4 body pages into the explainer; improve /en/b1-exam-dates/ | 5 | 3 h | 11 (5 %) | Low | ≤ 3 visits each for en/<body> |
| 13 | /costo/: price survey table from #1 | 1 | 1 h | costo 62 visits Oct–Nov | Low–Medium | – |

Total ≈ 85 hands-on hours.

Suggested split:
- **Release A (by ≈ 10/1, before the 18/1 CILS deadline):** #0, 2, 3, 4, 5, 7, 8, 9, 11, 12. Mostly code and short text.
- **Release B (by ≈ 31/1):** #1, 6, 13, which need reading the centres' sites.
- #10 runs alongside.
- Then **no structural change** until a core update has fully rolled out after Release B. Data refreshes (dates, centres) are fine.

---

## 7. How to measure (without changing anything else)

- **Weekly, both Search Console properties** (esameb1.netlify.app and esameb1.eu): impressions per page group (cities, home, ente, esempi, en). The signal of a lift is impressions on the **new** property for /citta/milano/ and the home coming back above 50/day. The old property declining while the new rises means the move is completing; both flat at zero means the demotion persists.
- At each core-update completion (Search Status Dashboard): compare the 2 weeks before and after.
- GoatCounter: Google and ChatGPT visits per group; book clicks per 100 visits on the 12 B1 esempi pages (baseline 3.8 %); copies sold (owner).
- Do not apply to AdSense again until Google sends ≥ 100 visits/week for 2 weeks (the existing rule).

---

## 8. What not to do

- No new page types, cities, languages or topics.
- No new noindex sweeps beyond 5.8, and no mass title rewrites.
- No text generated at scale for city pages: every local row must come from a page someone actually read, with its date.
- No testimonials, ratings or "N copie vendute" claims that are not real.
- No links between the network's sites.
- Do not cancel the Change of Address. Do not change /esempi/ URLs, titles or tables.

---

## 9. The 3 biggest risks

1. **Timing, and a confound with the domain move.** A site-level core-update demotion is normally reassessed only at a later core update (Google: "several months"). The February 2027 registration peak (deadlines 18–22/1) will be missed whatever is done. The Change of Address is still "in corso" after 7 weeks, and the old host still gets most clicks (898 vs 125 in 3 months). Part of the weakness may be a young domain with no external trust, which content alone does not fix. Expect little movement before the first core update after Release B, and judge the work only then.
2. **Churn hurting what still works.** The site has already been restructured 5+ times since 8/11. More merges and redirects could prolong the instability Google sees. A slip on /esempi/ (URLs, titles, tables) would also damage the ChatGPT traffic (90–160 visits/week), which is today the main source of book clicks. Mitigation: 2 releases only, esempi URLs frozen, merges limited to the clear duplicates (dopo-esame↔risultati, C1/C2, the family cluster, EN body pages).
3. **Book revenue vs. trust, and honesty of expertise claims.** Routing the home and ente boxes through /libro/ and removing boxes from 15 pages may cut clicks. Keeping them keeps the pattern that looks promotional. Mitigation: keep direct boxes on the 12 B1 esempi pages where 3.8 % click, measure for 4 weeks, and revert only the ente boxes if needed. Separately: author and reviewer signals on YMYL citizenship content must be strictly true. An inflated bio, or "verified" claims for centre data never actually read, would be worse than anonymity (quality-rater guidelines treat deceptive E-E-A-T as lowest quality), and wrong legal or immigration information carries real-world harm.
