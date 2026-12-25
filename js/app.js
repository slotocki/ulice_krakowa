/**
 * Główna logika aplikacji Ulice Krakowa: MapLibre GL JS, warstwy, podświetlenie, interakcje
 */

// Style wektorowe z CARTO (darmowe, bez klucza API, oparte na wektorach i WebGL)
const MAP_STYLES = {
  positron: {
    name: 'Minimalny Jasny (Positron)',
    url: 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json'
  },
  dark: {
    name: 'Ciemny / Neon (Dark Matter)',
    url: 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json'
  },
  voyager: {
    name: 'Klasyczny Kolorowy (Voyager)',
    url: 'https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json'
  }
};

class KrakowStreetsApp {
  constructor() {
    this.currentStyle = 'positron';
    this.streetsData = null;
    this.landmarksData = null;
    this.showLandmarks = true;
    this.landmarkGroupFilter = 'all';
    this.borderData = null;
    this.showBorder = true;
    this.selectedStreetId = null;
    this.search = null;
    this.districtsData = null;
    this.showDistricts = false;
    this.showStreetNetwork = false; // Domyślnie czysta, czytelna mapa bez przesłaniających linii
    this.hoveredStreetId = null;
    this.pendingHoverId = null;
    this.hoverTimeout = null;
    this.expansionsData = null;
    this.showExpansionTimeline = false;
    this.isExpansionCollapsed = false;
    this.currentExpansionIndex = 1; // Domyślnie Wielki Kraków 1910-1915

    this.init();
  }

  async init() {
    // Ograniczenie obszaru mapy – zapobiega oddaleniu do mapy świata i ucieczce z Krakowa
    const KRAKOW_BOUNDS = [
      [19.65, 49.88], // Południowy zachód
      [20.35, 50.22]  // Północny wschód
    ];

    // Koordynaty centrum Krakowa (Rynek Główny)
    this.map = new maplibregl.Map({
      container: 'map',
      style: MAP_STYLES[this.currentStyle].url,
      center: [19.944979, 50.061650],
      zoom: 13,
      minZoom: 10.4, // Blokada zbytniego oddalenia
      maxZoom: 19,
      maxBounds: KRAKOW_BOUNDS,
      pitch: 30, // Lekkie nachylenie 3D
      bearing: 0,
      attributionControl: true
    });

    // Kontrolki nawigacji (zoom, rotacja 3D)
    this.map.addControl(new maplibregl.NavigationControl({
      visualizePitch: true
    }), 'top-right');

    this.initUIEvents();
    this.location = new StreetLocation(this);
    const controls = document.getElementById('map-layer-controls');
    const desktopParent = controls.parentElement;
    const desktopNext = controls.nextSibling;
    // Long localized labels and the group filter need their own map row.
    // Keep this breakpoint aligned with #map-layer-controls in style.css.
    const mobileLayout = window.matchMedia('(max-width: 1799px)');
    const placeControls = () => {
      if (mobileLayout.matches) document.querySelector('main').appendChild(controls);
      else desktopParent.insertBefore(controls, desktopNext);
    };
    mobileLayout.addEventListener('change', placeControls);
    placeControls();
    this.controlsObserver = new ResizeObserver(() => {
      document.documentElement.style.setProperty('--map-controls-height', `${controls.offsetHeight}px`);
    });
    this.controlsObserver.observe(controls);

    // Funkcja pomocnicza: bezpieczne dodanie warstw po gotowości danych i stylu
    const trySetupLayers = () => {
      if (!this.streetsData || !this.map || !this.styleReady) return;
      this.setupMapLayers();
      if (this.selectedStreetId) {
        this.updateSelectionLayers();
      }
      this.updateDistrictsLayers();
      this.updateExpansionHighlight();
    };

    // Odbuduj nakładki raz po załadowaniu stylu, niezależnie od ładowania źródeł.
    this.map.on('style.load', () => {
      this.styleReady = true;
      trySetupLayers();
    });

    // Globalna obsługa kliknięcia w ulicę, jej nazwę lub etykietę miejsca na mapie
    this.map.on('click', (e) => {
      // 1. Sprawdź etykiety osiedli/miejsc lub zaznaczony marker
      if (this.showLandmarks) {
        const queryLayers = [];
        if (this.map.getLayer('landmarks-labels')) queryLayers.push('landmarks-labels');
        if (this.map.getLayer('landmarks-selected-marker')) queryLayers.push('landmarks-selected-marker');

        if (queryLayers.length > 0) {
          const lFeatures = this.map.queryRenderedFeatures(e.point, { layers: queryLayers });
          if (lFeatures && lFeatures.length > 0) {
            const fid = lFeatures[0].properties.id;
            const landmark = this.landmarksData?.features.find(f => f.properties.id === fid);
            if (landmark) {
              this.selectStreet(landmark);
              return;
            }
          }
        }
      }

      // 2. Sprawdź etykiety ulic oraz poszerzoną strefę kliku (hitbox)
      const streetLayers = [];
      if (this.map.getLayer('streets-labels')) streetLayers.push('streets-labels');
      if (this.map.getLayer('streets-base')) streetLayers.push('streets-base');

      if (streetLayers.length > 0) {
        const features = this.map.queryRenderedFeatures(e.point, { layers: streetLayers });
        if (features && features.length > 0) {
          const featureId = features[0].properties.id;
          const street = this.streetsData?.features.find(f => f.properties.id === featureId);
          if (street) {
            this.selectStreet(street);
          }
        }
      }
    });

    // Zmiana kursora i dynamiczny wskaźnik najechania myszką z filtrem intencji (Hover Intent)
    this.map.on('mousemove', (e) => {
      const activeLayers = [];
      if (this.map.getLayer('streets-labels')) activeLayers.push('streets-labels');
      if (this.map.getLayer('streets-base')) activeLayers.push('streets-base');
      if (this.showLandmarks && this.map.getLayer('landmarks-labels')) activeLayers.push('landmarks-labels');
      if (this.showLandmarks && this.map.getLayer('landmarks-selected-marker')) activeLayers.push('landmarks-selected-marker');

      if (activeLayers.length === 0) {
        this.map.getCanvas().style.cursor = '';
        this.clearHover();
        return;
      }
      const features = this.map.queryRenderedFeatures(e.point, { layers: activeLayers });
      if (features.length > 0) {
        this.map.getCanvas().style.cursor = 'pointer';
        const fid = features[0].properties.id;

        // Jeśli ulica jest już trwale wybrana (neonowe podświetlenie aktywne), nie podświetlamy jej w trybie hover
        if (this.selectedStreetId === fid) {
          this.clearHover();
          return;
        }

        // Jeśli kursor nadal znajduje się nad tą samą ulicą, która już jest podświetlona lub oczekuje, nie resetujemy
        if (this.hoveredStreetId === fid || this.pendingHoverId === fid) {
          return;
        }

        // Gdy zjeżdżamy z dotychczasowej ulicy na nową, natychmiast gasimy poprzednią
        if (this.hoveredStreetId && this.hoveredStreetId !== fid) {
          this.hoveredStreetId = null;
          if (this.map.getLayer('streets-hover')) {
            this.map.setFilter('streets-hover', ['==', ['get', 'id'], '']);
          }
        }

        // Uruchamiamy krótki, naturalny bufor intencji (140 ms) - zapobiega stroboskopowemu miganiu przy szybkim przesuwaniu kursora
        this.pendingHoverId = fid;
        if (this.hoverTimeout) {
          clearTimeout(this.hoverTimeout);
        }

        this.hoverTimeout = setTimeout(() => {
          if (this.pendingHoverId === fid) {
            this.hoveredStreetId = fid;
            if (this.map && this.map.getLayer('streets-hover')) {
              this.map.setFilter('streets-hover', ['==', ['get', 'id'], fid]);
            }
          }
        }, 140);
      } else {
        this.map.getCanvas().style.cursor = '';
        this.clearHover();
      }
    });

    this.map.on('mouseout', () => {
      this.clearHover();
    });

    // Pobranie danych GeoJSON (ulice, granice, dzielnice, rozwój terytorialny, osiedla i miejsca)
    try {
      const [streetsResp, borderResp, districtsResp, expansionsResp, landmarksResp] = await Promise.all([
        fetch('data/krakow_streets.geojson').catch(() => fetch('data/streets_sample.json')),
        fetch('data/krakow_border.geojson').catch(() => null),
        fetch('data/krakow_districts.geojson').catch(() => null),
        fetch('data/krakow_expansions.json').catch(() => null),
        fetch('data/krakow_landmarks.geojson').catch(() => null)
      ]);

      if (streetsResp && streetsResp.ok) {
        this.streetsData = await streetsResp.json();
      } else {
        const fallback = await fetch('data/streets_sample.json');
        this.streetsData = await fallback.json();
      }

      if (borderResp && borderResp.ok) {
        this.borderData = await borderResp.json();
      }
      if (districtsResp && districtsResp.ok) {
        this.districtsData = await districtsResp.json();
      }
      if (expansionsResp && expansionsResp.ok) {
        this.expansionsData = await expansionsResp.json();
      }
      if (landmarksResp && landmarksResp.ok) {
        this.landmarksData = await landmarksResp.json();
      }

      this.initSearch();
      this.initExpansionMilestones();
      this.updateTotalStreetsCount();
      trySetupLayers();
      this.restoreSelectionFromURL();
    } catch (err) {
      try {
        const resp = await fetch('data/streets_sample.json');
        this.streetsData = await resp.json();
        this.initSearch();
        this.updateTotalStreetsCount();
        trySetupLayers();
        this.restoreSelectionFromURL();
      } catch (innerErr) {
        console.error('Błąd ładowania danych ulic:', innerErr);
      }
    }
  }

