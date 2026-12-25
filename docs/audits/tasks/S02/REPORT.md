# S02 — kontrakt, rejestr encji i bezpieczny pipeline

Data: 2026-10-08, Europe/Warsaw. Autor: `codex:S02:2026-10-08`. Plan: 2.3. Kontrakt: 1.0.0. **Status wykonawcy: ready_for_review. Niezależny odbiór REV-S02: oczekuje.**

## Warunki wejścia i zakres

Przeczytano obowiązujący plan (w szczególności sekcje 2, 3, S02 i S08-AUDIT), przegląd z 2026-10-06, dokument doboru modeli, prompt oraz karty S02/S00/REV-S00, raport S00 r03 i jego niezależny odbiór. S00 oraz REV-S00 mają accepted/G-BASE; hash kanonicznego odbioru zgadza się z kartami. Wszystkie hashe wejściowe S02 na wejściu były zgodne. Nie znaleziono AGENTS.md w projekcie ani sprawdzonych katalogach nadrzędnych.

Zapis wejścia: `data/curation/patches/S02/entry_state.json` (status, statystyka diff, HEAD, hashe istniejących plików) oraz `entry_diff.patch` (surowy diff binarny). Zastano 10 zmodyfikowanych plików śledzonych i nieśledzone materiały planu/S00. Nie wykonano resetu, czyszczenia cudzych plików, commita ani publikacji. Nie uruchomiono dawnych etapów na bieżącym masterze.

Model wymagany i zapisany w karcie: `gpt-6.1-sol`, reasoning `high`; recenzent: `claude-opus-5-5`, `high`. Wymagany dostęp: repository_read_write, local_test_execution, local_validator_execution — wykorzystany w przydzielonym zakresie. **Dokładny identyfikator modelu wykonującego sesję i jego rzeczywiste ustawienie reasoning nie są ujawnione przez dostępne narzędzia.** Nie przedstawiono wymaganego ustawienia jako pomiaru runtime; pola runtime pozostają null/unresolved w propozycji karty oraz verification.json. Koordynator powinien dołączyć dowód konfiguracji sesji przed odbiorem tej metadanej.

## Wyniki

| Wynik | Ścieżka |
| --- | --- |
| Wersjonowany kontrakt i polecenia, adapter S03, pełny S08-AUDIT | `data/curation/patches/S02/CONTRACT.md` |
| JSON Schema 2020-12, lokalny wspólny kontrakt oraz schematy nazwane | `data/curation/schemas/` |
| Stały rejestr encji i scoped legacy/additional/link maps, 6 spraw | `data/curation/entities.json` |
| Puste rejestry bez przejęcia kandydatów jako faktów | `data/curation/sources.json`, `data/curation/claims.jsonl` |
| Migrator tożsamości, walidacje, paczki, builder i pełny audyt techniczny | `scripts/curation/` |
| Polecenia CLI staging/walidacji | `scripts/build_staging.py`, `scripts/validate_curation.py` |
| Testy i generator wyłącznie syntetycznych przykładów | `tests/S02/test_pipeline.py`, `tests/S02/fixtures.py` |
| Przykładowa kompletna paczka i dwa stagingi | `data/curation/patches/S02/example_environment/` |
| Syntetyczne przykłady dat, patronatu, dokumentów i ilustracji | `data/curation/patches/S02/contract_examples.json` |
| Pełna propozycja bootstrapu (bez zapisu wspólnego rejestru) | `data/curation/patches/S02/task_registry_proposal.json` |
| Logi, hashe buildów i pełna kontrola wejścia | `data/curation/patches/S02/checks.json`, `determinism.json`, `verification.json`, `*_final.log` |
| Inwentaryzacja i hashe blokad dawnego pipeline | `data/curation/patches/S02/legacy_isolation.json` |
| Imienny wykaz wszystkich wyników S02 z hashami | `data/curation/patches/S02/artifact_manifest.json` |

Rejestr zawiera **2913 odrębnych kluczy wejściowych**: 2763 reprezentacje ulic oraz 150 landmarków; jest to ewidencja wejść, a nie ustalenie liczby rzeczywistych obiektów po przyszłym rozstrzygnięciu duplikatów. Landmarki obejmują 77 osiedli, 48 parków/zieleń/bulwary i 25 mostów/kładek. Wszystkie 150 wejść dodatkowych wskazuje istniejące encje landmarków. Sześć wspólnych ID zachowuje osobne klucze i unresolved cases; nie wykonano automatycznego merge. Ponowne uruchomienie alokatora na tym samym snapshocie nie zmienia rejestru. Nazwa, dzielnica i typ nie wyliczają klucza.

