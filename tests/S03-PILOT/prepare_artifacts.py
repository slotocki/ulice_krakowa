"""Reproduce candidate research operations and technical gate records; never accept them."""
import copy
import difflib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.curation.core import read, write, file_hash, digest, schema_check, validate_bundle, retention, GateError
from scripts.curation.packages import dependency_check, validate_tasks
from scripts.curation.build import accepted_base
from scripts.curation.pilot_migration import source, claim, evidence, pending, READ_AT

R = ROOT / 'data/curation/patches/S03-PILOT/r01'
B = read(R / 'candidate_final_01/candidate_bundle.json')
CARD = read(R / 'task_card_entry.json')


def observed_evidence(sid, section, page_printed, page_file, text, method='scan', negative=False):
    e = evidence(sid, section, text, 'negative_search' if negative else 'paraphrase', method,
                 'Visual inspection limited to the named original pages; no full corpus/city-act search' if negative else None)
    e['locator'].update(page_printed=page_printed, page_file=page_file)
    return e


def main():
    historical = source('pilot:drk1912', 'Dziennik rozporządzeń dla stoł. król. miasta Krakowa, XXXIII rocznik 1912',
                        'https://jbc.bj.uj.edu.pl/Content/129211/PDF/NDIGCZAS002329_1912.pdf', 'scan', file_hash(R / 'originals/drk_1912.pdf'))
    historical.update(author_or_authority='Gmina miasta Krakowa', edition='XXXIII rocznik 1912; imprint on title page 1913',
                      entity_keys=['krk:001484'])
    historical['publication_date'] = {'precision': 'year', 'start': 1913, 'end': None, 'original_label': '1913 (title-page imprint)'}
    modern = source('pilot:dz03-213-2016', 'Uchwała Nr XXIV/213/2016 Rady Dzielnicy III Prądnik Czerwony',
                    'https://www.bip.krakow.pl/plik.php?mode=shw&new=t&wer=0&zid=167197', 'adopted_act', file_hash(R / 'originals/dz03_xxiv_213_2016.pdf'))
    modern.update(author_or_authority='Rada Dzielnicy III Prądnik Czerwony', authority='Rada Dzielnicy III Prądnik Czerwony',
                  number='XXIV/213/2016', entity_keys=['krk:002902'])
    modern['dates']['adopted'] = {'precision': 'day', 'start': '2016-10-18', 'end': None, 'original_label': '18 października 2016 roku'}
    e1 = observed_evidence(historical['source_id'], 'Dzielnica XX Dąbie, naming table, row Mogilska', '99', 113,
                          'The table pairs the historical road description with the name Mogilska; continuity with the full current geometry remains unreviewed.')
    e2 = observed_evidence(modern['source_id'], '§1', None, 1,
                          'The district council asks the City Council to name a park; this source does not itself establish a City Council naming act.')
    e3 = observed_evidence(modern['source_id'], 'Uzasadnienie', None, 1,
                          'The justification associates the proposed park name with a poem and the local carriage driver. It does not establish direct dedication to the poet.')
    candidates = [
        claim('pilot:mogilska:attestation', 'krk:001484', 'pilot_claims', {'finding': 'historical_name_attestation_candidate',
              'name': 'Mogilska', 'document_volume_year': 1912, 'current_geometry_continuity': 'unresolved'}, [e1]),
        claim('pilot:mogilska:historical-district', 'krk:001484', 'pilot_claims', {'finding': 'historical_district_candidate',
              'label': 'XX Dąbie', 'modern_district_assignment': None}, [copy.deepcopy(e1)]),
        claim('pilot:park:district-request', 'krk:002902', 'pilot_claims', {'finding': 'district_council_request',
              'proposed_name': 'Park Zaczarowanej Dorożki', 'source_adopted_date': '2016-10-18', 'establishes_city_naming': False,
              'exact_current_entity_extent_match': 'unresolved'}, [e2]),
        claim('pilot:park:indirect-name', 'krk:002902', 'pilot_claims', {'finding': 'indirect_name_candidate',
              'direct_dedication_to_poet_established': False}, [e3]),
        claim('pilot:park:naming-date-unresolved', 'krk:002902', 'pilot_claims', {'finding': 'city_naming_date_unresolved',
              'date': {'precision': 'unknown', 'start': None, 'end': None, 'original_label': None},
              'reason': 'Checked district act requests a name; it cannot establish the final city act, current area match or date.'},
              [observed_evidence(modern['source_id'], '§1 and Uzasadnienie; absence of final City Council naming act in this document', None, 1,
                                None, negative=True)], 'unresolved')]
    ops = [{'op_id': 'source:' + s['source_id'], 'target': 'source', 'action': 'put', 'key': s['source_id'],
            'before_hash': None, 'before': None, 'after': s} for s in (historical, modern)]
    ops.extend({'op_id': c['claim_id'], 'target': 'claim', 'action': 'put', 'key': c['claim_id'], 'before_hash': None, 'before': None, 'after': c} for c in candidates)
    proposals = {'operations': ops, 'identity_decisions': []}
    evid = {'sources': [historical, modern], 'claims': candidates}
    schema_check('proposals', proposals); schema_check('package_evidence', evid)
    # Validate a hypothetical candidate addition in memory; never apply an accepted package.
    draft = copy.deepcopy(B); draft['sources'].extend(evid['sources']); draft['claims'].extend(candidates); validate_bundle(draft)
    write(R / 'proposals.json', proposals); write(R / 'evidence.json', evid)
    write(R / 'proposal_validation.json', {'schema': 'PASS', 'candidate_bundle_semantics': 'PASS', 'independent_acceptance': False,
          'operations': len(ops), 'claims': len(candidates), 'sources': 2, 'legacy_claims_status': 'unreviewed', 'real_integration': 'BLOCKED'})
    write(R / 'review.pending.json', pending('Independent REV-S03-PILOT has not yet reviewed this frozen revision. This is not a package receipt.'))
    registry = read(ROOT / 'data/curation/tasks.json'); tasks = validate_tasks(registry)
    checks = []
    for spelling, stage in [('S02', 'S02'), ('REV-S02-R03', 'S02'), ('S01', 'S01'), ('REV-S01-R02', 'S01')]:
        t = tasks[stage]
        try:
            dependency_check({'task_id': spelling, 'review_path': t['review_artifact'], 'review_sha256': t['review_artifact_sha256']}, tasks, ROOT)
            checks.append({'call': 'dependency_check', 'dependency': spelling, 'outcome': 'PASS'})
        except GateError as exc:
            checks.append({'call': 'dependency_check', 'dependency': spelling, 'outcome': 'BLOCKED', 'reason': str(exc)})
    try:
        accepted_base(B, {'task_id': 'S03-PILOT', 'decision': 'unreviewed'}, registry, ROOT, R / 'frozen_inputs')
        raise AssertionError('Unaccepted real base must be refused')
    except GateError as exc:
        checks.append({'call': 'accepted_base', 'outcome': 'EXPECTED_REFUSAL', 'reason': str(exc), 'receipt_fabricated': False})
    write(R / 'real_contract_checks.json', {'checks': checks, 'S01_observed_technical_decision': 'accepted',
          'historical_S01_receipt_not_converted': True, 'S03_base_receipt': None, 'real_staging': 'BLOCKED',
          'next_action': 'Assign a separate formal adapter of historical S01/S00 receipts, then independent acceptance of the S03 candidate base. Register source_ids and allowed_targets for the data package before integration.'})
    write(R / 'candidate_retention.json', retention(B, B))
    before = read(R / 'candidate_final_01/original_records.json')
    write(R / 'original_to_candidate_retention.json', {'accepted': False, 'records': [{'entity_key': x['entity_key'], 'record_ref': x['record_ref'],
          'original_feature_sha256': x['canonical_sha256'], 'geometry_sha256': digest(x['feature']['geometry']), 'status': 'retained_in_archive_and_preview_geometry',
          'properties_status': 'archived_exactly_as_unreviewed_claims', 'additional_refs': [a['input_ref'] for a in B['additional'] if a['entity_key'] == x['entity_key']]} for x in before],
          'context_only_identity_keys': ['krk:000467'], 'scope_records': 24, 'additional_entries': 12})
    write(R / 'scope_criteria.json', {'fixed_keys': CARD['entity_keys'], 'naturally_present_candidates': {
          'missing_date': ['krk:000036', 'krk:001485'], 'homonym_risk': ['krk:000010', 'krk:000011'],
          'indirect_name': ['krk:001484', 'krk:002308', 'krk:002902'], 'fiction_or_legend_candidate': ['krk:002737', 'krk:002862'],
          'place': ['krk:002308'], 'roundabout': ['krk:001485'], 'legacy_id_collisions': ['most_debnicki', 'most_grunwaldzki', 'estakada_obroncow_lwowa'],
          'parks': [r['entity_key'] for r in B['records'] if r['landmark_group'] == 'parks'],
          'estates': [r['entity_key'] for r in B['records'] if r['landmark_group'] == 'estates'],
          'bridges': [r['entity_key'] for r in B['records'] if r['landmark_group'] == 'bridges'],
          'modern_act': ['krk:002902'], 'boundary_candidate': ['krk:002913']},
          'gaps': ['No sourced direct multiple-person dedication in fixed sample; covered synthetically.',
                   'Boundary district shares not measured/accepted; Point on two synthetic districts only.',
                   'Literary-title/legend candidates are not automatically fictional-person patronage.',
                   'Exact full modern park extent and final City Council naming date remain unresolved.']})
    raw = read(R / 'browser_results.json')
    for record in B['records']:
        rows = [x for x in raw['objects'] if x['record_ref'] == record['record_ref']]
        card = {'entity_key': record['entity_key'], 'record_ref': record['record_ref'], 'status': 'unreviewed',
                'legacy_feature_sha256': record['metadata']['legacy_feature_sha256'], 'geometry': record['geometry'],
                'additional_refs': [a['input_ref'] for a in B['additional'] if a['entity_key'] == record['entity_key']],
                'UI': rows, 'research_claim_ids': [c['claim_id'] for c in candidates if c['entity_key'] == record['entity_key']],
                'research_limit': 'Two original documents only; this individual card is not a full S08 audit or independent receipt.'}
        write(R / 'objects' / (record['entity_key'].replace(':', '_') + '.json'), card)
    deterministic = {}
    for p in (R / 'candidate_final_01').rglob('*'):
        if p.is_file():
            rel = p.relative_to(R / 'candidate_final_01')
            hashes = [file_hash(R / ('candidate_final_0' + str(i)) / rel) for i in (1, 2, 3)]
            deterministic[rel.as_posix()] = {'hashes': hashes, 'identical': len(set(hashes)) == 1}
    synthetic_hashes = {p.name: {'before': file_hash(p), 'reproduction': file_hash(R / 'synthetic_environment/staging/build_02' / p.name)}
                        for p in (R / 'synthetic_environment/staging/build_01').iterdir()}
    write(R / 'determinism.json', {'real_candidates': deterministic, 'synthetic_staging': synthetic_hashes, 'real_accepted_staging': 'BLOCKED'})
    unchanged = {p: {'entry': spec['expected'], 'current': file_hash(ROOT / p), 'unchanged': spec['expected'] == file_hash(ROOT / p)}
                 for p, spec in read(R / 'candidate_final_01/input_hash_checks.json').items() if not p.startswith(('js/', 'index.html', 'css/'))}
    write(R / 'preservation.json', {'protected_assigned_inputs': unchanged, 'tasks_modified_by_author': False, 'coverage_modified_by_author': False,
          'shared_entities_sources_claims_master_written': False, 'initial_attempts': 'import_01/import_02/reproduction_03 used an erroneous future access checkpoint; final_import_01..03 corrected time but pinned only three baselines. Both retained as superseded unaccepted technical attempts; current candidate_final_01..03 pins all 17 assigned inputs.'})
    diffs = []
    for p, old in [('js/app.js', 'app.js'), ('js/render_utils.js', 'render_utils.js'), ('js/i18n.js', 'i18n.js'), ('index.html', 'index.html')]:
        diffs.extend(difflib.unified_diff((R / 'entry_frontend' / old).read_text(encoding='utf-8-sig').splitlines(True),
                                       (ROOT / p).read_text(encoding='utf-8-sig').splitlines(True), fromfile='a/' + p, tofile='b/' + p))
    for p in [ROOT / 'scripts/curation/pilot_migration.py', *sorted((ROOT / 'tests/S03-PILOT').glob('*.py')), ROOT / 'tests/S03-PILOT/run_browser.cjs']:
        diffs.extend(difflib.unified_diff([], p.read_text(encoding='utf-8').splitlines(True), fromfile='/dev/null', tofile='b/' + p.relative_to(ROOT).as_posix()))
    (R / 'assigned_diff.patch').write_text(''.join(diffs), encoding='utf-8')
    print(json.dumps({'candidate_validation': 'PASS', 'research_operations': len(ops), 'real_dependency_checks': checks}, ensure_ascii=False))


if __name__ == '__main__': main()