  /** Warstwy potrzebują tylko id, etykiety i grupy; opisy zostają poza kafelkami mapy. */
  static mapFeatures(collection) {
    return {
      type: 'FeatureCollection',
      features: collection.features.map(({ geometry, properties: p }) => ({
        type: 'Feature',
        geometry,
        properties: { id: p.id, label: typeof p.name === 'string' ? p.name : p.name?.pl || '', landmark_group: p.landmark_group || '' }
      }))
    };
  }

  setupMapLayers() {
    if (!this.streetsData) return;

    try {
      const isDark = this.currentStyle === 'dark';

      // 0. Warstwa granic administracyjnych Krakowa (czerwona obwódka i subtelny obrys)
      if (this.borderData) {
        if (!this.map.getSource('krakow-border')) {
          this.map.addSource('krakow-border', {
            type: 'geojson',
            data: this.borderData
          });
        }

        if (!this.map.getLayer('krakow-border-fill')) {
          this.map.addLayer({
            id: 'krakow-border-fill',
            type: 'fill',
            source: 'krakow-border',
            layout: {
              visibility: this.showBorder ? 'visible' : 'none'
            },
            paint: {
              'fill-color': isDark ? '#38bdf8' : '#2563eb',
              'fill-opacity': isDark ? 0.03 : 0.015
            }
          });
        }

        if (!this.map.getLayer('krakow-border-glow')) {
          this.map.addLayer({
            id: 'krakow-border-glow',
            type: 'line',
            source: 'krakow-border',
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
              visibility: this.showBorder ? 'visible' : 'none'
            },
            paint: {
              'line-color': isDark ? '#fb7185' : '#ef4444',
              'line-width': 6,
              'line-blur': 4,
              'line-opacity': 0.35
            }
          });
        }

        if (!this.map.getLayer('krakow-border-line')) {
          this.map.addLayer({
            id: 'krakow-border-line',
            type: 'line',
            source: 'krakow-border',
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
              visibility: this.showBorder ? 'visible' : 'none'
            },
            paint: {
              'line-color': isDark ? '#f43f5e' : '#dc2626',
              'line-width': 2.5,
              'line-dasharray': [4, 3],
              'line-opacity': 0.95
            }
          });
        }
      }

