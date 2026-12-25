"""Invented fixture universe. No receipt or data here has project authority."""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests/S02'))
# Import S02 helpers by file to avoid this module's identical basename.
import importlib.util
spec = importlib.util.spec_from_file_location('s02_fixture_helpers', ROOT / 'tests/S02/fixtures.py')
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
from scripts.curation.core import write, file_hash, digest
from scripts.curation.registry import allocate, GROUPS


def environment(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    write(root / 'seed.json', {'SYNTHETIC': True, 'authority': 'none'})
    hashes = {'seed.json': file_hash(root / 'seed.json')}
    def feature(legacy, group=None):
        return {'type': 'Feature', 'properties': {'id': legacy, 'name': {'pl': 'SYNTHETIC ' + legacy, 'en': None, 'de': None},
                'landmark_group': group}, 'geometry': {'type': 'Point', 'coordinates': [19.9, 50.0]} if group else
                {'type': 'LineString', 'coordinates': [[19.9, 50.0], [19.91, 50.01]]}}
    streets = {'features': [feature('similar')]}
    landmarks = {'features': [feature('similar', 'parks'), feature('estate', 'estates'), feature('bridge', 'bridges')]}
    additional = {'metadata': {'SYNTHETIC': True}, **{s: [] for s in GROUPS}}
    for section, group in GROUPS.items():
        additional[section] = [{'id': f['properties']['id'], 'SYNTHETIC': True} for f in landmarks['features'] if f['properties']['landmark_group'] == group]
    registry = allocate(streets, landmarks, additional, hashes)
    records = []
    for collection, features in [('streets', streets['features']), ('landmarks', landmarks['features'])]:
        for f in features:
            p = f['properties']; ref = collection + ':' + p['id']
            records.append({'record_ref': ref, 'entity_key': registry['legacy_map'][ref], 'collection': collection,
                'legacy_id': p['id'], 'is_landmark': collection == 'landmarks', 'landmark_group': p['landmark_group'],
                'geometry': f['geometry'], 'metadata': {'SYNTHETIC': True, 'legacy_year': 1350, 'birth_year': 1480},
                'structural': {'name': p['name'], 'full_name': p['name'], 'prefix': {'pl': None, 'en': None, 'de': None},
                'district': {'pl': None, 'en': None, 'de': None}, 'length_meters': None, 'districts': [], 'primary_district': None,
                'district_status': 'unknown', 'metric_crs': None, 'historical_district_claim_ids': []}, 'claim_ids': []})
    bundle = {'schema_version': '1.0.0', 'baseline_hashes': hashes, 'registry': registry, 'sources': [helpers.source('synthetic:A')],
              'claims': [], 'records': records, 'additional': [{'input_ref': 'additional:' + s + ':' + i['id'],
              'entity_key': registry['legacy_map']['landmarks:' + i['id']], 'record_ref': 'landmarks:' + i['id'],
              'group': GROUPS[s], 'legacy_id': i['id'], 'data': i} for s in GROUPS for i in additional[s]],
              'additional_metadata': additional['metadata'], 'identity_decisions': [], 'applied_packages': {}, 'provenance': []}
    write(root / 'base.json', bundle)
    receipt = {'task_id': 'SYNTHETIC-BASE', 'decision': 'accepted', 'bundle_sha256': digest(bundle),
               'author_id': 'synthetic-author', 'reviewer_id': 'synthetic-reviewer', 'note': 'NO PROJECT AUTHORITY'}
    write(root / 'base_review.json', receipt)
    def task(task_id):
        return {'task_id': task_id, 'status': 'accepted', 'depends_on': [], 'input_hashes': hashes,
                'entity_keys': [records[0]['entity_key']], 'claim_types': ['summary'], 'source_ids': ['synthetic:A'],
                'allowed_targets': ['claim', 'record'], 'allowed_paths': ['patches/'], 'forbidden_paths': [],
                'reviewer_id': 'synthetic-reviewer', 'model': {'id': 'synthetic', 'reasoning_effort': 'synthetic'},
                'required_access': ['local_test_execution']}
    tasks = [task(k) for k in ('SYNTHETIC-BASE', 'SYNTHETIC-PATCH', 'SYNTHETIC-DEPENDENCY')]
    tasks[0].update(review_artifact='base_review.json', review_artifact_sha256=file_hash(root / 'base_review.json'))
    tasks[1]['depends_on'] = ['SYNTHETIC-DEPENDENCY']
    tr = {'version': '2.0.0', 'run_id': 'SYNTHETIC-ONLY', 'updated_at': '2026-10-08', 'total_tasks': 3, 'tasks': tasks}
    dependency = {**helpers.review(), 'task_id': 'SYNTHETIC-DEPENDENCY', 'review_task_id': 'REV-SYNTHETIC-DEPENDENCY',
                  'revision': 'r1', 'artifact_hashes': hashes, 'input_hashes': hashes, 'gates': {'SYNTHETIC': 'accepted'},
                  'model': {'id': 'synthetic', 'reasoning_effort': 'synthetic'}, 'required_access': ['local_test_execution']}
    helpers.bind_dependency(root, tr, dependency)
    c = helpers.claim('synthetic:summary', records[0]['entity_key'], 'summary', {'pl': 'SYNTHETIC accepted fixture', 'en': None, 'de': None})
    op = {'op_id': 'summary', 'target': 'claim', 'action': 'put', 'key': c['claim_id'], 'before_hash': None, 'before': None, 'after': c}
    updated = copy.deepcopy(records[0]); updated['claim_ids'].append(c['claim_id'])
    record_op = {'op_id': 'record', 'target': 'record', 'action': 'put', 'key': records[0]['record_ref'],
                 'before_hash': digest(records[0]), 'before': records[0], 'after': updated}
    identity = {'decision_id': 'synthetic:change', 'kind': 'change', 'before_hashes': {records[0]['record_ref']: digest(records[0])},
                'after_hashes': {updated['record_ref']: digest(updated)}, 'entity_keys': [records[0]['entity_key']],
                'claim_ids': [c['claim_id']], 'reason': 'SYNTHETIC summary addition only', 'review': helpers.review()}
    directory = root / 'patches/example'
    write(directory / 'proposals.json', {'operations': [op, record_op], 'identity_decisions': [identity]})
    write(directory / 'evidence.json', {'claims': [c], 'sources': []})
    (directory / 'REPORT.md').write_text('SYNTHETIC ONLY; no authority for project acceptance.\n', encoding='utf-8')
    manifest = {'schema_version': '1.0.0', 'package_id': 'synthetic:pilot', 'task_id': 'SYNTHETIC-PATCH', 'author_id': 'synthetic-author',
                'baseline_hashes': hashes, 'entity_keys': tasks[1]['entity_keys'], 'claim_types': ['summary'], 'source_ids': ['synthetic:A'],
                'allowed_targets': ['claim', 'record'], 'depends_on': [{'task_id': 'SYNTHETIC-DEPENDENCY', 'review_path': 'dependency_review.json',
                'review_sha256': file_hash(root / 'dependency_review.json')}], 'files_sha256': {n: file_hash(directory / n) for n in ('proposals.json', 'evidence.json', 'REPORT.md')}}
    write(directory / 'manifest.json', manifest)
    package_review = {'package_id': manifest['package_id'], 'package_sha256': digest(manifest), 'reviewer_id': 'synthetic-reviewer',
                      'decision': 'accepted', 'reviewed_at': helpers.TIME, 'operations': [{'op_id': x['op_id'], 'decision': 'accepted', 'reason': 'SYNTHETIC'} for x in (op, record_op)], 'reason': 'SYNTHETIC ONLY'}
    write(directory / 'review.json', package_review)
    tasks[1].update(review_artifact='patches/example/review.json', review_artifact_sha256=file_hash(directory / 'review.json'))
    # Avoid any file called tasks.json or coverage.json, even in the test universe.
    write(root / 'synthetic_task_registry.json', tr)
    return bundle, tr, directory


def add_claim(bundle, c):
    bundle['claims'].append(c)
    bundle['records'][0]['claim_ids'].append(c['claim_id'])


