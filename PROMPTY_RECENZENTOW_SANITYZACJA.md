Uwaga: aktywne REV-S01/REV-S02 r01 zostały uruchomione przed zmianą profilu i kończą się jako sol_xhigh.

> **Uwaga (2026-12-25):** ten dokument opisuje dawną ścieżkę z modelami GPT i zostaje jako zapis historii. Obowiązuje [plan 3.0, sekcja 10](PLAN_SANITYZACJI_I_MERYTORYKI.md#10-zmienione-warunki-formalne-wersja-30), [dobór modeli Haiku/Opus](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md) i [instrukcja pracy](docs/CURATION.md).

# Prompty recenzentów — każdy etap i brama końcowa

Aktualizacja 2026-10-08. [Plan](PLAN_SANITYZACJI_I_MERYTORYKI.md), [modele](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md), [automatyczny koordynator](AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md). Każdy poniższy blok jest gotowy do wklejenia; agent odczyta pełny prompt ze wskazanego pliku.

Dla etapów powtarzalnych koordynator przydziela rzeczywiste ID recenzji i wykonawcy. Nie uruchamiaj kilku recenzentów z tym samym przydziałem. S01/S02 mają już raporty w repozytorium; ich kompletność, status i zamrożoną rewizję trzeba uzgodnić przed odbiorem. Historycznie odebranego S00 nie wykonujemy ponownie z powodu zmiany modeli.

Recenzent jest zawsze świeżym agentem, odrębnym od autora. Sprawdza cały zakres wymagany planem; dla audytu każdą encję partii, dla tłumaczeń każdy zmieniony tekst. Brak wykonanej kontroli nie jest pass.

## Snapshot i baseline — S00

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/01_REV_S00.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/01_REV_S00.md
Zadanie do oceny: S00.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Frontend — S01

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/02_REV_S01.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/02_REV_S01.md
Zadanie do oceny: S01.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Kontrakt i pipeline — S02

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/03_REV_S02.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/03_REV_S02.md
Zadanie do oceny: S02.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Pilotaż — S03-PILOT

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/04_REV_S03_PILOT.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/04_REV_S03_PILOT.md
Zadanie do oceny: S03-PILOT.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Migracja — S03-MIGRATION

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/05_REV_S03_MIGRATION.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/05_REV_S03_MIGRATION.md
Zadanie do oceny: S03-MIGRATION.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Dotychczasowe korpusy — S04-A

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/06_REV_S04A.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/06_REV_S04A.md
Rodzina ocenianego zadania: S04-A; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Tomkowicz i skany — S04-B

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/07_REV_S04B.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/07_REV_S04B.md
Rodzina ocenianego zadania: S04-B; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Supranowicz — S04-C

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/08_REV_S04C.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/08_REV_S04C.md
Rodzina ocenianego zadania: S04-C; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## BIP i akty — S04-D

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/09_REV_S04D.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/09_REV_S04D.md
Rodzina ocenianego zadania: S04-D; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Merytoryka — zwykła partia — S05

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/10_REV_S05.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/10_REV_S05.md
Rodzina ocenianego zadania: S05; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## GIS — S06

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/11_REV_S06.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/11_REV_S06.md
Rodzina ocenianego zadania: S06; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Tłumaczenia EN/DE — S07

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/12_REV_S07.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/12_REV_S07.md
Rodzina ocenianego zadania: S07; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Integracja częściowa lub wydanie — S08

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/13_REV_S08.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/13_REV_S08.md
Rodzina ocenianego zadania: S08; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Audyt partii ulic — S08-AUDIT-B

Model: **GPT-6.1 Sol high**. Świeży, niezależny agent, inny niż autor. [Pełny prompt](docs/agent_prompts/reviews/14_REV_AUDYT_ULIC.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/14_REV_AUDYT_ULIC.md
Rodzina ocenianego zadania: S08-AUDIT-B; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Audyt parków/osiedli/landmarków — S08-AUDIT-L

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/15_REV_AUDYT_LANDMARKOW.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/15_REV_AUDYT_LANDMARKOW.md
Rodzina ocenianego zadania: S08-AUDIT-L; jedna konkretna przydzielona karta.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Końcowa ochrona wszystkich obiektów — G-RETENTION-AUDIT

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/16_REV_RETENTION.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/16_REV_RETENTION.md
ID własnej karty odbioru: G-RETENTION-AUDIT; oceń wskazany w niej kandydat wydania.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Końcowe pełne pokrycie — G-AUDIT-ALL-CHECK

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/17_REV_AUDIT_ALL.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/17_REV_AUDIT_ALL.md
ID własnej karty odbioru: G-AUDIT-ALL-CHECK; oceń wskazany w niej kandydat wydania.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```

## Odbiór kandydata wydania — RELEASE-FINAL

Model: **GPT-6.1 Sol high**. [Pełny prompt](docs/agent_prompts/reviews/18_REV_RELEASE.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/18_REV_RELEASE.md
ID własnej karty odbioru: RELEASE-FINAL; oceń wskazany w niej kandydat wydania.
Wykonaj niezależny odbiór wyłącznie gotowego, przydzielonego zakresu. Jeśli zlecenie zawiera konkretne ID recenzji i wykonawcy, mają one pierwszeństwo. Nie poprawiaj implementacji ani danych; zapisz recenzję tylko w ścieżkach własnej karty.
```


## Merytoryka — trudna partia S05

Model: **GPT-6.1 Sol high**. Wykonawca tej trudnej karty: **Sol xhigh**; recenzent musi być osobnym agentem. [Pełny prompt](docs/agent_prompts/reviews/10b_REV_S05_TRUDNE.md).

```text
Przeczytaj i wykonaj prompt: C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/reviews/10b_REV_S05_TRUDNE.md
Wykonaj niezależną recenzję jednej przydzielonej trudnej karty S05, najwyżej 10 encji. Użyj konkretnych ID recenzji i wykonawcy podanych w przydziale; nie wybieraj zakresu innego agenta. Odczytaj oryginalne dowody każdej propozycji i zapisz odbiór wyłącznie w ścieżkach własnej karty. Nie poprawiaj danych ani nie odbieraj własnej pracy.
```
