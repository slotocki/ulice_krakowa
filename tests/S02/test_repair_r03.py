"""Final repair regressions; synthetic decisions over actual frozen r02 bytes."""
import copy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_pipeline as pipeline
import test_repair_r02 as repair
from fixtures import environment
from curation.core import GateError, read, write, file_hash, digest, validate_bundle, schema_check
from curation.packages import stage_receipt_check, dependency_check, validate_tasks
from curation.build import accepted_base, build

PROJECT = Path(__file__).resolve().parents[2]
FROZEN = PROJECT / 'data/curation/patches/S02/r03/real_frozen_environment'


class FrozenReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp_root = PROJECT / 'tests/S02/.tmp'
        tmp_root.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='r03_real_frozen_', dir=tmp_root)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copytree(FROZEN, self.root, dirs_exist_ok=True)
        self.registry = read(self.root / 'data/curation/tasks.json')
        self.manifest_path = 'data/curation/patches/S02/r02/artifact_manifest.json'
        self.manifest = read(self.root / self.manifest_path)
        prior = read(self.root / 'data/curation/patches/S02/r02/review.json')
        self.stage = next(t for t in self.registry['tasks'] if t['task_id'] == 'S02')
        self.review_task = next(t for t in self.registry['tasks'] if t['task_id'] == 'REV-S02-R02')
        pins = {p: s['sha256'] for p, s in self.manifest['artifacts'].items()}
        pins[self.manifest_path] = file_hash(self.root / self.manifest_path)
        self.receipt = {k: copy.deepcopy(prior[k]) for k in ('decision', 'author_id', 'reviewer_id', 'reviewed_at', 'reason', 'evidence_read',
                                                         'task_id', 'review_task_id', 'revision', 'input_hashes', 'model', 'required_access')}
        self.receipt.update(decision='accepted', reason='SYNTHETIC acceptance only; actual frozen r02 bytes, NO project authority.',
                            artifact_hashes=pins, gates={'G-SCHEMA': 'accepted', 'G-BUILD': 'accepted'})
        report = 'docs/audits/tasks/S02/REPORT_r02.md'
        contract = 'data/curation/patches/S02/r02/CONTRACT.md'
        diff = 'data/curation/patches/S02/r02/assigned_diff.patch'
        self.stage.update(status='accepted', current_revision='r02', review_task_id='REV-S02-R02', author_agent_id=self.manifest['author_id'],
                          reviewer_id=self.receipt['reviewer_id'], frozen_manifest=self.manifest_path, frozen_manifest_sha256=pins[self.manifest_path],
                          versioned_report=report, versioned_report_sha256=pins[report], contract_revision=contract, contract_sha256=pins[contract],
                          repair_delta_sha256=pins[diff], input_hashes=copy.deepcopy(self.receipt['input_hashes']), review_artifact='synthetic_receipt.json')
        self.review_task.update(status='accepted', current_revision='r02', review_agent_id=self.receipt['reviewer_id'],
                                review_artifact='synthetic_receipt.json', input_hashes={p:pins[p] for p in (self.manifest_path, report, contract, diff)})
        self.base, synthetic, _, _ = environment(self.root)
        adapter = synthetic['tasks'][0]
        adapter['depends_on'] = ['S02']
        self.registry['tasks'].append(adapter)
        self.registry['total_tasks'] = len(self.registry['tasks'])
        self.seal()

    def seal(self):
        write(self.root / 'synthetic_receipt.json', self.receipt)
        receipt_hash = file_hash(self.root / 'synthetic_receipt.json')
        self.stage['review_artifact_sha256'] = self.review_task['review_artifact_sha256'] = receipt_hash

    def check(self, dep='S02'):
        next(t for t in self.registry['tasks'] if t['task_id'] == 'SYNTHETIC-BASE')['depends_on'] = [dep]
        accepted_base(self.base, read(self.root / 'base_review.json'), self.registry, self.root, self.root)

    def test_complete_real_frozen_scope_direct_dependency_and_adapter_both_spellings(self):
        self.assertEqual(len(self.manifest['artifacts']), 269)
        for dep in ('S02', 'REV-S02-R02'):
            with self.subTest(dep=dep):
                dependency_check({'task_id': dep, 'review_path': 'synthetic_receipt.json', 'review_sha256': file_hash(self.root / 'synthetic_receipt.json')},
                                 validate_tasks(self.registry), self.root)
                self.check(dep)

    def test_only_foreign_correct_file_cannot_accept_real_stage(self):
        for foreign in ('seed.json', 'data/curation/sources.json'):
            for dep in ('S02', 'REV-S02-R02'):
                self.receipt['artifact_hashes'] = {foreign: file_hash(self.root / foreign)}
                self.seal()
                with self.subTest(foreign=foreign, dep=dep), self.assertRaisesRegex(GateError, 'required frozen artifact'):
                    self.check(dep)

    def test_every_required_real_frozen_artifact_must_be_pinned(self):
        pins = dict(self.receipt['artifact_hashes'])
        task_index = validate_tasks(self.registry)
        for missing in pins:
            self.receipt['artifact_hashes'] = {p:h for p,h in pins.items() if p != missing}
            self.seal()
            with self.subTest(missing=missing), self.assertRaisesRegex(GateError, 'artifact'):
                if missing in self.review_task['input_hashes']:
                    self.check()
                else:
                    dependency_check({'task_id': 'S02', 'review_path': 'synthetic_receipt.json', 'review_sha256': file_hash(self.root / 'synthetic_receipt.json')}, task_index, self.root)

    def test_four_root_pins_do_not_replace_full_manifest_pins(self):
        self.receipt['artifact_hashes'] = dict(self.review_task['input_hashes'])
        self.seal()
        for dep in ('S02', 'REV-S02-R02'):
            with self.subTest(dep=dep), self.assertRaisesRegex(GateError, 'manifest artifact pin'):
                self.check(dep)

    def test_manifest_code_drift_rejected_even_with_receipt_pin_changed(self):
        path = 'scripts/curation/core.py'
        with (self.root / path).open('ab') as stream:
            stream.write(b'\n# SYNTHETIC drift\n')
        for changed_pin in (False, True):
            if changed_pin:
                self.receipt['artifact_hashes'][path] = file_hash(self.root / path)
                self.seal()
            for dep in ('S02', 'REV-S02-R02'):
                with self.subTest(changed_pin=changed_pin, dep=dep), self.assertRaisesRegex(GateError, 'artifact'):
                    self.check(dep)

    def test_foreign_author_and_actual_self_reviewer_cannot_be_hidden(self):
        self.receipt['author_id'] = 'synthetic-unrelated-author'
        self.seal()
        for actual_self_review in (False, True):
            if actual_self_review:
                self.stage['reviewer_id'] = self.stage['author_agent_id']
                self.review_task['review_agent_id'] = self.stage['author_agent_id']
                self.receipt['reviewer_id'] = self.stage['author_agent_id']
                self.seal()
            for dep in ('S02', 'REV-S02-R02'):
                with self.subTest(actual_self_review=actual_self_review, dep=dep), self.assertRaisesRegex(GateError, 'author'):
                    self.check(dep)

    def test_missing_or_stale_assignment_metadata_rejected(self):
        original = copy.deepcopy(self.stage)
        for field in ('current_revision', 'author_agent_id', 'reviewer_id', 'review_task_id', 'frozen_manifest', 'frozen_manifest_sha256',
                      'versioned_report', 'versioned_report_sha256', 'contract_revision', 'contract_sha256', 'repair_delta_sha256'):
            self.stage.pop(field)
            with self.subTest(field=field), self.assertRaises(GateError):
                self.check()
            self.stage.clear()
            self.stage.update(copy.deepcopy(original))

    def test_manifest_revision_and_author_must_match_current_card(self):
        for field in ('revision', 'author_id', 'task_id'):
            manifest = copy.deepcopy(self.manifest)
            manifest[field] = 'synthetic-wrong'
            write(self.root / self.manifest_path, manifest)
            hash_value = file_hash(self.root / self.manifest_path)
            self.stage['frozen_manifest_sha256'] = self.receipt['artifact_hashes'][self.manifest_path] = self.review_task['input_hashes'][self.manifest_path] = hash_value
            self.seal()
            with self.subTest(field=field), self.assertRaisesRegex(GateError, 'revision/author'):
                self.check()


