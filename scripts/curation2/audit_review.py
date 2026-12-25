"""Recenzja raportow audytu. build <ostatni cykl> [na partie=12] | collect
Proba: obiekty, ktorych aktualna ocena pochodzi z danej partii, wybrane wg sha256(ref); reszta partii to lista ustalen."""
import collections, hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'docs/audits/full'; O = F / 'reviews'; J = lambda p: json.loads(Path(p).read_text(encoding='utf-8')); W = lambda p, d: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'))
if sys.argv[1] == 'build':
    N = int(sys.argv[2]); K = int(sys.argv[3]) if len(sys.argv) > 3 else 12; cov = J(F / f'cycle_{N:02}/coverage.json')['objects']; by = collections.defaultdict(list); [by[c['batch']].append(r) for r, c in cov.items()]
    texts, sample = {}, {}
    for b, rs in by.items():
        c = int(m[1]) if (m := re.match(r'S08-AUDIT-C(\d+)-', b)) else 1; md = (F / f'cycle_{c:02}/packs/{b}.md').read_text(encoding='utf-8'); sec = {re.match(r'### (\S+)', x)[1]: x for x in re.split(r'(?m)^(?=### (?:streets|landmarks):)', md) if x.startswith('### ')}
        res = {x['ref']: x for x in J(F / f'cycle_{c:02}/batches/{b}/results.json')['objects']}; pick = sorted(rs, key=lambda r: hashlib.sha256(r.encode()).hexdigest())[:K]; sample[b] = pick; miss = [r for r in pick if r not in sec]; assert not miss, (b, miss)
        fl = [f"- {q['severity']} {r} [{q['aspect']}] {q['problem'][:300]}" for r, x in res.items() for q in x.get('findings') or []]
        texts[b] = f'\n# PARTIA {b} (obiektów w partii: {len(res)}, w próbie: {len(pick)})\nUSTALENIA AUDYTORA ({len(fl)}):\n' + '\n'.join(fl) + '\n\n' + '\n'.join(f"{sec[r].rstrip()}\nOCENA AUDYTORA: {json.dumps(res[r]['aspects'], ensure_ascii=False)}\nNOTA AUDYTORA: {res[r].get('note')}\n" for r in pick)
    packs, cur, size = [], [], 0
    for b in sorted(texts):
        if cur and size + len(texts[b]) > 260000: packs.append(cur); cur, size = [], 0
        cur.append(b); size += len(texts[b])
    packs.append(cur); (O / 'packs').mkdir(parents=True, exist_ok=True)
    for i, bs in enumerate(packs, 1): (O / f'packs/ARV-{i:02}.md').write_text('\n'.join(texts[b] for b in bs), encoding='utf-8')
    W(O / 'scope.json', {'last_cycle': N, 'per_batch': K, 'objects_total': len(cov), 'sampled': sum(map(len, sample.values())), 'packs': {f'ARV-{i:02}': bs for i, bs in enumerate(packs, 1)}, 'sample': sample}); print('partie', len(texts), 'próba', sum(map(len, sample.values())), 'pakiety', len(packs))
else:
    sc = J(O / 'scope.json'); err, dec, miss = [], {}, []
    for k, bs in sc['packs'].items():
        f = O / f'out/{k}.json'
        if not f.exists(): err.append(f'{k}: brak'); continue
        R = {x['batch']: x for x in J(f)['batches']}
        for b in bs:
            x = R.get(b)
            if not x or [o['ref'] for o in x['objects']] != sc['sample'][b]: err.append(f'{k} {b}: zakres'); continue
            dec[b] = x['decision']; miss += [dict(o, batch=b) for o in x['objects'] if o['verdict'] != 'agree']
    W(O / 'summary.json', {'decisions': dec, 'counts': dict(collections.Counter(dec.values())), 'remarks': miss, 'errors': err, 'sampled': sc['sampled'], 'objects_total': sc['objects_total']}); print(collections.Counter(dec.values()), 'błędy', err, collections.Counter((m['verdict'], m.get('severity')) for m in miss))
