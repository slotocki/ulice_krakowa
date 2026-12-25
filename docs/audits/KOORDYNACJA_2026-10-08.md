# Koordynacja zadań po S00 — 2026-10-08

## Stan odbiorów i zależności

Niezależna recenzja `REV-S00` w `docs/audits/tasks/S00/review.json` rozstrzyga `accepted`, `gate_passed: true`, `acceptance_gate: G-BASE`. Raport recenzji: `docs/audits/runs/run_2026-10-07_s00_r03/review_s00.md`; pakiet wykonawcy: `docs/audits/runs/run_2026-10-07_s00_r03/REPORT.md`. Rejestr zadań nie odzwierciedlał tej decyzji, więc statusy `S00` i `REV-S00` zostały ustawione na `accepted`. To odbiór G-BASE, nie integracja, publikacja ani odbiór G-RETENTION/G-AUDIT-ALL/G-RELEASE.

Zweryfikowano SHA-256 wszystkich dotychczasowych `input_hashes` kart S01 i S02 względem bieżących plików: bez rozbieżności. Do kart dopisano też hashe przeglądu planu, planu, doboru modeli, promptu etapu, raportu S00 i kanonicznej recenzji. Katalogi testów rozdzielono na `tests/S01/` i `tests/S02/`.

## Gotowe przydziały — wspólny zestaw równoległy A

Obie karty zależą od odebranego `REV-S00`, nie zależą od siebie i mają rozłączne ścieżki zapisu. Mogą ruszyć równolegle. Wykonawcy mają zachować zastane zmiany użytkownika i nie uruchamiać starych zapisujących skryptów na masterze. Wymagają dostępu do bieżącego repozytorium; przeglądarka lokalna jest wymagana dla odbioru S01. Rejestr `data/curation/tasks.json` pozostaje pod wyłącznym zapisem koordynatora: S02 przygotuje ewentualną propozycję zmian rejestru w swoim output bundle, bez edycji pliku kanonicznego.

### S01 — frontend i bezpieczne renderowanie

- **ID:** `S01`; **status:** `not_started`, gotowy do rozpoczęcia.
- **Wykonawca:** `gpt-6.1-sol`, reasoning `high`.
- **Niezależny recenzent:** `claude-opus-5-5`, reasoning `high` (`REV-S01`, po raporcie wykonawcy).
- **Pełny prompt etapu:** `docs/agent_prompts/02_S01_FRONTEND.md`.
- **Zakres i artefakty:** bezpieczne renderowanie HTML/URL, etykiety dat PL/EN/DE, niepotwierdzone cytaty/linki; regresja mapy, wyszukiwania, szczegółów i dawnych linków dla parków, osiedli, mostów/kładek. Dozwolone pliki zgodnie z kartą S01, testy tylko `tests/S01/`, paczka `data/curation/patches/S01/`, raport `docs/audits/tasks/S01/REPORT.md`.
- **Zależności:** `REV-S00` accepted, G-BASE PASS; hashe wejść S01 sprawdzone 2026-10-08.
- **Bramka:** G-RENDER. Wynik wykonawcy `ready_for_review`; odbiór wykonuje niezależny recenzent Opus.
- **Prompt do wklejenia:**

```text
Wykonaj zadanie S01 w projekcie C:/Users/Slwstr/Desktop/ulice_krakowa.
Użyj karty data/curation/tasks.json o rzeczywistym ID S01 i pełnego promptu docs/agent_prompts/02_S01_FRONTEND.md. Model: gpt-6.1-sol, reasoning high. Niezależny odbiór: REV-S01, claude-opus-5-5, reasoning high; nie zatwierdzaj własnej pracy.
Zależność REV-S00 jest accepted (G-BASE PASS). Zakres i hashe wejść są zapisane w karcie S01; sprawdź je przed pracą. Ogranicz testy do tests/S01/. Uwzględnij ulice oraz parki, osiedla i pozostałe landmarki zgodnie z kartą i promptem. Wymagane narzędzia: dostęp do repozytorium, uruchamianie lokalnych kontroli/testów i lokalna przeglądarka do sprawdzenia aplikacji. Nie uruchamiaj agentów ani następnych etapów. Zakończ ready_for_review i zapisz raport w docs/audits/tasks/S01/REPORT.md.
```

### S02 — kontrakt danych i bezpieczny build

