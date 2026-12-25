# Prompty dla agentów — sanityzacja i merytoryka

> **Uwaga (2026-12-25):** ten dokument opisuje dawną ścieżkę z modelami GPT i zostaje jako zapis historii. Obowiązuje [plan 3.0, sekcja 10](PLAN_SANITYZACJI_I_MERYTORYKI.md#10-zmienione-warunki-formalne-wersja-30), [dobór modeli Haiku/Opus](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md) i [instrukcja pracy](docs/CURATION.md).

Przygotowane do planu v2.4; aktualizacja 2026-10-08 obejmuje niezależny audyt **każdej ulicy, parku, osiedla i pozostałego landmarku**, w osobnych partiach domyślnie po 50, opcjonalnie po 100, oraz ochronę obecnych obiektów podczas migracji i builda. [Obowiązujący plan](PLAN_SANITYZACJI_I_MERYTORYKI.md).

[Dobór modeli do każdego z poniższych promptów](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md) wskazuje wykonawcę, ustawienie rozumowania, recenzenta i warunki eskalacji. W trybie ręcznym model wybierasz przy uruchomieniu zlecenia; w trybie automatycznym wybiera go koordynator; zakres i bramy promptu pozostają takie same.

[Wszystkie zlecenia po S00 do bezpośredniego wklejenia i tabela prac równoległych](PROMPTY_DO_WKLEJENIA_SANITYZACJA.md).

**Nowy cykl zaczyna się od S00; istniejącego odebranego S00 nie powtarzamy bez przyczyny.** Nie potrzebuje istniejącej karty zadania ani rejestru. S00 przygotowuje stan wejściowy i przydziały; naprawy aplikacji oraz danych są kolejnymi zadaniami.

Każdy plik niżej zawiera kompletny, samodzielny prompt. Wklej agentowi treść bloku `text` albo poleć przeczytanie pliku i wykonanie zawartego w nim promptu. Prompty są instrukcjami do wykonania prac, a nie kolejnym planem do napisania. Ich przygotowanie nie oznacza uruchomienia agentów.

## Zlecenia

| Plik promptu | Zadanie | Kiedy uruchomić |
| --- | --- | --- |
| [01 — S00: start](docs/agent_prompts/01_S00_START.md) | Snapshot, baseline, ryzyka i rejestr pracy | Jeśli nie ma aktualnego odbioru S00 |
| [02 — S01: frontend](docs/agent_prompts/02_S01_FRONTEND.md) | Bezpieczne renderowanie i rzetelne komunikaty | Po odbiorze S00 |
| [03 — S02: pipeline](docs/agent_prompts/03_S02_PIPELINE.md) | Schemat dowodów, paczki, walidacja i build | Po odbiorze S00; może działać równolegle z S01 |
| [04 — S03-PILOT](docs/agent_prompts/04_S03_PILOT.md) | Pilotaż na 20–30 encjach | Po odbiorze S01 i S02 |
| [05 — S03-MIGRATION](docs/agent_prompts/05_S03_MIGRACJA.md) | Integracja odebranego pilotażu i pełna migracja strukturalna | Po odbiorze S03-PILOT |
| [06 — S04-A: korpusy](docs/agent_prompts/06_S04A_KORPUSY.md) | Sprawdzenie dotychczasowych dokumentów, cytatów i powiązań | Po odbiorze S03-MIGRATION |
| [07 — S04-B: Tomkowicz](docs/agent_prompts/07_S04B_TOMKOWICZ.md) | Skan, paginacja, indeks i kontrola OCR | Po odbiorze S03-MIGRATION |
| [08 — S04-C: Supranowicz](docs/agent_prompts/08_S04C_SUPRANOWICZ.md) | Hasła, strony, interpretacja dat i zakres przypisów | Po odbiorze S03-MIGRATION |
| [09 — S04-D: BIP](docs/agent_prompts/09_S04D_BIP.md) | Właściwe akty, obiekty, daty i uzasadnienia | Po odbiorze S03-MIGRATION |
| [10 — S05: merytoryka](docs/agent_prompts/10_S05_MERYTORYKA.md) | Jedna partia patronów, etymologii i chronologii | Po odebraniu źródeł potrzebnych tej partii |
| [11 — S06: GIS](docs/agent_prompts/11_S06_GIS.md) | Dzielnice, pomiary i decyzje o geometrii | Po S03; scalenia tożsamości dodatkowo po właściwym S05 |
| [12 — S07: tłumaczenia](docs/agent_prompts/12_S07_TLUMACZENIA.md) | EN/DE dla jednej odebranej partii | Po odebraniu jej PL i typu; lokalizacja dodatkowo po S06 |
| [13 — recenzent](docs/agent_prompts/13_RECENZENT.md) | Niezależny odbiór jednego etapu/paczki | Po każdej propozycji ready_for_review; inny wykonawca niż autor |
| [14 — koordynator](docs/agent_prompts/14_KOORDYNATOR.md) | Statusy, wypełnione karty i dalsze przydziały | Po raportach i odbiorach, przed następnymi przydziałami |
| [15 — S08: integrator](docs/agent_prompts/15_S08_INTEGRATOR.md) | Stosowanie odebranych paczek oraz przygotowanie wydania | Dla gotowego zakresu integracji; także częściowego |
| [16 — S08-AUDIT: pełny audyt, jedna partia](docs/agent_prompts/16_S08_AUDYT_CALOSCI.md) | Każdy przydzielony obiekt: osobne partie ulic i parków/osiedli/pozostałych landmarków po 50/100 | Po integracji danej partii w S08; pełne pokrycie obu zbiorów i zachowanie obiektów wymagane przed publikacją |

## Pierwszy prompt do natychmiastowego wklejenia

```text
Przeczytaj plik:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/01_S00_START.md

Wykonaj zawarty w nim prompt dla S00 w tym repozytorium. Utwórz wymagane artefakty i przeprowadź kontrole. Zakończ raportem ready_for_review oraz dokładnymi wskazaniami, co przekazać niezależnemu recenzentowi. Wykonaj wyłącznie S00.
```

To skrót zlecający odczyt pełnego promptu; właściwy zakres i kryteria znajdują się w podanym pliku. Jeśli agent pracuje w innym checkoutcie, podaj jego rzeczywistą ścieżkę do tego pliku i projektu zamiast ścieżki powyżej. Pozostałe instrukcje nadal obowiązują.

## Jak przeprowadzać odbiór

1. Wykonawca zapisuje wyniki i kończy `ready_for_review`.
2. Innemu agentowi przekazujesz prompt recenzenta oraz konkretne ID zadania i ścieżkę wyników.
3. Koordynator sprawdza recenzję i zapisuje `accepted` albo `needs_changes` w rejestrze.
4. Integrator stosuje odebrane paczki, jeśli kolejny etap wymaga ich obecności we wspólnych rejestrach. Odbiór nie jest integracją.
5. Następny agent otrzymuje prompt swojej roli i wypełnioną kartę zadania. Wydanie na zewnętrznym hostingu pozostaje osobnym zleceniem.

Przykład zlecenia recenzji S00:

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/13_RECENZENT.md

Zadanie do recenzji: S00.
Odczytaj jego kartę i raport wykonawcy w repozytorium. Sprawdź G-BASE oraz odtwarzalność wejścia. Zapisz niezależny odbiór; nie wykonuj S01 ani S02.
```

Przykład zlecenia powtarzalnej partii po przygotowaniu karty przez koordynatora:

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/10_S05_MERYTORYKA.md

ID zadania: <rzeczywiste_ID_karty_z_tasks.json>.
Wykonaj wyłącznie zakres tej karty. Zapisz paczkę i raport ready_for_review.
```

Jedyny element do uzupełnienia w tym ostatnim przykładzie to rzeczywiste ID przydzielonej partii. S00 oraz początkowe etapy mają własne jednoznaczne identyfikatory. Nie kopiuj dosłownie przykładowego ID, jeśli taka karta nie istnieje.

Zlecenie jednej partii pełnego audytu, gdy koordynator przygotuje jej kartę i integrator właściwy staging:

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/16_S08_AUDYT_CALOSCI.md

ID zadania: <rzeczywiste_ID_karty_S08-AUDIT-Bxxx_lub_S08-AUDIT-Lxxx>.
Sprawdź każdy obiekt tej partii indywidualnie, bez pominięć. Zachowaj przydział z manifestu, zapisuj postęp i zakończ raportem do niezależnej recenzji. Nie poprawiaj badanych danych.
```

Powtarzaj zlecenie dla kolejnych wypełnionych kart obu zbiorów, aż rejestr pokrycia rozliczy cały zakres; na końcu zleć recenzentowi G-AUDIT-ALL i G-RETENTION. Jedna partia nie jest odbiorem całej bazy. Przy obecnym wejściu 150 odrębnych landmarków to dodatkowe 3 partie po 50, obok partii ulic.

## Kolejność i prace równoległe

Start: **S00 → recenzja → koordynator → S01/S02 → ich recenzje → koordynator → S03-PILOT → recenzja → koordynator → S03-MIGRATION → recenzja → koordynator**.

Po zakończeniu S03 można przydzielać rozłączne paczki S04-A/B/C/D i zwykłe zadania GIS S06. Jeśli kilka ról korzysta z tego samego dokumentu, koordynator wyznacza właściciela źródła i zakresy; pozostałe role korzystają z jego odebranych ustaleń, zamiast jednocześnie przepisywać wspólne metadane. S05 rusza dla odebranych źródeł własnej partii, a S07 dla jej odebranej treści. Nie trzeba czekać na zakończenie całego S04 lub całej bazy.

Prompt integratora jest również używany do kontrolowanej integracji odebranych paczek źródłowych przed pracą zależnych agentów. Koordynator tworzy wtedy kartę częściowej integracji z odpowiednimi zależnościami; nie wymaga odbioru niepowiązanego jeszcze S07. Integrator nie publikuje nieodebranych zależności i nie zmienia częściowej integracji w deklarację zakończenia całego S08.

Dla każdej gotowej partii: **integracja S05/S06/S07 w S08 → S08-AUDIT-Bxxx (ulice) lub S08-AUDIT-Lxxx (landmarki), domyślnie 50 obiektów → niezależna recenzja → koordynator → poprawki i reaudyt w razie błędów**. Audyt obejmuje również odziedziczone rekordy, place/ronda i obiekty z nierozstrzygniętym typem oraz wszystkie parki, osiedla, mosty/kładki i inne landmarki z mapowaniem wejść dodatkowych. Koordynator rozdziela pełny zakres bez luk, rozlicza oba zbiory oraz grupy i utrzymuje rejestr pokrycia; nie losuje próbek. Po odbiorze pierwszych 50 może uzasadnić partie po 100. Mniejsze paczki naprawcze S05 pozostają odrębnym podziałem.

Na końcu: **kandydat wydania → G-RETENTION i G-AUDIT-ALL (zachowanie obiektów oraz kompletność i aktualność audytu obu zbiorów) → końcowy odbiór G-RELEASE → osobne zlecenie publikacji**. Audyt partii nie wymaga ukończonego G-RELEASE. Odebranie rzetelnego raportu z wykrytymi błędami nie oznacza dopuszczenia tych błędów do publikacji. Wynik wcześniejszego audytu przenosi się na końcowe wydanie wyłącznie po porównaniu danych, źródeł i istotnego renderera; zmienione aspekty wymagają reaudytu.

Domyślnie nie uruchamiaj dwóch wykonawców tej samej karty. Przy pracy równoległej każda karta musi mieć rozłączny zakres, osobny katalog wyników i jawnego właściciela. Agenci badawczy piszą paczki; integrator zapisuje wspólne zbiory.

[Prompty wszystkich recenzentów do wklejenia](PROMPTY_RECENZENTOW_SANITYZACJA.md).

[Tryb automatyczny: jeden koordynator uruchamia wykonawców i recenzentów](AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md). Ręczne przydziały nadal są dostępne; nie uruchamiaj ich dla kart zajętych przez automat.
