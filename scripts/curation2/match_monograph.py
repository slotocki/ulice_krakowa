"""Kandydaci: encja -> haslo monografii Supranowicz (1995). Rozstrzyga badacz i recenzent, nie skrypt."""
import json, re, difflib, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
STOP = {'ks','ksiedza','gen','generala','marszalka','sw','swietego','swietej','bp','biskupa','kard','kardynala','plk','pulkownika','rtm','mjr','majora','kpt','kapitana','dr','doktora','prof','profesora','im','hr','o','ojca','brata','por','porucznika','i'}
ROM = {}
def norm(s):
    s = s.lower().replace('ł', 'l')
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
def toks(s): return [t for t in re.findall(r'[a-z0-9]+', norm(s)) if t not in STOP]
idx = J('data/curation/patches/S04-C/r03/corrected_source_heading_index.json')
TYPE = {'ulica':'ulica','plac':'plac','aleja':'aleja','rynek':'rynek','rondo':'rondo','zaulek':'ulica'}
heads = []
for x in idx:
    h = x['heading_ocr']; name, _, typ = h.rpartition(',')
    if not name: name, typ = h, ''
    heads.append({'id': x['occurrence_id'], 'kind': x['kind'], 'name': name.strip(), 'type': TYPE.get(re.sub(r'[^a-z]', '', norm(typ)), norm(typ).strip()),
                  'toks': toks(name), 'joined': ''.join(sorted(toks(name))), 'compact': re.sub(r'[^a-z0-9]', '', norm(name))})
pl = lambda v: v.get('pl') if isinstance(v, dict) else v
out = {}
for c in ('streets', 'landmarks'):
    for f in J(f'data/krakow_{c}.geojson')['features']:
        p = f['properties']; name, prefix = pl(p['name']), pl(p['prefix']); t = toks(name)
        if c == 'landmarks': t = [x for x in t if x not in ('osiedle','park','bulwar','most','kladka','planty','las')]
        if not t: continue
        comp = re.sub(r'[^a-z0-9]', '', norm(name)); sj = ''.join(sorted(t)); res = []
        for h in heads:
            if not h['toks']: continue
            r = 0
            if h['joined'] == sj or h['compact'] == comp: r = 1.0
            elif len(sj) > 4 and abs(len(sj) - len(h['joined'])) <= 2:
                q = difflib.SequenceMatcher(None, sj, h['joined'], autojunk=False)
                if q.real_quick_ratio() > .88 and q.ratio() >= .93: r = q.ratio()
            if not r and len(t) >= 2 and len(h['toks']) >= 2:
                a, b = set(t), set(h['toks'])
                hit = sum(1 for x in a if any(x == y or (len(x) > 5 and difflib.SequenceMatcher(None, x, y).ratio() > .87) for y in b))
                if hit >= 2 and hit >= min(len(a), len(b)): r = .9
            if not r and len(t) >= 2 and len(h['toks']) == 1 and h['toks'][0] == t[-1] and len(t[-1]) > 4: r = .6
            if not r and len(t) == 1 and len(h['toks']) >= 2 and h['toks'][0] == t[0] and len(t[0]) > 4: r = .6
            if r:
                same = h['type'] in (norm(prefix), '') or c == 'landmarks'
                res.append((round(r - (0 if same else .15), 3), h['id'], h['kind'], h['name'] + ', ' + h['type']))
        res.sort(reverse=True)
        if res: out[f'{c}:{p["id"]}'] = res[:4]
(ROOT / 'data/curation/evidence/monograph_matches.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
mains = {h['id']: h for h in heads if h['kind'] == 'main'}
used = {r[1] for v in out.values() for r in v if r[0] >= .85}
print(len(out), 'main>=.85:', sum(any(r[2] == 'main' and r[0] >= .85 for r in v) for v in out.values()), 'unused mains', len(set(mains) - used))
print([mains[i]['name'] for i in mains if i not in used])
print([(k, v[0]) for k, v in out.items() if v[0][0] < 1][:60])
