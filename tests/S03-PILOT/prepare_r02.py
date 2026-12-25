"""Snapshot repair entry and check real contracts. Never edits shared task cards."""
import copy
import difflib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.curation.core import read, write, file_hash, digest, schema_check, validate_bundle, GateError
from scripts.curation.packages import validate_tasks, dependency_check, load_package
from scripts.curation.build import accepted_base
from scripts.curation.pilot_migration import run, AUTHOR

R = ROOT / 'data/curation/patches/S03-PILOT/r02'
OLD = R.parent / 'r01'
UI = ['js/app.js', 'js/i18n.js', 'js/render_utils.js', 'index.html', 'css/style.css']
PROTECTED = ['data/curation/tasks.json', 'data/curation/coverage.json', 'data/curation/scope_manifest.json',
             'data/curation/entities.json', 'data/curation/sources.json', 'data/curation/claims.jsonl',
             'data/krakow_streets.geojson', 'data/krakow_landmarks.geojson', 'data/krakow_additional_landmarks.json']


def entry():
    R.mkdir(exist_ok=False)
    registry = read(ROOT / 'data/curation/tasks.json')
    write(R / 'task_registry_observed_entry.json', registry)
    write(R / 'task_card_entry.json', next(t for t in registry['tasks'] if t['task_id'] == 'S03-PILOT'))
    for p in UI:
        dest = R / 'entry_frontend' / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, dest)
    shutil.copyfile(R.parent / 'review.json', R / 'prior_review_r01.json')
    pins = {p.relative_to(ROOT).as_posix(): file_hash(p) for p in OLD.rglob('*') if p.is_file()}
    status = subprocess.run(['git', 'status', '--short'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    stat = subprocess.run(['git', 'diff', '--stat'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    write(R / 'entry_state.json', {'observed_at': datetime.now(timezone.utc).isoformat(), 'git_status': status,
          'git_diff_stat': stat, 'r01_file_hashes': pins, 'protected_hashes': {p: file_hash(ROOT / p) for p in PROTECTED if (ROOT / p).exists()},
          'allowed_paths': read(R / 'task_card_entry.json')['allowed_paths'], 'action': 'preserved all existing changes; no reset'})
    print('Entry preserved', len(pins), 'r01 files')


def checks():
    registry = read(ROOT / 'data/curation/tasks.json'); tasks = validate_tasks(registry)
    write(R / 'task_registry_observed_checks.json', registry)
    rows = []
    for alias, stage in [('S02', 'S02'), ('REV-S02-R03', 'S02'), ('S01', 'S01'), ('REV-S01-R02', 'S01'), ('REV-S01-R02-FORMAL', 'S01')]:
        t = tasks[stage]
        spec = {'task_id': alias, 'review_path': t.get('review_artifact'), 'review_sha256': t.get('review_artifact_sha256')}
        try:
            dependency_check(spec, tasks, ROOT)
            outcome, reason = 'PASS', None
        except (GateError, OSError, TypeError) as e:
            outcome, reason = 'BLOCKED', str(e)
        rows.append({'call': 'dependency_check', 'spec': spec, 'outcome': outcome, 'reason': reason})
    bundle = read(R / 'candidate_final_01/candidate_bundle.json')
    try:
        accepted_base(bundle, {'task_id': 'S03-PILOT', 'decision': 'unreviewed'}, registry, ROOT, OLD / 'frozen_inputs')
        raise AssertionError('Unaccepted real bundle allowed')
    except GateError as e:
        rows.append({'call': 'accepted_base', 'outcome': 'EXPECTED_REFUSAL', 'reason': str(e), 'real_receipt_exists': False})
    try:
        load_package(R / 'data_package', registry, ROOT, OLD / 'frozen_inputs')
        raise AssertionError('Unreviewed real package allowed')
    except GateError as e:
        rows.append({'call': 'load_package', 'outcome': 'EXPECTED_REFUSAL', 'reason': str(e), 'real_receipt_exists': False})
    historical = read(ROOT / 'data/curation/patches/S01/r02/review.json')
    write(R / 'real_contract_checks.json', {'observed_at': datetime.now(timezone.utc).isoformat(), 'checks': rows,
          'historical_S01_receipt': {'decision': historical.get('decision'), 'sha256': file_hash(ROOT / 'data/curation/patches/S01/r02/review.json'), 'not_converted': True},
          'base_receipt': None, 'package_review': None, 'real_accepted_staging': 'BLOCKED', 'G-PATCH': 'not_accepted', 'G-RETENTION': 'not_accepted',
          'resolved_dependency_conflict': 'Coordinator changed S03 depends_on to S01,S02 and pinned formal S01 receipt. Historical alias is tested separately and remains refused.',
          'policy_conflicts': ['S03 single review_artifact cannot simultaneously be stage_receipt, base acceptance and package_review.',
                               'source_ids and allowed_targets absent from assigned S03 card; independent base/package tasks and integrator unassigned.']})
    # Map unchanged whitespace through edits; equal line numbers are not provenance.
    old = (OLD / 'entry_frontend/index.html').read_text(encoding='utf-8').splitlines(keepends=True)
    current = (ROOT / 'index.html').read_text(encoding='utf-8').splitlines(keepends=True)
    matches = {}
    for block in difflib.SequenceMatcher(a=old, b=current, autojunk=False).get_matching_blocks():
        for offset in range(block.size):
            matches[block.b + offset] = block.a + offset
    whitespace = []
    for i, line in enumerate(current):
        if line.rstrip('\r\n') != line.rstrip():
            j = matches.get(i)
            whitespace.append({'current_line': i + 1, 'entry_line': j + 1 if j is not None else None,
                               'preexisting_line_unchanged': j is not None and old[j] == line, 'content_repr': repr(line)})
    write(R / 'quality_checks.json', {'method': 'difflib unchanged-block line mapping, not equal line numbers',
          'whitespace': whitespace, 'preexisting_line_unchanged': all(x['preexisting_line_unchanged'] for x in whitespace),
          'r01_false_flag_corrected_here': True, 'r01_bytes_unmodified': all(file_hash(ROOT / p) == h for p, h in read(R / 'entry_state.json')['r01_file_hashes'].items())})
    print(json.dumps(rows, ensure_ascii=False))


def package():
    registry = read(ROOT / 'data/curation/tasks.json')
    card = next(t for t in registry['tasks'] if t['task_id'] == 'S03-PILOT')
    write(R / 'task_card_reconciled.json', card)
    tasks = validate_tasks(registry)
    checks = {}
    for p, h in card['input_hashes'].items():
        choices = [OLD / 'frozen_inputs' / p, ROOT / p]
        src = next((x for x in choices if x.is_file() and file_hash(x) == h), None)
        if src is None:
            raise ValueError('Assigned input unavailable: ' + p)
        dest = R / 'frozen_inputs' / p; dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        checks[p] = {'sha256': h, 'frozen_sha256': file_hash(dest), 'source': src.relative_to(ROOT).as_posix()}
    write(R / 'input_freeze_checks.json', checks)
    imports = [run(R / ('candidate_final_0' + str(i)), R / 'frozen_inputs', card) for i in (1, 2, 3)]
    assert len({x['sha256'] for x in imports}) == 1
    old = read(OLD / 'candidate_final_01/candidate_bundle.json')
    new = read(R / 'candidate_final_01/candidate_bundle.json')
    # The new dependency pin changes only the assigned input map, not an object.
    normalized = copy.deepcopy(new)
    normalized['baseline_hashes'] = old['baseline_hashes']
    normalized['registry']['baseline_hashes'] = old['registry']['baseline_hashes']
    assert normalized == old
    write(R / 'determinism.json', {'imports': imports, 'three_identical_bundles': True,
          'r01_object_source_claim_additional_content_unchanged': True, 'only_bundle_change': 'baseline_hashes and registry.baseline_hashes: formal dependency receipt reconciliation'})
    payload = R / 'data_package'; payload.mkdir(exist_ok=False)
    for name in ('proposals.json', 'evidence.json'):
        shutil.copyfile(OLD / name, payload / name)
    (payload / 'REPORT.md').write_text('''# Research candidate package r02\n\nAuthor /root/worker_s03_pilot; unreviewed, no package receipt and no real staging.\n\nSeven operations are byte-identical to r01: two candidate sources and five pilot_claims, including one unresolved naming date. All limitations, two original PDFs, inspected pages and evidence are pinned by the r02 revision manifest and described in ../REPORT.md and ../CONTRACT.md. DRK volume 1912 has imprint 1913, file page113/printed99 attests Mogilska without proving modern geometry continuity. District act XXIV/213/2016 (18 October2016), page1, requests a city naming; it is not the final City Council naming act. Exact park extent, final naming date, direct dedication and rights remain unresolved/unknown.\n\nThis package requests the separate card S03-PILOT-PACKAGE-R02. That ID is a proposal, not a registered or accepted task. Required source_ids: pilot:drk1912 and pilot:dz03-213-2016; allowed_targets: source,claim; claim_types: pilot_claims; exact24 entity keys in manifest. Reviewer must write this directory/review.json as package_review after coordinator assignment, with the manifest canonical digest and all seven op_id decisions. Stage review and base acceptance have different cards and paths.\n''', encoding='utf-8')
    dependencies = [{'task_id': d, 'review_path': tasks[d]['review_artifact'], 'review_sha256': tasks[d]['review_artifact_sha256']} for d in card['depends_on']]
    for spec in dependencies: dependency_check(spec, tasks, ROOT)
    manifest = {'schema_version': '1.0.0', 'package_id': 'S03-PILOT:r02:research-candidates', 'task_id': 'S03-PILOT-PACKAGE-R02',
                'author_id': AUTHOR, 'baseline_hashes': card['input_hashes'], 'entity_keys': card['entity_keys'],
                'claim_types': ['pilot_claims'], 'source_ids': ['pilot:drk1912', 'pilot:dz03-213-2016'], 'allowed_targets': ['source', 'claim'],
                'depends_on': dependencies, 'files_sha256': {n: file_hash(payload / n) for n in ('proposals.json', 'evidence.json', 'REPORT.md')}}
    schema_check('manifest', manifest); write(payload / 'manifest.json', manifest)
    proposals = schema_check('proposals', read(payload / 'proposals.json'))
    evidence = schema_check('package_evidence', read(payload / 'evidence.json'))
    draft = copy.deepcopy(new); draft['sources'].extend(evidence['sources']); draft['claims'].extend(evidence['claims']); validate_bundle(draft)
    write(R / 'proposal_validation.json', {'schema': 'PASS', 'candidate_bundle_semantics': 'PASS', 'operations': len(proposals['operations']),
          'source_count': 2, 'claim_count': 5, 'package_sha256_canonical': digest(manifest), 'package_manifest_sha256_file': file_hash(payload / 'manifest.json'),
          'independent_package_review': None, 'accepted_staging': False})
    write(R / 'base_candidate.json', {'kind': 'unaccepted_base_descriptor', 'proposed_task_id': 'S03-PILOT-BASE-R02',
          'bundle_path': (R / 'candidate_final_01/candidate_bundle.json').relative_to(ROOT).as_posix(), 'bundle_sha256': digest(new),
          'input_hashes': card['input_hashes'], 'depends_on': dependencies, 'base_receipt_path': 'data/curation/patches/S03-PILOT/r02/base_review.json',
          'base_receipt_exists': False, 'note': 'Descriptor only, never a base receipt. Coordinator assigns independent author/reviewer task before accepted_base can pass.'})
    print('Package and reconciled deterministic candidates prepared')


if __name__ == '__main__':
    {'entry': entry, 'package': package, 'checks': checks}[sys.argv[1]]()