class PatronIdentityTests(unittest.TestCase):
    setUp = pipeline.PipelineTests.setUp
    street = repair.RepairTests.street
    add = repair.RepairTests.add
    patron = repair.RepairTests.patron

    def multiple(self, duplicate=False, changed=False):
        patron, identity, bio, dedication = self.patron()
        patron['value']['kind'] = dedication['value']['kind'] = 'multiple_people'
        second = copy.deepcopy(patron['value']['people'][0])
        if not duplicate:
            second['person_id'] = 'SYNTHETIC-Q'
            second['name'] = 'SYNTHETIC SECOND PERSON'
            for old in (identity, bio):
                dep = copy.deepcopy(old)
                dep['claim_id'] += ':second'
                dep['value']['person_id'] = second['person_id']
                if dep['claim_type'] == 'person_identity': dep['value']['name'] = second['name']
                self.base['claims'].append(dep)
            second['claim_ids'] = [identity['claim_id'] + ':second', bio['claim_id'] + ':second']
            dedication['value']['person_ids'].append(second['person_id'])
        elif changed:
            second['name'] = 'SYNTHETIC DIFFERENT LABEL FOR SAME ID'
            second['claim_ids'] = list(reversed(second['claim_ids']))
        patron['value']['people'].append(second)
        return patron, dedication

    def test_duplicate_identical_or_changed_person_id_rejected_in_validation_build_and_cli(self):
        pristine = copy.deepcopy(self.base)
        for changed in (False, True):
            self.base = copy.deepcopy(pristine)
            self.multiple(duplicate=True, changed=changed)
            for status in ('verified', 'unreviewed'):
                next(c for c in self.base['claims'] if c['claim_type'] == 'patronage')['status'] = status
                for validate in (lambda: validate_bundle(self.base), lambda: build(self.base, [])):
                    with self.subTest(changed=changed, status=status), self.assertRaises(GateError):
                        validate()
            write(self.root / 'duplicate.json', self.base)
            result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(PROJECT / 'scripts/validate_curation.py'), 'bundle', str(self.root / 'duplicate.json')],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_two_distinct_people_with_distinct_proofs_publish_once_each(self):
        patron, _ = self.multiple()
        validate_bundle(self.base)
        props = build(self.base, [])['krakow_streets.geojson']['features'][0]['properties']
        self.assertEqual(props['patron'], patron['value'])
        self.assertEqual(props['patron'], props['patronage'])
        self.assertEqual([p['person_id'] for p in props['patron']['people']], ['SYNTHETIC-P', 'SYNTHETIC-Q'])

    def test_dedication_list_must_match_all_distinct_people(self):
        _, dedication = self.multiple()
        for ids in (['SYNTHETIC-P'], ['SYNTHETIC-P', 'SYNTHETIC-P'], ['SYNTHETIC-P', 'SYNTHETIC-OTHER']):
            dedication['value']['person_ids'] = ids
            with self.subTest(ids=ids), self.assertRaises(GateError):
                build(self.base, [])

    def test_duplicate_claim_reference_lists_rejected_by_schema(self):
        patron, _, _, _ = self.patron()
        for list_value in (patron['value']['identity_claim_ids'], patron['value']['people'][0]['claim_ids']):
            list_value.append(list_value[0])
            with self.assertRaises(GateError):
                schema_check('patronage', patron['value'])
            list_value.pop()
