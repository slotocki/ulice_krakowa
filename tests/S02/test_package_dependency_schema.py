"""Canonical/runtime manifest parity; scratch writes stay in schema-fix r01.

Synthetic packages and registry overlays have no project acceptance authority.
The integration control replays the actual accepted migration/base receipts.
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "scripts"))
sys.path.insert(0, str(PROJECT / "tests/S02"))
from curation.core import GateError, read, schema_check, canonical, digest, file_hash
from curation.packages import manifest_check, load_package, apply_package
from curation.schema_definitions import SCHEMAS, DEFS
from curation.build import accepted_base
import test_package_dependency_adapter as adapter

OUTPUT = PROJECT / "data/curation/patches/S03-MIGRATION-BASE-MANIFEST-SCHEMA-FIX/r01"
LEGACY = PROJECT / "data/curation/patches/S02/example_environment/patches/example/manifest.json"


class ManifestSchemaTests(unittest.TestCase):
    def setUp(self):
        self.legacy = read(LEGACY)
        self.assertNotIn("evidence_hashes", self.legacy)
        self.current = dict(self.legacy, evidence_hashes={"task/evidence.json": "a0" * 32})

    def valid(self, value):
        for check in (lambda v: schema_check("manifest", v), manifest_check):
            self.assertIs(check(value), value)

    def invalid(self, value):
        for name, check in (("canonical", lambda v: schema_check("manifest", v)),
                            ("runtime", manifest_check)):
            with self.subTest(validator=name), self.assertRaisesRegex(GateError, "G-SCHEMA manifest"):
                check(value)

    def test_legacy_manifest_accepted_by_both_validators(self):
        self.valid(self.legacy)

    def test_new_manifest_accepted_by_both_validators(self):
        self.valid(self.current)

    def test_optional_empty_hash_map_matches_runtime(self):
        self.valid(dict(self.legacy, evidence_hashes={}))

    def test_manifest_definition_matches_accepted_runtime(self):
        self.assertEqual(read(SCHEMAS / "contract.schema.json")["$defs"]["manifest"], DEFS["manifest"])

    def test_malformed_evidence_hash_maps_rejected(self):
        for value in (None, [], "a" * 64, 7, True, {"p": None}, {"p": 7}, {"p": True},
                      {"p": {}}, {"p": []}, {"p": ""}, {"p": "a" * 63}, {"p": "a" * 65},
                      {"p": "A" * 64}, {"p": "g" * 64}, {"p": "sha256:" + "a" * 64},
                      {"p": "a" * 64 + " trailing"}, {"good": "a" * 64, "bad": "bad"}):
            with self.subTest(value=value):
                self.invalid(dict(self.legacy, evidence_hashes=value))

    def test_unexpected_top_level_and_dependency_fields_rejected(self):
        for base in (self.legacy, self.current):
            self.invalid(dict(base, unexpected=True))
            value = copy.deepcopy(base)
            value["depends_on"] = [{"task_id": "dep", "review_path": "review.json",
                                    "review_sha256": "a" * 64, "unexpected": True}]
            self.invalid(value)

    def test_every_legacy_required_field_remains_required(self):
        for field in self.legacy:
            with self.subTest(field=field):
                value = dict(self.current)
                del value[field]
                self.invalid(value)

    def test_existing_value_constraints_preserved(self):
        cases = {"schema_version": "2.0.0", "package_id": "", "task_id": "", "author_id": "",
                 "baseline_hashes": {"p": "bad"}, "files_sha256": {"p": "bad"},
                 "entity_keys": ["bad"], "claim_types": [""], "source_ids": [""],
                 "allowed_targets": ["unknown"], "depends_on": [{"task_id": "dep"}]}
        for field, invalid in cases.items():
            with self.subTest(field=field):
                self.invalid(dict(self.current, **{field: invalid}))
        for field, item in (("entity_keys", "krk:000001"), ("claim_types", "biography"),
                            ("source_ids", "source"), ("allowed_targets", "source")):
            with self.subTest(duplicate=field):
                self.invalid(dict(self.current, **{field: [item, item]}))


class AcceptedLoaderContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        OUTPUT.mkdir(parents=True, exist_ok=True)
        cls.temporary = tempfile.TemporaryDirectory(prefix="schema_contract_", dir=OUTPUT)
        cls.root = adapter.long_path(cls.temporary.name)
        cls.temporary.name = str(cls.root)
        adapter.accepted_snapshot(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def setUp(self):
        self.temporary_package = tempfile.TemporaryDirectory(prefix="package_", dir=self.root)
        self.addCleanup(self.temporary_package.cleanup)
        self.directory = Path(self.temporary_package.name)
        self.base, self.receipt, self.registry, self.task, self.manifest = adapter.real_fixture(
            self.directory, self.root)

    def load(self):
        return load_package(self.directory, self.registry, self.root)

    def test_canonical_and_runtime_then_actual_accepted_base_load_apply(self):
        schema_check("manifest", self.manifest)
        manifest_check(self.manifest)
        base_task = next(t for t in self.registry["tasks"] if t["task_id"] == adapter.BASE_ID)
        accepted_base(self.base, self.receipt, self.registry, self.root, self.root / base_task["input_root"])
        original = digest(self.base)
        with patch("curation.build.accepted_base", wraps=accepted_base) as replay:
            package = self.load()
        replay.assert_called_once()
        result = apply_package(self.base, package)
        self.assertEqual(digest(self.base), original)
        self.assertEqual(result["claims"], self.base["claims"])
        self.assertEqual(result["records"], self.base["records"])
        self.assertEqual(result["additional"], self.base["additional"])
        self.assertEqual(canonical(result), canonical(apply_package(result, package)))

    def test_loader_rejects_map_mismatch_and_stale_evidence_bytes(self):
        self.task["evidence_hashes"] = {}
        with self.assertRaisesRegex(GateError, "evidence hashes differ"):
            self.load()
        self.task["evidence_hashes"] = self.manifest["evidence_hashes"]
        (self.directory / "REPORT.md").write_text("changed evidence", encoding="utf-8")
        with self.assertRaisesRegex(GateError, "package evidence hash stale"):
            self.load()

    def test_loader_rejects_stale_dependency_receipt_pin(self):
        from curation.core import write
        self.manifest["depends_on"][1]["review_sha256"] = "0" * 64
        write(self.directory / "manifest.json", self.manifest)
        with self.assertRaisesRegex(GateError, "dependency receipt differs from task"):
            self.load()


if __name__ == "__main__":
    unittest.main(verbosity=2)
