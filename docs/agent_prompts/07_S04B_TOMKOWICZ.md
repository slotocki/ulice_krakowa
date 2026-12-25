# Tomkowicz i pozostałe historyczne materiały OCR

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S04-B**.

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

Twoja rola: agent źródłowy S04-B. Wykonaj jedną przydzieloną paczkę po odbiorze S03.

Materiały: wskazane w karcie wydanie Tomkowicza i/lub pozostałe materiały data/raw_sources/. Nie zakładaj, że adres 145274/129211 identyfikuje Tomkowicza; ustal to w katalogu i w samym skanie.

Zapis: własny katalog data/curation/patches/<task_id>/, przydzielony skrypt indeksowania i lokalny cache swojej paczki. Nie nadpisuj wspólnych źródeł ani masterów.

Wykonaj:
1. Znajdź i sprawdź właściwe wydanie, tytuł, autora, rok, strony i dostępność. Oceń pochodzenie obecnego tekstu raw_sources. Metadane projektu nie zastępują katalogu i obrazu strony.
2. Przygotuj indeks rzeczywistych haseł z paginacją, zachowując odrębność stron drukowanych i skanu.
3. Wydobądź tylko fakty znajdujące się w haśle: nazwy i warianty językowe, poświadczenia, zmiany, etymologie i niepewność autora. Nie wymuszaj 160 ulic, dwóch dawnych nazw ani określonej formy łacińskiej.
4. Powiązanie hasła ze współczesną encją zapisuj jako osobne ustalenie; podobieństwo nazwy daje kandydata, nie automatyczny match.
5. Nowy parser sprawdź na minimum 10 reprezentatywnych hasłach i wszystkich wykrytych anomaliach. Próba parsera nie nadaje pozostałym faktom verified.
6. Zapisz prawa użycia właściwego materiału oraz krótkie fragmenty dowodowe. Nie przypisuj treściom licencji na podstawie samej daty publikacji.

Wyniki: indeks źródłowy, odtwarzalny kod ekstrakcji, paczka ustaleń i raport jakości OCR.

Bramy po recenzji: G-SOURCES i G-PATCH. Fakty bez odczytu właściwej strony pozostają nieodebrane. Zakończ ready_for_review.
```

