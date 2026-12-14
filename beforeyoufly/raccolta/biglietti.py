"""Quando escono i biglietti delle grandi attrazioni (sezione "When do tickets go on sale?"): rilegge le fonti ufficiali.

Uso (dalla radice del repository):
    python3 -I beforeyoufly/raccolta/biglietti.py             rilegge le fonti, controlla le frasi citate, scrive dati/biglietti.json
    python3 -I beforeyoufly/raccolta/biglietti.py --cache     come sopra ma senza rete, dalle copie in raccolta/.cache/biglietti/
    python3 -I beforeyoufly/raccolta/biglietti.py --domanda   legge anche l'autocompletamento di Google per le ricerche nuove (--tutte: tutte)
    python3 -I beforeyoufly/raccolta/biglietti.py --domanda --solo-domanda   solo l'autocompletamento
    python3 -I beforeyoufly/raccolta/biglietti.py --testo ID  stampa il testo normalizzato di una fonte (per scrivere le citazioni)

Regole (decise il 30/10/2026):
  - Solo le pagine ufficiali delle attrazioni (elenco in FONTI): museo, parco archeologico, fondazione, ente che le gestisce.
    Niente blog, guide, rivenditori di biglietti o venditori di visite guidate.
  - Le regole (giorno e ora di uscita dei biglietti, chiusure, giorni gratis) sono scritte a mano in dati/biglietti_manuali.json,
    ognuna legata alle frasi ufficiali che la dicono ("citazioni", parola per parola). Le date NON sono scritte a mano: le calcola
    genera.py dalla regola (prossimi 6 mesi) e verifica.py le ricalcola in modo indipendente.
  - Una regola diventa un calcolo solo se la frase ufficiale è chiara (giorno della settimana e ora, "first Sunday of the month",
    "last Sunday of the month" con le eccezioni scritte, date fisse). "Roughly two months", tabelle trimestrali senza il giorno o
    testi ufficiali in contrasto: solo la citazione, nessuna data calcolata.
  - La lettura vale solo con HTTP 200. Se una fonte non risponde 200 o se una citazione non c'è più nel testo normalizzato, lo script
    NON sovrascrive dati/biglietti.json ed esce con 1: si ricontrolla a mano.
  - Impronta (SHA-256, 16 caratteri) della "zona citata" di ogni fonte (dalla prima all'ultima frase citata). Se cambia, il cambio va
    in dati/biglietti_cambi.json: la pagina intorno alle citazioni è cambiata, rileggerla (può essere cambiata la regola).
  - Chiuse al server il 30/10/2026 (connessione interrotta o 403/000), quindi fuori dalla sezione: Colosseo e siti del Ministero
    della Cultura (colosseo.it, cultura.gov.it), Galleria Borghese, Acropoli e siti greci (odysseus.culture.gr, hhticket.gr), Prado,
    Torre Eiffel. tickets.museivaticani.va e tickets.alhambra-patronato.es non si leggono (certificato incompleto, controllo anti-robot):
    si linkano soltanto, perché le pagine ufficiali lette li indicano come unica biglietteria online.
  - Pagine grezze in raccolta/.cache/biglietti/ (escluse da git). Ricontrollo ogni mese (NOTE.md).
  - 31/10/2026: aggiunte le attrazioni a data fissa in Giappone e negli USA (Museo Ghibli, Ghibli Park, Nintendo Museum, tornei di sumo,
    visita al Palazzo Imperiale, Washington Monument) con tre tipi di regola nuovi: "mensile" (giorno del mese, per il mese N dopo),
    "date" (date fisse di una tabella ufficiale) e "anticipo" (ogni giorno, N giorni prima della visita: nessuna data nel calendario).
    Le attrazioni provate e senza una regola scritta (o che non rispondono) stanno in "escluse" con l'indirizzo: lo script le rilegge
    una volta (HTTP e data) e verifica.py controlla che il motivo scritto sia coerente con l'esito.
  - 13/11/2026: permessi e lotterie dei parchi USA (Angels Landing, Half Dome, Haleakalā sunrise, The Wave, Mt Whitney) e Catacombe di
    Parigi, con il tipo di regola "annuale" (stesso giorno e mese ogni anno, con "per" scritto per data). Provate e lasciate fuori (motivo
    nell'indice): Torre Eiffel, Colosseo, Disneyland Paris, Tower of London (403/302/connessione chiusa), Machu Picchu, Tokyo Skytree,
    Uffizi, Neuschwanstein, Versailles, ballot di Wimbledon (pagina letta, nessuna regola d'uscita nel testo).
  - 14/11/2026: +15 pagine scelte per volume misurato (Statua della Libertà, Colosseo, Alcatraz, White House tour, Yosemite, Pearl Harbor,
    Versailles, 9/11 Memorial, Louvre, Van Gogh Museum, US Capitol tour, Rocky Mountain, Muir Woods, Glacier, Cadillac Mountain). La pagina si fa
    anche senza un giorno d'uscita, se la pagina ufficiale dice come e dove si prenota e a che prezzo: la regola resta "solo citata" e nessuna
    data viene calcolata. "anticipo" senza ora ("up to 90 days in advance"): ora = null. Fonte non letta (nessuna pagina): Torre Eiffel,
    Tower of London, Disneyland Paris, Buckingham Palace (403/302), Tokyo Disney (connessione chiusa), Shibuya Sky e Universal Studios Japan
    (testo caricato da script).
  - Nessun nuovo tentativo su un errore HTTP (403, 404, 503...): l'esito si registra così com'è. Solo gli errori di rete (timeout,
    connessione interrotta) si ritentano, al massimo 3 volte.
  - 14/12/2026: una fonte già letta che oggi rifiuta il client semplice (errore HTTP, rinvio a una pagina d'errore o anti-robot) non
    blocca più la scrittura: la sua riga tiene data e impronta dell'ultima lettura buona, con ultimo_tentativo_fallito e ultimo_errore
    («[DA LEGGERE A MANO]», si legge a mano da un browser vero, mai aggirando il blocco); lo script scrive il file ed esce con 1.
    Una frase citata che non c'è più in una pagina LETTA resta un errore che blocca la scrittura.
"""
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from html import unescape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "dati"
CACHE = Path(__file__).resolve().parent / ".cache" / "biglietti"
UA = "Python-urllib/3 (client semplice, nessun browser)"

