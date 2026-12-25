"""Instalacja wydania ze staging do katalogu roboczego (bez publikacji) i cofniecie.
install_release.py install <release_id> | rollback <release_id> | verify <release_id>"""
import hashlib, json, os, shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; cmd, rel = sys.argv[1:3]
REL = ROOT / 'staging' / rel; BK = ROOT / 'data/curation/backups' / rel
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
man = json.loads((REL / 'release_manifest.json').read_text(encoding='utf-8')); files = [f for f in man['files'] if f.startswith('data/')]
def put(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True); tmp = dst.with_name(dst.name + '.tmp-install'); shutil.copyfile(src, tmp); os.replace(tmp, dst)
def check():
    bad = [f for f in files if not (ROOT / f).exists() or sha(ROOT / f) != man['files'][f]['sha256']]; print('zgodne' if not bad else 'NIEZGODNE', bad); return not bad
if cmd == 'install':
    bad = [f for f in man['files'] if sha(REL / f) != man['files'][f]['sha256']]; assert not bad, f'staging uszkodzony: {bad}'
    if not (BK / 'backup.json').exists():
        idx = {}
        for f in files:
            p = ROOT / f; idx[f] = sha(p) if p.exists() else None
            if p.exists(): put(p, BK / f)
        assert all(v is None or sha(BK / f) == v for f, v in idx.items())
        (BK / 'backup.json').write_text(json.dumps({'release_id': rel, 'created': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'files': idx}, indent=1), encoding='utf-8')
    for f in files: put(REL / f, ROOT / f)
    sys.exit(0 if check() else 1)
if cmd == 'rollback':
    idx = json.loads((BK / 'backup.json').read_text(encoding='utf-8'))['files']
    for f, v in idx.items():
        if v: assert sha(BK / f) == v, f; put(BK / f, ROOT / f)
        elif (ROOT / f).exists(): (ROOT / f).unlink()
    print('przywrócono', len(idx)); sys.exit(0 if all((v is None and not (ROOT / f).exists()) or (v and sha(ROOT / f) == v) for f, v in idx.items()) else 1)
sys.exit(0 if check() else 1)
