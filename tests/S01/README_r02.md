# Regresja naprawy S01 r02

Z katalogu projektu, z dostępnym Playwright i Microsoft Edge:

```powershell
$env:NODE_PATH = 'C:/Users/Slwstr/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
Remove-Item Env:S01_REPRODUCE -ErrorAction SilentlyContinue
node tests/S01/run_browser_r02.cjs
python tests/S01/verify_scope_r02.py
```

Test przeglądarkowy zapisuje wyniki w `data/curation/patches/S01/r02/`. Obejmuje pełne 20 grup r01 oraz trzy nowe grupy: wszystkie badge/year PL/EN/DE, syntetyczne precyzje i HTML w badge, wszystkie 90 rzeczywistych URL ze spacją i 18 nowych negatywnych przypadków. Liczba 91 w recenzji r01 nie jest zgodna z bajtowo identycznym bieżącym masterem i snapshotem S00; obie liczby oraz lista rekordów są jawne w paczce.

`verify_scope_r02.py` sprawdza 61 plików źródłowych, 29 artefaktów r01, składnię sześciu JS i whitespace względem wejścia r02. Oryginalne testy r01 i ich wyniki nie są nadpisywane. Końcowy wynik wykonawcy jest zamrożony w manifest.json; recenzent przed ponownym uruchomieniem testu powinien zachować te artefakty, aby jego wynik nie zastąpił dowodów autora. Prawdziwość historii i źródeł nie wynika z tych testów.
