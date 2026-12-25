"""Publiczna projekcja wydania z przyjetego bundle: male GeoJSON-y, zrodla, mapa zgodnosci, podsumowanie, manifest."""
import json, re, shutil, sys
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'scripts'))
from curation.core import digest, file_hash, write, current_public_claims
PREF = {'ulica': ('{} Street', '{}-Straße'), 'aleja': ('{} Avenue', '{}-Allee'), 'plac': ('{} Square', '{}-Platz'), 'rondo': ('{} Roundabout', 'Kreisverkehr {}'), 'rynek': ('Rynek {}', 'Rynek {}')}
SPECIAL = {'streets:glowna': ('Main Avenue (aleja główna)', 'Hauptallee (aleja główna)'), 'streets:glowny': ('Main Market Square (Rynek Główny)', 'Hauptmarkt (Rynek Główny)')}
# obiekty zdjete z mapy decyzja wlasciciela: rekord zostaje w rejestrze, nie trafia do plikow publicznych
REMOVED = {x['ref']: x for x in json.loads((ROOT / 'data/curation/owner_removals.json').read_text(encoding='utf-8'))['items']}
def compact(v): return json.dumps(v, ensure_ascii=False, separators=(',', ':')) + '\n'
BORDER = set(json.loads((ROOT / 'data/curation/evidence/geometry/border_records.json').read_text(encoding='utf-8'))['items']) - {'streets:do_zamku'}  # 1 m geometrii pod Wawelem, nie przy granicy (audyt S08-AUDIT-B008)
# tytuly hasel: oczywiste bledy OCR (zapis wydrukowany sprawdzony z nazwa ulicy); dawna pisownia monografii zostaje
OCR_TITLES = {'Węglowa': 'Węgłowa', 'sw. ': 'św. ', 'Daj wór': 'Dajwór', 'C zarnowiej ska': 'Czarnowiejska', 'E stery': 'Estery', 'O rawska': 'Orawska', 'Niep ołom ska': 'Niepołomska', '1 {lica': 'ulica', 'Czackiego · Tadeusza': 'Czackiego Tadeusza', 'Sawiekiego': 'Sawickiego', 'Kazimierża': 'Kazimierza', 'Sląsk': 'Śląsk', 'Soltyka': 'Sołtyka', 'Wodociagowa': 'Wodociągowa', 'Bronislawy': 'Bronisławy', 'Swiętokrzyska': 'Świętokrzyska', 'Bronowieka': 'Bronowicka', 'Wadowieka': 'Wadowicka', 'Blonie-': 'Błonie-'}
MON = {'stycznia': ('January', 'Januar'), 'lutego': ('February', 'Februar'), 'marca': ('March', 'März'), 'kwietnia': ('April', 'April'), 'maja': ('May', 'Mai'), 'czerwca': ('June', 'Juni'), 'lipca': ('July', 'Juli'), 'sierpnia': ('August', 'August'), 'września': ('September', 'September'), 'października': ('October', 'Oktober'), 'listopada': ('November', 'November'), 'grudnia': ('December', 'Dezember')}
# opisy stron: dopiski badacza zamiast tytulu, slowa do przetlumaczenia, zla tabela (audyt cyklu 5)
WEB_NAMES = {
    'Głos - Tygodnik Nowohucki: Głos - Tygodnik Nowohucki (artykuł o Łuczanowicach)': ('Głos – Tygodnik Nowohucki: artykuł o Łuczanowicach', 'Głos – Tygodnik Nowohucki: article on Łuczanowice', 'Głos – Tygodnik Nowohucki: Artikel über Łuczanowice'),
    'M.J. Minakowska, Wielka genealogia (za PSB t. 16 s. 172): Henryk Kułakowski': ('M.J. Minakowska, Wielka genealogia (za PSB t. 16, s. 172): Henryk Kułakowski', 'M.J. Minakowska, Wielka genealogia (after PSB vol. 16, p. 172): Henryk Kułakowski', 'M.J. Minakowska, Wielka genealogia (nach PSB Bd. 16, S. 172): Henryk Kułakowski'),
    'Rada Dzielnicy IX (kopia w Internet Archive): Patroni ulic naszej dzielnicy – Ernest Solvay': ('Rada Dzielnicy IX (kopia w Internet Archive): Patroni ulic naszej dzielnicy – Ernest Solvay', 'Rada Dzielnicy IX (copy in the Internet Archive): Patroni ulic naszej dzielnicy – Ernest Solvay', 'Rada Dzielnicy IX (Kopie im Internet Archive): Patroni ulic naszej dzielnicy – Ernest Solvay'),
    'Główny Urząd Geodezji i Kartografii: Usługa lokalizacji adresów, ulica Krakowiaków w Kryspinowie': ('Główny Urząd Geodezji i Kartografii: usługa lokalizacji adresów, ulica Krakowiaków w Kryspinowie', 'Główny Urząd Geodezji i Kartografii: address lookup service, ulica Krakowiaków in Kryspinów', 'Główny Urząd Geodezji i Kartografii: Adressdienst, ulica Krakowiaków in Kryspinów'),
    'Francesco Golinelli, Uniwersytet Gdański: Duchowni jako patroni ulic Krakowa i Bolonii, Język – Szkoła – Religia 7/2 (2012), tabela 1.1, s. 32': ('Francesco Golinelli, Duchowni jako patroni ulic Krakowa i Bolonii, „Język – Szkoła – Religia” 7/2 (2012), s. 28–44',) * 3}
