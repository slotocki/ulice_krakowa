# S01 — bezpieczna prezentacja Cracoscope

Data: 2026-10-08. Wykonawca: agent frontend. Status: **ready_for_review**. Wymagany następny odbiór: **REV-S01**. Nie nadano `accepted`, nie zmieniono wspólnego rejestru zadań, nie wykonano commita ani publikacji.

## Wejście i zakres

Rozpoczęto po niezależnym odbiorze S00 R03: `S00` i `REV-S00` w aktualnym rejestrze mają `accepted`, a kanoniczny odbiór `docs/audits/tasks/S00/review.json` zatwierdza G-BASE. Sprawdzono plan, kontrakt z sekcji 3, kartę S01, raport i recenzję S00 oraz kolejkę ryzyk. Wszystkie **16 hashów wejściowych karty S01 były zgodne**. Nie znaleziono AGENTS.md w projekcie ani sprawdzonych katalogach nadrzędnych i w zakresie pracy.

Przed zmianami zapisano stan Git, zakres różnic, pełną łatę zastanych zmian, hashe 1370 istniejących plików oraz kopie wejściowych plików frontendu. Wejście miało 10 zmienionych plików śledzonych, 257 dodanych i 111 usuniętych wierszy. Dotyczyło m.in. `index.html`, `js/app.js`, `js/i18n.js`, CSS, dwóch plików landmarków i dokumentacji. Zmiany S01 nałożono na to wejście. Nie wykonywano resetu, czyszczenia, automatycznego commita ani starego pipeline.

Dozwolony zakres pochodzi z karty: frontend, wspólny renderer, niezbędne HTML, `tests/S01/`, paczka `data/curation/patches/S01/` i ten raport. Dane źródłowe pozostały tylko do odczytu. W czasie pracy pojawiły się równoległe zmiany skryptów oraz nowe artefakty poza S01; nie edytowano ani nie cofano ich. Lista obserwacji znajduje się w `preservation_results.json`. Nie należy przypisywać pełnego końcowego `git diff` wykonawcy S01.

## Rzeczywiste zmiany kodu

- `js/render_utils.js` — nowy wspólny moduł DOM z `textContent`, sprawdzaniem URL w kontekście źródła, Wikipedii, obrazu, lokalnego czytnika i lokalnego korpusu. Listy hostów porównują dokładny hostname; odrzucają protokoły niebezpieczne, dane logowania, niestandardowy port, domeny podszywające się, ścieżki niedozwolone i traversal. Query i hash tworzą standardowe API URL. Identyfikatory są ustawiane jako właściwości DOM; wyszukiwanie wiersza porównuje wartości bez interpolowania do selektora CSS.
- `js/app.js` — fallback braku roku daje „Data nieustalona” / „Date unknown” / „Datum unbekannt”. Drawer, źródła, chronologia i rozwój miasta renderują dane jako tekst. Usunięto wygenerowane na podstawie nazwisk przypisy i URL zastępcze oraz przypisywanie roku korpusu jako daty zdarzenia konkretnego obiektu. Materiał odziedziczony ma jawne oznaczenie braku weryfikacji. Zachowano grupy, kody historyczne, summary i metadane inżynieryjne landmarków; obsłużono także `timeline[].event`. Wybór punktu nie wymaga długości ulicy, a brak geometrii nie blokuje draweru. Selekcja rozdziela warstwy ulic i landmarków. Stary link zachowuje kolejność streets-first; przy kolizji drawer oferuje obie reprezentacje. Obsługiwany jest jawny parametr `collection` oraz opcjonalny resolver `entity`.
- `js/search.js` — wyniki współczesne i historyczne budowane przez DOM, lokalizowane etykiety grup oraz bezpieczny tekst. Naprawiono zastany błąd dwóch niezdefiniowanych zmiennych `normLiteral` i `normEtymology`, który blokował część wyszukiwań. Kliknięcie wiąże konkretny obiekt przez listener.
- `js/sources_hub.js` — katalog, tabela, dzielnice, kontekst i debaty korzystają z DOM. Korpusy mają jawne dozwolone ścieżki, cache to Map, a spóźniona odpowiedź poprzedniego dokumentu nie zastępuje bieżącego. Usunięto dynamiczne inline onclick. Nieodebrany rekord debaty pokazuje komunikat `unresolved`; nie publikuje jego cytatu ani pozornie pewnej pochodnej parafrazy. Odnośnik do konkretnego dokumentu jest ukryty bez niezależnego odbioru, bez zastępowania go stroną główną.
- `js/drk_page.js` — zachowany kod embe­dowanego starego czytnika korzysta z tej samej granicy tabel i debat. Usunięto zaszyty w dawnym rendererze nieodebrany cytat i pewne metadane stenogramu. Publiczny `drk1912.html` pozostał bajtowo bez zmian; przekierowanie z hashem zostało sprawdzone.
- `js/i18n.js` — neutralne i jawne komunikaty PL/EN/DE, etykiety grup i archiwum; fallback pola wielojęzycznego zwraca tekst, a nie zagnieżdżony obiekt.
- `index.html` — załadowanie renderera i zamiana stałych chipów onclick na listenery, z zachowaniem zastanych zmian układu i obsługi języka.
- `sources.html` — załadowanie renderera/i18n, przełączanie PL/EN/DE i bezpieczny początkowy stan odnośnika źródłowego bez href.

