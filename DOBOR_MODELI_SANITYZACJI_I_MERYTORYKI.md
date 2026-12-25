# Dobór modeli do sanityzacji i merytoryki

Polityka z 2026-10-08, wersja 1.2.0, zgodna z najnowszą decyzją użytkownika. Dotyczy wszystkich NOWYCH przydziałów ulic, parków, osiedli i pozostałych landmarków. Historyczne raporty, autorstwo, konfiguracje i odebrane snapshoty zachowują rzeczywistą historię. [Plan](PLAN_SANITYZACJI_I_MERYTORYKI.md), [wykonawcy](PROMPTY_SANITYZACJI_I_MERYTORYKI.md), [recenzenci](PROMPTY_RECENZENTOW_SANITYZACJA.md), [automatyczne przydzielanie](AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md).

## Obowiązujące ustawienia

- Dotychczasowy Opus high → **GPT-6.1 Sol xhigh**.
- Dotychczasowy Flash high → **GPT-6 Luna high**.
- Dotychczasowa Luna medium → **GPT-6 Luna high**.
- Dotychczasowy GPT-6.1 Sol high pozostaje **GPT-6.1 Sol high**.

„Very High” zapisujemy jako `xhigh` (Extra High). Nie jest to `max` ani `ultra`. W przydziale trzeba ustawić zarówno identyfikator modelu, jak i poziom rozumowania; tekst promptu sam nie zmienia konfiguracji modelu. Codex obsługuje jawny dobór modelu i rozumowania subagenta; poziomy zależą od dostępności modelu i klienta. [Dokumentacja subagentów](https://learn.chatgpt.com/docs/agent-configuration/subagents), [konfiguracja](https://learn.chatgpt.com/docs/config-file/config-reference).

| Profil | Model w wywołaniu | Reasoning effort |
| --- | --- | --- |
| luna_high | gpt-6-luna | high |
| sol_high | gpt-6.1-sol | high |
| sol_xhigh | gpt-6.1-sol | xhigh |

## Przydział do etapów

| Etap | Wykonawca | Niezależny recenzent |
| --- | --- | --- |
| S00 — Snapshot i baseline | GPT-6 Luna high | GPT-6.1 Sol high |
| S01 — Frontend | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S02 — Kontrakt i pipeline | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S03-PILOT — Pilotaż | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S03-MIGRATION — Migracja | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S04-A — Dotychczasowe korpusy | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S04-B — Tomkowicz i skany | GPT-6 Luna high | GPT-6.1 Sol high |
| S04-C — Supranowicz | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S04-D — BIP i akty | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S05 — Merytoryka — zwykła partia | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S05 — trudne karty, maks. 10 encji | GPT-6.1 Sol xhigh | GPT-6.1 Sol high, świeży agent |
| S06 — GIS | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S07 — Tłumaczenia EN/DE | GPT-6 Luna high | GPT-6.1 Sol high |
| S08 — Integracja częściowa lub wydanie | GPT-6.1 Sol high | GPT-6.1 Sol high |
| S08-AUDIT-B — Audyt partii ulic | GPT-6 Luna high | GPT-6.1 Sol high |
| S08-AUDIT-L — Audyt parków/osiedli/landmarków | GPT-6.1 Sol high | GPT-6.1 Sol high |
| G-RETENTION-AUDIT — Końcowa ochrona wszystkich obiektów | Odrębny odbiorca końcowy | GPT-6.1 Sol high |
| G-AUDIT-ALL-CHECK — Końcowe pełne pokrycie | Odrębny odbiorca końcowy | GPT-6.1 Sol high |
| RELEASE-FINAL — Odbiór kandydata wydania | Odrębny odbiorca końcowy | GPT-6.1 Sol high |

Koordynator: **GPT-6 Luna high**. Jego obowiązki to karty, zależności, uruchamianie agentów, kontrola hashów i rejestracja rzeczywistych odbiorów. Sporne zależności może skierować do pomocniczej, odrębnej recenzji Sol high. Nie podejmuje sam decyzji historycznych ani nie odbiera własnych ustaleń.

Bieżące, już uruchomione REV-S01/REV-S02 r01 zachowują dispatch sol_xhigh; wszystkie następne recenzje używają sol_high. Inna instancja tego samego modelu jest dopuszczalna; poziom rozumowania nie stanowi dowodu niezależności. Recenzent musi sam odczytać źródła, odtworzyć kontrole i porównać wynik z kontraktem. Silniejszy autor nadal może otrzymać needs_changes.

## Reguły stosowania

1. Politykę maszynową zapisano w docs/orchestration/model_policy.json. Nowy dispatch używa jej ustawień nawet gdy historyczna/prowizoryczna karta zawiera starszą planowaną nazwę modelu. Koordynator przed uruchomieniem aktualizuje wyłącznie planowane przydziały i zapisuje zmianę; zachowuje rzeczywiste wykonanie wcześniejszych prób i zaakceptowane raporty. Trwającemu agentowi nie przypisuje wstecznie nowego modelu.
2. Nie zmieniaj hashów wejścia, statusów odbioru ani nazw autorów tylko po to, żeby dokumentacja wyglądała na aktualną. Zmiana planu wymaga oceny istotnych różnic, nie przepisywania starego snapshotu. Nowa próba ma nowe metadane, stara pozostaje czytelna.
3. Wykonawca i recenzent są odrębnymi agentami. Audytor pełnej partii jest również niezależny od autorów ocenianych danych. Koordynator zapisuje wymagany profil, ID sesji/agenta i potwierdzone ustawienia uruchomienia. Jeśli klient nie udostępnia metadanych runtime, odróżnij wymaganie od pomiaru i pozostaw niewiadomą.
4. Luna high wykonuje ewidencję, OCR/ekstrakcję oraz przekład odebranego PL. Niejasny skan, sprzeczne źródła, homonimy, sporne daty i decyzje merge/split/delete trafiają do osobnej karty Sol xhigh. Problemy kodu, kontraktu, buildera i GIS do Sol high. Eskalacja wymaga przydziału i nowego odbioru, nie cichego rozszerzenia zakresu.
5. Każda propozycja, każdy zmieniony tekst i każda karta audytu otrzymuje wymagany pełny odbiór. Model nie zastępuje dostępu do oryginalnego skanu, dokumentu czy UI. Mocniejszy model nie usuwa unresolved i nie gwarantuje poprawności.
6. Domyślna partia audytu ma 50 encji, osobno ulice i landmarki. Partie po 100 dopiero po niezależnym odbiorze pierwszej pełnej partii 50 i potwierdzeniu kompletności; trudne podzadania zachowują cały zakres nadrzędny. Zwykłe S05: 20–30, trudne: maks. 10.
7. Jednocześnie najwyżej 3 aktywnych subagentów, lub mniej jeśli klient pozwala na mniej. Wspólne pliki mają jednego właściciela; koordynator nie uruchamia równocześnie nakładających się zapisów. Autor zamraża wynik na czas recenzji.

To podział pracy do sprawdzenia w pilotażu, nie benchmark jakości ani kosztu. Zmiana modeli nie zmienia bram odbioru, ochrony parków/osiedli i wymagania pełnego audytu.