def source_name(t):
    if t in WEB_NAMES: return dict(zip(('pl', 'en', 'de'), WEB_NAMES[t]))
    m = re.match(r'Rada Miasta Krakowa(?: \(BIP\))?: Uchwała nr (\S+) (?:Rady Miasta Krakowa )?z (\d+) (\w+) (\d{4}) r\.', t)
    if m: n, d, mo, y = m.groups(); return {'pl': f'Uchwała nr {n} z dnia {d} {mo} {y} r.', 'en': f'Resolution No. {n} of {d} {MON[mo][0]} {y}', 'de': f'Beschluss Nr. {n} vom {d}. {MON[mo][1]} {y}'}
    m = re.match(r'Uzasadnienie (?:do|projektu) uchwały (?:nr )?(.+)$', t)
    return {'pl': t, 'en': f'Explanatory statement to resolution no. {m[1]}', 'de': f'Begründung zum Beschluss Nr. {m[1]}'} if m else t
def title(s):
    for a, b in OCR_TITLES.items(): s = s.replace(a, b)
    return s
DISPLAY, UNPLACED, PUBLIC_FLAGS = set(), set(), {'homonym_risk', 'no_biography', 'circa_life_dates', 'name_abolished'}
_h = ROOT / 'data/curation/s05/headers.json'; HEADERS = json.loads(_h.read_text(encoding='utf-8')) if _h.exists() else {}; MISSING = set()
def names(ref, st):
    pl = st['name']['pl']; pre = st['prefix']['pl']; full = st['full_name']['pl']
    if ref.startswith('landmarks') or ref in DISPLAY: return {k: {l: st[k][l] or st[k]['pl'] for l in ('pl', 'en', 'de')} for k in ('name', 'prefix', 'full_name')}
    pl = pl[:1].upper() + pl[1:]  # „generała Jana…” w tytule EN/DE od wielkiej litery
    en, de = SPECIAL.get(ref) or tuple(x.format(pl) for x in PREF.get(pre, ('{}', '{}'))) if ref in SPECIAL or pre in PREF else (full, full)
    pe, pd = {'ulica': ('street', 'Straße'), 'aleja': ('avenue', 'Allee'), 'plac': ('square', 'Platz'), 'rondo': ('roundabout', 'Kreisverkehr'), 'rynek': ('market square', 'Marktplatz')}.get(pre, (pre, pre))
    return {'name': {'pl': pl, 'en': pl, 'de': pl}, 'prefix': {'pl': pre, 'en': pe, 'de': pd}, 'full_name': {'pl': full, 'en': en, 'de': de}}
