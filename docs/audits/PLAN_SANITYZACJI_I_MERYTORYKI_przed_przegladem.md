> ARCHIWUM: stan przed przeglądem 2026-10-06. Ten dokument zawiera reguły i przykłady zakwestionowane w przeglądzie. Nie wdrażać go. Obowiązujący plan: [PLAN_SANITYZACJI_I_MERYTORYKI.md](../../PLAN_SANITYZACJI_I_MERYTORYKI.md).

# Kompleksowy i Rygorystyczny Plan Naprawy Merytoryki, Źródeł i Danych (Cracoscope Master Blueprint)

---

## 1. Architektura Danych i Nowa Hierarchia Źródeł

Projekt przechodzi z niekontrolowanego generowania LLM/Wikidanych na rygorystyczny standard **toponomastyki opartej na dowodach źródłowych (Evidence-Based Toponymy)**.

```mermaid
flowchart TD
    Obj["Obiekt miejski (ulica / plac / rondo / park / most)"] --> Disambig{"Disambiguacja i Typologia"}
    
    Disambig -->|"Typ: park, most, osiedle"| LayerLandmarks["Warstwa Landmarków\n(krakow_landmarks.geojson)"]
    Disambig -->|"Typ: ulica, aleja, plac, rondo"| LayerStreets["Warstwa Ulic\n(krakow_streets.geojson)"]
    
    LayerStreets --> Chrono{"Metryka Chronologiczna"}
    
    Chrono -->|"Stare Miasto, Wawel, Kazimierz, Kleparz (do 1926)"| S1["1. S. Tomkowicz (1926)\n[DOMENA PUBLICZNA / OPEN SOURCE]\nPierwotne miana łacińskie, baszty, cechy"]
    
    Chrono -->|"Pozostałe dzielnice historyczne (do 1995)"| S2["2. E. Supranowicz, IJP PAN (1995)\n[RCIN PAN]\nMonografia toponimiczna z paginacją s. XX"]
    
    Chrono -->|"Współczesne nazwy i zmiany (1990–2026)"| S3["3. Uchwały i Druki BIP RMK\n[AKTY PRAWA MIEJSCOWEGO]\nUzasadnienia patronackie, sygnatury, PDF"]
    
    Chrono -->|"Nowa Huta (1949–1989)"| S4["4. Encyklopedia Nowej Huty / Uchwały MRN\nMonografie toponimii socrealistycznej"]
    
    S1 & S2 & S3 & S4 --> BioPatron{"Weryfikacja Biograficzna Patrona"}
    
    BioPatron --> PSB["Polski Słownik Biograficzny (iPSB PAN/PAU)\n+ Encyklopedia Krakowa (Muzeum Krakowa 2023)"]
    
    PSB --> ExternalLink["Wikipedia wyłącznie jako odnośnik zewnętrzny\n'Więcej w Wikipedii ↗' (NIGDY jako źródło merytoryczne bazy)"]
```

---

## 2. Nowy Schemat Danych Obiektu (GeoJSON Properties Schema v2.0)

Dwuznaczne i podatne na halucynacje pola (takie jak `year` czy `summary`) zostają zastąpione ścisłą strukturą typologiczną:

```json
{
  "id": "tadeusza_kosciuszki",
  "entity_key": "street:vii_zwierzyniec:tadeusza_kosciuszki",
  "object_type": "street",
  "is_landmark": false,
  "name": {
    "pl": "Tadeusza Kościuszki",
    "en": "Tadeusz Kościuszko",
    "de": "Tadeusz Kościuszko"
  },
  "prefix": {
    "pl": "ulica",
    "en": "Street",
    "de": "Straße"
  },
  "full_name": {
    "pl": "ulica Tadeusza Kościuszki",
    "en": "Tadeusz Kościuszko Street",
    "de": "Tadeusz-Kościuszko-Straße"
  },
  "district": {
    "id": "VII",
    "name": "Dzielnica VII Zwierzyniec",
    "slug": "zwierzyniec"
  },
  "category": {
    "id": "historical_figures",
    "pl": "Postacie historyczne",
    "en": "Historical Figures",
    "de": "Historische Persönlichkeiten"
  },
  "chronology": {
    "naming_year": 1912,
    "naming_act": "DRK 1912",
    "earliest_attestation_year": 1257,
    "first_record_quote": "Droga na Zwierzyniec (1365)",
    "display_metric": "Uchwalono: 1912 r. (trakt średniowieczny)"
  },
  "patron": {
    "name": "Tadeusz Kościuszko",
    "nominative": "Tadeusz Kościuszko",
    "birth_year": 1746,
    "death_year": 1817,
    "role": {
      "pl": "Najwyższy Naczelnik Siły Zbrojnej Narodowej w powstaniu 1794 r., generał wojsk polskich i amerykańskich, bohater narodowy.",
      "en": "Supreme Commander of the 1794 National Uprising, Polish and American military general, national hero.",
      "de": "Oberster Anführer des Nationalaufstands von 1794, polnischer und amerikanischer General, Nationalheld."
    },
    "authority_source": "Polski Słownik Biograficzny / iPSB",
    "image": "https://upload.wikimedia.org/wikipedia/commons/.../Kosciuszko.jpg?width=360",
    "wiki_url": "https://pl.wikipedia.org/wiki/Tadeusz_Ko%C5%9Bciuszko"
  },
  "source": {
    "primary_authority": "Stanisław Tomkowicz (1926) / DRK 1912",
    "citation": "S. Tomkowicz, „Ulice i place Krakowa w ciągu dziejów”, Kraków 1926, s. 84; DRK 1912, s. 96",
    "url": "https://jbc.bj.uj.edu.pl/dlibra/publication/145274/edition/129211",
    "license": "Public Domain / Urzędowy akt prawny"
  },
  "resolution": {
    "has_resolution": true,
    "type": "historic_drk",
    "number": "Uchwała z dnia 17 lipca 1912 r.",
    "date": "1912-07-17",
    "bip_url": "https://jbc.bj.uj.edu.pl/Content/129211/PDF/NDIGCZAS002329_1912.pdf",
    "official_basis": "Uporządkowanie nazewnictwa po inkorporacji Zwierzyńca do Wielkiego Krakowa."
  }
}
```

---

## 3. Szczegółowy Plan Realizacji (Faza po Fazie)

---

### FAZA 1: Sanityzacja Krytyczna Patronów i Eliminacja Homonimów

#### 1. Cel i Diagnoza:
Wyeliminowanie kompromitujących błędów faktograficznych (piłkarze, żużlowcy, akordeoniści, działacze komunistyczni) oraz uzupełnienie 547 pustych wydmuszek biograficznych (`Postać historyczna / patron`).

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson), [`data/cache_patrons.json`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/cache_patrons.json).
* **Wyjście:** `data/krakow_streets.geojson`, `data/cache_patrons_curated.json`.
* **Nowy skrypt roboczy:** `scripts/pipeline/sanitize_patrons_critical.py`.

#### 3. Reguły algorytmiczne i korekty:
* **Czarna lista zakazanych ról:** Bezwzględny zakaz występowania ról sportowych, muzycznych współczesnych i komunistycznych na ulicach historycznych:
  * `ul. Henryka Dąbrowskiego` &rarr; Gen. Jan Henryk Dąbrowski (1755–1818), twórca Legionów Polskich we Włoszech, bohater Mazurka Dąbrowskiego (usunięcie roli: *„piłkarz”*).
  * `ul. Stefana Żeromskiego` &rarr; Stefan Żeromski (1864–1925), wybitny pisarz, autor „Przedwiośnia” i „Ludzi bezdomnych” (usunięcie roli: *„polski żużlowiec”*).
  * `ul. Wojciecha Weissa` &rarr; Wojciech Weiss (1875–1950), malarz Młodej Polski, profesor i rektor ASP w Krakowie (usunięcie roli: *„piłkarz”*).
  * `ul. Bartosza Głowackiego` &rarr; Wojciech Bartosz Głowacki (1758–1794), bohater spod Racławic, kosynier (usunięcie roli: *„polski akordeonista”*).
  * `ul. Kazimierza Morawskiego` &rarr; Prof. Kazimierz Morawski (1852–1925), rektor UJ i prezes PAU (usunięcie roli: *„oficer WP, ekonomista, działacz PZPR”*).
  * `ul. Bartłomieja Groickiego` &rarr; Bartłomiej Groicki (ok. 1534–1605), kodyfikator polskiego prawa magdeburskiego (usunięcie roli: *„d. po 1661 złotnik krakowski”*).
  * `ul. Bohdana Zaleskiego` &rarr; Józef Bohdan Zaleski (1802–1886), romantyczny poeta szkoły ukraińskiej (usunięcie roli: *„polski astronom”*).
  * `ul. Izaaka` &rarr; Izaak Jakubowicz (zm. 1653), fundator Synagogi Izaaka na Kazimierzu (zamiana linku URL z *„Izaak (cesarz Etiopii)”* na właściwy artykuł).
  * `ul. Adama Rysiewicza` &rarr; Adam Rysiewicz (1907–1944), organizator ucieczek z KL Auschwitz (usunięcie śmieciowego stringa: *„1955-”*).
