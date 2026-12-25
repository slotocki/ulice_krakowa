# S02 — ostatnia automatyczna naprawa r03

**Status autora: ready_for_review.** Druga i ostatnia automatyczna runda naprawy. Autor `/root/repair_s02_r03` nie nadaje accepted. Oceniane uwagi: F01/F02/F03 z niezależnej recenzji r02; wszystkie wcześniejsze R01–R08 zachowano i objęto regresją.

Wymagany dispatch: `gpt-6.1-sol/high`, `fork_turns=none`, zgodnie z polityką modeli 1.2.0. Narzędzia nie udostępniają pomiaru faktycznego modelu/effort runtime; pola pozostają null/unresolved. Dostęp do przydzielonych plików, testów i walidatorów był dostępny. Przeczytano plan 2.4, policy 1.2.0, dobór modeli, pełny prompt S02, kartę S02, obie recenzje, raporty i kontrakty r01/r02 oraz przegląd planu. W zakresie projektu nie znaleziono AGENTS.md. Nie uruchamiano dalszych agentów.

Stan wejścia, git status, hashe i kopie kodu są w `data/curation/patches/S02/r03/entry_state.json`, `entry_diff.patch`, `entry_code/`. Zachowano zastane zmiany użytkownika. `tasks.json` jest własnością koordynatora i był tylko odczytywany. Historyczne r01/r02, obie recenzje, mastery i rejestry pozostały bajtowo zgodne. Nie uruchomiono S03, migracji faktów, produkcyjnego builda, commitów ani publikacji.

## Naprawy i dowody

| Uwaga | Zmiana | Wynik kontroli |
| --- | --- | --- |
| F01, P1 | Oba warianty zależności rozwiązują się do bieżącej przyjętej karty etapu i właściwej karty recenzji. Wymagane są dokładna revision, accepted bramy, cztery główne artefakty, cały zamrożony manifest i każdy jego wpis, z kontrolą hashów i rozmiarów. | Pełne dependency_check/accepted_base przyjmują syntetyczny stan kart nad rzeczywistymi 269 zamrożonymi artefaktami r02. Odrzucają tylko seed/sources, brak każdego wymaganego pinu, same cztery piny główne oraz drift kodu, także po zmianie jego pinu w receipt. |
| F02, P1 | author_id jest identyczne z author_agent_id karty i author_id manifestu. Recenzent jest zgodny z przydziałem i odrębny od rzeczywistego autora. Manifest/karty/receipt wskazują ten sam etap, rewizję i odbiór. | Obcy deklarowany autor oraz ukryty samoodbiór odrzucone przez oba warianty adaptera. Brak metadanych karty oraz podmienione task/revision/author manifestu są odrzucane. |
| F03, P2 | People ma unikalne rzeczywiste person_id; multiple_people ma co najmniej dwie różne osoby. Schemat odrzuca identyczne obiekty i powtórzone listy claimów; dedication odpowiada całemu zbiorowi odrębnych osób. | Identyczne kopie i kopie z różnym name/claim_ids są odrzucone w pełnej walidacji, builderze i rzeczywistym bundle CLI; również kandydacki patronage nie może powielać ID. Dwie różne osoby z własnymi poprawnymi referencjami publikowane raz każda. Brakująca/obca/duplikowana lista dedykacji odrzucona. |

Zmienione źródła: `scripts/curation/{core,packages,schema_definitions}.py`; kontrolki/fixtures: `tests/S02/{fixtures,test_pipeline,test_repair_r02,test_repair_r03}.py`; schematy: wspólny `contract.schema.json` i nowy `revision_manifest.schema.json`. Dokładny diff względem wejścia obejmuje również schematy i znajduje się w `r03/assigned_diff.patch`; imienny wykaz w `changed_files.json`. CONTRACT r03 doprecyzowuje wcześniejsze dokumenty, pozostawione bez zmian.

Nowy `revision_manifest` ma obowiązkowe task_id/revision/status/author_id oraz niepuste artifacts[path]={bytes,sha256}; metadane historii/dispatch pozostają rozszerzalne. Wszystkie wpisy manifestu są obowiązkowymi pinami receipt. Dodatkowe piny recenzenta także są sprawdzane. Brak jawnych metadanych zamrożenia w karcie blokuje zależność, zamiast tworzyć domyślny odbiór.

