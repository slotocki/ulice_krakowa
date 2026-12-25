# Krytyczny przegląd planu sanityzacji i merytoryki

Data: 2026-10-06. Przedmiot: `PLAN_SANITYZACJI_I_MERYTORYKI.md`.

## Ocena

Pierwotny plan trafnie rozpoznawał problemy z patronami, chronologią, źródłami, tłumaczeniami i lokalizacją. Nie nadawał się jednak do bezpośredniego zlecenia agentom: część automatów usuwała potencjalnie prawidłowe dane, testy nagradzały wypełnienie pól zamiast rzetelności, a niezależne fazy miały nadpisywać te same pliki. Brakowało kontroli samego korpusu „źródeł historycznych”, bezpieczeństwa renderowania, migracji kompatybilnej z UI i procedury integracji.

Wersja po przeglądzie jest specyfikacją prac etapowych, a nie deklaracją zweryfikowania historii Krakowa. Status wykonania wszystkich nowych etapów pozostaje `not_started`.

## Co potwierdzono lokalnie

Wyniki można odtworzyć skryptem [audit_plan_baseline.py](../../scripts/audit_plan_baseline.py). Pełny zapis z hashami obu GeoJSON: [sanityzacja_baseline_2026-10-06.json](sanityzacja_baseline_2026-10-06.json).

| Sygnał | Wynik | Interpretacja |
| --- | ---: | --- |
| Rekordy ulic | 2763 | Stan wejściowy, nie docelowa liczba po rozstrzygnięciu duplikatów |
| Rekordy landmarków | 150 | Dokumentacja audytu deklaruje 151 |
| Suma rekordów w obu zbiorach | 2913 | Suma techniczna; nie liczba odrębnych obiektów miejskich |
| Wspólne `properties.id` między zbiorami | 6 | Niejednoznaczne odnośniki; `selectStreetById` najpierw przeszukuje ulice |
| Ulice bez `year` | 1179 | UI zastępuje brak danych etykietą „Średniowiecze” |
| Rok ulicy równy `patron.birth_year` | 152 | Kandydaci do sprawdzenia; sama równość nie dowodzi błędu |
| Patroni w ulicach | 1046 | Nie zgadza się z deklaracją 994 patronów w całym indeksie audytu |
| Ogólne lub puste role patronów | 547 | Nie można naprawić ich wiarygodnie samą długością tekstu |
| Niemieckie opisy z wykrytymi formułkami | 2753 | Skan markerów, nie ocena wszystkich tłumaczeń |
| Angielskie opisy z wykrytymi formułkami | 1717 | Skan markerów, nie dowód błędu w każdym opisie |
| Dzielnica ulicy równa ogólnemu „Kraków” | 2753 | Potrzebny model ulic przecinających kilka dzielnic |
| Zapisana długość ulicy poniżej 15 m | 16 | Próg do przeglądu, nie podstawa automatycznego usunięcia |
| Ulice z `resolution.has_resolution` | 2 | Obecność flagi nie stanowi weryfikacji aktu |
| Rekordy cache BIP | 224 | 170 ma `street` i `street_key`; 143 ma tekst uzasadnienia |
| Ulice z odwołaniem do Supranowicz | 610 | 65 ma wzmiankę o stronie w nazwie źródła lub opisie; to nie sprawdzenie paginacji |
| Źródła będące stroną główną | 196 ulic + 13 landmarków | Link nie identyfikuje dokumentu popierającego twierdzenie |

Liczby opisują bieżące pliki robocze, w tym istniejące zmiany użytkownika. Inwentaryzacja nie sprawdzała historycznej prawdziwości wszystkich opisów, jakości geometrii ani poprawności licencji każdego obrazu.

## Błędy wymagające zmiany założeń

| Problem pierwotnego planu | Dlaczego jest istotny | Rozstrzygnięcie w poprawionym planie |
| --- | --- | --- |
| Zakaz ról sportowych, muzycznych i politycznych | Zawód lub afiliacja nie rozstrzyga, czy to właściwy patron; istnieją prawidłowe upamiętnienia takich osób | Sprawdzanie konkretnej tożsamości i dowodu nadania nazwy; słowa kluczowe tylko kierują do przeglądu |
| Korekty konkretnych osób podane bez źródła | Agent może potraktować sugestię z planu jako zweryfikowaną odpowiedź | Przypadki kontrolne są zadaniami badawczymi; poprawkę dopuszcza dopiero dowód i odbiór |
| Przykład Kościuszki z konkretnymi latami i stronami | Przykład zawiera sprzeczność między rokiem 1257 a cytatem z 1365 i może być skopiowany do bazy | Schemat pokazano bez niepotwierdzonych danych historycznych |
| Identyfikator oparty na nazwie i dzielnicy | Zmienia się po poprawieniu nazwy lub spatial join; ulica może przebiegać przez kilka dzielnic | Stały klucz encji i rejestr aliasów; dzielnice jako osobna relacja |
| Rozdział typów wyłącznie po geometrii | Mosty i bulwary bywają liniami, plac może być poligonem | Typ obiektu wynika z identyfikacji, a geometria ma osobny kontrakt |
| JBC `145274/129211` jako skan Tomkowicza | Lokalne metadane DRK 1912 używają tego samego adresu; plan nie wykazuje tożsamości publikacji | Weryfikacja tytułu, rocznika, wydania i stron przed użyciem URL |
| Wszystkie nazwy po 1995 bez Supranowicz | Starsza monografia może prawidłowo wspierać historię drogi sprzed późniejszego przemianowania | Sprawdzanie zakresu konkretnego twierdzenia, nie usuwanie całego przypisu |
| Automatyczny join BIP po uproszczonej nazwie | Łączy park, ulicę, rondo, projekty i inne akty o podobnym tytule | Kandydaci do dopasowania; osobne dowody przedmiotu aktu i tożsamości obiektu |
| Co najmniej 170 aktywnych uchwał, każda z uzasadnieniem | Cache nie dowodzi takiej liczby prawidłowych powiązań ani kompletności uzasadnień | Rozliczenie wszystkich kandydatów; brak uzasadnienia nie jest powodem do jego wygenerowania |
| Co najmniej 160 ulic Tomkowicza i po dwie dawne nazwy | Kwoty zachęcają do przypisywania źródła i nazw bez dowodu | Pokrycie ustalane na podstawie faktycznego korpusu; każda dawna nazwa ma odrębny dowód |
| Jeden punkt i jedna dzielnica dla całej ulicy | Pomija przebieg przez kilka dzielnic i przypadki na granicy | Przecięcia geometrii i udziały długości/powierzchni; jawne przypadki graniczne |
| Kasowanie odcinków poniżej 15 m | Może usunąć prawidłowy fragment drogi w Krakowie | Indywidualna decyzja z porównaniem geometrii przed i po |
| QA dopiero w fazie 9 | Błędy mogą skumulować się przed odbiorem | Brama wejścia i odbioru dla każdego zadania i każdej partii |
| Jedna kopia `.bak` i wiele skryptów piszących master | Kolejny skrypt nadpisze kopię i skasuje poprawki poprzednika | Niezmienny snapshot, paczki poprawek, jeden integrator, deterministyczny build |