* **Likwidacja 547 pustych ról (`Postać historyczna / patron`):**
  * Skrypt automatycznie pobiera zwięzłą notę encyklopedyczną (1 zwięzłe zdanie, max 140 znaków) z Encyklopedii Krakowa / iPSB dla czołowych postaci: Maria Skłodowska-Curie, Eliza Orzeszkowa, Juliusz Słowacki, Wojciech Korfanty, Bona Sforza, Królowa Jadwiga, ks. Piotr Skarga, gen. Witold Urbanowicz, ks. Józef Poniatowski, Ludwik Zamenhof.

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 1):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
assert count_forbidden_roles(streets) == 0, "Wykryto zakazane role (piłkarz/żużlowiec/akordeonista/PZPR)!"
assert check_url_hallucination("Izaak", "cesarz_Etiopii") == False, "Wykryto cesarza Etiopii na ul. Izaaka!"
assert count_stub_roles(streets, "Postać historyczna / patron") < 30, "Zbyt wiele nieuzupełnionych ról patronów!"
assert get_patron("marii_sklodowskiej_curie")["role"]["pl"] != "Postać historyczna / patron"
```

---

### FAZA 2: Disambiguacja Typów Obiektów Miejskich (Ulica vs Park vs Plac vs Rondo vs Osiedle)

#### 1. Cel i Diagnoza:
Zapobieżenie myleniu obiektów o tej samej nazwie patronackiej (np. **ul. Kościuszki** na Zwierzyńcu vs **Park Kościuszki** na Prądniku Białym; **Park Szymborskiej** przy Karmelickiej vs ewentualne ulice; **Plac Wolnica** vs ulice Kazimierza).

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson), [`data/krakow_landmarks.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_landmarks.geojson).
* **Wyjście:** rozdzielone zbiory danych z unikalnymi kluczami `entity_key`.
* **Skrypty i kod UI:** `scripts/pipeline/disambiguate_entities.py`, [`js/search.js`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/js/search.js), [`js/app.js`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/js/app.js).

#### 3. Reguły algorytmiczne:
* **Separacja warstw kartograficznych:**
  * Geometrie liniowe dróg (`LineString`, `MultiLineString`) pozostają **wyłącznie** w `krakow_streets.geojson`.
  * Obiekty powierzchniowe i punktowe (parki, lasy miejskie, mosty, estakady, zespoły urbanistyczne) znajdują się **wyłącznie** w `krakow_landmarks.geojson`.
  * Park Wisławy Szymborskiej, który błędnie figurował w ulicach z uchwałą RMK, zostaje przeniesiony do warstwy parków z zachowaniem metryki uchwały.
* **Format klucza encji (`entity_key`):**
  * `[typ]:[kod_dzielnicy]:[znormalizowana_nazwa]`
  * Przykład:
    * `street:vii:tadeusza_kosciuszki` (długość 1 200 m, Zwierzyniec).
    * `park:iv:tadeusza_kosciuszki` (powierzchnia 3.2 ha, Prądnik Biały – dworek Kościuszków).