# id -> url, ente, titolo della pagina
FONTI = {
    "cen_info": {"url": "https://cenacolovinciano.org/en/info/", "ente": "Last Supper Museum (Museo del Cenacolo Vinciano)",
                 "titolo": "Cenacolo Vinciano: Info (tickets, hours)"},
    "vat_orari": {"url": "https://www.museivaticani.va/content/museivaticani-mobile/en/info/orari-musei-vaticani.html", "ente": "Vatican Museums",
                  "titolo": "Vatican Museums: Days & Hours of closure"},
    "vat_tariffe": {"url": "https://www.museivaticani.va/content/museivaticani-mobile/en/organizza-visita/tariffe-e-biglietti.html", "ente": "Vatican Museums",
                    "titolo": "Vatican Museums: Prices and Tickets"},
    "af_tickets": {"url": "https://www.annefrank.org/en/museum/tickets/", "ente": "Anne Frank House", "titolo": "Anne Frank House: Tickets"},
    "af_faq": {"url": "https://www.annefrank.org/en/museum/frequently-asked-questions/", "ente": "Anne Frank House",
               "titolo": "Anne Frank House: Frequently Asked Questions"},
    "pom_home": {"url": "https://pompeiisites.org/en/", "ente": "Archaeological Park of Pompeii", "titolo": "Pompeii Sites: official website"},
    "pom_orari": {"url": "https://pompeiisites.org/en/visiting-info/timetables-and-tickets/", "ente": "Archaeological Park of Pompeii",
                  "titolo": "Pompeii Sites: Timetables and tickets"},
    "alh_orari": {"url": "https://www.alhambra-patronato.es/en/visit/opening-hours-and-prices", "ente": "Patronato de la Alhambra y Generalife",
                  "titolo": "Alhambra: Opening hours and prices"},
    "alh_faq": {"url": "https://www.alhambra-patronato.es/en/visit/faq", "ente": "Patronato de la Alhambra y Generalife", "titolo": "Alhambra: Visit F.A.Q."},
    "alh_2018": {"url": "https://www.alhambra-patronato.es/en/notas-prensa/new-system-for-the-reservation-and-sale-of-tickets-to-the-alhambra",
                 "ente": "Patronato de la Alhambra y Generalife", "titolo": "Alhambra: New system for the reservation and sale of tickets (press release, 8 January 2018)"},
    "sf_faq": {"url": "https://sagradafamilia.org/en/faqs", "ente": "Basílica de la Sagrada Família", "titolo": "Sagrada Família: FAQs"},
    "sf_orari": {"url": "https://sagradafamilia.org/en/schedules-how-to-get", "ente": "Basílica de la Sagrada Família",
                 "titolo": "Sagrada Família: Opening hours and getting here"},
    # Giappone e USA (31/10/2026)
    "ghm_tickets": {"url": "https://www.ghibli-museum.jp/en/tickets/", "ente": "Ghibli Museum, Mitaka", "titolo": "Ghibli Museum: Tickets"},
    "ghm_ore": {"url": "https://www.ghibli-museum.jp/en/hours-and-directions/", "ente": "Ghibli Museum, Mitaka",
                "titolo": "Ghibli Museum: Hours and Directions"},
    "ghp_ticket": {"url": "https://ghibli-park.jp/en/ticket/", "ente": "Ghibli Park", "titolo": "Ghibli Park: Tickets (Overseas Purchase)"},
    "nin_home": {"url": "https://museum.nintendo.com/en/", "ente": "Nintendo Museum (Nintendo Co., Ltd.)", "titolo": "Nintendo Museum: official website"},
    "nin_guida": {"url": "https://museum.nintendo.com/en/guide/visit-flow/index.html", "ente": "Nintendo Museum (Nintendo Co., Ltd.)",
                  "titolo": "Nintendo Museum: From Ticket Reservation to Arrival at the Museum"},
    "nin_biglietti": {"url": "https://museum-tickets.nintendo.com/en/", "ente": "Nintendo Museum (Nintendo Co., Ltd.)",
                      "titolo": "Nintendo Museum Ticketing Website"},
    "sumo_home": {"url": "https://www.sumo.or.jp/En/", "ente": "Japan Sumo Association (Nihon Sumo Kyokai)",
                  "titolo": "Nihon Sumo Kyokai: Official Grand Sumo Home Page"},
    "sumo_date": {"url": "https://www.sumo.or.jp/EnTicket/year_schedule/", "ente": "Japan Sumo Association (Nihon Sumo Kyokai)",
                  "titolo": "Nihon Sumo Kyokai: Grand Tournament Schedule"},
    "kun_palazzo": {"url": "https://sankan.kunaicho.go.jp/english/guide/koukyo.html", "ente": "Imperial Household Agency",
                    "titolo": "Imperial Household Agency: The Imperial Palace, Facilities and Visit Guidelines"},
    "wm_rec": {"url": "https://www.recreation.gov/ticket/facility/234635", "ente": "Recreation.gov (National Park Service)",
               "titolo": "Recreation.gov: Washington Monument, National Mall and Memorial Parks"},
    "wm_ore": {"url": "https://www.nps.gov/wamo/planyourvisit/hours.htm", "ente": "National Park Service",
               "titolo": "Washington Monument: Operating Hours & Seasons (NPS)"},
    # Permessi e lotterie dei parchi USA e Catacombe di Parigi (13/11/2026)
    "zion_al": {"url": "https://www.nps.gov/zion/planyourvisit/angels-landing-hiking-permits.htm", "ente": "National Park Service",
                "titolo": "Zion National Park: Angels Landing Permits & Hiking (NPS)"},
    "yose_hd": {"url": "https://www.nps.gov/yose/planyourvisit/hdpermits.htm", "ente": "National Park Service",
                "titolo": "Yosemite National Park: Half Dome Permits (NPS)"},
    "hale_sun": {"url": "https://www.nps.gov/hale/planyourvisit/sunrise.htm", "ente": "National Park Service",
                 "titolo": "Haleakalā National Park: Sunrise (NPS)"},
    "wave_blm": {"url": "https://www.blm.gov/programs/recreation/permits-and-passes/lotteries-and-permit-systems/arizona/coyote-buttes-north",
                 "ente": "Bureau of Land Management", "titolo": "BLM: Coyote Buttes North (The Wave)"},
    "wave_rec": {"url": "https://www.recreation.gov/camping/poi/274309", "ente": "Recreation.gov (Bureau of Land Management)",
                 "titolo": "Recreation.gov: Coyote Buttes North Advanced Lottery (The Wave)"},
    "whit_rec": {"url": "https://www.recreation.gov/permits/445860", "ente": "Recreation.gov (Inyo National Forest)",
                 "titolo": "Recreation.gov: Inyo National Forest, Mt. Whitney permits"},
    "cat_home": {"url": "https://www.catacombes.paris.fr/en", "ente": "Catacombes de Paris (Paris Musées)", "titolo": "The Paris Catacombs: official website"},
    "cat_prima": {"url": "https://www.catacombes.paris.fr/en/visit/please-read-your-visit", "ente": "Catacombes de Paris (Paris Musées)",
                  "titolo": "Paris Catacombs: Please read before your visit"},
    "cat_info": {"url": "https://www.catacombes.paris.fr/en/visit/useful-information", "ente": "Catacombes de Paris (Paris Musées)",
                 "titolo": "Paris Catacombs: Useful Information"},
    # 14/11/2026: +15 attrazioni e prenotazioni (pagine ufficiali lette con HTTP 200; biglietterie dei concessionari che le pagine NPS indicano)
    "stli_fees": {"url": "https://www.nps.gov/stli/planyourvisit/fees.htm", "ente": "National Park Service",
        "titolo": "Statue of Liberty National Monument: Fees & Passes (NPS)"},
    "stli_faq": {"url": "https://www.nps.gov/stli/faqs.htm", "ente": "National Park Service",
        "titolo": "Statue of Liberty National Monument: Frequently Asked Questions (NPS)"},
    "stli_hours": {"url": "https://www.nps.gov/stli/planyourvisit/hours.htm", "ente": "National Park Service",
        "titolo": "Statue of Liberty National Monument: Operating Hours & Seasons (NPS)"},
    "stli_tick": {"url": "https://www.cityexperiences.com/new-york/city-cruises/statue/", "ente": "Statue City Cruises (ferry concessioner authorized by the National Park Service)",
        "titolo": "Statue City Cruises: Tickets to the Statue of Liberty & Ellis Island"},
    "col_orari": {"url": "https://colosseo.it/en/opening-times-and-tickets/", "ente": "Parco archeologico del Colosseo",
        "titolo": "Parco archeologico del Colosseo: Opening Times and Tickets"},
    "col_t24": {"url": "https://colosseo.it/en/tickets/colosseum-roman-forum-palatine/", "ente": "Parco archeologico del Colosseo",
        "titolo": "Parco archeologico del Colosseo: ticket “Colosseum, Roman Forum and Palatine”"},
    "col_full": {"url": "https://colosseo.it/en/tickets/full-experience-underground-arena/", "ente": "Parco archeologico del Colosseo",
        "titolo": "Parco archeologico del Colosseo: ticket “Full Experience Underground and Arena”"},
    "alca_fees": {"url": "https://www.nps.gov/alca/planyourvisit/fees.htm", "ente": "National Park Service",
        "titolo": "Alcatraz Island: Fees & Passes (NPS)"},
    "alca_hours": {"url": "https://www.nps.gov/alca/planyourvisit/hours.htm", "ente": "National Park Service",
        "titolo": "Alcatraz Island: Operating Hours & Seasons (NPS)"},
    "wh_visit": {"url": "https://www.whitehouse.gov/visit/", "ente": "The White House",
        "titolo": "The White House: Visit The White House"},
    "wh_faqs": {"url": "https://www.whitehouse.gov/visit/faqs", "ente": "The White House",
        "titolo": "The White House: Visit, Frequently Asked Questions"},
    "yose_res": {"url": "https://www.nps.gov/yose/planyourvisit/reservations.htm", "ente": "National Park Service",
        "titolo": "Yosemite National Park: Entrance Reservations (NPS)"},
    "yose_fees": {"url": "https://www.nps.gov/yose/planyourvisit/fees.htm", "ente": "National Park Service",
        "titolo": "Yosemite National Park: Fees & Passes (NPS)"},
    "perl_rec": {"url": "https://www.recreation.gov/ticket/facility/233338", "ente": "Recreation.gov (National Park Service)",
        "titolo": "Recreation.gov: Arizona Memorial Tours, Pearl Harbor National Memorial"},
    "perl_hours": {"url": "https://www.nps.gov/perl/planyourvisit/hours.htm", "ente": "National Park Service",
        "titolo": "Pearl Harbor National Memorial: Operating Hours & Seasons (NPS)"},
    "ver_tick": {"url": "https://en.chateauversailles.fr/plan-your-visit/tickets-and-prices", "ente": "Château de Versailles",
        "titolo": "Palace of Versailles: Tickets and prices"},
    "ver_info": {"url": "https://en.chateauversailles.fr/plan-your-visit/practical-information", "ente": "Château de Versailles",
        "titolo": "Palace of Versailles: Practical information"},
    "ver_faq": {"url": "https://en.chateauversailles.fr/plan-your-visit/faq", "ente": "Château de Versailles",
        "titolo": "Palace of Versailles: FAQ"},
    "m911_v1": {"url": "https://www.911memorial.org/visit/visit-museum-1", "ente": "National September 11 Memorial & Museum",
        "titolo": "9/11 Memorial & Museum: Visit the Museum"},
    "louvre": {"url": "https://www.louvre.fr/en/visit/hours-admission", "ente": "Musée du Louvre",
        "titolo": "Louvre: Hours & admission"},
    "vg": {"url": "https://www.vangoghmuseum.nl/en/visit/tickets-and-ticket-prices", "ente": "Van Gogh Museum",
        "titolo": "Van Gogh Museum: Tickets and Ticket Prices"},
    "vg_hours": {"url": "https://www.vangoghmuseum.nl/en/visit/address-and-opening-hours", "ente": "Van Gogh Museum",
        "titolo": "Van Gogh Museum: Address and Opening Hours"},
    "vg_faq": {"url": "https://www.vangoghmuseum.nl/en/visit/frequently-asked-questions", "ente": "Van Gogh Museum",
        "titolo": "Van Gogh Museum: Frequently Asked Questions"},
    "cap": {"url": "https://www.visitthecapitol.gov/visit/book-a-tour", "ente": "U.S. Capitol Visitor Center",
        "titolo": "U.S. Capitol Visitor Center: Book a Tour"},
    "cap_hours": {"url": "https://www.visitthecapitol.gov/visit/directions-and-hours", "ente": "U.S. Capitol Visitor Center",
        "titolo": "U.S. Capitol Visitor Center: Directions & Hours"},
    "romo": {"url": "https://www.nps.gov/romo/planyourvisit/timed-entry-permit-system.htm", "ente": "National Park Service",
        "titolo": "Rocky Mountain National Park: Timed Entry Permit System (NPS)"},
    "gomuwo": {"url": "https://gomuirwoods.com/", "ente": "GoMuirWoods.com (ACE Parking, concessioner authorized by the National Park Service)",
        "titolo": "Muir Woods Parking and Shuttle Reservations: official website"},
    "gomuwo_faq": {"url": "https://gomuirwoods.com/muir/faq", "ente": "GoMuirWoods.com (ACE Parking, concessioner authorized by the National Park Service)",
        "titolo": "Muir Woods Parking and Shuttle Reservations: Frequently Asked Questions"},
    "muwo_fees": {"url": "https://www.nps.gov/muwo/planyourvisit/fees.htm", "ente": "National Park Service",
        "titolo": "Muir Woods National Monument: Fees and Passes (NPS)"},
    "glac": {"url": "https://www.nps.gov/glac/planyourvisit/vehicle-reservations.htm", "ente": "National Park Service",
        "titolo": "Glacier National Park: Vehicle Reservations in 2026 (NPS)"},
    "glac_fees": {"url": "https://www.nps.gov/glac/planyourvisit/fees.htm", "ente": "National Park Service",
        "titolo": "Glacier National Park: Fees & Passes (NPS)"},
    "acad": {"url": "https://www.nps.gov/acad/planyourvisit/vehicle_reservations.htm", "ente": "National Park Service",
        "titolo": "Acadia National Park: Cadillac Summit Road Vehicle Reservations (NPS)"},
}

