/* Read-only localhost UI, exact real staging overlay, no data writes. */
const { chromium } = require('playwright');
const fs = require('node:fs'), path = require('node:path'), http = require('node:http');
const assert = require('node:assert/strict'), crypto = require('node:crypto');
const root = path.resolve(__dirname, '../..');
const output = path.join(root, 'data/curation/patches/S03-PILOT-I18N-FIX/r01');
const frozen = 'data/curation/patches/S03-PILOT/r02/frozen_inputs';
const staging = 'staging/S03-PILOT-REAL-R03';
const read = file => JSON.parse(fs.readFileSync(path.join(root, file)));
const bundle = read(staging + '/bundle.json');
const card = read('data/curation/tasks.json').tasks.find(t => t.task_id === 'S03-PILOT-I18N-FIX-R01');
const results = { task_id: card.task_id, revision: 'r01', checks: [], objects: [], fixtures: [], responsive: [],
  page_errors: [], console_errors: [], map_errors: [], local_http_errors: [], runtime_model: 'unresolved' };
const check = (name, details) => { results.checks.push({ name, status: 'PASS', details }); console.log('PASS', name); };
const digest = data => crypto.createHash('sha256').update(data).digest('hex');
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.geojson':'application/json', '.png':'image/png' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  if (url === '/favicon.ico') return res.writeHead(204).end();
  const relative = url === '/' ? 'index.html' : url.slice(1);
  const mapped = ['data/krakow_streets.geojson','data/krakow_landmarks.geojson'].includes(relative) ? frozen + '/' + relative : relative;
  const file = path.resolve(root, mapped);
  if (!file.startsWith(root + path.sep)) return res.writeHead(403).end();
  res.setHeader('Content-Type', (types[path.extname(file)] || 'application/octet-stream') + '; charset=utf-8');
  fs.createReadStream(file).on('error', () => { results.local_http_errors.push(url); res.writeHead(404).end(); }).pipe(res);
});
async function run() {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({ channel:'msedge', headless:true });
    results.browser_version = browser.version();
    const page = await browser.newPage({ viewport:{ width:1440, height:1000 } });
    page.on('pageerror', e => results.page_errors.push(e.message));
    page.on('console', msg => { if (msg.type() === 'error') results.console_errors.push(msg.text()); });
    await page.goto(base, { waitUntil:'domcontentloaded' });
    await page.waitForFunction(() => window.krakowApp?.styleReady && window.krakowApp?.search && window.krakowApp.map.getSource('krakow-landmarks'), null, { timeout:60000 });
    await page.evaluate(() => window.krakowApp.map.on('error', e => { (window.__i18nMapErrors ||= []).push(String(e.error?.message || e.error)); }));
    const baseline = await page.evaluate(() => {
      const a = window.krakowApp;
      window.__i18nOriginal = { streets:structuredClone(a.streetsData), landmarks:structuredClone(a.landmarksData) };
      return { streets:a.streetsData.features.length, landmarks:a.landmarksData.features.length, webgl:!!a.map.getCanvas().getContext('webgl2') };
    });
    assert.deepEqual(baseline, { streets:2763, landmarks:150, webgl:true });
    check('Exact full frozen base and real WebGL2', baseline);
    const projections = {};
    results.staging_http = {};
    for (const c of ['streets','landmarks']) {
      const file = staging + '/krakow_' + c + '.geojson';
      const bytes = await (await page.request.get(base + '/' + file)).body();
      assert.equal(digest(bytes), card.input_hashes[file]);
      assert.ok(bytes.equals(fs.readFileSync(path.join(root, file))));
      projections[c] = JSON.parse(bytes);
      results.staging_http[c] = { sha256:digest(bytes), bytes:bytes.length, features:projections[c].features.length };
      assert.equal(projections[c].features.length, 12);
      assert.ok(projections[c].features.every(f => !Object.hasOwn(f.properties, 'category')));
    }
    check('Exact real staging HTTP bytes, 24 categories absent', results.staging_http);
    const overlay = await page.evaluate(({ bundle, projections }) => {
      const a = window.krakowApp, R = window.CracoscopeRender;
      let replaced = 0, unchanged = 0;
      for (const c of ['streets','landmarks']) {
        const data = c === 'streets' ? a.streetsData : a.landmarksData;
        const map = new Map(projections[c].features.map(f => [f.properties.id, f]));
        data.features = data.features.map(f => {
          if (!map.has(f.properties.id)) { unchanged++; return f; }
          const next = map.get(f.properties.id); map.delete(f.properties.id); replaced++;
          if (next.geometry.type !== f.geometry.type || JSON.stringify(next.geometry.coordinates) !== JSON.stringify(f.geometry.coordinates)) throw Error('Geometry changed');
          return structuredClone(next);
        });
        if (map.size) throw Error('Missing baseline ref');
        const expected = new Map(projections[c].features.map(f => [f.properties.id, f]));
        for (let n = 0; n < data.features.length; n++) {
          const f = data.features[n], original = window.__i18nOriginal[c].features[n];
          if (JSON.stringify(f) !== JSON.stringify(expected.get(f.properties.id) || original)) throw Error('Overlay changed unrelated feature');
        }
        a.map.getSource('krakow-' + c).setData(data);
      }
      a.search.streets = [...a.streetsData.features, ...a.landmarksData.features];
      R.configureAdapter({ project:R.projectCanonicalProperties, reviewed:() => false, resolveEntity:key => {
        const e = bundle.registry.entities.find(e => e.entity_key === key);
        return e ? { id:e.legacy_refs[0].id, collection:e.legacy_refs[0].collection } : null;
      } });
      return { replaced, unchanged, search:a.search.streets.length };
    }, { bundle, projections });
    assert.deepEqual(overlay, { replaced:24, unchanged:2889, search:2913 });
    check('24 exact staging replacements over full base; 2889 unchanged', overlay);
    for (const width of [390,1440]) {
      await page.setViewportSize({ width, height:width === 390 ? 844 : 1000 });
      results.objects.push(...await page.evaluate(({ records, width }) => {
        const a = window.krakowApp, i = window.krakowI18n, rows = [];
        for (const r of records) {
          a.selectStreetById(r.legacy_id, r.collection); a.map.stop();
          const f = (r.collection === 'streets' ? a.streetsData : a.landmarksData).features.find(f => f.properties.id === r.legacy_id);
          const before = JSON.stringify(f.properties);
          for (const lang of ['pl','en','de']) {
            i.setLanguage(lang);
            const category = document.querySelector('#drawer-category');
            if (category.textContent !== '' || !category.classList.contains('hidden')) throw Error('Invented category: ' + r.record_ref + '/' + lang);
            if (document.querySelector('#drawer-name').textContent !== i.localize(f.properties.full_name)) throw Error('Name translation');
            if (document.querySelector('#drawer-year').textContent !== i.t('date_unknown')) throw Error('Unknown date lost');
            a.search.handleSearch(i.localize(f.properties.name));
            if (!a.search.results.includes(f)) throw Error('Search lost feature');
            rows.push({ width, lang, entity_key:r.entity_key, record_ref:r.record_ref, category:category.textContent, category_hidden:true,
              title:document.querySelector('#drawer-name').textContent, status:'PASS' });
          }
          if (before !== JSON.stringify(f.properties) || Object.hasOwn(f.properties,'category')) throw Error('Created category fact');
        }
        a.search.clearSearch(); return rows;
      }, { records:bundle.records, width }));
    }
    assert.equal(results.objects.length, 144);
    check('All 24 real pilot drawers, live PL/EN/DE switches, desktop/mobile', results.objects.length);
    results.fixtures = await page.evaluate(() => {
      const a = window.krakowApp, i = window.krakowI18n, rows = [];
      const categories = [...new Map(['streets','landmarks'].flatMap(c => window.__i18nOriginal[c].features)
        .filter(f => f.properties.category).map(f => [JSON.stringify(f.properties.category), f.properties.category])).values()];
      categories.push({ pl:'Kategoria kontrolna', en:'Control category', de:'Kontrollkategorie' });
      const missing = [undefined, null, '', { pl:null, en:null, de:null }];
      for (const category of [...categories, ...missing]) {
        const props = { id:'SYNTHETIC-I18N', name:'SYNTHETIC-I18N', ...(category === undefined ? {} : { category }) };
        const before = JSON.stringify(props);
        a.selectedStreetProps = props;
        for (const lang of ['pl','en','de','pl']) {
          i.setLanguage(lang);
          const el = document.querySelector('#drawer-category');
          const expected = i.localize(category, '');
          if (el.textContent !== expected || el.classList.contains('hidden') !== !expected) throw Error('Category fixture translation/visibility');
          if (before !== JSON.stringify(props)) throw Error('Fixture mutated');
          rows.push({ category:category ?? null, lang, expected, actual:el.textContent, hidden:el.classList.contains('hidden'), status:'PASS' });
        }
      }
      return rows;
    });
    check('All distinct base category values plus present/missing fixtures; switch hide/reveal', results.fixtures.length);
    results.counts = await page.evaluate(() => {
      const a = window.krakowApp, i = window.krakowI18n, rows = [], streets=a.streetsData, landmarks=a.landmarksData;
      const expected = {
        pl:['Obiekty w bazie: 2913 (ulice: 2763; osiedla i miejsca: 150)', 'Ulice w bazie: 2763', 'Obiekty w bazie: 2 (ulice: 1; osiedla i miejsca: 1)', 'Ulice w bazie: 0', 'Obiekty w bazie: 19\u00a0134 (ulice: 12\u00a0345; osiedla i miejsca: 6789)'],
        en:['Objects in database: 2,913 (streets: 2,763; estates and landmarks: 150)', 'Streets in database: 2,763', 'Objects in database: 2 (streets: 1; estates and landmarks: 1)', 'Streets in database: 0', 'Objects in database: 19,134 (streets: 12,345; estates and landmarks: 6,789)'],
        de:['Objekte in der Datenbank: 2.913 (Straßen: 2.763; Siedlungen und Orte: 150)', 'Straßen in der Datenbank: 2.763', 'Objekte in der Datenbank: 2 (Straßen: 1; Siedlungen und Orte: 1)', 'Straßen in der Datenbank: 0', 'Objekte in der Datenbank: 19.134 (Straßen: 12.345; Siedlungen und Orte: 6.789)']
      };
      try {
        for (const [index, [s,l]] of [[2763,150],[2763,0],[1,1],[0,0],[12345,6789]].entries()) {
          a.streetsData={ features:Array(s) }; a.landmarksData={ features:Array(l) };
          for (const lang of ['pl','en','de','pl']) {
            i.setLanguage(lang);
            const actual = document.querySelector('#streets-count-badge').textContent;
            if (actual !== expected[lang][index]) throw Error('Count locale ' + lang + ': ' + actual);
            rows.push({ lang, streets:s, landmarks:l, actual, status:'PASS' });
          }
        }
      } finally { a.streetsData=streets; a.landmarksData=landmarks; a.updateTotalStreetsCount(); }
      return rows;
    });
    check('Full badge and street-only badge: explicit locales, independent labels, zero/singular', results.counts);
    for (const width of [390,1280,1440,1600,1920]) {
      await page.setViewportSize({ width, height:width === 390 ? 844 : 1000 });
      for (const lang of ['pl','en','de']) {
        await page.evaluate(lang => { window.krakowI18n.setLanguage(lang); window.krakowApp.search.clearSearch(); document.querySelector('#close-drawer-btn').click(); }, lang);
        await page.locator('#search-input').fill('Mogilska');
        await page.locator('#search-results .search-item').filter({ hasText:'Mogilska' }).first().click();
        await page.waitForFunction(() => window.krakowApp.selectedStreetId === 'mogilska');
        await page.evaluate(() => { window.krakowApp.map.stop(); document.querySelector('#close-drawer-btn').click(); });
        const layout = await page.evaluate(() => {
          const box = selector => { const r = document.querySelector(selector).getBoundingClientRect(); return { x:r.x, y:r.y, right:r.right, bottom:r.bottom, width:r.width, height:r.height }; };
          return { input:box('#search-input'), filter:box('#landmark-group-filter'), controls:box('#map-layer-controls'), overflow:document.documentElement.scrollWidth > innerWidth, badge:document.querySelector('#streets-count-badge').textContent };
        });
        assert.equal(layout.overflow, false);
        assert.ok(layout.input.width >= (width === 390 ? 100 : 180));
        assert.ok(layout.filter.width >= 80 && layout.filter.right <= width);
        assert.ok(layout.input.bottom <= layout.controls.y || layout.input.right <= layout.controls.x || layout.controls.right <= layout.input.x);
        for (const group of ['parks','estates','bridges','all']) {
          await page.locator('#landmark-group-filter').selectOption(group);
          assert.deepEqual(await page.evaluate(() => window.krakowApp.map.getFilter('landmarks-labels')),
            group === 'all' ? ['has','landmark_group'] : ['==',['get','landmark_group'],group]);
        }
        results.responsive.push({ width, lang, status:'PASS', search:'Mogilska', selection:'mogilska', group_changes:4, ...layout });
        if ([390,1440].includes(width)) {
          await page.evaluate(() => { window.krakowApp.selectStreetById('mogilska','streets'); window.krakowApp.map.stop(); });
          await page.waitForFunction(() => {
            const r = document.querySelector('#street-drawer').getBoundingClientRect();
            return r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1;
          });
          await page.screenshot({ path:path.join(output, `drawer_${lang}_${width}.png`) });
        }
      }
    }
    check('15 real typed searches/selections, responsive layouts, 60 real group changes', results.responsive.length);
    results.rollback = await page.evaluate(() => {
      const a = window.krakowApp;
      a.streetsData=structuredClone(window.__i18nOriginal.streets); a.landmarksData=structuredClone(window.__i18nOriginal.landmarks);
      a.map.getSource('krakow-streets').setData(a.streetsData); a.map.getSource('krakow-landmarks').setData(a.landmarksData);
      a.search.streets=[...a.streetsData.features,...a.landmarksData.features];
      window.CracoscopeRender.configureAdapter({ project:p=>p, reviewed:()=>false, resolveEntity:()=>null });
      if (window.CracoscopeRender.resolveEntity('krk:001484') !== null) throw Error('Rollback resolver');
      for (const c of ['streets','landmarks']) {
        const actual = c === 'streets' ? a.streetsData : a.landmarksData;
        if (JSON.stringify(actual) !== JSON.stringify(window.__i18nOriginal[c])) throw Error('Rollback data');
        if (JSON.stringify(a.map.getSource('krakow-' + c)._data) !== JSON.stringify(actual)) throw Error('Rollback map');
      }
      return { streets:JSON.stringify(a.streetsData), landmarks:JSON.stringify(a.landmarksData), search:a.search.streets.length };
    });
    results.rollback = { search:results.rollback.search, streets_sha256:digest(results.rollback.streets), landmarks_sha256:digest(results.rollback.landmarks), status:'PASS' };
    await page.locator('#search-input').fill('Mogilska');
    await page.locator('#search-results .search-item').filter({ hasText:'Mogilska' }).first().click();
    await page.waitForFunction(() => window.krakowApp.selectedStreetId === 'mogilska');
    check('Exact data/map/search/adapter rollback and real selection', results.rollback);
    results.map_errors = await page.evaluate(() => window.__i18nMapErrors || []);
    for (const key of ['page_errors','console_errors','map_errors','local_http_errors']) assert.deepEqual(results[key], [], key);
    check('Zero page, console, map, local HTTP errors', true);
    results.status='PASS';
  } catch (e) { results.status='FAIL'; results.failure=e.stack; throw e; }
  finally {
    fs.writeFileSync(path.join(output,'browser_results.json'), JSON.stringify(results,null,2)+'\n');
    if (browser) await browser.close(); await new Promise(resolve => server.close(resolve));
  }
}
run().catch(e => { console.error(e); process.exitCode=1; });