## Dodatkowe problemy ujawnione w kodzie i danych

1. `05_merge_all_data.py` wpisuje rok urodzenia patrona do `properties.year`, tworzy zastępcze biogramy i dodaje domyślne źródło Supranowicz. `09_clean_resolutions_and_notes.py` zastępuje odrzucone źródło BIP źródłem RCIN bez nowego dowodu. Sam audyt nie wystarczy, jeśli te mechanizmy nadal będą działały.
2. `08_sync_batches_to_geojson.py` dobiera rekordy po nazwie pozbawionej typu, zachowuje tylko pierwsze znalezione źródło i przypisuje umowne lata pojęciom „dawniej” i „średniowiecze”. Tabela Markdown i pole `[x]` nie mogą być źródłem prawdy dla mastera.
3. Cache Supranowicz dla hasła „Abrahama” opisuje nadanie nazwy w 1928 r., ale pole `first_attestation_year` ma 1942, a cytat dotyczy zniszczenia cmentarza. Jest to wewnętrznie widoczny błąd interpretacji ekstrakcji, nie nowa weryfikacja książki.
4. `drk_1880`, `podgorze_1917` i `drk_1926_1933` wskazują PDF oznaczony w nazwie jako rocznik 1912. Inne pola `pdf_url` wskazują strony główne. W siedmiu wpisach `debates.quote` w tych korpusach nie ma `page_printed`. Te treści wymagają sprawdzenia oryginału; nie można już traktować ich jako dowodu dla dalszych poprawek.
5. `js/app.js`, `js/sources_hub.js`, `js/drk_page.js` i część wyników historycznych w `js/search.js` interpolują dane do HTML lub atrybutów. Plan nie zawierał reguł bezpiecznego tekstu, URL ani usunięcia dynamicznego `onclick`.
6. CDN Wikimedia nie zastępuje informacji o autorze i licencji. Warunki ponownego użycia należy sprawdzać dla konkretnego pliku; opisuje to [Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons%3AREUSE).

## Weryfikacja wykonana podczas przeglądu

- Inwentaryzacja obu GeoJSON i ośmiu korpusów: zakończona, dane wejściowe niezmienione przez skrypt.
- `python -m unittest scripts.test_etap4_verification`: 6 testów, 1 niepowodzenie — brak `literal_meaning.de` dla jednego z pierwszych sprawdzanych rekordów. Pięć zaliczonych testów nie potwierdza poprawności historycznej danych.
- `python scripts/pipeline/06_validate_dataset.py`: nie uruchomił walidacji, ponieważ brakuje `shapely`. Biblioteki tej nie deklaruje obecne `scripts/requirements.txt`.
- Próba otwarcia źródeł JBC i BIP przez narzędzie WWW nie dała dostępu do stron. Nie potwierdzono tytułu skanu, treści uchwał ani paginacji. Te punkty pozostają w zadaniach etapu źródłowego.
- Oficjalna strona [GUS: pliki pełne TERYT](https://eteryt.stat.gov.pl/eTeryt/rejestr_teryt/udostepnianie_danych/baza_teryt/uzytkownicy_indywidualni/pobieranie/pliki_pelne.aspx) udostępnia ULIC i wybór stanu danych. Plan wymaga zapisu wersji użytego rejestru; samo wskazanie GUS nie potwierdza pochodzenia nazwy.

## Wynik przeglądu

Plan przebudowano w tym samym pliku. Dodano etap zerowy, pilotaż, kontrakt dowodów, migrację, oddzielne zadania agentów i integratora, bezpieczne publikowanie, pełny rejestr decyzji oraz weryfikację korpusów. Zachowano pierwotne obszary prac, ale usunięto reguły prowadzące do arbitralnej zmiany faktów i liczebności.

Pierwszym zadaniem wdrożeniowym jest **S00**, a pierwszą szybką poprawką produktu **S01**. W tym przeglądzie nie rozpoczęto migracji ani naprawy danych produkcyjnych.
