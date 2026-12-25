# S01 — naprawa r02, gotowa do recenzji

Data: 2026-10-08. Status wykonawcy: **ready_for_review**. Przydział `/root/repair_s01_r02`, jawne argumenty dispatch: `gpt-6.1-sol`, `high`, `fork_turns=none`. Runtime model/effort nie są niezależnie udostępniane przez narzędzia tej instancji; argumenty dispatch nie zostały nazwane pomiarem runtime. Następna recenzja wymaga świeżej instancji `gpt-6.1-sol/high`.

Punktem wejścia jest r01 z niezależną decyzją **needs_changes** i nieodebraną G-RENDER. Ten raport oraz paczka `data/curation/patches/S01/r02/` nie zastępują r01. Kontrola potwierdziła zachowanie 29 artefaktów r01, w tym oryginalnego manifestu, patcha, raportu i review. Rejestr tasks.json pozostaje własnością koordynatora.

## Naprawa S01-R01 (P1)

Odtworzono rzeczywiste UI PL/EN/DE przed zmianą. Dla `zoltej_cizemki`, `czyzynska`, `ciemna`, `zytnia` drawer pomijał `badge` i wyświetlał wyłącznie liczbowy `year`. Dowód: `reproduction_before.json`. Wejściowy kod `data/curation/patches/S01/entry/js/app.js` zachowywał oba pola: rok oraz osobny badge. Dane zawierają **1807 zdarzeń z badge w 669 ulicach**, z czego **167 zdarzeń w 161 ulicach** ma etykietę inną niż tekst year. Landmarki nie mają badge.

`js/render_utils.js` prezentuje teraz istniejące `badge` jako główną etykietę zdarzenia przez `localize` i `textContent`. Jeżeli year i badge tekstowo się różnią, zachowuje year w osobnym, jawnie niezweryfikowanym wierszu: „Pole year (niezweryfikowane): …”, „Legacy year field (unreviewed): …”, „Übernommenes Feld year (ungeprüft): …”. Etykiety nie są parsowane, tłumaczone przez zgadywanie ani zamieniane na nowe daty. Zgodny badge/year otrzymuje jedną etykietę; brak badge nadal korzysta z istniejącego year, a brak obu z neutralnego komunikatu. Renderer nie modyfikuje wejściowego obiektu.

| Reprodukcja | Etykieta zdarzenia r02 | Jawnie odziedziczone pole year |
| --- | --- | --- |
| Żółtej Ciżemki | ok. 1965 | 1965 |
| Czyżyńska | dawniej | 1890 |
| Ciemna | XVIII w. | 1450 |
| Żytnia | pocz. XX w. | 1950 |

Zachowanie różnych wartości jest celowe: sprzeczności nie zostały rozwiązane bez dowodu. Przyjęcie nowej chronologii pozostaje zadaniem migracji i audytu. Polskie etykiety źródłowe w EN/DE zachowują istniejący fallback. Etykiety pomocnicze UI są lokalizowane. Nie zmieniono dat ani opisów mastera.

## Naprawa S01-O01 (P2)

Walidator akceptuje ASCII spację wyłącznie w ścieżce istniejącego zewnętrznego URL. Parser kanonizuje ją do `%20`; nadal obowiązują HTTPS, dokładna lista hostów, zakaz danych logowania, niestandardowego portu, backslash i znaków sterujących. Authority, query, hash i lokalne URL nadal nie mogą zawierać spacji. Przywrócono m.in. `https://pl.wikipedia.org/wiki/Adama%20Chmiela`. Nie zwiększono listy hostów ani protokołów.

Liczba **91** z recenzji r01 nie została odtworzona. Bieżący master i bajtowo identyczny snapshot S00 R03 mają **90** `patron.wiki_url` ze spacją (SHA256 `62a65bb5c3593a7742e818ce8f6e9352db91e1d85660a61f3408a3f36224085c`). Test sprawdza kanonizację, jej powtórzenie i prawdziwy przycisk drawera wszystkich 90 adresów w PL/EN/DE. Imienna lista jest w `wiki_space_inventory.json`. Zmiana dotyczy składni i zachowania linków; nie potwierdza poprawności stron ani tożsamości patronów.

## Kontrole wykonawcy

