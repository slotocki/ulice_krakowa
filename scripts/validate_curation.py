"""Offline validators. Every unmet technical gate exits nonzero."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from curation.core import read, schema_check, validate_bundle, validate_registry, retention, GateError
from curation.packages import load_package, validate_tasks
from curation.audit import validate_audit


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("schema"); s.add_argument("name"); s.add_argument("path")
    for name in ("bundle", "registry", "tasks"):
        s = sub.add_parser(name); s.add_argument("path")
    s = sub.add_parser("package"); s.add_argument("path"); s.add_argument("--tasks", required=True); s.add_argument("--root", required=True); s.add_argument("--input-root", required=True)
    s = sub.add_parser("retention"); s.add_argument("before"); s.add_argument("after")
    s = sub.add_parser("audit"); s.add_argument("directory"); s.add_argument("--bundle", required=True); s.add_argument("--renderer", required=True); s.add_argument("--root", required=True)
    a = p.parse_args()
    try:
        result = None
        if a.command == "schema": schema_check(a.name, read(a.path))
        elif a.command == "bundle": validate_bundle(read(a.path))
        elif a.command == "registry": validate_registry(read(a.path))
        elif a.command == "tasks": validate_tasks(read(a.path))
        elif a.command == "package": load_package(a.path, read(a.tasks), a.root, a.input_root)
        elif a.command == "retention": result = retention(read(a.before), read(a.after))
        elif a.command == "audit":
            directory = Path(a.directory)
            scope, coverage = read(directory / "scope_manifest.json"), read(directory / "coverage.json")
            batches = {}
            for assignment in scope["assignments"]:
                batch_id = assignment["batch_id"]
                revisions = [x for x in (directory / "batches" / batch_id).iterdir() if x.is_dir()]
                require_one = len(revisions) == 1
                if not require_one: raise GateError("provide one immutable selected revision per batch in validation directory")
                r = revisions[0]
                batches[batch_id] = {name: read(r / (name + ".json")) for name in ("batch_manifest", "results", "findings", "progress", "review")}
                batches[batch_id]["report_path"] = (r / "REPORT.md").resolve().relative_to(Path(a.root).resolve()).as_posix()
            result = validate_audit(scope, batches, coverage, read(a.bundle), read(a.renderer), a.root)
        print("REPORT_ACCEPTED" if a.command == "audit" else "PASS", a.command, result if result else "")
        # Accepted complete reports may contain errors; the publication gate must fail separately.
        if a.command == "audit" and not result["publication_ready"]:
            print("G-AUDIT-ALL FAIL: reports accepted, publication requirements unmet", file=sys.stderr)
            return 1
    except (GateError, OSError, ValueError, KeyError, TypeError) as e:
        print("FAIL", a.command, str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
