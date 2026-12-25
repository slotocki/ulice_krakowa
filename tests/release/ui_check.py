"""Browser check of the map UI. Needs: pip install playwright, plus Edge or Chrome.

python tests/release/ui_check.py                       starts its own server with the fixture
python tests/release/ui_check.py http://localhost:8000/     checks a running site (e.g. the real release)
python tests/release/ui_check.py --overlay staging/<release>/data   starts its own server with that directory's files over data/
Options: --shots DIR saves screenshots, --channel chrome uses Chrome.
Exit code 1 when any check fails. WARN lines are data observations, not UI failures.
"""
import argparse
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

from serve import FIXTURE, server

LANGS = ('pl', 'en', 'de')
failures, warnings = [], []


def check(name, ok, detail=''):
    print(('ok    ' if ok else 'FAIL  ') + name + (f'  [{detail}]' if detail and not ok else ''))
    if not ok:
        failures.append(name)


def warn(text):
    print('WARN  ' + text)
    warnings.append(text)


# Runs inside the page: renders every record in every language and collects violations.
SWEEP = r"""() => {
  const app = krakowApp, R = CracoscopeRender, problems = [], rejected = {}, contract = {};
  const text = id => { const e = document.getElementById(id); return e.classList.contains('hidden') ? '' : e.textContent; };
  const note = (o, k, id) => { (o[k] ||= []).push(id); };
  const all = [...app.streetsData.features, ...app.landmarksData.features];
  const langs = ['pl', 'en', 'de'], start = krakowI18n.currentLang;
  for (const lang of langs) {
    krakowI18n.setLanguage(lang);
    for (const { properties: p } of all) {
      const bad = why => { if (problems.length < 40) problems.push(`${lang} ${p.id}: ${why}`); };
      try { app.renderStreetDrawer(p); } catch (e) { bad('exception ' + e.message); continue; }
      const root = document.getElementById('drawer-content'), shown = root.innerText;
      if (/\bundefined\b|\[object Object\]|\bNaN\b|\bnull\b/.test(shown)) bad('raw value: ' + shown.match(/.{0,20}(undefined|object Object|NaN|null).{0,20}/)[0]);
      const key = shown.match(/\b(cat|knowledge|event|relation|patron|patronage|about|group|etymology|search_hint)_[a-z_]+\b/);
      if (key) bad('untranslated key ' + key[0]);
      if (!text('drawer-name')) bad('no name');
      if (shown.includes(R.t('unreviewed_material')) !== (p.reviewed !== true)) bad('review banner');
      const chip = root.querySelector('.knowledge-chip');
      if (p.knowledge && chip?.dataset.knowledge !== p.knowledge) bad('knowledge chip');
      if (root.querySelectorAll('.patron-card').length !== (p.patrons || []).length) bad('patron cards');
      if (p.knowledge === 'unresolved' && !text('drawer-etymology').includes(R.t('etymology_unresolved'))) bad('unresolved message');
      if (p.knowledge !== 'unresolved' && p.etymology?.[lang] && !text('drawer-etymology').includes(p.etymology[lang].trim())) bad('etymology text');
      if ((p.patrons || []).some(x => x.basis !== 'document') && !root.querySelector('.patron-group[data-basis=name_only]')) bad('inferred patron not marked');
      for (const a of root.querySelectorAll('a')) if (!/^https:\/\//.test(a.href) || a.rel !== 'noopener noreferrer') bad('link ' + a.href);
      if (lang !== 'pl' || p.reviewed !== true) continue;
      const links = [...(p.sources || []).map(s => s.url), ...(p.resolution?.documents || []).flatMap(d => [d.url, d.pdf_url]),
        ...(p.patrons || []).flatMap(x => [x.image?.file_page_url, x.image?.license_url])];
      for (const u of links) if (u && !R.url(u)) note(rejected, 'link ' + String(u).slice(0, 45), p.id);
      for (const x of p.patrons || []) {
        if (x.wiki_url && !R.url(x.wiki_url, 'wiki')) note(rejected, 'wiki ' + String(x.wiki_url).slice(0, 45), p.id);
        if (x.image && !R.url(x.image.url, 'image')) note(rejected, 'image ' + String(x.image.url).slice(0, 45), p.id);
        if (!['document', 'name_only'].includes(x.basis)) note(contract, 'patrons[].basis ' + x.basis, p.id);
      }
      if (!['documented', 'name_only', 'unresolved'].includes(p.knowledge)) note(contract, 'knowledge ' + p.knowledge, p.id);
      if (R.t('cat_' + p.category_key) === 'cat_' + p.category_key) note(contract, 'category_key ' + String(p.category_key).slice(0, 30), p.id);
      if (p.knowledge !== 'unresolved' && !langs.every(l => p.etymology?.[l])) note(contract, 'etymology missing a language', p.id);
      if (p.knowledge === 'documented' && !(p.sources || []).length && !(p.resolution?.documents || []).length) note(contract, 'documented without a source', p.id);
      for (const e of p.chronology?.events || []) {
        if (R.t('event_' + e.event_type) === 'event_' + e.event_type) note(contract, 'event_type ' + String(e.event_type).slice(0, 30), p.id);
        if (R.dateOrder(e.date) === Infinity) note(contract, 'event without a usable date', p.id);
      }
      for (const old of ['patron', 'timeline', 'source', 'drk_1912']) if (p[old] !== undefined) note(contract, 'legacy field ' + old, p.id);
    }
  }
  krakowI18n.setLanguage(start);
  return { count: all.length, problems, rejected, contract };
}"""

