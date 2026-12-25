"""Freeze a complete S03-PILOT author revision once; no reviewer receipt."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.curation.core import read, write, file_hash, schema_check, digest

R = ROOT / 'data/curation/patches/S03-PILOT/r01'


def main():
    if (R / 'manifest.json').exists():
        raise ValueError('Frozen manifest exists; never rewrite a revision')
    card = read(R / 'task_card_entry.json')
    payload = R / 'data_package'; payload.mkdir(exist_ok=False)
    for n in ('proposals.json', 'evidence.json', 'REPORT.md'):
        shutil.copyfile(R / n, payload / n)
    package = {'schema_version': '1.0.0', 'package_id': 'S03-PILOT:r01:research-candidates', 'task_id': 'S03-PILOT',
               'author_id': '/root/worker_s03_pilot', 'baseline_hashes': card['input_hashes'], 'entity_keys': card['entity_keys'],
               'claim_types': ['pilot_claims'], 'source_ids': ['pilot:drk1912', 'pilot:dz03-213-2016'], 'allowed_targets': ['source', 'claim'],
               'depends_on': [{'task_id': d, 'review_path': 'data/curation/patches/' + ('S01/r02' if 'S01' in d else 'S02/r03') + '/review.json',
                               'review_sha256': card['input_hashes']['data/curation/patches/' + ('S01/r02' if 'S01' in d else 'S02/r03') + '/review.json']}
                              for d in card['depends_on']], 'files_sha256': {n: file_hash(payload / n) for n in ('proposals.json', 'evidence.json', 'REPORT.md')}}
    schema_check('manifest', package); write(payload / 'manifest.json', package)
    write(R / 'readiness.json', {'task_id': 'S03-PILOT', 'revision': 'r01', 'status': 'ready_for_review', 'author_id': '/root/worker_s03_pilot',
        'technical_product_complete': True, 'independent_acceptance': False, 'real_accepted_staging': 'blocked',
        'real_base_receipt': None, 'real_package_review': None, 'synthetic_authority_for_real_data': False,
        'required_dispatch': {'model': 'gpt-6.1-sol', 'reasoning_effort': 'high', 'fork_turns': 'none'},
        'runtime_confirmation': 'unresolved', 'contract_blockers': ['Historical S01 receipt format/alias card', 'Independent S03 base receipt absent', 'Data package source_ids/allowed_targets require coordinator assignment'],
        'next_task': 'Independent REV-S03-PILOT; no S03-MIGRATION dispatch before reception'})
    changed = ['js/app.js', 'js/i18n.js', 'js/render_utils.js', 'index.html', 'scripts/curation/pilot_migration.py']
    files = [p for p in R.rglob('*') if p.is_file()]
    files.extend(ROOT / p for p in changed)
    files.extend(p for p in (ROOT / 'tests/S03-PILOT').glob('*') if p.is_file())
    files.extend(ROOT / p for p in ['scripts/curation/core.py', 'scripts/curation/packages.py', 'scripts/curation/build.py', 'data/curation/schemas/contract.schema.json'])
    manifest = {'task_id': 'S03-PILOT', 'revision': 'r01', 'status': 'ready_for_review', 'author_id': '/root/worker_s03_pilot',
                'artifacts': {p.relative_to(ROOT).as_posix(): {'bytes': p.stat().st_size, 'sha256': file_hash(p)} for p in sorted(set(files))},
                'model_dispatch': card['author_dispatch_args'], 'runtime_confirmation': 'unresolved',
                'processed_entity_keys': card['entity_keys'], 'context_only_entity_keys': ['krk:000467'],
                'candidate_bundle_sha256': digest(read(R / 'candidate_final_01/candidate_bundle.json')),
                'publication_authorized': False, 'independent_acceptance': False,
                'real_accepted_staging': 'blocked; candidate preview and synthetic lifecycle measured separately'}
    schema_check('revision_manifest', manifest)
    for path, spec in manifest['artifacts'].items():
        assert (ROOT / path).stat().st_size == spec['bytes'] and file_hash(ROOT / path) == spec['sha256']
    write(R / 'manifest.json', manifest)
    print(json.dumps({'manifest': str(R / 'manifest.json'), 'manifest_sha256': file_hash(R / 'manifest.json'),
                      'report_sha256': file_hash(R / 'REPORT.md'), 'contract_sha256': file_hash(R / 'CONTRACT.md'),
                      'diff_sha256': file_hash(R / 'assigned_diff.patch'), 'artifacts': len(manifest['artifacts'])}, ensure_ascii=False))


if __name__ == '__main__': main()
