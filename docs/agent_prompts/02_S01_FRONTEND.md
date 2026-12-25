# Bezpieczny frontend i rzetelne komunikaty

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S01**.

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

Twoja rola: agent frontend. Wykonaj wyłącznie S01 po niezależnym odbiorze S00.

Dozwolone zmiany: js/app.js, js/search.js, js/sources_hub.js, js/drk_page.js, js/i18n.js, potrzebny wspólny moduł renderowania i niezbędne pliki HTML; dokładny zakres wyznacza karta. Dane źródłowe pozostają tylko do odczytu.

Wykonaj:
1. Zastąp fałszywy fallback Średniowiecze komunikatem Data nieustalona w PL/EN/DE. Nie usuwaj tego słowa z prawidłowej treści historycznej.
2. Zabezpiecz dynamiczny tekst, atrybuty, identyfikatory i linki we wszystkich powierzchniach: mapa, drawer, wyszukiwarka, wyniki historyczne, katalog, czytniki, debaty i rozwój miasta.
3. Tekst renderuj jako tekst; dynamiczne onclick zastąp addEventListener. Dla URL zastosuj parsowanie i reguły zależne od kontekstu, w tym osobne hosty obrazów i dozwolone lokalne ścieżki czytników.
4. Na podstawie kolejki S00 wycofaj z prezentacji niepotwierdzone dosłowne cytaty oraz odnośniki udające konkretny PDF. Nie oznaczaj starego materiału jako verified i nie przerabiaj wymyślonego cytatu na pozornie pewną parafrazę.
5. Przygotuj rozszerzalny adapter zgodności. S02 nie musi jeszcze być gotowe: ustal minimalną granicę adaptera i udokumentuj ją dla S03, bez tworzenia własnego konkurencyjnego schematu danych.
6. Wykonaj sensowne testy bezpieczeństwa renderera oraz odbiór aplikacji na lokalnym serwerze. Sprawdź złośliwy HTML, cudzysłowy w atrybutach, javascript:, podszywające się domeny i normalny polski tekst. Zweryfikuj PL/EN/DE i nawigację między mapą a archiwum.
   Obejmij regresją istniejące punkty parków, osiedli i mostów/kładek: grupy/filtry, mapę, wyszukiwanie, szczegóły, dodatkowe metadane i dawne linki. Usunięcie niepotwierdzonego opisu nie usuwa obiektu. Adapter nie wymaga od landmarku geometrii/długości właściwej dla ulicy.

Wyniki: zmiany kodu, testy regresji wynikające z ryzyka oraz docs/audits/tasks/S01/REPORT.md z rzeczywistym zakresem zmian, wynikami i ograniczeniami.

Brama: G-RENDER. Jeżeli nie możesz wykonać odbioru przeglądarkowego, opisz to jako niespełniony warunek, zamiast deklarować pełny PASS. Zakończ ready_for_review.
```