# Ricerche da rileggere con --domanda (autocompletamento, client=firefox, hl=en, gl=us e gl=uk): le FAQ si legano a queste
DOMANDA = [
    "when do last supper tickets go on sale", "last supper tickets", "last supper tickets release", "last supper milan tickets",
    "last supper free sunday", "is the last supper open on",
    "when do vatican tickets go on sale", "when do vatican museum tickets go on sale", "vatican museum free sunday",
    "is the vatican museum open on", "is the vatican open on", "vatican museums closed",
    "anne frank house tickets", "anne frank house tickets release", "when do anne frank house tickets go on sale",
    "anne frank house ticket release date", "is anne frank house open on",
    "when do pompeii tickets go on sale", "pompeii tickets", "pompeii free sunday", "is pompeii open on", "pompeii closed",
    "when do alhambra tickets go on sale", "alhambra tickets", "when are alhambra tickets released", "is the alhambra open on",
    "when do sagrada familia tickets go on sale", "sagrada familia tickets", "how far in advance sagrada familia tickets",
    "is sagrada familia open on",
    # Giappone e USA (31/10/2026)
    "when do ghibli museum tickets", "ghibli museum tickets", "ghibli museum tickets release", "ghibli museum tickets for",
    "ghibli park tickets", "when do ghibli park tickets go on sale", "ghibli park tickets for",
    "nintendo museum tickets", "nintendo museum lottery", "nintendo museum ticket", "is nintendo museum open on",
    "sumo tickets", "sumo tickets january", "when do sumo tickets go on sale", "sumo tickets 2027",
    "imperial palace tour", "imperial palace tour reservation", "imperial palace tokyo tour",
    "washington monument tickets", "washington monument tickets released", "when are washington monument tickets released",
    "washington monument tickets day",
    # Permessi e lotterie dei parchi USA e Catacombe di Parigi (13/11/2026)
    "angels landing permit", "angels landing lottery", "when does angels landing lottery open", "angels landing day before lottery",
    "half dome permit", "half dome lottery", "when is the half dome lottery", "half dome daily lottery",
    "haleakala sunrise reservations", "haleakala sunrise reservation", "when do haleakala sunrise reservations open", "haleakala sunrise tickets",
    "the wave lottery", "the wave permit", "when is the wave lottery", "the wave arizona permit",
    "mt whitney permit", "mt whitney lottery", "mount whitney permit", "when is the mt whitney lottery",
    "catacombs paris tickets", "paris catacombs tickets", "when do paris catacombs tickets go on sale", "catacombs tickets",
    "is the paris catacombs open on", "paris catacombs closed",
    # 14/11/2026: +15 attrazioni per volume misurato (Statua della Libertà, Colosseo, Alcatraz, White House, Yosemite, Pearl Harbor,
    # Versailles, 9/11 Memorial, Louvre, Van Gogh, Capitol, Rocky Mountain, Muir Woods, Glacier, Cadillac Mountain)
    "statue of liberty tickets", "statue of liberty crown tickets", "statue of liberty tickets price", "how much are statue of liberty tickets",
    "statue of liberty tickets official", "can you go in the statue of liberty crown", "statue of liberty crown",
    "colosseum tickets", "when do colosseum tickets go on sale", "colosseum tickets official", "colosseum tickets price", "colosseum free sunday",
    "is the colosseum open on", "how far in advance colosseum tickets", "colosseum underground tickets",
    "alcatraz tickets", "alcatraz tickets official", "alcatraz tickets price", "how far in advance alcatraz tickets", "is alcatraz open on",
    "alcatraz night tour", "when do alcatraz tickets go on sale",
    "white house tour", "white house tours", "how to tour the white house", "white house tour request", "white house tour tickets",
    "how far in advance white house tour", "are white house tours free", "white house tour hours",
    "yosemite reservations", "do you need reservations for yosemite", "yosemite entrance fee", "yosemite timed entry", "yosemite reservation",
    "does yosemite require reservations",
    "pearl harbor tickets", "uss arizona memorial tickets", "when are pearl harbor tickets released", "pearl harbor tickets price",
    "is pearl harbor free", "pearl harbor tickets official", "is pearl harbor open on",
    "versailles tickets", "palace of versailles tickets", "versailles tickets price", "is versailles open on", "versailles tickets official",
    "is versailles closed on",
    "9/11 memorial tickets", "9/11 museum tickets", "9/11 museum free", "9/11 museum tickets price", "is the 9/11 memorial free",
    "how far in advance 9/11 museum tickets", "is the 9/11 museum open on",
    "louvre tickets", "louvre tickets price", "louvre tickets official", "louvre free", "is the louvre open on", "is the louvre closed on",
    "van gogh museum tickets", "van gogh museum tickets price", "van gogh museum tickets official", "van gogh museum tickets sold out",
    "how far in advance van gogh museum tickets",
    "us capitol tour", "capitol tour tickets", "how to tour the capitol", "are capitol tours free", "us capitol tour reservations", "capitol tour hours",
    "rocky mountain national park timed entry", "rocky mountain national park reservations", "rmnp timed entry",
    "when do rocky mountain timed entry", "do you need a reservation for rocky mountain national park",
    "muir woods reservations", "muir woods parking reservation", "muir woods tickets", "muir woods entrance fee", "do you need reservations for muir woods",
    "glacier national park reservations", "glacier national park vehicle reservation", "going to the sun road reservations",
    "do you need a reservation for glacier national park",
    "cadillac mountain reservations", "cadillac mountain sunrise reservations", "acadia national park reservations",
    "when do cadillac mountain reservations open", "do you need a reservation for cadillac mountain",
]


