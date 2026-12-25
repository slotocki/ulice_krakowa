"""Real r02 candidates/receipts and repair evidence; creates no fake receipts."""
import copy
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.curation.core import read, file_hash, digest, schema_check, GateError
from scripts.curation.packages import dependency_check, validate_tasks, load_package
from scripts.curation.build import accepted_base
from scripts.curation.pilot_migration import select_scope, run

R = ROOT / 'data/curation/patches/S03-PILOT/r02'
spec = importlib.util.spec_from_file_location('original_pilot_tests', Path(__file__).with_name('test_pilot.py'))
original = importlib.util.module_from_spec(spec); spec.loader.exec_module(original)
original.R01 = R


class Repair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card = read(R / 'task_card_reconciled.json')
        cls.bundle = read(R / 'candidate_final_01/candidate_bundle.json')

    # Reuse the unchanged real-data assertions, without creating synthetic receipts.
    test_exact_24_and_all_additional = original.Pilot.test_exact_24_and_all_additional
    test_exact_property_and_geometry_archival = original.Pilot.test_exact_property_and_geometry_archival
    test_projection_never_imports_legacy_year_birth_or_patron = original.Pilot.test_projection_never_imports_legacy_year_birth_or_patron
    test_determinism_three_isolated_imports = original.Pilot.test_determinism_three_isolated_imports
    test_links_keep_context_choice_without_processing_extra_record = original.Pilot.test_links_keep_context_choice_without_processing_extra_record
    test_real_base_has_no_acceptance = original.Pilot.test_real_base_has_no_acceptance

    def test_scope_master_and_existing_output_refused(self):
        with self.assertRaises(GateError): select_scope(self.bundle['registry'], self.card['entity_keys'][:-1])
        with self.assertRaisesRegex(GateError, 'outside assigned'): run(ROOT / 'data/krakow_streets.geojson', card=self.card)
        with self.assertRaisesRegex(GateError, 'immutable'): run(R / 'candidate_final_01', card=self.card)

    def test_current_real_formal_dependencies(self):
        tasks = validate_tasks(read(ROOT / 'data/curation/tasks.json'))
        for alias, stage in [('S01','S01'), ('REV-S01-R02-FORMAL','S01'), ('S02','S02'), ('REV-S02-R03','S02')]:
            task = tasks[stage]
            dependency_check({'task_id': alias, 'review_path': task['review_artifact'], 'review_sha256': task['review_artifact_sha256']}, tasks, ROOT)
        task = tasks['S01']
        with self.assertRaisesRegex(GateError, 'receipt differs'):
            dependency_check({'task_id':'REV-S01-R02', 'review_path':task['review_artifact'], 'review_sha256':task['review_artifact_sha256']}, tasks, ROOT)

    def test_real_package_unreviewed_refused(self):
        with self.assertRaisesRegex(GateError, 'incomplete package: review.json'):
            load_package(R / 'data_package', read(ROOT / 'data/curation/tasks.json'), ROOT, R / 'frozen_inputs')
        self.assertFalse((R / 'base_review.json').exists())
        self.assertFalse((R / 'data_package/review.json').exists())

    def test_package_payload_and_schema(self):
        p = R / 'data_package'; m = schema_check('manifest', read(p / 'manifest.json'))
        schema_check('proposals', read(p / 'proposals.json')); schema_check('package_evidence', read(p / 'evidence.json'))
        self.assertEqual(m['task_id'], 'S03-PILOT-PACKAGE-R02')
        self.assertEqual(m['baseline_hashes'], self.card['input_hashes'])
        for n, h in m['files_sha256'].items(): self.assertEqual(file_hash(p / n), h)
        for n in ('proposals.json','evidence.json'):
            self.assertEqual(file_hash(p / n), file_hash(R.parent / 'r01' / n))

    def test_whitespace_corrected_mapping(self):
        q = read(R / 'quality_checks.json')
        self.assertTrue(q['preexisting_line_unchanged'])
        line = next(x for x in q['whitespace'] if x['current_line'] == 176)
        self.assertEqual(line['entry_line'], 170)
        self.assertTrue(line['preexisting_line_unchanged'])

    def test_r01_unmodified_and_object_content_unchanged(self):
        for p, h in read(R / 'entry_state.json')['r01_file_hashes'].items(): self.assertEqual(file_hash(ROOT / p), h, p)
        before = read(R.parent / 'r01/candidate_final_01/candidate_bundle.json')
        after = copy.deepcopy(self.bundle)
        after['baseline_hashes'] = before['baseline_hashes']; after['registry']['baseline_hashes'] = before['registry']['baseline_hashes']
        self.assertEqual(after, before)

    def test_meaningful_browser_evidence(self):
        b = read(R / 'browser_results.json')
        self.assertEqual(b['status'], 'PASS'); self.assertEqual(b['page_errors'], [])
        self.assertEqual(len(b['objects']), 144); self.assertEqual(len(b['responsive']), 15)
        for row in b['responsive']:
            self.assertEqual(row['selection'], 'mogilska')
            self.assertGreaterEqual(row['input']['width'], 100 if row['width'] == 390 else 180)
            self.assertEqual(row['group_changes'], 4)


if __name__ == '__main__': unittest.main(verbosity=2)
