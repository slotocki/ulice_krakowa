# Zakończenie prac: release-2026-12-24

Prace przerwano 2026-10-29 o 19:59 na etapie S04. Ten zapis opisuje, co zrobiono 2026-12-24 i czego nadal brakuje.

## Wynik

- Dane obejmują 2763 ulice i 150 miejsc: 1075 opisów potwierdzonych w źródle, 1735 odczytanych z samej nazwy, 103 nieustalone.
- Audyt objął 2913 z 2913 obiektów w czterech cyklach (kolejne: 695, 262 i 19 zmienionych obiektów). Otwarte ustalenia: P0 0, P1 0, P2 1 (ul. Zaułek: oś podaje całą dekadę powstania, a tekst nie doprecyzowuje, że chodzi o koniec lat czterdziestych).
- 287 ustaleń przy obiektach, których nie audytowano ponownie, zamknięto po sprawdzeniu aktualnego panelu: 268 skryptem, 19 ręcznie (`docs/audits/full/cycle_04/closure.json`).
- Dane zainstalowano w `data/`. Cofnięcie przywróciło pliki o identycznych sumach kontrolnych, potem wydanie zainstalowano ponownie.
- Bramki policzone z plików: `docs/audits/releases/`.
- Niczego nie opublikowano ani nie zatwierdzono w gicie. Odbiór należy do właściciela.

## Odstępstwa od planu

- Zamiast osobnych paczek S05–S07 powstał jeden pakiet S05-S08-FINAL. Opisy przygotowywał Claude Haiku, a recenzował i audytował Claude Opus, nie GPT-6 Luna.
- Raportów z partii audytu nikt osobno nie recenzował. Poprawione obiekty sprawdzał za to kolejny, niezależny przebieg modelu.
- Wyniki audytu mają uproszczony format, więc `scripts/validate_curation.py audit` ich nie sprawdza.
- Karty w `data/curation/tasks.json` zostają w dotychczasowym stanie (133 niegotowe, 24 do poprawy, 7 zablokowanych, 44 przyjęte). Ich formalnych warunków nie spełniono, dlatego nie oznaczono ich jako przyjęte.

## Czego nadal brakuje

- 103 obiekty mają nieustalone pochodzenie nazwy.
- 53 obiekty mają ryzyko pomylenia patrona z osobą o tym samym nazwisku; patron nie jest tam podany jako pewny.
- 8 miejsc ma niepotwierdzone położenie, a 19 rekordów to fragmenty przy granicy miasta.
- `streets:turzymy_marii`: miasto zna tylko plac Marii Turzymy, 136 m dalej. Nie ustalono, czy rekord oznacza ulicę, czy fragment placu.
- S04-B: brak skanów (m.in. Bąkowski, Estreicher), więc tych źródeł nie wykorzystano.
