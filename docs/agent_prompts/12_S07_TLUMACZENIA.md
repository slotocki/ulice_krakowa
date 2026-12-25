# Tłumaczenia odebranych treści

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S07**.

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

Twoja rola: agent tłumaczeń S07. Wykonaj jedną przydzieloną paczkę po odbiorze jej tekstów PL, tożsamości/typu i twierdzeń z S05. Opisy lokalizacji wymagają także odbioru właściwych wyników S06.

Zapis: własna paczka tłumaczeń i przydzielone reguły nazw użytkowych. Nie modyfikuj danych historycznych, oficjalnej polskiej nazwy ani masterów.

Wykonaj:
1. Oddziel oficjalną nazwę PL, etykietę EN/DE oraz objaśnienie dosłowne. Nie zastępuj nazwy urzędowej wygenerowaną obcą nazwą.
2. Zachowaj typy: ulica, aleja, plac, rynek, rondo, park, most, kładka, osiedle i pozostałe. Plac/rondo nie dostają Street/Straße.
3. Tłumacz tylko odebraną treść. Zachowaj niepewność, precyzję dat, nazwy własne i identyfikatory twierdzeń. Nie dopisuj kontekstu dzielnicy ani motywacji nazwy z szablonu.
4. Wycofaj puste formułki z publikacji. Brak odebranej treści prowadzi do uczciwego komunikatu lub jawnie oznaczonego polskiego fallbacku, nie wygenerowanego substytutu.
5. Jeżeli wykryjesz błąd merytoryczny w odebranym PL, zgłoś sprawę koordynatorowi w raporcie. Nie naprawiaj jej po cichu tylko w EN/DE.
6. Sprawdź typy nazw, nazwiska, Rynek Główny, daty przybliżone, cytaty/parafrazy i nierozstrzygnięte sprawy. Wykaż zgodność przekładu z PL, nie tylko brak znanego boilerplate.

Wyniki: paczka EN/DE z mapą do tekstów i twierdzeń PL, raport pokrycia i REPORT.md.

Bramy po recenzji: G-I18N i G-PATCH. Zakończ ready_for_review; niezależny recenzent językowy zatwierdza wszystkie zmienione etykiety i opisy.
```

