# Integracja odebranych zmian i przygotowanie wydania

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S08**.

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

Twoja rola: integrator. Wykonaj zakres integracji/wydania wskazany kartą S08. Wymagane są niezależnie odebrane paczki i właściwe zależności. Wydanie częściowe jest dopuszczalne, jeśli karta jawnie wskazuje jego zakres i bramy; nie pomijaj zależności potrzebnych jego zmianom.

Dozwolone zmiany: wspólne rejestry i wynikowe zbiory przez odebrany builder, przydzielone poprawki integracyjne, katalog staging oraz docs/audits/releases/<nowy_release_id>/. Nigdy nie poprawiaj merytoryki ręcznie w wynikowym GeoJSON, omijając paczki.

Wykonaj:
1. Sprawdź rzeczywisty odbiór każdej paczki, hashe, zakresy, wersję kontraktu i referencje. Recenzja nie przenosi się automatycznie na zmienione proposals lub evidence.
2. Stosuj tylko odebrane propozycje. Konflikt, brak źródła lub nieaktualna baza zatrzymuje zależne zmiany; przygotuj konkretną sprawę do rozwiązania.
3. Zbuduj pełny, zgodny zestaw wyników do staging. Przelicz liczebność na podstawie decyzji; nie wymuszaj dawnej liczby 2763. Zachowaj mapę aliasów i stare odnośniki.
   Sprawdź G-RETENTION dla obu zbiorów i mapowanie każdego wejścia dodatkowego. Zachowaj każdy park, osiedle i pozostały landmark, ich metadane/grupy, punkty i widoczność w mapie/filtrach/wyszukiwaniu/szczegółach PL/EN/DE, chyba że istnieje niezależnie odebrana decyzja zmiany zakresu. Brak dowodu opisu nie kasuje obiektu z mapy. Porównuj tożsamości i mapowania, nie tylko liczebności.
4. Wygeneruj publiczny indeks źródeł, informacje o ilustracjach oraz raporty audytu. Sprawdź, że unreviewed/rejected nie zostały zaprezentowane jako pewne fakty, a uncertain/disputed zachowują właściwy opis.
5. Wykonaj bramy wydania i odbiór UI: mapę, drawer, wyszukiwanie, czytniki, PL/EN/DE, wszystkie zmienione encje i stały zestaw regresji. Sprawdź powtarzalność builda i rozmiar/czas ładowania.
6. Przygotuj manifest z hashami, wersjami, paczkami, raportem pokrycia i znanymi ograniczeniami. Sprawdź odtworzenie poprzedniego wydania w izolowanej kopii.
7. Przygotuj spójną procedurę przełączenia wydania dostosowaną do rzeczywistego hostingu. Kolejne zapisy JSON nie są atomowym wydaniem. Nie wykonuj zewnętrznej publikacji.
8. Zapisz, co zostało integrated, a co tylko przygotowane do integracji. Nie oznaczaj wydania jako odebranego bez niezależnego review.
9. Po integracji gotowej partii jej merytoryki, GIS i tłumaczeń przygotuj wersjonowany, zamrożony staging oraz manifest dla niezależnego S08-AUDIT-Bxxx (ulice) lub S08-AUDIT-Lxxx (landmarki), domyślnie po 50 obiektów. Nie czekaj na naprawę całej bazy. Zapisz globalny hash staging i osobne odciski rekordów/encji, zależnych źródeł i istotnego renderera, umożliwiające ocenę aktualności audytu. Po kolejnych zmianach przekaż koordynatorowi listę dotkniętych encji i aspektów, także zależnych od wspólnych źródeł/parserów; nie aktualizuj sam centralnego coverage.json.
10. Końcowy odbiór G-RELEASE wymaga odebranych G-RETENTION i G-AUDIT-ALL dla wszystkich bieżących rekordów obu zbiorów oraz mapowania wejść dodatkowych, również rekordów odziedziczonych i z typem innym niż street. Porównaj końcowy zakres i zależności z rejestrem pokrycia; dodania i zmienione aspekty muszą mieć audyt lub reaudyt. Osobno rozlicz parki/zieleń, osiedla i mosty/kładki. Niezwiązana zmiana innego obiektu nie wymusza powtórki całości. Brama całości nie jest warunkiem samego stosowania częściowej paczki. Nie przeprowadzaj sam niezależnego audytu swoich poprawek; ustalenia audytora wracają do właściwych wykonawców, a po integracji poprawek do reaudytu.

Wyniki: staging, manifest wydania, raport QA, raport pokrycia i instrukcja rollbacku. Wynik: ready_for_review; G-RELEASE odbiera osobny recenzent. Dalsza publikacja wymaga konkretnego polecenia dotyczącego gotowego wydania.
```

