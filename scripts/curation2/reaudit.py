"""S08-AUDIT cykl 2: ponowny audyt obiektow zmienionych po cyklu 1. build <rel> | collect <rel>
Zmiana = inny tekst panelu PL/EN/DE (poza regulami sprawdzonymi w kodzie: etykieta stopnia wiedzy, falszywe „ok.”)."""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import audit_packs as A
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2
P1, P2 = ROOTS = [A.ROOT / f'docs/audits/full/cycle_{i:02}' for i in (N - 1, N)]
SYS = ['Odczytane z nazwy – bez dokumentu nadania', 'Odczytane z samej nazwy', 'Nie znaleźliśmy dokumentu, który by je potwierdzał.', 'Nie znaleźliśmy źródła, które podawałoby powód nadania nazwy.', 'Read from the name – no naming document', 'Read from the name alone', 'We found no document confirming it.', 'We found no source that states why the name was given.',
       'Aus dem Namen erschlossen – ohne Benennungsdokument', 'Nur aus dem Namen erschlossen', 'Ein bestätigendes Dokument haben wir nicht gefunden.', 'Eine Quelle, die den Grund der Benennung nennt, haben wir nicht gefunden.', 'Zmiana geometrii', 'Opis lub zmiana przebiegu', 'Geometry changed', 'Route described or changed', 'Geometrieänderung', 'Verlauf beschrieben oder geändert']
def forced():
    """Obiekty do ponownego audytu niezaleznie od zmiany tekstu: partie zwrocone przez recenzje raportow (needs_reaudit)."""
    f = A.ROOT / 'docs/audits/full/reviews/summary.json'
    if N != 5 or not f.exists(): return set()
    back = {b for b, v in A.J(f)['decisions'].items() if v == 'needs_reaudit'}; return {r for r, c in A.J(P1 / 'coverage.json')['objects'].items() if c.get('batch') in back}
def norm(t):
    t = re.sub(r'(?m)^(Ilustracja|Image|Abbildung): .*$', '', t)  # podpis portretu: dane licencji z Commons, bez tresci o nazwie
    for x in SYS: t = t.replace(x, 'NAZWA')
    t = re.sub(r'(?i)\b(ok\.|c\.|ca\.|um) ?(?=1\d\d\d|20\d\d)', '', t)
    return re.sub(r'\s+', ' ', t).strip()