def feature(r, claims, sources, x, images):
    ref, ek = r['record_ref'], r['entity_key']; st = r['structural']; it, d = x['item'], x['dossier']; pub = {c['claim_id'].split(':')[-1]: c for c in current_public_claims(claims, r['claim_ids'])}
    p = {'id': r['legacy_id'], 'entity_key': ek, 'is_landmark': r['is_landmark'], 'landmark_group': r['landmark_group'], **names(ref, st), 'district': st['district'],
         'districts': [{'id': q['district_id'], 'share': q['share']} for q in st['districts']], 'primary_district': st['primary_district'], 'district_status': st['district_status'],
         'length_meters': round(st['length_meters']) if st['length_meters'] is not None else None, 'category_key': it['category'], 'patronage_kind': it['patronage']['kind'], 'flags': sorted((set(it.get('flags') or []) & PUBLIC_FLAGS) - (set() if it['patronage']['kind'] in ('person', 'multiple_people', 'unknown') else {'homonym_risk'})) + (['position_unverified'] if ref in UNPLACED else []) + (['border_fragment'] if ref in BORDER else ['short_fragment'] if not r['is_landmark'] and (st['length_meters'] or 99) < 15 else []), 'reviewed': True}
    e = claims[f'final:{ek}:etymology']
    p['knowledge'] = {'verified': 'documented', 'uncertain': 'name_only'}.get(e['status'], 'unresolved')
    if p['knowledge'] == 'unresolved' and p['category_key'] in ('local_place', 'nature', 'remote_place'): p['category_key'] = 'other'  # temat bez ustalonego pochodzenia bylby domyslem
    if e['status'] != 'unresolved': p['etymology'] = e['value']; p['etymology_basis'] = 'document' if e['status'] == 'verified' else 'name_only'
    if 'literal' in pub: p['literal_meaning'] = pub['literal']['value']
    W = {q['id']: q for q in d['evidence'] if q['type'] == 'wiki'}; P = it['patronage']; p['patrons'] = []
    if P['kind'] in ('person', 'multiple_people', 'fictional'):
        for q in P.get('people') or []:
            w = W.get(q.get('wiki') or ''); role = q.get('role') or {}
            qt = ' '.join(z['quote'] for z in q.get('ev') or []); ca = lambda y: bool(y and re.search(r'((?<!\w)(?:ok\.|około|ca\.?|zapewne|prawdopodobnie|przypuszczalnie|między|przed|po)|\?)\s*(?:w |w r\. |r\. |rok(?:u|iem) |\d{1,2} [a-ząćęłńóśźż]+ )?' + str(y) + r'(?!\d)|(?<!\d)' + str(y) + r'\s*\(?\?', qt))
            p['patrons'].append({'birth_circa': ca(q.get('birth')) or ref in ('streets:krolowej_jadwigi', 'streets:boleslawa_chrobrego'), 'death_circa': ca(q.get('death')) and ref != 'streets:aleksandra_prystora', 'name': q['name'], 'role': {l: role.get(l) for l in ('pl', 'en', 'de')} if role.get('pl') else None, 'birth_year': q.get('birth'), 'death_year': q.get('death'),
                                 'wiki_url': sources[f"wiki:{w['qid'] or w['title']}"]['document_url'] if w and f"wiki:{w['qid'] or w['title']}" in sources else None, 'basis': P['basis'], 'image': images.get(w['title']) if w else None})
    ev = sorted((c for k, c in pub.items() if c['claim_type'] == 'chronology_event'), key=lambda c: (str(c['value']['date']['start'])[:4].zfill(4), c['claim_id']))
    naming = {c['value']['source_id'] for c in pub.values() if c['claim_type'] == 'document_link' and c['value']['relation'] in ('names', 'renames')}  # korekta przebiegu lub pisowni nie jest nadaniem nazwy
    ny = [int(str(c['value']['date']['start'])[:4]) for c in ev if c['value']['event_type'] in ('name_assigned', 'name_changed', 'act_adopted') and c['value']['date']['precision'] in ('year', 'day') and (c['value']['event_type'] != 'act_adopted' or c['evidence'][0]['source_id'] in naming) and same(c['value']['subject_label'], st['name']['pl'])]
    at = [c['value']['date']['start'] for c in ev if c['value']['event_type'] == 'name_attested' and c['value']['date']['precision'] == 'year']
    p['year'] = max(ny) if ny else None
    # rok w naglowku: decyzja recenzenta (headers.json), nie wzorzec; bez decyzji - tylko poswiadczenie nazwy obecnej
    h = HEADERS.get(ref); at = [c['value']['date']['start'] for c in ev if c['value']['event_type'] == 'name_attested' and c['value']['date']['precision'] == 'year' and same(c['value']['subject_label'], st['name']['pl'])]
    if h: p['year'] = h['year'] if h['kind'] in ('named', 'restored') else None; at = [h['year']] if h['kind'] == 'attested' else []; MISSING.discard(ref)
    elif ev: MISSING.add(ref)
    if h and h['kind'] != 'none': p['naming'] = {k: v for k, v in h.items() if k in ('kind', 'year', 'start', 'end') and v is not None}
    p['chronology'] = {'naming_year': p['year'], 'earliest_attestation_year': min(at) if at else None, 'events': [{'event_type': c['value']['event_type'], 'subject_label': c['value']['subject_label'], 'date': c['value']['date'], 'source_id': c['evidence'][0]['source_id']} for c in ev]}
    docs = []
    for c in pub.values():
        if c['claim_type'] == 'document_link':
            s = sources[c['value']['source_id']]; docs.append({'source_id': s['source_id'], 'relation': 'corrects' if c['value']['relation'] == 'renames' and (s['source_id'].endswith(':12120') or re.search('pisown', c['evidence'][0]['excerpt'] or '')) else 'mentions' if ref == 'streets:czwartakow' and c['value']['relation'] == 'renames' else c['value']['relation'], 'number': s['number'], 'date': s['dates']['adopted']['start'], 'url': s['document_url'], 'pdf_url': s['pdf_url']})
    p['resolution'] = {'has_resolution': any(q['relation'] in ('names', 'renames') for q in docs), 'documents': sorted(docs, key=lambda q: q['date'])}
    used = {}
    for c in pub.values():
        if c['claim_type'] in ('metric_measurement', 'district_measurement', 'geometry_correction'): continue
        for q in c['evidence']:
            if q['source_id'] != 'legacy-names:krakow': used.setdefault(q['source_id'], q['locator'])
    p['sources'] = [{'source_id': k, 'name': source_name(sources[k]['title']), 'url': sources[k]['document_url'], 'locator': ('s. ' + loc['page_printed'] + ' (hasło: ' + title(loc['section'] or '') + ')') if loc['page_printed'] else None} for k, loc in sorted(used.items(), key=lambda kv: (not kv[0].startswith('sup'), not kv[0].startswith('bip'), kv[0]))]
    # to samo zrodlo dwa razy (haslo i strona o tym samym adresie, akt i jego strona) = jeden wpis; przypisy osi czasu ida za nim
    first, keep = {q['url']: q['source_id'] for q in docs if q['url']}, {}; num = {q['number']: q['source_id'] for q in docs if q['number']}
    for q in p['sources']:
        m = re.match(r'Uchwała nr (\S+) ', q['name']['pl'] if isinstance(q['name'], dict) else '') if q['source_id'].startswith('web:') else None; u = unquote(q['url'] or '')
        keep[q['source_id']] = (num.get(m[1]) if m else None) or (first.setdefault(u, q['source_id']) if u and q['source_id'].startswith(('web:', 'wiki:')) else q['source_id'])
    if any(k != v for k, v in keep.items()):
        have = {q['source_id'] for q in p['sources']}; p['sources'] = [q for q in p['sources'] if keep[q['source_id']] == q['source_id'] or keep[q['source_id']] not in have]
        for e in p['chronology']['events']: e['source_id'] = keep.get(e['source_id'], e['source_id'])
    # maly plik mapy: brak tlumaczenia = forma polska (tak czyta je krakowI18n.localize), bez pol pochodnych i pustych
    for k in ('name', 'district', 'full_name'):
        v = p[k]; p[k] = {l: x for l, x in v.items() if x and (l == 'pl' or x != v['pl'])}
    for k in ('prefix', 'district_status', 'etymology_basis'): p.pop(k, None)
    if p['districts'] and p['districts'][0]['id'] == p['primary_district']: del p['primary_district']  # pierwsza dzielnica = glowna (sortowanie po udziale)
    if p.get('literal_meaning'): p['literal_meaning'] = {l: x for l, x in p['literal_meaning'].items() if x}
    p['chronology'] = {k: v for k, v in p['chronology'].items() if v not in (None, []) and k != 'naming_year'}
    for e in p['chronology'].get('events', []): e['date'] = {k: v for k, v in e['date'].items() if v is not None and not (k == 'original_label' and v in (str(e['date']['start']), f"r. {e['date']['start']}", f"{e['date']['start']} r.", f"w r. {e['date']['start']}"))}  # brzmienie zrodla tylko, gdy wnosi cos ponad date
    full = {q['source_id'] for q in docs if q['number'] and q['url']}
    p['sources'] = [{k: v for k, v in q.items() if v is not None and not (k in ('name', 'url') and q['source_id'] in full)} for q in p['sources']]  # numer i adres aktu sa w resolution.documents
    for q in p['patrons']:
        for k in [k for k, v in q.items() if v is None or (k.endswith('_circa') and not v)]: del q[k]
    if not p['is_landmark']: del p['is_landmark']  # ulica = brak pola; oszczednosc rozmiaru pliku mapy
    return {'type': 'Feature', 'id': r['legacy_id'], 'geometry': r['geometry'], 'properties': {k: v for k, v in p.items() if v not in (None, [], '') or k == 'year' or (k == 'landmark_group' and r['is_landmark'])}}