Nie zmieniono CSS, `js/location.js`, danych, korpusów, cache, kanonicznego rejestru ani plików skryptów poza testami S01. Nie dodano ani nie usunięto obiektu miejskiego. S01 nie rozstrzyga tożsamości sześciu kolizji jako merge/split.

## Cytaty, dokumenty i adapter

`presentation_suppression.json` rozlicza **7 pól cytatu debat bez lokalizatora page_printed** wskazanych w S00, **8 pól council_debate przy pozycjach ulic** i **8 odnośników dokumentów korpusów**. To wycofanie z prezentacji do czasu odbioru, nie historyczna decyzja `rejected`. Trzy korpusy wskazujące wspólny PDF i odnośniki do stron głównych nie otrzymują nowego URL. Także odnośnik DRK 1912 pozostaje ukryty bez kontroli oryginału. Nie wywnioskowano fałszerstwa, numerów stron ani praw do publikacji. Nie zmieniono źródłowego tekstu w parafrazę.

Minimalna granica dla S03 jest opisana w `data/curation/patches/S01/ADAPTER_FOR_S03.md`. Są to trzy zaufane funkcje `project`, `reviewed`, `resolveEntity` nad istniejącym workiem pól kompatybilności. Domyślnie rekord ma `unreviewed`, cytat i dokument nie mają odbioru, resolver encji nie przypisuje kluczy. Stare flagi nie nadają `verified`. S02 pozostaje właścicielem kanonicznego schematu; S01 nie tworzy konkurencyjnego rejestru ani modelu dowodów. Rozbudowa dla nowych precyzji dat i statusów nastąpi dopiero według odebranego kontraktu.

## Weryfikacja

Końcowy `browser_results.json`: **PASS, 20 grup kontroli, zero page errors JS**. Test wykonano w prawdziwej Microsoft Edge **154.0.4258.62**, przez Playwright, na lokalnym serwerze HTTP tylko do odczytu. Mapa używała rzeczywistego MapLibre/WebGL i istniejących zależności CDN, bez atrapy biblioteki. Ze względu na ograniczenia sandboxa browser i serwer testowy uruchomiono razem poza nim, w izolowanym profilu tymczasowym. Serwer zakończył się po teście.

Sprawdzono:

- wszystkie **150 landmarków**: 77 osiedli, 48 parków/terenów zielonych i 25 mostów/kładek, imienne ID obecne w źródle mapy; 450 kontroli draweru i wyszukiwania w PL/EN/DE, summary, engineering_features, historic_code i timeline.event;
- wybór punktów trzech grup, istniejący przełącznik widoczności landmarków, rozdzielenie zaznaczenia obu zbiorów, wszystkie 150 dawnych ID i zasady starych linków, jawny wybór drugiej reprezentacji przy kolizji;
- neutralną datę we wszystkich językach, brak wymagania geometrii/długości ulicy dla szczegółów, zachowanie syntetycznie odebranego cytatu jako tekstu bez wykonywania tagów;
- `<img onerror=…>`, `<svg onload=…>`, cudzysłowy i polskie znaki w ID oraz atrybutach, javascript:, data:, HTTP, login w URL, niestandardowy port, domenę podszywającą się, końcową kropkę hosta, kontrolne znaki i traversal;
- drawer, historyczne wyniki wyszukiwania, rozwój miasta, katalog, tabelę, hash i mapowe linki czytnika, rekordy debat; payloady wprowadzano tylko w pamięci przeglądarki;
- osiem korpusów, liczbę wszystkich ich wierszy, filtr dzielnicy i wyszukiwanie, kontrolki PL/EN/DE, rzeczywiste kliknięcia mapa → archiwum → mapa, `drk1912.html#wojtowska` i stary kod czytnika na fixture;
- mobilny drawer w 390×844 oraz desktop w 1440×1000. Obejrzano wygenerowane zrzuty `map_desktop.png`, `archive_desktop.png`, `map_mobile.png`.

