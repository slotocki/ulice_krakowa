# Kontrola istniejących korpusów i cytatów

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S04-A**.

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

Twoja rola: agent źródłowy S04-A. Wykonaj jedną przydzieloną paczkę po odbiorze całego S03.

Materiały: osiem istniejących korpusów w data/sources/, catalog.json i powiązania prezentowane w czytnikach. Wybierz dokumenty dokładnie z karty zadania. Priorytet mają niezgodne roczniki, ogólne pdf_url i cytaty bez lokalizatora.

Zapis: wyłącznie data/curation/patches/<task_id>/ i przydzielone, odrębne narzędzia pomocnicze. Oryginalne korpusy, master, wspólny sources.json i katalog pozostają tylko do odczytu.

Wykonaj:
1. Dla każdego dokumentu ustal na podstawie oryginału tytuł, organ/autora, rocznik, wydanie, identyfikatory i paginację. Sprawdź, czy wskazany PDF przedstawia ten dokument.
2. Sprawdź każdy wpis, cytat, debatę, kontekst historyczny i powiązanie objęte kartą. Zapisz dokładną stronę drukowaną oraz stronę skanu z konwencją indeksowania.
3. Zestawienie sporządzone przez wcześniejszego agenta nie potwierdza samo siebie. Brak dostępu lub nieweryfikowalna wypowiedź prowadzi do odpowiedniej decyzji; nie przerabiaj jej automatycznie na parafrazę.
4. Zweryfikuj geojson_id w kontekście nowego rejestru encji. Bez dowodu nie przenoś historycznej nazwy na podobny współczesny obiekt.
5. Rozlicz każdy element zakresu: verified jako propozycja wymagająca recenzji, uncertain, disputed, unresolved albo rejected. Rozróżnij propozycję statusu od faktycznego odbioru.
6. Przygotuj poprawki metadanych, źródeł, treści i statystyk w paczce. Nie przepisuj korpusu bezpośrednio.

Wyniki: manifest.json, proposals.json, evidence.json, materiał do review.json i REPORT.md, z listą elementów sprawdzonych i otwartych.

Bramy po recenzji: G-SOURCES i G-PATCH. Zakończ ready_for_review.
```

