"""Ponowna projekcja plikow publicznych z gotowego bundle (gdy zmienil sie tylko kod projekcji). reproject.py <rel> [<rel zrodlowy>]
Z drugim argumentem powstaje nowe wydanie z bundle wydania zrodlowego."""
import json, sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import release_projection as R
from validate_labels import S, merged
rel = sys.argv[1]; out = R.ROOT / 'staging' / rel; src = R.ROOT / 'staging' / sys.argv[-1]; assert src == out or not out.exists(), out; L = lambda p: json.loads(p.read_text(encoding='utf-8'))
man, bundle, ret = L(src / 'release_manifest.json'), L(src / 'audit/bundle.json'), L(src / 'audit/retention.json'); assert R.digest(bundle) == man['bundle_sha256']
info = {}
for bid in L(S / 'batches/index.json'):
    D = {d['ref']: d for d in L(S / f'batches/{bid}.json')}
    for it in merged(bid)[0]:
        if 'homonym_risk' in (it.get('flags') or []) and it['patronage']['basis'] == 'document': it['patronage']['basis'] = 'name_only'  # jak w assemble.py
        info[it['ref']] = {'item': it, 'dossier': D[it['ref']]}
E = R.ROOT / 'data/curation/evidence'; disp = {x['legacy_ref'] for x in L(E / 'geometry/display_names.json')['items']}; un = {x['legacy_ref'] for x in L(E / 'landmarks/positions.json')['items'] if x['decision'] == 'unresolved'}
R.write_release(out, bundle, ret, info, None, rel, man['generated_at'], disp, un)
