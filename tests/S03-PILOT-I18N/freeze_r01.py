"""Freeze only assigned r01 outputs; verify inputs and protected historical pins."""
import difflib
import hashlib
import json
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/curation/patches/S03-PILOT-I18N-FIX/r01'
TASK = 'S03-PILOT-I18N-FIX-R01'
AUTHOR = '/root/repair_s03_pilot_i18n_r01'


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def pin(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8', newline='\n')


def main():
    card = next(t for t in load('data/curation/tasks.json')['tasks'] if t['task_id'] == TASK)
    inputs = {}
    for name, expected in card['input_hashes'].items():
        actual_file = OUT / 'entry' / name if name in ['js/app.js', 'js/i18n.js'] else ROOT / name
        actual = pin(actual_file)
        assert actual['sha256'] == expected, (name, actual, expected)
        inputs[name] = {**actual, 'status': 'PASS', 'source': actual_file.relative_to(ROOT).as_posix()}
    prior_manifest_path = 'data/curation/patches/S03-PILOT-REAL-R03/revision_manifest.json'
    prior = load(prior_manifest_path)
    historical = {}
    for name, expected in prior['artifacts'].items():
        if name in ['js/app.js', 'js/i18n.js']:
            continue
        actual = pin(ROOT / name)
        assert actual == expected, (name, actual, expected)
        historical[name] = actual
    assert load('data/curation/patches/S01/r02/review_receipt.json')['decision'] == 'accepted'
    assert load('data/curation/patches/S02/r03/review.json')['decision'] == 'accepted'
    assert load('data/curation/patches/S03-PILOT-REAL-R03/review_receipt.json')['gates']['G-I18N'] == 'needs_changes'
    results = load('data/curation/patches/S03-PILOT-I18N-FIX/r01/browser_results.json')
    assert results['status'] == 'PASS' and len(results['objects']) == 144
    assert len(results['fixtures']) == 100 and len(results['counts']) == 20
    assert len(results['responsive']) == 15
    for key in ['page_errors', 'console_errors', 'map_errors', 'local_http_errors']:
        assert results[key] == []
    assert {r['entity_key'] for r in results['objects']} == set(card['entity_keys'])
    for name in ['js/app.js', 'js/i18n.js']:
        target = OUT / 'code_snapshot' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    write('input_verification.json', {'task_id': TASK, 'status': 'PASS', 'input_hashes': inputs,
        'historical_manifest': prior_manifest_path, 'historical_artifacts_checked': historical,
        'mutable_tasks_observed': pin(ROOT / 'data/curation/tasks.json'),
        'limitations': 'Historical pins compare current bytes to preexisting exact r03 manifest; mutable tasks are observed provenance, not frozen artifact.'})
    # Record current shared-workspace changes; do not use HEAD as the entry code baseline.
    status = subprocess.run(['git', 'status', '--short'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8')
    (OUT / 'workspace_status.txt').write_text(status, encoding='utf-8', newline='\n')
    contract = f'''# {TASK} — CONTRACT r01

Author `{AUTHOR}`. Assigned model `gpt-6.1-sol`, reasoning effort `high`, fresh dispatch. Independently measured runtime identity/effort: **unresolved**. State: **ready_for_review**. Gate: **G-I18N**, independent review required.

Scope: only `js/app.js`, `js/i18n.js`, `tests/S03-PILOT-I18N/` and this r01 output directory. The entry copies preserve exact task-card input code bytes. The repair removes invented missing category text and hides the empty badge. Present category values retain the existing localized content and visibility on every language change. Rendering creates no category data/fact.

The complete object/street/landmark counter uses PL/EN/DE translations and explicit `pl-PL`, `en-GB`, `de-DE` numeric formatting. Independent noun labels avoid singular/plural agreement problems. The street-only counter follows the same rule. Locale changes refresh the selected drawer and counter through the existing listener.

UI checks use current repaired code and exact frozen full base (2763 streets + 150 landmarks) through an isolated read-only localhost server. Exact HTTP bytes of the real staging 12+12 features replace only their scoped representations in memory; all 2889 other features remain exact. The trusted presentation adapter projects chronology and resolves pilot entity links without granting reviewed status. The real staging directory is immutable input. Runtime rollback restores full datasets, map sources, search and default adapter.

Forbidden masters, canonical entity/source/claim registries, ledger files, accepted staging and archived revisions are read-only. `tasks.json` and review receipts are not written. This result grants no gate acceptance, migration authorization or publication permission. Independent reviewer: `/root/review_s03_pilot_i18n_r01` / `REV-S03-PILOT-I18N-FIX-R01`.

`assigned_diff.patch` is the code repair against exact entry bytes plus textual additions for the new tests, report, contract, input checks and browser evidence. Snapshot copies and PNGs are pinned directly by the manifest. The diff excludes itself, workspace_status and revision_manifest to avoid cycles and redundant snapshots. The manifest pins every output except itself, both working code files, tests, exact card inputs (via entry copies for code) and all historical context pins. Mutable tasks are observed provenance only. A manifest cannot hash itself; its final hash is handed to the coordinator separately.
'''
    (OUT / 'CONTRACT.md').write_text(contract, encoding='utf-8', newline='\n')
    codes = {name: pin(ROOT / name) for name in ['js/app.js', 'js/i18n.js']}
    report = f'''# {TASK} — REPORT r01

**ready_for_review**; author `{AUTHOR}`; assigned `gpt-6.1-sol/high` with fresh dispatch. Runtime model identity and effort are **unresolved**, not independently measured. G-I18N requires independent acceptance; no reviewer receipt was created.

F01 is repaired by removing the inherited `Ogólna` default and hiding `drawer-category` when localized content is empty. Every real pilot feature lacks public category and stays unchanged. Present categories reappear and retain their PL/EN/DE text. F02 is repaired by translating the entire count badge, using locale-specific number grouping and independent noun labels. PL four-digit counts follow `pl-PL` (2913); English is 2,913 and German 2.913. Polish larger counts use nonbreaking spaces.

Only the two assigned UI files changed. Exact initial input copies are in `entry/js/`; repaired copies are in `code_snapshot/js/`. Existing shared workspace changes were inspected and preserved (`workspace_status.txt`); the 28 tracked changed files include preceding agents' accepted work. No reset or blanket replacement was used. {len(inputs)} task input hashes match their required bytes, using exact entry copies for the two repaired files. {len(historical)} existing historical manifest artifacts match their pins, including all nine immutable real staging files and frozen inputs. This proves present pin correspondence; it does not reconstruct the historical write sequence. The mutable task-registry hash is provenance only.

Actual final commands:

```powershell
$env:NODE_PATH='C:/Users/Slwstr/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
node tests/S03-PILOT-I18N/run_browser_r01.cjs
node --check js/app.js
node --check js/i18n.js
node --check tests/S03-PILOT-I18N/run_browser_r01.cjs
git diff --check -- js/app.js js/i18n.js
python -X utf8 -B tests/S03-PILOT-I18N/freeze_r01.py
python -X utf8 -B scripts/validate_curation.py schema revision_manifest data/curation/patches/S03-PILOT-I18N-FIX/r01/revision_manifest.json
```

Real Microsoft Edge {results['browser_version']}, headless Playwright, MapLibre WebGL2: final replay exit 0. It served the exact frozen full 2763+150 baseline and fetched/hashed exact real staging HTTP bytes, then overlaid exactly 24 features. All other 2889 features remain identical. No staging input file or master was rewritten. This is an isolated UI overlay, not production integration.

Observed assertions: **144 drawer rows** (24 entities × PL/EN/DE × 390/1440), every category empty/hidden, localized title, unknown date, working search and unchanged properties with no created category. **100 category fixture rows** cover all 20 distinct baseline category values, a complete three-language synthetic category, and four absent/null/empty fixtures through PL→EN→DE→PL switching. Missing→present→missing transitions restore visibility correctly. **20 count cases** cover complete real counts, street-only, singular, zero and larger numbers in all languages plus return to PL. Each expected full string is independently literal in the test. **15 responsive cases** cover PL/EN/DE at 390/1280/1440/1600/1920, real typed search/click selection, usable input/filter bounds, no document overflow or search/control overlap and **60 real select/filter changes**. All passed.

Final browser result has zero page errors, console errors, map errors and local HTTP errors. Six screenshots were saved after the drawer animation and visually inspected for the missing category and translated drawer. The inherited badge has existing CSS ellipsis on desktop and is hidden on mobile; its full localized textContent is checked. External tile coverage is not an acceptance claim. No new site publication or data verification occurred.

Runtime rollback compares exact serialized base JSON and map-source data, restores search count 2913 and default adapter/entity resolver, then performs another real Mogilska search/click. Streets JSON SHA256 `{results['rollback']['streets_sha256']}`; landmarks JSON SHA256 `{results['rollback']['landmarks_sha256']}`. These are serialization hashes, distinct from source-file hashes.

Initial sandbox Edge launch failed before checks; approved execution outside the sandbox succeeded. Earlier harness attempts failed because JSON geometry key order differed, rollback passed an incomplete adapter, and the browser requested an absent favicon. The harness now compares geometry type/coordinates, restores the documented default adapter, and returns HTTP 204 for the optional favicon. Those attempts are not counted as PASS. The final expanded replay includes large-number cases and screenshots after animation, and exited 0.

Repaired output hashes:

| File | Bytes | SHA256 |
|---|---:|---|
''' + '\n'.join(f'| `{name}` | {value["bytes"]} | `{value["sha256"]}` |' for name, value in codes.items()) + '''

Every report, contract, diff, screenshot, evidence JSON, entry/snapshot, test and required immutable input is pinned by `revision_manifest.json`. Hashes are exact raw bytes. No self-acceptance, tasks update or reviewer receipt is part of this revision.
'''
    (OUT / 'REPORT.md').write_text(report, encoding='utf-8', newline='\n')
    pieces = []
    for name in ['js/app.js', 'js/i18n.js']:
        before = (OUT / 'entry' / name).read_text(encoding='utf-8').splitlines(keepends=True)
        after = (ROOT / name).read_text(encoding='utf-8').splitlines(keepends=True)
        pieces.extend(difflib.unified_diff(before, after, fromfile='a/' + name, tofile='b/' + name))
    additions = list((ROOT / 'tests/S03-PILOT-I18N').glob('*')) + [OUT / name for name in ['REPORT.md','CONTRACT.md','input_verification.json','browser_results.json']]
    for file in additions:
        if not file.is_file():
            continue
        pieces.extend(difflib.unified_diff([], file.read_text(encoding='utf-8').splitlines(keepends=True), fromfile='/dev/null', tofile='b/' + file.relative_to(ROOT).as_posix()))
    (OUT / 'assigned_diff.patch').write_text(''.join(pieces), encoding='utf-8', newline='\n')
    paths = set(historical) | {'js/app.js','js/i18n.js', prior_manifest_path}
    paths |= {p.relative_to(ROOT).as_posix() for p in OUT.rglob('*') if p.is_file() and p.name != 'revision_manifest.json'}
    paths |= {p.relative_to(ROOT).as_posix() for p in (ROOT / 'tests/S03-PILOT-I18N').rglob('*') if p.is_file()}
    paths |= {name for name in card['input_hashes'] if name not in ['js/app.js','js/i18n.js']}
    manifest = {'task_id':TASK, 'revision':'r01', 'status':'ready_for_review', 'author_id':AUTHOR,
        'model':{'id':'gpt-6.1-sol','reasoning_effort':'high'}, 'runtime_model':'unresolved',
        'acceptance_gate':'G-I18N', 'independent_review_required':True,
        'input_hashes':card['input_hashes'], 'mutable_task_registry_observed':pin(ROOT / 'data/curation/tasks.json'),
        'artifacts':{name:pin(ROOT / name) for name in sorted(paths)}}
    write('revision_manifest.json', manifest)
    for name, expected in manifest['artifacts'].items():
        assert pin(ROOT / name) == expected, name
    print(json.dumps({'status':'ready_for_review', 'inputs_checked':len(inputs), 'historical_pins_checked':len(historical),
        'artifact_pins':len(paths), 'final_hashes':{name:pin(OUT / name) for name in ['REPORT.md','CONTRACT.md','assigned_diff.patch','revision_manifest.json']},
        'code_hashes':codes}, indent=2))


if __name__ == '__main__':
    main()