- **ID:** `S02`; **status:** `not_started`, gotowy do rozpoczęcia.
- **Wykonawca:** `gpt-6.1-sol`, reasoning `high`.
- **Niezależny recenzent:** `claude-opus-5-5`, reasoning `high` (`REV-S02`, po raporcie wykonawcy).
- **Pełny prompt etapu:** `docs/agent_prompts/03_S02_PIPELINE.md`.
- **Zakres i artefakty:** kontrakt, schematy, stałe `entity_key` i mapowanie scoped legacy ID dla ulic oraz wszystkich landmarków, walidator paczek, deterministyczny staging/build, G-RETENTION, izolacja writerów. Testy tylko `tests/S02/`; paczka `data/curation/patches/S02/`, raport `docs/audits/tasks/S02/REPORT.md`. Nie zmieniaj masterów GeoJSON.
- **Zależności:** `REV-S00` accepted, G-BASE PASS; hashe wejść S02 sprawdzone 2026-10-08.
- **Bramki:** G-SCHEMA i G-BUILD. Wynik wykonawcy `ready_for_review`; odbiór wykonuje niezależny recenzent Opus.
- **Prompt do wklejenia:**

```text
Wykonaj zadanie S02 w projekcie C:/Users/Slwstr/Desktop/ulice_krakowa.
Użyj karty data/curation/tasks.json o rzeczywistym ID S02 i pełnego promptu docs/agent_prompts/03_S02_PIPELINE.md. Model: gpt-6.1-sol, reasoning high. Niezależny odbiór: REV-S02, claude-opus-5-5, reasoning high; nie zatwierdzaj własnej pracy.
Zależność REV-S00 jest accepted (G-BASE PASS). Zakres i hashe wejść są zapisane w karcie S02; sprawdź je przed pracą. Ogranicz testy do tests/S02/. Zbuduj mapowanie dla wszystkich 2763 ulic oraz 150 landmarków i zachowaj podział landmarków: 77 osiedli, 48 parków/bulwarów/terenów zielonych i 25 mostów/kładek, wraz z mapowaniem wejść dodatkowych. Nie edytuj produkcyjnych GeoJSON i nie uruchamiaj starych mutatorów na masterze. Wymagane narzędzia: dostęp do repozytorium i uruchamianie testów/walidatorów; źródła sieciowe nie są potrzebne do kontraktu. Nie uruchamiaj agentów ani następnych etapów. Zakończ ready_for_review i zapisz raport w docs/audits/tasks/S02/REPORT.md.

`data/curation/tasks.json` jest wspólnym rejestrem zapisywanym wyłącznie przez koordynatora. Nie edytuj go; jeśli S02 wymaga zmian bootstrapu rejestru, zapisz ich propozycję i uzasadnienie w `data/curation/patches/S02/task_registry_proposal.json`.
```

## Stan pozostałych etapów i blokady rzeczywiste

- `S03` i dalsze etapy pozostają `not_ready`, bo wymagają odbioru S01/S02 i w kolejnych krokach zależą od migracji oraz odbiorów swoich poprzedników. Nie należy wybierać ich jako równoległych zadań teraz.
- W rejestrze znajduje się 148 kart: po korekcie statusów 2 `accepted`, 4 `not_started` (S01, S02 i ich przyszłe recenzje), 142 `not_ready`.
- Brak raportów wykonawczych/recenzji poza S00 w bieżącym katalogu `docs/audits/tasks/`; nie ma dowodu na rozpoczęcie S01/S02 ani na integrację.
- Nie ma jeszcze `entities.json`, przydzielonych `entity_key`, cyklu S08 ani staging z odebranymi merytoryką, GIS i tłumaczeniami. Nie tworzę fikcyjnych kluczy ani pozornych manifestów audytu. Po odbiorze i integracji S02/S03 należy sporządzić pełny manifest wszystkich wejść, rozdzielić ulice od landmarków oraz landmarki na osiedla/parki/pozostałe typy; przydziały S08 zaczynają się od rozłącznych partii po 50 i wymagają zamrożonego stagingu.
- Niezależna recenzja r03 potwierdza pełne zachowanie wejściowych rekordów: 2763 ulice; 150 landmarków (77 osiedli, 48 parków/zieleń, 25 mostów/kładek); 150 powiązanych wejść dodatkowych. Nie jest to jeszcze audyt merytoryczny każdego obiektu.

## Następny krok dla użytkownika

Można wkleić oba bloki z zestawu równoległego A do osobnych agentów. Każdy ma inny ID, zakres, katalog testów i niezależnego recenzenta. Po ich raportach koordynator aktualizuje statusy, hashe oraz karty recenzji; nie oznacza żadnej paczki jako accepted bez jej niezależnego odbioru.