def leggi(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-GB,en;q=0.9", "Accept": "text/html,application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.geturl(), r.read()


def testo_fonte(raw):
    """Testo visibile normalizzato (come raccolta/gomme.py), senza trattini morbidi né spazi a larghezza zero."""
    t = re.sub(r"(?is)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>|<!--.*?-->", " ", raw.decode("utf-8", "replace"))
    t = re.sub(r"(?i)</?(?:strong|b|em|i|a|span|abbr|sup|u|font)\b[^>]*>", "", t)
    t = unescape(re.sub(r"<[^>]+>", " ", t))
    for x in ("​", "⁣", "﻿", "\xad"):
        t = t.replace(x, "")
    t = re.sub(r"\s+", " ", t.replace("\xa0", " "))
    return re.sub(r" ([,.;:!?])", r"\1", t).strip()


def frasi_fonte(M, fid):
    return [c["x"] for a in M["attrazioni"] for c in a["citazioni"] if c["f"] == fid]


def impronta_zona(testo, frasi):
    pos = [(testo.find(x), len(x)) for x in frasi]
    if not pos or any(i < 0 for i, _ in pos):
        return None
    a, b = min(i for i, _ in pos), max(i + n for i, n in pos)
    return hashlib.sha256(testo[a:b].encode("utf-8")).hexdigest()[:16]


def impronta_frasi(frasi):
    """Impronta (SHA-256, 16 caratteri) delle frasi citate di una fonte, nell'ordine dei dati: se una fonte non si legge, le frasi mostrate
    devono essere ancora quelle dell'ultima lettura buona (14/12/2026; verifica.py la ricalcola)."""
    return hashlib.sha256("\n".join(frasi).encode("utf-8")).hexdigest()[:16]


def frasi_invariate(P0, frasi):
    """True se le frasi citate sono quelle dell'ultima lettura buona. Righe scritte prima del 14/12/2026 non hanno l'impronta: per quelle
    vale ancora il solo numero di frasi, e l'impronta viene scritta adesso."""
    return P0.get("impronta_frasi") == impronta_frasi(frasi) if P0.get("impronta_frasi") else P0.get("frasi") == len(frasi)


def file_cache(fid):
    return CACHE / f"{fid}.html"


def tutte_ricerche(D):
    return {s for g in D["ricerche"].values() for ss in g.values() for s in ss}


def domanda(tutte=False):
    """Autocompletamento: legge le ricerche di DOMANDA che mancano nel file (tutte con --tutte) e le aggiunge, con la data di lettura per
    ricerca; le ricerche già lette restano (le FAQ già scritte si legano a quelle)."""
    f = DATI / "biglietti_domanda.json"
    prima = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"ricerche": {}}
    out = prima.get("ricerche") or {}
    date_q = prima.get("letto_il_per_ricerca") or {q: prima.get("letto_il") for q in prima.get("domande", [])}
    nuove = 0
    for gl in ("us", "uk"):
        for q in DOMANDA:
            if not tutte and q in out.get(gl, {}):
                continue
            u = "https://suggestqueries.google.com/complete/search?client=firefox&gl=%s&hl=en&q=%s" % (gl, urllib.parse.quote(q))
            try:
                sugg = json.loads(leggi(u)[2].decode("utf-8", "replace"))[1]
            except Exception as e:  # una richiesta persa non ferma la raccolta
                print(f"  autocompletamento {gl} {q!r}: {e}")
                continue
            out.setdefault(gl, {})[q] = sugg
            date_q[q] = date.today().isoformat()
            nuove += 1
            time.sleep(0.25)
    doc = {"_nota": "Ricerche vere (autocompletamento di Google, client=firefox, hl=en, gl=us e gl=uk) sull'uscita dei biglietti, le chiusure e i "
                    "giorni gratis delle attrazioni della sezione ticket-release-dates/. Ogni domanda delle FAQ è una di queste ricerche (campo 'query' "
                    "in biglietti_manuali.json). Riscritto da raccolta/biglietti.py --domanda (solo le ricerche nuove; --tutte le rilegge tutte).",
           "letto_il": max(v for v in date_q.values() if v), "letto_il_per_ricerca": date_q, "domande": DOMANDA, "ricerche": out}
    f.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("domanda:", nuove, "ricerche lette ora,", sum(len(v) for g in out.values() for v in g.values()), "suggerimenti in tutto")