SEARCH = r"""() => {
  const app = krakowApp, s = app.search, all = [...app.streetsData.features, ...app.landmarksData.features];
  const missed = [], out = { missed, times: [] }, step = Math.max(1, Math.floor(all.length / 150));
  const t0 = performance.now(); s.indexes = {}; s.index(); out.build = performance.now() - t0;
  const run = q => { const t = performance.now(); s.handleSearch(q); out.times.push(performance.now() - t); return s.results; };
  const has = (q, f) => run(q).some(r => r.street.properties.id === f.properties.id);
  all.forEach((f, i) => {
    if (i % step) return;
    const p = f.properties;
    if (!has(krakowI18n.localize(p.full_name), f)) missed.push('name ' + p.id);
    if (!has(krakowI18n.localize(p.name).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l').toUpperCase(), f)) missed.push('ascii ' + p.id);
  });
  const former = all.find(f => s.index().find(e => e.street === f).former.length);
  if (former) {
    const raw = s.index().find(e => e.street === former).former[0].raw;
    const row = run(raw).find(r => r.street === former);
    out.former = { raw, hint: row?.hint && CracoscopeRender.t(row.hint.key, row.hint.value) };
  }
  s.clearSearch();
  out.times.sort((a, b) => a - b); out.median = out.times[out.times.length >> 1]; out.max = out.times.at(-1);
  return out;
}"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('url', nargs='?')
    parser.add_argument('--overlay', type=Path, default=FIXTURE)
    parser.add_argument('--shots', type=Path)
    parser.add_argument('--channel', default='msedge')
    args = parser.parse_args()
    base = args.url
    if not base:
        httpd = server(0, args.overlay.resolve(), quiet=True)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{httpd.server_port}/'
    base = base if base.endswith('/') else base + '/'
    print('checking', base)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel=args.channel, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        context = browser.new_context(viewport={'width': 1440, 'height': 900})
        errors = []

        def watch(page):
            page.on('pageerror', lambda e: errors.append(f'pageerror {e}'))
            # Failed downloads are judged by origin below; a missing summary file is allowed by design.
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
            page.on('response', lambda r: errors.append(f'{r.status} {r.url}') if r.url.startswith(base) and r.status >= 400
                    and not r.url.endswith(('release_summary.json', 'favicon.ico')) else None)
            page.on('dialog', lambda d: (errors.append('dialog ' + d.message), d.dismiss()))

        def shot(page, name):
            if args.shots:
                args.shots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.shots / f'{name}.png'))

        def open_map(page, query=''):
            page.goto(base + 'index.html' + query)
            page.wait_for_function('window.krakowApp?.search && krakowApp.map.getLayer("streets-labels")', timeout=60000)

        page = context.new_page()
        watch(page)
        open_map(page)
        is_fixture = page.evaluate('!!krakowApp.streetsData.note')
        summary = page.evaluate("fetch('data/release_summary.json').then(r => r.ok ? r.json() : null)")

        # --- every record, every language
        sweep = page.evaluate(SWEEP)
        check(f"all {sweep['count']} records render in PL/EN/DE", not sweep['problems'], '; '.join(sweep['problems'][:8]))
        for group in ('rejected', 'contract'):
            for what, ids in sweep[group].items():
                if not (is_fixture and set(ids) == {'jana_matejki'}):
                    warn(f"{group}: {what}: {len(ids)} record(s), e.g. {', '.join(ids[:3])}")
        check('no fixture script executed', page.evaluate('window.__xss === undefined'))

        # --- search
        for lang in LANGS:
            page.evaluate('lang => krakowI18n.setLanguage(lang)', lang)
            result = page.evaluate(SEARCH)
            check(f'search finds sampled names ({lang})', len(result['missed']) <= (0 if is_fixture else 6), ', '.join(result['missed'][:8]))
            check(f"search is fast ({lang}): index {result['build']:.0f} ms, median {result['median']:.1f} ms, max {result['max']:.1f} ms",
                  result['median'] < 30 and result['build'] < 1500)
            if result.get('former'):
                check(f"former name hint ({lang}): {result['former']['hint']}", result['former']['raw'] in (result['former']['hint'] or ''))
        page.evaluate("krakowI18n.setLanguage('pl')")

        # --- typing, keyboard, open drawer and language switch
        first = page.evaluate("krakowApp.streetsData.features.find(f => f.properties.reviewed !== false).properties")
        page.fill('#search-input', page.evaluate("p => CracoscopeDrawer.objectName(p)", first))
        page.keyboard.press('Enter')
        page.wait_for_timeout(500)
        names = []
        for lang in LANGS:
            page.click('.language-picker-toggle')
            page.click(f'[data-language-option={lang}]')
            names.append((page.inner_text('#drawer-name'), page.input_value('#search-input'), page.inner_text('#drawer-year')))
            check(f'open drawer follows the language ({lang})', names[-1][0] == names[-1][1] != ''
                  and page.get_attribute('html', 'lang') == lang, str(names[-1]))
        page.evaluate("krakowI18n.setLanguage('pl')")

        # --- map click
        page.click('#close-drawer-btn')
        check('closed drawer leaves the tab order', page.evaluate("document.getElementById('street-drawer').inert"))
        target = page.evaluate("""() => { const f = krakowApp.streetsData.features[0], l = f.geometry.coordinates[0], i = l.length >> 1;
          const mid = [(l[i][0] + l[i-1][0]) / 2, (l[i][1] + l[i-1][1]) / 2];
          krakowApp.map.jumpTo({ center: mid, zoom: 17, pitch: 0 }); return mid; }""")
        page.wait_for_function("krakowApp.map.loaded() && krakowApp.map.queryRenderedFeatures({ layers: ['streets-base'] }).length", timeout=60000)
        point = page.evaluate("c => { const q = krakowApp.map.project(c), b = krakowApp.map.getCanvas().getBoundingClientRect(); return [q.x + b.x, q.y + b.y]; }", target)
        page.mouse.click(*point)
        page.wait_for_timeout(300)
        check('clicking a street opens its panel', bool(page.evaluate('krakowApp.selectedStreetId')) and not page.evaluate("document.getElementById('street-drawer').inert"))
        page.wait_for_timeout(2500)
        shot(page, 'desktop_click')

        # --- landmark label click and the group filter
        page.evaluate("krakowApp.map.stop() && krakowApp.map.jumpTo({ center: krakowApp.landmarksData.features[0].geometry.coordinates, zoom: 16, pitch: 0, bearing: 0 })")
        page.wait_for_function("krakowApp.map.loaded() && krakowApp.map.queryRenderedFeatures({ layers: ['landmarks-labels'] }).length", timeout=60000)
        page.evaluate("krakowApp.map.fire('click', { point: krakowApp.map.project(krakowApp.landmarksData.features[0].geometry.coordinates) })")
        check('clicking a landmark label opens its panel', page.evaluate('krakowApp.selectedCollection') == 'landmarks')
        page.select_option('#landmark-group-filter', 'parks', force=True)
        parks = page.evaluate("krakowApp.map.getFilter('landmarks-labels')")
        page.select_option('#landmark-group-filter', 'all', force=True)
        check('landmark group filter is applied and cleared', parks[-1] == 'parks' and page.evaluate("krakowApp.map.getFilter('landmarks-labels') == null"))

        # --- dark style rebuilds the layers and keeps the selection
        page.evaluate("() => { const s = document.getElementById('map-style-select'); s.value = 'dark'; s.dispatchEvent(new Event('change')); }")
        page.wait_for_function("krakowApp.styleReady && krakowApp.map.getLayer('landmarks-labels') && krakowApp.map.getFilter('landmarks-selected-marker').at(-1)[2] === krakowApp.selectedStreetId", timeout=60000)
        check('dark style keeps layers and selection', True)
        page.wait_for_timeout(2500)
        shot(page, 'desktop_dark')

        # --- about the data
        if summary:
            check('about button is offered', page.is_visible('#about-data-btn'))
            page.click('#about-data-btn')
            for lang in LANGS:
                page.evaluate('lang => krakowI18n.setLanguage(lang)', lang)
                body = page.inner_text('#about-data-dialog')
                check(f'about dialog lists three states ({lang})', all(page.evaluate('k => krakowI18n.t(k)', 'knowledge_' + k) in body for k in ('documented', 'name_only', 'unresolved'))
                      and not re.search(r'about_|undefined|NaN', body))
            page.evaluate("krakowI18n.setLanguage('pl')")
            shot(page, 'desktop_about')
            page.keyboard.press('Escape')
            check('Escape closes the about dialog', not page.evaluate("document.getElementById('about-data-dialog').open"))
        else:
            warn('data/release_summary.json is absent')
            check('about button stays hidden', page.is_hidden('#about-data-btn'))

        # --- deep links
        known = page.evaluate("krakowApp.streetsData.features.map(f => ({ id: f.properties.id, key: f.properties.entity_key, reviewed: f.properties.reviewed }))")
        open_map(page, f"?street={known[0]['id']}")
        page.wait_for_function('krakowApp.selectedStreetId')
        check('?street= opens the record', page.evaluate('krakowApp.selectedStreetId') == known[0]['id'])
        keyed = next((k for k in known if k['key']), None)
        if keyed:
            open_map(page, f"?entity={keyed['key']}")
            page.wait_for_function('krakowApp.selectedStreetId')
            check('?entity= opens the record', page.evaluate('krakowApp.selectedStreetProps.entity_key') == keyed['key'])

        # --- archive: all corpora, labels, link to the map and back
        page.goto(base + 'sources.html')
        page.wait_for_selector('.doc-tab-btn')
        docs = page.eval_on_selector_all('.doc-tab-btn', 'b => b.map(x => x.dataset.docId)')
        check('archive offers eight corpora', len(docs) == 8, str(docs))
        ids = {k['id'] for k in known} | set(page.evaluate("fetch('data/krakow_landmarks.geojson').then(r => r.json()).then(d => d.features.map(f => f.properties.id))"))
        lost = []
        for doc in docs:
            page.goto(f'{base}sources.html?doc={doc}')
            page.wait_for_selector('.parallel-row')
            label = page.inner_text('#doc-badge-container')
            check(f'{doc}: archival label shown', label == page.evaluate("krakowI18n.t('unreviewed_material')"))
            linked = page.eval_on_selector_all('.parallel-row', 'r => r.map(x => x.dataset.geoId).filter(Boolean)')
            lost += [i for i in linked if i not in ids]
        if lost and not is_fixture:
            warn(f'archive rows pointing to ids missing on the map: {len(lost)}, e.g. {lost[:4]}')
        page.goto(f'{base}sources.html?doc=drk_1880#florianska')
        page.wait_for_selector('.parallel-row')
        row = page.locator('.parallel-row[data-geo-id]:not([data-geo-id=""])').filter(has=page.locator('a'))
        link = next((row.nth(i) for i in range(row.count()) if row.nth(i).get_attribute('data-geo-id') in ids), None)
        if link:
            wanted = link.get_attribute('data-geo-id')
            link.locator('a').first.click()
            page.wait_for_function('window.krakowApp?.selectedStreetId', timeout=60000)
            check('archive row opens the map record', page.evaluate('krakowApp.selectedStreetId') == wanted)
            page.go_back()
            page.wait_for_selector('.parallel-row')
            check('browser back returns to the same corpus', 'doc=drk_1880' in page.url)
        page.goto(base + 'drk1912.html#row-1')
        page.wait_for_url('**/sources.html?doc=drk_1912*')

        # --- phone
        phone = browser.new_context(viewport={'width': 375, 'height': 667}, has_touch=True, is_mobile=True, device_scale_factor=2).new_page()
        watch(phone)
        open_map(phone)
        shot(phone, 'mobile_start')
        overflow = phone.evaluate(r"""() => { const out = [];
          for (const lang of ['pl', 'en', 'de']) { krakowI18n.setLanguage(lang);
            for (const f of [...krakowApp.streetsData.features, ...krakowApp.landmarksData.features].slice(0, 200)) {
              krakowApp.renderStreetDrawer(f.properties);
              const c = document.getElementById('drawer-content');
              if (c.scrollWidth > c.clientWidth + 1) out.push(lang + ' ' + f.properties.id + ' ' + c.scrollWidth); } }
          krakowI18n.setLanguage('pl'); return out; }""")
        check('phone: panel has no horizontal overflow', not overflow, ', '.join(overflow[:6]))
        phone.evaluate('id => krakowApp.selectStreetById(id)', known[0]['id'])
        phone.wait_for_timeout(2500)
        box = phone.locator('#street-drawer').bounding_box()
        check('phone: panel fits the screen', box['x'] >= 0 and box['x'] + box['width'] <= 376 and box['y'] > 100 and box['y'] + box['height'] <= 668, str(box))
        check('phone: page does not scroll sideways', phone.evaluate('document.documentElement.scrollWidth') <= 375)
        shot(phone, 'mobile_drawer')
        if summary:
            phone.tap('#close-drawer-btn')
            phone.wait_for_timeout(500)
            phone.locator('#about-data-btn').scroll_into_view_if_needed()
            phone.tap('#about-data-btn')
            box = phone.locator('#about-data-dialog').bounding_box()
            check('phone: about dialog fits', box['x'] >= 0 and box['x'] + box['width'] <= 375 and box['height'] <= 667, str(box))
            shot(phone, 'mobile_about')

        if is_fixture:
            fixture_checks(page, open_map, shot)
        check('no console errors', not errors, ' | '.join(errors[:6]))
        browser.close()

    print(f'\n{len(failures)} failed, {len(warnings)} warnings')
    return 1 if failures else 0


def fixture_checks(page, open_map, shot):
    """Exact wording for the states built by make_fixture.py."""
    open_map(page)

    def show(key, lang='pl', collection='streets'):
        page.evaluate('([k, l, c]) => { krakowI18n.setLanguage(l); krakowApp.selectStreetById(k, c); }', [key, lang, collection])
        return page.inner_text('#drawer-content')

    def expect(key, wanted, lang='pl', collection='streets', absent=()):
        body = show(key, lang, collection).lower()
        missing = [w for w in wanted if w.lower() not in body] + ['NOT ' + w for w in absent if w.lower() in body]
        check(f'{key} ({lang})', not missing, str(missing))

    expect('florianska', ['Potwierdzone w źródle', 'Nazwa poświadczona w 1363 r.', 'XIII w.', '1880–1885', 'patrona tylko pośrednio', 's. 43', 'I Stare Miasto'], absent=['Materiał odziedziczony'])
    expect('florianska', ['13th century', "St Florian's Street", 'p. 43 (entry: Floriańska)', 'Name attested in 1363'], 'en')
    expect('florianska', ['13. Jahrhundert', 'Florianstraße', 'S. 43 (Stichwort: Floriańska)', 'Name 1363 belegt'], 'de')
    order = page.eval_on_selector_all('.timeline-item strong', 'e => e.map(x => x.textContent)')
    check('timeline is sorted by date', order == ['13. Jahrhundert', '1363', '1880–1885'], str(order))
    expect('augustianska', ['ok. 1385', 'XVI–XVII w.'])
    expect('augustianska', ['c. 1385', '16th–17th centuries'], 'en')
    expect('augustianska', ['um 1385', '16.–17. Jahrhundert'], 'de')
    expect('dietla', ['Nazwa z 1880 r.', 'Patron nazwy', '1804 – 1878', 'Autor testowy', 'CC BY-SA 4.0', 'plik w Wikimedia Commons', 'nie jest dowodem'])
    shot(page, 'desktop_person')
    expect('lema', ['Uchwała nr LXXV/1051/09 z dnia 12 czerwca 2009 r.', 'nadaje nazwę', 'Otwórz w BIP', 'PDF'])
    expect('lema', ['Resolution No. LXXV/1051/09 of 12 June 2009'], 'en')
    expect('lema', ['Beschluss Nr. LXXV/1051/09 vom 12. Juni 2009'], 'de')
    check('act and its source entry are merged', page.locator('.source-item').count() == 2)
    expect('slowackiego', ['V Krowodrza', 'także: I Stare Miasto, IV Prądnik Biały', 'Nazwa z 1912 r.'])
    expect('kwiatowa', ['Odczytane z samej nazwy', 'Data nadania nieustalona', 'Przyroda'], absent=['Dosłowne znaczenie'])
    expect('kwiatowa', ['Flower Street', 'Naming date unknown', 'Nature'], 'en')
    expect('zwirki_i_wigury', ['Patroni nazwy', 'ok. 1895 – 1932', 'zm. 1932', 'Nie znaleźliśmy biogramu', 's. 201–202'], absent=['ok. 1932'])
    expect('tadeusza_rogalskiego', ['Prawdopodobny patron (z brzmienia nazwy)', 'To samo nazwisko'])
    shot(page, 'desktop_inferred')
    expect('pana_tadeusza', ['Prawdopodobny patron', 'Postać fikcyjna'])
    expect('rozrywka', ['Pochodzenie nieustalone', 'Nie wiemy jeszcze'])
    page.wait_for_timeout(2000)
    shot(page, 'desktop_unresolved')
    expect('most_debnicki', ['Miejsce: Most Dębnicki'])
    page.click('#drawer-alternatives button')
    check('the other representation can be opened', page.evaluate('krakowApp.selectedCollection') == 'landmarks')
    expect('most_wandy', ['Pochodzenie nieustalone'], collection='landmarks')
    expect('szewska', ['Materiał odziedziczony', 'Data nadania nieustalona'], absent=['Patron nazwy'])
    show('jana_matejki', 'en')
    check('hostile strings stay text', page.evaluate('window.__xss === undefined') and page.locator('#street-drawer img, #street-drawer script').count() == 0
          and '<img src=x' in page.inner_text('#drawer-name'))
    check('hostile links are dropped', page.locator('#drawer-content a').count() == 0)

    page.evaluate("krakowI18n.setLanguage('pl')")
    for query, first, hint in (('ul. Floriańska', 'florianska', None), ('sancti stanislai', 'augustianska', 'd. Platea sancti Stanislai'), ('juliusz słow', 'slowackiego', 'patron: Juliusz Słowacki'),
                               ('dietl józef', 'dietla', None), ('klasztoru', 'augustianska', 'wzmianka w opisie pochodzenia'), ('bulwar', 'bulwar_czerwienski', None), ('<img', 'jana_matejki', None)):
        page.fill('#search-input', query)
        got = page.evaluate('krakowApp.search.results.map(r => [r.street.properties.id, r.hint && krakowI18n.t(r.hint.key, r.hint.value)])')
        check(f'search "{query}"', bool(got) and got[0][0] == first and got[0][1] == hint, str(got[:3]))
    page.evaluate("krakowI18n.setLanguage('en')")
    page.fill('#search-input', 'flower')
    shot(page, 'desktop_search')
    check('search by literal meaning (en)', page.evaluate("krakowApp.search.results[0]?.street.properties.id") == 'kwiatowa')


if __name__ == '__main__':
    sys.exit(main())
