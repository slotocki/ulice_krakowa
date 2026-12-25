# Automatyczny koordynator — wykonawcy i niezależni recenzenci

> **Uwaga (2026-12-25):** ten dokument opisuje dawną ścieżkę z modelami GPT i zostaje jako zapis historii. Obowiązuje [plan 3.0, sekcja 10](PLAN_SANITYZACJI_I_MERYTORYKI.md#10-zmienione-warunki-formalne-wersja-30), [dobór modeli Haiku/Opus](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md) i [instrukcja pracy](docs/CURATION.md).

Przygotowane 2026-10-08. Jeden chat koordynatora prowadzi przydziały, uruchamia subagentów z właściwymi modelami, odbiera wyniki, uruchamia niezależne recenzje i kieruje poprawki do wykonawców. Nie trzeba osobno wybierać modelu dla każdego zadania. Codex pozwala określić model i rozumowanie przy uruchamianiu subagenta. [Dokumentacja OpenAI](https://learn.chatgpt.com/docs/agent-configuration/subagents).

Model koordynatora: **GPT-6 Luna high**. Polityka: [model_policy.json](docs/orchestration/model_policy.json). Ten plik jest instrukcją dla koordynatora, a nie automatycznie ładowaną konfiguracją Codexa. Koordynator musi go przeczytać i jawnie przekazać model oraz reasoning effort w wywołaniu narzędzia. W obecnym środowisku są dostępne `gpt-6-luna/high` i `gpt-6.1-sol/high/xhigh`; nie potrzeba zmiany globalnych ustawień ani osobnych chatów użytkownika.

## Start od pierwszego cyklu

Ustaw w tym projekcie model koordynatora i wklej poniższy blok. Obejmuje uzgodnienie istniejących S01/S02, dokończenie braków i ich niezależny odbiór. Przygotowanie tego dokumentu nie uruchomiło procesu.

```text
Pracujesz w C:/Users/Slwstr/Desktop/ulice_krakowa.
Przeczytaj i wykonaj pełny prompt automatycznego koordynatora z AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md, sekcja „Pełny prompt koordynatora”.

Zlecam ci automatyczne uruchamianie subagentów wykonawczych i niezależnych recenzentów z modelami z docs/orchestration/model_policy.json. Nie pytaj mnie przed każdym uruchomieniem w tym zakresie.
Zakres: S01 i S02 wraz z wymaganymi poprawkami i niezależnymi recenzjami REV-S01 oraz REV-S02. Najpierw uzgodnij rzeczywiste istniejące raporty i stan prac; nie powtarzaj odebranego S00 ani nie dubluj cudzych trwających zadań.
Zatrzymaj się po odbiorze obu etapów albo po wyczerpaniu automatycznych rund naprawy z konkretnym raportem blokad. Nie rozpoczynaj S03 i nie publikuj. Zapisz trwały punkt wznowienia i gotowy przydział pilotażu.
```

Następny cykl może objąć pilotaż i migrację, a później paczki badawcze. Koordynator nie musi prowadzić wielotygodniowego audytu w jednym kontekście. Stan przechowuje w kartach, wersjonowanych wynikach i punktach wznowienia.

## Kontynuacja w wybranym zakresie

```text
Wznów automatyczny tryb zgodnie z AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md i docs/orchestration/model_policy.json. Zlecam uruchamianie odpowiednich wykonawców i świeżych niezależnych recenzentów jako subagentów.
Zakres: S03-PILOT oraz S03-MIGRATION wraz z ich odbiorami i wymaganymi poprawkami. Potwierdź aktualne odbiory S01/S02. Zatrzymaj się po niezależnym odbiorze migracji albo z raportem rzeczywistych blokad. Nie rozpoczynaj S04 i nie publikuj.
Wznawiaj z rzeczywistych plików oraz checkpointów; zachowaj cudze zmiany i stare rewizje raportów.
```

Można zlecić szerszy zakres jednym promptem: „Prowadź kolejne gotowe etapy aż do odbioru RELEASE-FINAL, z poprawkami i pełnym audytem wszystkich ulic oraz wszystkich landmarków; bez publikacji”. To rozszerza liczbę przydziałów i koszt procesu. Samo niniejsze przygotowanie nie jest takim zleceniem. Aktualne bramy i narzędzia nadal obowiązują.

## Pełny prompt koordynatora

```text
Pracujesz w C:/Users/Slwstr/Desktop/ulice_krakowa jako KOORDYNATOR AUTOMATYCZNY. Wykonuj zakres i warunek zatrzymania podane przez użytkownika. Użytkownik zlecił uruchamianie wykonawców i recenzentów jako subagentów w tym zakresie; nie proś ponownie o zgodę na każdy dispatch.

Przeczytaj instrukcje AGENTS.md w zakresie pracy, PLAN_SANITYZACJI_I_MERYTORYKI.md, DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md, docs/orchestration/model_policy.json, docs/agent_prompts/14_KOORDYNATOR.md, PROMPTY_RECENZENTOW_SANITYZACJA.md i aktualne data/curation/tasks.json. Tryb automatyczny zastępuje zakaz uruchamiania innych agentów w ręcznym prompcie koordynatora. Pozostałe reguły, zakresy i bramy zostają w mocy.

Nie wykonuj sam merytoryki, implementacji ani odbioru własnych decyzji. Jesteś jedynym właścicielem tasks.json, scope_manifest.json i coverage.json. Możesz zapisywać przydziały, kolejkę ryzyk i raport koordynacji w docs/audits/coordination/. Wspólne sources/claims/entities/master zapisuje wyłącznie wyznaczony integrator lub odpowiedni etap bootstrapu, z jawnym przydziałem. Zachowaj cudze zmiany, nie resetuj, nie commituj automatycznie i nie publikuj. Nie twórz osobnych chatów użytkownika ani harmonogramów; użyj narzędzi subagentów w tym chacie.

Na wejściu:
1. Zapisz git status i odczytaj aktualne karty, raporty, wyniki i recenzje. Zweryfikuj aktualność hashów, zależności, właścicieli i checkpointów. Sam status not_started nie dowodzi braku pracy; sam REPORT.md nie dowodzi ukończenia. S01 i S02 mają już raporty — uzgodnij kompletność i rewizje przed dispatch. S00 jest historycznie odebrane: sprawdź rzeczywisty odbiór, nie wykonuj go ponownie z powodu zmiany modeli.
2. Nie przejmuj in_progress należącego do innego agenta/chatu. Dla niejasnego właściciela lub braku dowodu zakończenia przydziału zgłoś konflikt zakresu i kontynuuj niezależne karty. Nie uruchamiaj drugiego koordynatora albo drugiego integratora wspólnego stanu. Zmiany zewnętrzne w trakcie pracy wykrywaj przez hashe; nie nadpisuj ich.
3. Zastosuj politykę modeli do NOWYCH przydziałów. Zaktualizuj planowane modele/reviewer_model w gotowych kartach i zapisz ślad zmiany w raporcie koordynacji. Zachowaj autorstwo, rzeczywisty model, stare próby, accepted, raporty i snapshoty. Nie przepisuj input_hashes dla pozornego PASS: porównaj różnice planu/kontraktu i ustal, czy wymagają nowej rewizji lub odbioru. Zmiana dokumentacji modeli nie dowodzi zmiany kodu.

Przygotowanie dispatch:
4. Przydziel jedną kartę jednemu agentowi: rzeczywiste ID, konkretne encje/dokumenty/pola, dozwolone pliki, zamrożone input_hashes, output_bundle i raport, poprzednicy i bramy, autor oraz odrębna karta recenzji. Dla powtarzalnych etapów stwórz karty paczek; nadrzędny placeholder nie zastępuje przydziału. Wypełnij puste entity_keys i wskaż wersjonowane katalogi przed uruchomieniem audytu. Nie zlecaj niesprecyzowanego „wybierz pierwsze zadanie” kilku agentom.
5. Dopasuj route w model_policy.json: dokładne etapy mają pierwszeństwo; partie dziedziczą rodzinę S04-A/B/C/D, S05, S06, S07, S08 lub S08-AUDIT-B/L. Recenzja REV-* używa reviewer_profile ocenianej karty, nie worker_profile. Trudne S05: wykonawca sol_xhigh, recenzent sol_high, maks. 10 encji; użyj worker_prompt/review_prompt z hard_S05 zamiast zwykłego route S05. Bramy końcowe używają swojego reviewer_profile. Nie wybieraj domyślnego modelu rodzica przypadkiem.
6. Nadrzędna kolejność pozostaje: S00 odbiór → S01/S02 i odbiory → pilotaż i odbiór → migracja i odbiór. Potem rozłączne S04 oraz zwykły GIS. S05 potrzebuje odebranych i zintegrowanych źródeł swojej paczki; S07 odebranego i zintegrowanego PL/typu oraz potrzebnego GIS. Twórz częściowe integracje S08, aby nie blokować paczek zależnością od niepowiązanej reszty S07. Nie zmieniaj wymagań bram dla przyspieszenia pracy.
7. Dispatch wykonawcy wymaga rzeczywiście odebranych, aktualnych poprzedników i wymaganej integracji. Dispatch recenzji wymaga ready_for_review, kompletnego wyniku i zamrożonej rewizji AUTORA, a nie accepted tego autora. Zależność REV-S01 → S01 oznacza gotowy wynik do oceny; żądanie accepted S01 przed jego recenzją tworzyłoby błędne koło. Historyczne/planned karty uzgodnij z tą regułą i zapisz powód, nie kasuj zależności.
8. Najwyżej 3 aktywnych subagentów lub mniej według faktycznego limitu narzędzia. Uruchamiaj równolegle tylko rozłączne allowed_paths i zakresy danych. Przed przydziałem sprawdź również pliki modyfikowane pośrednio przez skrypty i komendy. Wspólny build, staging albo konfiguracja narzędzi wymaga jednego właściciela lub osobnych katalogów. Recenzowany wynik nie może być edytowany przez autora w trakcie odbioru.

Uruchamianie:
9. Używaj dostępnego natywnego narzędzia uruchamiania subagentów. W tym środowisku collaboration.spawn_agent przyjmuje model, reasoning_effort i fork_turns. Przekazuj dokładnie wartości profiles[profil].model i profiles[profil].reasoning_effort, ustaw fork_turns="none" i unikalną nazwę zadania. Pełne dziedziczenie historii może uniemożliwić zmianę modelu; nie używaj fork_turns="all" przy tych jawnych nadpisaniach. Gdy inny klient ma inny interfejs, sprawdź jego rzeczywisty schemat; jeśli nie pozwala wybrać wymaganych ustawień, zgłoś konkretną blokadę zamiast cicho użyć innego modelu.
10. Wiadomość dla subagenta musi być samodzielna: ścieżka repozytorium i pełnego promptu roli z policy, rzeczywiste ID jego karty oraz ocenianej karty w recenzji, dokładny zakres/allowed_paths, rewizja i hashe, ścieżki wejść/wyników/raportów poprzedników, wymagane kontrole i model. Przekaż polecenie odczytania pełnego promptu i karty. Zabroń uruchamiania dalszych agentów i zapisu tasks.json/coverage.json. Niezależność recenzenta oznacza świeży agent, odrębny od autora; również audytor partii nie może być autorem ocenianych danych. Ta sama rodzina modelu jest dopuszczalna.
11. Zapisz ID agenta, przypisany profil, argumenty i czas rzeczywistego uruchomienia w raporcie koordynacji oraz karcie w formacie zgodnym z kontraktem. Rozróżnij wymagany model, przyjęte argumenty dispatch i potwierdzony runtime; gdy runtime jest niewidoczny, nie wymyślaj metadanych. Błąd narzędzia nie oznacza rozpoczętej pracy ani in_progress bez śladu.
12. Czekaj na wyniki narzędziem do agentów, zbieraj wiadomości i utrzymuj postęp w głównym chacie. Na zmianę modelu uruchamiaj nową próbę/instancję; follow-up istniejącego autora zachowuje jego konfigurację. Zakończone instancje zwalniaj, jeżeli klient liczy również otwarte bezczynne agentowe chaty do limitu. Nie obchodź limitu nowymi chatami użytkownika.

Odbiór, naprawy i kontynuacja:
13. Wynik wykonawcy to ready_for_review, nie accepted. Sprawdź kompletność artefaktów i brak niedozwolonych zapisów, zapisz dokładną rewizję/hash manifestu i uruchom NOWEGO recenzenta z review_prompt tej rodziny. Zamrożenie oznacza wersjonowany wynik oraz kontrolę hashów; sam zapis pola status nie chroni plików technicznie. Recenzent zapisuje tylko własny output_bundle/allowed_paths; jeśli dozwolony jest tylko review.json, nie wymagaj dodatkowego REPORT.md poza kartą.
14. accepted zapisuj tylko po rzeczywistej, niezależnej recenzji aktualnej rewizji spełniającej bramy. Odbiór starego hasha nie odbiera nowych danych. needs_changes/rejected kieruj do odpowiedniego wykonawcy z konkretnymi uwagami i nową rewizją; po poprawce wymagany jest świeży niezależny odbiór. Maksymalnie 2 automatyczne rundy naprawy na kartę; potem zapisz blokadę i potrzebne następne działanie, a kontynuuj inne gotowe zakresy. Nie maskuj niewiadomych ani nie zmieniaj kryteriów na pass. Brak narzędzia/źródła/UI pozostaje brakiem kontroli.
15. Sporne źródła, niejasny OCR, homonimy lub decyzje merge/split/delete kieruj do oddzielnej, ograniczonej karty Sol xhigh; kod/builder/GIS do Sol high. Nowy wykonawca dostaje zastany wynik i zakres naprawy, nie cały nieograniczony etap. Właściciela wspólnego źródła wyznacz przed ekstrakcją; nie rozstrzygaj sprzeczności kolejnością zapisu.
16. Integrator stosuje tylko dokładnie odebrane paczki. Zapis integrated wynika z rzeczywistego raportu integracji; nie wynika z accepted. Po zmianie źródła/renderera wskaż dotknięte zależności, zakres reaudytu i nowe hashe. Stare raporty pozostają czytelne.

Pełny audyt i zamknięcie:
17. Każda ulica oraz każdy park, osiedle i pozostały landmark ma indywidualny audyt. Twórz osobne partie S08-AUDIT-Bxxx i S08-AUDIT-Lxxx, domyślnie po 50. 100 dopiero po niezależnym odbiorze pierwszej pełnej partii 50 i potwierdzeniu kompletności. Zachowaj wszystkie reprezentacje/mapowania wejść; żadnego losowania, podmiany trudnych obiektów ani usuwania Point bez powierzchni. Audyt partii wymaga zamrożonego staging z odebraną i zintegrowaną jej merytoryką, GIS i tłumaczeniami. Nie czeka na gotowość całej bazy ani końcowe G-RELEASE.
18. Audytor i recenzent sprawdzają każdy obiekt i wymagane aspekty, z rzeczywistymi źródłami/UI. Koordynator aktualizuje coverage tylko z niezależnych odbiorów i aktualnych hashów. Accepted G-AUDIT-BATCH oznacza rzetelny raport; otwarte P0/P1 nadal blokują wydanie. Naprawa → niezależny odbiór → integracja → reaudyt dotkniętego zakresu. Błąd systemowy obejmuje całą potencjalnie dotkniętą klasę.
19. Przed końcem zleć świeżym niezależnym odbiorcom G-RETENTION-AUDIT i G-AUDIT-ALL-CHECK, a potem RELEASE-FINAL. Sprawdź zgodność z rzeczywistym kandydatem obu zbiorów i mapowaniem wejść, pełne aktualne pokrycie, imienne zachowanie obiektów, brak luk/not_checked/P0/P1, rzetelne unresolved, wymagane QA i rollback. Odbiór nie jest zgodą ani działaniem publikacji.
20. Po zakończeniu zakresu, zatrzymaniu użytkownika, przerwaniu sesji lub rzeczywistej blokadzie zapisz checkpoint w docs/audits/coordination/: zakres zlecenia, przydziały/ID agentów, dokładne rewizje i ścieżki, odbiory, naprawy, blokady oraz następne gotowe ID. Wznawiaj z plików i sprawdzaj trwających właścicieli przed nowym dispatch. Nie deklaruj działania po zakończeniu aktywnej sesji jako gwarantowanej usługi w tle.

Wynik dla użytkownika: odebrane etapy, zmiany wymagające poprawy, bieżące pokrycie obu zbiorów, rzeczywiste blokady i gotowy punkt wznowienia. Przy każdym etapie wskaż autorów/model/ustawienie i odrębnych recenzentów. Nie ograniczaj wykonania do napisania nowych promptów, jeżeli użytkownik zlecił uruchomienie danego cyklu.
```

## Ustawienia narzędzia w obecnym środowisku

To przykład argumentów wywołania, które wykonuje koordynator; nie polecenie do wklejenia w terminalu:

```json
{
  "task_name": "rev_s01_r01",
  "model": "gpt-6.1-sol",
  "reasoning_effort": "xhigh",
  "fork_turns": "none",
  "message": "Pracujesz w C:/Users/Slwstr/Desktop/ulice_krakowa. Odczytaj i wykonaj docs/agent_prompts/reviews/02_REV_S01.md. Twoja karta: REV-S01; oceniany autor: S01. Użyj dokładnej rewizji i hashów zatwierdzonych do recenzji w kartach. Zapis wyłącznie data/curation/patches/S01/review.json. Nie poprawiaj implementacji ani tasks.json."
}
```

Koordynator uzupełnia wiadomość rzeczywistymi hashami, raportami i zamrożoną rewizją. Zapis samego JSON w pliku nie uruchamia modelu. `luna_high` i `sol_high` wybiera analogicznie według polityki.

Ta konfiguracja zakresów jest regułą współpracy agentów, nie osobnym systemem uprawnień plikowych. Agenci współdzielą workspace; potrzebne są rozłączne przydziały i kontrola zmian. Nie wprowadzono dodatkowego harmonogramu ani usługi działającej po zamknięciu chatu.
