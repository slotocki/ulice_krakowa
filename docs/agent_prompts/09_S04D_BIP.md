# BIP — przedmiot aktu i właściwe obiekty

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S04-D**.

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

Twoja rola: agent źródłowy S04-D. Wykonaj jedną przydzieloną paczkę po odbiorze S03.

Materiały: cache_bip_full.json i powiązane cache, rzeczywiste dokumenty BIP oraz rejestr encji. Przegląd z 2026-10-06 miał 224 kandydatów, ale rzeczywisty zakres wyznacza aktualny manifest. Nie wymuszaj 170 poprawnych przypisań.

Zapis: własna paczka, odrębne narzędzie pobierania i cache paczki. Nie ustawiaj flag has_resolution bezpośrednio w masterze.

Wykonaj:
1. Odczytaj treść dokumentu, nie tylko tytuł. Rozróżnij przyjętą uchwałę, projekt/druk, opinię, petycję, zmianę i uchylenie.
2. Dopasowanie po nazwie traktuj jako kandydaturę. Sprawdź typ obiektu, lokalizację, załącznik i tożsamość: park, rondo i ulica tego samego patrona nie są jednym obiektem.
3. Zapisz numer, organ, daty przyjęcia/ogłoszenia/wejścia w życie wyłącznie w zakresie ustalonym w dokumentach. Zapisz źródło każdej daty.
4. Zapisz dokument_url i pdf_url zgodne z rodzajem dokumentu. Ustal relacje do druku, nowelizacji i poprzedniego aktu, jeśli je potwierdzono.
5. Zweryfikuj dostępne uzasadnienie i jego pochodzenie. Jeżeli brak uzasadnienia, oznacz ten brak; nie odrzucaj z tego powodu rozpoznanego aktu i nie generuj tekstu zastępczego.
6. Jeden dokument może wiązać się z wieloma encjami, a encja z wieloma dokumentami. Zachowaj te relacje; nie wybieraj arbitralnie pierwszego wyniku.
7. Dla każdego kandydata objętego kartą zapisz decyzję i zakres wyszukiwania. Odrzucone powiązania ze starego procesu nie mogą wrócić bez nowego dowodu.

Wyniki: paczka aktów/powiązań/dowodów i REPORT.md z liczbami ustaleń, odrzuceń oraz spraw otwartych.

Bramy po recenzji: G-SOURCES, G-IDENTITY, G-TIME i G-PATCH. Zakończ ready_for_review.
```

