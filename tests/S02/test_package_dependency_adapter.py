"""Loader mechanics only: real accepted S03 base, synthetic package overlay.

No synthetic package receipt has project authority. All writes stay in the
assigned dependency-fix output bundle; project tasks and accepted data are read.
"""
import copy
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "scripts"))
sys.path.insert(0, str(PROJECT / "tests/S02"))
from fixtures import environment, TIME, source, review
from curation.core import GateError, read, write, digest, file_hash, canonical, schema_check
from curation.packages import load_package, apply_package, validate_tasks, dependency_check, manifest_check
from curation.build import accepted_base
from curation.schema_definitions import runtime_schema
from jsonschema import Draft202012Validator

OUTPUT = PROJECT / "data/curation/patches/S03-MIGRATION-BASE-DEPENDENCY-FIX/r02"
BASE_ID = "S03-MIGRATION-BASE"
REVIEW_ID = "REV-S03-MIGRATION-BASE"
DEPS = ["REV-S03-MIGRATION", REVIEW_ID]


def long_path(path):
    value = str(Path(path).absolute())
    return Path("\\\\?\\" + value) if os.name == "nt" and not value.startswith("\\\\?\\") else Path(value)


def accepted_snapshot(destination):
    """Reconstruct all stage pins; changed code uses captured exact preimages."""
    registry = read(PROJECT / "data/curation/tasks.json")
    tasks = {t["task_id"]: t for t in registry["tasks"]}
    stage, adapter = tasks["S03-MIGRATION"], tasks[BASE_ID]
    receipt = read(PROJECT / stage["review_artifact"])
    pins = dict(receipt["artifact_hashes"])
    pins[stage["review_artifact"]] = stage["review_artifact_sha256"]
    pins[adapter["review_artifact"]] = adapter["review_artifact_sha256"]
    pins.update({adapter["input_root"] + "/" + p: h for p, h in adapter["input_hashes"].items()})
    sources = {}
    for relative, expected in pins.items():
        candidates = [PROJECT / relative, OUTPUT / "preimages" / relative,
                      PROJECT / adapter["input_root"] / relative]
        source = next((p for p in candidates if p.is_file() and file_hash(p) == expected), None)
        if source is None:
            raise GateError("cannot reconstruct accepted artifact: " + relative)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        # copyfile streams bytes and supports nested Windows snapshot paths.
        shutil.copyfile(source, target)
        sources[relative] = {"source": source.relative_to(PROJECT).as_posix(), "sha256": expected}
    write(destination / "data/curation/tasks.json", registry)
    return sources


def real_fixture(directory, root=PROJECT):
    registry = read(PROJECT / "data/curation/tasks.json")
    tasks = {t["task_id"]: t for t in registry["tasks"]}
    adapter = tasks[BASE_ID]
    bundle = read(root / adapter["base_bundle_path"])
    receipt = read(root / adapter["review_artifact"])
    after = source("synthetic:dependency-loader-control")
    after.update(status="unreviewed", review=review(author="synthetic:author", accepted=False))
    proposals = {"operations": [{"op_id": "synthetic:loader-control", "target": "source", "action": "put",
                   "key": after["source_id"], "before_hash": None, "before": None, "after": after}],
                 "identity_decisions": []}
    write(directory / "proposals.json", proposals)
    write(directory / "evidence.json", {"claims": [], "sources": [after]})
    (directory / "REPORT.md").write_text("SYNTHETIC loader test only, no project acceptance.\n", encoding="utf-8")
    evidence_path = (directory / "REPORT.md").relative_to(root).as_posix()
    evidence = {evidence_path: file_hash(root / evidence_path)}
    manifest = {"schema_version": "1.0.0", "package_id": "synthetic:dependency-loader-control",
                "task_id": "SYNTHETIC-DEPENDENCY-LOADER", "author_id": "synthetic:author",
                "baseline_hashes": bundle["baseline_hashes"], "evidence_hashes": evidence,
                "entity_keys": [], "claim_types": [], "source_ids": [after["source_id"]], "allowed_targets": ["source"],
                "depends_on": [{"task_id": dep, "review_path": tasks[dep]["review_artifact"],
                                "review_sha256": tasks[dep]["review_artifact_sha256"]} for dep in DEPS],
                "files_sha256": {p: file_hash(directory / p) for p in ("proposals.json", "evidence.json", "REPORT.md")}}
    write(directory / "manifest.json", manifest)
    write(directory / "review.json", {"package_id": manifest["package_id"], "package_sha256": digest(manifest),
          "reviewer_id": "synthetic:reviewer", "decision": "accepted", "reviewed_at": TIME,
          "operations": [{"op_id": "synthetic:loader-control", "decision": "accepted", "reason": "SYNTHETIC test only"}],
          "reason": "SYNTHETIC package review has no project authority"})
    task = {"task_id": manifest["task_id"], "status": "accepted", "depends_on": DEPS,
            "input_hashes": evidence, "evidence_hashes": evidence,
            "entity_keys": manifest["entity_keys"], "claim_types": [], "source_ids": manifest["source_ids"], "allowed_targets": ["source"],
            "allowed_paths": [directory.relative_to(root).as_posix() + "/"], "reviewer_id": "synthetic:reviewer",
            "review_artifact": (directory / "review.json").relative_to(root).as_posix(),
            "review_artifact_sha256": file_hash(directory / "review.json")}
    registry["tasks"].append(task)
    registry["total_tasks"] += 1
    return bundle, receipt, registry, task, manifest


class AdapterDependencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot_tmp = tempfile.TemporaryDirectory(prefix="accepted_snapshot_", dir=OUTPUT)
        cls.root = long_path(cls.snapshot_tmp.name)
        cls.snapshot_tmp.name = str(cls.root)
        accepted_snapshot(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.snapshot_tmp.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="adapter_control_", dir=self.root)
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.base, self.receipt, self.registry, self.task, self.manifest = real_fixture(self.directory, self.root)
        self.tasks = {t["task_id"]: t for t in self.registry["tasks"]}

    def load(self):
        return load_package(self.directory, self.registry, self.root)

    def reseal(self):
        write(self.directory / "manifest.json", self.manifest)
        receipt = read(self.directory / "review.json")
        receipt["package_sha256"] = digest(self.manifest)
        write(self.directory / "review.json", receipt)
        self.task["review_artifact_sha256"] = file_hash(self.directory / "review.json")

    def altered_base_receipt(self, **changes):
        receipt = dict(self.receipt, **changes)
        path = self.directory / "negative_base_receipt.json"
        write(path, receipt)
        relative = path.relative_to(self.root).as_posix()
        for key in (BASE_ID, REVIEW_ID):
            self.tasks[key].update(review_artifact=relative, review_artifact_sha256=file_hash(path))
        self.manifest["depends_on"][1].update(review_path=relative, review_sha256=file_hash(path))
        self.reseal()

    def test_real_accepted_base_load_apply_idempotence_and_no_input_mutation(self):
        adapter = self.tasks[BASE_ID]
        original = digest(self.base)
        accepted_base(self.base, self.receipt, self.registry, self.root, self.root / adapter["input_root"])
        with patch("curation.build.accepted_base", wraps=accepted_base) as replay:
            package = self.load()
        replay.assert_called_once()
        result = apply_package(self.base, package)
        self.assertEqual(digest(self.base), original)
        self.assertEqual(canonical(result), canonical(apply_package(result, package)))
        self.assertEqual(result["claims"], self.base["claims"])
        self.assertEqual(len(result["records"]), 2913)
        self.assertEqual(len(result["additional"]), 150)
        self.assertNotEqual(digest(result), original)

    def test_exact_review_dependencies_and_standard_stage_receipt(self):
        tasks = validate_tasks(self.registry)
        dependency_check(self.manifest["depends_on"][0], tasks, self.root)
        self.manifest["depends_on"][0]["task_id"] = "S03-MIGRATION"
        self.reseal()
        with self.assertRaisesRegex(GateError, "missing/extra package dependency"):
            self.load()

    def test_stale_custom_receipt_hash(self):
        self.manifest["depends_on"][1]["review_sha256"] = "0" * 64
        self.tasks[REVIEW_ID]["review_artifact_sha256"] = "0" * 64
        self.reseal()
        with self.assertRaisesRegex(GateError, "stale dependency receipt"):
            self.load()

    def test_wrong_bundle_digest(self):
        self.altered_base_receipt(bundle_sha256="0" * 64)
        with self.assertRaisesRegex(GateError, "adapter acceptance stale"):
            self.load()

    def test_wrong_receipt_baseline(self):
        self.altered_base_receipt(baseline_hashes={})
        with self.assertRaisesRegex(GateError, "base receipt baseline differs"):
            self.load()

    def test_receipt_author_binding(self):
        self.altered_base_receipt(author_id="synthetic:other-author")
        with self.assertRaisesRegex(GateError, "author differs"):
            self.load()

    def test_review_assignment_binding(self):
        self.tasks[REVIEW_ID]["review_agent_id"] = "synthetic:other-reviewer"
        with self.assertRaisesRegex(GateError, "reviewer differs"):
            self.load()

    def test_review_task_revision_binding(self):
        self.tasks[REVIEW_ID]["current_revision"] = "r99"
        with self.assertRaisesRegex(GateError, "base review revision stale"):
            self.load()

    def test_receipt_revision_r99_rejected_with_current_cards(self):
        self.altered_base_receipt(revision="r99")
        self.assertEqual(self.tasks[BASE_ID]["current_revision"], "r01")
        self.assertEqual(self.tasks[REVIEW_ID]["current_revision"], "r01")
        with self.assertRaisesRegex(GateError, "base receipt revision stale"):
            self.load()

    def test_receipt_review_task_rev_other_rejected_with_current_cards(self):
        self.altered_base_receipt(review_task_id="REV-OTHER")
        self.assertEqual(self.tasks[BASE_ID]["review_task_id"], REVIEW_ID)
        with self.assertRaisesRegex(GateError, "base receipt belongs to other review task"):
            self.load()

    def test_receipt_base_gate_needs_changes_rejected_with_accepted_cards(self):
        gates = dict(self.receipt["gates"], **{"G-BASE": "needs_changes"})
        self.altered_base_receipt(gates=gates)
        self.assertEqual(self.tasks[BASE_ID]["status"], "accepted")
        self.assertEqual(self.tasks[REVIEW_ID]["status"], "accepted")
        with self.assertRaisesRegex(GateError, "base receipt required gate not accepted"):
            self.load()

    def test_evidence_mismatch(self):
        self.manifest["evidence_hashes"] = {}
        self.reseal()
        with self.assertRaisesRegex(GateError, "evidence hashes differ"):
            self.load()

    def test_evidence_bytes_rehashed(self):
        (self.directory / "REPORT.md").write_text("changed evidence", encoding="utf-8")
        with self.assertRaisesRegex(GateError, "package evidence hash stale"):
            self.load()

    def test_missing_evidence_either_side(self):
        del self.manifest["evidence_hashes"]
        self.reseal()
        with self.assertRaisesRegex(GateError, "evidence hashes differ"):
            self.load()
        self.manifest["evidence_hashes"] = self.task.pop("evidence_hashes")
        self.reseal()
        with self.assertRaisesRegex(GateError, "evidence hashes differ"):
            self.load()

    def test_wrong_baseline(self):
        self.manifest["baseline_hashes"] = {}
        self.reseal()
        with self.assertRaisesRegex(GateError, "accepted base baseline mismatch"):
            self.load()

    def test_dependency_receipt_path_binding(self):
        self.manifest["depends_on"][1]["review_path"] = self.task["review_artifact"]
        self.reseal()
        with self.assertRaisesRegex(GateError, "dependency receipt differs from task"):
            self.load()

    def test_missing_accepted_code_preimage(self):
        paths = [self.root / "scripts/curation/packages.py", self.root /
                 "data/curation/patches/S03-MIGRATION/entry/frozen_inputs/scripts/curation/packages.py"]
        originals = [path.read_bytes() for path in paths]
        try:
            for path in paths:
                path.write_bytes(b"changed historical preimage")
            with self.assertRaisesRegex(GateError, "revision manifest artifact stale"):
                self.load()
        finally:
            for path, original in zip(paths, originals):
                path.write_bytes(original)

    def test_live_loader_replays_only_receipt_pinned_historical_code(self):
        with tempfile.TemporaryDirectory(prefix="live_control_", dir=OUTPUT) as temp:
            directory = Path(temp)
            _, _, registry, _, _ = real_fixture(directory)
            # The sandbox permits writes in the assigned bundle, including scratch.
            with patch("tempfile.tempdir", str(OUTPUT)):
                package = load_package(directory, registry, PROJECT)
            self.assertEqual(package["manifest"]["baseline_hashes"], self.base["baseline_hashes"])

    def test_schema_boundary_is_explicit(self):
        Draft202012Validator.check_schema(runtime_schema("manifest"))
        manifest_check(self.manifest)
        schema_check("task_registry", self.registry)  # S02 permits extra task fields.
        schema_check("manifest", self.manifest)  # Canonical and runtime contracts agree.
        self.manifest["evidence_hashes"] = {"bad": "not-a-hash"}
        for check in (lambda value: schema_check("manifest", value), manifest_check):
            with self.assertRaisesRegex(GateError, "G-SCHEMA manifest"):
                check(self.manifest)


class S02CompatibilityTests(unittest.TestCase):
    def test_original_s02_manifest_load_apply_and_static_schema(self):
        with tempfile.TemporaryDirectory(prefix="s02_control_", dir=OUTPUT) as temp:
            root = Path(temp)
            base, registry, directory, _ = environment(root)
            manifest = read(directory / "manifest.json")
            self.assertNotIn("evidence_hashes", manifest)
            schema_check("manifest", manifest)
            package = load_package(directory, registry, root)
            self.assertEqual(canonical(apply_package(base, package)),
                             canonical(apply_package(apply_package(base, package), package)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
