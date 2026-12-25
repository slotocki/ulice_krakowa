# Punkty reprezentatywne 150 landmarków

`positions.json` zawiera propozycję decyzji dla każdego rekordu: `keep` (99), `move` (43), `unresolved` (8). Plik jest dowodem i propozycją; nie zmienia danych głównych.

**Reguła.** `keep`, gdy dotychczasowy punkt leży w/na obiekcie właściwego typu albo do 100 m od niego; inaczej `move` do punktu wewnątrz poligonu (mosty: na obiekcie, Zakrzówek: na pomoście). `unresolved` zachowuje stary punkt (`new = null`), a ewentualnego kandydata podaje tylko tekst `reason`.

**Źródła** (kopie w `cache/`, pobrane 2026-12-24): OpenStreetMap (Overpass), MSIP Kraków (osie nazw, punkty adresowe, zieleń ZZM, plany miejscowe), jednostki SIM i granice dzielnic z wcześniejszych paczek S06, Wikidata i pl.wikipedia.

**Ograniczenia**
- 10 osiedli nie ma poligonu w OSM (tabela `NODE` w `decide.py`); ich `keep` opiera się na punkcie OSM, z którego stary punkt mógł pochodzić, więc to nie jest niezależne potwierdzenie. Jednostka SIM lub plan potwierdza tylko rejon.
- Dawne wsie i większe osiedla sprawdzono względem jednostek SIM, które są szersze niż zabudowa.
- Dla Woli Duchackiej Wschód/Zachód nowy punkt pochodzi z pl.wikipedia; leży w jednostce SIM i obszarze właściwego planu miejscowego.
- Etykiety dzielnic nie były zmieniane. Rozbieżności po zmianach: 17 (wcześniej 22), głównie mosty na granicy dzielnic i rekordy `unresolved`.
- Odległości liczone są w lokalnym układzie metrycznym (błąd poniżej ok. 0,5%).

**Odtworzenie:** `python decide.py`, potem `python verify.py` (offline). `fetch_*.py` pobierały dane; `cache/osm_water_tram.json` i `cache/msip_mpzp.json` pobrano zapytaniami jednorazowymi.