def leggi_una_volta(url):
    """(stato HTTP o None, url finale, byte o None, errore): nessun nuovo tentativo su un errore HTTP; errori di rete al massimo 3 tentativi."""
    errore = None
    for tentativo in range(3):
        try:
            stato, finale, raw = leggi(url)
            return stato, finale, raw, None
        except urllib.error.HTTPError as e:
            return e.code, url, None, f"HTTP {e.code}"
        except Exception as e:
            errore = e
            time.sleep(5 + 10 * tentativo)
    return None, url, None, str(errore)


USCITA_RE = re.compile(r"\bgo(?:es)? on sale\b|\bon sale (?:from|on|at)\b|\btickets? (?:are|will be|is) (?:released|available from)\b|\brelease dates?\b|"
                       r"\breservations? (?:open|opens|will open)\b|\bbooking opens\b", re.I)


def rileggi_escluse(M, prima, da_cache):
    """Attrazioni provate e tenute fuori: rilegge una volta l'indirizzo e registra HTTP e data (verifica.py controlla il motivo)."""
    oggi = date.today().isoformat()
    vecchie = {x["nome"]: x for x in prima.get("escluse", [])}
    out = []
    for x in M["escluse"]:
        x = dict(x)
        if x.get("url"):
            if da_cache:
                P = vecchie.get(x["nome"]) or {}
                x["http"], x["letto_il"], x["frasi_uscita"] = P.get("http"), P.get("letto_il"), P.get("frasi_uscita")
            else:
                stato, _, raw, err = leggi_una_volta(x["url"])
                x["http"], x["letto_il"] = stato, oggi
                # frasi che annunciano un'uscita: per "nessuna_regola" devono essere 0 (verifica.py lo controlla)
                x["frasi_uscita"] = len(USCITA_RE.findall(testo_fonte(raw))) if raw else None
                print(f"  esclusa {x['nome']}: {stato or err}, frasi d'uscita {x['frasi_uscita']}")
        out.append(x)
    return out