* **Wyszukiwarka (`search.js`):**
  * Wyniki wyszukiwania grupują lub wyraźnie etykietują obiekty kolorowymi badge'ami:
    * `[ULICA]` &rarr; niebieski badge,
    * `[PARK / ZIELEŃ]` &rarr; szmaragdowy badge,
    * `[PLAC / RYNEK]` &rarr; bursztynowy badge,
    * `[RONDO]` &rarr; fioletowy badge.

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 2):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
streets_keys = get_all_entity_keys("data/krakow_streets.geojson")
landmarks_keys = get_all_entity_keys("data/krakow_landmarks.geojson")
assert len(streets_keys.intersection(landmarks_keys)) == 0, "Kolizja kluczy między ulicami a landmarkami!"
assert any("park:iv:tadeusza_kosciuszki" in k for k in landmarks_keys), "Brak Parku Kościuszki w landmarkach!"
assert any("street:vii:tadeusza_kosciuszki" in k for k in streets_keys), "Brak ul. Kościuszki w ulicach!"
```

---

### FAZA 3: Stanisław Tomkowicz (1926) jako Fundament Open Source dla Centrum Krakowa

#### 1. Cel i Diagnoza:
Uczynienie z monumentalnego dzieła Stanisława Tomkowicza *„Ulice i place Krakowa w ciągu dziejów: ich nazwy i zmiany”* (Biblioteka Krakowska nr 63–64, Kraków 1926) **głównego źródła toponimicznego** dla Starego Miasta, Wawelu, Kazimierza, Stradomia i Kleparza. Ponieważ autor zmarł w 1933 r., dzieło znajduje się w **Domenie Publicznej (Public Domain)**, gwarantując 100% otwartość prawną.

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** Cyfrowy skan JBC Tomkowicza (Jagiellońska Biblioteka Cyfrowa, sygnatura 145274), [`data/raw_sources/tomkowicz_1926/`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/raw_sources/tomkowicz_1926/).
* **Wyjście:** `data/sources/tomkowicz_1926_lexicon.json` (pełny indeks ~180 haseł z numerami stron i formami łacińskimi).
* **Nowy skrypt:** `scripts/pipeline/build_tomkowicz_lexicon.py`, `scripts/pipeline/inject_tomkowicz_master.py`.

#### 3. Reguły algorytmiczne:
* **Ekstrakcja toponimów z Tomkowicza:**
  * Dla każdej ulicy wewnątrz dawnych murów, Kazimierza i Kleparza pobierane są:
    1. Pierwotne miana łacińskie (np. *Platea Castrensis* dla Grodzkiej, *Platea Sutorum* dla Szewskiej, *Platea Fratrum* dla Brackiej).
    2. Nazwy staroniemieckie z ksiąg z lat 1300–1400 (np. *Burggasse*, *Schuczagasse*).
    3. Przypisanie obrony bram i baszt do cechów rzemieślniczych (kuśnierze, krawcy, szewcy, rzeźnicy).
    4. Dawne nieistniejące bramy (Brama Grodzka, Brama Szewska, Brama Sławkowska, Brama Mikołajska, Brama Nowa).
* **Struktura przypisu w GeoJSON:**
  * `source.name`: `"S. Tomkowicz, Ulice i place Krakowa w ciągu dziejów (BK 63-64, 1926)"`.
  * `source.url`: `"https://jbc.bj.uj.edu.pl/dlibra/publication/145274/edition/129211"`.
  * `source.label`: `"Domena Publiczna / Tomkowicz 1926"`.
  * `source.page`: numer strony w druku (np. `s. 45–48`).

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 3):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
tomkowicz_streets = get_streets_with_source(streets, "Tomkowicz")
assert len(tomkowicz_streets) >= 160, f"Zbyt mało ulic opartych na Tomkowiczu ({len(tomkowicz_streets)} < 160)!"
for st_id in ["grodzka", "florianska", "szewska", "slawkowska", "bracka", "kanonicza", "szeroka"]:
    feat = get_feature(streets, st_id)
    assert "Tomkowicz" in feat["properties"]["source"]["name"], f"Ulica {st_id} nie ma źródła Tomkowicz!"
    assert len(feat["properties"]["former_names"]) >= 2, f"Ulica {st_id} nie ma łacińskich nazw dawnych!"
```

---

### FAZA 4: Monografia E. Supranowicz (PAN 1995) – Uzupełnienie i Czystość Przypisów

