# Supranowicz — paginacja i interpretacja dat

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S04-C**.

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

Twoja rola: agent źródłowy S04-C. Wykonaj jedną przydzieloną paczkę po odbiorze S03.

Materiały: właściwe wydanie Nazw ulic Krakowa z 1995 r., data/cache_supranowicz.json i wskazane encje. Cache jest materiałem po ekstrakcji, nie samodzielnym dowodem. Pierwsza paczka powinna uwzględnić anomalię hasła Abrahama, jeśli objęto ją kartą.

Zapis: własna paczka i przydzielony parser; nie modyfikuj bezpośrednio cache, masterów ani wspólnego rejestru źródeł.

Wykonaj:
1. Sprawdź tożsamość publikacji i skanu, paginację i dostęp do konkretnych haseł.
2. Każdemu ustaleniu przypisz odczytaną stronę i fragment. Rozdziel budowę drogi, nadanie nazwy, zmianę, poświadczenie i wydarzenia o sąsiednich obiektach.
3. Nie traktuj najstarszej znalezionej liczby ani daty w cytacie jako daty ulicy. W haśle Abrahama data zniszczenia cmentarza wymaga odrębności od datowania nazwy i traktu.
4. Zachowaj hipotezy autorki jako hipotezy. Nie zamieniaj prawdopodobnie w pewność.
5. Nie usuwaj całego źródła z encji tylko dlatego, że nazwę zmieniono po 1995 r. Zweryfikuj zakres twierdzenia: monografia może wspierać wcześniejszą historię, ale nie późniejsze wydarzenie.
6. Przygotuj indeks haseł, stron i zakresów, korekty parsera oraz propozycje odrzucenia błędnych interpretacji. Niedostępne hasła rozlicz jawnie.

Wyniki: paczka dowodów i propozycji, mapa paginacji, wyniki kontroli parsera i REPORT.md.

Bramy po recenzji: G-SOURCES, G-TIME i G-PATCH. Zakończ ready_for_review.
```

