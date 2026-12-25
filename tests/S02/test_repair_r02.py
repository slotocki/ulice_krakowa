"""Regression reproductions for independent REV-S02 r01 findings R01-R08."""
import copy
import subprocess
import sys
import unittest

from fixtures import claim, UNKNOWN, review, audit_environment, bind_dependency
import test_pipeline as pipeline
from curation.core import GateError, validate_bundle, digest, read, write, file_hash, retention, schema_check
from curation.build import build, accepted_base
from curation.packages import load_package, dependency_check, validate_tasks
from curation.audit import validate_audit
from curation.registry import allocate


class RepairTests(unittest.TestCase):
    setUp = pipeline.PipelineTests.setUp
    reseal = pipeline.PipelineTests.reseal

    def street(self):
        return next(r for r in self.base['records'] if r['collection'] == 'streets')

    def add(self, kind, value, key=None, linked=False):
        r = self.street()
        c = claim('synthetic:repair:' + kind, key or r['entity_key'], kind, copy.deepcopy(value))
        self.base['claims'].append(c)
        if linked:
            r['claim_ids'].append(c['claim_id'])
        return c

    def patron(self, suffix='person'):
        birth = {'precision': 'year', 'start': 1850, 'end': None, 'original_label': 'SYNTHETIC 1850'}
        identity = self.add('person_identity', {'person_id': 'SYNTHETIC-P', 'name': 'SYNTHETIC PERSON'})
        bio = self.add('person_biography', {'person_id': 'SYNTHETIC-P', 'text': {'pl': 'SYNTHETIC', 'en': None, 'de': None}, 'birth': birth, 'death': copy.deepcopy(UNKNOWN)})
        ded = self.add('patronage_dedication', {'kind': 'person', 'person_ids': ['SYNTHETIC-P'], 'label': None})
        patron = self.add('patronage', {'kind': 'person', 'people': [{'person_id': 'SYNTHETIC-P', 'name': 'SYNTHETIC PERSON', 'birth': birth,
                          'death': copy.deepcopy(UNKNOWN), 'claim_ids': [identity['claim_id'], bio['claim_id']]}], 'identity_claim_ids': [ded['claim_id']], 'label': None}, linked=True)
        return patron, identity, bio, ded

    def illustration(self, linked=False):
        value = {'kind': 'portrait', 'image_url': 'https://example.org/synthetic.jpg', 'file_page_url': 'https://example.org/file',
                 'author': 'SYNTHETIC', 'license_id': 'SYNTHETIC', 'license_url': 'https://example.org/license', 'credit': 'SYNTHETIC',
                 'modifications': None, 'caption': {'pl': 'SYNTHETIC', 'en': None, 'de': None}}
        identity = self.add('illustration_identity', {k: value[k] for k in ('image_url', 'kind')})
        rights = self.add('illustration_rights', {k: value[k] for k in ('image_url', 'file_page_url', 'author', 'license_id', 'license_url', 'credit', 'modifications')})
        value.update(identity_claim_id=identity['claim_id'], rights_claim_id=rights['claim_id'])
        return self.add('illustration', value, linked=linked), identity, rights

    def move_package(self, preserve):
        old = self.street()
        entity = next(e for e in self.base['registry']['entities'] if e['entity_key'] == old['entity_key'])
        new_entity = copy.deepcopy(entity)
        new_ref = {'collection': 'streets', 'id': 'renamed'}
        new_entity['legacy_refs'] = entity['legacy_refs'] + [new_ref] if preserve else [new_ref]
        new_record = copy.deepcopy(old)
        new_record.update(record_ref='streets:renamed', legacy_id='renamed')
        def op(op_id, target, key, before, after):
            return {'op_id': op_id, 'target': target, 'action': 'delete' if after is None else 'put', 'key': key,
                    'before_hash': digest(before) if before is not None else None, 'before': before, 'after': after}
        ops = [op('entity', 'entity', entity['entity_key'], entity, new_entity), op('old', 'record', old['record_ref'], old, None),
               op('new', 'record', new_record['record_ref'], None, new_record)]
        proposals = {'operations': ops, 'identity_decisions': [{'decision_id': 'synthetic:move', 'kind': 'move',
                     'before_hashes': {old['record_ref']: digest(old)}, 'after_hashes': {new_record['record_ref']: digest(new_record)},
                     'entity_keys': [old['entity_key']], 'claim_ids': ['synthetic:created'], 'reason': 'SYNTHETIC ID change', 'review': review()}]}
        write(self.package_dir / 'proposals.json', proposals)
        write(self.package_dir / 'evidence.json', {'claims': [], 'sources': []})
        manifest = read(self.package_dir / 'manifest.json')
        manifest['allowed_targets'] = ['entity', 'record']
        self.tasks['tasks'][1]['allowed_targets'] = ['entity', 'record']
        write(self.package_dir / 'manifest.json', manifest)
        receipt = read(self.package_dir / 'review.json')
        receipt['operations'] = [{'op_id': o['op_id'], 'decision': 'accepted', 'reason': 'SYNTHETIC'} for o in ops]
        write(self.package_dir / 'review.json', receipt)
        self.reseal()
        write(self.root / 'tasks.json', self.tasks)

    def cli_build(self, name):
        output = self.root / 'staging' / name
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(pipeline.PROJECT / 'scripts/build_staging.py'),
            '--base', str(self.root / 'base.json'), '--base-review', str(self.root / 'base_review.json'), '--tasks', str(self.root / 'tasks.json'),
            '--package', str(self.package_dir), '--root', str(self.root), '--input-root', str(self.root), '--output', str(output)], capture_output=True, text=True)
        return result, output

    def test_R01_full_cli_rejects_street_park_link_reassignment(self):
        self.move_package(False)
        result, output = self.cli_build('rejected-move')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('historical legacy reference removed', result.stderr)
        self.assertFalse(output.exists())

    def test_R01_full_cli_preserves_old_collision_links_after_move(self):
        self.move_package(True)
        result, output = self.cli_build('accepted-synthetic-move')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        after = read(output / 'bundle.json')
        self.assertEqual(after['registry']['legacy_links']['similar'], self.base['registry']['legacy_links']['similar'])
        self.assertEqual(after['registry']['legacy_map']['streets:similar'], self.street()['entity_key'])
        self.assertTrue(read(output / 'retention.json')['passed'])
        self.assertIn('legacy_link', {r['kind'] for r in read(output / 'retention.json')['rows']})

    def test_R01_retention_rejects_link_preference_and_choice_loss(self):
        for change in ('preferred', 'choices', 'mapping'):
            with self.subTest(change=change):
                after = copy.deepcopy(self.base)
                link = after['registry']['legacy_links']['similar']
                if change == 'preferred': link['preferred'] = after['registry']['legacy_map']['landmarks:similar']
                elif change == 'choices': link['choices'] = [link['preferred']]
                else: after['registry']['legacy_map']['streets:similar'] = after['registry']['legacy_map']['landmarks:similar']
                with self.assertRaisesRegex(GateError, 'G-RETENTION'):
                    retention(self.base, after)

    def test_R01_allocator_preserves_park_preference_when_street_added(self):
        streets, landmarks, additional = copy.deepcopy(self.inputs)
        street = streets['features'].pop()
        registry = allocate(streets, landmarks, additional, self.base['baseline_hashes'])
        old_link = copy.deepcopy(registry['legacy_links']['similar'])
        streets['features'].append(street)
        updated = allocate(streets, landmarks, additional, self.base['baseline_hashes'], registry)
        self.assertEqual(updated['legacy_links']['similar']['preferred'], old_link['preferred'])
        self.assertTrue(set(old_link['choices']).issubset(updated['legacy_links']['similar']['choices']))

    def test_R02_orphan_illustration_dependencies_rejected(self):
        c, identity, rights = self.illustration()
        for dep, field, value in [(identity, 'status', 'unreviewed'), (rights, 'status', 'rejected'),
                                  (identity, 'entity_key', self.base['registry']['legacy_map']['landmarks:similar']), (rights, 'claim_type', 'person_identity')]:
            original = dep[field]
            dep[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(GateError):
                build(self.base, [])
            dep[field] = original

    def test_R02_orphan_valid_illustration_excluded_from_catalog(self):
        self.illustration()
        self.assertEqual(build(self.base, [])['published_sources.json']['illustrations'], [])

    def test_R02_linked_illustration_matches_catalog(self):
        c, _, _ = self.illustration(True)
        outputs = build(self.base, [])
        self.assertEqual(outputs['published_sources.json']['illustrations'], [c['value']])
        self.assertEqual(outputs['krakow_streets.geojson']['features'][0]['properties']['illustrations'], [c['value']])

    def test_R02_rights_must_cover_same_file(self):
        _, _, rights = self.illustration()
        rights['value']['image_url'] = 'https://example.org/other.jpg'
        with self.assertRaisesRegex(GateError, 'different file'):
            validate_bundle(self.base)

    def test_R03_biography_status_person_entity_and_date_rejected(self):
        patron, identity, bio, dedication = self.patron()
        pristine = copy.deepcopy(self.base)
        for field, value in [('status', 'unreviewed'), ('status', 'rejected'), ('entity_key', self.base['registry']['legacy_map']['landmarks:similar'])]:
            bio[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(GateError): validate_bundle(self.base)
            self.base = copy.deepcopy(pristine)
            bio = next(c for c in self.base['claims'] if c['claim_type'] == 'person_biography')
        bio['value']['person_id'] = 'SYNTHETIC-OTHER'
        with self.assertRaisesRegex(GateError, 'different person'): validate_bundle(self.base)
        bio['value']['person_id'] = 'SYNTHETIC-P'
        bio['value']['birth']['start'] = 1851
        with self.assertRaisesRegex(GateError, 'matching verified biography'): validate_bundle(self.base)

    def test_R03_wrong_dedication_role_rejected(self):
        patron, _, _, _ = self.patron()
        patron['value']['identity_claim_ids'] = ['synthetic:created']
        with self.assertRaisesRegex(GateError, 'role mismatch'): validate_bundle(self.base)

    def test_R03_unreviewed_patron_keeps_candidate_dates_unpublished(self):
        patron, _, bio, _ = self.patron()
        patron['status'] = bio['status'] = 'unreviewed'
        props = build(self.base, [])['krakow_streets.geojson']['features'][0]['properties']
        self.assertIsNone(props['patron'])
        self.assertNotIn('patronage', props)

    def test_R03_verified_person_dates_publish(self):
        patron, _, _, _ = self.patron()
        props = build(self.base, [])['krakow_streets.geojson']['features'][0]['properties']
        self.assertEqual(props['patron'], patron['value'])
        self.assertIsNone(props['year'])

    def test_R04_all_patronage_kinds_conflict_in_either_id_order(self):
        patron, _, _, _ = self.patron()
        other = self.add('patronage', {'kind': 'none', 'people': [], 'identity_claim_ids': [], 'label': None})
        for kind in ('none', 'family', 'indirect', 'unknown', 'collective'):
            for name in ('synthetic:a-none', 'synthetic:z-none'):
                other['claim_id'] = name
                other['value']['kind'] = kind
                self.street()['claim_ids'] = [patron['claim_id'], name]
                with self.subTest(kind=kind, name=name), self.assertRaisesRegex(GateError, 'conflicting current patronage'):
                    build(self.base, [])

    def test_R04_explicit_supersession_yields_one_consistent_patronage(self):
        patron, _, _, _ = self.patron()
        other = self.add('patronage', {'kind': 'none', 'people': [], 'identity_claim_ids': [], 'label': None})
        other['claim_id'] += ':none'
        other['supersedes'] = [patron['claim_id']]
        self.street()['claim_ids'].append(other['claim_id'])
        props = build(self.base, [])['krakow_streets.geojson']['features'][0]['properties']
        self.assertIsNone(props['patron'])
        self.assertEqual(props['patronage']['kind'], 'none')

    def test_R05_point_length_and_area_without_measurement_rejected(self):
        park = next(r for r in self.base['records'] if r['landmark_group'] == 'parks')
        for metric in ('length', 'area', 'point-share'):
            original = copy.deepcopy(park['structural'])
            if metric == 'length': park['structural']['length_meters'] = 123.45
            else: park['structural']['districts'] = [{'district_id': 'SYNTHETIC-D', 'boundary_layer': 'SYNTHETIC-B', 'basis': 'area' if metric == 'area' else 'point', 'share': 0.7}]
            with self.subTest(metric=metric), self.assertRaises(GateError): build(self.base, [])
            park['structural'] = original

    def test_R05_point_measurement_with_real_scope_geometry_and_crs(self):
        park = next(r for r in self.base['records'] if r['landmark_group'] == 'parks')
        polygon = {'type': 'Polygon', 'coordinates': [[[19.9,50.0], [19.91,50.0], [19.91,50.01], [19.9,50.0]]]}
        value = {'district_id': 'SYNTHETIC-D', 'boundary_layer': 'SYNTHETIC-B', 'basis': 'area', 'share': 0.7, 'method': 'SYNTHETIC polygon intersection', 'metric_crs': 'EPSG:2180', 'geometry': polygon}
        c = self.add('district_measurement', value, park['entity_key'])
        park['structural']['metric_crs'] = 'EPSG:2180'
        park['structural']['districts'] = [{k:value[k] for k in ('district_id','boundary_layer','basis','share')} | {'measurement_claim_id': c['claim_id']}]
        validate_bundle(self.base)
        c['value']['geometry'] = park['geometry']
        with self.assertRaisesRegex(GateError, 'geometry incompatible'): validate_bundle(self.base)

    def test_R05_wrong_crs_and_historical_reference_rejected(self):
        park = next(r for r in self.base['records'] if r['landmark_group'] == 'parks')
        c = self.add('metric_measurement', {'metric': 'length_meters', 'value': 100, 'method': 'SYNTHETIC', 'metric_crs': 'EPSG:4326',
                     'geometry': self.street()['geometry']}, park['entity_key'])
        park['structural'].update(length_meters=100, length_measurement_claim_id=c['claim_id'], metric_crs='EPSG:4326')
        with self.assertRaisesRegex(GateError, 'CRS'): validate_bundle(self.base)
        park['structural'].update(length_meters=None, historical_district_claim_ids=['synthetic:created'])
        with self.assertRaisesRegex(GateError, 'role mismatch'): validate_bundle(self.base)

    def audit_reseal(self, data):
        _, batches, coverage, _ = data
        b = batches['SYNTHETIC-streets']
        b['review']['artifact_hashes']['findings.json'] = digest(b['findings'])
        b['review']['artifact_hashes']['batch_manifest.json'] = digest(b['batch_manifest'])
        for row in coverage['items']:
            if row['batch_id'] == 'SYNTHETIC-streets': row['review_sha256'] = digest(b['review'])

    def test_R06_finding_missing_unpinned_hash_and_scope_rejected(self):
        data = audit_environment(self.root, self.base, True)
        pristine = copy.deepcopy(data)
        for mutation in ('missing', 'unpinned', 'hash', 'scope'):
            data = copy.deepcopy(pristine)
            finding = data[1]['SYNTHETIC-streets']['findings']['items'][0]
            e = finding['evidence'][0]
            if mutation in ('missing','unpinned'):
                e['path'] = 'absent-source-does-not-exist.txt'
                if mutation == 'missing': data[1]['SYNTHETIC-streets']['batch_manifest']['dependencies'][e['path']] = e['sha256']
                else: (self.root / e['path']).write_text('SYNTHETIC', encoding='utf-8')
            elif mutation == 'hash': e['sha256'] = '0' * 64
            else: e['record_refs'] = ['landmarks:similar']
            self.audit_reseal(data)
            with self.subTest(mutation=mutation), self.assertRaises((GateError, OSError)):
                validate_audit(*data[:3], self.base, data[3], self.root)

    def test_R07_directed_cycles_and_self_references_rejected(self):
        a, b = self.base['registry']['entities'][:2]
        for kind in ('part_of', 'successor_of', 'split_from'):
            a['relations'] = [{'kind': kind, 'entity_key': b['entity_key'], 'claim_id': 'synthetic:created'}]
            b['relations'] = [{'kind': kind, 'entity_key': a['entity_key'], 'claim_id': 'synthetic:created'}]
            with self.subTest(kind=kind), self.assertRaisesRegex(GateError, 'cycle'): validate_bundle(self.base)
        b['relations'] = []
        a['relations'][0]['entity_key'] = a['entity_key']
        with self.assertRaisesRegex(GateError, 'self-reference'): validate_bundle(self.base)

    def test_R07_correct_relation_and_wrong_subject_role_rejected(self):
        a, b = self.base['registry']['entities'][:2]
        c = self.add('identity_relation', {'kind': 'part_of', 'entity_key': b['entity_key']}, a['entity_key'])
        a['relations'] = [{'kind': 'part_of', 'entity_key': b['entity_key'], 'claim_id': c['claim_id']}]
        validate_bundle(self.base)
        c['entity_key'] = b['entity_key']
        with self.assertRaisesRegex(GateError, 'subject/role mismatch'): validate_bundle(self.base)
        c['entity_key'] = a['entity_key']
        a['relations'][0]['claim_id'] = 'synthetic:created'
        with self.assertRaisesRegex(GateError, 'role mismatch'): validate_bundle(self.base)

    def technical_dependency(self):
        receipt = read(self.root / 'dependency_review.json')
        receipt.update(task_id='S02', review_task_id='REV-S02-R02', revision='r02', gates={'G-SCHEMA': 'accepted', 'G-BUILD': 'accepted'})
        task = self.tasks['tasks'][2]
        task.update(task_id='S02', current_revision='r02', review_task_id='REV-S02-R02', acceptance_gate='G-SCHEMA, G-BUILD')
        self.tasks['tasks'][1]['depends_on'] = ['S02']
        self.tasks['tasks'][0]['depends_on'] = ['S02']
        bind_dependency(self.root, self.tasks, receipt)
        return receipt

    def seal_dependency(self, receipt):
        write(self.root / 'dependency_review.json', receipt)
        self.tasks['tasks'][2]['review_artifact_sha256'] = file_hash(self.root / 'dependency_review.json')
        self.tasks['tasks'][3]['review_artifact_sha256'] = file_hash(self.root / 'dependency_review.json')

    def test_R08_closed_stage_receipt_serves_S03_adapter_dependency(self):
        receipt = self.technical_dependency()
        schema_check('stage_receipt', receipt)
        accepted_base(self.base, read(self.root / 'base_review.json'), self.tasks, self.root, self.root)

    def test_R08_review_task_dependency_uses_same_closed_receipt(self):
        receipt = self.technical_dependency()
        task = self.tasks['tasks'][3]
        self.tasks['tasks'][0]['depends_on'] = ['REV-S02-R02']
        self.tasks['tasks'][1]['depends_on'] = ['REV-S02-R02']
        accepted_base(self.base, read(self.root / 'base_review.json'), self.tasks, self.root, self.root)

    def test_R08_other_stale_self_review_unread_and_failed_gate_rejected(self):
        receipt = self.technical_dependency()
        pristine = copy.deepcopy(receipt)
        for field, value in [('task_id','S01'), ('review_task_id','REV-S01'), ('revision','r01'), ('reviewer_id','synthetic-author'), ('evidence_read',False),
                              ('gates',{'G-SCHEMA':'accepted','G-BUILD':'needs_changes'}), ('input_hashes',{}), ('artifact_hashes',{'seed.json':'0'*64})]:
            receipt = copy.deepcopy(pristine)
            receipt[field] = value
            self.seal_dependency(receipt)
            with self.subTest(field=field), self.assertRaises(GateError):
                accepted_base(self.base, read(self.root / 'base_review.json'), self.tasks, self.root, self.root)

    def test_R08_receipt_unknown_fields_rejected(self):
        receipt = self.technical_dependency()
        receipt['uncontrolled'] = True
        with self.assertRaisesRegex(GateError, 'stage_receipt'): schema_check('stage_receipt', receipt)
