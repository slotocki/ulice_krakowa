# Migracja strukturalna całej bazy po pilotażu

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S03-MIGRATION**.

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

Twoja rola: integrator migracji strukturalnej. Wykonaj S03-MIGRATION dopiero po niezależnym odbiorze S03-PILOT. Jeśli jego odebrane zmiany nie zostały jeszcze zastosowane, ich kontrolowana integracja jest pierwszą częścią tego zadania.

Zakres: odebrany migrator, rejestry data/curation/, wersjonowany staging i raport migracji. Nie publikuj, nie nadpisuj bieżących GeoJSON i nie wykonuj zbiorowej naprawy faktów.

Wykonaj:
1. Sprawdź raport pilotażu, jego review, kontrakt S02 oraz zgodność wejściowych hashów. Zastosuj tylko odebrane pilotowe propozycje przez builder do rejestrów/staging i zapisz manifest integracji; jeśli już je zastosowano, sprawdź ten manifest. Różnice od snapshotu wymagają jawnego uzgodnienia z aktualnym stanem, nie resetu.
2. Uruchom odebraną migrację na całym przydzielonym wejściu. Wszystkie odziedziczone ustalenia bez indywidualnego odbioru zachowują unreviewed; już odebrane pilotowe ustalenia zachowują swój status i dowody.
3. Zachowaj każdy rekord, oryginalne wartości, scoped legacy ID, mapę nowych kluczy i historię. Żaden rename, merge, split ani delete nie wynika wyłącznie ze strukturalnej migracji.
   Rozlicz imiennie oba GeoJSON, wszystkie parki/osiedla/pozostałe landmarki i każdą pozycję wejść dodatkowych. Zachowaj grupy/metadane, punkty, linki i obecność w UI; porównanie samych liczebności nie wystarcza. Brak źródła lub poligonu nie usuwa istniejącego obiektu. Zapisz raport G-RETENTION z mapowaniem każdego wejścia do wyniku.
4. Zbuduj zgodny staging z filtrem publikacji i odrębnym archiwum odziedziczonych treści. Nie udawaj pełnej bazy zweryfikowanych faktów.
5. Sprawdź referencje, kompletność odwzorowania wejścia, liczbę encji i rekordów, czytniki oraz stare/nowe linki. Sprawdź powtórzenie migracji i izolowany rollback.
6. Przygotuj manifest z liczbami unreviewed/verified/unresolved, hashami i poleceniami wznowienia. Wskaż rozłączne zakresy do przydzielenia agentom S04 oraz S06.

Wyniki: zmigrowane rejestry, staging, mapa zgodności, raport pokrycia i docs/audits/tasks/S03-MIGRATION/REPORT.md.

Bramy: G-SCHEMA, G-BUILD, G-RETENTION i odtwarzalność z G-BASE. Sam import nie odbiera historii i nie kończy audytu. Zakończ ready_for_review; S03 jest gotowe dopiero po odbiorze tej migracji.
```

