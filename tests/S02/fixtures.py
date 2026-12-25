"""Entirely invented fixtures. Their acceptance receipts have NO real project authority."""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from curation.core import write, read, digest, file_hash, canonical
from curation.registry import allocate, GROUPS
from curation.schema_definitions import ASPECTS
from curation.audit import scope_items

TIME = "2026-10-08T00:00:00Z"
UNKNOWN = {"precision": "unknown", "start": None, "end": None, "original_label": None}


def review(author="synthetic-author", reviewer="synthetic-reviewer", accepted=True):
    return {"decision": "accepted" if accepted else "unreviewed", "author_id": author,
            "reviewer_id": reviewer if accepted else None, "reviewed_at": TIME if accepted else None,
            "reason": "SYNTHETIC fixture decision only", "evidence_read": accepted}


def source(key):
    return {"source_id": key, "title": "SYNTHETIC " + key, "author_or_authority": None, "edition": "fixture",
            "publication_date": copy.deepcopy(UNKNOWN), "document_url": None, "pdf_url": None, "document_kind": "other",
            "authority": None, "number": None, "access_status": "available",
            "rights": {"status": "unknown", "license_id": None, "license_url": None, "reason": "No real image/document"},
            "content_sha256": digest({"synthetic": key}), "status": "verified", "review": review(),
            "dates": {k: copy.deepcopy(UNKNOWN) for k in ("adopted", "published", "effective")}, "entity_keys": [], "relations": []}


def evidence(source_id):
    return {"source_id": source_id, "locator": {"section": "SYNTHETIC fixture", "page_printed": None, "page_file": None, "page_file_indexing": "one_based"},
            "excerpt": "Invented content for a pipeline test.", "representation": "paraphrase", "method": "original", "accessed_at": TIME, "search_scope": None}


def claim(key, entity, kind, value, source_ids=("synthetic:A",), status="verified"):
    return {"claim_id": key, "entity_key": entity, "source_id": None, "claim_type": kind, "value": value,
            "evidence": [evidence(s) for s in source_ids], "status": status, "review": review(accepted=status != "unreviewed"),
            "supersedes": [], "confidence": None}


def bind_dependency(root, registry, receipt):
    """Invented frozen stage with complete pins; never a real acceptance."""
    root = Path(root)
    stage = registry['tasks'][2]
    artifacts = ['seed.json', 'technical/REPORT.md', 'technical/CONTRACT.md', 'technical/assigned_diff.patch']
    for rel in artifacts[1:]:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('SYNTHETIC technical artifact only\n', encoding='utf-8')
    manifest = {'task_id': receipt['task_id'], 'revision': receipt['revision'], 'status': 'ready_for_review', 'author_id': receipt['author_id'],
                'artifacts': {p: {'sha256': file_hash(root / p), 'bytes': (root / p).stat().st_size} for p in artifacts}}
    write(root / 'technical/artifact_manifest.json', manifest)
    receipt['artifact_hashes'] = {p: file_hash(root / p) for p in artifacts + ['technical/artifact_manifest.json']}
    write(root / 'dependency_review.json', receipt)
    stage.update(task_id=receipt['task_id'], current_revision=receipt['revision'], review_task_id=receipt['review_task_id'],
                 author_agent_id=receipt['author_id'], reviewer_id=receipt['reviewer_id'], acceptance_gate=', '.join(receipt['gates']),
                 frozen_manifest='technical/artifact_manifest.json', frozen_manifest_sha256=file_hash(root / 'technical/artifact_manifest.json'),
                 versioned_report='technical/REPORT.md', versioned_report_sha256=file_hash(root / 'technical/REPORT.md'),
                 contract_revision='technical/CONTRACT.md', contract_sha256=file_hash(root / 'technical/CONTRACT.md'),
                 repair_delta_sha256=file_hash(root / 'technical/assigned_diff.patch'), review_artifact='dependency_review.json',
                 review_artifact_sha256=file_hash(root / 'dependency_review.json'))
    review_task = copy.deepcopy(stage)
    review_task.update(task_id=receipt['review_task_id'], review_agent_id=receipt['reviewer_id'], input_hashes=dict(receipt['artifact_hashes']), depends_on=[stage['task_id']])
    if len(registry['tasks']) > 3:
        registry['tasks'][3] = review_task
    else:
        registry['tasks'].append(review_task)
    registry['total_tasks'] = len(registry['tasks'])


