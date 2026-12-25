# Recenzja raportów z audytu (ARV)

Drugi, niezależny recenzent (Opus) sprawdził raporty wszystkich 84 partii audytu na próbie 1000 z 2913 obiektów. Instrukcja: `docs/agent_prompts/final/AUDIT_REVIEW.md`; próba: `scope.json`; wyniki: `out/ARV-*.json`; podsumowanie: `summary.json` (`python scripts/curation2/audit_review.py collect`).

- 83 raporty przyjęte, 1 do powtórzenia: `S08-AUDIT-B023`.
- 1 pominięta usterka P1: ul. Kredowa. Uchwała o tej nazwie była w zbiorze, lecz nikt jej nie przypisał do ulicy.
- 69 pominiętych usterek P2; część to jedna, już naprawiona etykieta interfejsu.
- 1 ustalenie audytu uznane za nietrafne: ul. Ludźmierska.

Próba nie obejmuje pozostałych 1913 obiektów. Dwie wady systematyczne sprawdzono więc w całym zbiorze: nieprzypisane przepisy uchwał o nazwie istniejącego obiektu (42 obiekty, paczka R36) oraz objaśnienia oparte na Wikipedii bez pokazanego źródła (227 obiektów, paczki SW-1…5).
