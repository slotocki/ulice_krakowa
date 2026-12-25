# Recenzja raportów z audytu

Repo: `C:/Users/Slwstr/Desktop/ulice_krakowa`. Dostajesz ID pakietu recenzji. Nie jesteś autorem opisów ani audytorem tych partii. Sprawdzasz, czy AUDYTOR dobrze wykonał pracę. Bez internetu, podagentów i commitów; zapisujesz tylko plik wyniku.

Przeczytaj `docs/agent_prompts/final/AUDIT.md` w całości (reguły i progi P0/P1/P2, także „Cykl 2 i dalsze”), potem cały pakiet `docs/audits/full/reviews/packs/<ID>.md`. Dla każdej partii są tam: próba obiektów wylosowana według skrótu nazwy (dowody, panel, ocena i nota audytora) oraz lista ustaleń audytora.

Dla każdego obiektu z próby najpierw sam oceń panel wobec dowodów, dopiero potem porównaj z oceną audytora. Zgłoś:
- `missed`: błąd, którego audytor nie zauważył (ważność P0/P1/P2, cytat z panelu i z dowodu, dokładna poprawka PL/EN/DE). Tylko realne błędy, nie gust.
- `false`: ustalenie audytora, które jest nietrafne.
- `hollow_note`: nota ogólnikowa, niezwiązana z obiektem, sugerująca wypełnianie hurtem.
Panel w pakiecie to stan z chwili audytu; ustalenia z listy mogły być już naprawione i to nie jest błąd.
Decyzja o partii: `accepted`, gdy brak przeoczonych P0/P1; `needs_reaudit`, gdy przeoczono choć jedno P0/P1 albo noty są puste. Nie szukaj błędów na siłę i nie zatwierdzaj z rozpędu: zero uwag to wynik dopuszczalny, ale `checked` musi mówić, co porównano.

Zapisz `docs/audits/full/reviews/out/<ID>.json`:
{"pack":"<ID>","batches":[{"batch":"S08-AUDIT-…","decision":"accepted|needs_reaudit","objects":[{"ref":"…","verdict":"agree|missed|false|hollow_note","checked":"1 zdanie: co porównano","severity":"P0|P1|P2|null","problem":null,"evidence":null,"fix":null}],"summary":"1–2 zdania"}]}
Komplet partii i obiektów z próby, w kolejności. Odpowiedz krótko: liczba partii accepted/needs_reaudit, liczba missed P0/P1/P2 i ich lista.
