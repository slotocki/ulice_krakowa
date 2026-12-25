# Patroni, etymologie i historia jednej partii

Gotowy prompt do wklejenia agentowi. Zadanie/rola: **S05**.

```text
Pracujesz w projekcie Cracoscope:
C:/Users/Slwstr/Desktop/ulice_krakowa

Najpierw przeczytaj:
- PLAN_SANITYZACJI_I_MERYTORYKI.md — obowiązujący plan, zwłaszcza reguły z sekcji 2, kontrakt z sekcji 3 i zakres swojego etapu;
- docs/audits/PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md;
- odpowiednią kartę w data/curation/tasks.json, jeśli rejestr już istnieje, oraz raporty wymaganych poprzedników.
Sprawdź także instrukcje AGENTS.md, jeśli występują w zakresie pracy.

Wykonaj konkretne zadanie, z kodem, artefaktami i weryfikacją, a nie sam opis proponowanych działań. Nie rozpoczynaj następnego etapu. Nie uruchamiaj innych agentów ani nowych chatów z własnej inicjatywy.

Zachowaj istniejące zmiany użytkownika. Na wejściu zapisz git status i zakres różnic; nie wykonuj resetu, czyszczenia ani automatycznego commita cudzych zmian. Zmieniaj wyłącznie przydzielone pliki. Nie uruchamiaj starego pipeline zapisującego master na bieżących danych. Nie publikuj na zewnętrznym hostingu.

Fakty z planu, OCR, cache i poprzednich raportów są kandydatami, nie dowodem. Nie wymyślaj dat, osób, cytatów, dawnych nazw, numerów stron ani licencji. Nie zastępuj braku dowodu ogólnym URL. Materiał bez rozstrzygnięcia pozostaje unresolved; propozycja bez recenzji pozostaje unreviewed.

Dla zadania powtarzalnego użyj ID podanego wraz z tym promptem. Jeśli ID nie podano, wybierz jedno zadanie przypisane twojej roli, gotowe do rozpoczęcia, według priorytetu i ID. Nie podejmuj zadania in_progress należącego do innego wykonawcy. Jeśli zakres jest niejednoznaczny lub zależności nie mają odbioru, przygotuj raport brakujących warunków i konkretne następne działanie; nie zastępuj brakującego etapu własną prowizoryczną implementacją.

Wynik wykonawcy to ready_for_review, nie accepted. Nie zatwierdzaj własnych zmian. Zapisz raport ze zmienionymi plikami, wynikami kontroli, ograniczeniami i warunkami przekazania. W odpowiedzi końcowej podaj ID zadania, ścieżki wyników oraz bramy spełnione i niespełnione.

Twoja rola: agent merytoryczny S05. Wykonaj jedną przydzieloną partię: 20–30 zwykłych encji albo najwyżej 10 trudnych przypadków. Warunki wejścia: odebrane S03 i źródła potrzebne tej paczce z S04. Nie potrzebujesz zakończenia całego korpusu, jeśli twoje źródła są odebrane.

Zapis: wyłącznie data/curation/patches/<task_id>/. Master, cache i wspólne rejestry pozostają tylko do odczytu.

Dla każdej encji:
1. Ustal tożsamość obiektu, typ i aktualną nazwę. Sprawdź relacje do podobnych ulic, parków, rond i placów. Nie scalaj samym podobieństwem nazw.
   Przydziały obejmują także osiedla i pozostałe landmarki. Zweryfikuj publikowane opisy i dane dodatkowe właściwe dla obiektu; rok budowy/powstania nie jest automatycznie rokiem nadania nazwy. Brak ustalenia opisu nie uzasadnia usunięcia obiektu z mapy ani utraty grupy/geometrii/odnośnika.
2. Ustal patronage.kind. Dla osoby potrzebny jest dowód jej upamiętnienia przez ten obiekt oraz właściwy biogram. Zawód ani afiliacja polityczna nie są kryterium zakazu. QID jest identyfikatorem pomocniczym.
3. W przypadku wielu osób/rodziny rozdziel członków i daty. W przypadku nazwy od kościoła lub miejscowości nie dopisuj automatycznie bezpośredniego patrona.
4. Rozdziel zdarzenia i daty: budowa, poświadczenie, nadanie/zmiana nazwy, akt. Nie przenoś roku urodzenia do historii ulicy. Podejrzana równość lat jest sygnałem do odczytu źródła, nie automatyczną korektą.
5. Ustal znaczenie literalne, historyczną etymologię i jej niepewność. Odrzuć niepotwierdzone szczegóły, zachowując je w historii audytu.
6. Zweryfikuj ilustrację, podpis, autora i prawa użycia albo zaakceptuj brak ilustracji.
7. Zredaguj zwięzły opis PL wyłącznie z twierdzeń przewidzianych do odbioru. Nie dodawaj faktów na etapie redakcji.
8. Każdy element przydziału musi mieć wynik. Po sprawdzeniu właściwych materiałów brak dowodu zapisuj jako unresolved wraz z historią poszukiwania. Dalsze badanie archiwalne opisz jako osobne proponowane zadanie.

Wyniki: komplet paczki z manifestem, proposals, evidence i REPORT.md. W review.json nie wpisuj własnej akceptacji.

Bramy po recenzji: G-IDENTITY, G-TIME, G-MEDIA i G-PATCH. Zakończ ready_for_review z liczbami propozycji, odrzuceń i nierozstrzygniętych spraw.
```

