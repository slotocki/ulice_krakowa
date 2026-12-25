# Dane o nazwach: skąd są i jak je zmieniać

Ten dokument opisuje, jak powstaje treść paneli na mapie (ulice i miejsca), gdzie leżą dowody i jak przebudować wydanie. Zasady merytoryczne: [PLAN_SANITYZACJI_I_MERYTORYKI.md](../PLAN_SANITYZACJI_I_MERYTORYKI.md).

## Zasady

- Każdy fakt w panelu ma dowód: cytat z monografii E. Supranowicz (1995), uchwały Rady Miasta lub jej uzasadnienia, a przy biogramach z Wikipedii. Wikipedia nigdy nie dowodzi, kogo upamiętnia ulica ani kiedy ją nazwano.
- „Nie ustalono” jest poprawnym wynikiem. Panel pokazuje trzy stopnie wiedzy: `documented` (mówi to źródło), `name_only` (odczytane z samej nazwy), `unresolved` (nieustalone).
- Autor opisu i recenzent to zawsze różne osoby lub różne przebiegi modelu.
- Nic nie jest publikowane automatycznie. Wydanie powstaje w `staging/`, a instalacja w `data/` ma kopię zapasową i cofnięcie.

## Gdzie co leży

| Ścieżka | Zawartość |
|---|---|
| `data/krakow_streets.geojson`, `data/krakow_landmarks.geojson` | dane, które czyta strona (wynik, nie edytuj ręcznie) |
| `data/published_sources.json`, `data/release_summary.json` | źródła cytowane w panelach i liczby wydania |
| `data/curation/s05/batches/` | teczki dowodów, po jednej na obiekt |
| `data/curation/s05/labels/` → `reviews/` → `reviews2/` → `reviews3/` | opis i kolejne recenzje; późniejsza warstwa ma pierwszeństwo |
| `data/curation/s05/headers.json` | rok pokazywany pod nazwą, z uzasadnieniem |
| `data/curation/evidence/` | akty BIP, monografia, Wikipedia, portrety z licencjami, granice, położenia |
| `docs/audits/full/cycle_NN/` | wyniki audytu każdego obiektu i rejestr pokrycia |

Katalogi `patches/`, `backups/`, `staging/*/audit/` i pakiety audytu są duże i odtwarzalne, dlatego pomija je `.gitignore`.

## Jak poprawić jeden opis

1. Znajdź partię obiektu: `grep -l "streets:florianska" data/curation/s05/batches/*.json`.
2. Jeśli dochodzi nowy dowód, dopisz go do `evidence` tego obiektu (kolejne `id`, dosłowny `text`, źródło).
3. Dodaj lub zmień pozycję w `data/curation/s05/reviews3/<partia>.json`: `ref`, `reason`, `fixed` (pełny opis PL, EN i DE). Format i reguły: [agent_prompts/final/LABEL.md](agent_prompts/final/LABEL.md).
4. Jeśli zmienia się rok pod nazwą, popraw wpis w `headers.json`.
5. Sprawdź i przebuduj (niżej).

## Przebudowa wydania

Na Windows ustaw wcześniej `PYTHONUTF8=1`. Potrzebne są pakiety z `scripts/requirements.txt` oraz Edge (testy interfejsu).

```bash
python scripts/curation2/validate_labels.py --review all          # cytaty, daty i zgodność PL/EN/DE; ma być 0 błędów
python scripts/curation2/fetch_images.py                          # tylko nowe portrety; wolne licencje
python scripts/curation2/assemble.py release-RRRR-MM-DD           # buduje staging/ i sprawdza, czy nic nie zniknęło (ok. 10 min)
python tests/release/ui_objects.py staging/release-RRRR-MM-DD/data staging/release-RRRR-MM-DD/audit/ui_objects.json
python tests/release/ui_check.py --overlay staging/release-RRRR-MM-DD/data
python scripts/curation2/reaudit.py build release-RRRR-MM-DD N    # pakiety audytu dla zmienionych obiektów (cykl N)
python scripts/curation2/reaudit.py collect release-RRRR-MM-DD N  # po audycie: pokrycie i ustalenia
python scripts/curation2/close_findings.py release-RRRR-MM-DD N   # czy stare ustalenia zniknęły z paneli; resztę sprawdź ręcznie
```

