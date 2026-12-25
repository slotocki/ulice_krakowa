"""Opens every object of a release in the real page and records what the visitor sees, per object.

python tests/release/ui_objects.py staging/<release>/data OUT.json
OUT: {collection:id: {text:{pl,en,de}, search:{pl,en,de}, link, selected, on_map, links_ok, problems[]}}
"""
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

from serve import server

RUN = r"""([lo, hi]) => {
  const app = krakowApp, R = CracoscopeRender, out = {};
  const all = [['streets', app.streetsData.features], ['landmarks', app.landmarksData.features]].flatMap(([c, fs]) => fs.map(f => [c, f])).slice(lo, hi);
  for (const [c, f] of all) out[c + ':' + f.properties.id] = { text: {}, search: {}, problems: [] };
  for (const lang of ['pl', 'en', 'de']) {
    krakowI18n.setLanguage(lang);
    for (const [c, f] of all) {
      const p = f.properties, r = out[c + ':' + p.id];
      try {
        app.renderStreetDrawer(p);
        const root = document.getElementById('drawer-content');
        r.text[lang] = root.innerText.replace(/\n{2,}/g, '\n').trim();
        if (/\bundefined\b|\[object Object\]|\bNaN\b/.test(r.text[lang])) r.problems.push(lang + ': raw value');
        r.links_ok = [...root.querySelectorAll('a')].every(a => /^https:\/\//.test(a.href));
        app.search.handleSearch(CracoscopeDrawer.objectName(p));
        r.search[lang] = app.search.results.findIndex(x => x.street === f);
      } catch (e) { r.problems.push(lang + ': ' + e.message); }
    }
  }
  krakowI18n.setLanguage('pl'); app.search.clearSearch();
  const b = app.borderData.features?.[0] || app.borderData, ring = b.geometry.coordinates.flat(b.geometry.type === 'Polygon' ? 1 : 2);
  const xs = ring.map(q => q[0]), ys = ring.map(q => q[1]), box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  for (const [c, f] of all) {
    const p = f.properties, r = out[c + ':' + p.id];
    app.selectStreetById(p.id, c); app.map.stop();
    r.selected = app.selectedStreetId === p.id && app.selectedCollection === c;
    r.link = new URL(location.href).search;
    const flat = f.geometry.coordinates.flat(Infinity);
    r.on_map = flat.length > 1 && flat.every((v, i) => i % 2 ? v >= box[1] - .002 && v <= box[3] + .002 : v >= box[0] - .002 && v <= box[2] + .002);
  }
  return out;
}"""

overlay, target = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
httpd = server(0, overlay, quiet=True)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    page = browser.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    page.set_default_timeout(600000)
    page.goto(f'http://127.0.0.1:{httpd.server_port}/index.html')
    page.wait_for_function('window.krakowApp?.search && krakowApp.map.getLayer("streets-labels")', timeout=60000)
    total = page.evaluate('krakowApp.streetsData.features.length + krakowApp.landmarksData.features.length')
    out = {}
    for lo in range(0, total, 300):
        out.update(page.evaluate(RUN, [lo, lo + 300]))
        print(len(out), '/', total, flush=True)
    browser.close()
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
bad = {k: v['problems'] for k, v in out.items() if v['problems']}
print('objects', len(out), 'problems', len(bad), 'not selected', sum(not v['selected'] for v in out.values()),
      'outside city', [k for k, v in out.items() if not v['on_map']][:20], 'not found by own name', [k for k, v in out.items() if min(v['search'].values()) < 0][:30],
      'bad links', sum(not v['links_ok'] for v in out.values()))
