"""S08-AUDIT: pakiety i rejestr pokrycia. build <rel> | collect <rel>
Pakiet = tekst panelu widoczny w aplikacji (PL/EN/DE) + dowody + wynik automatycznej kontroli UI i GIS."""
import hashlib, json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import merged, S
C = ROOT / 'docs/audits/full/cycle_01'; ASPECTS = ('identity', 'patronage', 'etymology', 'events', 'sources', 'translations')
J = lambda p: json.loads(Path(p).read_text(encoding='utf-8')); W = lambda p, v: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'))
def scope(rel):
    f = C / 'scope_manifest.json'
    if f.exists(): return J(f)['batches']
    out = {}
    for coll, pre in (('streets', 'S08-AUDIT-B'), ('landmarks', 'S08-AUDIT-L')):
        fs = [x['properties'] for x in J(ROOT / f'staging/{rel}/data/krakow_{coll}.geojson')['features']]; fs.sort(key=lambda p: (p['name']['pl'].lower(), p['entity_key']))
        for i in range(0, len(fs), 50): out[f'{pre}{i // 50 + 1:03}'] = [{'ref': f"{coll}:{p['id']}", 'entity_key': p['entity_key'], 'group': p.get('landmark_group') or 'street'} for p in fs[i:i + 50]]
    W(f, {'rule': 'alfabetycznie według nazwy PL, remisy entity_key; po 50', 'batches': out, 'total': sum(map(len, out.values()))}); return out
def dossiers():
    out = {}
    for bid in J(S / 'batches/index.json'):
        D = {d['ref']: d for d in J(S / f'batches/{bid}.json')}
        for it in merged(bid)[0]: out[it['ref']] = (bid, D[it['ref']], it)
    return out
if __name__ == '__main__':
    cmd, rel = sys.argv[1:3]; ui = J(ROOT / f'staging/{rel}/audit/ui_objects.json'); B = scope(rel); X = dossiers()
    feats = {f"{c}:{f['properties']['id']}": f for c in ('streets', 'landmarks') for f in J(ROOT / f'staging/{rel}/data/krakow_{c}.geojson')['features']}
    assert set(feats) == {o['ref'] for b in B.values() for o in b} == set(ui) == set(X)
    if cmd == 'build':
        for b, objs in B.items():
            t = []
            for o in objs:
                r = o['ref']; bid, d, it = X[r]; u = ui[r]; p = feats[r]['properties']
                evs = '\n'.join(f"  [{e['id']}|{e['type']}{'|DISAMB' if e.get('disambiguation') else ''}] {e.get('title') or ''}: {' '.join(e['text'].split())[:1500]}" for e in d['evidence'])
                lang = u['text']; t.append(f"### {r} | partia źródłowa {bid}\nFLAGI: {it.get('flags') or []} | knowledge={p['knowledge']} kind={p.get('patronage_kind')} category={p.get('category_key')} literal={json.dumps(p.get('literal_meaning'), ensure_ascii=False)}\nNOTA RECENZENTA: {(it.get('note') or '-')[:300]}\nDOWODY:\n{evs or '  (brak)'}\nPANEL PL:\n{lang['pl']}\nTEKST EN: {(p.get('etymology') or {}).get('en')}\nTEKST DE: {(p.get('etymology') or {}).get('de')}\nROLE EN/DE: {json.dumps([(q.get('role') or {}) for q in p.get('patrons', [])], ensure_ascii=False)}\n")
            f = C / f'packs/{b}.md'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text('\n'.join(t), encoding='utf-8')
        print({f.stem: f.stat().st_size // 1000 for f in sorted((C / 'packs').glob('*.md'))}); sys.exit()
    cov, F, errs = {}, [], []
    for b, objs in B.items():
        f = C / f'batches/{b}/results.json'
        if not f.exists(): errs.append(f'{b}: brak wyniku'); continue
        R = {x['ref']: x for x in J(f)['objects']}
        if set(R) != {o['ref'] for o in objs}: errs.append(f'{b}: zakres niezgodny {len(R)}/{len(objs)} {sorted(set(R) ^ {o["ref"] for o in objs})[:4]}'); continue
        for o in objs:
            x = R[o['ref']]; bad = [a for a in ASPECTS if x['aspects'].get(a) not in ('pass', 'fail', 'unresolved', 'not_applicable')]
            if bad: errs.append(f"{b} {o['ref']}: aspekty {bad}")
            if 'fail' in x['aspects'].values() and not x.get('findings'): errs.append(f"{b} {o['ref']}: fail bez opisu")
            u = ui[o['ref']]; x['aspects']['ui'] = 'pass' if not u['problems'] and u['selected'] and u['links_ok'] and min(u['search'].values()) >= 0 else 'fail'
            cov[o['ref']] = {'batch': b, 'group': o['group'], 'entity_key': o['entity_key'], 'aspects': x['aspects'], 'findings': len(x.get('findings') or [])}; F += [dict(q, ref=o['ref'], batch=b, source_batch=X[o['ref']][0]) for q in x.get('findings') or []]
    W(C / 'coverage.json', {'release_id': rel, 'objects': cov, 'checked': len(cov), 'expected': len(feats), 'errors': errs}); W(C / 'findings.json', F)
    print('pokrycie', len(cov), '/', len(feats), 'błędy formatu', len(errs), errs[:10]); print('ustalenia', len(F), collections.Counter(q.get('severity') for q in F), collections.Counter(q.get('aspect') for q in F)); print('UI fail', [r for r, c in cov.items() if c['aspects']['ui'] == 'fail'][:20])
