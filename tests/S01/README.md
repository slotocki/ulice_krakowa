# Regresja S01

Testy nie zapisują GeoJSON, korpusów, cache ani wspólnego rejestru zadań. Wyniki zapisują tylko w `data/curation/patches/S01/`. Przeglądarka używa odizolowanego profilu tymczasowego; lokalny serwer działa tylko przez czas testu i obsługuje odczyt plików z projektu.

PowerShell, z katalogu projektu:

```powershell
$env:NODE_PATH = 'C:/Users/Slwstr/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
node tests/S01/run_browser.cjs
python tests/S01/verify_scope.py
```

`run_browser.cjs` wymaga dostępnego Playwright i Microsoft Edge. Nie instaluje ani nie pobiera przeglądarki. Produkcyjne strony nadal korzystają z CDN Tailwind, MapLibre, fontów i map CARTO. Brak dostępu do tych zależności należy odnotować jako ograniczenie odbioru. Test uruchamia prawdziwą mapę WebGL, nie zastępuje MapLibre atrapą. Payloady są wprowadzane wyłącznie w pamięci otwartej strony.

20 grup kontroli obejmuje wszystkie 150 landmarków w PL/EN/DE, 150 dawnych ID, osiem korpusów, kolizje zbiorów, mapę i przełącznik landmarków, szczegóły i metadane, dawne odnośniki, nawigację między stronami, historyczne wyniki wyszukiwania, rozwój miasta, katalog, debaty, retired reader, negatywne URL i HTML, mobilny drawer i błędy JS. Przypadek odebranego cytatu to wyłącznie syntetyczny test granicy zaufania, nie weryfikacja historyczna.

`legacy_reader.html` sprawdza kod starego czytnika, podczas gdy publiczny `drk1912.html` zachowuje przekierowanie do archiwum. `verify_scope.py` porównuje hashe 61 plików źródłowych z wejściem S01, sprawdza składnię sześciu JS oraz whitespace względem zachowanego wejścia wykonawcy. Zmiany równoległe poza zakresem są obserwacjami i nie są automatycznie przypisywane wykonawcy.

Zachowane pierwsze próby pokazują wykryty i naprawiony błąd ponownej walidacji lokalnego URL oraz błędną konfigurację kontroli whitespace dla CRLF. Końcowe wyniki to `browser_results.json` i `preservation_results.json`; wcześniejsze próby nie są końcowym odbiorem.
