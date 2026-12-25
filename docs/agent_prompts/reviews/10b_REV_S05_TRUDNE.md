# Recenzja: Merytoryka — trudna partia

Model: **GPT-6.1 Sol high**. Osobny agent, nie autor.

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

Rodzina ocenianego zadania: S05, trudna karta przygotowana przez odrębnego wykonawcę Sol xhigh; najwyżej 10 encji. Użyj rzeczywistego ID przydzielonej karty recenzji i wykonawcy.

Kontrole właściwe temu etapowi:
Sprawdź KAŻDĄ propozycję i wszystkie zmienione twierdzenia partii względem oryginalnych źródeł, odebranych paczek i właściwej encji. Rozróżnij osobę, homonim, nazwę topograficzną i patronat pośredni. Zweryfikuj daty, etymologię, biogram, dawne nazwy, uzasadnienie oraz PL bez dopowiedzeń. Przejrzyj wszystkie decyzje merge/split/delete. Partia zwykła ma 20–30 encji, trudna najwyżej 10; pozostałe encje nie znikają z rejestru. Jesteś świeżym recenzentem Sol high, odrębnym od wykonawcy Sol xhigh. Samodzielnie rozpatrz homonimy, sprzeczności źródeł, kontekst dat, patronat pośredni oraz decyzje merge/split/delete. Siła modelu autora nie jest przesłanką accepted. Nierozstrzygniętą sprawę opisz zgodnie z kontraktem i wskazaniem brakujących dowodów.
```
