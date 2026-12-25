# Oderwane fragmenty ulic i błędne typy nazw

Stan: 2026-12-24. To propozycje do przeglądu; rejestr i mapa nie zostały zmienione.

## Wynik

- `fragments.json`: 47 ulic, 102 grupy: 71 keep, 28 remove, 3 unresolved. Nową geometrię ma 24 ulice.
- `display_names.json`: 108 rekordów. W 31 zmienia się nazwa polska (czasem tylko wielkość litery lub skrót), w pozostałych tylko EN/DE albo typ.

## Metoda A (fragmenty)

1. Wejście: zamrożony `krakow_streets.geojson` z S03. Dwa odcinki są w jednej grupie, gdy dzieli je najwyżej 400 m (EPSG:2180).
2. Część główna to najdłuższa grupa zgodna z osią MSIP o tej samej nazwie. Bez osi MSIP: najdłuższa grupa.
3. keep: oś MSIP tej nazwy leży do 15 m od grupy i pokrywa co najmniej 35% jej długości (bufor 30 m).
4. remove: brak osi MSIP tej nazwy przy grupie i jeden z dowodów:
   - ulica w OSM biegnie dalej w sąsiedniej miejscowości (admin_level 7 i 8), zwykle z adresami tej miejscowości (24 grupy);
   - OSM pokazuje inny obiekt o podobnej nazwie (4 grupy).
5. Przypadki spoza reguł rozstrzygnięto ręcznie; są w `RULES` w `build_fragments.py`.
6. Długość i udziały dzielnic liczy jądro S06 (`gis_audit.py`, granice MSIP z r02, bez scalania odcinków). Dla wszystkich 47 ulic odtworzyło ono wartości z `results.jsonl`. `share` odnosi się do całej długości; `district_id` jest tekstem, jak w S06.
7. `distance_m` to odległość od części głównej, `point` to środek najdłuższego odcinka grupy.

## Do sprawdzenia przed wdrożeniem

- **lipowa**: usuwane fragmenty (556 i 165 m) są dłuższe od pozostającej części (320 m). Leżą w granicach Krakowa, ale to ulica Lipowa z Wieliczki. MSIP nie ma tam Lipowej, a jej oś, adresy i opis rekordu wskazują Zabłocie.
- **wawelska**: zostaje ulica w Nowej Hucie (oś i adresy MSIP). Opis rekordu dotyczy usuwanej „Alei Wawelskiej” na kampusie UJ, więc wymaga poprawy.
- **jana_pawla_ii**: rekord to aleja w Czyżynach i Nowej Hucie, a opis mówi o placu przed Dworcem Głównym. Opis wymaga poprawy.
- **glowna**: zostaje aleja Nowego Cmentarza Podgórskiego; usunięto aleje cmentarzy Rakowickiego i Białoprądnickiego.
- **rusiecka** (197 m) i **lipska** (98 m): zachowane mimo braku osi MSIP przy fragmencie. Rusiecka na podstawie OSM, Lipska na podstawie pobliskich adresów MSIP i OSM.

## Nierozstrzygnięte (bez zmian)

- **junacka**, 87 m: nazwa tylko w OSM; najbliższe adresy MSIP to Zakamycze i Chełmska.
- **karasiowka**, 515 m: nazwa tylko w OSM; przebieg nie zgadza się w pełni z uchwałą LII/502/04.
- **ojca_eugeniusza_krajewskiego**, 81 m: nazwa tylko w OSM; uchwała LXXIV/957/09 opisuje część główną.

## Metoda B (nazwy)

Przejrzano wszystkie 2763 `full_name` w PL, EN i DE i porównano typ z wykazem ulic MSIP, uchwałami i OSM. W MSIP nazwa bez słowa typu oznacza ulicę.

- `name` jest bez słowa typu, `prefix` to typ, `full_name` to tekst do pokazania.
- EN i DE: osoby w mianowniku, zwroty opisowe przetłumaczone, przymiotniki i nazwy miejsc po polsku. To tłumaczenia redakcyjne, nie nazwy urzędowe.
- Ronda, place i rynki miały w EN/DE „Street” i „-Straße”; stąd większość poprawek.

Bez zmian mimo podejrzeń:

- **osiedle**, **zaulek**: to ulice o nazwach własnych „Osiedle” i „Zaułek”. MSIP ma ich osie i adresy („Kraków, Osiedle 4b”), zapisane tak jak np. „Szlak 16”.
- **turzymy_marii**: MSIP zna tylko „Plac Marii Turzymy”, 136 m od geometrii, która leży na ul. Kontryma. Nie wiadomo, który obiekt rekord ma oznaczać.
- **krakowiakow**: MSIP ma tylko „Osiedle Krakowiaków” w innym miejscu; rekord to 47 m drogi przy zachodniej granicy miasta.

Niepewne:

- **autostrada_ms_agh**, **pasaz_fi**, **trasa_lagiewnicka**, **mlynskie**, dziedzińce wawelskie, alejki, **amfiteatr**, **teren_do_jazdy_konnej**, **wielkie_kolo** i park przy ul. Jahody mają potwierdzenie tylko w OSM.
- **wielkie_kolo**: OSM opisuje betonowy krąg po karuzeli, a etymologia w rekordzie mówi o zakolu Wisły.

## Poza zakresem: rekordy, które mogą być w całości skrawkami

19 rekordów krótszych niż 150 m, do 30 m od granicy miasta i bez osi MSIP tej nazwy w pobliżu. Nie sprawdzano ich pojedynczo:
b3, do_cegielni, jarzebinowa, krakowiakow, krzyszkowicka, krzyzowa, mirkowki, na_lotnisko, nad_jarem, ochota, pieciu_stawow, podlesna, poludniowa, profesora_adama_rozanskiego, sloneczna, sympatyczna, trzecia_gora, wiarusa, wolbromska.

Osobno: **do_zamku** ma tylko 1 m geometrii.

## Źródła i odtworzenie

`cache/` zawiera odpowiedzi pobrane 2026-12-24 z MSIP (`Obserwatorium/Adresy_Ulice`, warstwy 0 i 1) i Overpass API (OSM, ODbL). Data i adres są w polach `accessed_at` i `source_url`; w `msip_near_groups.json` data jest przy każdym wpisie. Treść uchwał odczytano z `../bip/text`.

Kolejność: `fetch_msip.py`, `fetch_a.py`, `fetch_near.py`, `fetch_b.py`, `fetch_b2.py`, `build_fragments.py`, `build_names.py`. Pliki obecne w `cache/` nie są pobierane ponownie. Potrzebne `PYTHONUTF8=1`.
