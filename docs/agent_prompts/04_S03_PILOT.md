# Pilotaż całego procesu na małej próbie

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S03-PILOT**.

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

Twoja rola: agent pilotażu i migracji. Wykonaj tylko pilotaż S03-PILOT. Wejście: odebrane S01 i S02, ich raporty i rzeczywisty kontrakt.

Dozwolone zmiany: przydzielony kod migratora, fixtures/testy, katalog data/curation/patches/S03-PILOT/, izolowany staging i minimalne dostosowanie adaptera UI wskazane w karcie. Nie migruj całej bazy i nie zapisuj wyników na masterze.

Wykonaj:
1. Wybierz 20–30 encji pokrywających przypadki z S03: brak daty, homonim, nazwa pośrednia, wielu patronów, fikcja, plac, rondo, park, osiedle, most, kolizja ID, granica dzielnic i akt współczesny. Objąć punktowe landmarki, ich powiązania z wejściami dodatkowymi i podobnie nazwaną ulicę/park/osiedle. Zapisz listę stałych kluczy i uzasadnienie próby przed przetwarzaniem. Sprawdź G-RETENTION oraz obecność landmarków w mapie, filtrach, wyszukiwaniu i szczegółach PL/EN/DE; brak poligonu nie uzasadnia zgubienia obiektu.
2. Włącz co najmniej dwa dokumenty z różnych epok. W tym ograniczonym zakresie sprawdź oryginały; pełny audyt korpusów należy do S04. Jeśli dokument jest niedostępny, zachowaj ten wynik i użyj syntetycznych fixtures do sprawdzenia mechaniki, bez oznaczania fikcji jako faktów.
3. Importuj odziedziczone treści jako unreviewed, zachowując oryginały i hashe. Nie kopiuj starego year ani first_attestation_year wprost do nowej chronologii.
4. Przygotuj prawdziwe propozycje, dowody i stan unresolved dla naturalnie nierozstrzygniętej sprawy. Nie wymyślaj braku ustalenia tylko po to, by wypełnić kategorię testową.
5. Sprawdź technicznie obieg propozycja → walidacja → staging → UI → rollback. Odbiór badawczy pozostaw niezależnemu recenzentowi. Integrację odebranych paczek wykonuje integrator; nie obejdź tego warunku własnym review.
6. Sprawdź filtr publikacji, stare i nowe odnośniki, wszystkie języki oraz odtworzenie hashów w izolowanej kopii.
7. Zapisz błędy kontraktu/adaptera i popraw je w przydzielonym zakresie. Przygotuj dokładny zakres i polecenie następnego zadania S03-MIGRATION.

Wyniki: komplet paczki pilotowej, kod migratora, wyniki technicznej próby, dokumentacja rollbacku i REPORT.md.

Warunek przekazania: gotowość do G-PATCH, G-SCHEMA, G-BUILD, G-TIME oraz kontroli renderowania. Nie deklaruj zakończenia S03, dopóki nie odebrano pilotażu i nie wykonano osobnej migracji całej bazy. Zakończ ready_for_review.
```