def toks(s):
    import unicodedata
    s = ''.join(c for c in unicodedata.normalize('NFKD', s.lower().replace('ł', 'l')) if not unicodedata.combining(c))
    return {t for t in re.findall(r'[a-z0-9]+', s) if t not in ('ulica', 'ul', 'plac', 'pl', 'aleja', 'al', 'rondo', 'im', 'ks', 'gen', 'sw')}
def same(label, name):
    a, b = toks(label), toks(name); long = lambda s: {t for t in s if len(t) > 2}
    if a == b: return True
    a, b = long(a), long(b)
    return bool(a and b) and (a <= b or b <= a) and max(a, key=len) in b
def write_release(out, bundle, ret, info, dist, rel, now, disp=(), unplaced=()):
    DISPLAY.update(disp); UNPLACED.update(unplaced)
    if out.exists(): shutil.rmtree(out)
    (out / 'data/sources').mkdir(parents=True); claims = {c['claim_id']: c for c in bundle['claims']}; sources = {s['source_id']: s for s in bundle['sources']}
    f = ROOT / 'data/curation/evidence/images.json'; images = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    images = {k: v and {q: w for q, w in v.items() if w and not (q == 'author' and re.match(r'(?i)(unknown|anonymous|anonim|unidentified|nieznan)', w))} for k, v in images.items()}  # brak autora podpisuje interfejs w jezyku strony
    counts = {}; used = {}; objects = {}
    known = {r['record_ref']: r['entity_key'] for r in bundle['records']}; assert all(known.get(k) == v['entity_key'] for k, v in REMOVED.items()), 'owner_removals: nieznany obiekt'
    for coll in ('streets', 'landmarks'):
        old = json.loads((ROOT / f'data/curation/patches/S03-MIGRATION/entry/frozen_inputs/data/krakow_{coll}.geojson').read_text(encoding='utf-8'))
        order = {x['properties']['id']: i for i, x in enumerate(old['features'])}
        fs = sorted((feature(r, claims, sources, info[r['record_ref']], images) for r in bundle['records'] if r['collection'] == coll and r['record_ref'] not in REMOVED), key=lambda x: order[x['id']])
        assert len(fs) == len(order) - sum(k.startswith(coll + ':') for k in REMOVED)
        (out / f'data/krakow_{coll}.geojson').write_text(compact({'type': 'FeatureCollection', 'features': fs}), encoding='utf-8', newline='\n')
        counts[coll] = len(fs)
        for x in fs:
            counts[x['properties']['knowledge']] = counts.get(x['properties']['knowledge'], 0) + 1
            ids = [s['source_id'] for s in x['properties'].get('sources', [])]
            for s in ids: used[s] = used.get(s, 0) + 1
            for g in {next((q for q in ('supranowicz', 'bip:', 'wiki:', 'web:') if s.startswith(q)), None) for s in ids} - {None}: objects[g] = objects.get(g, 0) + 1
    grp = [('E. Supranowicz, Nazwy ulic Krakowa (1995)', 'https://rcin.org.pl/dlibra/publication/43027/edition/24551', 'supranowicz'), ('Uchwały Rady Miasta Krakowa (BIP)', 'https://www.bip.krakow.pl/', 'bip:'), ('Wikipedia — biogramy i opisy miejsc', 'https://pl.wikipedia.org/', 'wiki:'), ('Strony instytucji, prasy i encyklopedii', None, 'web:')]
    summary = {'generated': now[:10], 'release_id': rel, **{k: counts.get(k, 0) for k in ('streets', 'landmarks', 'documented', 'name_only', 'unresolved')}, 'sources': [{'name': a, 'url': b, 'count': objects.get(c, 0)} for a, b, c in grp]}
    (out / 'data/release_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    for n in ('krakow_districts.geojson', 'krakow_border.geojson'): shutil.copyfile(ROOT / 'data/curation/evidence/geometry/release' / n, out / 'data' / n)
    write(out / 'data/published_sources.json', {'sources': [sources[k] for k in sorted(used)]})
    reg = bundle['registry']; write(out / 'data/legacy_map.json', {'scoped': reg['legacy_map'], 'links': reg['legacy_links']})
    corr = json.loads((ROOT / 'data/curation/patches/S04-A/r02/corpus_patch_proposals.json').read_text(encoding='utf-8'))['operations']; docs = {}
    for o in corr:
        if o['path'] not in docs: docs[o['path']] = json.loads((ROOT / 'data/curation/patches/S03-MIGRATION/entry/frozen_inputs' / o['path']).read_text(encoding='utf-8')) if (ROOT / 'data/curation/patches/S03-MIGRATION/entry/frozen_inputs' / o['path']).exists() else json.loads((ROOT / 'data/curation/patches/S04-A/r02/entry/frozen_evidence' / o['path']).read_text(encoding='utf-8'))
        node = docs[o['path']]; parts = [q.replace('~1', '/').replace('~0', '~') for q in o['pointer'].split('/')[1:]]
        for q in parts[:-1]: node = node[int(q)] if isinstance(node, list) else node[q]
        k = int(parts[-1]) if isinstance(node, list) else parts[-1]
        assert node[k] == o['before'], o['proposal_id']; node[k] = o['after']
    docs.pop('data/sources/publications_index.json', None)  # cytowania z plikow raw_sources, ktore nie sa wypisami z ksiazek
    for path, v in docs.items(): (out / path).write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    write(out / 'audit/bundle.json', bundle); write(out / 'audit/retention.json', ret)
    man = {'release_id': rel, 'generated_at': now, 'bundle_sha256': digest(bundle), 'counts': summary, 'publication_authorized': False, 'files': {q.relative_to(out).as_posix(): {'sha256': file_hash(q), 'bytes': q.stat().st_size} for q in sorted(out.rglob('*')) if q.is_file()}}
    (out / 'release_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(summary, ensure_ascii=False)); print({k: v['bytes'] for k, v in man['files'].items()}); print('obiekty ze zdarzeniami bez decyzji o roku w nagłówku:', len(MISSING), sorted(MISSING)[:10])