Końcowy `browser_results.json`: **PASS, 23 grupy, zero page errors JS**. Test `tests/S01/run_browser_r02.cjs` uruchomiono w rzeczywistej Microsoft Edge 154.0.4258.62 przez Playwright na lokalnym serwerze HTTP obsługującym odczyt projektu. Mapa korzysta z rzeczywistego MapLibre/WebGL. Sandbox uniemożliwił uruchomienie profilu Edge; jego błąd zachowano w `browser_launch_sandbox_failure.json`. Kolejne uruchomienia odbyły się poza sandboxem po zatwierdzeniu eskalacji, z izolowanym tymczasowym profilem i serwerem zamykanym po teście.

Nowe kontrole obejmują wszystkie 1807 badge i istniejące year w rzeczywistych drawerach PL/EN/DE, wszystkie 167 różnic pól, cztery zgłoszone reprodukcje, zakres `l. 1849–1855`, circa, wiek, początek wieku, „dawniej”, konflikt liczbowych etykiet, badge bez year, year bez badge, brak daty i HTML w wielojęzycznym badge. Payload pozostaje tekstem. Dodatkowe 18 negatywnych przypadków URL sprawdza także spacje w authority/query/hash, podszywający host, credentials, port, końcową kropkę hosta, HTTP, javascript, data, kontrolne znaki i lokalne ścieżki.

Ponownie odtworzono cały zestaw r01: 150 landmarków i 450 kontroli drawerów/wyszukiwania, trzy grupy, mapa/przełącznik, wszystkie stare ID, kolizje zbiorów, osiem korpusów, nieodebrane cytaty i dokumenty, bezpieczeństwo HTML/atrybutów/URL, adapter, rozwój miasta, nawigacja mapa–archiwum–mapa, retired reader i mobilny drawer. Pierwszy nowy test zatrzymał się na niezgodnej liczbie 91 w założeniu kontroli URL; zachowano go jako `browser_results_attempt01.json`. Po porównaniu wejścia i snapshotu kontrola używa faktycznych 90; następny PASS zachowano w `browser_results_attempt02.json`. Końcowy PASS obejmuje także zrzuty czterech reprodukcji.

Obejrzano cztery zrzuty `timeline_*`, archiwum i mobilny drawer. Etykiety oraz jawne wiersze year są widoczne, bez ucięcia treści osi czasu. Zrzuty drawerów nie potwierdzają kompletnego załadowania kafli basemap; mapa była przełączana szybko między obiektami. Mobilny zrzut pokazuje załadowaną mapę. Odbiór danych mapy/WebGL wynika z osobnych kontroli aplikacji.

`preservation_results.json`: **PASS** — 61 plików danych/cache/korpusów bez zmiany hashów, 29 artefaktów r01 bez zmian, składnia sześciu JS poprawna, whitespace względem wejścia r02 poprawny. Zastane zmiany oraz równoległe pliki koordynatora/S02 są zapisane jako obserwacje, bez przypisania ich wykonawcy S01. Zmiany r02 dotyczą wyłącznie `js/render_utils.js`, `js/i18n.js`, nowych testów S01, tej wersji raportu i osobnej paczki r02.

## Bramy i przekazanie

| Warunek | Stan |
| --- | --- |
| Wejście G-BASE / REV-S00 | Oparty na niezależnie odebranym S00 R03; wejście r02 zapisane |
| Kontrole wykonawcy G-RENDER | PASS, pełny zestaw oraz nowe regresje |
| Niezależny odbiór G-RENDER r02 | **Niespełniony — oczekuje na świeżą recenzję** |
| Zachowanie danych i r01 | PASS |
| G-SOURCES, kanoniczna G-TIME, G-I18N, G-MEDIA, pełna G-RETENTION, G-AUDIT-ALL, publikacja | Nie przyznano; poza tym przydziałem |

Pełny manifest r02 zamraża frontend, testy i wszystkie artefakty paczki hashami. `repair_delta.patch` zawiera wyłącznie poprawkę r01→r02; `code_delta.patch` obejmuje cały frontend względem zachowanego wejścia S01. `evidence.json`, inwentaryzacje i uzupełnienie adaptera dokumentują zakres. `review.json` r02 zostawia się niezależnemu recenzentowi. Autor kończy **ready_for_review**, bez własnej akceptacji, integracji, commita ani publikacji.
