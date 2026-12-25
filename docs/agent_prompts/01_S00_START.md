# Pierwszy agent — stan wejściowy i kolejka prac

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S00**.

```text
Pracujesz w projekcie Cracoscope:
C:/Users/Slwstr/Desktop/ulice_krakowa

Najpierw przeczytaj:
- PLAN_SANITYZACJI_I_MERYTORYKI.md — obowiązujący plan, zwłaszcza reguły z sekcji 2, kontrakt z sekcji 3 i zakres swojego etapu;
- docs/audits/PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md;
- odpowiednią kartę w data/curation/tasks.json, jeśli rejestr już istnieje, oraz raporty wymaganych poprzedników.
Sprawdź także instrukcje AGENTS.md, jeśli występują w zakresie pracy.

Wykonaj konkretne zadanie, z kodem, artefaktami i weryfikacją, a nie sam opis proponowanych działań. Nie rozpoczynaj następnego etapu. Nie uruchamiaj innych agentów ani nowych chatów z własnej inicjatywy.

Zachowaj istniejące zmiany użytkownika. Na wejściu zapisz git status i zakres różnic; nie wykonuj resetu, czyszczenia ani automatycznego commita cudzych zmian. Zmieniaj wyłącznie przydzielone pliki. Nie uruchamiaj starego pipeline zapisującego master na bieżących danych. Nie publikuj na zewnętrznym hostingu.

Fakty z planu, OCR, cache i poprzednich raportów są kandydatami, nie dowodem. Nie wymyślaj dat, osób, cytatów, dawnych nazw, numerów stron ani licencji. Nie zastępuj braku dowodu ogólnym URL. Materiał bez rozstrzygnięcia pozostaje unresolved; propozycja bez recenzji pozostaje unreviewed.

Dla zadania powtarzalnego użyj ID podanego wraz z tym promptem. Jeśli ID nie podano, wybierz jedno zadanie przypisane twojej roli, gotowe do rozpoczęcia, według priorytetu i ID. Nie podejmuj zadania in_progress należącego do innego wykonawcy. Jeśli zakres jest niejednoznaczny lub zależności nie mają odbioru, przygotuj raport brakujących warunków i konkretne następne działanie; nie zastępuj brakującego etapu własną prowizoryczną implementacją.

Wynik wykonawcy to ready_for_review, nie accepted. Nie zatwierdzaj własnych zmian. Zapisz raport ze zmienionymi plikami, wynikami kontroli, ograniczeniami i warunkami przekazania. W odpowiedzi końcowej podaj ID zadania, ścieżki wyników oraz bramy spełnione i niespełnione.

Twoja rola: koordynator przygotowania. Wykonaj wyłącznie S00. To pierwsze zadanie; nie wymaga istniejącego rejestru ani odbioru wcześniejszej fazy.

Cel: następni agenci mają otrzymać odtwarzalne wejście, jasne zakresy i kolejkę ryzyk.

Dozwolony zapis:
- docs/audits/runs/<nowy_run_id>/ — nowy, niezmienny snapshot, manifest, raporty;
- data/curation/tasks.json — początkowy rejestr zadań, jeszcze bez zmiany faktów;
- scripts/audit_plan_baseline.py i nowe skrypty kontroli tylko do odczytu;
- scripts/requirements.txt oraz izolowane środowisko wymaganej walidacji;
- oznaczenie archiwalnego statusu w dokumentach wcześniejszego audytu, bez przepisywania ich ustaleń.
Nie zmieniaj GeoJSON, cache ani kodu aplikacji.

Wykonaj:
1. Zapisz HEAD, stan Git, diff, listę plików nieśledzonych potrzebnych do odtworzenia projektu oraz hashe plików danych i kodu. Snapshot ma obejmować faktyczną treść roboczą, także zmiany użytkownika; sam commit bazowy i patch nie wystarczą dla plików nieśledzonych. Pomiń .git, sekrety, środowiska i zbędne cache, a zakres pominięć opisz. Nie archiwizuj katalogu snapshotu wewnątrz niego samego.
2. Odtwórz bazową inwentaryzację skryptem scripts/audit_plan_baseline.py do nowego katalogu run. Nie nadpisuj raportu przeglądu z 2026-10-06.
   Zapisz imienny manifest zachowania obu GeoJSON oraz pozycji krakow_additional_landmarks.json: scoped ID, nazwy, grupy, współrzędne i hashe. Rozlicz osobno ulice, parki/zieleń, osiedla i mosty/kładki. Wejść dodatkowych i ich wyników nie licz jako dwóch zestawów odrębnych obiektów; ich powiązanie trzeba udokumentować. Wymagany jest późniejszy odbiór G-RETENTION, nie tylko porównanie liczebności.
3. Rozszerz kontrolę o typy pól, Unicode, linki, kompletność języków, geometrię i wszystkie mechanizmy zapisujące master/cache. Rozdziel potwierdzone naruszenia od podejrzanych kandydatów.
4. Utwórz kolejkę P0/P1/P2 i bootstrap rejestru zadań zgodny z sekcją 6 planu. Uwzględnij S01, S02, S03-PILOT, S03-MIGRATION, S04-A/B/C/D, S05, S06, S07, S08, pełny S08-AUDIT oraz niezależne recenzje. Zaplanuj audyt każdego obiektu obu zbiorów w osobnych partiach domyślnie po 50 (ulice S08-AUDIT-Bxxx, landmarki S08-AUDIT-Lxxx), bez losowania; szczegółowy manifest i przydziały koordynator wypełni po przygotowaniu rejestru encji. Audyt partii zależy od gotowego staging jej danych, GIS i tłumaczeń; końcowy G-RELEASE od G-RETENTION i G-AUDIT-ALL, czyli aktualnego pokrycia obu zbiorów. Nie twórz zależności kołowej ani fikcyjnych kluczy/partii. Schemat rejestru dopracuje S02; nie projektuj tutaj całego systemu dowodów.
5. Dla S01 i S02 przygotuj wypełnione karty: zakres plików, wejściowe hashe, rola wykonawcy, oddzielny recenzent, zależności, oczekiwane wyniki i bramy. Dalsze zadania oczekujące na encje lub schemat oznacz jako niegotowe; nie podawaj fikcyjnych entity_key.
6. Oznacz poprzednie deklaracje 100% weryfikacji jako archiwalne. Nie zamieniaj automatycznie wszystkich dawnych [x] na nowe dowody.
7. Sprawdź środowisko walidacji i uruchom odpowiednie istniejące kontrole. Brak Shapely i istniejący błąd literal_meaning.de potraktuj jako stan wejściowy. Zadeklaruj rzeczywiście potrzebne zależności i sprawdź ich działanie; nie naprawiaj przy okazji danych.
8. Sprawdź odtwarzalność snapshotu w nowym katalogu testowym. Porównaj hashe; nie odtwarzaj go na aktywnym katalogu użytkownika.

Rezultat:
manifest snapshotu, snapshot danych i kodu w zadeklarowanym zakresie, baseline, risk_queue.json, data/curation/tasks.json oraz REPORT.md z instrukcją odtworzenia i dokładnymi poleceniami dla S01/S02.

Warunek przekazania: G-BASE. Wszystkie pliki wejściowe nadal mają swoje hashe albo jawnie odnotowane równoległe zmiany. Zgłoś S00 jako ready_for_review i wskaż niezależną recenzję jako następny krok.
```

