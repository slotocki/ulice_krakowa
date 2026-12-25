/** Retired DRK reader. Load render_utils, i18n and sources_hub first;
 * mark the embedding body data-legacy-drk-reader to avoid two instances.
 * Public drk1912.html redirects to the archive, preserving its hash.
 */
class DrkArchivePage extends window.CracoscopeSourcesHub {
  async init() {
    this.activeDocId = 'drk_1912'; await this.loadData(); if (!this.currentData) return;
    this.renderDistrictNav(); this.renderParallelTable(); this.renderDebates(); this.setupEventListeners(); this.handleInitialHash();
    window.addEventListener('hashchange', () => this.handleInitialHash());
    window.addEventListener('languagechange', () => { this.renderDistrictNav(); this.renderParallelTable(); this.renderDebates(); });
  }
  async loadData() {
    try {
      const response = await fetch(new URL('data/sources/drk_1912.json', document.baseURI)); if (!response.ok) throw new Error(`HTTP ${response.status}`);
      this.data = await response.json(); this.currentData = this.data;
    } catch (error) {
      const R = window.CracoscopeRender;
      document.getElementById('archive-content-area')?.replaceChildren(R.node('p', 'text-red-700 p-8', R.t('archive_error')));
      console.error('DRK reader:', error);
    }
  }
  filterDistrict(id, event) { event?.preventDefault(); this.activeDistrict = id; this.renderDistrictNav(); this.renderParallelTable(); }
  renderDebates() {
    const R = window.CracoscopeRender, container = document.getElementById('debates-content-area'); if (!container) return;
    container.replaceChildren(R.node('p', 'text-amber-800 p-4', R.t('quote_unresolved')));
  }
  switchView(view) {
    if (!['table', 'debates', 'facsimiles'].includes(view)) return; this.activeView = view;
    for (const key of ['table', 'debates', 'facsimiles']) document.getElementById('view-' + key)?.classList.toggle('hidden', key !== view);
  }
  handleInitialHash() { this.handleHash(); }
}
window.drkPage = new DrkArchivePage();