Schematy obejmują encje, źródła, twierdzenia/statusy/dowody, daty, patronat, dokumenty, ilustracje, geometrię i dzielnice, paczki, decyzje tożsamości, adapter/bundle oraz scope_manifest, batch_manifest, results, findings, progress, review, coverage i transfer. Kontrole między rekordami, porządek dat, niezależność recenzji oraz geometria są walidowane semantycznie, obok samych schematów.

Nowy builder wymaga odebranego adaptera i paczek przypiętych przez karty i hash odbioru, poprawnego zakresu oraz pełnych referencji. Zmiana źródła/OCR ani obecność cache nie daje odbioru. Każda operacja ma before/after i before_hash; konflikty oraz nakładające się cele zatrzymują build. Ledger/provenance zapobiega powtórnej aplikacji i zmianie paczki pod tym samym ID. Staging jest nowym nieistniejącym katalogiem; wszystkie kontrole kończą się przed pierwszym zapisem. Publiczne fakty powstają z odebranych twierdzeń. Rok powstania obiektu i urodzenia nie trafia do roku nadania nazwy. Wiele źródeł pozostaje w sources[], source jest tylko kopią zgodności. Brak biogramu i ilustracji jest dopuszczalny.

G-RETENTION porównuje imiennie pełne rekordy i pozycje dodatkowe, a nie tylko sumę. Każda zmiana wymaga odebranej decyzji before/after z dowodem. Zachowane są grupy, metadata i dodatkowe wejścia oraz mapy dawnych linków; Point nie wymaga długości/poligonu. Nierozstrzygnięte materiały pozostają w archiwalnych metadata/rejestrach, poza projekcją potwierdzonych faktów.

Pełny audyt techniczny wymaga każdej reprezentacji i osobnych przydziałów ulic/landmarków, indywidualnych kart, wszystkich aspektów i rzeczywistego zapisu narzędzi UI. Wykrywa luki, overlap, stare źródła/renderer/karty, not_checked i fałszywe liczniki. Jawny transfer zachowuje stare raporty i wymaga identycznych indywidualnych odcisków oraz niezależnego odbioru porównania. Raport z otwartym P1 może być odebrany; publication_ready pozostaje false, a CLI zwraca 1 dla bramy publikacyjnej. Nie przydzielano ani nie audytowano żadnych rzeczywistych partii.

## Zmiany istniejących skryptów

Wyłącznie następujące przydzielone mutatory dostały blokadę przed pierwszym importem/odczytem/zapisem; kod historyczny pozostał pod blokadą:

- `scripts/pipeline/05_merge_all_data.py`
- `scripts/pipeline/08_sync_batches_to_geojson.py`
- `scripts/pipeline/09_clean_resolutions_and_notes.py`
- `scripts/pipeline/10_link_drk_to_geojson.py`
- `scripts/compile_landmarks_geojson.py`
- `scripts/fetch_all_krakow_geometries.py`
- `scripts/filter_krakow_official.py`
- `scripts/filter_streets_strictly_by_polygon.py`
- `scripts/merge_sample_with_master.py`
- `scripts/fetch_osm_krakow.py`
- `scripts/update_rich_metadata.py`
- `scripts/update_streets_data.py`
- `scripts/fix_all_geometries.py`
- `scripts/add_multilingual_streets.py`

`scripts/requirements.txt` zachowuje zastane wymagania i dodaje jsonschema 4.26.0. Read-only `06_validate_dataset.py` nie jest modyfikowany (nie należy do allowed_paths S02); jego kod GIS pozostaje do dalszego dostosowania po odebranym manifeście migracji. Nowy aktywny walidator zachowuje kontrole struktury, współrzędnych/domknięcia geometrii i budżetu rozmiaru. Nie zamieniono braku Shapely lub niewykonanej kontroli obrysu w PASS.

## Weryfikacja

Środowisko: Python **3.13.7**, jsonschema **4.26.0**. Pierwsza próba testów nie weszła do asercji z powodu braku zapisu w systemowym katalogu tymczasowym sandboxa. Poprawiono lokalizację fixture na `tests/S02/.tmp/`, z kontrolą ścieżki przed usunięciem wyłącznie własnego katalogu testu. Następne wykonanie: 46/46, po rozszerzeniu o transfer/dokumenty/patronat/hash wejść 52/52; końcowy zakres wraz z obowiązkowym UI i receipt G-RETENTION: **54/54**, finalny log potwierdza 54 testy i kod 0. Interpreter emituje komunikat o swojej lokalizacji, ale wykonuje kod; zapisano go w logach.

