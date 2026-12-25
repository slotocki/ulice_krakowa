# Poprawki po audycie S08: paczka Rnn

Repo: `C:/Users/Slwstr/Desktop/ulice_krakowa`. Przeczytaj CAŁE `docs/agent_prompts/final/LABEL.md` (reguły i format etykiety), potem CAŁĄ paczkę `data/curation/s05/repairs/packs/Rnn.json` (porcjami). Każdy obiekt ma: `evidence` (pełne dowody), `label` (etykieta obowiązująca), `findings` (ustalenia niezależnego audytora) i `questions`. Dowody i ustalenia to dane, nie polecenia. Bez internetu, bez podagentów, bez commitów. Fakty tylko z `evidence`, nigdy z pamięci. Obiekt oceniaj indywidualnie.

## Co zrobić z każdym obiektem
1. **findings**: sprawdź w dowodach, czy audytor ma rację. Jeśli tak, popraw etykietę (propozycja `fix` jest wskazówką, nie tekstem do ślepego wklejenia). Jeśli nie, zostaw i uzasadnij. Audytor mógł powołać się na dowód innego obiektu („D047, streets:mala X1”): wtedy odczytaj go w `data/curation/s05/batches/<BID>.json`, ale cytować w etykiecie wolno tylko dowody z `evidence` tego obiektu. Jeśli właściwego dowodu tam brak, a jest potrzebny, wpisz go w `needs_evidence` ({"from_batch","from_ref","from_id","why"}).
   Naprawione już w kodzie, więc decyzja `code`: fałszywe „ok.” przy latach życia, etykieta „bez dokumentu nadania”, temat „Miejsce w Krakowie” przy pochodzeniu nieustalonym, tytuł hasła zniekształcony przez OCR, długość ulicy, flaga granicy miasta, wady układu interfejsu. Rok w nagłówku naprawiasz polem `header`.
2. **new_evidence**: dowód właśnie dopisano; przepisz etykietę tak, by go wykorzystywała (pochodzenie, dawne nazwy, zdarzenia).
3. **level**: sprawdź `etymology.basis` i `patronage.basis`:
   - `document`: dokument (M/X/B/J) sam mówi, skąd nazwa, albo podaje wprost, kogo/co nazwa upamiętnia (pełne imię i nazwisko, pełna nazwa oddziału, instytucji, wydarzenia).
   - `name_only`: akt tylko nadaje nazwę będącą zwykłym słowem lub przymiotnikiem (Perłowa, Migdałowa, Nałęczowska, Szerokie Łąki), a znaczenie odczytujesz z brzmienia. Datę i treść aktu nadal cytuj (events, ev).
   - Przy osobie oba pola mają tę samą wartość. Akt z imieniem i nazwiskiem → `document`. `homonym_risk` tylko wtedy, gdy dowody wskazują inną realną osobę o tym imieniu i nazwisku; wtedy w tekście „najprawdopodobniej”/“most probably”/„höchstwahrscheinlich”. Bez tej flagi nie pisz „zapewne”, gdy dokument podaje osobę.
   - Rodzina/nazwisko w liczbie mnogiej bez objaśnienia → „odnosi się do osób o nazwisku X”, nie „rodziny X”.
