"""Zapis bramek wydania policzonych z plikow: docs/audits/releases/{retention_gate,coverage_gate,release_gate}.json. gates.py <rel> <ostatni cykl>"""
import collections, hashlib, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; rel, n = sys.argv[1], int(sys.argv[2]); J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8')); sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
O = ROOT / 'docs/audits/releases'; O.mkdir(exist_ok=True); NOW = time.strftime('%Y-%m-%dT%H:%M:%S%z')
W = lambda f, d: (O / f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
st = f'staging/{rel}'; man = J(f'{st}/release_manifest.json'); ret = J(f'{st}/audit/retention.json'); C = f'docs/audits/full/cycle_{n:02}'
ui = J(f'{st}/audit/ui_objects.json'); aud = J(f'{C}/packs/ui_objects_audited.json')
feats = {f"{c}:{f['properties']['id']}" for c in ('streets', 'landmarks') for f in J(f'{st}/data/krakow_{c}.geojson')['features']}
old = {f"{c}:{(f['properties'].get('id'))}" for c in ('streets', 'landmarks') for f in J((f'data/curation/backups/{rel}/' if (ROOT / f'data/curation/backups/{rel}/backup.json').exists() else '') + f'data/krakow_{c}.geojson')['features']}
rem = {x['ref'] for x in J('data/curation/owner_removals.json')['items']}  # usuniete decyzja wlasciciela
W('retention_gate.json', {'gate': 'G-RETENTION', 'passed': ret['passed'] is True and not old - feats - rem and not rem & feats, 'release_id': rel, 'checked_at': NOW, 'rows': len(ret['rows']) if isinstance(ret['rows'], list) else ret['rows'], 'objects_before': len(old), 'objects_after': len(feats), 'missing_after': sorted(old - feats - rem), 'removed_by_owner': sorted(rem), 'owner_decision': 'data/curation/owner_removals.json', 'added': sorted(feats - old), 'evidence': f'{st}/audit/retention.json', 'evidence_sha256': sha(f'{st}/audit/retention.json')})
cov, F, cl = (lambda c: {**c, 'objects': {r: v for r, v in c['objects'].items() if r not in rem}})(J(f'{C}/coverage.json')), J(f'{C}/findings.json'), J(f'{C}/closure.json'); op = cl['open']
changed = sorted(r for r in feats if ui[r]['text'] != aud[r]['text'])
sev = collections.Counter(x['severity'] for x in op); asp = collections.Counter(v for c in cov['objects'].values() for v in c['aspects'].values())
W('coverage_gate.json', {'gate': 'G-AUDIT-ALL', 'passed': set(cov['objects']) == feats and not cov['errors'] and not changed and not sev['P0'] and not sev['P1'], 'release_id': rel, 'checked_at': NOW, 'streets': sum(r[:2] == 'st' for r in feats), 'landmarks': sum(r[:2] == 'la' for r in feats), 'audited': len(cov['objects']), 'not_audited': sorted(feats - set(cov['objects'])), 'text_changed_after_audit': changed,
   'objects_by_last_cycle': dict(collections.Counter(str(c.get('cycle', 1)) for c in cov['objects'].values())), 'aspects': dict(asp), 'open_findings': dict(sev), 'open_list': op, 'closed_without_reaudit': len(cl['closed']), 'coverage': f'{C}/coverage.json',
   'plan_conditions': 'PLAN_SANITYZACJI_I_MERYTORYKI.md, sekcja 10 (wersja 3.0)', 'report_review': {k: v for k, v in J('docs/audits/full/reviews/summary.json').items() if k in ('counts', 'sampled', 'objects_total', 'errors')} | {'returned_batches': [b for b, v in J('docs/audits/full/reviews/summary.json')['decisions'].items() if v == 'needs_reaudit']}, 'deviations_from_plan': ['Partie cyklu 5 nie mają osobnej recenzji raportu; recenzja objęła 84 partie cykli 1–4.']})
inst = all((ROOT / f).exists() and sha(f) == v['sha256'] for f, v in man['files'].items() if f.startswith('data/'))
bk = ROOT / f'data/curation/backups/{rel}/backup.json'; rb = O / 'rollback_test.json'
g = [json.loads((O / x).read_text(encoding='utf-8'))['passed'] for x in ('retention_gate.json', 'coverage_gate.json')]
W('release_gate.json', {'gate': 'G-RELEASE', 'release_id': rel, 'checked_at': NOW, 'retention': g[0], 'coverage': g[1], 'installed_files_match_manifest': inst, 'backup_present': bk.exists(), 'rollback_test': json.loads(rb.read_text(encoding='utf-8')) if rb.exists() else None, 'ui_problems': sum(bool(u['problems']) for u in ui.values()), 'bundle_sha256': man['bundle_sha256'], 'published': False, 'publication_authorized': man['publication_authorized'],
   'accepted_by_owner': False, 'note': 'Bramki techniczne policzone z plików. Odbiór i publikacja należą do właściciela projektu.'})
print('retention', g[0], 'coverage', g[1], 'zainstalowane', inst, 'otwarte', dict(sev), 'zmienione po audycie', changed[:10])
