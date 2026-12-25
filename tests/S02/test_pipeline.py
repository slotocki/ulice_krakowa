import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from fixtures import environment, audit_environment, UNKNOWN, TIME, claim, review
from curation.core import (GateError, read, write, digest, file_hash, schema_check, validate_date,
                           validate_bundle, validate_registry, retention, canonical, geometry_check)
from curation.packages import load_package, apply_package, validate_tasks
from curation.build import build, staging, accepted_base
from curation.registry import allocate
from curation.audit import validate_audit, scope_items
from curation.schema_definitions import SCHEMAS
from jsonschema import Draft202012Validator

PROJECT = Path(__file__).resolve().parents[2]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp_root = (PROJECT / "tests/S02/.tmp").resolve()
        temp_root.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix="cracoscope_s02_", dir=temp_root)
        def cleanup():
            self.assertTrue(Path(self.tmp.name).resolve().is_relative_to(temp_root))
            self.tmp.cleanup()
        self.addCleanup(cleanup)
        self.root = Path(self.tmp.name)
        self.base, self.tasks, self.package_dir, self.inputs = environment(self.root)
        self.package = load_package(self.package_dir, self.tasks, self.root)

    def audit(self, with_error=False):
        return audit_environment(self.root, self.base, with_error)

    def check_audit(self, data):
        scope, batches, coverage, renderer = data
        return validate_audit(scope, batches, coverage, self.base, renderer, self.root)

    def reseal(self):
        manifest = read(self.package_dir / "manifest.json")
        manifest["files_sha256"] = {p: file_hash(self.package_dir / p) for p in manifest["files_sha256"]}
        write(self.package_dir / "manifest.json", manifest)
        review_value = read(self.package_dir / "review.json")
        review_value["package_sha256"] = digest(manifest)
        write(self.package_dir / "review.json", review_value)
        self.tasks["tasks"][1]["review_artifact_sha256"] = file_hash(self.package_dir / "review.json")

    def test_all_schemas_are_valid_2020_12(self):
        for path in SCHEMAS.glob("*.json"):
            Draft202012Validator.check_schema(read(path))
        validate_bundle(self.base)
        validate_tasks(self.tasks)

    def test_two_byte_identical_builds_and_inputs_unchanged(self):
        before = {p.relative_to(self.root).as_posix(): file_hash(p) for p in self.root.rglob("*") if p.is_file()}
        for name in ("one", "two"):
            staging(self.root / "base.json", self.root / "base_review.json", self.root / "tasks.json", [self.package_dir], self.root / "staging" / name, self.root, self.root)
        one, two = [self.root / "staging" / name for name in ("one", "two")]
        self.assertEqual({p.name: p.read_bytes() for p in one.iterdir()}, {p.name: p.read_bytes() for p in two.iterdir()})
        self.assertEqual(before, {p: file_hash(self.root / p) for p in before})

    def test_immutable_staging(self):
        target = self.root / "staging/one"
        target.mkdir(parents=True)
        with self.assertRaisesRegex(GateError, "already exists"):
            staging(self.root / "base.json", self.root / "base_review.json", self.root / "tasks.json", [], target, self.root, self.root)

    def test_production_output_forbidden(self):
        with self.assertRaisesRegex(GateError, "production target forbidden"):
            staging(self.root / "base.json", self.root / "base_review.json", self.root / "tasks.json", [], self.root / "data/krakow_streets.geojson", self.root, self.root)

    def test_adapter_requires_acceptance_and_pinned_inputs(self):
        tasks = copy.deepcopy(self.tasks)
        tasks["tasks"][0]["status"] = "ready_for_review"
        with self.assertRaisesRegex(GateError, "acceptance"):
            accepted_base(self.base, read(self.root / "base_review.json"), tasks, self.root, self.root)
        write(self.root / "seed.json", {"changed": True})
        with self.assertRaisesRegex(GateError, "input stale"):
            accepted_base(self.base, read(self.root / "base_review.json"), self.tasks, self.root, self.root)

    def test_idempotent_package(self):
        once = apply_package(self.base, self.package)
        twice = apply_package(once, self.package)
        self.assertEqual(canonical(once), canonical(twice))
        self.assertEqual(build(self.base, [self.package]), build(self.base, [self.package, self.package]))

    def test_same_id_different_hash_is_rejected(self):
        once = apply_package(self.base, self.package)
        modified = copy.deepcopy(self.package)
        modified["sha256"] = "0" * 64
        with self.assertRaisesRegex(GateError, "different bytes"):
            apply_package(once, modified)

    def test_conflict_on_before_record(self):
        base = copy.deepcopy(self.base)
        base["records"][0]["metadata"]["changed"] = True
        with self.assertRaisesRegex(GateError, "conflict"):
            apply_package(base, self.package)

    def test_overlap_between_packages(self):
        other = copy.deepcopy(self.package)
        other["manifest"]["package_id"] = "synthetic:other"
        other["sha256"] = digest(other["manifest"])
        with self.assertRaisesRegex(GateError, "overlapping"):
            build(self.base, [self.package, other])

    def test_unknown_claim_entity(self):
        base = copy.deepcopy(self.base)
        base["claims"][0]["entity_key"] = "krk:999999"
        with self.assertRaisesRegex(GateError, "unknown claim subject"):
            validate_bundle(base)

    def test_cross_collection_entity_confusion(self):
        base = copy.deepcopy(self.base)
        street = base["records"][0]
        street["entity_key"] = base["registry"]["legacy_map"]["landmarks:similar"]
        with self.assertRaisesRegex(GateError, "mismatched record"):
            validate_bundle(base)

    def test_missing_dependency(self):
        tasks = copy.deepcopy(self.tasks)
        tasks["tasks"].pop(2); tasks["total_tasks"] -= 1
        with self.assertRaisesRegex(GateError, "unknown task dependency"):
            load_package(self.package_dir, tasks, self.root)

    def test_dependency_not_accepted(self):
        tasks = copy.deepcopy(self.tasks)
        tasks["tasks"][2]["status"] = "ready_for_review"
        with self.assertRaisesRegex(GateError, "no acceptance"):
            load_package(self.package_dir, tasks, self.root)

    def test_dependency_receipt_stale(self):
        write(self.root / "dependency_review.json", {"decision": "accepted", "changed": True})
        with self.assertRaisesRegex(GateError, "stale dependency"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_package_missing_review(self):
        (self.package_dir / "review.json").unlink()
        with self.assertRaisesRegex(GateError, "incomplete package"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_ready_for_review_is_not_acceptance(self):
        tasks = copy.deepcopy(self.tasks); tasks["tasks"][1]["status"] = "ready_for_review"
        with self.assertRaisesRegex(GateError, "task not accepted"):
            load_package(self.package_dir, tasks, self.root)

    def test_payload_hash_mismatch(self):
        with (self.package_dir / "REPORT.md").open("a", encoding="utf-8") as f: f.write("changed")
        with self.assertRaisesRegex(GateError, "payload hash"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_independent_reviewer_required(self):
        value = read(self.package_dir / "review.json"); value["reviewer_id"] = "synthetic-author"
        write(self.package_dir / "review.json", value)
        with self.assertRaisesRegex(GateError, "independent"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_each_operation_requires_review(self):
        value = read(self.package_dir / "review.json"); value["operations"].pop()
        write(self.package_dir / "review.json", value)
        self.tasks["tasks"][1]["review_artifact_sha256"] = file_hash(self.package_dir / "review.json")
        with self.assertRaisesRegex(GateError, "not every operation"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_scope_enforced(self):
        self.tasks["tasks"][1]["entity_keys"] = []
        with self.assertRaisesRegex(GateError, "exceeds task entity_keys"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_multiple_sources_and_shared_source_preserved(self):
        out = build(self.base, [self.package])
        props = out["krakow_streets.geojson"]["features"][0]["properties"]
        self.assertEqual([s["source_id"] for s in props["sources"]], ["synthetic:A", "synthetic:B"])
        self.assertEqual(props["source"]["source_id"], "synthetic:A")
        self.assertEqual(set(props["sources"][0]["claim_ids"]), {"synthetic:summary", "synthetic:created"})
        self.assertIsNone(props["year"])
        self.assertIsNone(props["patron"])
        self.assertNotIn("biography", props)
        self.assertNotIn("etymology", props)
        self.assertNotIn("Supranowicz", json.dumps(props))

    def test_naming_year_only_from_naming_event(self):
        base = copy.deepcopy(self.base); record = base["records"][0]
        c = claim("synthetic:named", record["entity_key"], "chronology_event", {"event_type": "name_assigned", "claim_id": "synthetic:named", "subject_label": "SYNTHETIC name",
                  "date": {"precision": "year", "start": 2001, "end": None, "original_label": "SYNTHETIC 2001"}})
        base["claims"].append(c); record["claim_ids"].append(c["claim_id"])
        self.assertEqual(build(base, [])["krakow_streets.geojson"]["features"][0]["properties"]["year"], 2001)

    def test_bad_evidence_reference(self):
        base = copy.deepcopy(self.base); base["claims"][0]["evidence"][0]["source_id"] = "nonexistent"
        with self.assertRaisesRegex(GateError, "unknown evidence source"):
            validate_bundle(base)

    def test_ocr_cannot_become_verified(self):
        base = copy.deepcopy(self.base); base["claims"][2]["evidence"][0]["method"] = "ocr_candidate"
        with self.assertRaisesRegex(GateError, "candidate source/OCR"):
            validate_bundle(base)

    def test_unresolved_requires_search_attempt(self):
        base = copy.deepcopy(self.base); base["claims"][0]["status"] = "unresolved"; base["claims"][0]["evidence"] = []
        with self.assertRaisesRegex(GateError, "recorded attempt"):
            validate_bundle(base)

    def test_geometry_and_size_checks(self):
        for geometry in ({"type": "Point", "coordinates": [190, 50]}, {"type": "LineString", "coordinates": [[19, 50]]},
                         {"type": "Polygon", "coordinates": [[[19, 50], [20, 50], [20, 51], [19, 51]]]}):
            with self.assertRaises(GateError): geometry_check(geometry)
        base = copy.deepcopy(self.base); base["records"][0]["structural"]["name"]["pl"] = "x" * 7000000
        with self.assertRaisesRegex(GateError, "size budget"):
            build(base, [])

    def test_all_date_precisions_and_invalid_dates(self):
        validate_date(UNKNOWN)
        for precision, start, end in (("day", "2026-10-08", None), ("year", 2000, None), ("circa", 2000, None), ("range", 2000, 2005), ("century", 1301, 1400)):
            validate_date({"precision": precision, "start": start, "end": end, "original_label": "SYNTHETIC"})
        for precision, start, end in (("unknown", 2000, None), ("year", "2000", None), ("day", "2026-02-30", None), ("range", 2005, 2000), ("century", 1350, 1350)):
            with self.assertRaises(GateError): validate_date({"precision": precision, "start": start, "end": end, "original_label": "SYNTHETIC"})

    def test_stable_identity_after_name_type_district_change(self):
        streets, landmarks, additional = copy.deepcopy(self.inputs)
        streets["features"][0]["properties"].update({"name": {"pl": "Changed synthetic name"}, "district": "changed", "type": "changed"})
        registry = allocate(streets, landmarks, additional, self.base["baseline_hashes"], self.base["registry"])
        self.assertEqual(registry, self.base["registry"])

    def test_collision_is_case_and_old_link_prefers_street(self):
        registry = self.base["registry"]
        self.assertEqual(len(registry["cases"]), 1)
        self.assertNotEqual(registry["legacy_map"]["streets:similar"], registry["legacy_map"]["landmarks:similar"])
        self.assertEqual(registry["legacy_links"]["similar"]["preferred"], registry["legacy_map"]["streets:similar"])

    def test_retention_missing_park(self):
        after = copy.deepcopy(self.base); after["records"] = [r for r in after["records"] if r["record_ref"] != "landmarks:similar"]
        with self.assertRaisesRegex(GateError, "unaccounted change/substitution"):
            retention(self.base, after)

    def test_retention_equal_count_estate_substitution(self):
        after = copy.deepcopy(self.base); estate = next(r for r in after["records"] if r["landmark_group"] == "estates")
        estate["structural"]["name"]["pl"] = "SYNTHETIC replacement estate"
        self.assertEqual(len(after["records"]), len(self.base["records"]))
        with self.assertRaisesRegex(GateError, "landmarks:estate"):
            retention(self.base, after)

    def test_retention_additional_position_substitution(self):
        after = copy.deepcopy(self.base); after["additional"][0]["data"]["name"] = "replacement"
        with self.assertRaisesRegex(GateError, "additional:"):
            retention(self.base, after)

    def test_point_without_length_or_polygon_and_groups_retained(self):
        result = build(self.base, [])
        features = result["krakow_landmarks.geojson"]["features"]
        self.assertEqual({f["properties"]["landmark_group"] for f in features}, {"parks", "estates", "bridges"})
        self.assertTrue(all(f["geometry"]["type"] == "Point" and "length_meters" not in f["properties"] for f in features))
        self.assertEqual(result["additional_inputs.json"]["metadata"], self.base["additional_metadata"])
        self.assertEqual(result["additional_inputs.json"]["entries"], self.base["additional"])

    def test_missing_applied_ledger_provenance(self):
        once = apply_package(self.base, self.package); once["provenance"] = []
        with self.assertRaisesRegex(GateError, "ledger/provenance"):
            validate_bundle(once)

    def test_legacy_reruns_disabled_before_any_import_read_or_write(self):
        isolation = read(PROJECT / "data/curation/patches/S02/legacy_isolation.json")
        for item in isolation:
            # Run copied scripts in an isolated fixture cwd. Never run on the real master.
            path = self.root / Path(item["path"]).name
            path.write_bytes((PROJECT / item["path"]).read_bytes())
            baseline = file_hash(self.root / "base.json")
            for _ in range(2):
                result = subprocess.run([sys.executable, "-B", str(path)], cwd=self.root, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0, item["path"])
                self.assertIn("legacy writer disabled", result.stderr)
            self.assertEqual(file_hash(self.root / "base.json"), baseline)
        self.assertNotIn("etymology", build(self.base, [self.package])["krakow_streets.geojson"]["features"][0]["properties"])

    def test_complete_synthetic_audit(self):
        result = self.check_audit(self.audit())
        self.assertTrue(result["reports_accepted"] and result["publication_ready"])
        self.assertEqual(result["counters"]["landmarks/parks"]["checked"], 1)

    def test_accepted_audit_error_is_not_publication_readiness(self):
        result = self.check_audit(self.audit(True))
        self.assertTrue(result["reports_accepted"])
        self.assertFalse(result["publication_ready"])

    def test_audit_missing_record(self):
        data = self.audit(); data[0]["items"].pop()
        with self.assertRaisesRegex(GateError, "missing/stale/substituted"):
            self.check_audit(data)

    def test_audit_overlapping_assignments(self):
        data = self.audit(); data[0]["assignments"][1]["record_refs"].append(data[0]["assignments"][0]["record_refs"][0])
        with self.assertRaisesRegex(GateError, "overlapping assignment"):
            self.check_audit(data)

    def test_audit_stale_source(self):
        data = self.audit(); self.base["sources"][0]["title"] += "changed"
        with self.assertRaisesRegex(GateError, "missing/stale/substituted"):
            self.check_audit(data)

    def test_audit_stale_renderer(self):
        data = self.audit(); (self.root / "renderer.js").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(GateError, "stale renderer"):
            self.check_audit(data)

    def test_audit_not_checked_never_passes(self):
        data = self.audit(); batch = data[1]["SYNTHETIC-streets"]
        batch["results"]["items"][0]["aspects"]["ui_map"]["status"] = "not_checked"
        batch["review"]["artifact_hashes"]["results.json"] = digest(batch["results"])
        with self.assertRaisesRegex(GateError, "not_checked"):
            self.check_audit(data)

    def test_audit_missing_ui_browser(self):
        data = self.audit(); batch = data[1]["SYNTHETIC-streets"]
        batch["results"]["items"][0]["aspects"]["ui_map"]["tools"] = ["json-read"]
        batch["review"]["artifact_hashes"]["results.json"] = digest(batch["results"])
        with self.assertRaisesRegex(GateError, "browser access"):
            self.check_audit(data)

    def test_audit_false_publication_pass(self):
        data = self.audit(True); data[2]["publication_ready"] = True
        with self.assertRaisesRegex(GateError, "confused with publication readiness"):
            self.check_audit(data)

    def test_audit_dependency_and_object_card_stale(self):
        data = self.audit(); card = data[1]["SYNTHETIC-streets"]["results"]["items"][0]["card_path"]
        (self.root / card).write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(GateError, "stale audit dependency"):
            self.check_audit(data)

    def test_audit_counters_cannot_hide_landmarks(self):
        data = self.audit(); data[2]["counters"].pop("landmarks/parks")
        with self.assertRaisesRegex(GateError, "counters"):
            self.check_audit(data)

    def test_explicit_transfer_keeps_old_audit_immutable(self):
        data = self.audit()
        scope, batches, coverage, renderer = data
        original = canonical(batches)
        old_release = scope["release_id"]
        scope["release_id"] = "SYNTHETIC-next-release"
        coverage["release_id"] = scope["release_id"]
        coverage["scope_sha256"] = digest(scope)
        for item in scope["items"]:
            batch = batches[next(a["batch_id"] for a in scope["assignments"] if item["record_ref"] in a["record_refs"])]
            path = batch["report_path"].replace("REPORT.md", "review.json")
            coverage["transfers"].append({"from_release_id": old_release, "to_release_id": scope["release_id"], "record_ref": item["record_ref"],
                 "before": copy.deepcopy(item["fingerprints"]), "after": copy.deepcopy(item["fingerprints"]), "review_path": path,
                 "review_sha256": file_hash(self.root / path), "review": review("synthetic-coordinator", "synthetic-transfer-reviewer")})
        result = self.check_audit(data)
        self.assertTrue(result["publication_ready"])
        self.assertEqual(canonical(batches), original)
        coverage["transfers"][0]["after"]["record"] = "0" * 64
        with self.assertRaisesRegex(GateError, "cannot inherit"):
            self.check_audit(data)

    def test_old_release_without_transfer_fails(self):
        data = self.audit(); data[0]["release_id"] = "SYNTHETIC-next-release"
        data[2]["release_id"] = data[0]["release_id"]; data[2]["scope_sha256"] = digest(data[0])
        with self.assertRaisesRegex(GateError, "lacks explicit acceptance transfer"):
            self.check_audit(data)

    def test_document_draft_is_not_adopted_resolution(self):
        base = copy.deepcopy(self.base); record = base["records"][0]
        s = base["sources"][0]; s["document_kind"] = "draft"; s["entity_keys"] = [record["entity_key"]]
        c = claim("synthetic:document", record["entity_key"], "document_link", {"source_id": s["source_id"], "relation": "names"})
        base["claims"].append(c); record["claim_ids"].append(c["claim_id"])
        self.assertFalse(build(base, [])["krakow_streets.geojson"]["features"][0]["properties"]["resolution"]["has_resolution"])
        s["document_kind"] = "adopted_act"
        self.assertTrue(build(base, [])["krakow_streets.geojson"]["features"][0]["properties"]["resolution"]["has_resolution"])

    def test_all_patronage_kinds_and_illustration_metadata_schemas(self):
        for kind in ("person", "multiple_people", "family", "fictional", "collective", "indirect", "none", "unknown"):
            count = 1 if kind == 'person' else 2 if kind == 'multiple_people' else 0
            people = [{'person_id': 'synthetic:' + str(i), 'name': 'SYNTHETIC', 'birth': copy.deepcopy(UNKNOWN),
                       'death': copy.deepcopy(UNKNOWN), 'claim_ids': ['synthetic:identity:' + str(i)]} for i in range(count)]
            schema_check("patronage", {"kind": kind, "people": people, "identity_claim_ids": [], "label": None})
        schema_check("illustration", {"kind": "grave", "image_url": None, "file_page_url": None, "author": None, "license_id": None,
                      "license_url": None, "credit": None, "modifications": None, "identity_claim_id": "synthetic:identity", "rights_claim_id": "synthetic:rights",
                      "caption": {"pl": None, "en": None, "de": None}})

    def test_person_patronage_without_dedication_evidence_fails(self):
        base = copy.deepcopy(self.base); r = base["records"][0]
        person = {'person_id': 'synthetic:P', 'name': 'SYNTHETIC', 'birth': copy.deepcopy(UNKNOWN), 'death': copy.deepcopy(UNKNOWN), 'claim_ids': ['synthetic:created']}
        c = claim("synthetic:patron", r["entity_key"], "patronage", {"kind": "person", "people": [person], "identity_claim_ids": [], "label": None})
        base["claims"].append(c)
        with self.assertRaisesRegex(GateError, "dedication evidence"):
            validate_bundle(base)

    def test_pinned_package_inputs_are_verified(self):
        write(self.root / "seed.json", {"changed": True})
        with self.assertRaisesRegex(GateError, "input hash stale"):
            load_package(self.package_dir, self.tasks, self.root)

    def test_mandatory_ui_cannot_be_not_applicable(self):
        data = self.audit(); batch = data[1]["SYNTHETIC-streets"]
        batch["results"]["items"][0]["aspects"]["ui_map"]["status"] = "not_applicable"
        batch["review"]["artifact_hashes"]["results.json"] = digest(batch["results"])
        with self.assertRaisesRegex(GateError, "mandatory audit aspect"):
            self.check_audit(data)

    def test_retention_flag_needs_independent_current_receipt(self):
        data = self.audit(); data[2]["retention_receipt"] = None
        with self.assertRaisesRegex(GateError, "acceptance receipt missing"):
            self.check_audit(data)


if __name__ == "__main__":
    unittest.main()
