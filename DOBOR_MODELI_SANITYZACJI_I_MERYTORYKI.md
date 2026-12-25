# Dobór modeli do sanityzacji i merytoryki

Polityka z 2026-12-25, wersja 2.0.0, według decyzji właściciela: pracujemy na **Claude Haiku** i **Claude Opus**. Dotyczy nowych przydziałów. Wcześniejsze raporty zachowują prawdziwe nazwy modeli, które je wykonały (GPT-6 Luna, GPT-6.1 Sol); poprzednia wersja tego pliku jest w historii gita. [Plan](PLAN_SANITYZACJI_I_MERYTORYKI.md), [polityka maszynowa](docs/orchestration/model_policy.json).

| Profil | Model | Reasoning effort | Naraz najwyżej |
| --- | --- | --- | --- |
| haiku_high | claude-haiku-5-5 | high | 30 |
| opus_high | claude-opus-5-6 | high | 12 |

## Przydział

| Praca | Wykonawca | Niezależny recenzent | Prompt |
| --- | --- | --- | --- |
| Opisy PL i tłumaczenia EN/DE (S05, S07) | Haiku high | Opus high | [LABEL](docs/agent_prompts/final/LABEL.md), [REVIEW](docs/agent_prompts/final/REVIEW.md) |
| Druga recenzja trudnych przypadków | Opus high | Opus high, inny przebieg | [SECOND_REVIEW](docs/agent_prompts/final/SECOND_REVIEW.md) |
| Źródła, BIP, GIS, kod (S04, S06, S08) | Opus high | Opus high, inny przebieg | karty zadań |
| Badanie w internecie (patroni, położenia) | Opus high | Opus high w audycie zmienionych obiektów | [RESEARCH](docs/agent_prompts/final/RESEARCH.md) |
| Audyt gotowego wydania | Opus high | Opus high, inny przebieg | [AUDIT](docs/agent_prompts/final/AUDIT.md), [AUDIT_REVIEW](docs/agent_prompts/final/AUDIT_REVIEW.md) |
| Poprawki po audycie | Opus high | ponowny audyt przez inny przebieg | [REPAIR](docs/agent_prompts/final/REPAIR.md) |
| Koordynacja i integracja | Opus high | bramki liczone z plików | [CURATION](docs/CURATION.md) |

## Reguły

1. Haiku pisze i tłumaczy na podstawie gotowej teczki dowodów. Nie rozstrzyga homonimów, sprzecznych źródeł, spornych dat ani położenia.
2. Autor, recenzent i audytor to zawsze różne przebiegi. Inny przebieg tego samego modelu wystarcza, ale model tej samej rodziny może powtarzać te same błędy. Dlatego sprawdzamy też skryptem: cytaty muszą występować w dowodzie, a liczby i daty zgadzać się między językami.
3. Model nie zastępuje źródła. Brak dowodu daje „nie ustalono”, niezależnie od modelu.
4. Partia: 20–30 opisów, audyt do 50 obiektów.
5. Raporty zapisują model, który faktycznie wykonał pracę.
