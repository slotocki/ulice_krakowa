import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from fixtures import environment, helpers, add_claim
from scripts.curation.core import read, digest, file_hash, validate_bundle, retention, GateError, validate_date
from scripts.curation.build import build, staging, accepted_base
from scripts.curation.packages import load_package, apply_package, dependency_check, validate_tasks
from scripts.curation.pilot_migration import import_candidates, select_scope, preview, run

R01 = ROOT / 'data/curation/patches/S03-PILOT/r01'


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card = read(R01 / 'task_card_entry.json')
        cls.bundle = read(R01 / 'candidate_final_01/candidate_bundle.json')

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT / 'tests/S03-PILOT')
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_exact_24_and_all_additional(self):
        b, originals, scope, checks = import_candidates(self.card, R01 / 'frozen_inputs')
        self.assertEqual(b, self.bundle)
        self.assertEqual(len(b['records']), 24)
        self.assertEqual({r['entity_key'] for r in b['records']}, set(self.card['entity_keys']))
        self.assertEqual(len(b['additional']), 12)
        self.assertEqual(len(b['claims']), 368)
        self.assertTrue(all(c['status'] == 'unreviewed' for c in b['claims']))
        self.assertTrue(all(x['matches'] for x in checks.values()))

    def test_exact_property_and_geometry_archival(self):
        raw = {x['record_ref']: x for x in read(R01 / 'candidate_final_01/original_records.json')}
        claims = {x['claim_id']: x for x in self.bundle['claims']}
        for record in self.bundle['records']:
            archived = raw[record['record_ref']]['feature']
            self.assertEqual(archived, record['metadata']['legacy_feature'])
            self.assertEqual(digest(archived), record['metadata']['legacy_feature_sha256'])
            self.assertEqual(archived['geometry'], record['geometry'])
            self.assertEqual({claims[x]['value']['field']: claims[x]['value']['value'] for x in record['claim_ids']}, archived['properties'])

    def test_projection_never_imports_legacy_year_birth_or_patron(self):
        for data in preview(self.bundle).values():
            for feature in data['features']:
                p = feature['properties']
                self.assertIsNone(p['year']); self.assertIsNone(p['patron'])
                self.assertEqual(p['chronology']['events'], [])
                self.assertFalse(p['resolution']['has_resolution'])
                self.assertEqual(p['sources'], [])
                self.assertNotIn('etymology', p)

    def test_determinism_three_isolated_imports(self):
        dirs = [R01 / x for x in ('candidate_final_01', 'candidate_final_02', 'candidate_final_03')]
        files = [p.relative_to(dirs[0]) for p in dirs[0].rglob('*') if p.is_file()]
        for rel in files:
            self.assertEqual(len({file_hash(d / rel) for d in dirs}), 1, str(rel))

    def test_links_keep_context_choice_without_processing_extra_record(self):
        link = self.bundle['registry']['legacy_links']['estakada_obroncow_lwowa']
        self.assertEqual(link['preferred'], 'krk:000467')
        self.assertNotIn('krk:000467', {r['entity_key'] for r in self.bundle['records']})
        self.assertEqual(self.bundle['registry']['legacy_links']['most_debnicki']['preferred'], 'krk:001495')
        self.assertEqual(len(self.bundle['registry']['legacy_links']['most_debnicki']['choices']), 2)

    def test_unassigned_scope_and_output_refused(self):
        with self.assertRaises(GateError):
            select_scope(self.bundle['registry'], self.card['entity_keys'][:-1])
        with self.assertRaisesRegex(GateError, 'outside assigned'):
            run(ROOT / 'data/krakow_streets.geojson', card=self.card)
        with self.assertRaisesRegex(GateError, 'immutable'):
            run(R01 / 'import_01', card=self.card)

    def test_real_s02_receipt_current(self):
        tasks = validate_tasks(read(ROOT / 'data/curation/tasks.json'))
        task = tasks['S02']
        dependency_check({'task_id': 'S02', 'review_path': task['review_artifact'], 'review_sha256': task['review_artifact_sha256']}, tasks, ROOT)

    def test_real_s01_receipt_schema_refused(self):
        tasks = validate_tasks(read(ROOT / 'data/curation/tasks.json'))
        task = tasks['S01']
        with self.assertRaisesRegex(GateError, 'receipt differs'):
            dependency_check({'task_id': 'REV-S01-R02', 'review_path': task['review_artifact'], 'review_sha256': task['review_artifact_sha256']}, tasks, ROOT)
        with self.assertRaisesRegex(GateError, 'stage_receipt'):
            dependency_check({'task_id': 'S01', 'review_path': task['review_artifact'], 'review_sha256': task['review_artifact_sha256']}, tasks, ROOT)

    def test_real_base_has_no_acceptance(self):
        with self.assertRaisesRegex(GateError, 'no independent acceptance'):
            accepted_base(self.bundle, {'task_id': 'S03-PILOT', 'decision': 'unreviewed'},
                          read(ROOT / 'data/curation/tasks.json'), ROOT, R01 / 'frozen_inputs')

    def test_synthetic_validation_staging_idempotence_and_rollback(self):
        base, tasks, package = environment(self.root)
        validate_bundle(base)
        p = load_package(package, tasks, self.root, self.root)
        applied = apply_package(base, p)
        self.assertEqual(applied, apply_package(applied, p))
        for number in (1, 2):
            staging(self.root / 'base.json', self.root / 'base_review.json', self.root / 'synthetic_task_registry.json',
                    [package], self.root / 'staging' / str(number), self.root, self.root)
        first = self.root / 'staging/1'; second = self.root / 'staging/2'
        for f in first.iterdir():
            self.assertEqual(file_hash(f), file_hash(second / f.name))
        self.assertTrue(retention(base, applied)['passed'])
        # Rollback restores the original immutable bundle/projection; no reverse facts.
        self.assertEqual(read(self.root / 'base.json'), base)
        self.assertEqual(build(base, [])['bundle.json'], base)
        with self.assertRaisesRegex(GateError, 'already exists'):
            staging(self.root / 'base.json', self.root / 'base_review.json', self.root / 'synthetic_task_registry.json', [package], first, self.root, self.root)

    def test_synthetic_conflict_and_package_drift_refused(self):
        base, tasks, package = environment(self.root)
        p = load_package(package, tasks, self.root, self.root)
        broken = copy.deepcopy(base); broken['records'][0]['metadata']['changed'] = True
        with self.assertRaisesRegex(GateError, 'conflict'):
            apply_package(broken, p)
        altered = copy.deepcopy(p); altered['sha256'] = '0' * 64
        with self.assertRaisesRegex(GateError, 'different bytes'):
            apply_package(apply_package(base, p), altered)

    def test_synthetic_retention_detects_same_count_substitution(self):
        b, _, _ = environment(self.root)
        after = copy.deepcopy(b); after['records'][1]['geometry']['coordinates'][0] += .1
        with self.assertRaisesRegex(GateError, 'unaccounted'):
            retention(b, after)
        after = copy.deepcopy(b); after['additional'][0]['data']['replacement'] = True
        with self.assertRaisesRegex(GateError, 'unaccounted'):
            retention(b, after)

    def test_synthetic_time_precision_and_event_roles(self):
        b, _, _ = environment(self.root); key = b['records'][0]['entity_key']
        dates = [{'precision': 'range', 'start': 1849, 'end': 1855, 'original_label': 'SYNTHETIC 1849–1855'},
                 {'precision': 'century', 'start': 1701, 'end': 1800, 'original_label': 'SYNTHETIC XVIII w.'},
                 {'precision': 'circa', 'start': 1965, 'end': None, 'original_label': 'SYNTHETIC ok. 1965'},
                 {'precision': 'unknown', 'start': None, 'end': None, 'original_label': 'SYNTHETIC dawno'},
                 {'precision': 'year', 'start': 2010, 'end': None, 'original_label': 'SYNTHETIC 2010'}]
        for i, date in enumerate(dates):
            cid = 'synthetic:time:' + str(i)
            add_claim(b, helpers.claim(cid, key, 'chronology_event', {'event_type': 'object_created' if i == 4 else 'name_attested', 'claim_id': cid,
                      'subject_label': 'SYNTHETIC historic object', 'date': date}))
        out = build(b, [])['krakow_streets.geojson']['features'][0]['properties']
        self.assertIsNone(out['year']); self.assertIsNone(out['chronology']['naming_year'])
        self.assertIsNone(out['chronology']['earliest_attestation_year'])
        self.assertEqual([e['date'] for e in out['chronology']['events']], dates)
        with self.assertRaises(GateError):
            validate_date({'precision': 'range', 'start': 1855, 'end': 1849, 'original_label': 'SYNTHETIC'})

    def test_synthetic_patronage_distinct_people_fiction_indirect(self):
        b, _, _ = environment(self.root); key = b['records'][0]['entity_key']
        for kind in ('indirect', 'fictional', 'multiple_people'):
            candidate = copy.deepcopy(b)
            people = []
            if kind == 'multiple_people':
                for n in (1, 2):
                    pid = 'synthetic:person:' + str(n); identity = 'synthetic:identity:' + str(n); bio = 'synthetic:bio:' + str(n)
                    add_claim(candidate, helpers.claim(identity, key, 'person_identity', {'person_id': pid, 'name': 'SYNTHETIC person ' + str(n)}))
                    add_claim(candidate, helpers.claim(bio, key, 'person_biography', {'person_id': pid, 'text': {'pl': 'SYNTHETIC', 'en': None, 'de': None},
                              'birth': copy.deepcopy(helpers.UNKNOWN), 'death': copy.deepcopy(helpers.UNKNOWN)}))
                    people.append({'person_id': pid, 'name': 'SYNTHETIC person ' + str(n), 'birth': copy.deepcopy(helpers.UNKNOWN),
                                   'death': copy.deepcopy(helpers.UNKNOWN), 'claim_ids': [identity, bio]})
            dedication = 'synthetic:dedication'
            add_claim(candidate, helpers.claim(dedication, key, 'patronage_dedication', {'kind': kind, 'person_ids': [p['person_id'] for p in people], 'label': 'SYNTHETIC'}))
            c = helpers.claim('synthetic:patronage', key, 'patronage', {'kind': kind, 'people': people, 'identity_claim_ids': [dedication], 'label': 'SYNTHETIC'})
            add_claim(candidate, c)
            out = build(candidate, [])['krakow_streets.geojson']['features'][0]['properties']
            self.assertEqual(out['patronage']['kind'], kind)
            self.assertIsNone(out['year'])
            if kind == 'indirect': self.assertIsNone(out['patron'])
            if kind == 'multiple_people':
                self.assertEqual(len(out['patron']['people']), 2)
                c['value']['people'][1]['person_id'] = c['value']['people'][0]['person_id']
                with self.assertRaises(GateError): validate_bundle(candidate)

    def test_synthetic_point_boundary_and_draft_do_not_name_object(self):
        b, _, _ = environment(self.root)
        r = b['records'][1]
        r['structural'].update(district_status='boundary', districts=[{'district_id': 'SYNTHETIC-A', 'boundary_layer': 'SYNTHETIC', 'share': None, 'basis': 'point'},
                                                                     {'district_id': 'SYNTHETIC-B', 'boundary_layer': 'SYNTHETIC', 'share': None, 'basis': 'point'}])
        b['sources'][0]['document_kind'] = 'draft'; b['sources'][0]['entity_keys'] = [r['entity_key']]
        c = helpers.claim('synthetic:draft', r['entity_key'], 'document_link', {'source_id': 'synthetic:A', 'relation': 'names'})
        b['claims'].append(c); r['claim_ids'].append(c['claim_id'])
        out = build(b, [])['krakow_landmarks.geojson']['features']
        p = next(f['properties'] for f in out if f['properties']['id'] == 'similar')
        self.assertFalse(p['resolution']['has_resolution']); self.assertIsNone(p['year'])
        self.assertEqual(len(p['districts']), 2)
        self.assertNotIn('length_meters', p)


if __name__ == '__main__':
    unittest.main(verbosity=2)
