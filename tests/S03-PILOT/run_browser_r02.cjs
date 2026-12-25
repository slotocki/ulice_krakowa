/* Real Edge/WebGL: baseline, unaccepted 24-object preview, synthetic staging, rollback. */
const { chromium } = require('playwright');
const fs = require('node:fs'), path = require('node:path'), http = require('node:http'), assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../..');
const input = path.join(root, 'data/curation/patches/S03-PILOT/r02');
const output = path.join(root, 'data/curation/patches/S03-PILOT/r02');
const candidate = JSON.parse(fs.readFileSync(path.join(input, 'candidate_final_01/candidate_bundle.json')));
const projection = Object.fromEntries(['streets', 'landmarks'].map(c => [c, JSON.parse(fs.readFileSync(path.join(input, 'candidate_final_01/candidate_projection/krakow_' + c + '.geojson')))]));
const results = { task_id: 'S03-PILOT', revision: 'r02', browser: 'Microsoft Edge / Playwright / MapLibre WebGL',
  checks: [], objects: [], page_errors: [], limitations: [], accepted_staging_real: false };
const check = (name, details) => { results.checks.push({ name, status: 'PASS', details }); console.log('PASS', name); };
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.geojson': 'application/json' };
const server = http.createServer((req, res) => {
  const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  const file = path.resolve(root, '.' + (pathname === '/' ? '/index.html' : pathname));
  if (!file.startsWith(root + path.sep)) return res.writeHead(403).end();
  res.setHeader('Content-Type', (types[path.extname(file)] || 'application/octet-stream') + '; charset=utf-8');
  fs.createReadStream(file).on('error', () => res.writeHead(404).end()).pipe(res);
});
async function run() {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({ channel: 'msedge', headless: true });
    results.browser_version = browser.version();
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    page.on('pageerror', error => results.page_errors.push(error.message));
    await page.goto(base + '/index.html', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.krakowApp?.styleReady && window.krakowApp?.search && window.krakowApp?.map.getSource('krakow-landmarks'), null, { timeout: 60000 });
    const baseline = await page.evaluate(() => {
      const a = window.krakowApp;
      window.__pilotOriginal = { streets: structuredClone(a.streetsData), landmarks: structuredClone(a.landmarksData) };
      return { streets: a.streetsData.features.length, landmarks: a.landmarksData.features.length, webgl: !!a.map.getCanvas().getContext('webgl2') };
    });
    assert.equal(baseline.streets, 2763); assert.equal(baseline.landmarks, 150); assert.equal(baseline.webgl, true);
    check('Real baseline counts and WebGL', baseline);
    // Exercise the real input. Programmatic handleSearch bypasses zero-width inputs.
    results.responsive = [];
    for (const width of [390, 1280, 1440, 1600, 1920]) {
      await page.setViewportSize({ width, height: width === 390 ? 844 : 1000 });
      for (const lang of ['pl', 'en', 'de']) {
        await page.evaluate(lang => { window.krakowI18n.setLanguage(lang); window.krakowApp.search.clearSearch(); document.querySelector('#close-drawer-btn').click(); }, lang);
        const inputBox = await page.locator('#search-input').boundingBox();
        assert.ok(inputBox && inputBox.width >= (width === 390 ? 100 : 180), `${lang}/${width}: input must have usable width: ${JSON.stringify(inputBox)}`);
        await page.locator('#search-input').fill('Mogilska');
        await page.waitForFunction(() => !document.querySelector('#search-results').classList.contains('hidden') && document.querySelector('#search-results').textContent.includes('Mogilska'));
        await page.locator('#search-results .search-item').filter({ hasText: 'Mogilska' }).first().click();
        await page.waitForFunction(() => window.krakowApp.selectedStreetId === 'mogilska');
        await page.evaluate(() => document.querySelector('#close-drawer-btn').click());
        const boxes = await page.evaluate(() => {
          const box = selector => { const r = document.querySelector(selector).getBoundingClientRect(); return { x:r.x, y:r.y, width:r.width, height:r.height, right:r.right, bottom:r.bottom }; };
          return { input:box('#search-input'), filter:box('#landmark-group-filter'), controls:box('#map-layer-controls'), map:box('#map'), overflow:document.documentElement.scrollWidth > innerWidth };
        });
        assert.equal(boxes.overflow, false, `${lang}/${width}: document overflow`);
        assert.ok(boxes.filter.width >= 80 && boxes.filter.height >= 18 && boxes.filter.x >= 0 && boxes.filter.right <= width && boxes.filter.bottom <= (width === 390 ? 844 : 1000));
        assert.ok(boxes.map.height >= 400);
        assert.ok(boxes.input.bottom <= boxes.controls.y || boxes.input.right <= boxes.controls.x || boxes.controls.right <= boxes.input.x, `${lang}/${width}: search/control overlap`);
        for (const group of ['parks', 'estates', 'bridges', 'all']) {
          await page.locator('#landmark-group-filter').selectOption(group);
          const actual = await page.evaluate(() => window.krakowApp.map.getFilter('landmarks-labels'));
          assert.deepEqual(actual, group === 'all' ? ['has','landmark_group'] : ['==',['get','landmark_group'],group]);
        }
        results.responsive.push({ width, lang, status:'PASS', typed_search:'Mogilska', selection:'mogilska', group_changes:4, ...boxes });
        if ((width === 1440 && lang === 'de') || (width === 1280 && ['pl','en'].includes(lang)) || (width === 390 && lang === 'de'))
          await page.screenshot({ path:path.join(output, `responsive_${lang}_${width}.png`) });
      }
    }
    check('Real typed search, selection and visible group filter at five widths in PL/EN/DE', results.responsive);
    await page.setViewportSize({ width:1440, height:1000 });
    // All 24 inspected in the real baseline, then in candidate preview, in all languages.
    for (const mode of ['baseline', 'candidate']) {
      if (mode === 'candidate') await page.evaluate(({ candidate, projection }) => {
        const a = window.krakowApp, R = window.CracoscopeRender;
        const byRef = new Map(['streets', 'landmarks'].flatMap(c => projection[c].features.map(f => [c + ':' + f.properties.id, f])));
        for (const [c, data] of [['streets', a.streetsData], ['landmarks', a.landmarksData]]) {
          data.features = data.features.map(f => byRef.get(c + ':' + f.properties.id) || f);
        }
        a.search.streets = [...a.streetsData.features, ...a.landmarksData.features];
        a.map.getSource('krakow-streets').setData(a.streetsData);
        a.map.getSource('krakow-landmarks').setData(a.landmarksData);
        R.configureAdapter({ project: R.projectCanonicalProperties, reviewed: () => false,
          resolveEntity: key => {
            const e = candidate.registry.entities.find(e => e.entity_key === key);
            return e ? { id: e.legacy_refs[0].id, collection: e.legacy_refs[0].collection } : null;
          } });
      }, { candidate, projection });
      const inspected = await page.evaluate(({ records, mode }) => {
        const a = window.krakowApp, R = window.CracoscopeRender, i = window.krakowI18n, rows = [];
        for (const lang of ['pl', 'en', 'de']) {
          i.setLanguage(lang);
          for (const r of records) {
            const data = r.collection === 'streets' ? a.streetsData : a.landmarksData;
            const f = data.features.find(f => f.properties.id === r.legacy_id);
            if (!f) throw Error('Missing ' + r.record_ref);
            a.selectStreetById(r.legacy_id, r.collection); a.map.stop();
            const title = document.querySelector('#drawer-name').textContent;
            if (title !== R.localize(f.properties.full_name)) throw Error('Drawer title ' + r.record_ref);
            if (!document.querySelector('#drawer-etymology').textContent.includes(i.t('unreviewed_material'))) throw Error('Missing candidate status');
            if (mode === 'candidate') {
              if (document.querySelector('#drawer-year').textContent !== i.t('date_unknown')) throw Error('Legacy year public ' + r.record_ref);
              if (!document.querySelector('#drawer-patron-card').classList.contains('hidden')) throw Error('Legacy patron public');
            }
            a.search.handleSearch(R.localize(f.properties.name));
            if (!a.search.results.includes(f)) throw Error('Search lost ' + lang + '/' + r.record_ref);
            const mapSource = a.map.getSource(r.collection === 'streets' ? 'krakow-streets' : 'krakow-landmarks')._data;
            if (!mapSource.features.some(x => x.properties.id === r.legacy_id)) throw Error('Map source lost ' + r.record_ref);
            const expected = a.streetsData.features.some(x => x.properties.id === r.legacy_id) ? 'streets' : 'landmarks';
            history.replaceState({}, '', '?street=' + encodeURIComponent(r.legacy_id)); a.restoreSelectionFromURL(); a.map.stop();
            if (a.selectedCollection !== expected) throw Error('Old link preference ' + r.record_ref);
            history.replaceState({}, '', '?street=' + encodeURIComponent(r.legacy_id) + '&collection=' + r.collection); a.restoreSelectionFromURL(); a.map.stop();
            if (a.selectedCollection !== r.collection) throw Error('Scoped link ' + r.record_ref);
            if (mode === 'candidate') {
              history.replaceState({}, '', '?entity=' + encodeURIComponent(r.entity_key)); a.restoreSelectionFromURL(); a.map.stop();
              if (a.selectedCollection !== r.collection || a.selectedStreetId !== r.legacy_id) throw Error('Entity link ' + r.entity_key);
            }
            rows.push({ mode, lang, entity_key: r.entity_key, record_ref: r.record_ref, title, drawer: 'PASS', search: 'PASS',
              map_source: 'PASS', old_link: 'PASS', scoped_link: 'PASS', entity_link: mode === 'candidate' ? 'PASS' : 'not_configured' });
          }
        }
        a.search.clearSearch(); history.replaceState({}, '', '/index.html');
        return rows;
      }, { records: candidate.records, mode });
      results.objects.push(...inspected);
      check(mode + ' real 24 entities PL/EN/DE drawer/search/map/link retention', inspected.length);
      for (const group of ['parks', 'estates', 'bridges', 'all']) {
        await page.selectOption('#landmark-group-filter', group);
        const filter = await page.evaluate(() => window.krakowApp.map.getFilter('landmarks-labels'));
        assert.deepEqual(filter, group === 'all' ? ['has', 'landmark_group'] : ['==', ['get', 'landmark_group'], group]);
      }
      check(mode + ' real group control filters all three Point groups');
      await page.evaluate(() => { window.krakowI18n.setLanguage('pl'); window.krakowApp.selectStreetById('most_debnicki', 'landmarks'); window.krakowApp.map.stop(); });
      await page.screenshot({ path: path.join(output, mode + '_desktop.png') });
    }
    const synthetic = await page.evaluate(() => {
      const R = window.CracoscopeRender, a = window.krakowApp, i = window.krakowI18n;
      const original = JSON.stringify(a.streetsData), checks = [];
      for (const lang of ['pl', 'en', 'de']) {
        i.setLanguage(lang);
        if (document.querySelector('#landmark-group-filter').getAttribute('aria-label') !== i.t('landmark_group_filter')) throw Error('Filter aria label not localized');
        a.renderStreetDrawer({ id: 'SYNTHETIC-naming', name: { pl: 'SYNTHETIC' }, year: 2001, chronology: { events: [] } });
        if (document.querySelector('#drawer-year').textContent !== i.t('naming_year_label') + ' 2001') throw Error('Naming year mislabeled as object creation');
        for (const kind of ['multiple_people', 'fictional', 'indirect']) {
          const props = { id: 'SYNTHETIC', name: { pl: 'SYNTHETIC', en: null, de: null }, full_name: { pl: 'SYNTHETIC', en: null, de: null }, year: null,
            patronage: { kind, people: kind === 'multiple_people' ? [1, 2].map(n => ({ name: 'SYNTHETIC person ' + n, birth: { precision: 'unknown' }, death: { precision: 'unknown' } })) : [], label: 'SYNTHETIC ONLY' },
            chronology: { events: [
              { event_type: 'name_attested', subject_label: 'SYNTHETIC historic name', date: { precision: 'century', start: 1701, end: 1800, original_label: 'SYNTHETIC XVIII w.' } },
              { event_type: 'name_assigned', subject_label: 'SYNTHETIC current name', date: { precision: 'circa', start: 1965, end: null, original_label: 'SYNTHETIC ok. 1965' } },
              { event_type: 'object_created', subject_label: '<img src=x onerror="window.__pilotXss=1">', date: { precision: 'range', start: 1849, end: 1855, original_label: 'SYNTHETIC 1849–1855' } }
            ] } };
          const before = JSON.stringify(props); a.renderStreetDrawer(props);
          const text = document.querySelector('#drawer-etymology').textContent;
          for (const label of ['SYNTHETIC XVIII w.', 'SYNTHETIC ok. 1965', 'SYNTHETIC 1849–1855', i.t('patronage_' + kind), i.t('event_name_attested')]) if (!text.includes(label)) throw Error('Lost ' + label);
          if (text.includes('1750') || text.includes('1852') || document.querySelector('#drawer-etymology img')) throw Error('Precision or HTML regression');
          if (kind === 'multiple_people' && !text.includes('SYNTHETIC person 2')) throw Error('Second person lost');
          if (JSON.stringify(props) !== before) throw Error('Input mutation');
          checks.push({ lang, kind, status: 'PASS' });
        }
      }
      if (JSON.stringify(a.streetsData) !== original) throw Error('Synthetic changed real records');
      return checks;
    }); check('Synthetic precision/kinds/people/fallback/HTML in real renderer', synthetic);
    // A genuinely built synthetic package enters the same renderer, with no real acceptance.
    const syntheticProjected = JSON.parse(fs.readFileSync(path.join(root, 'data/curation/patches/S03-PILOT/r01/synthetic_environment/staging/build_01/krakow_streets.geojson')));
    const syntheticStage = await page.evaluate(props => {
      window.krakowI18n.setLanguage('pl'); window.krakowApp.renderStreetDrawer(props);
      return document.querySelector('#drawer-etymology').textContent;
    }, syntheticProjected.features[0].properties);
    assert.ok(syntheticStage.includes('SYNTHETIC accepted fixture')); check('Synthetic proposal validation staging UI', syntheticStage);
    const rollback = await page.evaluate(() => {
      const a = window.krakowApp, original = window.__pilotOriginal, R = window.CracoscopeRender;
      a.streetsData = structuredClone(original.streets); a.landmarksData = structuredClone(original.landmarks);
      a.search.streets = [...a.streetsData.features, ...a.landmarksData.features];
      a.map.getSource('krakow-streets').setData(a.streetsData); a.map.getSource('krakow-landmarks').setData(a.landmarksData);
      R.configureAdapter({ project: p => p, reviewed: () => false, resolveEntity: () => null });
      if (JSON.stringify(original.streets) !== JSON.stringify(a.streetsData) || JSON.stringify(original.landmarks) !== JSON.stringify(a.landmarksData)) throw Error('Rollback differs');
      a.selectStreetById('mogilska'); a.map.stop();
      return { byte_equivalent_json: true, streets: a.streetsData.features.length, landmarks: a.landmarksData.features.length,
        legacy_year_restored: document.querySelector('#drawer-year').textContent, entity_resolution_disabled: R.resolveEntity('krk:001484') === null };
    }); check('Exact in-memory rollback to both full real datasets', rollback);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => { window.krakowApp.selectStreetById('os_wandy', 'landmarks'); window.krakowApp.map.stop(); });
    await page.screenshot({ path: path.join(output, 'rollback_mobile.png') });
    assert.equal(results.page_errors.length, 0); results.status = 'PASS';
    results.limitations.push('Real accepted staging blocked by missing base acceptance and S01 receipt format. Candidate preview is unreviewed. Synthetic receipts are invented. Map sources and selection checked; basemap screenshots do not independently verify complete tile loading.');
  } catch (error) { results.status = 'FAIL'; results.failure = error.stack; throw error; }
  finally { fs.writeFileSync(path.join(output, 'browser_results.json'), JSON.stringify(results, null, 2) + '\n'); if (browser) await browser.close(); await new Promise(resolve => server.close(resolve)); }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