      // 0.5. Warstwa 18 dzielnic Krakowa oraz rozwoju terytorialnego
      if (this.districtsData) {
        if (!this.map.getSource('krakow-districts')) {
          this.map.addSource('krakow-districts', {
            type: 'geojson',
            data: this.districtsData
          });
        }

        if (!this.map.getLayer('districts-fill')) {
          this.map.addLayer({
            id: 'districts-fill',
            type: 'fill',
            source: 'krakow-districts',
            layout: {
              visibility: (this.showDistricts || this.showExpansionTimeline) ? 'visible' : 'none'
            },
            paint: {
              'fill-color': isDark ? '#f43f5e' : '#dc2626',
              'fill-opacity': isDark ? 0.05 : 0.03
            }
          });
        }

        if (!this.map.getLayer('districts-line')) {
          this.map.addLayer({
            id: 'districts-line',
            type: 'line',
            source: 'krakow-districts',
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
              visibility: (this.showDistricts || this.showExpansionTimeline) ? 'visible' : 'none'
            },
            paint: {
              'line-color': isDark ? '#f43f5e' : '#dc2626',
              'line-width': 2,
              'line-dasharray': [3, 2],
              'line-opacity': 0.85
            }
          });
        }

        // Warstwa podświetlenia terytorium dla wybranego etapu rozwoju
        if (!this.map.getLayer('districts-expansion-fill')) {
          this.map.addLayer({
            id: 'districts-expansion-fill',
            type: 'fill',
            source: 'krakow-districts',
            layout: {
              visibility: this.showExpansionTimeline ? 'visible' : 'none'
            },
            paint: {
              'fill-color': isDark ? '#fbbf24' : '#f59e0b',
              'fill-opacity': isDark ? 0.22 : 0.16
            }
          });
        }

