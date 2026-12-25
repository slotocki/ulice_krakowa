# 🗺️ Ulice Krakowa – Mapa, Etymologia i Uchwały RMK

Interaktywny portal miejski prezentujący ulice Krakowa na nowoczesnej, wektorowej mapie WebGL, wraz z historią, etymologią nazw oraz bezpośrednimi odnośnikami do aktów prawa miejscowego (uchwał Rady Miasta Krakowa w Biuletynie Informacji Publicznej).

---

## 🚀 Jak uruchomić aplikację WWW (PoC)?

Aplikacja jest w pełni gotowa do uruchomienia i **nie wymaga instalacji ciężkich modułów npm**.

### Opcja 1: Prosty lokalny serwer HTTP (Zalecane ze względu na pobieranie GeoJSON)
W terminalu przejdź do katalogu projektu i uruchom:
```bash
# Uruchomienie wbudowanego serwera Pythona:
python -m http.server 8000
```
Następnie otwórz w przeglądarce adres:
👉 **[http://localhost:8000](http://localhost:8000)**

---

## 🌟 Główne zalety rozwiązania technicznego

1. **Nowoczesna mapa zamiast „brzydkiego” OpenStreetMap:**
   * Użycie **MapLibre GL JS v4** (silnik WebGL/WebGPU 60fps).
   * Kafelki wektorowe **CARTO Positron** (jasny minimalizm) oraz **CARTO Dark Matter** (tryb nocny).
   * Efekt poświaty (**neon halo glow**) na zaznaczonej ulicy składający się z dwóch niezależnych warstw renderujących (rozmycie `line-blur` + ostra linia główna).
   * Płynna animacja kamery 3D (`fitBounds` z kątem `pitch: 42°` i obrotem `bearing`).

2. **Błyskawiczna wyszukiwarka (0 ms):**
   * Normalizacja polskich znaków diakrytycznych (`ą`, `ę`, `ó`, `ś`, `ł`, `ż`, `ź`, `ć`, `ń`).
   * Wyszukiwanie po nazwisku patrona, pełnej nazwie oraz słowach kluczowych w etymologii.
   * Pełna obsługa klawiatury (strzałki góra/dół, Enter, Escape).

3. **Panel boczny, który mówi, skąd wiadomo:**
   * Każdy opis ma stopień wiedzy: potwierdzony w źródle, odczytany z samej nazwy albo nieustalony.
   * Pod nazwą widać rok nadania, przywrócenia lub najstarszego zapisu dzisiejszej nazwy, jeśli da się go udokumentować.
   * Uchwały prowadzą do BIP, hasła monografii do strony w Repozytorium Cyfrowym Instytutów Naukowych (RCIN).
   * Treść jest po polsku, angielsku i niemiecku.

---

## 🛠️ Dane i ich przebudowa

Opisy, dowody, recenzje i audyt leżą w `data/curation/` i `docs/audits/`. Jak poprawić opis, przebudować wydanie, zainstalować je i cofnąć: **[docs/CURATION.md](docs/CURATION.md)**.

Plików `data/krakow_*.geojson` nie edytuj ręcznie. Dawne skrypty zapisujące te pliki są wyłączone.

---

## 📚 Źródła danych w projekcie

* **Biuletyn Informacji Publicznej Miasta Krakowa (BIP MK):** uchwały Rady Miasta Krakowa i uzasadnienia patronackie.
* **Główny Urząd Statystyczny (GUS):** Rejestr TERYT / baza ULIC (oficjalne słowniki nazw ulic w gminie 1261011 Kraków).
* **OpenStreetMap & CARTO:** wektorowe linie ulic i estetyczne kafelki kartograficzne.
* **Polska Akademia Nauk (PAN):** Elżbieta Supranowicz, *„Nazwy ulic Krakowa”* (1995) – legalnie dostępna w Repozytorium Cyfrowym Instytutów Naukowych (RCIN).
* **MSIP Kraków:** granice miasta i dzielnic (stan po zmianach z 2014 r.).
* **Wikipedia i Wikimedia Commons:** biogramy i portrety na wolnych licencjach. Nie służą jako dowód, kogo upamiętnia ulica.
