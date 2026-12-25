/** Archive presentation. The corpora are archival material that has not been reviewed, so quotations,
 * debate summaries and scan links from them are announced as unresolved instead of being published. */
class CracoscopeSourcesHub {
  constructor() {
    this.catalog = []; this.activeDocId = 'drk_1912'; this.currentData = null;
    this.cache = new Map(); this.activeView = 'table'; this.searchQuery = ''; this.activeDistrict = 'all';
    document.addEventListener('DOMContentLoaded', () => this.init());
  }
  async init() {
    await this.loadCatalog();
    const requested = new URLSearchParams(window.location.search).get('doc');
    if (this.catalog.some(d => d.id === requested)) this.activeDocId = requested;
    this.renderDocumentTabs(); await this.loadActiveDocument(); this.setupEventListeners(); this.handleHash();
    window.addEventListener('hashchange', () => this.handleHash());
    window.addEventListener('popstate', async () => {
      const doc = new URLSearchParams(window.location.search).get('doc');
      if (this.catalog.some(d => d.id === doc)) await this.switchDocument(doc, false);
      this.handleHash();
    });
    window.addEventListener('languagechange', () => { this.renderDocumentTabs(); if (this.currentData) this.renderDocumentContent(); });
  }
  async loadCatalog() {
    try {
      const response = await fetch('data/sources/catalog.json');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      this.catalog = Array.isArray(data) ? data.filter(doc => window.CracoscopeRender.DOCS.includes(doc.id)) : [];
    } catch (err) { console.error('Archive catalog:', err); }
  }
  renderDocumentTabs() {
    const R = window.CracoscopeRender, container = document.getElementById('document-selector-tabs');
    if (!container) return;
    container.replaceChildren();
    for (const doc of this.catalog) {
      const button = R.node('button', doc.id === this.activeDocId
        ? 'doc-tab-btn text-left p-2 rounded-xl border bg-blue-600 text-white'
        : 'doc-tab-btn text-left p-2 rounded-xl border bg-white text-slate-700');
      button.type = 'button'; button.dataset.docId = doc.id;
      button.append(R.node('span', 'block text-xs font-bold', doc.year),
        R.node('span', 'block text-[10px]', R.localize(doc.short_title || doc.title)), R.node('span', 'text-[9px]', doc.streets_count));
      button.addEventListener('click', () => this.switchDocument(doc.id)); container.append(button);
    }
  }
  async switchDocument(docId, push = true) {
    if (!this.catalog.some(doc => doc.id === docId)) return;
    this.activeDocId = docId; this.searchQuery = ''; this.activeDistrict = 'all';
    if (push) { const url = new URL(window.location.href); url.searchParams.set('doc', docId); url.hash = ''; window.history.pushState({}, '', url); }
    const input = document.getElementById('archive-search'); if (input) input.value = '';
    this.renderDocumentTabs(); await this.loadActiveDocument(); this.switchView('table');
  }
  async loadActiveDocument() {
    const R = window.CracoscopeRender, requested = this.activeDocId;
    this.currentData = null; this.clearDocument();
    try {
      if (this.cache.has(requested)) this.currentData = this.cache.get(requested);
      else {
        const meta = this.catalog.find(doc => doc.id === requested);
        const path = R.url(meta?.file || `data/sources/${requested}.json`, 'data');
        if (!path) throw new Error('Unsupported local corpus path');
        const response = await fetch(path); if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json(); this.cache.set(requested, data);
        if (requested !== this.activeDocId) return;
        this.currentData = data;
      }
      this.renderDocumentContent();
    } catch (err) {
      const title = document.getElementById('doc-title'); if (title) title.textContent = R.t('archive_error');
      console.error('Archive document:', err);
    }
  }
  clearDocument() {
    const title = document.getElementById('doc-title');
    if (title) title.textContent = window.CracoscopeRender.t('archive_loading');
    for (const id of ['doc-badge-container', 'doc-subtitle', 'parallel-table-container', 'context-content-area', 'district-pills-container']) document.getElementById(id)?.replaceChildren();
  }
  renderDocumentContent() {
    if (!this.currentData) return;
    this.renderHero(); this.renderDistrictNav(); this.renderParallelTable(); this.renderHistoricalContext();
  }
  renderHero() {
    const R = window.CracoscopeRender, meta = this.currentData.metadata || {};
    const title = document.getElementById('doc-title'); if (title) title.textContent = R.localize(meta.title);
    const sub = document.getElementById('doc-subtitle'); if (sub) sub.textContent = R.localize(meta.subtitle || meta.legal_basis);
    const badge = document.getElementById('doc-badge-container'); if (badge) badge.replaceChildren(R.node('span', 'text-xs text-amber-800', R.t('unreviewed_material')));
    const tab = document.getElementById('view-tab-table-label'); if (tab) tab.textContent = `${R.t('archive_list')} (${this.currentData.streets?.length || 0})`;
  }
  renderDistrictNav() {
    const R = window.CracoscopeRender, container = document.getElementById('district-pills-container'); if (!container) return;
    container.replaceChildren(); const districts = new Map([['all', R.t('all_districts')]]);
    for (const row of this.currentData.streets || []) { const id = R.text(row.district_id) || '–'; districts.set(id, [id, R.localize(row.district_name)].join(' ')); }
    for (const [id, label] of districts) {
      const button = R.node('button', id === this.activeDistrict
        ? 'district-pill px-3 py-1 rounded-xl text-xs bg-blue-600 text-white'
        : 'district-pill px-3 py-1 rounded-xl text-xs bg-white text-slate-600 border', label);
      button.type = 'button'; button.dataset.district = id;
      button.addEventListener('click', () => { this.activeDistrict = id; this.renderDistrictNav(); this.filterTable(); }); container.append(button);
    }
  }
  getFilteredStreets() {
    const R = window.CracoscopeRender;
    return (this.currentData?.streets || []).filter(row => {
      if (this.activeDistrict !== 'all' && (R.text(row.district_id) || '–') !== this.activeDistrict) return false;
      const fields = ['official_name', 'official_name_1912', 'official_name_1880', 'official_name_1917', 'official_name_1926',
        'official_name_1940', 'official_name_1951', 'official_name_1973', 'official_name_1991', 'former_description',
        'current_full_name', 'target_street_name', 'district_name', 'note'];
      return !this.searchQuery || fields.some(key => R.localize(row[key]).toLowerCase().includes(this.searchQuery));
    });
  }
  renderParallelTable() {
    const R = window.CracoscopeRender, container = document.getElementById('parallel-table-container'); if (!container) return;
    container.replaceChildren(); const rows = this.getFilteredStreets();
    const count = document.getElementById('search-matches-count'); if (count) count.textContent = `${rows.length} / ${this.currentData.streets?.length || 0}`;
    if (!rows.length) { container.append(R.node('p', 'p-8 text-center text-slate-500', R.t('archive_no_results'))); return; }
    const wrapper = R.node('div', 'bg-white rounded-2xl border border-slate-200 overflow-x-auto'), table = R.node('table', 'w-full text-left border-collapse');
    const head = R.node('thead', 'bg-slate-100 text-xs text-slate-500'), header = R.node('tr');
    for (const label of ['archive_name', 'archive_former', 'archive_context', 'map_link']) header.append(R.node('th', 'p-3', R.t(label)));
    head.append(header); const body = R.node('tbody', 'divide-y divide-slate-100');
    for (const data of rows) {
      const row = R.node('tr', 'parallel-row hover:bg-slate-50'); row.id = 'row-' + R.text(data.id);
      row.dataset.refId = R.text(data.id); row.dataset.geoId = R.text(data.geojson_id);
      const official = data.official_name || data.official_name_1912 || data.official_name_1880 || data.official_name_1917 || data.official_name_1926
        || data.official_name_1940 || data.official_name_1951 || data.official_name_1973 || data.official_name_1991 || data.target_street_name || data.current_full_name;
      const nameCell = R.node('td', 'p-3 align-top font-bold text-sm', R.localize(official));
      if (data.current_full_name && data.current_full_name !== official) nameCell.append(R.node('p', 'text-xs font-normal text-slate-500', R.localize(data.current_full_name)));
      if (data.council_debate) nameCell.append(R.node('p', 'text-xs font-normal text-amber-800 mt-1', R.t('quote_unresolved')));
      const context = R.node('td', 'p-3 align-top text-xs');
      context.append(R.node('p', 'font-semibold', [R.text(data.district_id), R.localize(data.district_name)].filter(Boolean).join(' • ')), R.node('p', 'text-slate-600 mt-1', R.localize(data.note)));
      if (R.localize(data.note)) context.append(R.node('p', 'text-[11px] text-amber-800', R.t('archive_note_unsourced')));
      if (data.page_printed) context.append(R.node('p', 'text-slate-500', `${R.t('page_label')} ${R.text(data.page_printed)}`));
      const map = R.node('td', 'p-3 align-top text-right');
      if (data.geojson_id) map.append(R.link(R.t('map_link'), R.reader('index.html', { street: data.geojson_id }), 'reader', 'text-blue-700 font-bold text-xs'));
      else map.append(R.node('span', 'text-xs text-slate-400', R.t('historical_object')));
      row.append(nameCell, R.node('td', 'p-3 align-top text-xs', R.localize(data.former_description)), context, map); body.append(row);
    }
    table.append(head, body); wrapper.append(table); container.append(wrapper);
  }
  renderHistoricalContext() {
    const R = window.CracoscopeRender, container = document.getElementById('context-content-area'); if (!container) return;
    container.replaceChildren(R.node('p', 'text-xs text-amber-800', R.t('unreviewed_material')));
    const ctx = this.currentData.historical_context || {};
    for (const value of [ctx.intro, ctx.solution, ctx.milestone]) if (value) container.append(R.node('p', 'text-sm text-slate-600 leading-relaxed', R.localize(value)));
    if (this.currentData.debates?.length) container.append(R.node('p', 'text-xs text-amber-800', R.t('quote_unresolved')));
    container.append(R.node('p', 'text-xs text-amber-800', R.t('document_unresolved')));
  }
  setupEventListeners() {
    document.querySelectorAll('.archive-language').forEach(button => button.addEventListener('click', () => window.krakowI18n.setLanguage(button.dataset.lang)));
    document.getElementById('archive-search')?.addEventListener('input', event => { this.searchQuery = event.target.value.trim().toLowerCase(); this.filterTable(); });
    document.querySelectorAll('.view-toggle-btn').forEach(button => button.addEventListener('click', () => this.switchView(button.dataset.view)));
  }
  switchView(view) {
    if (!['table', 'context'].includes(view)) return; this.activeView = view;
    document.querySelectorAll('.view-toggle-btn').forEach(button => { const active = button.dataset.view === view; button.classList.toggle('active', active); button.classList.toggle('bg-white', active); button.classList.toggle('text-blue-700', active); });
    const toolbar = document.getElementById('archive-toolbar'); if (toolbar) toolbar.style.display = view === 'table' ? '' : 'none';
    document.getElementById('view-table')?.classList.toggle('hidden', view !== 'table'); document.getElementById('view-context')?.classList.toggle('hidden', view !== 'context');
  }
  filterTable() { this.renderParallelTable(); }
  handleHash() {
    const R = window.CracoscopeRender, hash = R.decodeHash(window.location.hash); if (!hash) return;
    this.switchView('table'); const row = R.findRow(document.getElementById('parallel-table-container'), hash);
    if (row) { row.scrollIntoView({ behavior: 'smooth', block: 'center' }); row.classList.add('row-highlight'); }
  }
}
window.CracoscopeSourcesHub = CracoscopeSourcesHub;
if (!document.querySelector('[data-legacy-drk-reader]')) window.sourcesHub = new CracoscopeSourcesHub();
