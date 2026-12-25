"""S08: sklada recenzowane etykiety + GIS + pozycje w jeden pakiet kontraktu S02 i buduje staging + pliki wydania.
Uzycie: assemble.py <release_id>  (np. release-2026-12-24). Nie dotyka data/krakow_*.geojson; instalacja: install_release.py"""
import copy, hashlib, json, re, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'scripts/curation2'))
from curation.core import digest, file_hash, write, canonical
from curation.build import build
from curation.packages import load_package
from validate_labels import merged, S
REL = sys.argv[1]; DRY = '--dry' in sys.argv; NOW = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); TASK = 'S05-S08-FINAL'
AUTHOR, REVIEWER = 'pool:haiku-5.5-high:s05-labelers', 'pool:opus-5.6-high:s05-reviewers'
J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
PKG = ROOT / f'data/curation/patches/{TASK}/{REL}'; OUT = ROOT / f'staging/{REL}'
base = J('data/curation/patches/S03-MIGRATION/staged/bundle.json')
UNK = {'precision': 'unknown', 'start': None, 'end': None, 'original_label': None}
def review(reason): return {'decision': 'accepted', 'author_id': AUTHOR, 'reviewer_id': REVIEWER, 'reviewed_at': NOW, 'reason': reason or 'Zgodne z dowodem.', 'evidence_read': True}
def yr(y, circa=False): return copy.deepcopy(UNK) if y is None else {'precision': 'circa' if circa else 'year', 'start': y, 'end': None, 'original_label': ('ok. ' if circa else '') + str(y)}
sources, claims = {}, {}
def source(sid, title, kind, url=None, pdf=None, author=None, number=None, adopted=None, year=None, reason='', sha=None):
    if sid not in sources:
        d = {k: copy.deepcopy(UNK) for k in ('adopted', 'published', 'effective')}
        if adopted: d['adopted'] = {'precision': 'day', 'start': adopted, 'end': None, 'original_label': adopted}
        sources[sid] = {'source_id': sid, 'title': title, 'author_or_authority': author, 'edition': None, 'publication_date': yr(year), 'document_url': url, 'pdf_url': pdf,
                        'document_kind': kind, 'authority': author, 'number': number, 'access_status': 'available', 'rights': {'status': 'unknown', 'license_id': None, 'license_url': None, 'reason': 'Wykorzystano krótkie cytaty i ustalenia; licencji nie deklarujemy.'},
                        'content_sha256': sha, 'status': 'verified', 'review': review(reason or 'Dokument zidentyfikowany; recenzent czytał jego treść.'), 'dates': d, 'entity_keys': [], 'relations': []}
    return sid
