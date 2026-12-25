# Uzupełnienie: release-2026-12-25

Zapis odpowiada na polecenie właściciela z 2026-12-25: dostosować plan do Claude Haiku i Opus, zaudytować raporty z audytu, rozważyć warunki formalne, sprawdzić w internecie 53 patronów, osiem miejsc, brakujące źródła i Marię Turzymę.

## Plan i warunki
Plan ma wersję 3.0. Sekcja 10 wymienia warunki zmienione i niezmienione wraz z powodami. Karty zadań dawnej ścieżki rozlicza `docs/orchestration/superseded_tasks.json`: 145 zastąpionych, 14 poza zakresem, 4 otwarte, 1 należy do właściciela.

## Recenzja raportów z audytu
Sprawdzono 84 z 84 partii na próbie 1000 z 2913 obiektów: 83 partie przyjęto, jedną (B023) zwrócono do ponownego audytu. Pominięto jedną usterkę P1 (ul. Kredowa) i 69 usterek P2, a jedno ustalenie audytu było nietrafne. Dwie wady systematyczne sprawdzono w całym zbiorze:
- 42 obiekty miały nazwę wymienioną w nieprzypisanym przepisie uchwały; 15 z nich przepis dotyczył. Dziewięć z tych ulic ma nazwę zniesioną uchwałą, a mapa nadal ją pokazuje.
- 227 objaśnień nie pokazywało źródła, choć teczka miała hasło Wikipedii. W 56 hasło potwierdzało fakt podany w tekście: w 50 dodano je w tej turze, w pozostałych 6 źródło było już dopisane wcześniejszą poprawką.

## Patroni (53)
26 ma źródło, które wprost wskazuje osobę, 12 ma poszlaki, dla 15 nie znaleziono niczego. Zmieniono m.in. patrona ul. Kostrzewskiego (epidemiolog, nie archeolog) i ul. Kurozwęckiego. Przy Waligórskim, Janowskim i Kosmowskiej panel mówi teraz, że nie ustalono, o którą osobę chodzi.

## Osiem miejsc i Maria Turzyma
- Wiadukt nad al. 29 Listopada: istnieje, położenie poprawiono. Nazwa jest opisowa.
- „Bulwar Lotników Wiślanych”: takiej nazwy nie ma. Opis odpowiada Bulwarowi Lotników Alianckich (uchwała CXII/1742/14), rekord poprawiono.
- Most św. Kingi, Most Ludwinowski, Most Niepodległości, Most Dąbski, Most Tadeusza Mazowieckiego, Bulwar Dąbie: nazw nie zna żadne sprawdzone źródło. Właściciel zdecydował 2026-12-25 o ich usunięciu z mapy (niżej: „Usunięcie sześciu nazw”).
- Maria Turzyma: to plac, nie ulica, około 140 m od poprzedniego miejsca. Poprawiono typ i położenie. Żadne źródło nie mówi wprost, kogo plac upamiętnia.
- Ulica Krakowiaków leży w Kryspinowie, poza Krakowem.

## Dawne opracowania
Cztery pliki w `data/raw_sources/` nie są wypisami z książek, na które się powołują (README w tym katalogu). Nowe dane z nich nie korzystają.

## Wynik
- 2763 ulice i 150 miejsc: 1087 opisów potwierdzonych w źródle, 1723 odczytane z samej nazwy, 103 nieustalone.
- Trzy kolejne audyty zmian (177, 25 i 4 obiekty, w tym cała partia B023): 0 P0, 2 P1 i 21 P2, wszystkie poprawione. Otwartych ustaleń: 0.
- P1 przy ul. Racheli ujawnił pominięte źródło: nazwy ulic w Bronowicach Małych (Racheli, Wesele, Złoty Róg, Wernyhory, Błażeja Czepca, Włodzimierza Tetmajera) wiążą się z „Weselem” Wyspiańskiego.
- Podwójne wpisy tego samego źródła usuwa teraz generator, dla całego zbioru.
- Wszystkie 2913 paneli otwarto w przeglądarce w trzech językach bez problemów. Instalację cofnięto i powtórzono, sumy kontrolne się zgadzają.
- 276 ustaleń przy obiektach nieaudytowanych ponownie zamknięto po sprawdzeniu aktualnego panelu (`docs/audits/full/cycle_07/closure.json`).

## Usunięcie sześciu nazw: release-2026-12-25b
Po tym wydaniu właściciel zdecydował: „Usuń wszystkie sześć”. Decyzję zapisuje `data/curation/owner_removals.json`.
- Mapa ma teraz 2763 ulice i 144 miejsca (razem 2907): 1087 opisów potwierdzonych w źródle, 1717 odczytanych z samej nazwy, 103 nieustalone. Liczby w sekcji „Wynik” dotyczą poprzedniego wydania.
- Rekordy, `entity_key` i dowody zostają w rejestrze, ale generator pomija je w plikach mapy, także przy następnych przebudowach. Aby przywrócić obiekt, trzeba usunąć jego wpis z tego pliku i przebudować wydanie.
- Pozostałe 2907 obiektów jest identycznych jak w poprzednim wydaniu, więc nowego audytu treści nie było (cykl 8: 0 zmienionych).
- Wszystkie 2907 paneli otwarto w trzech językach bez problemów. Pierwszy przebieg testu interfejsu przekroczył limit czasu, dwa następne przeszły bez błędów. Instalację cofnięto i powtórzono.
- Stary link do usuniętego miejsca otwiera mapę bez zaznaczenia.

## Czego nie ustalono
- 15 z 53 patronów, sześć nazw miejsc, patronka placu Marii Turzymy (żadne źródło nie mówi tego wprost).
- Recenzja raportów z audytu była próbą (1000 z 2913), więc w pozostałych obiektach mogą zostać pojedyncze pominięte usterki.
- Osiem cytatów pochodzi ze stron, które nie odpowiadały podczas sprawdzania, a pięciu nie udało się odnaleźć automatycznie. Nie użyto ich jako dowodu, z wyjątkiem dwóch przyjętych po ręcznym sprawdzeniu (ks. Kaczyński, ks. Machay).

Wydania nie opublikowano. Publikacja i odbiór należą do właściciela.