def main():
    oggi = date.today().isoformat()
    da_cache = "--cache" in sys.argv
    CACHE.mkdir(parents=True, exist_ok=True)
    M = json.loads((DATI / "biglietti_manuali.json").read_text(encoding="utf-8"))
    D = json.loads((DATI / "biglietti_domanda.json").read_text(encoding="utf-8"))
    f_dati = DATI / "biglietti.json"
    prima = json.loads(f_dati.read_text(encoding="utf-8")) if f_dati.exists() else {"fonti": {}}
    usate = sorted({c["f"] for a in M["attrazioni"] for c in a["citazioni"]})
    problemi, letture, cambi, a_mano = [], {}, [], []
    for fid in usate:
        F = FONTI.get(fid)
        if not F:
            problemi.append(f"fonte {fid} non in FONTI")
            continue
        f_cache = file_cache(fid)
        if da_cache:
            P0 = prima["fonti"].get(fid) or {}
            if not f_cache.exists():
                if P0.get("ultimo_tentativo_fallito") and frasi_invariate(P0, frasi_fonte(M, fid)):
                    letture[fid] = {**P0, "impronta_frasi": impronta_frasi(frasi_fonte(M, fid))}  # fonte da leggere a mano: nessuna copia, resta l'ultima lettura buona
                    continue
                problemi.append(f"{fid}: nessuna copia in cache")
                continue
            raw, stato, finale = f_cache.read_bytes(), P0.get("http"), P0.get("url_finale")
        else:
            stato, finale, raw, errore = leggi_una_volta(F["url"])
            if raw is not None and finale.rstrip("/") != F["url"].rstrip("/") and len(testo_fonte(raw)) < 300:
                raw, errore = None, f"rinvio a una pagina d'errore o anti-robot ({finale})"
            if raw is None:
                # 14/12/2026, come raccolta/bagagli.py: una fonte che oggi rifiuta il client semplice (403, pagina anti-robot) non blocca più
                # tutte le altre. Se c'è una lettura buona precedente con le stesse frasi, la riga resta com'è (data, impronta) con
                # ultimo_tentativo_fallito/ultimo_errore: «[DA LEGGERE A MANO]», nessun aggiramento, lo script scrive ed esce con 1.
                P0 = prima["fonti"].get(fid) or {}
                if P0.get("http") == 200 and P0.get("impronta") and frasi_invariate(P0, frasi_fonte(M, fid)):
                    letture[fid] = {**P0, "impronta_frasi": impronta_frasi(frasi_fonte(M, fid)), "ultimo_tentativo_fallito": oggi, "ultimo_errore": str(errore)}
                    a_mano.append(f"{fid}: {errore}; restano i dati letti il {P0['letto_il']}")
                    print(f"  [DA LEGGERE A MANO] {fid}: {errore}; restano i dati letti il {P0['letto_il']}")
                    continue
                problemi.append(f"{fid}: lettura fallita ({errore})")
                continue
            f_cache.write_bytes(raw)
        if stato != 200:
            problemi.append(f"{fid}: HTTP {stato}")
        t = testo_fonte(raw)
        frasi = frasi_fonte(M, fid)
        mancano = [x for x in frasi if x not in t]
        for x in mancano:
            problemi.append(f"{fid}: frase non trovata: {x[:90]!r}")
        imp = impronta_zona(t, frasi)
        P = prima["fonti"].get(fid) or {}
        letto = oggi if not da_cache else (P.get("letto_il") or oggi)
        cambiato = P.get("cambiato_il") if P.get("impronta") == imp and P.get("cambiato_il") else letto
        if P.get("impronta") and imp and P["impronta"] != imp:
            cambi.append({"data": oggi, "fonte": fid, "url": F["url"], "prima": P["impronta"], "dopo": imp})
            print(f"  CAMBIATA la zona citata di {fid}: rileggere la pagina (la regola può essere cambiata)")
        letture[fid] = {"url": F["url"], "pagina": F["url"], "url_finale": finale, "http": stato, "byte": len(raw), "ente": F["ente"],
                        "titolo": F["titolo"], "letto_il": letto, "cambiato_il": cambiato, "impronta": imp, "frasi": len(frasi), "impronta_frasi": impronta_frasi(frasi)}
        print(f"  {fid}: HTTP {stato}, {len(raw)} byte, {len(frasi)} frasi, {len(mancano)} mancanti, impronta {imp}")
    ricerche = tutte_ricerche(D)
    for a in M["attrazioni"]:
        ids = {c["id"] for c in a["citazioni"]}
        for q in a["faq"]:
            if q["query"] not in ricerche:
                problemi.append(f"{a['slug']}: FAQ «{q['q']}» senza ricerca vera ({q['query']!r})")
            if any(i not in ids for i in q.get("cit", [])):
                problemi.append(f"{a['slug']}: FAQ «{q['q']}» con citazione sconosciuta")
        for r in a["uscite"] + ([a["gratis"]] if a.get("gratis") else []) + [a["chiusure"]]:
            if any(i not in ids for i in r.get("cit", [])):
                problemi.append(f"{a['slug']}: regola {r.get('id', r.get('tipo'))} con citazione sconosciuta")
    escluse = rileggi_escluse(M, prima, da_cache)
    if problemi:
        print("NON SCRITTO dati/biglietti.json. Da controllare a mano:\n  " + "\n  ".join(problemi))
        sys.exit(1)
    doc = {"_nota": "Uscita dei biglietti, chiusure e giorni gratis delle grandi attrazioni: regole scritte a mano in dati/biglietti_manuali.json "
                    "(citazioni parola per parola), fonti rilette da raccolta/biglietti.py (HTTP, data di lettura, impronta della zona citata). "
                    "Le date le calcola genera.py dalle regole. Non modificare a mano: rilanciare lo script.",
           "controllato_il": max(v["letto_il"] for v in letture.values()), "fonti": letture, "attrazioni": M["attrazioni"],
           "escluse": escluse}
    f_dati.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    if cambi:
        f_c = DATI / "biglietti_cambi.json"
        storico = json.loads(f_c.read_text(encoding="utf-8")) if f_c.exists() else {"cambi": []}
        storico["cambi"] = cambi + storico["cambi"]
        f_c.write_text(json.dumps(storico, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Scritto {f_dati.relative_to(RADICE.parent)}: {len(M['attrazioni'])} attrazioni, {len(letture)} fonti" + (f", {len(cambi)} cambi" if cambi else ""))
    if a_mano:
        print("[DA LEGGERE A MANO] fonti non lette oggi (dati e data dell'ultima lettura buona):\n  " + "\n  ".join(a_mano))
        sys.exit(1)


if __name__ == "__main__":
    if "--testo" in sys.argv:
        fid = sys.argv[sys.argv.index("--testo") + 1]
        f_cache = file_cache(fid)
        if not f_cache.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            f_cache.write_bytes(leggi(FONTI[fid]["url"])[2])
        print(testo_fonte(f_cache.read_bytes()))
        sys.exit(0)
    if "--domanda" in sys.argv:
        domanda(tutte="--tutte" in sys.argv)
        if "--solo-domanda" in sys.argv:
            sys.exit(0)
    main()