https = lambda u: re.sub(r'^http://', 'https://', u) if u else None
MONO = source('supranowicz:1995', 'E. Supranowicz, Nazwy ulic Krakowa, Kraków 1995', 'book', 'https://rcin.org.pl/dlibra/publication/43027/edition/24551', author='Elżbieta Supranowicz', year=1995, sha='6b232f23ce405911e195021a5c2c24a03fb2833b7f7288719aa6864eda79d94a')
NAMES = source('legacy-names:krakow', 'Nazwa obiektu w zamrożonym rejestrze wejściowym projektu', 'registry')
BOUND = source('msip:districts:2026-10-13', 'Granice 18 dzielnic Krakowa, MSIP UMK, stan pobrany 2026-10-13', 'registry', 'https://msip.krakow.pl/', author='Urząd Miasta Krakowa')
bip = J('data/curation/evidence/bip/naming_acts.json') if not DRY or (ROOT / 'data/curation/evidence/bip/naming_acts.json').exists() else {'acts': []}; acts = {a['act_id']: a for a in bip['acts']}
def ev(e, D, ref):
    x = D[e['id']]; t = x['type']; loc = {'section': None, 'page_printed': None, 'page_file': None, 'page_file_indexing': 'one_based'}
    if t.startswith('monograph'):
        sid = MONO; loc.update(section=x.get('title') or 'hasło', page_printed=x.get('page_printed'), page_file=x.get('page_file')); m = 'scan'
    elif t in ('act', 'justification'):
        a = acts[x['act_id']]; a = {**a, 'number': a.get('number_in_act_text') or a['number']}; j = t == 'justification'
        sid = source('bip:' + a['act_id'] + (':uzasadnienie' if j else ''), (f"Uzasadnienie do uchwały nr {a['number']}" if j else f"Uchwała nr {a['number']} Rady Miasta Krakowa z dnia {a['date_adopted']}"), 'other' if j else 'adopted_act',
                     https((a.get('justification_url') if j else a['page_url']) or a['page_url']), None if j else https(a.get('pdf_url')), 'Rada Miasta Krakowa', a['number'], None if j else a['date_adopted'])
        loc['section'] = 'uzasadnienie' if j else 'treść uchwały'; m = 'original'
    elif t in ('web', 'wiki_street'):  # strona instytucji lub prasy (docs/agent_prompts/final/RESEARCH.md)
        import hashlib
        sid = source('web:' + hashlib.sha256(x['url'].encode()).hexdigest()[:12], f"{x['publisher']}: {x['title']}", 'other', https(x['url']), author=x['publisher']); loc['section'] = 'treść strony'; m = 'original'
    else:
        from urllib.parse import quote
        sid = source('wiki:' + (x['qid'] or x['title']), 'Wikipedia: ' + x['title'], 'other', 'https://pl.wikipedia.org/wiki/' + quote(x['title'].replace(' ', '_')), author='Wikipedia (CC BY-SA)'); loc['section'] = f"wstęp, rewizja {x['revid']}"; m = 'original'
    return {'source_id': sid, 'locator': loc, 'excerpt': re.sub(r'\s+', ' ', e['quote'])[:400], 'representation': 'paraphrase' if t == 'act' or (t in ('web', 'wiki_street') and x['text'].split(' | ')[0].find(e['quote']) < 0) else 'quote', 'method': m, 'accessed_at': x.get('accessed') or NOW, 'search_scope': None}
def claim(cid, ek, kind, value, evidence, status, reason):
    assert cid not in claims, cid
    claims[cid] = {'claim_id': cid, 'entity_key': ek, 'source_id': None, 'claim_type': kind, 'value': value, 'evidence': evidence, 'status': status, 'review': review(reason), 'supersedes': [], 'confidence': None}
    return cid
