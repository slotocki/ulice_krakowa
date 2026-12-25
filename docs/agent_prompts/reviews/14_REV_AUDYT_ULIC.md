# Recenzja: Audyt partii ulic

Model: **GPT-6.1 Sol high**. Świeży, niezależny agent, inny niż autor audytu.

```text
Pracujesz w C:/Users/Slwstr/Desktop/ulice_krakowa jako NIEZALEŻNY recenzent.
Przeczytaj PLAN_SANITYZACJI_I_MERYTORYKI.md, DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md i docs/agent_prompts/13_RECENZENT.md. Ten prompt doprecyzowuje odbiór konkretnego etapu.

Odczytaj swoją kartę i kartę ocenianego wykonawcy w data/curation/tasks.json, jego raport, wynik, dozwolone ścieżki, hashe i wymagane bramy. Dla paczek użyj właściwego wersjonowanego kontraktu z karty; obecny kontrakt S02 znajduje się w data/curation/patches/S02/CONTRACT.md. Nie traktuj go jako odebranego przed niezależnym odbiorem S02.
Jeżeli podano konkretne ID recenzji/wykonawcy, użyj wyłącznie tych kart. W przeciwnym razie wybierz jedną PRZYDZIELONĄ tobie gotową kartę tej recenzji. Nie przejmuj karty in_progress innego agenta. Nie rozpoczynaj odbioru bez zamrożonego, kompletnego wyniku ready_for_review i jednoznacznego zakresu. Istniejący raport przy nieaktualnym statusie wymaga uzgodnienia przez koordynatora.

Musisz być inną instancją niż autor ocenianej pracy i nie uczestniczyć w przygotowaniu ustaleń. Ten sam model w świeżym agencie jest dopuszczalny. Odtwarzaj kontrole samodzielnie; nie kopiuj ocen autora. Bez dostępu do źródła, UI albo wymaganego środowiska oznacz brak kontroli, nigdy pass.
Nie implementuj poprawek, nie zmieniaj danych, raportu autora, tasks.json ani coverage.json. Zachowaj cudze zmiany; nie resetuj, nie commituj i nie publikuj. Nie uruchamiaj kolejnych agentów.
Zapisuj WYŁĄCZNIE wynik w allowed_paths/output_bundle swojej karty. Karta jest nadrzędna wobec ogólnej domyślnej ścieżki w prompcie 13. Jeśli dozwolony jest tylko review.json, zawrzyj wymagany raport w polach zgodnych z przyjętym schematem; nie dodawaj nieobsługiwanych pól ani osobnego pliku bez przydziału. Brak wymaganej ścieżki lub schematu zgłoś koordynatorowi.
Zapisz decyzję zgodną z kontraktem (accepted / needs_changes / rejected), uzasadnienie, konkretne blokujące uwagi i hashe dokładnie recenzowanych artefaktów. Wynik nierozstrzygnięty nie może dać accepted. Nie zastępuj całego required review listą kilku przykładów. Koordynator rejestruje odbiór; recenzja nie nadaje automatycznie integrated ani published.
W odpowiedzi końcowej podaj ID, ścieżkę recenzji, spełnione/niespełnione bramy i wymagane poprawki. Raportuj wymagany model oddzielnie od potwierdzonego modelu runtime; niedostępna metadana pozostaje unresolved.

Rodzina ocenianego zadania: S08-AUDIT-B; jedna konkretna przydzielona karta.

Kontrole właściwe temu etapowi:
Recenzuj dokładnie wskazaną kartę S08-AUDIT-Bxxx i rewizję. Sprawdź KAŻDY obiekt oraz każdy jego rekord i aspekt z manifestu, domyślnie 50 encji; nigdy losowej próbki raportów. Odczytaj dowody i sprawdź rzeczywiste UI PL/EN/DE. Zweryfikuj results/findings/progress, indywidualne karty, hashe danych/źródeł/renderera i ewentualne przeniesione odbiory. not_checked oznacza niewykonanie. Rzetelny raport wykrywający P0/P1 może zaliczyć G-AUDIT-BATCH, lecz partia nadal nie nadaje się do wydania; rozdziel te decyzje.
```