#### 1. Cel i Diagnoza:
Wykorzystanie monografii prof. Elżbiety Supranowicz *„Nazwy ulic Krakowa”* (IJP PAN, 1995) jako drugiego filaru dla dzielnic przyłączonych w latach 1910–1973 (Podgórze, Dębniki, Krowodrza, Zwierzyniec, Grzegórzki) oraz **bezwzględne usunięcie fałszywych przypisów do Supranowicz z ulic wytyczonych po 1995 roku**.

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/cache_supranowicz.json`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/cache_supranowicz.json) (1.25 MB).
* **Wyjście:** `data/krakow_streets.geojson`.
* **Nowy skrypt:** `scripts/pipeline/curate_supranowicz_citations.py`.

#### 3. Reguły algorytmiczne:
* **Weryfikacja chronologiczna (Sanity Check 1995):**
  * Jeśli ulica powstała lub otrzymała nazwę **po 1995 r.** (np. uchwały z lat 1998, 2012, 2023), skrypt **bezwzględnie usuwa** etykietę `Źródło: E. Supranowicz`! 
  * W to miejsce wprowadzane jest właściwe źródło: `Uchwała RMK (BIP)` lub `TERYT / Rejestr EMUiA`.
* **Wzbogacenie o paginację:**
  * Dla 610 haseł Supranowicz podpiąć zindeksowane numery stron `s. [XX]` z rejestru RCIN PAN, aby badacz/użytkownik miał natychmiastowy dostęp do konkretnego akapitu książki.

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 4):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
false_supranowicz = [
    f for f in streets if f["properties"].get("chronology", {}).get("naming_year", 0) > 1995
    and "Supranowicz" in str(f["properties"].get("source", {}))
]
assert len(false_supranowicz) == 0, f"Wykryto {len(false_supranowicz)} ulic po 1995 r. fałszywie cytujących Supranowicz 1995!"
```

---

### FAZA 5: Współczesne Prawo Miejscowe – Integracja 170+ Uchwał RMK z BIP (1990–2026)

#### 1. Cel i Diagnoza:
Realizacja flagowej obietnicy portalu: podpięcie autentycznych aktów prawa miejscowego dla ulic współczesnych. Obecnie w bazie są tylko 2 uchwały; odblokujemy **ponad 170 gotowych, sparsowanych uchwał** z [`data/cache_bip_full.json`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/cache_bip_full.json).

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/cache_bip_full.json`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/cache_bip_full.json) (836 KB), [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson).
* **Wyjście:** `data/krakow_streets.geojson`.
* **Nowy skrypt:** `scripts/pipeline/integrate_bip_resolutions_full.py`.

#### 3. Reguły algorytmiczne:
* **Dopasowanie kluczy (Normalizacja toponimiczna):**
  * Skrypt łączy uchwały z BIP z ulicami GeoJSON za pomocą znormalizowanego klucza:
    `normalize_street(bip.street) == normalize_street(feature.name.pl)`
* **Wstrzyknięcie pełnego rekordu prawnego do `properties.resolution`:**
  * `has_resolution: true` (flaga odblokowująca widok w UI),
  * `number`: sygnatura uchwały (np. `Uchwała Nr CXII/3045/23`),
  * `date`: data sesji Rady Miasta (np. `2023-05-17`),
  * `bip_url`: bezpośredni URL do strony aktu w BIP Kraków,
  * `pdf_url`: bezpośredni URL do zeskanowanego PDF z podpisem Prezydenta,
  * `druk_number`: numer Druku RMK (np. `Druk RMK nr 3422`),
  * `official_justification`: autentyczny, pełny cytat z uzasadnienia wniosku o nadanie nazwy ulicy (wyjaśniający motywację Rady Miasta).
* **Aktualizacja interfejsu ([`js/app.js`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/js/app.js)):**
  * Sprawdzenie warunku `props.resolution.has_resolution` i renderowanie karty *„Akt Prawa Miejscowego RMK”* z bezpośrednim przyciskiem *„Otwórz Druk z Uzasadnieniem (PDF)”*.

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 5):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
bip_resolved = [f for f in streets if f["properties"].get("resolution", {}).get("has_resolution") == True]
assert len(bip_resolved) >= 170, f"Zbyt mało aktywnych uchwał RMK ({len(bip_resolved)} < 170)!"
for feat in bip_resolved:
    res = feat["properties"]["resolution"]
    assert res["number"].startswith("Uchwała") or "/" in res["number"], "Nieprawidłowy format sygnatury uchwały!"
    assert "bip.krakow.pl" in res["bip_url"], "Brak bezpośredniego odnośnika do BIP!"
    assert len(res.get("official_justification", "")) > 50, "Brak oficjalnego uzasadnienia RMK!"
```