        if (!this.map.getLayer('districts-expansion-line')) {
          this.map.addLayer({
            id: 'districts-expansion-line',
            type: 'line',
            source: 'krakow-districts',
            layout: {
              'line-join': 'round',
              'line-cap': 'round',
              visibility: this.showExpansionTimeline ? 'visible' : 'none'
            },
            paint: {
              'line-color': isDark ? '#f59e0b' : '#d97706',
              'line-width': 2.2,
              'line-opacity': 0.85
            }
          });
        }
      }

      // 0b. Ukrycie małych, zlewających się nazw ulic z podkładu CARTO (zastępujemy je naszą wyrazistą typografią)
      const cartoRoadLabels = ['roadname_minor', 'roadname_sec', 'roadname_pri', 'roadname_major'];
      cartoRoadLabels.forEach(lid => {
        if (this.map.getLayer(lid)) {
          this.map.setLayoutProperty(lid, 'visibility', 'none');
        }
      });

      // 1. Dodanie źródła danych GeoJSON dla ulic
      if (!this.map.getSource('krakow-streets')) {
        this.map.addSource('krakow-streets', {
          type: 'geojson',
          data: KrakowStreetsApp.mapFeatures(this.streetsData)
        });
      }

      const baseColor = isDark ? '#60a5fa' : '#2563eb';

      // 2. Warstwa bazowa ulic: szeroka, niewidzialna strefa kliku (hitbox) lub widoczna siatka na żądanie
      if (!this.map.getLayer('streets-base')) {
        this.map.addLayer({
          id: 'streets-base',
          type: 'line',
          source: 'krakow-streets',
          layout: {
            'line-join': 'round',
            'line-cap': 'round'
          },
          paint: {
            'line-color': baseColor,
            'line-width': [
              'interpolate', ['linear'], ['zoom'],
              11, 10,
              14, 18,
              17, 26
            ],
            'line-opacity': this.showStreetNetwork 
              ? ((isDark ? 0.75 : 0.55) * ((this.showDistricts || this.showExpansionTimeline) ? 0.8 : 1))
              : 0.001
          }
        });
      }

      // 2b. Warstwa subtelnego podświetlenia najechania myszką (Hover)
      if (!this.map.getLayer('streets-hover')) {
        this.map.addLayer({
          id: 'streets-hover',
          type: 'line',
          source: 'krakow-streets',
          filter: ['==', ['get', 'id'], this.hoveredStreetId || ''],
          layout: {
            'line-join': 'round',
            'line-cap': 'round'
          },
          paint: {
            'line-color': isDark ? '#38bdf8' : '#2563eb',
            'line-width': [
              'interpolate', ['linear'], ['zoom'],
              11, 3.5,
              14, 5.5,
              17, 8.5
            ],
            'line-opacity': 0.45
          }
        });
      }

      // 2c. Własna warstwa wyrazistych nazw ulic (Styl Apple Maps / Google Maps)
      if (!this.map.getLayer('streets-labels')) {
        this.map.addLayer({
          id: 'streets-labels',
          type: 'symbol',
          source: 'krakow-streets',
          minzoom: 13.0,
          layout: {
            'symbol-placement': 'line',
            'symbol-spacing': 280,
            'text-field': ['get', 'label'],
            'text-font': ['Montserrat Regular', 'Open Sans Regular'],
            'text-size': [
              'interpolate', ['linear'], ['zoom'],
              13, 10.5,
              14.5, 12,
              16, 13.5,
              17.5, 15
            ],
            'text-letter-spacing': 0.04,
            'text-max-angle': 38,
            'text-optional': true,
            'text-keep-upright': true
          },
          paint: {
            'text-color': isDark ? '#f1f5f9' : '#0f172a',
            'text-halo-color': isDark ? 'rgba(15, 23, 42, 0.95)' : 'rgba(255, 255, 255, 0.95)',
            'text-halo-width': 2.5,
            'text-halo-blur': 0.5
          }
        });
      }

      // 3. Warstwa poświaty (Glow / Halo) dla wybranej ulicy
      if (!this.map.getLayer('streets-selected-glow')) {
        this.map.addLayer({
          id: 'streets-selected-glow',
          type: 'line',
          source: 'krakow-streets',
          filter: ['==', ['get', 'id'], this.selectedStreetId || ''],
          layout: {
            'line-join': 'round',
            'line-cap': 'round'
          },
          paint: {
            'line-color': isDark ? '#38bdf8' : '#2563eb',
            'line-width': [
              'interpolate', ['linear'], ['zoom'],
              11, 10,
              14, 16,
              17, 26
            ],
            'line-blur': [
              'interpolate', ['linear'], ['zoom'],
              11, 5,
              14, 8,
              17, 14
            ],
            'line-opacity': 0.85
          }
        });
      }

      // 4. Warstwa ostrej, nasyconej linii wybranej ulicy
      if (!this.map.getLayer('streets-selected-line')) {
        this.map.addLayer({
          id: 'streets-selected-line',
          type: 'line',
          source: 'krakow-streets',
          filter: ['==', ['get', 'id'], this.selectedStreetId || ''],
          layout: {
            'line-join': 'round',
            'line-cap': 'round'
          },
          paint: {
            'line-color': isDark ? '#bae6fd' : '#1d4ed8',
            'line-width': [
              'interpolate', ['linear'], ['zoom'],
              11, 4,
              14, 6,
              17, 9.5
            ],
            'line-opacity': 1.0
          }
        });
      }

      // 5. Warstwa osiedli, parków i obiektów (Landmarks)
      // 5. Warstwa osiedli, parków i obiektów (Landmarks) - Styl Apple Maps (subtelna typografia na zbliżeniu, brak kropek)
      if (this.landmarksData) {
        if (!this.map.getSource('krakow-landmarks')) {
          this.map.addSource('krakow-landmarks', {
            type: 'geojson',
            data: KrakowStreetsApp.mapFeatures(this.landmarksData)
          });
        }

        // Warstwa poświaty zaznaczenia (aktywna TYLKO dla wybranego obiektu)
        if (!this.map.getLayer('landmarks-selected-glow')) {
          this.map.addLayer({
            id: 'landmarks-selected-glow',
            type: 'circle',
            source: 'krakow-landmarks',
            filter: ['==', ['get', 'id'], this.selectedStreetId || ''],
            layout: {
              visibility: this.showLandmarks ? 'visible' : 'none'
            },
            paint: {
              'circle-radius': [
                'interpolate', ['linear'], ['zoom'],
                11, 14,
                14, 22,
                17, 30
              ],
              'circle-color': isDark ? '#38bdf8' : '#2563eb',
              'circle-opacity': 0.35,
              'circle-blur': 0.8
            }
          });
        }

        // Warstwa pinezki zaznaczenia (aktywna TYLKO dla wybranego obiektu)
        if (!this.map.getLayer('landmarks-selected-marker')) {
          this.map.addLayer({
            id: 'landmarks-selected-marker',
            type: 'circle',
            source: 'krakow-landmarks',
            filter: ['==', ['get', 'id'], this.selectedStreetId || ''],
            layout: {
              visibility: this.showLandmarks ? 'visible' : 'none'
            },
            paint: {
              'circle-radius': 7.5,
              'circle-color': '#f59e0b',
              'circle-stroke-width': 2.5,
              'circle-stroke-color': '#ffffff'
            }
          });
        }

        // Subtelne etykiety tekstowe w stylu Apple Maps (widoczne TYLKO na zbliżeniu od zoomu 13.8)
        if (!this.map.getLayer('landmarks-labels')) {
          this.map.addLayer({
            id: 'landmarks-labels',
            type: 'symbol',
            source: 'krakow-landmarks',
            minzoom: 13.8,
            layout: {
              visibility: this.showLandmarks ? 'visible' : 'none',
              'text-field': ['get', 'label'],
              'text-size': [
                'interpolate', ['linear'], ['zoom'],
                13.8, 10,
                15, 11.5,
                17, 13
              ],
              'text-letter-spacing': 0.05,
              'text-max-width': 8,
              'text-offset': [0, 0],
              'text-anchor': 'center',
              'text-optional': true
            },
            paint: {
              'text-color': isDark ? '#94a3b8' : '#475569',
              'text-halo-color': isDark ? 'rgba(15, 23, 42, 0.95)' : 'rgba(255, 255, 255, 0.95)',
              'text-halo-width': 2.2,
              'text-halo-blur': 0.5
            }
          });
        }
      }
    } catch (err) {
      console.warn('Oczekiwanie na pełne załadowanie arkusza stylu...', err);
    }
  }

  updateSelectionLayers() {
    const id = this.selectedStreetId || '';
    const streetId = this.selectedCollection === 'landmarks' ? '' : id;
    if (this.map.getLayer('streets-selected-glow')) {
      this.map.setFilter('streets-selected-glow', ['==', ['get', 'id'], streetId]);
    }
    if (this.map.getLayer('streets-selected-line')) {
      this.map.setFilter('streets-selected-line', ['==', ['get', 'id'], streetId]);
    }
    this.updateLandmarkGroupFilter();
  }

  updateLandmarkGroupFilter() {
    const group = this.landmarkGroupFilter;
    const filter = group === 'all' ? null : ['==', ['get', 'landmark_group'], group];
    const landmarkId = this.selectedCollection === 'streets' ? '' : this.selectedStreetId || '';
    if (this.map.getLayer('landmarks-labels')) this.map.setFilter('landmarks-labels', filter);
    for (const layer of ['landmarks-selected-glow', 'landmarks-selected-marker']) {
      if (this.map.getLayer(layer)) this.map.setFilter(layer, ['all', ...(filter ? [filter] : []), ['==', ['get', 'id'], landmarkId]]);
    }
  }

  initSearch() {
    const allFeatures = [
      ...(this.streetsData?.features || []),
      ...(this.landmarksData?.features || [])
    ];
    this.search = new StreetSearch(allFeatures, (street) => {
      this.selectStreet(street);
    });
  }

  selectStreetById(id, collection = null) {
    const streets = this.streetsData?.features || [];
    const landmarks = this.landmarksData?.features || [];
    const features = collection === 'landmarks' ? landmarks : collection === 'streets' ? streets : [...streets, ...landmarks];
    const street = features.find(f => f.properties.id === id);
    if (street) this.selectStreet(street);
  }

  restoreSelectionFromURL() {
    const params = new URLSearchParams(window.location.search);
    const entity = params.get('entity');
    const match = entity && [...(this.streetsData?.features || []), ...(this.landmarksData?.features || [])]
      .find(f => f.properties.entity_key === entity);
    if (match) this.selectStreet(match);
    else if (params.has('street')) this.selectStreetById(params.get('street'), params.get('collection'));
  }

  clearHover() {
    this.pendingHoverId = null;
    if (this.hoverTimeout) {
      clearTimeout(this.hoverTimeout);
      this.hoverTimeout = null;
    }
    if (this.hoveredStreetId) {
      this.hoveredStreetId = null;
      if (this.map && this.map.getLayer('streets-hover')) {
        this.map.setFilter('streets-hover', ['==', ['get', 'id'], '']);
      }
    }
  }

  selectStreet(street) {
    this.selectedCollection = (this.landmarksData?.features || []).includes(street) ? 'landmarks' : 'streets';
    this.selectedStreetId = street.properties.id;
    this.clearHover();
    this.updateSelectionLayers();

    // Obliczenie granic geometrii (Bounding Box)
    const bounds = new maplibregl.LngLatBounds();
    const geom = street.geometry || {};
    this.selectedStreetProps = street.properties;
    this.renderStreetDrawer(street.properties);
    document.getElementById('drawer-content').scrollTop = 0;
    if (!geom.type || !geom.coordinates) return;

    if (geom.type === 'Point') {
      const [lon, lat] = geom.coordinates;
      bounds.extend([lon - 0.0035, lat - 0.0025]);
      bounds.extend([lon + 0.0035, lat + 0.0025]);
    } else if (geom.type === 'LineString') {
      geom.coordinates.forEach(coord => bounds.extend(coord));
    } else if (geom.type === 'MultiLineString') {
      geom.coordinates.forEach(line => {
        line.forEach(coord => bounds.extend(coord));
      });
    } else if (geom.type === 'Polygon') {
      geom.coordinates.forEach(ring => ring.forEach(coord => bounds.extend(coord)));
    } else if (geom.type === 'MultiPolygon') {
      geom.coordinates.forEach(poly => poly.forEach(ring => ring.forEach(coord => bounds.extend(coord))));
    }

    // Płynny przelot kamery do ulicy z nachyleniem 3D i odsunięciem dla panelu bocznego
    const isMobile = window.innerWidth < 768;
    const mapHeight = this.map.getContainer().clientHeight;
    const drawerHeight = document.getElementById('street-drawer').offsetHeight;
    this.map.fitBounds(bounds, {
      padding: isMobile 
        ? { top: 48, bottom: Math.min(drawerHeight + 20, Math.max(0, mapHeight - 110)), left: 24, right: 24 }
        : { top: 100, bottom: 80, left: 80, right: 460 },
      pitch: isMobile ? 0 : 42,
      bearing: 12,
      maxZoom: 16.5,
      duration: 1600,
      essential: true
    });
  }

  districtName(id) {
    const district = this.districtsData?.features.find(f => String(f.properties.id) === id)?.properties;
    return district ? `${district.roman} ${district.name}` : '';
  }

  renderStreetDrawer(props) {
    // Ten sam identyfikator może mieć linia ulicy i punkt miejsca (np. most).
    const alternatives = [['streets', this.streetsData], ['landmarks', this.landmarksData]]
      .flatMap(([collection, data]) => (data?.features || [])
        .filter(f => f.properties.id === props.id && f.properties !== props)
        .map(f => ({ collection, props: f.properties, select: () => this.selectStreet(f) })));
    window.CracoscopeDrawer.render(props, { districtName: id => this.districtName(id), alternatives });
    const drawer = document.getElementById('street-drawer');
    drawer.inert = false;
    drawer.classList.remove('translate-y-full', 'md:translate-x-full');
  }

  initUIEvents() {
    document.querySelectorAll('[data-select-street]').forEach(button => {
      button.addEventListener('click', () => this.selectStreetById(button.dataset.selectStreet));
    });
    // Inicjalizacja stanu i18n
    if (window.krakowI18n) {
      window.krakowI18n.updateDOM();
    }

    // Nasłuchiwanie na zmianę języka
    window.addEventListener('languagechange', () => {
      this.updateTotalStreetsCount();
      this.initExpansionMilestones();
      if (this.selectedStreetProps) {
        this.renderStreetDrawer(this.selectedStreetProps);
      }
    });

    // Przełącznik stylu mapy (Positron / Dark Matter / Voyager)
    const styleSelect = document.getElementById('map-style-select');
    if (styleSelect) {
      styleSelect.addEventListener('change', (e) => {
        this.currentStyle = e.target.value;
        const styleUrl = MAP_STYLES[this.currentStyle].url;

        // Ustawienie nowego stylu – 'style.load' automatycznie odbuduje warstwy i przywróci selekcję
        this.styleReady = false;
        this.map.setStyle(styleUrl, { diff: false });
      });
    }

    // Zamknięcie szuflady
    const closeBtn = document.getElementById('close-drawer-btn');
    const drawer = document.getElementById('street-drawer');
    if (closeBtn && drawer) {
      closeBtn.addEventListener('click', () => {
        drawer.classList.add('translate-y-full', 'md:translate-x-full');
        drawer.inert = true;
        this.selectedStreetId = null;
        this.selectedStreetProps = null;
        this.updateSelectionLayers();
      });
    }

    // Przełącznik widoczności granic Krakowa
    const toggleBorderBtn = document.getElementById('toggle-border-btn');
    if (toggleBorderBtn) {
      toggleBorderBtn.addEventListener('click', () => {
        this.toggleBorder();
      });
    }

    // Przełącznik dzielnic Krakowa
    const toggleDistrictsBtn = document.getElementById('toggle-districts-btn');
    if (toggleDistrictsBtn) {
      toggleDistrictsBtn.addEventListener('click', () => {
        this.toggleDistricts();
      });
    }

    // Przełącznik pełnej siatki linii ulic
    const toggleStreetsBtn = document.getElementById('toggle-streets-btn');
    if (toggleStreetsBtn) {
      toggleStreetsBtn.addEventListener('click', () => {
        this.toggleStreetNetwork();
      });
    }

    // Przełącznik osiedli i miejsc (Landmarks)
    const toggleLandmarksBtn = document.getElementById('toggle-landmarks-btn');
    if (toggleLandmarksBtn) {
      toggleLandmarksBtn.addEventListener('click', () => {
        this.toggleLandmarks();
      });
    }
    const landmarkGroupFilter = document.getElementById('landmark-group-filter');
    if (landmarkGroupFilter) landmarkGroupFilter.addEventListener('change', () => {
      const group = landmarkGroupFilter.value;
      this.landmarkGroupFilter = ['parks', 'estates', 'bridges'].includes(group) ? group : 'all';
      this.updateLandmarkGroupFilter();
    });

    // Przełącznik osi rozwoju terytorialnego
    const toggleExpansionBtn = document.getElementById('toggle-expansion-btn');
    if (toggleExpansionBtn) {
      toggleExpansionBtn.addEventListener('click', () => {
        if (this.showExpansionTimeline && this.isExpansionCollapsed) {
          this.toggleCollapseExpansion(false);
        } else {
          this.toggleExpansionTimeline();
        }
      });
    }

    // Zamknięcie osi rozwoju terytorialnego (wyłączenie warstwy)
    const closeExpansionBtn = document.getElementById('close-expansion-btn');
    if (closeExpansionBtn) {
      closeExpansionBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        this.toggleExpansionTimeline(false);
      });
    }

    // Zwiń / Rozwiń panel rozwoju (ukrycie panelu bez utraty podświetlenia mapy)
    const collapseExpansionBtn = document.getElementById('collapse-expansion-btn');
    if (collapseExpansionBtn) {
      collapseExpansionBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        this.toggleCollapseExpansion();
      });
    }

    const expansionTitleArea = document.getElementById('expansion-title-area');
    if (expansionTitleArea) {
      expansionTitleArea.addEventListener('click', () => {
        this.toggleCollapseExpansion();
      });
    }

    const expPrevBtn = document.getElementById('expansion-prev-btn');
    if (expPrevBtn) {
      expPrevBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (this.currentExpansionIndex > 0) {
          this.setExpansionStage(this.currentExpansionIndex - 1);
        }
      });
    }

    const expNextBtn = document.getElementById('expansion-next-btn');
    if (expNextBtn) {
      expNextBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (this.expansionsData && this.currentExpansionIndex < this.expansionsData.length - 1) {
          this.setExpansionStage(this.currentExpansionIndex + 1);
        }
      });
    }

    // Przycisk dopasowania widoku do całego Krakowa
    const fitBoundsBtn = document.getElementById('fit-bounds-btn');
    if (fitBoundsBtn) {
      fitBoundsBtn.addEventListener('click', () => {
        this.fitKrakowBounds();
      });
    }
  }

  toggleLandmarks(forceState) {
    this.showLandmarks = typeof forceState === 'boolean' ? forceState : !this.showLandmarks;
    const visibility = this.showLandmarks ? 'visible' : 'none';

    ['landmarks-labels', 'landmarks-selected-marker', 'landmarks-selected-glow'].forEach(layerId => {
      if (this.map && this.map.getLayer(layerId)) {
        this.map.setLayoutProperty(layerId, 'visibility', visibility);
      }
    });

    const btn = document.getElementById('toggle-landmarks-btn');
    const dot = document.getElementById('landmarks-indicator-dot');
    if (btn) {
      btn.setAttribute('aria-pressed', String(this.showLandmarks));
      if (this.showLandmarks) {
        btn.classList.add('text-amber-700', 'font-bold');
        btn.classList.remove('text-slate-700');
        if (dot) {
          dot.classList.remove('bg-slate-400');
          dot.classList.add('bg-amber-500');
        }
      } else {
        btn.classList.remove('text-amber-700', 'font-bold');
        btn.classList.add('text-slate-700');
        if (dot) {
          dot.classList.remove('bg-amber-500');
          dot.classList.add('bg-slate-400');
        }
      }
    }
  }

  toggleDistricts() {
    this.showDistricts = !this.showDistricts;
    this.updateDistrictsLayers();

    const btn = document.getElementById('toggle-districts-btn');
    if (btn) {
      if (this.showDistricts) {
        btn.classList.add('text-red-600', 'font-bold');
        btn.classList.remove('text-slate-700');
      } else {
        btn.classList.remove('text-red-600', 'font-bold');
        btn.classList.add('text-slate-700');
      }
    }
  }

  toggleStreetNetwork(forceState) {
    this.showStreetNetwork = typeof forceState === 'boolean' ? forceState : !this.showStreetNetwork;
    const isDark = this.currentStyle === 'dark';
    const shouldDim = (this.showDistricts || this.showExpansionTimeline);
    const opacity = this.showStreetNetwork 
      ? ((isDark ? 0.75 : 0.55) * (shouldDim ? 0.8 : 1)) 
      : 0.001;

    if (this.map && this.map.getLayer('streets-base')) {
      this.map.setPaintProperty('streets-base', 'line-opacity', opacity);
    }

    const btn = document.getElementById('toggle-streets-btn');
    const dot = document.getElementById('streets-indicator-dot');
    if (btn) {
      btn.setAttribute('aria-pressed', String(this.showStreetNetwork));
      if (this.showStreetNetwork) {
        btn.classList.add('text-blue-700', 'font-bold');
        btn.classList.remove('text-slate-700');
        if (dot) {
          dot.classList.remove('bg-slate-400');
          dot.classList.add('bg-blue-600');
        }
      } else {
        btn.classList.remove('text-blue-700', 'font-bold');
        btn.classList.add('text-slate-700');
        if (dot) {
          dot.classList.remove('bg-blue-600');
          dot.classList.add('bg-slate-400');
        }
      }
    }
  }

  updateDistrictsLayers() {
    if (!this.map) return;
    const shouldShow = this.showDistricts || this.showExpansionTimeline;
    if (this.map.getLayer('streets-base')) {
      const isDark = this.currentStyle === 'dark';
      const opacity = this.showStreetNetwork 
        ? ((isDark ? 0.75 : 0.55) * (shouldShow ? 0.8 : 1))
        : 0.001;
      this.map.setPaintProperty('streets-base', 'line-opacity', opacity);
    }
    document.getElementById('toggle-districts-btn')?.setAttribute('aria-pressed', String(this.showDistricts));
    document.getElementById('toggle-expansion-btn')?.setAttribute('aria-pressed', String(this.showExpansionTimeline));
    const visibility = shouldShow ? 'visible' : 'none';

    ['districts-fill', 'districts-line'].forEach(id => {
      if (this.map.getLayer(id)) {
        this.map.setLayoutProperty(id, 'visibility', visibility);
      }
    });
  }

  toggleExpansionTimeline(forceState) {
    if (typeof forceState === 'boolean') {
      this.showExpansionTimeline = forceState;
    } else {
      this.showExpansionTimeline = !this.showExpansionTimeline;
    }

    const panel = document.getElementById('territory-expansion-panel');
    const btn = document.getElementById('toggle-expansion-btn');

    if (panel) {
      if (this.showExpansionTimeline) {
        panel.classList.remove('hidden');
        if (this.isExpansionCollapsed) {
          this.toggleCollapseExpansion(false);
        }
        if (btn) {
          btn.classList.add('text-amber-600', 'font-bold');
          btn.classList.remove('text-slate-700');
        }
      } else {
        panel.classList.add('hidden');
        if (btn) {
          btn.classList.remove('text-amber-600', 'font-bold');
          btn.classList.add('text-slate-700');
        }
      }
    }

    this.updateDistrictsLayers();
    this.updateExpansionHighlight();
  }

  toggleCollapseExpansion(forceState) {
    if (typeof forceState === 'boolean') {
      this.isExpansionCollapsed = forceState;
    } else {
      this.isExpansionCollapsed = !this.isExpansionCollapsed;
    }

    const panel = document.getElementById('territory-expansion-panel');
    const panelBody = document.getElementById('expansion-panel-body');
    const compactNav = document.getElementById('expansion-compact-nav');
    const icon = document.getElementById('collapse-expansion-icon');
    const label = document.getElementById('collapse-expansion-label');
    const btn = document.getElementById('collapse-expansion-btn');

    if (panel && panelBody) {
      if (this.isExpansionCollapsed) {
        panel.classList.add('collapsed-panel');
        panelBody.classList.add('hidden');
        if (compactNav) {
          compactNav.classList.remove('hidden');
          compactNav.classList.add('flex');
        }
        if (icon) icon.classList.add('rotate-180');
        if (label) {
          label.setAttribute('data-i18n', 'expand_growth');
          label.textContent = window.krakowI18n ? window.krakowI18n.t('expand_growth') : 'Rozwiń';
        }
        if (btn && window.krakowI18n) {
          btn.title = window.krakowI18n.t('expand_growth');
        }
      } else {
        panel.classList.remove('collapsed-panel');
        panelBody.classList.remove('hidden');
        if (compactNav) {
          compactNav.classList.add('hidden');
          compactNav.classList.remove('flex');
        }
        if (icon) icon.classList.remove('rotate-180');
        if (label) {
          label.setAttribute('data-i18n', 'collapse_growth');
          label.textContent = window.krakowI18n ? window.krakowI18n.t('collapse_growth') : 'Zwiń';
        }
        if (btn && window.krakowI18n) {
          btn.title = window.krakowI18n.t('collapse_growth_title');
        }
      }
    }
  }

  initExpansionMilestones() {
    const container = document.getElementById('expansion-milestones-container');
    if (!container || !this.expansionsData) return;

    const R = window.CracoscopeRender;
    container.replaceChildren();
    this.expansionsData.forEach((stage, idx) => {
      const button = R.node('button', 'expansion-milestone-btn p-1.5 rounded-lg border text-center transition-all cursor-pointer');
      button.type = 'button';
      button.dataset.stageIdx = String(idx);
      button.append(R.node('div', 'text-[11px] font-bold leading-none', R.localize(stage.year)),
        R.node('div', 'text-[9px] opacity-80 mt-0.5 leading-none', stage.area));
      button.addEventListener('click', () => this.setExpansionStage(idx));
      container.append(button);
    });

    this.setExpansionStage(this.currentExpansionIndex);
  }

  setExpansionStage(index) {
    if (!this.expansionsData || !this.expansionsData[index]) return;
    this.currentExpansionIndex = index;
    const stage = this.expansionsData[index];

    const badge = document.getElementById('expansion-stage-badge');
    if (badge) {
      badge.textContent = `${window.krakowI18n.localize(stage.year)} • ${stage.area}`;
    }

    const desc = document.getElementById('expansion-stage-desc');
    if (desc) {
      const R = window.CracoscopeRender;
      desc.replaceChildren(R.node('span', 'font-bold text-slate-800', R.localize(stage.title) + ':'),
        document.createTextNode(' ' + R.localize(stage.desc)),
        R.node('p', 'text-xs text-amber-800 mt-1', R.t('unreviewed_material')));
    }

    document.querySelectorAll('.expansion-milestone-btn').forEach(btn => {
      const idx = parseInt(btn.getAttribute('data-stage-idx'), 10);
      if (idx === index) {
        btn.className = 'expansion-milestone-btn p-1.5 rounded-lg border text-center transition-all cursor-pointer bg-amber-600 text-white border-amber-700 shadow-xs font-bold';
      } else {
        btn.className = 'expansion-milestone-btn p-1.5 rounded-lg border text-center transition-all cursor-pointer bg-white/90 hover:bg-white text-slate-700 border-slate-200';
      }
    });

    const prevBtn = document.getElementById('expansion-prev-btn');
    const nextBtn = document.getElementById('expansion-next-btn');
    if (prevBtn) prevBtn.disabled = index <= 0;
    if (nextBtn && this.expansionsData) nextBtn.disabled = index >= this.expansionsData.length - 1;

    this.updateExpansionHighlight();
  }

  updateExpansionHighlight() {
    if (!this.map || !this.expansionsData) return;
    const visibility = this.showExpansionTimeline ? 'visible' : 'none';

    ['districts-expansion-fill', 'districts-expansion-line'].forEach(id => {
      if (this.map.getLayer(id)) {
        this.map.setLayoutProperty(id, 'visibility', visibility);
      }
    });

    if (this.showExpansionTimeline && this.expansionsData[this.currentExpansionIndex]) {
      const stage = this.expansionsData[this.currentExpansionIndex];
      const filter = ['in', ['get', 'id'], ['literal', stage.district_ids]];

      if (this.map.getLayer('districts-expansion-fill')) {
        this.map.setFilter('districts-expansion-fill', filter);
      }
      if (this.map.getLayer('districts-expansion-line')) {
        this.map.setFilter('districts-expansion-line', filter);
      }
    }
  }

  toggleBorder() {
    this.showBorder = !this.showBorder;
    const visibility = this.showBorder ? 'visible' : 'none';
    ['krakow-border-fill', 'krakow-border-glow', 'krakow-border-line'].forEach(layerId => {
      if (this.map.getLayer(layerId)) {
        this.map.setLayoutProperty(layerId, 'visibility', visibility);
      }
    });

    const toggleBtn = document.getElementById('toggle-border-btn');
    const indicatorDot = document.getElementById('border-indicator-dot');
    if (toggleBtn) {
      if (this.showBorder) {
        toggleBtn.classList.add('text-red-600');
        toggleBtn.classList.remove('text-slate-400');
        if (indicatorDot) {
          indicatorDot.className = 'w-2.5 h-2.5 rounded-full bg-red-600 shadow-sm animate-pulse';
        }
      } else {
        toggleBtn.classList.remove('text-red-600');
        toggleBtn.classList.add('text-slate-400');
        if (indicatorDot) {
          indicatorDot.className = 'w-2.5 h-2.5 rounded-full bg-slate-300';
        }
      }
    }
  }

  fitKrakowBounds() {
    // Oficjalny BBox Krakowa: [19.7922, 49.9676] - [20.2173, 50.1261]
    const bounds = [
      [19.7922, 49.9676],
      [20.2173, 50.1261]
    ];
    this.map.fitBounds(bounds, {
      padding: { top: 70, bottom: 60, left: 60, right: 60 },
      pitch: 0,
      bearing: 0,
      duration: 1400,
      essential: true
    });
  }

  updateTotalStreetsCount() {
    const counterEl = document.getElementById('streets-count-badge');
    if (counterEl && this.streetsData) {
      const sCount = this.streetsData.features?.length || 0;
      const lCount = this.landmarksData?.features?.length || 0;
      const i18n = window.krakowI18n;
      if (lCount > 0) {
        counterEl.title = i18n.t('database_count', sCount, lCount);
        counterEl.textContent = i18n.t('number', sCount + lCount);
      } else {
        counterEl.textContent = i18n ? i18n.t('streets_count', sCount) : `Ulice w bazie: ${sCount.toLocaleString('pl-PL')}`;
      }
    }
  }
}

// Inicjalizacja po załadowaniu DOM
document.addEventListener('DOMContentLoaded', () => {
  window.krakowApp = new KrakowStreetsApp();
});