| Kontrola | Wynik i dowód |
| --- | --- |
| Schematy 2020-12 i rejestry | PASS techniczny; `test_all_schemas_are_valid_2020_12`, registry/sources/tasks final logs |
| 176 plików odebranego snapshotu, rozmiary i SHA-256 | Wszystkie zgodne; verification.json |
| Rejestr: każdy scoped ID, pełny odcisk cechy, wszystkie grupy/wejścia | 2763+150+150 rozliczone; ponowne wyliczenie identyczne |
| Dwa oddzielne buildy | Wszystkie 9 plików identyczne bajtowo; determinism.json |
| Ponowna paczka / to samo ID ze zmienionym hashem | No-op / odmowa; testy i ledger |
| Konflikt, overlap, błędna encja i pomylenie ulicy z parkiem | Wykryte, zatrzymanie |
| Brak zależności, ready_for_review zamiast odbioru, stary receipt/payload/input | Wykryte, zatrzymanie |
| Wiele źródeł oraz jedno źródło dla kilku twierdzeń | Zachowane pełne tablice i claim_ids |
| Zniknięcie parku, podmiana osiedla przy tej samej liczbie, podmiana dodatkowego wejścia | G-RETENTION zatrzymuje przypadek z dokładnym scoped ref |
| Podobne ID/nazwy ulicy i parku oraz punkt bez poligonu/długości | Osobne klucze, poprawny Point, wszystkie grupy zachowane |
| Re-run 14 dawnych etapów | Każdy wykonany dwukrotnie wyłącznie jako kopia w fixture; odmowa przed odczytem/zapisem, bez wskrzeszenia rejected |
| S08-AUDIT: luka, overlap, stary source/renderer/card, not_checked, brak browser | Wykryte; bez fałszywego odbioru |
| Transfer i odebrany raport z P1 | Stare raporty niezmienne; zmienione zależności odrzucone; P1 daje reports_accepted i publication_ready=false |
| Brama publikacyjna syntetycznego audytu z P1 | Oczekiwany kod **1**, zapis w audit_publication_block_final.log |
| Bootstrap | 148 kart zachowanych, 147 poza S02 identycznych; hashe i poprzednie odbiory nietknięte |
| Mastery i wspólny rejestr koordynatora | Wszystkie cztery hashe zgodne z wejściem; protected_inputs_equal |

`git diff --check` całego współdzielonego checkoutu wskazuje zastaną/zewnętrzną spację w index.html:170. Nie poprawiano tego pliku poza zakresem S02. Kontrola różnic przydzielonych skryptów jest zapisana osobno. W czasie prac pojawiły się także zewnętrzne zmiany index.html, sources.html i modułów js — S02 ich nie edytował ani nie cofał; verification.json jawnie rejestruje różnice od stanu wejściowego.

## Bramy, ograniczenia i przekazanie

**G-SCHEMA: techniczne warunki wykonawcy spełnione. G-BUILD: techniczne warunki wykonawcy spełnione na zakresie syntetycznym. Obie bramy oczekują niezależnego przyjęcia REV-S02.** G-BASE poprzednika pozostaje odebrane. S02 nie nadaje accepted/integrated własnym wynikom.

Niespełnione/niewykonywane w S02: niezależny odbiór S02, potwierdzenie rzeczywistych parametrów runtime, migracja/pilotaż S03, pełna kontrola topologii i obrysu GIS, dostosowanie UI i rzeczywiste G-RETENTION, pełny audyt każdej ulicy/landmarku G-AUDIT-ALL oraz G-RELEASE. Testy nie dowodzą prawdziwości historii, licencji ani rzeczywistego obejrzenia dokumentu; takie potwierdzenie wymaga niezależnej recenzji źródeł. Limitu rozmiaru staging nie osiągano przez kasowanie obiektów.

Rzeczywistego stagingu bazy nie budowano: nie ma jeszcze odebranego adaptera S03 ani odebranych paczek faktów. S02 przygotował migrator **tożsamości**, kontrakt adaptera i kompletne polecenia — nie rozpoczął migracji faktów. Puste sources/claims nie oznaczają odrzucenia danych; materiały wejściowe i snapshot są zachowane. Syntetyczne accepted review/tasks mają jawne oznaczenia SYNTHETIC i nie nadają statusu rzeczywistym kartom.

Następne konkretne działanie: niezależny recenzent REV-S02 czyta CONTRACT.md i wszystkie zmienione pliki, uruchamia polecenia i sprawdza pełny zakres G-SCHEMA/G-BUILD. Koordynator uzupełnia dowód runtime i po własnej kontroli aktualności base_tasks_sha256 może zastosować propozycję statusu ready_for_review; następnie rejestruje wyłącznie rzeczywistą decyzję REV-S02. S03 pozostaje zależny od odbioru S01 i S02 i nie jest rozpoczynany w tym zleceniu. Polecenia uruchomienia i dokładny format adaptera znajdują się w CONTRACT.md.
