"""Kontrola redakcyjna calego zbioru po recenzji (S07): wynik data/curation/s05/lint.json {ref: [batch, [uwagi]]}."""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import merged, S
META = re.compile(r'materia[łl]|dow[oó]d(?!z)\w*|brak informacji|nie ustalono|nie podaj|biogram|collected material|the material|evidence|not establish|biography was|Das Material|gesammelte|Beleg(e|en)? (nenn|enthalt)|Biografie (konnte|wurde)|monografi|według źród|Quelle nennt', re.I)
PLW = re.compile(r'\b(ul\.|ks\.|gen\.|prof\.|w r\.|oraz|który|która|ulicy|nazwa|został[ao]?)\b')
out = collections.defaultdict(lambda: [None, []]); C = collections.Counter(); n = 0; know = collections.Counter(); flags = collections.Counter()
for bid in json.loads((S / 'batches/index.json').read_text()):
    if not (S / f'reviews/{bid}.json').exists(): continue
    D = {d['ref']: d for d in json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8'))}
    for it in merged(bid)[0]:
        n += 1; r = it['ref']; d = D[r]; T = it['etymology'].get('text') or {}; P = it['patronage']; know[bid[0], it['etymology']['basis']] += 1; flags.update(it.get('flags') or [])
        def add(k, m=''): out[r][0] = bid; out[r][1].append(k + (': ' + str(m)[:160] if m else '')); C[k] += 1
        for l in ('pl', 'en', 'de'):
            m = META.search(T.get(l) or '')
            if m: add('meta_' + l, T[l])
        for l in ('en', 'de'):
            t = re.sub(r'[„“”"][^„“”"]*[“”"]', '', T.get(l) or ''); m = PLW.search(t)
            if m: add('polski_' + l, T[l][max(0, m.start() - 40):m.end() + 60])
        if '„' in (T.get('en') or ''): add('cudzyslow_en')
        if re.search('[»«]|(?<!\\w)"', ' '.join(str(x) for x in T.values())): add('cudzyslow_inny')
        seen = collections.Counter((e['ev']['id'], str(e['start'])[:4]) for e in it.get('events') or [] if e['type'] in ('act_adopted', 'name_assigned', 'name_changed') and e['ev']['id'][0] == 'B')
        if any(v > 1 for v in seen.values()): add('podwojne_zdarzenie')
        acts = [e for e in d['evidence'] if e['type'] == 'act' and e.get('action') in ('names', 'renames')]
        if acts and not any(e['ev']['id'][0] == 'B' for e in it.get('events') or []): add('akt_bez_zdarzenia', acts[0]['text'][:120])
        if it['etymology']['basis'] == 'none': add('bez_etymologii', d['full_name'])
        for p in P.get('people') or []:
            for l in ('en', 'de'):
                if (p.get('role') or {}).get(l) and PLW.search(p['role'][l]): add('polska_rola', p['role'][l])
            if len(p['name']) < 5 or p['name'].endswith(('ego', 'iej')): add('osoba_odmieniona', p['name'])
        if P['kind'] in ('person',) and not (P.get('people') or [{}])[0].get('birth') and any(e['type'] == 'wiki' and not e.get('disambiguation') and set((P['people'][0]['name']).lower().split()) == set(re.sub(r'\(.*', '', e['title']).lower().split()) for e in d['evidence']): add('biogram_niewykorzystany', P['people'][0]['name'])
(S / 'lint.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(n, dict(know)); print(C.most_common()); print(flags.most_common(25))
if len(sys.argv) > 1:
    for r, (b, u) in out.items():
        for x in u:
            if x.startswith(sys.argv[1]): print(b, r, x)
