# Plan sanityzacji i naprawy merytoryki Cracoscope

**Wersja:** 3.0, aktualizacja 2026-12-25: praca na Claude Haiku i Claude Opus oraz zmienione warunki formalne ([sekcja 10](#10-zmienione-warunki-formalne-wersja-30)). Tam, gdzie sekcje 3–9 mówią co innego, pierwszeństwo ma sekcja 10. **Stan prac:** [zapis zakończenia](docs/audits/coordination/zakonczenie_2026-12-24.md) i [bramki](docs/audits/releases/). Gotowy plan nie jest odbiorem etapu.

Ten dokument jest specyfikacją naprawy danych, pipeline i sposobu ich prezentowania. Fakty historyczne zawarte w starszych planach, cache, tabelach audytu i opisach aplikacji są materiałem do sprawdzenia, nie dowodem. Nie wolno kopiować sugerowanych dat, biogramów, cytatów i paginacji do mastera bez weryfikacji.

Dokumenty powiązane:

- [Gotowe prompty dla agentów i instrukcja przekazywania zadań](PROMPTY_SANITYZACJI_I_MERYTORYKI.md).
- [Zlecenia po S00 do wklejenia i zależności prac równoległych](PROMPTY_DO_WKLEJENIA_SANITYZACJA.md).
- [Prompty recenzentów każdego etapu i odbiorów końcowych](PROMPTY_RECENZENTOW_SANITYZACJA.md).
- [Automatyczny koordynator — uruchamianie modeli i odbiorów](AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md).
- [Dobór modeli do etapów, recenzji i eskalacji](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md).
- [Krytyczna ocena pierwotnego planu](docs/audits/PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md).
- [Stan wejściowy i sygnały jakości](docs/audits/sanityzacja_baseline_2026-10-06.json).
- [Archiwum planu przed przeglądem](docs/audits/PLAN_SANITYZACJI_I_MERYTORYKI_przed_przegladem.md).
- [Dotychczasowa specyfikacja pipeline](docs/PIPELINE_AGENT_SPEC.md) opisuje rozwiązanie historyczne. Przy pracach nad sanityzacją obowiązuje niniejszy plan; jego reguły zastępują sprzeczne stare wymagania, np. sztywną liczbę 2763 rekordów i domyślne przypisy.

## 1. Wynik, do którego dążymy

Każdy publicznie prezentowany fakt ma sprawdzalny dowód odnoszący się do właściwego obiektu i okresu. Brak ustalenia jest poprawnym stanem danych. Aplikacja nie dopowiada dat, tożsamości patrona, powodów nadania nazwy, dawnych nazw ani treści urzędowych. Ponowne uruchomienie pipeline nie przywraca odrzuconych danych.

Naprawa obejmuje:

1. Ulice, aleje, place, ronda i pozostałe obiekty z `data/krakow_streets.geojson`.
2. Parki, osiedla, bulwary, mosty i inne obiekty z `data/krakow_landmarks.geojson` oraz ich wejścia, m.in. `krakow_additional_landmarks.json`.
3. Osiem korpusów w `data/sources/`, katalog, cytaty, debaty, powiązania historyczne i strony `sources.html` oraz `drk1912.html`.
4. Cache patronów, etymologii, monografii i BIP oraz skrypty mogące je ponownie wstrzyknąć.
5. Nazwy, biogramy, daty, historię nazewniczą, źródła, portrety, tłumaczenia, dzielnice i geometrię.
6. Bezpieczne renderowanie i rzetelne etykiety w całym UI. `krakow_expansions.json` i inne prezentowane treści historyczne trafiają do rejestru twierdzeń; ich renderowanie także podlega S01.

Nie jest celem wymuszenie niepustego biogramu, dwóch dawnych nazw, portretu dla każdej osoby ani arbitralnej liczby uchwał. Nowych obiektów nie dodajemy dla osiągnięcia wskaźnika pokrycia. Publikacja kolejnego wydania jest osobnym krokiem po odebraniu konkretnego artefaktu.

### Stan wejściowy

Inwentaryzacja lokalna wykazała 2763 rekordy ulic i 150 landmarków, sześć wspólnych `id` między zbiorami, 1179 braków `year`, 547 ogólnych ról patronów i 152 zgodności `year` z rokiem urodzenia patrona. Cache BIP ma 224 wpisy, z czego 170 z dopasowaną nazwą, a 143 z tekstem uzasadnienia. Kilka korpusów różnych epok wskazuje ten sam PDF opisany jako rocznik 1912. Wszystkie te liczby opisują wejście, a nie cele odbioru. Markery błędów wskazują kandydatów do kontroli.

### Zachowanie parków, osiedli i pozostałych obiektów

Kontrola bieżącego wejścia 2026-10-07 potwierdza 150 rekordów landmarków: grupy `estates` — 77, `parks` — 48 i `bridges` — 25. Odpowiednie wejścia w `krakow_additional_landmarks.json` mają 77 osiedli, 48 parków/bulwarów/terenów zielonych oraz 25 mostów/kładek. W obu plikach jest po 150 unikalnych ID i ich zbiory są zgodne; szczegółową zgodność treści/powiązań trzeba odebrać w migracji. To dwa powiązane poziomy danych, nie 300 odrębnych obiektów do automatycznego dodania. Wszystkie obecne geometrie landmarków to `Point`.

S00 utrwala imienny manifest obu GeoJSON i wejść dodatkowych, z identyfikatorami, grupą, nazwą, współrzędnymi i hashami. S02/S03 oraz każdy build S08 rozliczają każdą pozycję przed i po: zachowana, jawnie zmieniona lub objęta niezależnie odebraną decyzją merge/split/delete/przeniesienia. Porównanie samych liczebności nie wystarcza — zniknięcie jednego parku nie może zostać ukryte dodaniem innego rekordu. Brak źródła lub niepotwierdzony opis nie usuwa obiektu z mapy; informacja o stanie wiedzy pozostaje jawna.

Punktowa reprezentacja parku, osiedla lub mostu jest poprawnym sposobem naniesienia obiektu. Nie wymaga długości ulicy ani powierzchni i nie jest usuwana za brak poligonu lub linii. Przynależność punktu do dzielnicy nie dowodzi granic całego osiedla; rzeczywisty zasięg wymaga odrębnego źródła. Zachowujemy zgodność `is_landmark`, `landmark_group`, nazw, danych dodatkowych i dawnych linków albo ich odebrany odpowiednik w nowym kontrakcie.

Przed publikacją każdy bieżący obiekt z obu zbiorów ma indywidualny audyt i kontrolę obecności w mapie, wyszukiwaniu, filtrach grup i panelu szczegółów PL/EN/DE. Ulice i landmarki mają osobne przydziały oraz liczniki pokrycia. Bramy G-RETENTION i G-AUDIT-ALL obejmują oba zbiory.

## 2. Reguły obowiązujące wszystkie zadania

### Dowód i rzetelność

- Identyfikacja patrona wymaga dowodu, **kogo upamiętnia ten obiekt**. Zbieżność imienia, nazwiska, QID lub pierwszy wynik wyszukiwania nie wystarcza.
- Zawód, działalność artystyczna, sportowa lub polityczna nie jest zakazana. Słowa kluczowe mogą wykrywać podejrzane dopasowania, ale nie rozstrzygają prawdy.
- Rozróżniamy bezpośrednie upamiętnienie osoby od nazwy pochodzącej od kościoła, miejscowości, zawodu, legendy, postaci literackiej, rodziny lub wydarzenia. Nie zamieniamy każdego pośredniego skojarzenia z osobą w patrona.
- Typ obiektu nie wynika z typu geometrii. Most może być linią; plac poligonem. Typ rozstrzygamy na podstawie rejestru i dokumentów dotyczących obiektu.
- Każde źródło podpiera określone twierdzenie. Biografia osoby nie jest dowodem nadania nazwy ulicy; ULIC nie jest dowodem etymologii; uchwała o parku nie jest uchwałą o ulicy.
- Rok urodzenia, budowy, pierwszego poświadczenia, nadania nazwy, uchwalenia, ogłoszenia i wejścia w życie są oddzielnymi faktami.
- Daty nieprecyzyjne pozostają nieprecyzyjne. „XIV wiek” nie staje się 1350, „dawniej” nie staje się 1890, a wzmianka o lokacji miasta nie datuje automatycznie ulicy na 1257.
- Cytat jest dosłownym, sprawdzonym fragmentem oryginału. Parafraza ma odrębne oznaczenie. Tłumaczenie cytatu nie jest jego oryginalną treścią. Nie odtwarzamy wypowiedzi radnych na podstawie kontekstu epoki.
- Źródła niedostępne lub sprzeczne prowadzą do statusu `unresolved` lub `disputed`. Nie zastępujemy ich automatycznie inną książką, główną stroną instytucji ani wygenerowaną treścią.

### Praca na danych

- Do czasu utworzenia bezpiecznego builda nie uruchamiamy skryptów przepisujących master. Są wejściem do przeglądu, a nie zalecanym sposobem wdrażania tego planu.
- Agenci badawczy zapisują paczki propozycji w swoim zakresie. Tylko integrator stosuje odebrane paczki i zapisuje wspólne zbiory wynikowe.
- Nie używamy tekstowych tabel Markdown jako kanonicznego wejścia do mastera. `docs/audit_batches/` i jego indeks stają się raportami generowanymi z decyzji i dowodów.
- Snapshoty nie są nadpisywane. Każda zmiana ma identyfikator zadania, stan przed, stan po, uzasadnienie, autora, odbiór oraz hashe wejść.
- Skrypty są wznawialne i deterministyczne. Drugie wykonanie na tych samych wejściach daje ten sam wynik; już zastosowana paczka nie wykonuje się ponownie.
- Zmiana nazwy, typu, dzielnicy lub zbioru nie zmienia stałej tożsamości encji. Scalenie i podział wymagają mapy przekierowań i zachowania historii.
- Żadne dane nie znikają wyłącznie z powodu długości, braku portretu, braku EN/DE albo niskiej jakości źródła. Materiał odrzucony pozostaje w archiwum audytu, nie w opisie publicznym.

### Bezpieczna prezentacja

- Tekst z danych i OCR trafia do `textContent` lub do jednego przetestowanego mechanizmu escapowania. Dane nie mogą tworzyć HTML, handlerów zdarzeń ani kodu JS.
- URL jest parsowany i sprawdzany w swoim kontekście. Dopuszczamy HTTPS dla źródeł zewnętrznych oraz jawnie dozwolone lokalne ścieżki czytników. Blokujemy m.in. `javascript:`, `data:`, adresy z danymi logowania i podszywające się hosty. Dla portretów obowiązuje osobna lista hostów.
- Bezpieczny URL nie oznacza prawidłowego źródła. Weryfikacja treści i tożsamości dokumentu jest osobnym odbiorem.
- `innerHTML` może zawierać stałe szablony; każda zmienna musi mieć właściwą ochronę dla tekstu lub atrybutu. Dynamiczne `onclick` zastępujemy `addEventListener`.
- Brak daty wyświetla „Data nieustalona” w PL/EN/DE. „Nie znaleziono aktu” nie jest komunikatem „Akt nie istnieje”. Stare twierdzenia bez dowodu nie otrzymują etykiety „Zweryfikowano”.
- Licencję i wymagane oznaczenia sprawdzamy dla każdego obrazu. URL do CDN i `?width=360` nie zastępują autora, strony pliku i informacji o licencji. [Zasady Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons%3AREUSE).

## 3. Model dowodów i kontrakt danych

Poniższe ścieżki i struktury są wymaganiami **do utworzenia w S02**. Nie należy zakładać, że istnieją już w repozytorium. Utrzymujemy mały GeoJSON dla aplikacji i oddzielny, wersjonowany rejestr ustaleń; nie powielamy całych dokumentów w każdym rekordzie.

| Artefakt docelowy | Zawartość | Właściciel zapisu |
| --- | --- | --- |
| `data/curation/entities.json` | Stałe `entity_key`, istniejące ID, aliasy, typy, relacje, przekierowania | Integrator |
| `data/curation/sources.json` | Identyfikacja wydania/dokumentu, URL, wersja, prawa użycia, stan dostępu | Integrator, na podstawie paczek źródłowych |
| `data/curation/claims.jsonl` | Atomowe twierdzenia i ich dowody, w tym odrzucone i nierozstrzygnięte | Integrator |
| `data/curation/tasks.json` | Zakresy zadań, przydziały, zależności, statusy i hashe bazowe | Koordynator |
| `data/curation/patches/<task_id>/` | Propozycje zmian, dowody, raport i odbiór jednej paczki | Przydzielony agent, potem recenzent |
| `docs/audits/releases/<release_id>/` | Snapshot manifestu, raporty QA, decyzje i instrukcja rollbacku | Integrator |
| `docs/audits/full/<audit_cycle_id>/scope_manifest.json`, `coverage.json` | Pełny zakres obu zbiorów, osobne przydziały ulic/landmarków i aktualność indywidualnych odbiorów | Koordynator |
| `docs/audits/full/<audit_cycle_id>/batches/<batch_id>/<audit_revision>/` | Manifest partii, wyniki, błędy, postęp, indywidualne karty i odrębna recenzja | Audytor, potem niezależny recenzent |
| `data/published_sources.json` | Lekki indeks źródeł i informacji o obrazach dla UI | Build |

### 3.1. Tożsamość obiektu

`entity_key` jest niezmiennym kluczem przydzielonym w rejestrze, np. `krk:000001`. Nie koduje dzielnicy, zmiennej nazwy ani typu. Istniejące `properties.id` zachowujemy jako identyfikator kompatybilności. Powiązanie wejściowe ma zakres zbioru: `streets:<id>` lub `landmarks:<id>`.

Dwa rekordy o tym samym `id` mogą być różnymi obiektami albo dwiema reprezentacjami tego samego obiektu. Przed scaleniem trzeba to rozstrzygnąć. Rejestr przechowuje `aliases`, `legacy_refs`, `merged_into` oraz relacje `same_entity`, `part_of`, `successor_of` tylko po odbiorze dowodów. Podział encji zachowuje odnośnik do encji wyjściowej.

Nowe linki mogą używać `?entity=<entity_key>`. Dotychczasowe `?street=<id>` pozostają obsługiwane przez mapę kompatybilności. Jeśli dawny link jest niejednoznaczny, zachowujemy dotychczasowy wybór i umożliwiamy jawny wybór drugiego obiektu; nie przepinamy go po cichu.

### 3.2. Twierdzenia i statusy

Twierdzenie zawiera co najmniej: `claim_id`, `entity_key` lub `source_id` dla metadanych dokumentu, `claim_type`, `value`, `evidence[]`, `status`, `review`. Dowód zawiera `source_id`, lokalizator, krótki fragment lub wierną parafrazę, sposób uzyskania i datę odczytu. Dowód negatywny odnotowuje sprawdzone dokumenty i zakres wyszukiwania.

| Status twierdzenia | Znaczenie | Publikacja |
| --- | --- | --- |
| `unreviewed` | Materiał odziedziczony lub propozycja bez odbioru | Nie jako potwierdzony fakt |
| `verified` | Dowód obejmuje dokładnie twierdzenie; recenzent go sprawdził | Tak |
| `uncertain` | Źródło samo zastrzega niepewność; recenzent zaakceptował ostrożną formę | Tak, z zachowaniem zastrzeżenia |
| `disputed` | Wiarygodne źródła dają sprzeczne ustalenia | Tylko zaakceptowany opis rozbieżności |
| `unresolved` | Przeprowadzono kontrolę, ale brak wystarczającego ustalenia | Komunikat braku ustalenia |
| `rejected` | Błędne przypisanie lub twierdzenie odrzucone z uzasadnieniem | Nie |

Wartość `confidence` z wyszukiwarki/OCR jest pomocnicza i nie zmienia statusu. Dwie kopie tej samej informacji nie są niezależnymi źródłami. Recenzent nie może zatwierdzać własnej propozycji; musi odczytać wskazany dokument, a nie wyłącznie streszczenie poprzedniego agenta.

### 3.3. Chronologia

Kanoniczna historia ma listę zdarzeń: `object_created`, `name_attested`, `name_assigned`, `name_changed`, `act_adopted`, `act_published`, `act_effective`, `geometry_changed`. Każde zdarzenie wskazuje `claim_id`, nazwę/obiekt, którego dotyczy, i datę:

```json
{
  "precision": "unknown",
  "start": null,
  "end": null,
  "original_label": null
}
```

Dozwolone precyzje: `day`, `year`, `range`, `circa`, `century`, `unknown`; ich walidację definiuje S02. Dokładny dzień zapisujemy jako ISO 8601, rok jako liczbę; zakres wymaga dwóch uporządkowanych granic. Oryginalną formę źródłową zachowujemy. Nie nadajemy liczbowego „środka” zakresu jako daty faktu.

`chronology.naming_year` i `earliest_attestation_year`, jeśli potrzebne jako pola pomocnicze, są wyprowadzane wyłącznie z odebranych zdarzeń o odpowiednim znaczeniu. Najstarsza wzmianka o drodze nie jest najstarszą wzmianką o jej dzisiejszej nazwie. Publiczny `year` pozostaje podczas migracji polem zgodności albo `null`; nie jest wejściem do ustalania nowej chronologii. Etykietę czasu generuje i18n, nie zapisany polski `display_metric`.

### 3.4. Patron, etymologia i źródła

- W rejestrze używamy `patronage.kind`: `person`, `multiple_people`, `family`, `fictional`, `collective`, `indirect`, `none`, `unknown`. Lista osób ma odrębne daty i dowody; nie przypisujemy rodzinie lat życia jednego członka.
- Publiczny `patron` powstaje tylko z odebranego ustalenia upamiętnienia. Dla nazw pośrednich informacja o osobie może stanowić część historii nazwy, bez udawania bezpośredniego patronatu. `null` i `unknown` w rejestrze mają różne znaczenia.
- Oddzielamy literalne znaczenie słowa od historycznego powodu nazwania. „Kwiatowa” pozwala objaśnić słowo, ale nie dowodzi, że na ulicy były ogrody.
- `sources[]` przechowuje wiele odwołań i zakresy twierdzeń. Pojedyncze `source` jest tylko polem zgodności generowanym z jednego rzeczywiście użytego źródła; nie nadpisuje pozostałych.
- Obrazy mają `file_page_url`, `author`, `license_id`, `license_url`, wymagany credit, informację o zmianach i dowód zgodności przedstawienia z patronem. Portret, rzeźba i fotografia grobu są różnymi rodzajami ilustracji; podpis odzwierciedla tę różnicę. Brak ilustracji jest dopuszczalny.

### 3.5. Akty i dokumenty

Rejestr aktów rozróżnia uchwałę przyjętą, projekt/druk, opinię, petycję, zmianę i uchylenie. Jeden akt może dotyczyć wielu encji, a encja wielu aktów. Zachowujemy relacje `amends`, `repeals`, `replaces` i zakres czasowy, jeśli zostały ustalone.

Nie wkładamy linku JBC w pole `bip_url`. W użyciu kanonicznym istnieją `document_url`, `pdf_url`, `document_kind`, `authority`, `number` i daty. `has_resolution` powstaje wyłącznie z odebranego powiązania z przyjętym aktem dotyczącym właściwej encji. Brak uzasadnienia oznacza brak dostępnego uzasadnienia, nie odrzucenie prawidłowo rozpoznanego aktu.

### 3.6. Dzielnice i geometria

Zapisujemy wszystkie współczesne `districts[]` z udziałem długości lub powierzchni i identyfikatorem warstwy granic. `primary_district` jest pomocniczym wyborem do UI. Historyczna numeracja dzielnic w dokumentach ma odrębne pola i nie zastępuje dzisiejszych dzielnic.

W GeoJSON pozostają współrzędne geograficzne. Pomiary i tolerancje wykonujemy w zapisanym w konfiguracji układzie metrycznym lub metodą geodezyjną. Punkt na granicy, obiekt na granicy, brak przecięcia i brak geometrii mają jawne statusy; nie są automatycznie przypisywane do najbliższej dzielnicy.

## 4. Dobór i kontrola źródeł

Nie ustanawiamy jednego autora jako zawsze nadrzędnego. Dobór zależy od twierdzenia i okresu.

| Pytanie | Właściwe materiały | Granica wnioskowania |
| --- | --- | --- |
| Jaka jest oficjalna nazwa i rodzaj obiektu? | Aktualny rejestr miejski/EMUiA, ULIC, właściwy akt | Nie dowodzi etymologii ani daty budowy |
| Kiedy nadano lub zmieniono nazwę? | Treść przyjętego aktu i załączniki, historyczne rejestry | Projekt i data publikacji nie zastępują daty przyjęcia/wejścia w życie |
| Skąd pochodzi nazwa? | Uzasadnienie, monografia z konkretnym hasłem/stroną, archiwalia | Hipoteza autora pozostaje hipotezą |
| Kim jest patron? | Ustalenie patronatu + PSB/iPSB, opracowanie instytucjonalne lub naukowe | Biogram homonima nie potwierdza patronatu |
| Jak przebiegał historyczny trakt? | Mapy z datą, archiwalia, monografie | Podobna nazwa nie dowodzi ciągłości geometrii |
| Gdzie leży dzisiejszy obiekt? | Geometria o znanym pochodzeniu + aktualne granice | Nie przypisuje historycznej lokalizacji bez dodatkowego dowodu |

Tomkowicz, Supranowicz i opracowania Nowej Huty pozostają ważnymi źródłami. Dostępność PSB, Encyklopedii Krakowa lub konkretnej monografii trzeba ustalić przed zaplanowaniem ekstrakcji; nie zakładamy istnienia publicznego API. Wikipedia/Wikidata mogą dostarczać kandydatów, QID i odnośników. W tym projekcie nie stanowią samodzielnej podstawy odbioru spornych faktów o nazewnictwie.

Przed ekstrakcją sprawdzamy tożsamość wydania: tytuł, autora/organ, rocznik, identyfikator publikacji i wydania, zakres stron. Dla skanu zapisujemy osobno stronę drukowaną i numer strony pliku, z jawną konwencją indeksowania. Nie zakładamy stałego przesunięcia między nimi dla całego tomu.

OCR i lokalne pliki `raw_sources` są narzędziami wyszukiwania. Weryfikacja wymaga dostępu do reprodukcji właściwej strony. Metadana „domena publiczna” nie dowodzi autentyczności tekstu. Prawa do konkretnego wydania i sposobu użycia sprawdzamy oddzielnie; określenie „open source” nie jest oznaczeniem praw do książki.

Źródło z 1995 r. może wspierać historię drogi sprzed późniejszego przemianowania. Nie może wspierać późniejszego wydarzenia, o którym nie zawiera informacji. Ta reguła działa na poziomie twierdzenia, nie całego obiektu.

Pobieranie źródeł ma cache, limit zapytań, timeout, retry z opóźnieniem, datę dostępu i zapis niepowodzenia. Nie uzależniamy planu od obchodzenia zabezpieczeń serwisów. Przy niedostępności odnotowujemy sprawdzone drogi dostępu i pozostawiamy ustalenie otwarte. Snapshot [ULIC z GUS](https://eteryt.stat.gov.pl/eTeryt/rejestr_teryt/udostepnianie_danych/baza_teryt/uzytkownicy_indywidualni/pobieranie/pliki_pelne.aspx) otrzymuje datę stanu i hash; identyfikator ulicy zachowujemy w kontekście miejscowości/gminy.

## 5. Etapy, zadania agentów i zależności

Każde zadanie ma odbieralny rezultat. Agenci nie wdrażają całej fazy na podstawie samego nagłówka — otrzymują pakiet z sekcji 6. Domyślnie jeden agent prowadzi jedno zadanie; prace równoległe wymagają rozłącznych zakresów w rejestrze.

```mermaid
flowchart TD
  S00["S00: snapshot, zakres, kolejka"] --> S01["S01: bezpieczne UI i brak fałszywych etykiet"]
  S00 --> S02["S02: kontrakt, dowody, paczki, build"]
  S01 --> S03["S03: pilotaż i migracja"]
  S02 --> S03
  S03 --> S04["S04: korpusy i źródła"]
  S04 --> S05["S05: tożsamość i merytoryka partiami"]
  S03 --> S06["S06: GIS i decyzje o geometrii"]
  S05 --> S07["S07: tłumaczenia odebranych treści"]
  S06 --> S07
  S04 --> S08["S08: integracja, staging i QA"]
  S07 --> S08
  S08 --> AUDIT["S08-AUDIT: każda ulica i każdy landmark, osobne partie"]
  AUDIT --> COVERAGE["Pełne i aktualne pokrycie audytem"]
  COVERAGE --> RELEASE["Odbiór wydania przed publikacją"]
```

S04 i S06 mogą pracować równolegle po S03. S05 może ruszyć dla paczki, której źródła odebrano w S04, bez czekania na cały korpus. S07 może ruszyć dla odebranej paczki S05/S06. Jednoczesna praca nad tym samym twierdzeniem, geometrią lub plikiem wspólnym wymaga rozdzielenia właścicieli i kolejności integracji.

Pełny audyt S08-AUDIT przebiega partiami już po integracji gotowego zakresu S05/S06/S07 w S08; nie czeka na zakończenie napraw całej bazy. Inne partie mogą być w trakcie opracowania. Przed publikacją sprawdzamy kompletność i aktualność wszystkich odebranych audytów dla końcowego kandydata. Partie naprawcze S05 i partie audytowe S08-AUDIT mają osobne rozmiary i rejestry — jedna partia audytu może obejmować kilka paczek naprawczych.

### S00 — Zamrożenie wejścia i przygotowanie pracy

**Właściciel:** koordynator/integrator. **Wejście:** bieżące repozytorium i ten plan. **Zapis:** manifest, rejestr zadań i raport bazowy, bez zmiany treści masterów.

Zadania:

1. Zapisać commit bazowy, `git status`, diff istniejących zmian, hashe plików danych i kodu. Zachować zmiany robocze użytkownika; nie wykonywać resetu ani włączać ich automatycznie do własnego commita.
2. Utworzyć niezmienny snapshot z manifestem plików i instrukcją odtworzenia. Hash samego HEAD nie odtwarza obecnych zmian roboczych.
3. Odtworzyć baseline skryptem `scripts/audit_plan_baseline.py`. Rozszerzyć inwentaryzację o typy pól, nieprawidłowy Unicode, źródła, odnośniki, języki, geometrię i wszystkie skrypty zapisujące master/cache.
   Utrwalić także imienny manifest zachowania ulic, wszystkich parków/osiedli/pozostałych landmarków i ich wejść dodatkowych; powiązania kandydackie nie są automatycznymi scaleniami.
4. Utworzyć kolejkę ryzyk: P0 — niebezpieczny HTML/URL, niepotwierdzone cytaty urzędowe i wyraźnie błędne powiązania; P1 — patroni, daty, tożsamość i źródła; P2 — tłumaczenia, kompletność i kosmetyka.
5. Oznaczyć stare raporty „100% zweryfikowano” jako archiwalne deklaracje poprzedniego procesu. Aktualny indeks pokazuje osobno liczby sprawdzonych, nierozstrzygniętych, spornych i niesprawdzonych ustaleń.
6. Przygotować środowisko powtarzalnej walidacji. Obecny walidator wymaga `shapely`, którego nie ma w `scripts/requirements.txt`; zadeklarować rzeczywiście używane zależności i sprawdzić wersje. Nie instalować całego stosu GIS bez potrzeby.

**Odbiór:** wejście można odtworzyć z hashami; lista plików dozwolonych i istniejących zmian jest jawna; kontrola nie przepisuje danych; braki środowiska są nazwane. Bazowe wyniki nie mają statusu weryfikacji historycznej.

### S01 — Bezpieczny renderer i szybkie ograniczenie błędnej prezentacji

**Właściciel:** agent frontend. **Wejście:** snapshot S00. **Dozwolone pliki:** `js/app.js`, `js/search.js`, `js/sources_hub.js`, `js/drk_page.js`, `js/i18n.js`, niezbędne HTML i wspólny moduł renderowania. Zmiany w istniejących plikach nakładać na zachowane zmiany użytkownika.

Zadania:

1. Usunąć fallback „Średniowiecze”; brak roku i nieznana chronologia dają neutralny komunikat we wszystkich językach. Nie usuwać prawidłowego słowa „średniowiecze” z odebranego opisu historycznego.
2. Zabezpieczyć wszystkie dynamiczne teksty, atrybuty, URL i identyfikatory, również historyczne wyniki wyszukiwania, katalog, debatę, rozwój miasta oraz linki do czytników. Usunąć interpolowane handlery `onclick`.
3. Dla zbiorów wskazanych w S00 ukryć niepotwierdzone dosłowne cytaty i linki udające konkretny PDF. Nie zmieniać cytatów w „parafrazy” bez sprawdzenia, czy sam sens wypowiedzi jest potwierdzony.
4. Przygotować adapter zgodności dla nowego kontraktu: stary rekord nie może powodować błędu JS ani otrzymywać statusu `verified` przez sam fakt istnienia pola.

**Odbiór:** sprawdzenie renderera na payloadach `<img onerror=...>`, znakach cudzysłowu w ID/URL, `javascript:`, adresie podszywającym się pod host i zwykłym polskim tekście; nic z danych nie wykonuje kodu. Sprawdzić mapę, drawer, wyszukiwanie, `sources.html`, `drk1912.html`, PL/EN/DE i odnośniki. Ustalone cytaty i neutralne komunikaty nie znikają wskutek globalnego regexu.

### S02 — Schemat, rejestr dowodów i bezpieczny build

**Właściciel:** agent pipeline. **Wejście:** S00 oraz kontrakt z sekcji 3. **Zapis:** nowe schematy i moduły, rejestry, testy; modyfikacje dawnych skryptów tylko w przydzielonym zakresie.

Zadania:

1. Utworzyć schematy JSON dla encji, źródeł, twierdzeń, dat i paczek. Przykłady schematu używają danych syntetycznych albo `null`, bez udawanej paginacji i „wzorcowych” historycznych odpowiedzi.
2. Utworzyć stały rejestr encji i mapę istniejących ID. Sześć kolizji między zbiorami otrzymuje sprawy do rozstrzygnięcia; nie wykonywać automatycznego merge.
3. Implementować walidację paczek: dozwolone operacje/pola, hashe bazowe, zgodność dowodów, decyzje recenzenta, konflikty i historię odrzuceń. Nieznany `entity_key` lub konflikt zatrzymuje paczkę.
4. Zbudować master ze snapshotu i odebranych poprawek do katalogu staging. Oddzielić pobieranie kandydatów, badanie, odbiór i publikowanie. Brak wymaganej tabeli lub walidacji jest błędem, nie ostrzeżeniem z wynikiem PASS.
5. Usunąć/odizolować mechanizmy wprowadzające rok urodzenia do metryki ulicy, domyślne autorytety, pozorne biogramy i nadpisywanie wszystkich źródeł jednym URL. Dotyczy to m.in. `05_merge_all_data.py`, `08_sync_batches_to_geojson.py`, `09_clean_resolutions_and_notes.py`, `10_link_drk_to_geojson.py` i kompilatora landmarków.
6. `06_validate_dataset.py` zachowuje przydatne kontrole strukturalne po dostosowaniu do manifestu. Nowe QA uzupełnia je o dowody i migrację; nie usuwamy kontroli geometrii i rozmiaru tylko dlatego, że stary walidator był powierzchowny.
7. Zdefiniować w kontrakcie formaty pełnego audytu: manifest zakresu/partii, indywidualne wyniki aspektów, błędy, postęp, odbiór i pokrycie. Określić sposób obliczania odcisków rekordów, źródeł i istotnego renderera. Walidacja wykrywa luki, nakładanie przydziałów, brakujące reprezentacje encji, `not_checked` i nieaktualne zależności; nie zastępuje kontroli historycznej. S02 przygotowuje schematy i przykłady syntetyczne; rzeczywiste przydziały tworzy koordynator, wyniki audytor.
8. Builder i walidator obsługują oba zbiory oraz wejścia dodatkowe, metadane grup i geometrię punktową. G-RETENTION wykrywa zniknięcie lub podmianę konkretnego parku/osiedla nawet przy niezmienionej liczebności. Dodanie granic obszaru jest osobną propozycją GIS, nie warunkiem zachowania obecnego punktu.

**Odbiór:** build nie zapisuje do wejścia, dwa wykonania dają identyczne hashe wyników, ponowne zastosowanie paczki nie zmienia danych, konflikt jest wykrywany, a re-run dawnych etapów nie wskrzesza odrzuconego ustalenia. Testy obejmują jedno źródło dla wielu twierdzeń, wiele źródeł dla jednego twierdzenia, błędne odwołanie i brak zależności.

### S03 — Pilotaż, migracja i kwarantanna odziedziczonych ustaleń

**Właściciel:** agent migracji + niezależny recenzent + integrator. **Warunek wejścia:** odebrane S01 i S02.

Zadania:

1. Wybrać 20–30 encji reprezentujących: brak daty, patrona/homonima, nazwę pośrednią, wiele osób, fikcję, plac, rondo, park, osiedle, most, ulicę graniczną, kolizję ID i akt współczesny. Objąć punktowe landmarki, ich wejścia dodatkowe i przypadek ulicy oraz parku/osiedla o podobnej nazwie. Dołączyć co najmniej dwa dokumenty z różnych epok.
2. Importować stare dane jako `unreviewed` z hashami, zachowując oryginalne wartości. Nie przenosić `year` wprost do `naming_year`; `first_attestation_year` z cache także wymaga sprawdzenia semantyki cytatu.
3. Przeprowadzić cały obieg: propozycja → odczyt źródła → recenzja → paczka → build → UI → odtworzenie snapshotu. Co najmniej jedna sprawa pozostaje `unresolved`, żeby sprawdzić, że system nie wymusza odpowiedzi.
4. Ustalić jawny filtr publikacji. Niepotwierdzone cytaty, daty, biogramy homonimów i formalne oznaczenia źródeł nie są publikowane jako pewne. Pozostałe odziedziczone ustalenia otrzymują odpowiedni stan; pełna treść pozostaje w archiwum audytu.
5. Po odebraniu pilotażu wykonać migrację strukturalną całego zbioru bez automatycznego zatwierdzania faktów. Przypisanie źródła podczas importu nie zmienia jego statusu.
6. Imiennie rozliczyć oba GeoJSON i każdą pozycję wejść dodatkowych: identyfikatory, mapowanie, metadane, geometrię, link i obecność w staging. Migracja strukturalna nie usuwa obiektów ani nie scala ulic z parkami/osiedlami. Wynik G-RETENTION jest warunkiem odbioru migracji.

**Odbiór:** zachowano każdą encję i dawny link albo zapisano uzasadnione przekierowanie; wszystkie pola historyczne mają pochodzenie; nie powstały nowe pewne daty; UI obsługuje zarówno stan odebrany, jak i nierozstrzygnięty; rollback pilotażu odtwarza hashe.

### S04 — Weryfikacja korpusów historycznych i współczesnych

**Właściciele:** agenci źródłowi z rozłącznymi dokumentami. **Warunek wejścia:** S03. **Zapis:** wyłącznie własne paczki źródłowe; katalog wynikowy scala integrator.

| Zadanie | Zakres | Wymagany rezultat |
| --- | --- | --- |
| S04-A | Osiem istniejących korpusów `data/sources/` | Tożsamość dokumentów, strony, cytaty/debaty, powiązania, rzeczywiste statystyki; decyzja dla każdego wpisu |
| S04-B | Tomkowicz i pozostałe `raw_sources` | Poprawny skan i wydanie, indeks haseł i stron, sprawdzone próbki OCR, ślad każdej ekstrakcji |
| S04-C | Supranowicz / `cache_supranowicz.json` | Mapa haseł i stron, kontrola interpretacji dat, rozdzielenie faktów od hipotez |
| S04-D | `cache_bip_full.json` i powiązane cache BIP | Rozliczenie wszystkich 224 kandydatów: rodzaj dokumentu, właściwy przedmiot, encje, status, daty i dostępne uzasadnienie |

S04-A ma pierwszeństwo dla dokumentów z niezgodnym rocznikiem, ogólnym `pdf_url` i cytatami bez lokalizatora. Materiał własny projektu nie może potwierdzać sam siebie przez kolejny wygenerowany plik JSON.

Tomkowicz nie ma kwoty 160 ulic ani wymogu dwóch dawnych nazw na hasło. Każde faktyczne hasło otrzymuje lokalizator; brak dawnej nazwy pozostaje brakiem. BIP nie ma kwoty 170 aktywnych przypisań. Normalizacja nazwy tworzy kandydatów, a akceptacja wymaga zgodności typu, treści aktu, lokalizacji/załącznika i tożsamości obiektu. Odrzucone wcześniej dopasowania nie wracają bez nowego dowodu.

**Odbiór:** każdy wpis przydzielonego zakresu ma decyzję, a każdy opublikowany cytat ma sprawdzony oryginał. Link do dokumentu identyfikuje właściwy tytuł i rocznik; link do strony głównej nie jest oznaczony jako PDF. Wpisy nierozstrzygnięte są odliczane od zweryfikowanego pokrycia. Dla pilotażu nowego parsera recenzent sprawdza co najmniej 10 reprezentatywnych haseł i wszystkie anomalie przed masową ekstrakcją; finalny status `verified` nadal wymaga kontroli konkretnego twierdzenia.

### S05 — Naprawa tożsamości, patronów, etymologii i chronologii partiami

**Właściciel:** agent merytoryczny + niezależny recenzent. **Warunek wejścia:** S03 i odebrane źródła dla danej paczki. **Wielkość paczki:** 20–30 zwykłych encji albo do 10 przypadków trudnych. **Zapis:** własny katalog paczki.

Kolejność: wyraźne błędne przypisania i korpusy P0, potem homonimy i daty P1, potem pozostała baza. Lista osób z wersji pierwotnej — m.in. Dąbrowski, Żeromski, Weiss, Głowacki, Morawski, Groicki, Zaleski, Izaak i Rysiewicz — jest listą spraw do źródłowej weryfikacji, bez narzuconej odpowiedzi.

Dla każdej encji:

1. Ustalić jej tożsamość, typ, aktualną nazwę, aliasy i relacje do podobnych obiektów. Sprawdzić, czy przypisany akt nie dotyczy parku, ronda, placówki lub innego obiektu.
2. Rozstrzygnąć `patronage.kind`. Dla osoby ustalić dowód patronatu, właściwy biogram, QID jako identyfikator pomocniczy, daty oraz źródła. Dla rodzin i wielu osób rozdzielić członków. Nie uzupełniać biogramu samym tłumaczeniem opisu z Wikidata.
3. Zrekonstruować tylko potwierdzone zdarzenia nazewnicze i daty. Równość roku ulicy i narodzin patrona generuje sprawę do kontroli; nie powoduje automatycznego wyzerowania.
4. Oddzielić literalne znaczenie, hipotezę etymologiczną, historię obiektu i późniejsze zmiany geometrii. Usunąć niepotwierdzone lokalne szczegóły z publikacji, zachowując je w rejestrze odrzuceń.
5. Zweryfikować ilustrację oraz jej metadane albo zaakceptować brak. Nie wymuszać zdalnego obrazka dla samego zaliczenia testu.
6. Zredagować PL na podstawie odebranych twierdzeń. Tekst nie może dodawać faktów, których nie ma w dowodach.

Jeśli po sprawdzeniu materiału miejskiego, właściwej monografii i dostępnych materiałów instytucjonalnych nadal brak dowodu, zapisać ścieżki wyszukiwania i `unresolved`. Rozbudowane poszukiwania archiwalne tworzą kolejne zadanie, nie blokują pozostałych encji paczki.

**Odbiór:** recenzent sprawdza każde zmienione twierdzenie i wszystkie rozstrzygnięcia tożsamości; w paczce nie ma pustych decyzji. Ogólna rola nie zostaje zastąpiona wymyślonym zdaniem. Brak biogramu rozliczono jako niewiadomą. Rejestr pokazuje osobno stan ustalenia patronatu i stan jego biografii.

### S06 — Dzielnice, geometria i rozstrzygnięcia duplikatów

**Właściciel:** agent GIS + recenzent geometrii. **Warunek wejścia:** S03; scalenie tożsamości wymaga także odbioru S05 dla danej encji.

Zadania:

1. Ustalić pochodzenie, datę stanu i spójność `krakow_border.geojson` oraz 18 granic dzielnic. Sprawdzić nieprawidłowe geometrie, luki i nakładanie granic.
2. Dla linii wyznaczyć przecięcia i udziały długości; dla poligonów udziały powierzchni; dla punktów przynależność z uwzględnieniem granicy. `primary_district` wybrać według udokumentowanej reguły dominującego udziału. Przypadki graniczne mogą pozostać jawnie nierozstrzygnięte.
3. Przeliczyć długości/powierzchnie w metrach; nie ufać odziedziczonemu `length_meters` przy decyzji o usunięciu. Tolerancję granic zapisać w metrach i uzasadnić, nie ukrywać jej w buforze stopni.
4. Krótkie odcinki, warianty Grota-Roweckiego i Pułaskiego oraz podejrzane literówki są kandydatami do przeglądu. Weryfikować rejestr, źródło OSM i geometrię. `unary_union` nie dowodzi, że dwa odcinki stanowią ten sam obiekt i nie gwarantuje ciągłości.
5. Dla merge/split/delete przygotować decyzję z mapą przed/po, uzasadnieniem, zmianą liczebności i aliasami. Zachować legalny fragment drogi przecinającej granicę miasta, nawet jeśli jest krótszy niż 15 m. Nie łączyć dróg samym podobieństwem nazw.
6. Sprawdzić każdy punktowy landmark: położenie, reprezentowany obiekt i przynależność punktu do granic. Punkt parku/osiedla nie oznacza granic całego obszaru. Brak poligonu/odcinka albo długości/powierzchni jest dopuszczalny i nie uzasadnia usunięcia obiektu lub zmyślonej geometrii.

**Odbiór:** wszystkie encje mają wynik kontroli GIS albo uzasadniony wyjątek; granica, CRS, tolerancja i sposób pomiaru są zapisane; suma udziałów jest zgodna z przecięciami w przyjętej tolerancji; nie nastąpiła nieuzasadniona utrata geometrii. Recenzent ogląda każdy merge/split/delete oraz anomalie i próbkę zwykłych spatial join. Nowa liczba rekordów wynika z rejestru decyzji, nie z testu „musi być 2763”.

### S07 — Wielojęzyczność i nazwy użytkowe

**Właściciel:** agent tłumaczeń + niezależny recenzent językowy. **Warunek wejścia:** odebrane PL i typ/tożsamość danej encji, a dla opisów lokalizacji także odebrany S06.

Zadania:

1. Oddzielić oficjalną polską nazwę, etykietę interfejsu EN/DE i objaśnienie dosłowne. Używać ustalonych nazw obcych tylko z potwierdzeniem; tłumaczenie nie zmienia nazwy urzędowej.
2. Typy `street`, `avenue`, `square`, `market_square`, `roundabout`, `park`, `boulevard`, `bridge`, `footbridge`, `estate`, `other`, `unknown` mają spójne etykiety. Plac i rondo nie otrzymują sufiksu `Street`/`Straße`.
3. Tłumaczyć odebraną treść, zachowując niepewność, zakres dat, nazwy własne i identyfikatory twierdzeń. Nie dopisywać dzielnicy, historyczności ani motywacji nazwy z szablonu.
4. Stare ogólne EN/DE wycofać z publikacji lub zastąpić tłumaczeniem potwierdzonej treści. Sam brak wykrytej formułki nie jest dowodem dobrego tłumaczenia.
5. Brak EN/DE obsłużyć jawną regułą fallbacku: polski tekst oznaczony jako polski albo neutralny komunikat w języku UI. Nie udawać ukończonego tłumaczenia polskim tekstem w kluczu `de`.

**Odbiór:** recenzent sprawdza każdą zmienioną etykietę/opis względem odebranego PL. Sprawdzić Rynek Główny (`id: glowny`), ronda, place, nazwiska, daty nieprecyzyjne i przypadki `unresolved`. Wszystkie języki interfejsu działają; pokrycie treści i pokrycie tłumaczeń są odrębnymi wskaźnikami.

### S08 — Integracja, QA i wydanie

**Właściciel:** integrator + niezależny odbiorca wydania. **Wejście:** odebrane paczki i aktualny snapshot. Częściowe wydanie może obejmować bezpieczne UI i odebrane partie; nie musi czekać na pełne ustalenie wszystkich faktów.

Zadania:

1. Sprawdzić hashe wejść, konflikty zakresów i statusy odbioru. Nie przenosić automatycznie recenzji z paczki na inny stan danych.
2. Zbudować pełny artefakt do staging, przeliczyć manifest liczebności i rozmiaru, wygenerować katalog źródeł i raporty audytu. Przekierowania i referencje aktualizować w tym samym wydaniu.
3. Wykonać bramy z sekcji 7 oraz odbiór UI na lokalnym serwerze. Dla każdej paczki sprawdzić w UI wszystkie zmienione encje; dla wydania dodatkowo stały zestaw regresji i nawigację między mapą a czytnikami.
4. Potwierdzić, że odebrane fakty mają dowody, a pozostałe mają prawdziwy stan i odpowiednią prezentację. Nie wypisywać „100% wiarygodności”, jeśli tylko 100% rekordów sklasyfikowano technicznie.
5. Przygotować manifest wydania: pliki i hashe, wersja schematu, zastosowane paczki, zmiany liczby obiektów, stan pokrycia, znane ograniczenia oraz poprzednie wydanie do rollbacku.
6. Zachować mały plik dla mapy; szczegółowe dowody i teksty źródeł ładować osobno. Dotychczasowy limit 6.5 MiB traktować jako budżet wydajnościowy do sprawdzenia, nie powód kasowania dowodów. Zmianę budżetu uzasadnić pomiarem czasu ładowania i pamięci.
7. Po integracji gotowych obiektów przekazywać je niezależnemu audytorowi **S08-AUDIT** w rozłącznych partiach, osobno dla ulic i landmarków, domyślnie po 50. Audyt może ruszać dla gotowej partii przed zakończeniem napraw pozostałej bazy. Końcowy odbiór G-RELEASE wymaga G-RETENTION i pełnego, aktualnego pokrycia obu zbiorów audytem dla właściwej wersji danych, źródeł i aplikacji.

Nie zakładamy, że kilka kolejnych zapisów JSON jest atomową publikacją. Artefakt zawiera zgodne wersje wszystkich plików; sposób jego przełączenia dobieramy do faktycznego hostingu. Przy braku atomowego wdrożenia nie publikujemy mieszanego zestawu — przygotowujemy wersjonowany katalog i przełączenie manifestu albo ustalamy procedurę z kontrolą zgodności wersji i rollbackiem.

**Odbiór:** wszystkie bramy obowiązujące dane wydanie zaliczone; raporty i hashe dostępne; odtworzenie poprzedniego wydania sprawdzone. Publikowanie na zewnętrznym hostingu następuje w ramach osobnej, właściwej dla niego autoryzacji. Samo ukończenie audytu nie jest zgodą na publikację.

### S08-AUDIT — Pełny, niezależny audyt ulic i landmarków partiami

**Zakres:** każda encja i każdy rekord obu zbiorów, także odziedziczone, niesprawdzone i z nierozstrzygniętym typem. Warstwa ulic obejmuje również aleje, place i ronda; warstwa landmarków wszystkie parki, osiedla, bulwary, mosty/kładki i inne obiekty oraz powiązania z wejściami dodatkowymi. Klasyfikacja inna niż `street` nie jest powodem pominięcia. Landmarki mają osobne przydziały i liczniki; nie zastępują ulic w ich rozliczeniu. **Właściciel:** audytor, który nie przygotowywał ustaleń ani poprawek danej partii.

**Miejsce w procesie:** dla każdej partii po odebraniu i integracji jej merytoryki, GIS i tłumaczeń do wersjonowanego staging w S08. Nie trzeba czekać na naprawę całej bazy. Przed publikacją następuje zbiorczy odbiór kompletności i aktualności audytu. Zadania audytowe zależą od gotowego staging swojej partii, nie od końcowego G-RELEASE.

S03 pozostaje pilotażem procesu, S05 przygotowuje poprawki, a S08-AUDIT sprawdza każdy obiekt w pełnym, rzeczywistym wyniku. Dotychczasowy zamiar audytu 30 wybranych ulic zastępuje pełny audyt; nie stosujemy losowania ani wybierania wyłącznie wygodnych przypadków.

**Rozmiar i podział:**

1. Domyślnie **50 encji na zadanie audytowe**: ulice np. `S08-AUDIT-B001`, landmarki `S08-AUDIT-L001`. Pełna kontrola źródeł i aplikacji wymaga wielu ustaleń na encję; mniejszy zakres ułatwia utrzymanie jakości, recenzję, zapisywanie postępu i wznowienie. Przy obecnych 150 odrębnych landmarkach daje to 3 partie po 50; grupy parków/osiedli/mostów są dodatkowo rozliczane w każdej partii i całości.
2. Partie po **100** są dopuszczalne po niezależnym odbiorze pierwszej pełnej partii 50, jeżeli wykonawca zachowuje kompletność i szczegółowość kart. To decyzja koordynatora zapisana w manifeście, nie wymóg wydajności. Trudną partię można podzielić na mniejsze podzadania, zachowując jej zakres nadrzędny i pokrycie.
3. Koordynator tworzy pełny `scope_manifest.json`: wszystkie rekordy wejściowe obu warstw i pozycje dodatkowych wejść, scoped legacy ID, stałe `entity_key`, mapowanie poziomów wejściowych, regułę porządku i rozłączne przypisania do partii ulic/landmarków. Kolejność może być alfabetyczna według utrwalonej nazwy PL z rozstrzygnięciem remisów stałym kluczem. Po przydziale nie przelicza się numerów partii wskutek poprawienia nazw. Liczby wynikają z aktualnego manifestu; dla 2763 odrębnych ulic oznacza to 56 partii po 50 (ostatnia 13) albo 28 po 100 (ostatnia 63), a landmarki są dodatkowym zakresem.
4. Suma przydziałów musi pokrywać cały zakres bez luk i nakładania. Gdy jedna encja ma kilka rekordów, jedna karta może objąć je wspólnie, ale każdy rekord musi mieć jawne odwzorowanie i sprawdzoną reprezentację. Nie wykluczamy obiektu, bo brak mu źródeł lub danych.
5. Nowe rekordy otrzymują dodatkowe przydziały. Usunięcie, scalenie, podział lub przeniesienie do innego zbioru wymaga odebranej decyzji i powiązania w rejestrze pokrycia; nie może służyć ukryciu trudnej pozycji. Końcowy zakres jest uzgadniany z rzeczywistym kandydatem wydania.

**Kontrola każdego obiektu:** odczytać pełną treść rekordu i wszystkie istotne twierdzenia. Skonfrontować ze źródłami nazwę/tożsamość, patronat i biogram, etymologię i znaczenie literalne, zdarzenia/daty/dawne nazwy, akty/źródła/cytaty, ilustrację i prawa użycia, PL/EN/DE, geometrię i dzielnice. Otworzyć konkretny obiekt w staging i sprawdzić drawer, wyszukiwanie, mapę, źródła i odnośniki. Dla landmarków dodatkowo sprawdzić grupę/filtry, pozycję markera, dane dodatkowe i dawne linki; datę powstania osiedla lub parku rozróżniać od nadania nazwy. Zachować punktową reprezentację i jawny brak granic obszaru. Tabela Markdown, sam JSON i poprzedni status `verified` nie zastępują indywidualnej kontroli.

Każdy aspekt ma `pass`, `fail`, `unresolved`, `not_applicable` albo `not_checked`, z dowodem i uzasadnieniem. `Unresolved` wymaga rzeczywistej próby ustalenia i nie jest potwierdzeniem faktu. `Not_checked` oznacza niewykonaną pracę i wyklucza pełne rozliczenie danej pozycji. Uczciwie przedstawiony brak ustalenia jest dopuszczalny w danych, ale niepotwierdzony fakt prezentowany jako pewny stanowi uchybienie. Brak dostępu do przeglądarki nie zalicza kontroli UI.

**Wyniki pojedynczej partii:** nowy katalog `docs/audits/full/<audit_cycle_id>/batches/<batch_id>/<audit_revision>/` z `batch_manifest.json`, `results.json`, `findings.json`, `progress.json`, `REPORT.md` oraz osobnymi kartami `objects/<entity_key_zakodowany_dla_nazwy_pliku>.md` dla wszystkich encji. Agent zapisuje szczegółowe ustalenia po każdym obiekcie, a checkpoint zbiorczy co najwyżej co 5 obiektów. Nie uzupełnia statusów masowo na podstawie kilku odczytanych przykładów.

**Rejestr całości:** koordynator utrzymuje `coverage.json` w katalogu cyklu audytu. Dla każdej pozycji wskazuje zbiór, grupę, partię, ostatnią recenzję, wykonane/niewykonane aspekty, wynik, otwarte błędy, dowody i ich aktualność. Oddzielnie dla ulic i landmarków oraz grup parków/osiedli/mostów liczy: przydzielone, sprawdzone, raporty odebrane, wymagające poprawek, ponownie sprawdzone oraz zgodne z końcowym wydaniem. Sam raport zbiorczy bez indywidualnych kart nie daje pokrycia.

**Odbiór G-AUDIT-BATCH:** sprawdzono wszystkie pozycje partii i wszystkie aspekty, zapisano dowody/uzasadnione braki oraz rzeczywiste wyniki UI, a niezależny recenzent odebrał raport. Raport wykrywający błędy może być poprawnym, odebranym rezultatem audytu, ale partia z otwartymi P0/P1 nie jest gotowa do publikacji. Brak kontroli obowiązkowego aspektu pozostawia partię niekompletną. Nierozstrzygnięte fakty i P2 pozostają jawne. Można kontynuować inne rozłączne partie podczas naprawy błędów tej partii.

Audytor nie naprawia badanych danych. Wykryte błędy wracają do właściwych kart S04/S05/S06/S07 lub frontend, a integrator buduje poprawiony staging. Błąd systemowy wymaga wskazania całej potencjalnie dotkniętej klasy i ponownej kontroli tych pozycji, także z wcześniej odebranych partii.

**Aktualność bez zbędnego powtarzania całości:** manifest audytu zapisuje hash staging, ale także osobne odciski każdego rekordu/encji, wykorzystywanych źródeł i istotnego renderera. Zmiana innej ulicy nie unieważnia sama w sobie sprawdzonej treści tej ulicy. Zmiana danego rekordu, źródła wspólnego, geometrii lub reguły renderowania wyznacza aspekty i pozycje do reaudytu. Przeniesienie odbioru na nowe wydanie wymaga jawnego porównania zależności; sam identyczny `entity_key` nie wystarcza. Stare raporty i rewizje pozostają niezmienne.

**Odbiór G-AUDIT-ALL przed publikacją:** porównać końcowy manifest wszystkich rekordów obu warstw oraz mapowanie wejść dodatkowych z rejestrem pokrycia. Każdy bieżący rekord ma aktualną indywidualną kontrolę i odebrany raport; nowo dodane i zmienione pozycje także są rozliczone. Rekordy wycofane lub przeniesione względem wejścia mają odebraną decyzję o zmianie tożsamości/zakresu i mapowanie; taka decyzja nie zastępuje audytu bieżących rekordów wynikowych. Nie ma nieprzydzielonych/niesprawdzonych pozycji, `not_checked`, otwartych P0/P1 ani niepotwierdzonych faktów prezentowanych jako pewne. Osobno rozliczyć ulice, parki/zieleń, osiedla i mosty/kładki oraz stan G-RETENTION. W raporcie osobno podać pokrycie audytem i liczbę faktów nadal nierozstrzygniętych. Wynik tej bramy jest warunkiem G-RELEASE.

## 6. Pakiet zadania, odbiór i współpraca agentów

### Minimalna karta zadania

```yaml
task_id: S05-B001
status: not_started
owner: null
reviewer: null
depends_on: [S03, S04-C]
baseline_manifest: null
input_hashes: {}
entity_keys: []
claim_types: [patron_identity, biography, naming_event, etymology]
allowed_paths: [data/curation/patches/S05-B001/]
forbidden_paths: [data/krakow_streets.geojson, data/krakow_landmarks.geojson]
acceptance_gate: G-PATCH
output_bundle: data/curation/patches/S05-B001/
open_questions: []
```

To szablon, nie gotowe zlecenie. Koordynator musi wypełnić zakres encji, hashe, właściciela i recenzenta. Rozszerzenie zakresu wymaga aktualizacji karty przed edycją wspólnych zasobów.

Karta zapisuje też dokładny model wykonawcy/recenzenta, ustawienie rozumowania i wymagany dostęp do narzędzi według [doboru modeli](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md). Zmiana modelu nie zmniejsza zakresu ani bram. Tańszy model nie nadaje statusu verified przez samo wypełnienie pól; odbiór nadal wymaga kontroli źródeł. Dobór sprawdzamy w pilotażu i pierwszej pełnej partii audytu.

Status zadania: `not_started → in_progress → ready_for_review → accepted → integrated`. `needs_changes` wraca do autora. `blocked` zawiera konkretne brakujące źródło lub zależność i nie zatrzymuje pozostałych zadań. `accepted` nie oznacza `integrated` ani `published`.

### Zawartość każdej paczki

Poniższy format dotyczy paczek proponujących zmiany danych. Audyt S08-AUDIT jest zadaniem tylko do odczytu i ma odrębny komplet raportów opisany w swoim etapie; nie tworzy pozornych `proposals.json` ani nie stosuje zmian.

1. `manifest.json`: karta zadania, zakres, hashe, wersja schematu.
2. `proposals.json`: operacje na encjach/twierdzeniach, wartości przed i po. Operacje są ograniczone schematem, nie dowolnym kodem.
3. `evidence.json`: źródła i lokalizatory wszystkich zmienionych twierdzeń; odnotowane próby dla braków ustalenia.
4. `review.json`: decyzje recenzenta dla poszczególnych zmian; lista uwag i odbiorów.
5. `REPORT.md`: zmiany, odrzucenia, nierozstrzygnięte sprawy, wyniki kontroli, wpływ na liczebność i linki.

Koordynator przydziela rozłączne encje i rodzaje twierdzeń. Ustaleniem źródła wspólnego dla wielu paczek zajmuje się właściciel źródła. Konflikt dwóch odczytów nie jest rozstrzygany zasadą „ostatni zapis wygrywa”: integrator tworzy sprawę sporną i kieruje do odrębnego odbioru.

Agenci badawczy nie modyfikują rejestru wspólnego ani masterów. Frontend, pipeline i GIS nie edytują jednocześnie tych samych modułów; integracja następuje po odbiorze. Przy pracy w jednym katalogu dozwolone ścieżki są granicą odpowiedzialności, a przy osobnych checkoutach nadal obowiązuje kontrola zakresu i hashów.

## 7. Bramy jakości i znaczenie „gotowe”

Testy automatyczne wykrywają niezgodności struktury, regresje i sprzeczności. Nie dowodzą same w sobie prawdziwości biografii, autentyczności cytatu ani poprawności wskazanej strony. Ten zakres odbiera recenzent z dostępem do źródła.

| Brama | Warunek zaliczenia | Dowód odbioru |
| --- | --- | --- |
| G-BASE | Wejście, zmiany robocze i zakres odtwarzalne | Snapshot, hashe, manifest |
| G-RENDER | Dane nie wykonują kodu; URL sprawdzone w kontekście | Negatywne przypadki renderera + przegląd wszystkich stron |
| G-SCHEMA | Schemat i referencje poprawne; brak kolizji stałych kluczy | Walidator z kodem wyjścia niezerowym dla naruszeń |
| G-BUILD | Determinizm, idempotencja, wykrywanie konfliktów | Porównanie hashów, test ponownego zastosowania i starego pipeline |
| G-RETENTION | Każdy obiekt i jego dane wejściowe rozliczone przed/po; brak zgubionych ulic/parków/osiedli/pozostałych landmarków | Imienny manifest, mapowanie, odebrane decyzje zmian zakresu i kontrola obecności w UI |
| G-PATCH | Każda zmiana ma dowód/decyzję i niezależny odbiór | Manifest, evidence, review |
| G-SOURCES | Właściwe dokumenty i lokalizatory; autentyczne cytaty | Kontrola oryginałów i zakresów twierdzeń |
| G-IDENTITY | Poprawne encje, patronat i przedmioty aktów | Odbiór tożsamości; testy rozróżniające podobne obiekty |
| G-TIME | Brak automatycznie zmyślonych dat; zachowana precyzja | Testy dat i odbiór konkretnych zdarzeń |
| G-GIS | Geometrie i pomiary poprawne; decyzje o zmianach udokumentowane | Raport GIS i mapy przed/po |
| G-I18N | Przekład nie dodaje faktów; poprawne typy i fallbacki | Recenzja językowa i kontrola UI |
| G-MEDIA | Każda publikowana ilustracja ma właściwy podpis i informacje o użyciu | Metadane i odbiór konkretnego pliku |
| G-AUDIT-BATCH | Wszystkie pozycje partii sprawdzone indywidualnie w źródłach i staging; raport odebrany | Manifest partii, indywidualne karty, wyniki aspektów i recenzja |
| G-AUDIT-ALL | Każdy rekord ulic i landmarków ma aktualny audyt; wejścia dodatkowe rozliczone; brak luk, niewykonanych aspektów i otwartych P0/P1 | Pełny manifest obu zbiorów, pokrycie osobno według grup i porównanie z końcowym wydaniem |
| G-RELEASE | Spójne wersje, działające linki, raport pokrycia, rollback oraz odebrane G-RETENTION i G-AUDIT-ALL | Artefakt wydania i odbiór końcowy |

Zestaw regresji obejmuje: dwa obiekty o tej samej nazwie patronackiej; dwa prawidłowe upamiętnienia sportowca/artysty; homonima; nazwę pośrednią od kościoła; wielu patronów; brak daty; datę przybliżoną; współczesne przemianowanie starego traktu ze starszym źródłem; projekt bez przyjętej uchwały; akt bez dostępnego uzasadnienia; ulicę w dwóch dzielnicach; prawidłowy krótki odcinek; niepotwierdzony cytat; bezpieczny tekst zawierający słowo „średniowiecze”. Konkretną encję i oczekiwane fakty wybieramy po uzyskaniu dowodu, nie z pamięci agenta.

Nie tworzymy testów typu „zakaz słowa piłkarz”, „zero dróg poniżej 15 m”, „wszyscy muszą mieć jeden district”, „liczba źródeł Tomkowicza ≥160” ani „liczba uchwał ≥170”. Poprawne warunki to: zero nieodebranych faktów publikowanych jako pewne, zero bezdowodowych zmian tożsamości/geometrii i pełne rozliczenie przydzielonych rekordów.

**Gotowy etap:** spełnia swoją bramę, ma odbiór i raport; pozostawione niewiadome są jawne. **Gotowe wydanie częściowe:** zawiera wyłącznie odebrane zmiany i uczciwie prezentuje stan reszty. **Zakończony audyt całej bazy:** wszystkie encje i twierdzenia mają decyzję, a każdy publiczny fakt spełnia regułę dowodu. Nie wymaga to odnalezienia odpowiedzi na każdą niewiadomą. **Wszystko historycznie ustalone:** osobna, mocniejsza deklaracja, której nie wolno wyprowadzać z samego zakończenia audytu.

## 8. Kontrola postępu i wznowienie pracy

Raport postępu zawiera dla każdego zbioru i rodzaju twierdzenia: liczbę wejściową, przydzieloną, odebraną, zintegrowaną, opublikowaną, `verified`, `uncertain`, `disputed`, `unresolved` i `unreviewed`. Osobno raportujemy pokrycie tłumaczeń, licencji, geometrii oraz aktów. Liczbę odrzuconych automatycznych dopasowań pokazujemy jako wynik kontroli, nie jako brak produktywności.

Przed wznowieniem agent odczytuje kartę zadania, ostatni raport, uwagi recenzenta i aktualny manifest. Gdy hash wejścia zmienił się, nie stosuje starej paczki w ciemno: sprawdza różnice i aktualizuje tylko objęte nimi propozycje. Błąd źródła wspólnego unieważnia zależne dowody i odbiory; nie usuwa po cichu wszystkich przypisów w masterze.

### Pierwsze zlecenia do wykonania

1. **S00:** utworzyć snapshot bieżącego stanu, potwierdzić baseline i założyć rejestr pracy. Wyniki tego przeglądu są punktem wyjścia, nie zamiennikiem snapshotu wdrożeniowego.
2. **S01:** odebrać bezpieczny renderer i neutralny komunikat braku daty.
3. **S02:** zatwierdzić kontrakt dowodów, paczek i builda na danych syntetycznych.
4. **S03:** przeprowadzić pilotaż od propozycji do rollbacku; dopiero po odbiorze przydzielać masowe partie.

Po każdym odbiorze koordynator aktualizuje rejestr zadań i manifest. Nie oznaczać fazy jako ukończonej wyłącznie na podstawie deklaracji agenta albo liczby zmienionych rekordów.


## 9. Opcjonalny automatyczny koordynator

Użytkownik może jednym zleceniem zezwolić koordynatorowi na uruchamianie wykonawców i odrębnych recenzentów jako subagentów, zgodnie z AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md oraz docs/orchestration/model_policy.json. Takie zlecenie zastępuje ograniczenie ręcznego koordynatora dotyczące samodzielnego uruchamiania agentów. Nie tworzy zgody na publikację. Wykonawcy i recenzenci nie uruchamiają dalszych agentów.

Koordynator używa jawnego modelu i reasoning effort, świeżego kontekstu recenzenta, wypełnionych kart i najwyżej 3 aktywnych subagentów. Przed przydziałem uzgadnia istniejące raporty i statusy; nie dubluje rozpoczętych prac. Pozostaje jedynym właścicielem tasks.json/coverage.json i przekazuje integratorowi wyłączny zapis wspólnych danych.

Dispatch recenzji wymaga kompletnego ready_for_review autora oraz jego zamrożonej rewizji, nie accepted ocenianej pracy — to recenzja ma dopiero umożliwić odbiór. Dispatch następnego wykonawcy wymaga rzeczywistych odbiorów i, gdzie trzeba, integracji jego zależności. Nie usuwaj tych warunków, aby rozwiązać pozorną blokadę.

Niespełniona brama oznacza naprawę i ponowny niezależny odbiór aktualnej rewizji. Automat zapisuje trwałe punkty wznowienia i rzeczywiste blokady; wstrzymanie jednej karty nie zatrzymuje rozłącznych gotowych zadań. Domyślnie do 2 automatycznych rund naprawy jednej karty, następnie raport przyczyny i dalsze działanie wymagające nowego przydziału. Sesja nie jest usługą gwarantującą pracę po zamknięciu chatu; wznawianie korzysta z plików i raportów, nie pamięci streszczenia.

## 10. Zmienione warunki formalne (wersja 3.0)

Decyzja właściciela z 2026-12-25. Zmieniamy warunki, które dotyczyły organizacji pracy. Warunki, które chronią prawdziwość danych, zostają.

### Co się zmienia

| Dotychczas | Teraz | Dlaczego można |
| --- | --- | --- |
| Modele GPT-6 Luna i GPT-6.1 Sol | Claude Haiku (opisy, tłumaczenia) i Claude Opus (recenzje, audyt, reszta) | O odbiorze decyduje dowód i niezależny recenzent, nie marka modelu |
| Najwyżej 3 agentów naraz | Do 30 Haiku i 12 Opus | Partie są rozłączne, każda pisze do własnego pliku |
| Najwyżej 2 rundy poprawek | Do skutku: aż nie ma otwartych P0 i P1 | Limit zostawiał znane błędy bez naprawy |
| Osobne paczki S05, S06 i S07 | Jeden pakiet zbiorczy z warstwami `labels` → `reviews` → `reviews2` → `reviews3` | Każda zmiana nadal ma autora, recenzenta i dowód |
| Odbiór całych korpusów S04 przed S05 | Odbiór każdego przytoczonego dowodu osobno | Panel cytuje pojedyncze hasło lub uchwałę, nie cały korpus |
| Brak skanów (S04-B) blokuje resztę | Niesprawdzone opracowanie nie jest dowodem w panelu i niczego nie blokuje | Fakt bez dowodu i tak nie trafia do panelu |
| Karta `.md` dla każdego obiektu, `progress.json`, `REPORT.md` | Jeden `results.json` na partię, z oceną każdego aspektu i notą o każdym obiekcie | Ta sama treść w jednym, sprawdzanym maszynowo pliku |
| Pełna recenzja każdego raportu z audytu | Recenzja każdej partii na próbie 12 obiektów; przeoczone P0 lub P1 oznacza ponowny audyt całej partii | Każda partia jest sprawdzona, a słaba wraca w całości |
| `validate_curation.py audit` dla audytu | `reaudit.py collect`, `close_findings.py`, `audit_review.py collect` i `gates.py` | Stary walidator jest zamrożony i zna tylko dawny format |
| Karta zadania zamyka się tylko dawną ścieżką | Karta zastąpiona nową ścieżką jest zamknięta w [rejestrze zastąpień](docs/orchestration/superseded_tasks.json), bez wpisywania jej „accepted” | Nie udajemy odbioru, którego nie było |

### Czego nie zmieniamy

- Każdy fakt w panelu ma dowód. „Nie ustalono” jest poprawnym wynikiem.
- Zbieżność nazwiska nie dowodzi, kto jest patronem. Wikipedia opisuje osobę, ale nie dowodzi patronatu.
- Autor nie recenzuje ani nie audytuje własnej pracy.
- Audyt obejmuje 100% obiektów, a obiekt zmieniony po audycie sprawdza się ponownie. Próba dotyczy tylko recenzji raportów.
- Wydanie z otwartym P0 lub P1 nie przechodzi bramki.
- G-RETENTION: żaden obiekt nie znika bez zapisanej decyzji.
- Instalacja ma kopię zapasową i sprawdzone cofanie.
- Publikacja wymaga osobnej zgody właściciela.

### Dowody z internetu

Strona internetowa może potwierdzić patrona lub położenie, jeśli mówi to wprost i jest odpowiedzialna za treść: urząd, dzielnica, parafia, uczelnia, szkoła, muzeum, prasa. Zapisujemy adres, datę dostępu i krótki cytat. Ślad pośredni (`strong_context`) trafia do rejestru, ale patron zostaje „prawdopodobny”.
