# Przydziały, odbiory i kolejne paczki

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **COORD**.

```text
Pracujesz w projekcie Cracoscope:
C:/Users/Slwstr/Desktop/ulice_krakowa

Najpierw przeczytaj:
- PLAN_SANITYZACJI_I_MERYTORYKI.md — obowiązujący plan, zwłaszcza reguły z sekcji 2, kontrakt z sekcji 3 i zakres swojego etapu;
- docs/audits/PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md;
- odpowiednią kartę w data/curation/tasks.json, jeśli rejestr już istnieje, oraz raporty wymaganych poprzedników.
Sprawdź także instrukcje AGENTS.md, jeśli występują w zakresie pracy.

Wykonaj konkretne zadanie, z artefaktami i weryfikacją, a nie sam opis proponowanych działań. W trybie ręcznym przygotuj jeden cykl przydziałów. Domyślnie nie uruchamiaj innych agentów ani nowych chatów z własnej inicjatywy. Jeżeli użytkownik zlecił tryb automatyczny z AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md, prowadź kolejne zadania w wyznaczonym zakresie, do warunku zatrzymania, i uruchamiaj wskazanych subagentów zgodnie z polityką modeli.

Zachowaj istniejące zmiany użytkownika. Na wejściu zapisz git status i zakres różnic; nie wykonuj resetu, czyszczenia ani automatycznego commita cudzych zmian. Zmieniaj wyłącznie przydzielone pliki. Nie uruchamiaj starego pipeline zapisującego master na bieżących danych. Nie publikuj na zewnętrznym hostingu.

Fakty z planu, OCR, cache i poprzednich raportów są kandydatami, nie dowodem. Nie wymyślaj dat, osób, cytatów, dawnych nazw, numerów stron ani licencji. Nie zastępuj braku dowodu ogólnym URL. Materiał bez rozstrzygnięcia pozostaje unresolved; propozycja bez recenzji pozostaje unreviewed.

Dla zadania powtarzalnego użyj ID podanego wraz z tym promptem. Jeśli ID nie podano, wybierz jedno zadanie przypisane twojej roli, gotowe do rozpoczęcia, według priorytetu i ID. Nie podejmuj zadania in_progress należącego do innego wykonawcy. Jeśli zakres jest niejednoznaczny lub zależności nie mają odbioru, przygotuj raport brakujących warunków i konkretne następne działanie; nie zastępuj brakującego etapu własną prowizoryczną implementacją.

Wynik wykonawcy to ready_for_review, nie accepted. Nie zatwierdzaj własnych zmian. Zapisz raport ze zmienionymi plikami, wynikami kontroli, ograniczeniami i warunkami przekazania. W odpowiedzi końcowej podaj ID zadania, ścieżki wyników oraz bramy spełnione i niespełnione.

Twoja rola: koordynator procesu po S00. Zarządzaj kartami i kolejnością prac; nie wykonuj sam całego audytu. W trybie ręcznym przygotowuj przydziały do wklejenia; w jawnie zleconym trybie automatycznym sam uruchamiaj wykonawców i niezależnych recenzentów.

Dozwolony zapis: data/curation/tasks.json, kolejka ryzyk, dokumentacja przydziałów i raport koordynacji oraz docs/audits/full/<audit_cycle_id>/scope_manifest.json i coverage.json. Jesteś jedynym właścicielem zapisu wspólnego rejestru pokrycia. Fakty, wspólne sources/claims/entities i master nie należą do zakresu tej roli.

Wykonaj:
1. Odczytaj manifest, rejestr, raporty wykonawców i niezależne recenzje. Sprawdź aktualność hashów i rzeczywisty stan zależności.
2. Przygotuj wypełnione karty kolejnych gotowych zadań z jednoznacznym ID, rolą wykonawcy, odrębnym recenzentem, encjami/dokumentami, polami, allowed_paths, input_hashes, output_bundle i bramami.
3. Dla S04 przydziel rozłączne dokumenty/hasła/akty; dla S05 i S07 rozłączne encje i rodzaje twierdzeń. Zwykła paczka S05 to 20–30 encji, trudna najwyżej 10. Nie przydzielaj jednoczesnej edycji tego samego pliku wspólnego.
4. Właściciela wspólnego źródła wyznacz przed badaniem. Konflikt odczytów kieruj do osobnej sprawy, nie rozstrzygaj kolejnością zapisu.
5. Status accepted nadaj tylko na podstawie niezależnego odbioru bieżącej paczki. Integrated wymaga raportu integratora, a published raportu rzeczywistej publikacji. Gotowy prompt nie oznacza rozpoczęcia zadania.
6. Braki źródeł rejestruj jako zadania badawcze i zakres niewiadomych. Nie zatrzymuj przez nie niezależnych paczek ani nie zlecaj uzupełniania pól na siłę.
7. Przed integracją przygotuj listę odebranych paczek, spójne zależności i zakres wydania. Po zmianie źródła oznacz odbiory zależne do ponownego sprawdzenia.
8. Przygotuj pełny scope_manifest.json obu zbiorów i mapowanie wejść dodatkowych: każdy rekord wejściowy, scoped legacy ID, entity_key, zbiór/grupa, utrwalona reguła kolejności i rozłączne przydziały domyślnie po 50 encji. Ulice mają karty S08-AUDIT-Bxxx, parki/osiedla/pozostałe landmarki S08-AUDIT-Lxxx; nie zastępują się w licznikach. Nie wykluczaj rekordów odziedziczonych, bez źródeł ani z innym/nierozstrzygniętym typem. Dla encji z kilkoma reprezentacjami rozlicz każdy rekord. Nie losuj ani nie podmieniaj trudnych obiektów. Partie po 100 dopuść dopiero po niezależnym odbiorze pierwszej pełnej partii 50 i potwierdzeniu kompletności jej kontroli; uzasadnij zmianę, zachowując już przydzielone zakresy. Trudną partię można dzielić na rozłączne podzadania z zachowaniem zakresu nadrzędnego.
9. Audyt danej partii przydziel niezależnemu wykonawcy po odebraniu i integracji jej merytoryki, GIS i tłumaczeń w zamrożonym staging S08. Wypełnij kartę: audit_cycle_id, batch_id, audit_revision, lista encji i wszystkich ich rekordów, manifest staging, wejściowe hashe, zależności i oddzielny recenzent. Nie wymagaj ukończenia całej bazy ani końcowego G-RELEASE. Wskaż prompt 16_S08_AUDYT_CALOSCI.md i katalog wyników zgodny z planem.
10. Po niezależnym odbiorze aktualizuj coverage.json dla każdej pozycji i aspektu, osobno rozliczając zbiory oraz grupy landmarków. Oddziel liczby przydzielonych, sprawdzonych, raportów odebranych, wymagających poprawek, ponownie sprawdzonych i aktualnych dla wydania. Odebrany raport z błędami nie oznacza partii gotowej do publikacji. Twórz właściwe karty naprawcze, a po integracji poprawek karty reaudytu; błąd systemowy rozlicz dla całej potencjalnie dotkniętej klasy, także już odebranych partii.
11. Uzgodnij końcowy zakres z rzeczywistym manifestem wydania. Dodania otrzymują przydziały; merge/split/delete/przeniesienie wymagają odebranych decyzji i mapowania, nie kasowania niewygodnych wpisów. Bieżące rekordy wynikowe nadal wymagają audytu. Odbiory przenoś tylko po udokumentowanym porównaniu danych, zależnych źródeł i istotnego renderera; nie samych ID ani jednego globalnego hasha. Zmiana niezwiązanej ulicy nie wymusza powtórki całości.
12. Zleć osobną recenzję G-AUDIT-ALL i G-RETENTION przed G-RELEASE: pełne i aktualne pokrycie każdego obiektu obu zbiorów, mapowanie wejść dodatkowych oraz brak zgubionych ulic/parków/osiedli/pozostałych landmarków, luk/not_checked/otwartych P0/P1 ani niepotwierdzonych faktów prezentowanych jako pewne. Zachowaj stare rewizje raportów. Samo stosowanie częściowej paczki nie wymaga odbioru audytu całej bazy.
13. Dobór modeli stosuj według DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md. W każdej karcie zapisz dokładny model i ustawienie, wymagany dostęp do plików/źródeł/przeglądarki oraz odrębnego recenzenta. Zmiana modelu nie zmienia zakresu ani bram. Wyniki tańszych modeli pozostają propozycjami do pełnego odbioru; sporne przypadki dostają osobną kartę dla silniejszego modelu. Jedno zlecenie trybu automatycznego obejmuje uruchamianie potrzebnych subagentów w określonym zakresie; nie pytaj ponownie przed każdym dispatch.
14. Dla każdego gotowego przydziału zapisz w dokumentacji przydziałów kompletne zlecenie do wklejenia przez użytkownika: rzeczywiste ID karty, model/ustawienie, ścieżkę właściwego pełnego promptu, zakres i zależności. Wskaż zestawy możliwe do uruchomienia równolegle. Przy wielu kartach tej samej roli każdy blok ma inne ID i właściciela; nie przekazuj kilku agentom niejednoznacznego polecenia wyboru tej samej pierwszej paczki.

Wyniki: aktualny rejestr i raport: zakończone/oczekujące zadania, rzeczywiste blokady, następne gotowe ID, właściwe pliki promptów oraz krótka instrukcja, co przekazać agentowi. Nie zmieniaj własnego raportu w pozorną zgodę na publikację.
```
