"""Widoki drugiej recenzji: calosc partii N oraz pozycje D/L z uwagami lintu. data/curation/s05/reviews2/views/Rnn.md"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import merged, S
idx = json.loads((S / 'batches/index.json').read_text()); lint = json.loads((S / 'lint.json').read_text(encoding='utf-8'))
units = {'N': [], 'X': []}
for bid in idx:
    D = {d['ref']: d for d in json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8'))}
    for it in merged(bid)[0]:
        r = it['ref']; u = lint.get(r, [0, []])[1]; hom = [f for f in it.get('flags') or [] if f.startswith(('homonym', 'patron_unid'))]
        if bid[0] != 'N' and not u and not hom: continue
        ev = '\n'.join(f"  [{e['id']}|{e['type']}{'|DISAMB' if e.get('disambiguation') else ''}] {e.get('title') or ''}: {' '.join(e['text'].split())[:700]}" for e in D[r]['evidence'])
        units['N' if bid[0] == 'N' else 'X'].append((bid, f"### {bid} | {r} | {D[r]['full_name']}\nLINT: {[x[:60] for x in u] or '-'}\nDOWODY:\n{ev or '  (brak)'}\nETYKIETA: {json.dumps({k: v for k, v in it.items() if k != 'ref'}, ensure_ascii=False)}\n"))
V = S / 'reviews2/views'; n = 0
for k, cnt in (('N', 12), ('X', 2)):
    bids = sorted({b for b, _ in units[k]}); tot = sum(len(t) for _, t in units[k]); cur, size, done = [], 0, 0
    for b in bids:
        cur += [t for x, t in units[k] if x == b]; size = sum(map(len, cur))
        if size >= tot / cnt or b == bids[-1]:
            n += 1; (V / f'R{n:02}.md').write_text('\n'.join(cur), encoding='utf-8'); print(f'R{n:02}', len(cur), size, cur[0].split(' |')[0][4:], '->', b); cur = []