def environment(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    write(root / "seed.json", {"synthetic": True})
    hashes = {"seed.json": file_hash(root / "seed.json")}
    def feature(legacy, collection, group=None):
        return {"type": "Feature", "id": legacy, "properties": {"id": legacy, "name": {"pl": "SYNTHETIC " + legacy, "en": None, "de": None},
                "is_landmark": collection == "landmarks", "landmark_group": group}, "geometry": {"type": "Point", "coordinates": [19.9, 50.0]} if collection == "landmarks" else
                {"type": "LineString", "coordinates": [[19.9, 50.0], [19.91, 50.01]]}}
    streets = {"type": "FeatureCollection", "features": [feature("similar", "streets")]}
    landmarks = {"type": "FeatureCollection", "features": [feature("similar", "landmarks", "parks"), feature("estate", "landmarks", "estates"), feature("bridge", "landmarks", "bridges")]}
    additional = {"metadata": {"note": "SYNTHETIC stale count metadata preserved"}, **{s: [] for s in GROUPS}}
    for section, group in GROUPS.items():
        additional[section] = [{"id": f["properties"]["id"], "name": f["properties"]["name"]["pl"], "candidate_note": "SYNTHETIC unreviewed legacy text"}
                               for f in landmarks["features"] if f["properties"]["landmark_group"] == group]
    registry = allocate(streets, landmarks, additional, hashes)
    records = []
    for collection, features in (("streets", streets["features"]), ("landmarks", landmarks["features"])):
        for f in features:
            props = f["properties"]
            scoped = collection + ":" + props["id"]
            language = {"pl": props["name"]["pl"], "en": None, "de": None}
            records.append({"record_ref": scoped, "entity_key": registry["legacy_map"][scoped], "collection": collection,
                            "legacy_id": props["id"], "is_landmark": collection == "landmarks", "landmark_group": props["landmark_group"],
                            "geometry": f["geometry"], "metadata": {"legacy_candidate_birth_year": 1900, "legacy_notes": "SYNTHETIC"},
                            "structural": {"name": language, "prefix": {"pl": None, "en": None, "de": None}, "full_name": language,
                                           "district": {"pl": None, "en": None, "de": None}, "length_meters": None,
                                           "districts": [], "primary_district": None, "district_status": "unknown", "metric_crs": None, "historical_district_claim_ids": []}, "claim_ids": []})
    street = next(r for r in records if r["collection"] == "streets")
    key = street["entity_key"]
    rejected = claim("synthetic:rejected", key, "etymology", {"pl": "REJECTED SYNTHETIC", "en": None, "de": None}, status="rejected")
    unreviewed = claim("synthetic:candidate", key, "biography", {"pl": "UNREVIEWED SYNTHETIC", "en": None, "de": None}, status="unreviewed")
    created = claim("synthetic:created", key, "chronology_event", {"event_type": "object_created", "claim_id": "synthetic:created", "subject_label": "SYNTHETIC object",
                        "date": {"precision": "year", "start": 2000, "end": None, "original_label": "SYNTHETIC 2000"}})
    street["claim_ids"] = [c["claim_id"] for c in (rejected, unreviewed, created)]
    inputs = [{"input_ref": "additional:" + s + ":" + i["id"], "entity_key": registry["legacy_map"]["landmarks:" + i["id"]],
               "record_ref": "landmarks:" + i["id"], "group": GROUPS[s], "legacy_id": i["id"], "data": i} for s in GROUPS for i in additional[s]]
    base = {"schema_version": "1.0.0", "baseline_hashes": hashes, "registry": registry, "sources": [source("synthetic:A"), source("synthetic:B")],
            "claims": [rejected, unreviewed, created], "records": records, "additional": inputs, "additional_metadata": additional["metadata"],
            "identity_decisions": [], "applied_packages": {}, "provenance": []}
    write(root / "base.json", base)
    receipt = {"task_id": "SYNTHETIC-BASE", "decision": "accepted", "bundle_sha256": digest(base), "author_id": "synthetic-author", "reviewer_id": "synthetic-reviewer", "note": "NO project authority"}
    write(root / "base_review.json", receipt)
    dependency = {**review(), "task_id": "SYNTHETIC-DEPENDENCY", "review_task_id": "REV-SYNTHETIC-DEPENDENCY", "revision": "r1",
                  "artifact_hashes": hashes, "input_hashes": hashes, "gates": {"SYNTHETIC": "accepted"},
                  "model": {"id": "synthetic-model", "reasoning_effort": "synthetic"}, "required_access": ["local_test_execution"]}
    write(root / "dependency_review.json", dependency)
    def task(task_id):
        return {"task_id": task_id, "status": "accepted", "depends_on": [], "input_hashes": hashes, "entity_keys": [key],
                "claim_types": ["summary"], "source_ids": ["synthetic:A", "synthetic:B"], "allowed_targets": ["claim", "record"],
                "allowed_paths": ["patches/"], "forbidden_paths": [], "reviewer_id": "synthetic-reviewer",
                "model": {"id": "synthetic-model", "reasoning_effort": "synthetic"}, "required_access": ["local_test_execution"]}
    tasks = [task(k) for k in ("SYNTHETIC-BASE", "SYNTHETIC-PATCH", "SYNTHETIC-DEPENDENCY")]
    tasks[0].update({"review_artifact": "base_review.json", "review_artifact_sha256": file_hash(root / "base_review.json")})
    tasks[2].update({"review_artifact": "dependency_review.json", "review_artifact_sha256": file_hash(root / "dependency_review.json")})
    tasks[1]["depends_on"] = ["SYNTHETIC-DEPENDENCY"]
    registry_tasks = {"version": "2.0.0", "run_id": "SYNTHETIC", "updated_at": "2026-10-08", "total_tasks": len(tasks), "tasks": tasks}
    package_dir = root / "patches/example"
    summary = claim("synthetic:summary", key, "summary", {"pl": "SYNTHETIC reviewed summary", "en": None, "de": None}, ("synthetic:A", "synthetic:B"))
    new_record = copy.deepcopy(street)
    new_record["claim_ids"].append(summary["claim_id"])
    operations = [{"op_id": "summary", "target": "claim", "action": "put", "key": summary["claim_id"], "before_hash": None, "before": None, "after": summary},
                  {"op_id": "record", "target": "record", "action": "put", "key": street["record_ref"], "before_hash": digest(street), "before": street, "after": new_record}]
    proposals = {"operations": operations, "identity_decisions": [{"decision_id": "synthetic:change", "kind": "change",
                 "before_hashes": {street["record_ref"]: digest(street)}, "after_hashes": {street["record_ref"]: digest(new_record)},
                 "entity_keys": [key], "claim_ids": [summary["claim_id"]], "reason": "SYNTHETIC add reviewed summary", "review": review()}]}
    write(package_dir / "proposals.json", proposals)
    write(package_dir / "evidence.json", {"claims": [summary], "sources": []})
    (package_dir / "REPORT.md").write_text("# SYNTHETIC ONLY\nThis invented acceptance has no project authority.\n", encoding="utf-8")
    manifest = {"schema_version": "1.0.0", "package_id": "synthetic:package", "task_id": "SYNTHETIC-PATCH", "author_id": "synthetic-author",
                "baseline_hashes": hashes, "entity_keys": [key], "claim_types": ["summary"], "source_ids": ["synthetic:A", "synthetic:B"],
                "allowed_targets": ["claim", "record"], "depends_on": [{"task_id": "SYNTHETIC-DEPENDENCY", "review_path": "dependency_review.json", "review_sha256": file_hash(root / "dependency_review.json")}],
                "files_sha256": {p: file_hash(package_dir / p) for p in ("proposals.json", "evidence.json", "REPORT.md")}}
    write(package_dir / "manifest.json", manifest)
    pr = {"package_id": manifest["package_id"], "package_sha256": digest(manifest), "reviewer_id": "synthetic-reviewer", "decision": "accepted", "reviewed_at": TIME,
          "operations": [{"op_id": o["op_id"], "decision": "accepted", "reason": "SYNTHETIC"} for o in operations], "reason": "SYNTHETIC ONLY"}
    write(package_dir / "review.json", pr)
    tasks[1].update({"review_artifact": "patches/example/review.json", "review_artifact_sha256": file_hash(package_dir / "review.json")})
    bind_dependency(root, registry_tasks, dependency)
    manifest['depends_on'][0]['review_sha256'] = file_hash(root / 'dependency_review.json')
    write(package_dir / 'manifest.json', manifest)
    pr['package_sha256'] = digest(manifest)
    write(package_dir / 'review.json', pr)
    tasks[1]['review_artifact_sha256'] = file_hash(package_dir / 'review.json')
    write(root / "tasks.json", registry_tasks)
    return base, registry_tasks, package_dir, (streets, landmarks, additional)


def audit_environment(root, bundle, with_error=False):
    root = Path(root)
    (root / "renderer.js").write_text("// SYNTHETIC relevant renderer\n", encoding="utf-8")
    renderer = {"renderer.js": file_hash(root / "renderer.js")}
    items = scope_items(bundle, renderer)
    assignments = [{"batch_id": "SYNTHETIC-" + c, "collection": c, "record_refs": [r["record_ref"] for r in items if r["collection"] == c]} for c in ("streets", "landmarks")]
    scope = {"schema_version": "1.0.0", "audit_cycle_id": "SYNTHETIC", "release_id": "SYNTHETIC-release", "staging_sha256": digest(bundle), "ordering_rule": "record_ref ordinal; fixtures only", "items": items, "assignments": assignments}
    write(root / "audit/scope_manifest.json", scope)
    batches, coverage_items, counters = {}, [], {}
    for assignment in assignments:
        batch_id = assignment["batch_id"]
        directory = root / "audit/batches" / batch_id / "r1"
        directory.mkdir(parents=True, exist_ok=True)
        report_path = (directory / "REPORT.md").relative_to(root).as_posix()
        (directory / "REPORT.md").write_text("SYNTHETIC audit, no real objects checked.\n", encoding="utf-8")
        batch_items = [r for r in items if r["record_ref"] in assignment["record_refs"]]
        dependencies = dict(renderer)
        result_items, findings = [], []
        for item in batch_items:
            card = directory / "objects" / (item["entity_key"].replace(":", "_") + ".md")
            card.parent.mkdir(parents=True, exist_ok=True)
            card.write_text("SYNTHETIC individual card for " + item["record_ref"] + "\n", encoding="utf-8")
            card_path = card.relative_to(root).as_posix()
            dependencies[card_path] = file_hash(card)
            has_error = with_error and item["collection"] == "streets"
            finding_ids = ["synthetic:P1"] if has_error else []
            aspects = {a: {"status": "fail" if has_error and a == "identity" else "pass", "reason": "SYNTHETIC check",
                           "evidence": [card_path + "#fixture"], "checked_at": TIME, "tools": ["synthetic-browser"]} for a in ASPECTS}
            result_items.append({"record_ref": item["record_ref"], "entity_key": item["entity_key"], "fingerprints": item["fingerprints"],
                                 "card_path": card_path, "card_sha256": file_hash(card), "aspects": aspects, "finding_ids": finding_ids, "unconfirmed_fact_as_certain": False})
            if has_error:
                findings.append({"finding_id": "synthetic:P1", "record_refs": [item["record_ref"]], "priority": "P1", "status": "open", "aspect": "identity",
                                 "reason": "SYNTHETIC error", "evidence": [{"path": card_path, "sha256": file_hash(card), "record_refs": [item["record_ref"]], "locator": "fixture"}], "affected_class": None, "followup_task_id": None})
        data = {"batch_manifest": {"batch_id": batch_id, "audit_revision": "r1", "release_id": scope["release_id"], "scope_sha256": digest(scope), "scope_path": "audit/scope_manifest.json",
                  "author_id": "synthetic-auditor", "model": {"id": "synthetic-model", "reasoning_effort": "synthetic"},
                  "required_access": ["repository_read", "browser"], "items": batch_items, "dependencies": dependencies},
                "results": {"batch_id": batch_id, "audit_revision": "r1", "items": result_items},
                "findings": {"batch_id": batch_id, "items": findings}, "progress": {"batch_id": batch_id, "audit_revision": "r1", "completed_record_refs": assignment["record_refs"],
                  "last_record_ref": assignment["record_refs"][-1], "checkpoint_sequence": 1, "objects_since_checkpoint": 0, "updated_at": TIME}, "report_path": report_path}
        data["review"] = {"batch_id": batch_id, "audit_revision": "r1", "author_id": "synthetic-auditor", "reviewer_id": "synthetic-audit-reviewer", "decision": "accepted",
              "model": {"id": "synthetic-review-model", "reasoning_effort": "synthetic"}, "required_access": ["repository_read", "browser"],
              "artifact_hashes": {**{n + ".json": digest(data[n]) for n in ("batch_manifest", "results", "findings", "progress")}, "REPORT.md": file_hash(directory / "REPORT.md")},
              "record_refs": assignment["record_refs"], "reason": "SYNTHETIC receipt only", "reviewed_at": TIME}
        for item in batch_items:
            result = next(r for r in result_items if r["record_ref"] == item["record_ref"])
            coverage_items.append({"record_ref": item["record_ref"], "entity_key": item["entity_key"], "collection": item["collection"], "group": item["group"], "batch_id": batch_id,
                                   "review_sha256": digest(data["review"]), "fingerprints": item["fingerprints"], "checked_aspects": ASPECTS, "unchecked_aspects": [],
                                   "open_finding_ids": result["finding_ids"], "unresolved_aspects": [], "reaudited": False, "current_for_release": True})
            for group in [item["collection"]] + (["landmarks/" + item["group"]] if item["collection"] == "landmarks" else []):
                c = counters.setdefault(group, {k: 0 for k in ("assigned", "checked", "reports_accepted", "needs_changes", "reaudited", "current_for_release", "unresolved")})
                for name in ("assigned", "checked", "reports_accepted", "current_for_release"):
                    c[name] += 1
                c["needs_changes"] += bool(result["finding_ids"])
        batches[batch_id] = data
        for name in ("batch_manifest", "results", "findings", "progress", "review"):
            write(directory / (name + ".json"), data[name])
    write(root / "audit/retention_review.json", {"gate": "G-RETENTION", "decision": "accepted", "bundle_sha256": digest(bundle),
           "author_id": "synthetic-integrator", "reviewer_id": "synthetic-retention-reviewer", "reason": "SYNTHETIC receipt only, no real authority"})
    coverage = {"audit_cycle_id": "SYNTHETIC", "release_id": scope["release_id"], "scope_sha256": digest(scope), "items": coverage_items,
                "counters": counters, "transfers": [], "retention_passed": True,
                "retention_receipt": {"path": "audit/retention_review.json", "sha256": file_hash(root / "audit/retention_review.json")}, "publication_ready": not with_error}
    write(root / "audit/scope_manifest.json", scope)
    write(root / "audit/coverage.json", coverage)
    write(root / "renderer_manifest.json", renderer)
    return scope, batches, coverage, renderer


if __name__ == "__main__":
    base, tasks, package, inputs = environment(sys.argv[1])
    audit_environment(sys.argv[1], base, with_error=True)