if __name__ == '__main__':
    FORCE = forced()
    cmd, rel = sys.argv[1:3]; ui = A.J(A.ROOT / f'staging/{rel}/audit/ui_objects.json'); old = A.J(P1 / 'packs/ui_objects_audited.json'); X = A.dossiers(); cov1 = A.J(P1 / 'coverage.json')['objects']
    feats = {f"{c}:{f['properties']['id']}": f['properties'] for c in ('streets', 'landmarks') for f in A.J(A.ROOT / f'staging/{rel}/data/krakow_{c}.geojson')['features']}
    rem = {x['ref'] for x in A.J(A.ROOT / 'data/curation/owner_removals.json')['items']}; old, cov1 = ({r: v for r, v in t.items() if r not in rem} for t in (old, cov1)); assert set(feats) == set(ui) == set(old) == set(cov1)
    if cmd == 'build':
        ch = [r for r in cov1 if any(norm(ui[r]['text'][l]) != norm(old[r]['text'][l]) for l in ('pl', 'en', 'de')) or r in FORCE]; B = {}
        F = collections.defaultdict(list); [F[f['ref']].append(f) for f in A.J(P1 / 'findings.json')]; (P2 / 'packs').mkdir(parents=True, exist_ok=True)
        size = 0; cur = []; t = []
        def flush():
            global cur, t, size
            if cur: k = f'S08-AUDIT-C{N}-{len(B) + 1:03}'; B[k] = cur; (P2 / f'packs/{k}.md').write_text('\n'.join(t), encoding='utf-8'); cur, t, size = [], [], 0
        for r in ch:
            bid, d, it = X[r]; p = feats[r]; L = ui[r]['text']
            evs = '\n'.join(f"  [{e['id']}|{e['type']}{'|DISAMB' if e.get('disambiguation') else ''}] {e.get('title') or ''}: {' '.join(e['text'].split())[:2500]}" for e in d['evidence'])
            s = f"### {r} | partia źródłowa {bid}\nFLAGI: {it.get('flags') or []} | knowledge={p['knowledge']} kind={p.get('patronage_kind')} category={p.get('category_key')} literal={json.dumps(p.get('literal_meaning'), ensure_ascii=False)}\nNOTA RECENZENTA: {(it.get('note') or '-')[:300]}\nPOPRZEDNIE USTALENIA (do sprawdzenia, czy usunięte): {json.dumps([(f['severity'], f['aspect'], f['problem'][:260]) for f in F[r]], ensure_ascii=False)}\nDOWODY:\n{evs or '  (brak)'}\nPANEL PL:\n{L['pl']}\nNAGŁÓWEK I OPIS EN:\n{L['en'][:260]}\n…\n{(p.get('etymology') or {}).get('en')}\nNAGŁÓWEK I OPIS DE:\n{L['de'][:260]}\n…\n{(p.get('etymology') or {}).get('de')}\nROLE EN/DE: {json.dumps([(q.get('role') or {}) for q in p.get('patrons', [])], ensure_ascii=False)}\n"
            if cur and (len(cur) >= 50 or size + len(s) > 150000): flush()
            cur.append(r); t.append(s); size += len(s)
        flush(); A.W(P2 / 'scope_manifest.json', {'release_id': rel, 'rule': 'obiekty o zmienionym tekście panelu od poprzedniego cyklu', 'batches': B, 'total': len(ch)}); print('zmienione', len(ch), 'partie', len(B), [len(v) for v in B.values()])
        (P2 / 'packs/ui_objects_audited.json').write_text(json.dumps(ui, ensure_ascii=False), encoding='utf-8'); sys.exit()
    B = A.J(P2 / 'scope_manifest.json')['batches']; cov, F, errs = json.loads(json.dumps(cov1)), [f for f in A.J(P1 / 'findings.json') if f['ref'] not in rem], []; redone = {r for v in B.values() for r in v}
    F = [dict(f, state='unchanged_object') for f in F if f['ref'] not in redone]
    for r in cov: cov[r]['cycle'] = cov[r].get('cycle', N - 1)
    for b, rs in B.items():
        f = P2 / f'batches/{b}/results.json'
        if not f.exists(): errs.append(f'{b}: brak wyniku'); continue
        R = {x['ref']: x for x in A.J(f)['objects']}
        if set(R) != set(rs): errs.append(f'{b}: zakres {len(R)}/{len(rs)}'); continue
        for r in rs:
            x = R[r]
            if any(x['aspects'].get(a) not in ('pass', 'fail', 'unresolved', 'not_applicable') for a in A.ASPECTS): errs.append(f'{b} {r}: aspekty')
            cov[r].update(batch=b, cycle=N, aspects=x['aspects'], findings=len(x.get('findings') or [])); F += [dict(q, ref=r, batch=b, source_batch=X[r][0], state='current') for q in x.get('findings') or []]
    for r, c in cov.items():
        u = ui[r]; c['aspects']['ui'] = 'pass' if not u['problems'] and u['selected'] and u['links_ok'] and min(u['search'].values()) >= 0 else 'fail'
    A.W(P2 / 'coverage.json', {'release_id': rel, 'objects': cov, 'checked': len(cov), 'expected': len(feats), 'errors': errs}); A.W(P2 / 'findings.json', F)
    print('pokrycie', len(cov), '/', len(feats), 'ponownie', len(redone), 'błędy', errs[:10]); print(collections.Counter((f['state'], f['severity']) for f in F), 'UI fail', [r for r, c in cov.items() if c['aspects']['ui'] == 'fail'][:20])
