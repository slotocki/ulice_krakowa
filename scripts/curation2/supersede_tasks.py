"""Rejestr kart starego planu zastapionych nowa sciezka (plan 3.0, sekcja 10). Nie zmienia statusow w tasks.json."""
import collections, json, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; T = json.loads((R / 'data/curation/tasks.json').read_text(encoding='utf-8'))['tasks']
RULES = [  # (wzorzec, rozstrzygniecie, czym zastapiono)
 (r'(REV-)?S08-AUDIT-[BL]\d+$', 'superseded', 'Audyt partii w docs/audits/full/cycle_01–NN oraz recenzja raportów w docs/audits/full/reviews/.'),
 (r'(REV-)?S05(-B001)?$|(REV-)?S07$', 'superseded', 'Pakiet zbiorczy S05-S08-FINAL: data/curation/s05/{labels,reviews,reviews2,reviews3}.'),
 (r'(REV-)?S08$', 'superseded', 'scripts/curation2/assemble.py, testy tests/release i install_release.py.'),
 (r'G-RETENTION-AUDIT$', 'superseded', 'docs/audits/releases/retention_gate.json'),
 (r'G-AUDIT-ALL-CHECK$', 'superseded', 'docs/audits/releases/coverage_gate.json'),
 (r'(REV-)?S06$|(REV-)?S06-LANDMARK', 'superseded', 'data/curation/patches/S06/r02 (dzielnice, użyte w wydaniu) i data/curation/evidence/landmarks/positions.json; audyt całości w S08.'),
 (r'(REV-)?S04-C$|(REV-)?S04-D$', 'superseded', 'Dowody cytowane pojedynczo w teczkach s05/batches; cytaty sprawdza validate_labels.py.'),
 (r'REV-S0[12](-R\d+)?$|(REV-)?S03-PILOT', 'superseded', 'Późniejsze, przyjęte rewizje tych samych etapów (S01, S02 r03, S03-PILOT-REAL-R04, S03-MIGRATION).'),
 (r'(REV-)?S04-B', 'out_of_scope', 'Opracowania bez potwierdzonych skanów nie są dowodem w wydaniu; wynik ponownych poszukiwań: data/curation/evidence/web/out/SRC-1.json.'),
 (r'(REV-)?S06-(LEGAL|CITY)', 'open', 'Porównanie granicy z aktami prawnymi nadal niewykonane; wydanie używa granic MSIP.'),
 (r'RELEASE-FINAL$', 'owner', 'Odbiór i publikacja należą do właściciela; bramki techniczne: docs/audits/releases/release_gate.json.')]
out, left = [], []
for t in T:
    if t['status'] in ('accepted', 'integrated'): continue
    r = next((x for x in RULES if re.match(x[0], t['task_id'])), None)
    (out.append({'task_id': t['task_id'], 'status_in_tasks_json': t['status'], 'resolution': r[1], 'replaced_by': r[2]}) if r else left.append(t['task_id']))
assert not left, left
(R / 'docs/orchestration/superseded_tasks.json').write_text(json.dumps({'decision': 'plan 3.0, sekcja 10, 2026-12-25', 'note': 'superseded = zastąpiona nową ścieżką, nie „odebrana”; status w tasks.json pozostaje historyczny.', 'counts': dict(collections.Counter(x['resolution'] for x in out)), 'tasks': out}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(collections.Counter(x['resolution'] for x in out))
