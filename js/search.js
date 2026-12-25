/**
 * Wyszukiwarka: nazwy, dosłowne znaczenia, patroni, dawne nazwy, a na końcu opisy pochodzenia.
 * Znormalizowany indeks powstaje raz dla każdego języka.
 */

class StreetSearch {
  constructor(streets, onSelect) {
    this.streets = streets;
    this.onSelect = onSelect;
    this.selectedIndex = -1;
    this.results = []; // [{ street, hint: { key, value } | null }]
    this.indexes = {};
    this.selected = null;

    this.inputEl = document.getElementById('search-input');
    this.resultsEl = document.getElementById('search-results');
    this.clearBtn = document.getElementById('clear-search-btn');

    this.initEvents();
    (window.requestIdleCallback || setTimeout)(() => this.index());
  }

  /** Małe litery bez znaków diakrytycznych; interpunkcja i łączniki jako pojedyncza spacja. */
  static fold(value) {
    return window.CracoscopeRender.text(value).toLowerCase()
      .replace(/ł/g, 'l').replace(/ß/g, 'ss')
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  }

  /** Jak fold(), ale bez wyrazu rodzajowego na początku („ul.”, „plac”, „os.”…). */
  static normalize(value) {
    return StreetSearch.fold(value)
      .replace(/^(?:ul|ulica|al|aleja|aleje|pl|plac|os|osiedle|park|bulwar|most|kladka|rondo|rynek|skwer) (?=.)/, '');
  }

  index() {
    const i18n = window.krakowI18n, lang = i18n.currentLang;
    return this.indexes[lang] ||= this.streets.map(street => {
      const p = street.properties, norm = StreetSearch.normalize, fold = StreetSearch.fold;
      const polish = value => typeof value === 'string' ? value : value?.pl;
      const name = norm(polish(p.name));
      const terms = values => [...new Map(values.filter(Boolean).map(raw => [norm(raw), raw]))]
        .filter(([key]) => key).map(([key, raw]) => ({ key, raw }));
      const patrons = terms((Array.isArray(p.patrons) ? p.patrons : []).map(x => x?.name));
      const events = Array.isArray(p.chronology?.events) ? p.chronology.events : [];
      const names = [...new Set([name, norm(i18n.localize(p.name))])].filter(Boolean);
      const full = [...new Set([fold(polish(p.full_name)), fold(i18n.localize(p.full_name))])].join(' | ');
      return {
        street, names, full, patrons,
        former: terms(events.filter(e => /^name_/.test(e?.event_type)).map(e => window.CracoscopeRender.text(e.subject_label)))
          .filter(term => !names.includes(term.key) && !full.split(' | ').includes(term.key)),
        literal: terms([p.literal_meaning?.[lang]]),
        words: [names.join(' '), full, ...patrons.map(x => x.key)].join(' '),
        etymology: p.knowledge === 'unresolved' ? '' : fold(i18n.localize(p.etymology))
      };
    });
  }

  /** Najlepsze dopasowanie rekordu: { score, hint } albo null. */
  static match(entry, query, rawQuery) {
    const starts = key => key.startsWith(query), wordStarts = key => (' ' + key).includes(' ' + query);
    const find = (terms, test) => terms.find(term => test(term.key));
    const hit = (score, key, term) => ({ score, hint: key ? { key, value: term?.raw } : null });
    let term;
    if (entry.names.includes(query) || entry.full.split(' | ').includes(rawQuery)) return hit(200);
    if (entry.names.some(starts)) return hit(120 - Math.min(20, Math.min(...entry.names.filter(starts).map(n => n.length)) - query.length));
    if (entry.names.some(wordStarts)) return hit(95);
    if ((term = find(entry.literal, starts))) return hit(90, 'search_hint_literal', term);
    if (entry.names.some(name => name.includes(query))) return hit(70);
    if ((term = find(entry.literal, key => key.includes(query)))) return hit(65, 'search_hint_literal', term);
    if ((term = find(entry.patrons, wordStarts))) return hit(62, 'search_hint_patron', term);
    if ((term = find(entry.former, key => key.includes(query)))) return hit(60, 'search_hint_former', term);
    if (entry.full.includes(rawQuery)) return hit(50);
    const tokens = query.split(' ');
    if (tokens.length > 1 && tokens.every(token => entry.words.includes(token))) return hit(40);
    if (query.length > 2 && entry.etymology.includes(query)) return hit(20, 'search_hint_etymology');
    return null;
  }