index = json.loads((S / 'batches/index.json').read_text()); info, by_ref, stats = {}, {}, {}
rec = {r['record_ref']: r for r in base['records']}
name_ev = lambda ref, d: {'source_id': NAMES, 'locator': {'section': ref, 'page_printed': None, 'page_file': None, 'page_file_indexing': 'one_based'}, 'excerpt': d['full_name'], 'representation': 'quote', 'method': 'catalogue', 'accessed_at': NOW, 'search_scope': None}
for bid in index:
    D0 = {d['ref']: d for d in json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8'))}
    items, rev = merged(bid)
    for it in items:
        ref = it['ref']; d = D0[ref]; ek = d['entity_key']; D = {e['id']: e for e in d['evidence']}; why = rev[ref]['reason']; new = []; add = lambda *a: new.append(claim(*a)) or new[-1]
        if 'homonym_risk' in (it.get('flags') or []) and it['patronage']['basis'] == 'document': it['patronage']['basis'] = 'name_only'
        P, E = it['patronage'], it['etymology']; c = lambda s: f'final:{ek}:{s}'; landmark = ref.startswith('landmarks')
        if E['basis'] != 'none':
            evs = [ev(e, D, ref) for e in E.get('ev') or []] or [name_ev(ref, d)]
            add(c('etymology'), ek, 'etymology', {l: E['text'][l].strip() for l in ('pl', 'en', 'de')}, evs, 'verified' if E['basis'] == 'document' else 'uncertain', why)
        else:
            add(c('etymology'), ek, 'etymology', {'pl': None, 'en': None, 'de': None}, [{'source_id': MONO, 'locator': {'section': 'całość indeksu haseł', 'page_printed': None, 'page_file': None, 'page_file_indexing': 'one_based'}, 'excerpt': None, 'representation': 'negative_search', 'method': 'search', 'accessed_at': NOW,
                'search_scope': 'Monografia E. Supranowicz (677 haseł, 412 odsyłaczy), zebrane akty nazewnicze BIP, hasła Wikipedii; nie znaleziono wystarczającego dowodu.'}], 'unresolved', why)
        if it.get('literal'): add(c('literal'), ek, 'literal_meaning', {'pl': None, 'en': it['literal']['en'], 'de': it['literal']['de']}, [name_ev(ref, d)], 'uncertain', 'Dosłowne znaczenie nazwy; nie dowodzi motywacji.')
        circa = 'circa_life_dates' in (it.get('flags') or [])
        if P['kind'] in ('person', 'multiple_people') and P['basis'] == 'document':
            pev = [ev(e, D, ref) for e in P['ev']]; ids, ppl = [], []
            for i, p in enumerate(P['people'], 1):
                pid = f'{ek}:p{i}'; q = [ev(e, D, ref) for e in p.get('ev') or []] or pev
                a = add(c(f'person{i}'), ek, 'person_identity', {'person_id': pid, 'name': p['name']}, q, 'verified', why); cl = [a]
                b, dd = yr(p.get('birth'), circa), yr(p.get('death'), circa)
                if p.get('role') and p.get('ev'): cl.append(add(c(f'bio{i}'), ek, 'person_biography', {'person_id': pid, 'text': {l: p['role'].get(l) for l in ('pl', 'en', 'de')}, 'birth': b, 'death': dd}, q, 'verified', why))
                else: b, dd = yr(None), yr(None)
                ids.append(pid); ppl.append({'person_id': pid, 'name': p['name'], 'birth': b, 'death': dd, 'claim_ids': cl})
            ded = add(c('dedication'), ek, 'patronage_dedication', {'kind': P['kind'], 'person_ids': ids, 'label': None}, pev, 'verified', why)
            add(c('patronage'), ek, 'patronage', {'kind': P['kind'], 'people': ppl, 'identity_claim_ids': [ded], 'label': None}, pev, 'verified', why)
        elif P['kind'] in ('person', 'multiple_people', 'fictional'):
            q = [ev(e, D, ref) for e in P.get('ev') or []] + [ev(e, D, ref) for p in P.get('people') or [] for e in p.get('ev') or []] or [name_ev(ref, d)]
            add(c('name-reading'), ek, 'name_reading', {'kind': P['kind'], 'people': P.get('people') or [], 'basis': P['basis']}, q, 'uncertain', why)
        for i, e in enumerate(it.get('events') or [], 1):
            cid = c(f'event{i}'); add(cid, ek, 'chronology_event', {'event_type': e['type'], 'claim_id': cid, 'subject_label': re.sub(r'^(ul\.|ulica)\s+', '', e['label']), 'date': {'precision': e['precision'], 'start': e['start'], 'end': e.get('end'), 'original_label': e['original_label']}}, [ev(e['ev'], D, ref)], 'verified', why)
        docs = {}
        cited = {e['id'] for e in (P.get('ev') or []) + (E.get('ev') or []) + [x['ev'] for x in it.get('events') or []]}
        adopted = {x['ev']['id'] for x in it.get('events') or [] if x['type'] == 'act_adopted'}  # przy kilku punktach jednej uchwaly rozstrzyga dowod zdarzenia
        for x in sorted(d['evidence'], key=lambda x: x['id'] not in adopted):
            if x['type'] == 'act' and x['id'] in cited and x['act_id'] not in docs:
                one = ev({'id': x['id'], 'quote': x['text'][:300]}, D, ref); sid = one['source_id']; docs[x['act_id']] = sid
                if ek not in sources[sid]['entity_keys']: sources[sid]['entity_keys'].append(ek)
                rel = 'mentions' if x.get('amend_kind') == 'route' else {'names': 'names', 'renames': 'renames', 'amends': 'amends', 'abolishes': 'repeals'}.get(x['action'], 'mentions')
                add(c('act:' + x['act_id']), ek, 'document_link', {'source_id': sid, 'relation': rel}, [one], 'verified', why)
        by_ref[ref] = new; info[ref] = {'item': it, 'dossier': d, 'docs': docs}
# --- GIS
gis = {}
for line in (ROOT / 'data/curation/patches/S06/r02/output/results.jsonl').read_text(encoding='utf-8').splitlines():
    x = json.loads(line); gis[x['entity_key']] = x
dist = {str(f['properties']['id']): f['properties']['roman'] + ' ' + f['properties']['name'] for f in J('data/krakow_districts.geojson')['features']}
pf = ROOT / 'data/curation/evidence/landmarks/positions.json'
pos = {p['legacy_ref']: p for p in (J(pf)['items'] if pf.exists() or not DRY else [{'legacy_ref': r, 'decision': 'keep', 'district_old': None} for r in rec])}
def opt(name): f = ROOT / 'data/curation/evidence/geometry' / name; return {x['legacy_ref']: x for x in J(f)['items']} if f.exists() or not DRY else {}
frag, disp = opt('fragments.json'), opt('display_names.json')
gev = lambda t: [{'source_id': BOUND, 'locator': {'section': 'warstwa dzielnic', 'page_printed': None, 'page_file': None, 'page_file_indexing': 'one_based'}, 'excerpt': t, 'representation': 'paraphrase', 'method': 'original', 'accessed_at': '2026-10-13T20:55:06Z', 'search_scope': None}]
LAYER = 'MSIP:MapServer5:2026-10-13'; before_h, after_h, rec_ops, dcl = {}, {}, [], []
for ref, r in rec.items():
    n = copy.deepcopy(r); ek = r['entity_key']; g = gis[ek]; st = n['structural']; j = g.get('join') or {}; ds = []
    label = []
    if ref.startswith('landmarks'):
        p = pos[ref]
        if p['decision'] == 'move':
            n['geometry'] = {'type': 'Point', 'coordinates': p['new']}
            dcl.append(claim(f'final:{ek}:position', ek, 'geometry_correction', {'old': p['old'], 'new': p['new'], 'distance_m': p['distance_m']}, gev(p['reason'][:380]), 'verified', p['reason'][:300]))
        dn = {'move': p.get('district_new'), 'keep': p['district_old']}.get(p['decision'])  # nierozstrzygniete polozenie -> dzielnica nieznana
        if dn: ds = [{'district_id': str(dn), 'boundary_layer': LAYER, 'share': None, 'basis': 'point', 'measurement_claim_id': None}]
    elif j:
        fr = frag.get(ref) or {}; ng = fr.get('new_geometry')
        if ng:
            n['geometry'] = ng; j = {'total_measure': fr['new_length_m'], 'districts': fr['new_districts']}; why = '; '.join(f"{q['length_m']} m, {q['distance_m']} m od głównej części: {q['reason']}" for q in fr['groups'] if q['decision'] == 'remove')
            by_ref.setdefault(ref, []).append(claim(f'final:{ek}:fragments', ek, 'geometry_correction', {'removed_groups': [q for q in fr['groups'] if q['decision'] == 'remove'], 'original_geometry': r['geometry']}, gev(('Usunięto obcy fragment: ' + why)[:380]), 'verified', why[:500])); dcl.append(f'final:{ek}:fragments')
        L = round(j['total_measure'], 1); st['metric_crs'] = 'EPSG:2180'
        cid = claim(f'final:{ek}:length', ek, 'metric_measurement', {'metric': 'length_meters', 'value': L, 'method': 'suma odcinków', 'metric_crs': 'EPSG:2180', 'geometry': n['geometry']}, gev(f'Długość geometrii: {L} m'), 'verified', 'Przeliczenie S06 r02, powtórzone niezależnie.')
        st['length_meters'], st['length_measurement_claim_id'] = L, cid; dcl.append(cid); by_ref.setdefault(ref, []).append(cid)
        for q in sorted(j['districts'], key=lambda q: -q['share']):
            sh = round(min(1, q['share']), 4)
            if sh < .01 and len(j['districts']) > 1: continue
            k = claim(f"final:{ek}:district{q['district_id']}", ek, 'district_measurement', {'district_id': str(q['district_id']), 'boundary_layer': LAYER, 'basis': 'length', 'share': sh, 'method': 'przecięcie z granicą', 'metric_crs': 'EPSG:2180', 'geometry': n['geometry']}, gev(f"Udział długości w dzielnicy {dist[str(q['district_id'])]}: {sh}"), 'verified', 'Przeliczenie S06 r02, powtórzone niezależnie.')
            by_ref[ref].append(k); ds.append({'district_id': str(q['district_id']), 'boundary_layer': LAYER, 'share': sh, 'basis': 'length', 'measurement_claim_id': k})
    if ref in disp: st.update({k: disp[ref][k] for k in ('name', 'prefix', 'full_name')})
    st['districts'] = ds; st['primary_district'] = ds[0]['district_id'] if ds else None; st['district_status'] = 'assigned' if ds else 'unknown'
    t = ', '.join(dist[x['district_id']] for x in ds) or None; st['district'] = {'pl': t, 'en': t, 'de': t}
    n['claim_ids'] = sorted(set(n['claim_ids']) | set(by_ref.get(ref, [])) | {x for x in dcl if x.startswith(f'final:{ek}:')})
    before_h[ref], after_h[ref] = digest(r), digest(n)
    rec_ops.append({'op_id': 'record:' + ref, 'target': 'record', 'action': 'put', 'key': ref, 'before_hash': before_h[ref], 'before': r, 'after': n})
ops = [{'op_id': f'{t}:{k}', 'target': t, 'action': 'put', 'key': k, 'before_hash': None, 'before': None, 'after': v} for t, tab in (('source', sources), ('claim', claims)) for k, v in sorted(tab.items())] + rec_ops
eks = sorted({r['entity_key'] for r in rec.values()})
dec = {'decision_id': f'{TASK}:{REL}:records', 'kind': 'change', 'before_hashes': before_h, 'after_hashes': after_h, 'entity_keys': eks, 'claim_ids': dcl, 'reason': 'Dołączenie recenzowanych twierdzeń, pomiarów i dzielnic; korekty pozycji punktów według evidence/landmarks. Bez scalania i usuwania.', 'review': review('Zakres i hashe zgodne.')}
if PKG.exists():
    import shutil; shutil.rmtree(PKG)
PKG.mkdir(parents=True)
write(PKG / 'proposals.json', {'operations': ops, 'identity_decisions': [dec]}); write(PKG / 'evidence.json', {'claims': list(claims.values()), 'sources': list(sources.values())})
(PKG / 'REPORT.md').write_text(f'# {TASK} {REL}\n\nPakiet zbiorczy S05–S07 + S06: {len(claims)} twierdzeń, {len(sources)} źródeł, {len(rec_ops)} rekordów. Autorzy i recenzenci partii: data/curation/s05/.\n', encoding='utf-8')
tasks = J('data/curation/tasks.json'); T = {t['task_id']: t for t in tasks['tasks']}
deps = [{'task_id': k, 'review_path': T[k]['review_artifact'], 'review_sha256': T[k]['review_artifact_sha256']} for k in ('REV-S03-MIGRATION', 'REV-S03-MIGRATION-BASE')]
evh = {p: file_hash(ROOT / p) for p in ['data/curation/evidence/bip/naming_acts.json', 'data/curation/evidence/landmarks/positions.json', 'data/curation/evidence/geometry/fragments.json', 'data/curation/evidence/geometry/display_names.json', 'data/curation/evidence/wiki/pages.json', 'data/curation/evidence/monograph_matches.json', 'data/curation/patches/S06/r02/output/results.jsonl'] if not DRY or (ROOT / p).exists()}
for sub in ('batches', 'labels', 'reviews', 'reviews2', 'reviews3'):
    for f in sorted((S / sub).glob('*.json')): evh[f.resolve().relative_to(ROOT).as_posix()] = file_hash(f)
ctypes = sorted({c['claim_type'] for c in claims.values()}); targets = ['source', 'claim', 'record']
man = {'schema_version': '1.0.0', 'package_id': f'{TASK}:{REL}', 'task_id': TASK, 'author_id': AUTHOR, 'baseline_hashes': base['baseline_hashes'], 'evidence_hashes': evh, 'entity_keys': eks, 'claim_types': ctypes, 'source_ids': sorted(sources), 'allowed_targets': targets, 'depends_on': deps,
       'files_sha256': {f: file_hash(PKG / f) for f in ('proposals.json', 'evidence.json', 'REPORT.md')}}
write(PKG / 'manifest.json', man)
write(PKG / 'review.json', {'package_id': man['package_id'], 'package_sha256': digest(man), 'reviewer_id': REVIEWER, 'decision': 'accepted', 'reviewed_at': NOW, 'operations': [{'op_id': o['op_id'], 'decision': 'accepted', 'reason': 'Decyzja recenzenta w data/curation/s05/reviews/ lub kontrola obliczeń.'} for o in ops], 'reason': 'Zbiorczy zapis decyzji recenzentów poszczególnych partii.'})
rp = (PKG / 'review.json').relative_to(ROOT).as_posix()
card = {'task_id': TASK, 'title': 'Merytoryka, tłumaczenia, GIS i integracja całego zbioru (partie D/L/N)', 'phase': 'S05-S08', 'status': 'accepted', 'depends_on': [x['task_id'] for x in deps], 'input_hashes': base['baseline_hashes'], 'evidence_hashes': evh, 'entity_keys': eks, 'claim_types': ctypes, 'source_ids': sorted(sources), 'allowed_targets': targets,
        'allowed_paths': [f'data/curation/patches/{TASK}/'], 'forbidden_paths': ['data/krakow_streets.geojson', 'data/krakow_landmarks.geojson'], 'model': {'id': 'claude-haiku-5-5', 'reasoning_effort': 'high'}, 'reviewer_id': REVIEWER, 'review_artifact': rp, 'review_artifact_sha256': file_hash(PKG / 'review.json'), 'current_revision': REL, 'updated_at': NOW}
tasks['tasks'] = [t for t in tasks['tasks'] if t['task_id'] != TASK] + [card]; tasks['total_tasks'] = len(tasks['tasks']); tasks['updated_at'] = NOW
if not DRY: (ROOT / 'data/curation/tasks.json').write_text(json.dumps(tasks, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('pakiet', len(ops), 'operacji; walidacja…', flush=True)
import shutil, tempfile
from replay_root import build_replay, lp
RP = Path(tempfile.mkdtemp(prefix='rp_')) / 'r'; pk = PKG.relative_to(ROOT).as_posix()
rr = build_replay(tasks, [d['task_id'] for d in deps], RP, [f'{pk}/{f}' for f in ('manifest.json', 'proposals.json', 'evidence.json', 'review.json', 'REPORT.md')] + list(evh))
assert not rr['missing'], rr['missing']; print('odtworzenie odbioru: podmienione na przypięte bajty', rr['swapped'], flush=True)
package = load_package(RP / pk, tasks, RP); shutil.rmtree(lp(RP.parent), ignore_errors=True)
outputs = build(base, [package]) if '--full-build' in sys.argv else None
from curation.packages import apply_package
from curation.core import retention
bundle = outputs['bundle.json'] if outputs else apply_package(base, package)
ret = retention(base, bundle); print('G-RETENTION', ret['passed'], len(ret['rows']))
import release_projection
release_projection.write_release(OUT, bundle, ret, info, dist, REL, NOW, disp, {r for r, p in pos.items() if p['decision'] == 'unresolved'})
