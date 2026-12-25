"""Read-only preservation checks; writes only the S01 test result artifact."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/curation/patches/S01/r02"
ALLOWED_FILES = {"js/app.js", "js/search.js", "js/sources_hub.js", "js/drk_page.js", "js/i18n.js",
                 "js/render_utils.js", "index.html", "sources.html", "drk1912.html",
                 "docs/audits/tasks/S01/REPORT_r02.md"}
ALLOWED_PREFIXES = ("data/curation/patches/S01/", "tests/S01/")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def allowed(path):
    return path in ALLOWED_FILES or path.startswith(ALLOWED_PREFIXES)


entry = json.loads((OUT / "entry_inventory.json").read_text(encoding="utf-8"))
current = {p.relative_to(ROOT).as_posix(): digest(p) for p in ROOT.rglob("*")
           if p.is_file() and ".git" not in p.parts and not p.is_relative_to(OUT)}
changes = [p for p, old in entry.items() if current.get(p) != old]
outside = [p for p in changes if not allowed(p)]
added_outside = [p for p in current if p not in entry and not allowed(p)]
source_paths = [p for p in entry if p.startswith("data/") and not p.startswith("data/curation/")]
source_mismatches = [p for p in source_paths if current.get(p) != entry[p]]
r01_paths = [p for p in entry if p.startswith("data/curation/patches/S01/") and not p.startswith("data/curation/patches/S01/r02/")] + ["docs/audits/tasks/S01/REPORT.md"]
r01_mismatches = [p for p in r01_paths if current.get(p) != entry[p]]
syntax = []
for p in sorted(ALLOWED_FILES):
    if p.endswith(".js") and (ROOT / p).is_file():
        run = subprocess.run(["node", "--check", str(ROOT / p)], capture_output=True, text=True)
        syntax.append({"path": p, "exit_code": run.returncode, "output": run.stderr})
whitespace = []
for original in (OUT / "entry").rglob("*"):
    if not original.is_file():
        continue
    relative = original.relative_to(OUT / "entry").as_posix()
    if not (ROOT / relative).is_file():
        continue
    run = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol",
                          "diff", "--no-index", "--check", str(original), str(ROOT / relative)],
                         capture_output=True, text=True, encoding="utf-8")
    whitespace.append({"path": relative, "exit_code": run.returncode, "output": run.stdout + run.stderr})
result = {
    "task_id": "S01", "revision": "r02", "source_files_checked": len(source_paths), "source_mismatches": source_mismatches, "r01_artifacts_checked": len(r01_paths), "r01_mismatches": r01_mismatches,
    "syntax": syntax, "whitespace_vs_task_entry": whitespace,
    "s01_code_files_changed": [p for p in changes if allowed(p)],
    "outside_scope_changes_observed_during_task": outside,
    "outside_scope_new_files_observed_during_task": added_outside,
    "outside_scope_note": "Observed concurrent workspace changes, not authored or reverted by S01. Attribution is not inferred from hashes.",
    "status": "PASS" if not source_mismatches and not r01_mismatches and all(s["exit_code"] == 0 for s in syntax)
        and all(not s["output"] for s in whitespace) else "FAIL",
}
(OUT / "preservation_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"status": result["status"], "revision": "r02", "source_files_checked": len(source_paths),
                  "source_mismatches": source_mismatches, "r01_artifacts_checked": len(r01_paths), "r01_mismatches": r01_mismatches, "js_syntax_checks": len(syntax),
                  "concurrent_changed_files": len(outside), "concurrent_new_files": len(added_outside)}, ensure_ascii=False))
raise SystemExit(result["status"] != "PASS")
