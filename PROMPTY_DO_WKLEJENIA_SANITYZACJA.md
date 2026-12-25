# Zlecenia do wklejenia — wszystkie etapy po S00

> **Uwaga (2026-12-25):** ten dokument opisuje dawną ścieżkę z modelami GPT i zostaje jako zapis historii. Obowiązuje [plan 3.0, sekcja 10](PLAN_SANITYZACJI_I_MERYTORYKI.md#10-zmienione-warunki-formalne-wersja-30), [dobór modeli Haiku/Opus](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md) i [instrukcja pracy](docs/CURATION.md).

Instrukcja do [obowiązującego planu](PLAN_SANITYZACJI_I_MERYTORYKI.md) i [pełnych promptów ról](PROMPTY_SANITYZACJI_I_MERYTORYKI.md). Modele i ustawienia: [dobór modeli](DOBOR_MODELI_SANITYZACJI_I_MERYTORYKI.md). Przygotowanie tych zleceń nie uruchamia agentów i nie potwierdza odbioru żadnego etapu.

Każdy blok poniżej można wkleić jako pierwszą wiadomość nowego chatu pracującego w tym projekcie. W trybie ręcznym model ustaw przed wysłaniem. [Automatyczny koordynator](AUTOMATYCZNY_KOORDYNATOR_SANITYZACJI.md) uruchamia subagentów z jawnymi ustawieniami, a [osobne prompty recenzentów](PROMPTY_RECENZENTOW_SANITYZACJA.md) doprecyzowują odbiór każdego etapu. Agent czyta wskazany istniejący plik z pełnymi instrukcjami i wykonuje jego zakres; krótki blok nie zastępuje kontraktu, dozwolonych ścieżek i bram odbioru.

S00 i jego recenzję opisano w indeksie promptów. Po recenzji S00 uruchom koordynatora z sekcji 1. Wszystkie zlecenia sprawdzają rzeczywisty stan zależności; nie zakładają, że wcześniejszy agent zakończył pracę.

## Co można uruchamiać niezależnie i równolegle

„Równolegle” znaczy po spełnieniu zależności własnej karty i z rozłącznym zakresem. Gotowy prompt sam nie spełnia zależności.

| Moment | Co może działać równolegle | Warunki |
| --- | --- | --- |
| Po odbiorze S00 i wypełnieniu kart przez koordynatora | S01 i S02 | UI/HTML/i18n należą do S01; schematy, pipeline i rejestry początkowe do S02. Nie edytują tych samych modułów. |
| Po odbiorze S01 i S02 | S03-PILOT | Pilotaż czeka na oba etapy. |
| Po odbiorze pilotażu | S03-MIGRATION | Obejmuje integrację odebranego pilotażu i strukturalną migrację obu zbiorów. Nie uruchamiać obok drugiego integratora wspólnych rejestrów. |
| Po odbiorze S03-MIGRATION | S04-A, S04-B, S04-C, S04-D oraz zwykłe kontrole S06 | Osobne paczki, narzędzia i cache; koordynator rozdziela dokumenty i wyznacza właściciela wspólnego źródła. S06 nie rozstrzyga scalenia tożsamości bez odpowiedniego S05. |
| Gdy źródła konkretnej partii są odebrane i zintegrowane | Jej S05 obok pozostałych prac S04 i rozłącznych prac GIS | Nie trzeba czekać na cały S04. Kilka S05 jednocześnie wymaga różnych ID kart oraz rozłącznych encji/twierdzeń. |
| Gdy PL, typ/tożsamość i potrzebny GIS danej partii są odebrane i zintegrowane | Jej S07 obok pozostałych S04/S05/S06 | Każda paczka tłumaczeń korzysta z konkretnej wersji odebranego PL; nie tłumaczy treści zmienianej właśnie przez innego agenta. |
| Gdy istnieją odebrane paczki potrzebne następnemu zadaniu | Częściowy S08 obok badań rozłącznych partii | Jeden integrator zapisuje wspólne rejestry; karta integracji wskazuje dokładne paczki i zależności. Nie wymaga ukończenia całej bazy lub niepowiązanego S07. |
| Po zintegrowaniu merytoryki, GIS i tłumaczeń partii w zamrożonym staging | S08-AUDIT tej partii obok opracowania innych partii | Ulice i landmarki mają osobne przydziały. Kilku audytorów może działać z różnymi ID kart, osobnymi katalogami wyników i wersjonowanym wejściem. |
| Gdy autor zapisał kompletny wynik ready_for_review | Recenzja tej paczki obok pracy nad innymi | Recenzent ocenia zamrożoną rewizję; autor nie edytuje jej w trakcie odbioru i nie recenzuje własnej pracy. |
| Przed końcowym odbiorem wydania | G-AUDIT-ALL i G-RETENTION, następnie G-RELEASE | Wszystkie wymagane audyty obu zbiorów są aktualne; błędy blokujące poprawione i ponownie sprawdzone. |

Koordynator jest jedynym właścicielem zapisu tasks.json/coverage.json, integrator — wspólnych zbiorów. Nie uruchamiaj jednocześnie dwóch koordynatorów lub dwóch integratorów zapisujących ten sam stan. Osobne chaty i różne modele nie rozdzielają automatycznie plików.

Dla S04/S05/S06/S07/S08 i audytów potrzebna jest wypełniona karta. Bloki poniżej wybierają tylko jedną kartę przydzieloną danej roli. Jeśli uruchamiasz kilka agentów tej samej roli, skorzystaj z zleceń z rzeczywistymi ID przygotowanych przez koordynatora albo dopisz „ID zadania: ...”. Nie kopiuj tego samego przydziału do dwóch chatów. Koordynator zapisuje również modele, hashe, recenzenta i dozwolone ścieżki.

## 1. Koordynator — po recenzjach i przed przydziałami

Model: **Luna high**; sporne zależności i zakres odbioru końcowego: **Sol high**. Ten prompt jest powtarzalny.

```text
Pracujesz w C:/Users/Slwstr/Desktop/ulice_krakowa.
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/14_KOORDYNATOR.md

Odczytaj rzeczywiste karty, raporty i niezależne recenzje. Zaktualizuj statusy wyłącznie na ich podstawie. Przygotuj wypełnione karty kolejnych gotowych zadań, rozłączne zakresy i zależności, także dla parków, osiedli i innych landmarków.
Zapisz w dokumentacji przydziałów gotowe zlecenie do wklejenia dla każdego gotowego zadania: rzeczywiste ID karty, model/ustawienie, właściwy plik promptu i zakres. Przydziały tej samej roli muszą mieć różne ID i właścicieli. Wskaż, które można uruchomić równolegle.
Nie wykonuj napraw danych i nie uruchamiaj sam innych agentów. Zachowaj istniejące zmiany użytkownika. Zakończ raportem przydziałów i rzeczywistych blokad.
```

## 2. S01 — frontend

Model: **Sol high**. Po odbiorze S00; równolegle z S02.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/02_S01_FRONTEND.md

ID zadania: S01. Wykonaj wyłącznie S01 po potwierdzeniu odbioru S00 i zakresu karty. S02 może działać równolegle; nie edytuj jego schematów, rejestrów ani pipeline.
Zabezpiecz renderowanie, popraw komunikat nieustalonej daty i sprawdź UI PL/EN/DE, także istniejące parki, osiedla i pozostałe landmarki. Zachowaj zmiany użytkownika.
Wykonaj wymagane kontrole, zapisz artefakty i raport ready_for_review. Nie rozpoczynaj S03 i nie publikuj aplikacji.
```

## 3. S02 — kontrakt i pipeline

Model: **Sol high**. Po odbiorze S00; równolegle z S01.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/03_S02_PIPELINE.md

ID zadania: S02. Wykonaj wyłącznie S02 po potwierdzeniu odbioru S00 i zakresu karty. S01 może działać równolegle; nie edytuj jego UI, HTML ani i18n.
Utwórz kontrakt, schematy, rejestr encji, walidację i deterministyczny build do staging. Uwzględnij oba zbiory, wejścia dodatkowe, punktowe landmarki i G-RETENTION.
Nie naprawiaj zbiorowo faktów i nie nadpisuj produkcyjnych GeoJSON. Zapisz kontrole i raport ready_for_review. Nie rozpoczynaj S03 i nie publikuj aplikacji.
```

## 4. S03-PILOT — cały obieg na małej partii

Model: **Sol high**. Po niezależnym odbiorze S01 i S02.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/04_S03_PILOT.md

ID zadania: S03-PILOT. Potwierdź odbiór S01 i S02. Wykonaj wyłącznie pilotaż na 20–30 encjach z wymaganymi przypadkami, także parkiem, osiedlem i mostem oraz punktową geometrią.
Przeprowadź propozycje, dowody, przygotowanie do niezależnego odbioru, izolowany staging, wymagane kontrole i odtworzenie wejścia w zakresie tego promptu. Nie zatwierdzaj własnych ustaleń i nie przedstawiaj nieodebranych faktów jako zweryfikowanych.
Zapisz artefakty i raport ready_for_review. Nie uruchamiaj pełnej migracji, naprawy całej bazy ani publikacji.
```

## 5. S03-MIGRATION — pełna migracja strukturalna

Model: **Sol high**. Po odbiorze pilotażu.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/05_S03_MIGRACJA.md

ID zadania: S03-MIGRATION. Potwierdź niezależny odbiór S03-PILOT. Zintegruj odebrane wyniki pilotażu, jeśli nie zostały jeszcze zastosowane, i wykonaj pełną migrację strukturalną.
Imiennie rozlicz każdy rekord ulic, parków, osiedli i pozostałych landmarków oraz wejść dodatkowych. Zachowaj oryginały, ID, punkty, metadane, linki i historię. Import nie nadaje verified i nie rozstrzyga automatycznie merge/split/delete.
Sprawdź G-RETENTION, referencje, powtarzalność i izolowany rollback. Zapisz staging oraz raport ready_for_review. Nie nadpisuj bieżących GeoJSON, nie wykonuj S04 i nie publikuj.
```

## 6. S04-A — istniejące korpusy i cytaty

Model: **Sol xhigh**. Po odbiorze migracji; równolegle z S04-B/C/D i rozłącznym GIS.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/06_S04A_KORPUSY.md

Wykonaj jedną gotową, przydzieloną kartę S04-A. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór S03-MIGRATION, dokumenty, właściciela źródła i rozłączność zakresu.
Sprawdź właściwe dokumenty, roczniki, paginację, cytaty i powiązania ze współczesnymi obiektami. Każdy element karty otrzymuje dowód lub uzasadnione rozliczenie braku ustalenia.
Zapisz tylko własną paczkę i raport ready_for_review. Nie przepisuj wspólnych korpusów, rejestrów ani masterów, nie publikuj. Przy braku gotowej karty zapisz brakujące warunki zamiast dobierać zakres sam.
```

## 7. S04-B — Tomkowicz, skany i OCR

Model: **Luna high**; trudny odczyt/interpretacja: osobna karta dla **Sol xhigh**. Po odbiorze migracji.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/07_S04B_TOMKOWICZ.md

Wykonaj jedną gotową, przydzieloną kartę S04-B. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór S03-MIGRATION i zakres dokumentów/stron/hasła oraz własnych narzędzi.
Sprawdź właściwe wydanie i skan, przygotuj indeks z paginacją i wydobądź wyłącznie fakty odczytane ze źródła. OCR oraz podobna nazwa nie potwierdzają automatycznie twierdzenia lub współczesnej encji.
Nie wymuszaj liczby haseł, dat ani dawnych nazw. Niejasności odnotuj do osobnego rozstrzygnięcia. Zapisz własną paczkę, kontrole OCR/parsera i raport ready_for_review. Nie nadpisuj wspólnych danych i nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 8. S04-C — Supranowicz

Model: **Sol xhigh**. Po odbiorze migracji.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/08_S04C_SUPRANOWICZ.md

Wykonaj jedną gotową, przydzieloną kartę S04-C. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór S03-MIGRATION i rozłączny zakres haseł oraz parsera.
Odczytaj właściwe strony, sprawdź paginację i sens dat. Rozróżniaj istnienie obiektu, nadanie nazwy, poświadczenie i zdarzenia dotyczące sąsiednich obiektów. Zachowaj hipotezy jako hipotezy; cache nie zastępuje źródła.
Zapisz wyłącznie własną paczkę i raport ready_for_review, z dowodami lub udokumentowanymi brakami. Nie poprawiaj mastera/cache bezpośrednio i nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 9. S04-D — BIP

Model: **Sol high**. Po odbiorze migracji.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/09_S04D_BIP.md

Wykonaj jedną gotową, przydzieloną kartę S04-D. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór S03-MIGRATION i rozłączny zakres aktów/kandydatów.
Odczytaj dokumenty i załączniki. Sprawdź rodzaj oraz status aktu, właściwy obiekt, daty i dostępne uzasadnienie. Nie utożsamiaj ulicy, parku i ronda o tym samym patronie ani projektu z przyjętą uchwałą.
Rozlicz każdy przydzielony kandydat. Zapisz własną paczkę dowodów i raport ready_for_review. Nie ustawiaj flag ani faktów w masterze, nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 10. S05 — jedna partia merytoryki

Model: **Sol high**; trudne, wskazane kartą przypadki: **Sol xhigh**. Po odbiorze i integracji źródeł potrzebnych tej partii.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/10_S05_MERYTORYKA.md

Wykonaj jedną gotową, przydzieloną kartę S05, nie całą bazę. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór i integrację potrzebnych źródeł, wersję wejścia i rozłączne encje/twierdzenia.
Sprawdź tożsamość, typ, patronat, biogram, etymologię, daty i historię nazw oraz zredaguj PL wyłącznie z dowodów. Przydział może dotyczyć ulic, parków, osiedli lub pozostałych landmarków. Brak ustalenia nie usuwa obiektu z mapy.
Zapisz własną paczkę ze stanem przed/po, dowodami, nierozstrzygniętymi sprawami i raportem ready_for_review. Nie nadpisuj wspólnych danych, nie zatwierdzaj własnej pracy i nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 11. S06 — GIS

Model: **Sol high**. Zwykłe kontrole po odbiorze migracji; decyzje zmieniające tożsamość także po właściwym S05.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/11_S06_GIS.md

Wykonaj jedną gotową, przydzieloną kartę S06. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odbiór S03-MIGRATION; dla merge/split/delete i tożsamości sprawdź także wymagane ustalenia S05.
Sprawdź granice, geometrię, dzielnice i pomiary z właściwą metodą/układem. Zachowaj punktowe parki, osiedla i pozostałe landmarki; punkt nie dowodzi granic całego obszaru. Nie usuwaj obiektów na podstawie samej długości lub braku poligonu.
Zapisz odrębną paczkę, mapy i raport ready_for_review. Nie nadpisuj masterów ani wejściowych granic/OSM. Zachowaj rozłączność modułów GIS i wyników. Nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 12. S07 — tłumaczenia jednej partii

Model: **Luna high**. Po odbiorze i integracji PL/tożsamości oraz potrzebnego GIS.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/12_S07_TLUMACZENIA.md

Wykonaj jedną gotową, przydzieloną kartę S07. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Potwierdź odebrane, zintegrowane PL i typ/tożsamość tych encji, a dla tekstów lokalizacji wymagany GIS. Tłumacz konkretną utrwaloną wersję wejścia.
Przygotuj EN/DE bez dodawania faktów. Zachowaj niepewność, nazwy i typy ulic, parków, osiedli oraz pozostałych obiektów. Jawnie obsłuż brak tłumaczenia zgodnie z kontraktem.
Zapisz własną paczkę, mapowanie do PL/twierdzeń i raport ready_for_review. Nie zmieniaj PL, wspólnych danych ani nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 13. S08 — integracja odebranych paczek

Model: **Sol high**. Powtarzalny także przed zakończeniem całej bazy, gdy zależny etap potrzebuje zastosowanych wyników.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/15_S08_INTEGRATOR.md

Wykonaj jedną gotową, przydzieloną kartę integracji S08. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną według priorytetu i ID zgodnie z rejestrem. Sprawdź rzeczywiste odbiory paczek, hashe i zależności; nie integruj innego zakresu przy okazji.
Zastosuj odebrane propozycje przez builder i zbuduj wersjonowany staging. Imiennie rozlicz oba zbiory oraz wejścia dodatkowe, zachowując wszystkie parki, osiedla i pozostałe landmarki zgodnie z G-RETENTION. Przygotuj manifest, kontrole, listę dotkniętych encji/aspektów i rollback.
Gotową partię przekaż do niezależnego audytu. Integracja częściowa nie wymaga odbioru całej bazy i nie jest ukończeniem wydania. Zapisz faktyczny wynik integracji oraz raport ready_for_review. Nie prowadź równocześnie drugiego integratora, nie publikuj. Bez gotowej karty zapisz brakujące warunki.
```

## 14. S08-AUDIT — jedna partia ulic

Model: **Luna high**, recenzent **Sol high**. Po integracji tej partii w zamrożonym staging. Inne partie mogą nadal być opracowywane.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/16_S08_AUDYT_CALOSCI.md

Wykonaj jedną gotową kartę S08-AUDIT-Bxxx dla ulic. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną przydzieloną i gotową według priorytetu i ID. Potwierdź niezależność od autorów danych, manifest zakresu i zamrożoną wersję staging.
Sprawdź każdy przydzielony obiekt z osobna w rzeczywistych źródłach i aplikacji PL/EN/DE, domyślnie 50 encji. Zachowaj place, ronda i obiekty nieznanego typu w przydziale. Nie losuj, nie podmieniaj trudnych ulic i nie zaliczaj UI na podstawie JSON.
Zapisuj indywidualne karty po każdym obiekcie i postęp najpóźniej co 5. Rozlicz wszystkie aspekty, dowody, błędy i niewiadome. Nie poprawiaj badanych danych ani wspólnego coverage.json. Zakończ ready_for_review po kompletnym wykonaniu; niewykonane kontrole pozostają jawne. Nie deklaruj audytu całej bazy po jednej partii. Bez gotowej karty/staging zapisz brakujące warunki.
```

## 15. S08-AUDIT — jedna partia parków/osiedli/pozostałych landmarków

Model: **Sol high**, recenzent **Sol xhigh**. Można uruchomić równolegle z audytem innej partii ulic lub landmarków.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/16_S08_AUDYT_CALOSCI.md

Wykonaj jedną gotową kartę S08-AUDIT-Lxxx dla landmarków. Jeśli wskazano ID, użyj tej karty; inaczej wybierz jedną przydzieloną i gotową według priorytetu i ID. Potwierdź niezależność od autorów danych, manifest zakresu i zamrożoną wersję staging.
Sprawdź każdy przydzielony park, osiedle, most/kładkę i pozostały obiekt z osobna, domyślnie 50 encji. Zweryfikuj źródła, treść, dane dodatkowe, położenie punktu, mapowanie wejść, obecność w mapie/filtrach/wyszukiwaniu/szczegółach i PL/EN/DE. Nie wymagaj zmyślonych granic obszaru, powierzchni ani długości.
Zapisuj indywidualne karty po każdym obiekcie i postęp najpóźniej co 5. Rozlicz każdą pozycję, dowody, błędy i niewiadome oraz zachowanie obiektów. Nie poprawiaj danych ani wspólnego coverage.json. Zakończ ready_for_review po kompletnym wykonaniu; niewykonane kontrole pozostają jawne. Bez gotowej karty/staging zapisz brakujące warunki.
```

## 16. Niezależna recenzja etapu lub partii

Model recenzenta dla nowych odbiorów: **Sol high**. Dopisz rzeczywiste ID, jeśli istnieje kilka gotowych wyników lub uruchamiasz kilka recenzji równolegle.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/13_RECENZENT.md

Sprawdź jedno przydzielone zadanie lub paczkę ze statusem ready_for_review. Jeśli zlecenie zawiera ID, użyj go; inaczej wybierz jedno gotowe do niezależnej recenzji według priorytetu i ID. Potwierdź, że nie byłeś autorem ocenianych ustaleń/zmian.
Odczytaj kartę, raport, dokładną rewizję i hashe oraz oryginalne źródła. Sprawdź wszystkie bramy wymagane tej karty i pełny wymagany zakres odbioru. Przy audycie przejrzyj każdy przydzielony obiekt; przy migracji/buildzie sprawdź zachowanie parków, osiedli i pozostałych landmarków.
Zapisz własną recenzję z decyzjami i konkretnymi poprawkami. Nie zmieniaj raportu autora, faktów ani wspólnych statusów. Brak kontroli nie jest PASS. Nie integruj i nie publikuj; wynik przekaż koordynatorowi.
```

## 17. Końcowy odbiór całej bazy i wydania

Model: **Sol xhigh**, świeży niezależny recenzent zgodnie z polityką modeli. Uruchomić dopiero po przygotowaniu końcowego kandydata oraz aktualnym rozliczeniu wszystkich partii obu zbiorów.

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/13_RECENZENT.md

Wykonaj przydzieloną recenzję końcowego kandydata wydania: G-RETENTION, G-AUDIT-ALL i G-RELEASE. Potwierdź rzeczywistą kartę, manifest kandydata, wymagane wcześniejsze odbiory i swoją niezależność. Nie nadaj odbioru brakującym zależnościom w ramach skrótu.
Porównaj pełny zakres obu GeoJSON i mapowanie wejść dodatkowych z imiennym manifestem zachowania, scope_manifest.json, coverage.json, indywidualnymi wynikami i odbiorami. Każda ulica, park, osiedle i pozostały landmark musi mieć aktualny audyt; zmiany zakresu wymagają odebranych decyzji. Rozlicz aktualność danych, źródeł i renderera oraz brak luk/not_checked/otwartych P0/P1.
Sprawdź wymagane QA, zgodność artefaktu, linki, raport pokrycia i odtworzenie poprzedniego wydania. Rozdziel pełne pokrycie audytem od faktów nadal nierozstrzygniętych. Zapisz niezależny odbiór lub konkretną listę blokad. Nie zmieniaj danych ani raportów autorów i nie publikuj aplikacji.
```

Po potrzebnych poprawkach koordynator przygotowuje karty naprawcze do właściwych ról, integrator stosuje odebrane zmiany, a audytor wykonuje reaudyt dotkniętych aspektów w nowej rewizji. Ukończenie odbioru końcowego nie jest osobnym zleceniem publikacji.