Pierwsza próba przeglądarkowa wykryła odrzucanie wygenerowanych lokalnych URL przy ponownej kontroli w helperze linku. Po naprawie dwie kolejne próby przeszły; ostatnia obejmuje rozszerzoną regresję adaptera i wszystkich ID. Pierwszy FAIL i wcześniejszy PASS zachowano w plikach prób. Pierwsze próby kontroli whitespace miały niewłaściwą interpretację CRLF; poprawiono konfigurację Git z `cr-at-eol`, bez usuwania zmian użytkownika.

Końcowy `preservation_results.json`: **PASS** — hashe **61 plików źródłowych danych/cache/korpusów nie zmieniły się**, sześć JS przeszło `node --check`, a kontrola whitespace względem wejścia S01 nie wykazała nowych usterek. Pełne `git diff --check` względem HEAD nadal wskazuje zastaną pustą linię ze spacjami w `index.html`; nie jest to błąd wprowadzony przez S01. Nie uruchamiano starego walidatora GIS/pipeline ani testów historycznych przyznających wiarygodność na podstawie liczby wypełnionych pól.

## Bramy i ograniczenia

| Brama / warunek | Wynik |
| --- | --- |
| Wejście G-BASE / REV-S00 | Spełnione przez niezależny odbiór S00 R03; 16/16 wejściowych hashów S01 zgodnych |
| Testy wykonawcy G-RENDER | PASS — bezpieczeństwo i faktyczny odbiór przeglądarkowy wykonane |
| Niezależny odbiór G-RENDER / REV-S01 | **Niespełniony, oczekuje na recenzenta**; wykonawca nie zatwierdza swojej pracy |
| Zachowanie danych wejściowych w S01 | PASS — 61 hashów bez zmian; UI zachowuje 150 landmarków |
| Kanoniczny kontrakt S02, migracja S03 | Poza zakresem, nie wykonano |
| G-SOURCES / G-TIME / G-MEDIA / pełne G-RETENTION / G-AUDIT-ALL / publikacja | Poza zakresem, nie przyznano |

Odziedziczone opisy, nazwy, daty, biogramy i przekłady pozostają kandydatami z oznaczeniem `unreviewed`; S01 nie potwierdza ich historii. EN/DE mogą nadal otrzymywać polski fallback lub zastane mieszane teksty z danych, do osobnego S07. Rok już obecny w starym rekordzie nie został uznany za prawidłową chronologię. Obrazy mają ograniczone hosty transportowe; autorstwo, zgodność przedstawienia, podpis i licencja nadal wymagają G-MEDIA. Domyślne ukrycie linku/cytatu może przywrócić wyłącznie odebrana integracja właściwego dowodu. Testy nie stanowią kontroli oryginałów ani przyjęcia nowych faktów.

Frontend wcześniej oferował jeden przełącznik całej grupy landmarków, bez osobnych filtrów parków/osiedli/mostów. Zachowano i przetestowano ten mechanizm oraz przypisania wszystkich trzech grup; nie wprowadzano nowego projektu filtrów w S01. Kontrola przeglądarkowa była automatyczna i uzupełniona obejrzeniem zrzutów; nie zastępuje niezależnej recenzji bezpieczeństwa i dostępności.

## Przekazanie

Paczka: `data/curation/patches/S01/manifest.json`, `code_delta.patch`, zapis wejścia, wyniki testów, rozliczenie wycofanej prezentacji i granica adaptera. Kod testów: `tests/S01/run_browser.cjs`, `verify_scope.py`, `legacy_reader.html`, `README.md`.

Następne działanie: recenzent **REV-S01** sprawdza zakres i rzeczywiste różnice względem kopii wejściowych, powtarza testy renderera i nawigacji na lokalnym serwerze oraz zapisuje własny odbiór w `data/curation/patches/S01/review.json`. Dopiero koordynator może odnotować `accepted`. Wykonawca kończy **ready_for_review**; nie rozpoczęto S02/S03 ani publikacji.