## Weryfikacja

Python 3.13.7, jsonschema 4.26.0. **90 testów, 0 failures, 0 errors, exit 0**, końcowe wykonanie 48.935 s, `r03/tests_final.log`: 54 wcześniejsze, 24 z naprawy r02 i 12 nowych. Przed finalnym wykonaniem dostosowano stare dane testowe, które miały pustą listę dla kind=person/multiple_people. Ich pierwotny cel zachowano: poprawne typy schematu oraz odrzucenie patronatu bez dedykacji. Test braku zależności nadal usuwa konkretny etap, mimo dodania osobnej karty recenzji do fixture. Wstępne przerwane wykonania nie są PASS; `tests_initial.log` jest wyłącznie zapisem próby. Końcowy komplet jest źródłem wyniku.

Wszystkie 15 zapisanych kontroli w `checks.json` mają oczekiwane kody. CLI registry/sources/tasks/bundle/package/stage_receipt/revision_manifest i retention dały 0. Dwa rzeczywiste buildy CLI dały 0 i wszystkie 9 plików identyczne bajtowo, `determinism.json`. Collision removed dał oczekiwany 1 i brak stagingu, preserved dał 0 i zachował historyczne ID/linki. Syntetyczny audit z P1 dał oczekiwany 1: reports_accepted=true, publication_ready=false. Pełna suite obejmuje idempotencję paczek, konflikty, zakresy, niezależne odbiory, ilustracje/osoby/metryki, finding evidence, relacje oraz dwukrotne wykonanie kopii 14 zablokowanych mutatorów. Nie osłabiono wcześniejszych ośmiu napraw.

`verification.json`: **176/176** hashów i rozmiarów snapshotu S00 zgodnych; migrator tożsamości ponownie daje identyczny rejestr; **195/195** chronionych plików masterów/rejestrów/historii zgodnych z wejściem; tasks.json ma identyczny hash. Izolowana kopia **269/269** rzeczywistych zamrożonych wpisów r02 jest zgodna. Zmiana aktywnego kodu nie aktualizuje starego manifestu; jego testowa kopia zachowuje ocenione bajty. Nie przyjęto rzeczywistych kart przez syntetyczne statusy fixture. Git diff --check dla przydzielonych katalogów kod/schema/test dał 0.

## Bramy i przekazanie

- G-SCHEMA: techniczne warunki wykonawcy PASS; niezależny odbiór r03 oczekuje.
- G-BUILD: techniczne warunki wykonawcy PASS; niezależny odbiór r03 oczekuje.
- Techniczny mechanizm G-RETENTION i formaty S08: wcześniejsze naprawy zachowane i regresje PASS.
- Unresolved: niezależna decyzja końcowego recenzenta r03, pomiar rzeczywistych parametrów runtime. Nie pozostała znana niewykonana naprawa F01–F03; to deklaracja autora do niezależnego sprawdzenia.
- Deferred/poza zakresem: produkcyjne G-RETENTION/UI, GIS/topologia, prawdziwość historii/praw do obrazów, S03, G-AUDIT-ALL oraz G-RELEASE i publikacja.

Koordynator zapisuje author_agent_id=`/root/repair_s02_r03`, current_revision=`r03`, review_task_id=`REV-S02-R03`, ścieżki/hashe manifestu, reportu, kontraktu i diff. Karta recenzji ma current_revision=`r03`, przydzielone rzeczywiste review_agent_id, wejścia zamrożenia oraz właściwy receipt/hash po decyzji recenzenta; karta etapu wskazuje ten sam odbiór. Nowy accepted receipt musi przypinać manifest i wszystkie artifacts, a nie tylko cztery wejścia karty recenzji. Historyczny odbiór S00 wymaga osobno przydzielonego formalnego adaptera przed użyciem przez nowy interfejs.

Następny krok: świeży niezależny REV-S02-R03 Sol high odczytuje zamrożony manifest, CONTRACT r03 i report, odtwarza 90 testów oraz CLI, następnie zapisuje wyłącznie nowy `r03/review.json`. Po tej rundzie nie ma dalszej automatycznej naprawy; ewentualne niespełnione bramy koordynator zapisuje jako blokady.
