# S04-B-LOCAL-RECONCILIATION-001 r01 — wykonawca

Repo: `C:/Users/Slwstr/Desktop/ulice_krakowa`. Rola: źródłowy wykonawca S04-B, profil **GPT-6 Luna/high**. Przeczytaj obowiązujący plan, prompt `docs/agent_prompts/07_S04B_TOMKOWICZ.md`, prompt recenzji `docs/agent_prompts/reviews/07_REV_S04B.md`, politykę modeli, kartę zadania i dokładny scope `docs/audits/coordination/S04-B-LOCAL-RECONCILIATION-001_r01_scope.json`. Scope SHA256: `3ec591b3168daa5ecae6f4219791d52ec8ad54c61e35b716cbc776aa5b00223f`.

To jest ograniczony, nowy successor po S04-B/r04 i zaakceptowanych metadata-successorach. Nie wznowiaj r04 ani nie powtarzaj rozwiązanych spraw. Weryfikuj wszystkie przypięte wejścia przed pracą. Pracuj wyłącznie w `data/curation/patches/S04-B-LOCAL-RECONCILIATION-001/r01/`.

## Zakres

Napraw lokalną ewidencję B03–B08 według szczegółów w scope: manifest baseline 171 vs evidence pins 284; korekty transkrypcji i lokalizatorów crosswalk wyłącznie po bezpośrednim odczycie sześciu przypiętych obrazów; przywrócenie 28 kandydatów z błędnego statusu konfliktowego; uzgodnienie liczników coverage i bibliography/source checks; indywidualne, rzetelne outcomes pięciu wymienionych OCR entries; poprawne provenance nowej rewizji. Zachowaj 46 OCR entries, 87 citations, 59 rzeczywistych konfliktów i 8 anomalii katalogowych.

Utwórz nowy, rzeczywiście recenzowalny pakiet reconciliation zawierający wymagane corrected JSON copies, `reconciliation.patch.json` z ograniczonymi zmianami/ścieżkami, raport i revision manifest. Każdy output ma być przypięty hashami. Nie przepisuj artefaktów z r04 bez zmian, nie twórz nieudokumentowanego „accepted”, nie nadawaj praw/licencji ani faktów historycznych. Dla brakujących skanów/dowodów zachowaj `unresolved`/`not_checked`; wpisy z OCR bez bezpośredniego odczytu oryginalnej strony nie mogą dostać positive verification. Zweryfikuj statycznie schematy i powiązanie patcha z aktualnymi input hashes. Wynik końcowy to `ready_for_review`; nie integruj ani nie publikuj.

Nie zmieniaj `tasks.json`, globalnego `coverage.json`, shared data, wcześniejszych rewizji ani żadnych plików poza assigned bundle. Nie uruchamiaj subagentów. W raporcie wypisz dokładne zmiany, testy kontrolne, ograniczenia, nierozwiązane dowody i niespełnione bramy.