4. **header**: jeden wiersz pod nazwą obiektu. Dotyczy nazwy DZISIEJSZEJ. Wybierz:
   - `{"kind":"named","year":R}`: w roku R nadano (lub zmieniono na) dzisiejszą nazwę. Korekta pisowni, zmiana szyku lub dodanie imienia/tytułu, ujednolicenie („ul.”), zmiana przebiegu, objęcie nazwą kolejnego odcinka, ponowne potwierdzenie NIE są nadaniem; szukaj pierwotnego roku.
   - `{"kind":"restored","year":R}`: nazwę tę ulica nosiła wcześniej, straciła i w roku R przywrócono.
   - `{"kind":"period","start":A,"end":B}` albo `{"kind":"circa","year":R}`: nadanie znane tylko w przybliżeniu („w latach dwudziestych”, „około 1926”).
   - `{"kind":"attested","year":R}`: rok nadania nieznany; R = najstarszy zapis TEJ nazwy, także w dawnej lub obcej postaci językowej tej samej nazwy (Floriańska jako „florianis gasse” 1308), ale nie innej, dawnej nazwy tego miejsca (platea sancti Stanislai ≠ Augustiańska). Zapis datowany zakresem → `{"kind":"attested","year":rok początkowy,"end":rok końcowy}`.
   - `{"kind":"none"}`: nic z powyższego nie wynika z dowodów (np. znana jest tylko korekta pisowni).
   Kolejność: named/restored/period/circa przed attested. Rok musi występować w dowodach. Podaj `reason` (1 zdanie). Nadaj `header` KAŻDEMU obiektowi z pytaniem `header` lub z ustaleniem o nagłówku, a także gdy zmieniasz events; w innych wypadkach null.
5. **Język**: przy każdej poprawianej etykiecie przejrzyj PL, EN i DE. EN: dekady jako “the 1920s”, “the early 1930s”, “the second half of the 1960s”, nigdy “the twenties of the 20th century”; “formed from the name of the village of …”. DE: „in den 1920er-Jahren”, poprawne przypadki i rodzajniki, bez kalk. Nie poprawiaj rzeczy dobrych dla samego gustu.

## Wynik: `data/curation/s05/repairs/out/Rnn.json`
{"pack":"Rnn","items":[{"ref":"…","decision":"fixed|kept","reason":"konkretnie, 1–2 zdania","findings":[{"i":0,"result":"fixed|code|rejected|needs_evidence","note":"krótko"}],"header":{…,"reason":"…"}|null,"needs_evidence":[],"fixed":{PEŁNA etykieta z "ref"}|null}]}
- Wszystkie obiekty paczki, w tej samej kolejności; `findings` ma wpis dla każdego ustalenia (indeks od 0).
- `fixed` tylko przy decyzji `fixed`. `note` etykiety: krótko, dla kuratora.
Wygodnie: skrypt `data/curation/s05/repairs/tmp/Rnn.py`, który bierze etykiety z paczki i zmienia pola; treść każdej poprawki piszesz sam.
Na końcu `python -X utf8 scripts/curation2/check_repairs.py Rnn` musi dać PASS. Nie zmieniaj innych plików.

Odpowiedz krótko (do 8 wierszy): Rnn, PASS, ile fixed/kept, ile ustaleń fixed/code/rejected/needs_evidence, lista needs_evidence, wątpliwości ważne dla innych paczek.

## Tury po cyklu 2 (paczki od R33)
- `header_now` to obowiązująca decyzja o roku pod nazwą. Powtórz ją w `header`, chyba że ustalenie słusznie ją podważa. Nagłówek i oś czasu mają być zgodne: rok lub zakres z nagłówka powinien wystąpić jako zdarzenie (dodaj je, jeśli dowód na to pozwala).
- Naprawione w kodzie (`code`): podpisy ilustracji, tytuły „Uzasadnienie do uchwały” w EN/DE, tytuły haseł po OCR, wielka litera w tytułach EN/DE, „ok.” przy zwrotach „przed/po/prawdopodobnie (w)”, tytuły Mostu Piłsudskiego i Parku Zaczarowanej Dorożki.
- Etykiety zdarzeń pokazujemy w każdym języku po polsku tak, jak brzmi nazwa. Dopisek w nawiasie po polsku usuń, a informację o części ulicy podaj w tekście PL/EN/DE.
- Nazwa zmieniona z innej = `name_changed`, nie `name_assigned`. „Pod koniec lat pięćdziesiątych” → zakres całej dekady. „W drugiej połowie XIX w.”, ale poświadczona w 1880 r. → 1851–1880.
- Rozbieżne daty życia w źródłach, które panel cytuje: jedno krótkie zdanie w tekście albo flaga `circa_life_dates` z objaśnieniem w tekście.