---

### FAZA 6: Rekonstrukcja Metryki Czasu i Likwidacja Fałszywego „Średniowiecza”

#### 1. Cel i Diagnoza:
Wyeliminowanie sytuacji, w której 1 179 ulic bez daty wyświetla w panelu *„Początki: Średniowiecze”*, oraz likwidacja mylenia roku narodzin patrona z rokiem wytyczenia ulicy.

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson), [`js/app.js`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/js/app.js).
* **Wyjście:** zaktualizowany GeoJSON ze strukturą `chronology`, poprawiony `js/app.js`.
* **Nowy skrypt:** `scripts/pipeline/migrate_chronology_schema.py`.

#### 3. Reguły algorytmiczne:
* **Rozdzielenie pól w schemacie:**
  * Usunięcie zagregowanego, wieloznacznego pola `year: int`.
  * Wprowadzenie `chronology.naming_year` (kiedy nadano nazwę) oraz `chronology.earliest_attestation_year` (kiedy trakt poświadczono w źródłach).
  * Data urodzenia patrona trafia **wyłącznie** do `patron.birth_year`.
* **Poprawka w kodzie frontendu ([`js/app.js`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/js/app.js#L774-L777)):**
  ```javascript
  // Nowa, rzetelna logika renderowania metryki czasu:
  const chrono = props.chronology;
  let timeText = 'Brak danych archiwalnych';
  if (chrono && chrono.naming_year) {
    timeText = `Nazwa od: ${chrono.naming_year} r.`;
    if (chrono.earliest_attestation_year && chrono.earliest_attestation_year < chrono.naming_year) {
      timeText += ` (trakt: ${chrono.earliest_attestation_year} r.)`;
    }
  } else if (chrono && chrono.earliest_attestation_year) {
    timeText = `Wzmianka: ${chrono.earliest_attestation_year} r.`;
  }
  document.getElementById('drawer-year').textContent = timeText;
  ```

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 6):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
assert "Średniowiecze" not in open("js/app.js", encoding="utf-8").read(), "Wykryto sztywny fallback 'Średniowiecze' w kodzie JS!"
lema = get_feature(streets, "stanislawa_lema")
assert lema["properties"]["chronology"]["naming_year"] >= 2000, "Ulica Lema ma błędny rok nazwania!"
assert lema["properties"]["patron"]["birth_year"] == 1921, "Patron Lem ma błędny rok urodzenia!"
```

---

### FAZA 7: Sanityzacja Wielojęzyczności (i18n) i Tłumaczeń Obiektów

#### 1. Cel i Diagnoza:
Zlikwidowanie 2 753 powtórzeń pustego szablonu `"Historische Straße. Gelegen in Krakau."` w języku niemieckim oraz komicznych kalek językowych (70 placów i rond nazwanych jako `Street` / `Straße`).

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson).
* **Wyjście:** `data/krakow_streets.geojson`.
* **Nowy skrypt:** `scripts/pipeline/curate_i18n_translations.py`.

#### 3. Reguły algorytmiczne:
* **Słownik reguł typologicznych dla języka angielskiego i niemieckiego:**
  | Prefiks PL | Prefiks EN | Przyrostek / Prefiks DE | Przykład EN | Przykład DE |
  | :--- | :--- | :--- | :--- | :--- |
  | **plac** | `Square` | `-Platz` | *Bohaterów Getta Square* | *Helden-des-Ghettos-Platz* |
  | **rynek** | `Market Square` | `-Marktplatz` | *Main Market Square* | *Hauptmarkt* |
  | **rondo** | `Roundabout` | `-Kreisverkehr` | *Mogilskie Roundabout* | *Mogilskie-Kreisverkehr* |
  | **aleja** | `Avenue` | `-Allee` | *3 Maja Avenue* | *3.-Mai-Allee* |
  | **bulwar** | `Boulevard` | `-Boulevard` | *Czerwieński Boulevard* | *Czerwieński-Boulevard* |
* **Generowanie rzetelnych opisów niemieckich (`etymology.de`):**
  * Zastąpienie szablonu zwięzłym, zredagowanym tekstem:
    * Dla patronów: `"Benannt zu Ehren von [Name] ([Rolle DE]). [Kontekst dzielnicy]."`
    * Dla toponimów: `"Historischer Straßenname abgeleitet von [Bedeutung]. Gelegen in [Bezirk]."`

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 7):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
de_boilerplate_count = count_exact_strings(streets, "properties.etymology.de", "Historische Straße. Gelegen in Krakau.")
assert de_boilerplate_count == 0, f"Wykryto {de_boilerplate_count} wystąpień pustego spamu w j. niemieckim!"
rynek = get_feature(streets, "glowny")
assert rynek["properties"]["full_name"]["en"] in ["Main Market Square", "Rynek Główny (Main Market Square)"]
assert rynek["properties"]["full_name"]["de"] in ["Hauptmarkt", "Rynek Główny (Hauptmarkt)"]
```

---

### FAZA 8: GIS Spatial Join z 18 Dzielnicami i Czyszczenie Geometrii

#### 1. Cel i Diagnoza:
Rozwiązanie problemu 2 753 ulic mających wpisaną dzielnicę jako `"Kraków"`, scalenie zduplikowanych tras (Grot-Rowecki, Pułaski) i usunięcie ścinek granicznych < 15 m.

#### 2. Pliki wejściowe i wyjściowe:
* **Wejście:** [`data/krakow_streets.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_streets.geojson), [`data/krakow_districts.geojson`](file:///c:/Users/Slwstr/Desktop/ulice_krakowa/data/krakow_districts.geojson).
* **Wyjście:** `data/krakow_streets.geojson`.
* **Nowy skrypt:** `scripts/pipeline/spatial_join_districts_and_clean.py`.

#### 3. Reguły algorytmiczne:
* **Spatial Join przy użyciu biblioteki Shapely:**
  * Dla każdej geometrii ulicy wyznaczany jest punkt reprezentatywny (`representative_point()` lub centroid rzutowany na linię).
  * Punkt testowany jest pod kątem zawierania (`polygon.contains(point)`) w granicach 18 dzielnic z `krakow_districts.geojson`.
  * Wartość `district` w GeoJSON przyjmuje oficjalny format:
    `"district": { "id": "I", "name": "Dzielnica I Stare Miasto", "slug": "stare_miasto" }`.
* **Scalenie duplikatów magistralnych:**
  * Odcinek 28 m `Generała Stefana Grota-Roweckiego` zostaje złączony (`unary_union`) z odcinkiem 3 429 m `Stefana Grota-Roweckiego` w jeden ciągły obiekt `MultiLineString`.
  * To samo dla `Kazimierza Pułaskiego` (odcinki 61 m i 231 m).
* **Eliminacja mikro-odpadów granicznych i literówek:**
  * Usunięcie 18 ścinek < 15 m (`Południowa` 1m, `do Zamku` 1m, `Krzyszkowicka` 2m, `Mirkówki` 7m).
  * Usunięcie literówki OSM `Nazertańska` (46 m) i scalenie jej geometrii z `ul. Nazaretańską`.

#### 4. Kryteria Ewaluacji i Testy Automatyczne (Brama QA 8):
```python
# Asercje testowe w 06b_strict_substantive_qa.py
streets_with_generic_district = [f for f in streets if f["properties"].get("district", {}).get("name") in ["Kraków", None, ""]]
assert len(streets_with_generic_district) == 0, f"Wykryto {len(streets_with_generic_district)} ulic z dzielnicą 'Kraków' zamiast dzielnicy I–XVIII!"
short_slivers = [f for f in streets if (f["properties"].get("length_meters") or 0) < 15]
assert len(short_slivers) == 0, f"Wykryto {len(short_slivers)} mikro-ścinek granicznych < 15 m!"
```

---

### FAZA 9: Wdrożenie i Zautomatyzowany Egzamin Akceptacyjny (Master QA)

#### 1. Cel:
Zastąpienie starego, powierzchownego testu `06_validate_dataset.py` nowym, nieubłaganym skryptem audytowym:
`scripts/pipeline/06b_strict_substantive_qa.py`.

#### 2. Karta Oceny i Bramy Jakościowe (12 Wymogów 100% PASS):

| Nr Bramy | Wymóg Jakościowy | Dopuszczalny Margines Błędu | Metoda Testowa |
| :---: | :--- | :---: | :--- |
| **G1** | Zero ról kuriozalnych u patronów (piłkarze/żużlowcy/PZPR) | **0** | Skaner słów kluczowych w `patron.role` |
| **G2** | Redukcja pustych ról (`Postać historyczna / patron`) | **< 30 (< 3%)** | Sprawdzenie unikalności i długości notki |
| **G3** | Zero linków Wikipedii do stron ujednoznaczniających lub etiopskich | **0** | Weryfikacja domen i URL w `wiki_url` |
| **G4** | Rozłączność encji Ulica vs Park (Kościuszko, Szymborska) | **0 kolizji** | Unikalność kluczy `entity_key` |
| **G5** | Tomkowicz (1926) jako nadrzędne źródło dla Starego Miasta | **≥ 160 ulic** | Sprawdzenie atrybucji w Dzielnicy I |
| **G6** | Zero ulic po 1995 r. fałszywie cytujących Supranowicz 1995 | **0** | Reguła chronologiczna: `naming_year > 1995` |
| **G7** | Podpięcie autentycznych uchwał RMK z BIP z uzasadnieniem | **≥ 170 ulic** | `resolution.has_resolution == True` |
| **G8** | Likwidacja fałszywego „Średniowiecza” w interfejsie JS | **0 wystąpień** | Analiza kodu `js/app.js` |
| **G9** | Zlikwidowanie szablonu DE (`Historische Straße. Gelegen in Krakau.`) | **0 (0%)** | Test unikalności tekstu niemieckiego |
| **G10** | Zero placów i rond przetłumaczonych jako `Street` / `Straße` | **0** | Walidacja reguł prefiksów i18n |
| **G11** | 100% ulic z przypisaną jedną z 18 Dzielnic Krakowa | **0 z 'Kraków'** | Spatial join check (`district.id in I..XVIII`) |
| **G12** | Likwidacja mikro-odpadów granicznych < 15 m i duplikatów | **0** | Filtr długości i spójności sieci dróg |

---

## 5. Kolejność Realizacji i Zależności Między Fazami

Wdrożenie zostanie przeprowadzone w logicznych, bezpiecznych krokach z tworzeniem kopii zapasowych (`krakow_streets.geojson.bak`):

```
[FAZA 1] Sanityzacja patronów (usuwamy piłkarzy/żużlowców i uzupełniamy biogramy)
   ↓
[FAZA 2] Disambiguacja encji miejskich (rozdzielamy ulicę Kościuszki od Parku Kościuszki)
   ↓
[FAZA 3] Baza S. Tomkowicza 1926 (zasypujemy centrum Krakowa wiedzą Open Source)
   ↓
[FAZA 4] Baza E. Supranowicz 1995 (uzupełniamy przedmieścia, czyścimy fałszywe cytaty po 1995)
   ↓
[FAZA 5] Integracja 170+ uchwał BIP RMK (odblokowujemy akty prawne dla współczesnych ulic)
   ↓
[FAZA 6] Nowy schemat chronologii (usuwamy „Średniowiecze” z frontendu i rozdzielamy daty)
   ↓
[FAZA 7] Naprawa i18n (słownik prefiksów plac/rondo/rynek i usunięcie spamu DE)
   ↓
[FAZA 8] GIS Spatial Join (przypisujemy 18 dzielnic i czyścimy ścinki graniczne < 15 m)
   ↓
[FAZA 9] Uruchomienie Master QA Suite (weryfikacja 12 bram jakościowych na 100% PASS)
```