  initEvents() {
    this.inputEl.addEventListener('input', (e) => {
      this.selected = null;
      this.handleSearch(e.target.value);
    });

    this.inputEl.addEventListener('keydown', (e) => {
      this.handleKeydown(e);
    });

    this.inputEl.addEventListener('focus', () => {
      if (this.results.length > 0) {
        this.resultsEl.classList.remove('hidden');
      }
    });

    this.clearBtn.addEventListener('click', () => {
      this.clearSearch();
      this.inputEl.focus();
    });

    // Zamknij podpowiedzi po kliknięciu poza wyszukiwarką
    document.addEventListener('click', (e) => {
      if (!this.inputEl.contains(e.target) && !this.resultsEl.contains(e.target)) {
        this.resultsEl.classList.add('hidden');
      }
    });

    // Po zmianie języka: przelicz widoczne podpowiedzi albo przetłumacz wybraną nazwę
    window.addEventListener('languagechange', () => {
      if (this.selected) {
        this.inputEl.value = window.CracoscopeDrawer.objectName(this.selected.properties);
      } else if (this.inputEl.value) {
        const wasHidden = this.resultsEl.classList.contains('hidden');
        this.handleSearch(this.inputEl.value);
        this.resultsEl.classList.toggle('hidden', wasHidden);
      }
    });
  }

  handleSearch(value) {
    const query = StreetSearch.normalize(value), rawQuery = StreetSearch.fold(value);
    this.selectedIndex = -1;
    this.clearBtn.classList.toggle('hidden', !value);
    if (!query) {
      this.resultsEl.classList.add('hidden');
      this.results = [];
      return;
    }
    const hits = [];
    for (const entry of this.index()) {
      const found = StreetSearch.match(entry, query, rawQuery);
      if (found) hits.push({ street: entry.street, name: entry.names[0] || '', ...found });
    }
    this.results = hits.sort((a, b) => b.score - a.score || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0)).slice(0, 12);
    this.renderResults();
  }

  renderResults() {
    const R = window.CracoscopeRender;
    this.resultsEl.replaceChildren();
    if (this.results.length === 0) {
      this.resultsEl.append(R.node('div', 'px-4 py-3 text-sm text-slate-500 text-center', R.t('no_results')));
    }
    this.results.forEach(({ street, hint }) => {
      const p = street.properties;
      const item = R.node('div', 'search-item px-4 py-2.5 cursor-pointer border-b border-slate-100');
      const line = R.node('div', 'flex items-center justify-between gap-2');
      line.append(R.node('span', 'truncate font-semibold text-slate-800 text-sm', window.CracoscopeDrawer.objectName(p)));
      if (['estates', 'parks', 'bridges'].includes(p.landmark_group)) {
        line.append(R.node('span', 'text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-100 whitespace-nowrap', R.t('group_' + p.landmark_group)));
      }
      item.append(line);
      if (hint) item.append(R.node('div', 'search-hint text-[11px] text-slate-500 truncate', R.t(hint.key, hint.value)));
      item.addEventListener('click', () => this.selectStreet(street));
      this.resultsEl.append(item);
    });
    this.resultsEl.classList.remove('hidden');
  }

  handleKeydown(e) {
    if (e.key === 'Escape') {
      this.resultsEl.classList.add('hidden');
      return;
    }
    if (this.results.length === 0) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      this.selectedIndex = (this.selectedIndex + 1) % this.results.length;
      this.updateSelectionUI();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      this.selectedIndex = (this.selectedIndex <= 0 ? this.results.length : this.selectedIndex) - 1;
      this.updateSelectionUI();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      this.selectStreet(this.results[Math.max(0, this.selectedIndex)].street);
    }
  }

  updateSelectionUI() {
    this.resultsEl.querySelectorAll('.search-item').forEach((item, idx) => {
      item.classList.toggle('selected', idx === this.selectedIndex);
      if (idx === this.selectedIndex) item.scrollIntoView({ block: 'nearest' });
    });
  }

  selectStreet(street) {
    this.selected = street;
    this.inputEl.value = window.CracoscopeDrawer.objectName(street.properties);
    this.resultsEl.classList.add('hidden');
    this.selectedIndex = -1;
    this.onSelect(street);
  }

  clearSearch() {
    this.inputEl.value = '';
    this.selected = null;
    this.clearBtn.classList.add('hidden');
    this.resultsEl.classList.add('hidden');
    this.results = [];
    this.selectedIndex = -1;
  }
}