Audyt wykonuje osoba lub model, który nie przygotowywał danych, według [agent_prompts/final/AUDIT.md](agent_prompts/final/AUDIT.md). Nie instaluj wydania z otwartymi ustaleniami P0 lub P1.

## Instalacja i cofnięcie

```bash
python scripts/curation2/install_release.py install release-RRRR-MM-DD    # kopia zapasowa, potem podmiana plików
python scripts/curation2/install_release.py verify release-RRRR-MM-DD
python scripts/curation2/install_release.py rollback release-RRRR-MM-DD   # przywraca stan sprzed instalacji
python scripts/curation2/gates.py release-RRRR-MM-DD N                    # zapisuje wyniki bramek w docs/audits/releases/
```

## Pułapki

- **Monografia po OCR.** Nagłówki haseł bywają zniekształcone („Wadowieka”, „cza, ulica”) albo sklejone z poprzednim hasłem (rynki pod „Rymarska”). Brak dopasowania nie znaczy, że hasła nie ma. Uzupełnienia zapisuje `scripts/curation2/patch_evidence.py`.
- **Rok pod nazwą** dotyczy dzisiejszej nazwy. Korekta pisowni, zmiana przebiegu i data druku źródła nie są nadaniem nazwy.
- **Numer dzielnicy w starym akcie** może różnić się od dzisiejszego, bo granice zmieniono w 2014 r.
- **Homonimy.** Gdy to samo imię i nazwisko nosiło kilka znanych osób, a źródło nie rozstrzyga, patron zostaje nieustalony albo ma dopisek „najprawdopodobniej”.
- **Długość** to suma wszystkich odcinków, więc przy ulicach dwujezdniowych liczą się obie jezdnie.
- **Poprawiona nazwa obiektu** (`display_names.json`) wchodzi dopiero po pełnym `assemble.py`; szybkie `reproject.py` jej nie obejmuje.
- `scripts/curation/` jest zamrożony (sumy kontrolne wcześniejszych etapów). Zmiany wprowadzaj w `scripts/curation2/`.
- Dawne skrypty, które zapisywały `data/*.geojson` wprost, są celowo wyłączone (`legacy writer disabled`).

## Uzupełnienie z 2026-12-25

- **Plan 3.0**: role mają Claude Haiku i Claude Opus, a sekcja 10 [planu](../PLAN_SANITYZACJI_I_MERYTORYKI.md) wymienia zmienione i niezmienione warunki. Karty zadań starej ścieżki są rozliczone w `docs/orchestration/superseded_tasks.json` (`scripts/curation2/supersede_tasks.py`).
- **Recenzja raportów audytu**: `scripts/curation2/audit_review.py`, wyniki w `docs/audits/full/reviews/`.
- **Badanie w internecie**: `web_packs.py` buduje paczki, badacz pracuje według `docs/agent_prompts/final/RESEARCH.md`, `web_evidence.py verify` sprawdza każdy cytat na stronie, a `web_evidence.py add` dopisuje dowody typu `web` (urząd, instytucja, prasa) i `wiki_street` (Wikipedia, nie dowodzi patronatu).
- **Nieprzypisane uchwały**: `build_repairs2.py` i `add_acts.py`. Flaga `name_abolished` oznacza nazwę zniesioną uchwałą, którą mapa nadal pokazuje.
- **Nazwy bez potwierdzenia**: `positions.json`, pole `name_status: no_such_name`. Panel ostrzega, że nazwy nie znaleziono w żadnym źródle. Usunięcie takiego obiektu wymaga decyzji właściciela.
- **`data/raw_sources/`**: to nie są wypisy z książek; patrz README w tym katalogu.
