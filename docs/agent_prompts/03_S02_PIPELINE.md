# Schemat dowodów, paczki i deterministyczny build

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S02**.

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

Twoja rola: agent pipeline, działający także jako integrator początkowego rejestru encji w granicach S02. Wykonaj wyłącznie S02 po odbiorze S00.

Zakres: schematy, data/curation/ poza cudzymi paczkami, nowe moduły pipeline, potrzebne testy i izolowane zmiany dawnych skryptów wskazane w karcie. Nie zmieniaj treści faktów ani produkcyjnych GeoJSON. Nie edytuj modułów UI należących do S01.

Wykonaj:
1. Zaimplementuj kontrakt sekcji 3 planu: encje, źródła, twierdzenia, daty, statusy, patronat, wiele źródeł, dokumenty, metadane ilustracji i paczki. Opracuj walidowane schematy JSON oraz przykłady syntetyczne.
2. Przydziel stałe entity_key i utwórz mapę scoped legacy ID. Zmiana nazwy/dzielnicy/typu nie może przeliczać klucza. Kolizje między ulicami i landmarkami wpisz jako sprawy; nie scalaj ich automatycznie.
3. Dostosuj bootstrap tasks.json bez utraty kart, hashów i poprzednich raportów. Spisz decyzje kontraktowe w CONTRACT.md, żeby agenci korzystali z jednego formatu.
4. Zaimplementuj walidator paczek i builder do staging. Wymagaj zgodności hashów i zakresu, poprawnych referencji, decyzji recenzenta oraz listy już zastosowanych paczek. Nie dodawaj ściany ostrzeżeń kończącej się PASS mimo niespełnionej bramy.
5. Odizoluj stare mechanizmy nadpisujące master. Usuń z aktywnego przepływu rok urodzenia jako rok ulicy, automatyczne źródło Supranowicz, zastępcze biogramy i utratę wszystkich źródeł poza pierwszym. Zachowaj przydatne kontrole struktury, geometrii i rozmiaru.
6. Przetestuj: dwa identyczne buildy, powtórne zastosowanie paczki, konflikt, błędną encję, brak zależności/odbioru, wiele źródeł i ponowne działanie dawnych etapów. Dawne skrypty uruchamiaj tylko na odizolowanych fixtures/snapshotach, nigdy na bieżącym masterze.
7. Przygotuj polecenia uruchomienia migratora/builda/walidatorów i kontrakt adaptera dla S03.
8. Zdefiniuj w CONTRACT.md i schematach formaty pełnego S08-AUDIT: scope_manifest.json, batch_manifest.json, results.json, findings.json, progress.json, review.json i coverage.json. Określ odciski rekordów/encji, źródeł i istotnego renderera oraz ślad przeniesienia odbioru na nowe wydanie. Na syntetycznym zakresie sprawdź wykrywanie brakującego rekordu, nakładania przydziałów, nieaktualnej zależności i not_checked. Przyjęty raport audytu z błędami musi być odróżniony od gotowości do publikacji. Nie przydzielaj rzeczywistych partii ani nie przeprowadzaj audytu w S02; to późniejsze zadania koordynatora i audytora.
9. Kontrakt/build/walidacja obejmują ulice, wszystkie parki/osiedla/pozostałe landmarki i mapowanie pozycji wejść dodatkowych. Zachowaj ich metadane, grupy, stare linki i geometrię Point albo odebrany odpowiednik w kontrakcie. Nie wymagaj length_meters ani powierzchni dla punktowego obiektu. Zaimplementuj G-RETENTION: imienne rozliczenie przed/po, wykrywanie usunięcia/podmiany obiektu nawet przy tej samej liczebności. Sprawdź na syntetycznych przypadkach zniknięcie parku, podmianę osiedla, ulicę i park o podobnym ID/nazwie oraz punkt bez poligonu. Rejestr audytu rozdziela oba zbiory i grupy landmarków; karta zadania zapisuje dokładny model, ustawienie rozumowania i wymagany dostęp do narzędzi zgodnie z dokumentem doboru modeli.

Wyniki: schematy, rejestr encji, kod walidatora i buildera, testy, CONTRACT.md, przykładowa paczka oraz docs/audits/tasks/S02/REPORT.md.

Bramy: G-SCHEMA i G-BUILD. Nowy build działa na odebranych paczkach; samo istnienie danych w cache nie stanowi odbioru. Zakończ ready_for_review.
```

