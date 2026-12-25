/* Real-browser S01 regression. No source data writes; HTTP serves the working tree read-only.
 * Run: NODE_PATH=<bundled node_modules> node tests/S01/run_browser.cjs
 */
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../..');
const output = path.join(root, 'data/curation/patches/S01');
const results = { task_id: 'S01', browser: 'Microsoft Edge (Playwright)', checks: [], page_errors: [], limitations: [] };
const check = (name, detail) => { results.checks.push({ name, status: 'PASS', detail }); console.log('PASS', name); };
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.geojson': 'application/json', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    const file = path.resolve(root, '.' + (pathname === '/' ? '/index.html' : pathname));
    if (!file.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
    res.setHeader('Content-Type', (types[path.extname(file)] || 'application/octet-stream') + '; charset=utf-8');
    fs.createReadStream(file).on('error', () => res.writeHead(404).end()).pipe(res);
  } catch { res.writeHead(400).end(); }
});
async function run() {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}`;
  results.local_origin = base;
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  results.browser_version = browser.version();
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    page.on('pageerror', error => results.page_errors.push(error.message));
    await page.goto(base + '/index.html', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.krakowApp?.landmarksData?.features.length && window.krakowApp?.styleReady, null, { timeout: 60000 });
    await page.waitForFunction(() => window.krakowApp.map.getSource('krakow-landmarks'));
    const inventory = await page.evaluate(() => {
      const app = window.krakowApp;
      return { streets: app.streetsData.features.length, landmarks: app.landmarksData.features.length,
        groups: app.landmarksData.features.reduce((out, feature) => { const key = feature.properties.landmark_group; out[key] = (out[key] || 0) + 1; return out; }, {}),
        sourceIds: app.map.getSource('krakow-landmarks')._data.features.map(f => f.properties.id) };
    });
    assert.equal(inventory.streets, 2763); assert.equal(inventory.landmarks, 150);
    assert.deepEqual(inventory.groups, { bridges: 25, estates: 77, parks: 48 });
    assert.equal(new Set(inventory.sourceIds).size, 150); check('Map source and group retention', inventory);
    const fallback = { pl: 'Data nieustalona', en: 'Date unknown', de: 'Datum unbekannt' };
    for (const lang of ['pl', 'en', 'de']) {
      const detail = await page.evaluate(({ lang, expected }) => {
        const app = window.krakowApp, i18n = window.krakowI18n;
        i18n.setLanguage(lang);
        const noDate = app.streetsData.features.find(f => !f.properties.year);
        app.renderStreetDrawer(noDate.properties);
        if (document.getElementById('drawer-year').textContent !== expected) throw new Error('Date fallback ' + lang);
        const groups = {};
        for (const feature of app.landmarksData.features) {
          const props = feature.properties;
          app.renderStreetDrawer(props);
          const name = i18n.localize(props.full_name || props.name);
          if (document.getElementById('drawer-name').textContent !== name) throw new Error('Lost name ' + props.id);
          const detail = document.getElementById('drawer-etymology').textContent;
          if (props.engineering_features && !detail.includes(i18n.localize(props.engineering_features))) throw new Error('Lost engineering metadata ' + props.id);
          if (props.summary && !detail.includes(i18n.localize(props.summary))) throw new Error('Lost summary ' + props.id);
          if (props.historic_code && document.getElementById('drawer-length').textContent !== props.historic_code) throw new Error('Lost historic code ' + props.id);
          for (const event of props.timeline || []) if (event.event && !detail.includes(i18n.localize(event.event))) throw new Error('Lost timeline event ' + props.id);
          app.search.handleSearch(name);
          if (!app.search.results.some(f => f === feature)) throw new Error('Lost search object ' + props.id);
          if (!document.getElementById('search-results').textContent.includes(i18n.t('group_' + props.landmark_group))) throw new Error('Lost group badge ' + props.id);
          groups[props.landmark_group] = (groups[props.landmark_group] || 0) + 1;
        }
        app.selectStreetById('most_debnicki', 'landmarks'); app.map.stop();
        if (app.selectedCollection !== 'landmarks') throw new Error('Point selection lost');
        const filters = ['streets-selected-line', 'landmarks-selected-marker'].map(id => app.map.getFilter(id));
        if (filters[0][2] !== '' || filters[1][2] !== 'most_debnicki') throw new Error('Collection collision highlight');
        return { lang, unknown_date: expected, landmark_drawers_and_searches: groups, selection_filters: filters };
      }, { lang, expected: fallback[lang] });
      check('PL/EN/DE full landmark rendering ' + lang, detail);
    }
    // Existing all-landmark toggle and Point camera selection for each group.
    await page.evaluate(() => {
      const app = window.krakowApp;
      for (const group of ['parks', 'estates', 'bridges']) {
        const f = app.landmarksData.features.find(f => f.properties.landmark_group === group);
        app.selectStreet(f); app.map.stop();
        if (app.selectedStreetId !== f.properties.id) throw new Error('Point selection ' + group);
      }
    });
    const toggle = page.locator('#toggle-landmarks-btn');
    await toggle.click();
    assert.equal(await page.evaluate(() => window.krakowApp.map.getLayoutProperty('landmarks-labels', 'visibility')), 'none');
    await toggle.click();
    assert.equal(await page.evaluate(() => window.krakowApp.map.getLayoutProperty('landmarks-labels', 'visibility')), 'visible');
    check('Existing map filter/toggle and Point camera for all three groups');
    const collision = await page.evaluate(() => {
      const app = window.krakowApp; app.selectStreetById('most_debnicki'); app.map.stop();
      return { chosen: app.selectedCollection, options: Array.from(document.querySelectorAll('#drawer-etymology [data-collection]')).map(b => b.dataset.collection) };
    });
    assert.equal(collision.chosen, 'streets'); assert.deepEqual(collision.options, ['streets', 'landmarks']);
    await page.locator('#drawer-etymology [data-collection="landmarks"]').click();
    assert.equal(await page.evaluate(() => window.krakowApp.selectedCollection), 'landmarks');
    check('Legacy streets-first collision and explicit second representation', collision);
    const legacyLinks = await page.evaluate(() => {
      const app = window.krakowApp;
      for (const landmark of app.landmarksData.features) {
        const id = landmark.properties.id;
        const link = window.CracoscopeRender.reader('index.html', { street: id });
        if (new URL(link).searchParams.get('street') !== id) throw new Error('Legacy link ID changed');
        app.selectStreetById(id); app.map.stop();
        const expected = app.streetsData.features.some(f => f.properties.id === id) ? 'streets' : 'landmarks';
        if (app.selectedStreetId !== id || app.selectedCollection !== expected) throw new Error('Legacy resolver ' + id);
      }
      return { checked: app.landmarksData.features.length, collision_policy: 'streets-first' };
    }); check('All 150 old landmark IDs and compatible links', legacyLinks);
    await page.evaluate(() => { window.krakowApp.selectStreetById('most_debnicki', 'landmarks'); window.krakowApp.map.stop(); });
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(output, 'map_desktop.png') });
    const urlChecks = await page.evaluate(() => {
      const R = window.CracoscopeRender;
      const bad = ['javascript:alert(1)', 'data:text/html,<svg/onload=alert(1)>', '//bip.krakow.pl/test', 'http://bip.krakow.pl/test',
        'https://bip.krakow.pl.evil.example/test', 'https://bip.krakow.pl@evil.example/test', 'https://evil.example@bip.krakow.pl/test',
        'https://bip.krakow.pl:4430/test', 'https://bip.krakow.pl./test', 'https://bip.krakow.pl\\@evil.example/test', ' https://bip.krakow.pl/test',
        'https://bip.krakow.pl/\npath'];
      for (const value of bad) if (R.url(value)) throw new Error('Unsafe source URL accepted: ' + value);
      for (const value of ['https://commons.wikimedia.org.evil.example/x', 'https://pl.wikipedia.org/x', 'data:image/png;base64,x', '/assets/x.png']) if (R.url(value, 'image')) throw new Error('Unsafe image URL ' + value);
      for (const value of ['../index.html', '/index.html', 'sources.html/../index.html', '%69ndex.html', 'https://evil.example/sources.html', 'data/sources/../../index.html']) if (R.url(value, 'reader')) throw new Error('Unsafe reader URL ' + value);
      if (!R.url('https://bip.krakow.pl/?dok_id=1') || !R.url('https://commons.wikimedia.org/wiki/Special:FilePath/Example.jpg', 'image')) throw new Error('Normal URL rejected');
      const id = `żółć'\"<>&/#?`;
      const local = R.reader('sources.html', { doc: 'drk_1912' }, id);
      if (R.decodeHash(new URL(local).hash) !== id) throw new Error('Encoded fragment');
      const map = new URL(R.reader('index.html', { street: id }));
      if (map.searchParams.get('street') !== id) throw new Error('Encoded query');
      if (R.url('data/sources/unknown.json', 'data') || !R.url('data/sources/drk_1912.json', 'data')) throw new Error('Corpus policy');
      if (R.record({ verified: true, year: null }).status !== 'unreviewed') throw new Error('False verified');
      return { negative_sources: bad.length, round_trip_id: id, context_checks: 'image, reader, corpus, source, wiki' };
    }); check('URL policies, spoofed hosts and compatibility default', urlChecks);
    const injection = await page.evaluate(() => {
      const R = window.CracoscopeRender, app = window.krakowApp;
      window.__s01xss = 0;
      const payload = `<img src=x onerror="window.__s01xss=1"><svg onload='window.__s01xss=2'>`;
      const props = { id: `x'\" onclick='window.__s01xss=3`, name: { pl: 'Łąka ' + payload }, full_name: { pl: 'Żółć ' + payload },
        etymology: { pl: 'Średniowiecze w opisie. ' + payload }, year: null, timeline: [{ year: '1500', desc: payload }],
        patron: { name: payload, role: payload, image: 'javascript:alert(1)', wiki_url: 'https://pl.wikipedia.org.evil.example/x' },
        source: { label: payload, name: payload, url: 'javascript:alert(1)' },
        drk_1880: { official_name: payload, former_description: payload, ref_id: `bad\"'><svg onload=alert(1)>` } };
      window.krakowI18n.setLanguage('pl'); app.renderStreetDrawer(props);
      const text = document.getElementById('drawer-etymology').textContent;
      if (!text.includes('Średniowiecze') || !text.includes(payload)) throw new Error('Text lost');
      if (document.querySelector('#drawer-etymology img, #drawer-etymology svg, #drawer-resolution-box img')) throw new Error('HTML became DOM');
      if (document.getElementById('drawer-patron-img').hasAttribute('src') || document.getElementById('drawer-patron-wiki').hasAttribute('href')) throw new Error('Unsafe URL survived');
      const fixture = { type: 'Feature', geometry: { type: 'Point', coordinates: [19.94, 50.06] }, properties: props };
      const original = app.search.streets;
      app.search.streets = [fixture]; props.dekomunizacja_1991 = { former_description: 'HISTORY ' + payload };
      app.search.handleSearch('HISTORY');
      if (!document.getElementById('search-results').textContent.includes(payload) || document.querySelector('#search-results img')) throw new Error('Historical search unsafe');
      app.search.streets = original;
      const originalStages = app.expansionsData;
      app.expansionsData = [{ title: { pl: payload }, year: { pl: '1900 ' + payload }, desc: { pl: payload }, area: payload, district_ids: [] }];
      app.currentExpansionIndex = 0; app.initExpansionMilestones();
      if (document.querySelector('#expansion-milestones-container img, #expansion-stage-desc img')) throw new Error('Expansion XSS');
      app.expansionsData = originalStages; app.initExpansionMilestones();
      if (window.__s01xss) throw new Error('Payload executed');
      return { payload, retained_historical_word: true, executed: window.__s01xss };
    }); check('Drawer, historical search, expansion and attributes resist malicious HTML', injection);
    const adapterChecks = await page.evaluate(() => {
      const R = window.CracoscopeRender, app = window.krakowApp;
      const landmark = app.landmarksData.features.find(f => f.properties.landmark_group === 'parks');
      app.selectStreet({ ...landmark, geometry: null });
      if (document.getElementById('drawer-name').textContent !== R.localize(landmark.properties.full_name)) throw new Error('Geometry required for drawer');
      const accepted = { quote: 'SYNTHETIC REVIEWED QUOTATION <img onerror=alert(1)>', fixture_review: true };
      R.configureAdapter({ project: props => props, reviewed: value => value?.fixture_review === true, resolveEntity: () => null });
      if (R.quote(accepted) !== accepted.quote || R.quote({ quote: 'unreviewed', verified: true })) throw new Error('Review boundary');
      const el = R.node('p', '', R.quote(accepted));
      if (el.children.length || el.textContent !== accepted.quote) throw new Error('Reviewed quote escaped incorrectly');
      R.configureAdapter({ project: props => props, reviewed: () => false, resolveEntity: () => null });
      return { geometry_optional: true, reviewed_fixture_preserved_as_text: true, legacy_verified_boolean_ignored: true };
    }); check('Extensible adapter preserves accepted text and objects without street geometry', adapterChecks);
    // Legacy links and a selected landmark survive a real navigation.
    await page.goto(base + '/index.html?street=os_wandy', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.krakowApp?.selectedStreetId === 'os_wandy');
    check('Old landmark deep link opens drawer');
    await page.locator('a[href="sources.html"]').click();
    await page.waitForFunction(() => window.sourcesHub?.currentData);
    const catalog = await page.evaluate(() => window.sourcesHub.catalog.map(d => d.id));
    for (const id of catalog) {
      await page.locator(`[data-doc-id="${id}"]`).click();
      await page.waitForFunction(id => window.sourcesHub.activeDocId === id && window.sourcesHub.currentData, id);
      const data = await page.evaluate(() => ({ rows: window.sourcesHub.currentData.streets.length,
        rendered: document.querySelectorAll('#parallel-table-container tbody tr').length,
        source: document.getElementById('topbar-source-link').hasAttribute('href'),
        quotes: (window.sourcesHub.currentData.debates || []).filter(d => d.quote).map(d => d.quote),
        context: document.getElementById('context-content-area').textContent }));
      assert.equal(data.rows, data.rendered); assert.equal(data.source, false);
      for (const quote of data.quotes) assert.ok(!data.context.includes(quote));
    }
    check('All eight corpora, unreviewed quotations and source document links', { corpora: catalog });
    for (const lang of ['pl', 'en', 'de']) {
      await page.locator(`[data-lang="${lang}"]`).click();
      assert.equal(await page.locator('html').getAttribute('lang'), lang);
      assert.ok((await page.locator('#doc-badge-container').innerText()).length > 10);
    }
    check('Archive PL/EN/DE language controls');
    const archiveFilter = await page.evaluate(() => {
      const hub = window.sourcesHub;
      const row = hub.currentData.streets.find(row => row.district_id);
      hub.activeDistrict = String(row.district_id); hub.filterTable();
      const expected = hub.currentData.streets.filter(r => String(r.district_id) === String(row.district_id)).length;
      if (document.querySelectorAll('#parallel-table-container tbody tr').length !== expected) throw new Error('District filter');
      hub.searchQuery = 'S01-no-match'; hub.filterTable();
      if (document.querySelectorAll('#parallel-table-container tbody tr').length) throw new Error('Archive search');
      hub.activeDistrict = 'all'; hub.searchQuery = ''; hub.filterTable();
      return { district_count: expected, no_match_count: 0 };
    }); check('Archive district and search filters', archiveFilter);
    await page.locator('[data-doc-id="drk_1912"]').click();
    await page.waitForFunction(() => window.sourcesHub.activeDocId === 'drk_1912' && window.sourcesHub.currentData);
    const rowLink = page.locator('#parallel-table-container a').first(); const destination = await rowLink.getAttribute('href');
    await page.screenshot({ path: path.join(output, 'archive_desktop.png'), fullPage: false });
    await rowLink.click(); await page.waitForFunction(() => !!window.krakowApp?.selectedStreetId);
    assert.equal(await page.evaluate(() => window.krakowApp.selectedStreetId), new URL(destination).searchParams.get('street'));
    check('Real map → archive → map navigation');
    await page.goto(base + '/drk1912.html#wojtowska');
    await page.waitForURL(/sources\.html\?doc=drk_1912#wojtowska/);
    await page.waitForFunction(() => window.sourcesHub?.currentData);
    assert.ok(await page.locator('.row-highlight').count()); check('Retired reader redirect and old hash');
    // Archive malicious fixture is injected in-memory, never into source files.
    const archiveInjection = await page.evaluate(() => {
      const hub = window.sourcesHub; window.__s01xss = 0;
      const payload = `<img src=x onerror="window.__s01xss=1">`, id = `a\"'><svg onload='window.__s01xss=2'>`;
      hub.catalog = [{ id: 'drk_1912', year: payload, title: payload, streets_count: payload }]; hub.renderDocumentTabs();
      hub.currentData = { metadata: { title: payload, subtitle: payload, pdf_url: 'javascript:alert(1)' },
        streets: [{ id, geojson_id: id, official_name: payload, former_description: payload, district_id: id, district_name: payload,
          note: payload, council_debate: { speaker: payload, quote: payload } }],
        historical_context: { intro: payload }, debates: [{ quote: payload, summary: 'UNVERIFIED PARAPHRASE ' + payload }] };
      hub.renderDocumentContent();
      history.replaceState({}, '', '#'+encodeURIComponent(id)); hub.handleHash();
      const row = document.querySelector('#parallel-table-container tr[data-ref-id]');
      if (row.dataset.refId !== id || !row.classList.contains('row-highlight')) throw new Error('ID not preserved');
      const link = document.querySelector('#parallel-table-container a');
      if (new URL(link.href).searchParams.get('street') !== id) throw new Error('Map URL not encoded');
      if (document.querySelector('#parallel-table-container img, #document-selector-tabs img, #context-content-area img')) throw new Error('Archive XSS');
      if (document.getElementById('context-content-area').textContent.includes('UNVERIFIED PARAPHRASE')) throw new Error('Quote became paraphrase');
      if (window.__s01xss) throw new Error('Archive payload executed');
      return { id, encoded_link: link.href, executed: window.__s01xss };
    }); check('Catalog, reader, debate, hash IDs and map links resist injection', archiveInjection);
    // Exercise the retired JS reader on a minimal embedding fixture.
    await page.goto(base + '/tests/S01/legacy_reader.html');
    await page.waitForFunction(() => window.drkPage?.data);
    assert.equal(await page.locator('#parallel-table-container tbody tr').count(), 166);
    assert.ok(!(await page.locator('#debates-content-area').textContent()).includes('Wszyscy się skarżą'));
    check('Retired DRK JavaScript reader safe shared rendering');
    const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, deviceScaleFactor: 1 });
    mobile.on('pageerror', error => results.page_errors.push(error.message));
    await mobile.goto(base + '/index.html?street=os_wandy');
    await mobile.waitForFunction(() => window.krakowApp?.selectedStreetId === 'os_wandy');
    await mobile.screenshot({ path: path.join(output, 'map_mobile.png') });
    assert.ok(await mobile.locator('#drawer-name').isVisible()); check('Mobile landmark drawer');
    assert.deepEqual(results.page_errors, []);
    check('No application JavaScript page errors');
    results.status = 'PASS';
  } finally { await browser.close(); }
}
run().catch(error => { results.status = 'FAIL'; results.failure = error.stack; console.error(error.stack); process.exitCode = 1; })
  .finally(() => { server.close(); fs.writeFileSync(path.join(output, 'browser_results.json'), JSON.stringify(results, null, 2)); });
