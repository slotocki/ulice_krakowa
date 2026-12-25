"""Drzewo do odtworzenia odbioru zaleznosci: pliki zywe (twarde linki), a dla plikow zmienionych po odbiorze - dokladnie przypiete, zamrozone bajty.
Nie luzuje walidatora: kazda podmiana musi miec SHA256 zapisany w odbiorze."""
import json, os, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'scripts'))
from curation.core import file_hash
FROZEN = ['data/curation/patches/S03-MIGRATION/entry/frozen_inputs', 'data/curation/patches/S03-MIGRATION/entry/frozen_inputs/data/curation/patches/S03-PILOT-REAL-R04/ui_snapshot', 'data/curation/patches/S01/r02/frozen', 'data/curation/patches/S04-A/r02/entry/frozen_evidence', 'data/curation/backups/release-2026-12-24']
def lp(p): return '\\\\?\\' + str(Path(p).absolute()) if os.name == 'nt' else str(p)
def link(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    try: os.link(lp(src), lp(dst))
    except OSError: shutil.copyfile(lp(src), lp(dst))
def build_replay(tasks, deps, target, extra=()):
    T = {t['task_id']: t for t in tasks['tasks']}; seen, pins = set(), {}
    def walk(k):
        if k in seen: return
        seen.add(k); t = T[k]; ra = t.get('review_artifact')
        for d in t['depends_on']: walk(d)
        if ra and (ROOT / ra).is_file():
            r = json.loads((ROOT / ra).read_text(encoding='utf-8')); pins.setdefault(ra, set())
            for p, h in (r.get('artifact_hashes') or {}).items(): pins.setdefault(p, set()).add(h)
            for p, h in (r.get('baseline_hashes') or {}).items():
                if t.get('input_root'): pins.setdefault(t['input_root'].rstrip('/') + '/' + p, set()).add(h)
        for f in ('frozen_manifest', 'versioned_report', 'contract_revision', 'repair_diff', 'base_bundle_path'):
            if t.get(f): pins.setdefault(t[f], set())
    for d in deps: walk(d)
    if target.exists(): shutil.rmtree(lp(target))
    swapped, missing = [], []
    for p, hs in sorted(pins.items()):
        src = ROOT / p
        if hs and not (src.is_file() and file_hash(src) in hs):
            src = next((ROOT / f / p for f in FROZEN if (ROOT / f / p).is_file() and file_hash(ROOT / f / p) in hs), None)
            if src is None: missing.append(p); continue
            swapped.append(p)
        if src.is_file(): link(src, target / p)
    for p in extra: link(ROOT / p, target / p)
    return {'files': len(pins), 'swapped': swapped, 'missing': missing}
