"""Public command: build an immutable staging directory, never master."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from curation.build import staging
from curation.core import GateError


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--base-review", required=True)
    p.add_argument("--tasks", required=True)
    p.add_argument("--package", action="append", default=[])
    p.add_argument("--output", required=True)
    p.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    p.add_argument("--input-root", required=True)
    a = p.parse_args()
    try:
        result = staging(a.base, a.base_review, a.tasks, a.package, a.output, a.root, a.input_root)
        print("G-BUILD PASS (staging only):", result["output_sha256"])
    except (GateError, OSError, ValueError, KeyError, TypeError) as e:
        print("G-BUILD FAIL:", str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
