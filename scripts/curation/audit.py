"""Technical completeness/freshness checks for S08-AUDIT; never an audit of facts."""
from pathlib import Path

from .core import require, schema_check, unique_index, digest, file_hash, read, review_check, validate_bundle
from .packages import within
from .schema_definitions import ASPECTS


def scope_items(bundle, renderer):
    validate_bundle(bundle)
    entities = unique_index(bundle["registry"]["entities"], "entity_key")
    sources = unique_index(bundle["sources"], "source_id")
    claims = unique_index(bundle["claims"], "claim_id")
    items = []
    for record in sorted(bundle["records"], key=lambda r: r["record_ref"]):
        key = record["entity_key"]
        entity_claims = sorted((c for c in claims.values() if c["entity_key"] == key), key=lambda c: c["claim_id"])
        source_ids = {e["source_id"] for c in entity_claims for e in c["evidence"]}
        inputs = {a["input_ref"]: digest(a) for a in bundle["additional"] if a["record_ref"] == record["record_ref"]}
        fingerprints = {"record": digest(record), "entity": digest({"entity": entities[key], "claims": entity_claims}),
                        "sources": {s: digest(sources[s]) for s in sorted(source_ids)}, "renderer": renderer, "additional": inputs}
        items.append({"record_ref": record["record_ref"], "entity_key": key, "collection": record["collection"],
                      "group": record["landmark_group"], "additional_refs": sorted(inputs), "fingerprints": fingerprints})
    return items


def validate_audit(scope, batches, coverage, current_bundle, renderer, root):
    schema_check("scope_manifest", scope)
    schema_check("coverage", coverage)
    for path, expected in renderer.items():
        require(file_hash(within(root, path)) == expected, "stale renderer dependency " + path)
    require(bool(renderer), "renderer fingerprint list cannot be empty")
    actual = unique_index(scope_items(current_bundle, renderer), "record_ref")
    scoped = unique_index(scope["items"], "record_ref")
    require(actual == scoped, "scope missing/stale/substituted record, entity, source, renderer or additional representation")
    require(scope["staging_sha256"] == digest(current_bundle), "scope staging fingerprint stale")
    assignments = unique_index(scope["assignments"], "batch_id")
    assigned = {}
    entity_batches = {}
    for batch_id, assignment in assignments.items():
        for record_ref in assignment["record_refs"]:
            require(record_ref in actual and record_ref not in assigned, "unknown/overlapping assignment " + record_ref)
            require(actual[record_ref]["collection"] == assignment["collection"], "streets/landmarks assignments mixed")
            assigned[record_ref] = batch_id
            entity_key = actual[record_ref]["entity_key"]
            require(entity_batches.get(entity_key, batch_id) == batch_id, "entity split between audit cards/batches")
            entity_batches[entity_key] = batch_id
    require(set(assigned) == set(actual), "audit scope has unassigned records")
    require(set(batches) == set(assignments), "missing/extra batch reports")
    coverage_items = unique_index(coverage["items"], "record_ref")
    require(set(coverage_items) == set(actual), "coverage missing/extra record")
    require(coverage["scope_sha256"] == digest(scope) and coverage["release_id"] == scope["release_id"] and
            coverage["audit_cycle_id"] == scope["audit_cycle_id"], "coverage release/scope mismatch")
    if coverage["retention_passed"]:
        pinned = coverage["retention_receipt"]
        require(pinned is not None, "G-RETENTION acceptance receipt missing")
        path = within(root, pinned["path"])
        require(file_hash(path) == pinned["sha256"], "G-RETENTION acceptance receipt stale")
        receipt = schema_check("retention_review", read(path))
        require(receipt["decision"] == "accepted" and receipt["author_id"] != receipt["reviewer_id"] and
                receipt["bundle_sha256"] == digest(current_bundle), "G-RETENTION current independent acceptance missing")
    counters = {}
    all_publication_ready = coverage["retention_passed"]
    all_findings = set()
    transfers = unique_index(coverage["transfers"], "record_ref")
    for batch_id, data in sorted(batches.items()):
        for schema, name in (("batch_manifest", "batch_manifest"), ("results", "results"), ("findings", "findings"),
                             ("progress", "progress"), ("audit_review", "review")):
            schema_check(schema, data[name])
            require(data[name]["batch_id"] == batch_id, "batch artifact belongs to other batch")
        manifest, results, findings, progress, review = [data[k] for k in ("batch_manifest", "results", "findings", "progress", "review")]
        expected_refs = set(assignments[batch_id]["record_refs"])
        old_scope = schema_check("scope_manifest", read(within(root, manifest["scope_path"])))
        require(digest(old_scope) == manifest["scope_sha256"] and old_scope["release_id"] == manifest["release_id"], "batch archived scope stale")
        old_items = unique_index(old_scope["items"], "record_ref")
        require(all(k in old_items and old_items[k] == actual[k] for k in expected_refs), "batch archived dependencies differ")
        if manifest["release_id"] == scope["release_id"]:
            require(manifest["scope_sha256"] == digest(scope), "batch scope/release stale")
        else:
            for k in expected_refs:
                require(k in transfers and transfers[k]["from_release_id"] == manifest["release_id"] and
                        transfers[k]["review_sha256"] == digest(review), "old batch lacks explicit acceptance transfer")
        manifest_items = unique_index(manifest["items"], "record_ref")
        require(manifest_items == {k: actual[k] for k in expected_refs}, "batch missing/stale item")
        for name in ("results", "progress", "review"):
            require(data[name]["audit_revision"] == manifest["audit_revision"], "audit revision mismatch")
        for path, expected in manifest["dependencies"].items():
            require(file_hash(within(root, path)) == expected, "stale audit dependency " + path)
        artifact_hashes = {name + ".json": digest(data[name]) for name in ("batch_manifest", "results", "findings", "progress")}
        report_path = data.get("report_path")
        require(report_path is not None, "missing batch REPORT.md")
        artifact_hashes["REPORT.md"] = file_hash(within(root, report_path))
        require(review["artifact_hashes"] == artifact_hashes, "audit review does not bind all artifacts")
        require(review["decision"] == "accepted" and review["reviewer_id"] != manifest["author_id"] and
                review["author_id"] == manifest["author_id"], "independent audit acceptance missing")
        require(set(review["record_refs"]) == expected_refs and set(progress["completed_record_refs"]) == expected_refs and
                progress["objects_since_checkpoint"] == 0, "audit review/progress incomplete")
        result_items = unique_index(results["items"], "record_ref")
        require(set(result_items) == expected_refs, "results missing record")
        finding_items = unique_index(findings["items"], "finding_id")
        require(not set(finding_items) & all_findings, "duplicate cross-batch finding ID")
        all_findings |= set(finding_items)
        for finding in finding_items.values():
            require(set(finding["record_refs"]).issubset(expected_refs), "finding outside batch")
            for evidence in finding["evidence"]:
                path = evidence["path"]
                require(path in manifest["dependencies"] and manifest["dependencies"][path] == evidence["sha256"], "finding evidence not pinned")
                require(set(evidence["record_refs"]).issubset(finding["record_refs"]), "finding evidence outside scoped records")
                target = within(root, path)
                require(target.is_file() and file_hash(target) == manifest["dependencies"][path], "finding evidence missing/stale")
                # Evidence is scoped to the individual result and the reported aspect;
                # dependency membership alone does not prove it concerns this object.
                for record_ref in evidence["record_refs"]:
                    result = result_items[record_ref]
                    aspect_paths = {e.split("#", 1)[0] for e in result["aspects"][finding["aspect"]]["evidence"]}
                    require(path == result["card_path"] or path in aspect_paths, "finding evidence outside scoped aspect")
            require(set(finding["record_refs"]) == {r for e in finding["evidence"] for r in e["record_refs"]}, "finding evidence misses scoped record")
            for record_ref in finding["record_refs"]:
                require(finding["finding_id"] in result_items[record_ref]["finding_ids"], "finding absent from individual card result")
        for record_ref, result in result_items.items():
            item, cv = actual[record_ref], coverage_items[record_ref]
            require(result["entity_key"] == item["entity_key"] and result["fingerprints"] == item["fingerprints"], "individual audit stale")
            require(file_hash(within(root, result["card_path"])) == result["card_sha256"], "missing/stale individual object card")
            card = Path(result["card_path"]).as_posix()
            require(card in manifest["dependencies"] and manifest["dependencies"][card] == result["card_sha256"], "card missing from pinned dependencies")
            unchecked, unresolved = [], []
            failed = []
            for aspect_name, aspect in result["aspects"].items():
                if aspect["status"] == "not_checked":
                    unchecked.append(aspect_name)
                    continue
                require(aspect["checked_at"] is not None, "aspect lacks actual check timestamp")
                if aspect["status"] != "not_applicable":
                    require(bool(aspect["evidence"]), "checked aspect lacks evidence/attempt")
                if aspect_name in ("identity", "translations", "geometry_districts", "ui_drawer", "ui_search", "ui_map", "ui_sources_links", "legacy_links"):
                    require(aspect["status"] != "not_applicable", "mandatory audit aspect marked not_applicable")
                for evidence in aspect["evidence"]:
                    path = evidence.split("#", 1)[0]
                    require(path in manifest["dependencies"], "aspect evidence not pinned")
                if aspect_name.startswith("ui_") or aspect_name in ("landmark_group_filters", "legacy_links"):
                    if aspect["status"] != "not_applicable":
                        require(any(any(t in tool.lower() for t in ("browser", "cua", "playwright")) for tool in aspect["tools"]), "UI check lacks browser access")
                if item["collection"] == "landmarks" and aspect_name in ("landmark_group_filters", "additional_inputs", "legacy_links"):
                    require(aspect["status"] != "not_applicable", "landmark mandatory aspect omitted")
                if aspect["status"] == "unresolved":
                    unresolved.append(aspect_name)
                if aspect["status"] == "fail":
                    failed.append(aspect_name)
            require(not unchecked, "G-AUDIT-BATCH not_checked: " + record_ref + ":" + ",".join(unchecked))
            require(set(result["finding_ids"]).issubset(finding_items), "unknown finding on result")
            for aspect_name in failed:
                require(any(finding_items[f]["aspect"] == aspect_name for f in result["finding_ids"]), "failed aspect lacks finding")
            open_ids = sorted(f for f in result["finding_ids"] if finding_items[f]["status"] == "open")
            ready = not result["unconfirmed_fact_as_certain"] and not any(finding_items[f]["priority"] in ("P0", "P1") for f in open_ids)
            # An accepted failure remains a valid report, with publication separately blocked.
            all_publication_ready &= ready
            require(cv["entity_key"] == item["entity_key"] and cv["collection"] == item["collection"] and cv["group"] == item["group"] and
                    cv["batch_id"] == batch_id and cv["review_sha256"] == digest(review) and cv["fingerprints"] == item["fingerprints"] and
                    set(cv["checked_aspects"]) == set(ASPECTS) and not cv["unchecked_aspects"] and
                    sorted(cv["open_finding_ids"]) == open_ids and sorted(cv["unresolved_aspects"]) == sorted(unresolved) and cv["current_for_release"], "coverage row misrepresents audit")
            group_keys = [item["collection"]] + (["landmarks/" + item["group"]] if item["collection"] == "landmarks" else [])
            for group_key in group_keys:
                count = counters.setdefault(group_key, {k: 0 for k in ("assigned", "checked", "reports_accepted", "needs_changes", "reaudited", "current_for_release", "unresolved")})
                for key in ("assigned", "checked", "reports_accepted", "current_for_release"):
                    count[key] += 1
                count["needs_changes"] += bool(open_ids)
                count["reaudited"] += cv["reaudited"]
                count["unresolved"] += bool(unresolved)
    for transfer in coverage["transfers"]:
        schema_check("transfer", transfer)
        review_check(transfer["review"], True)
        require(transfer["to_release_id"] == scope["release_id"] and transfer["from_release_id"] != transfer["to_release_id"], "invalid acceptance transfer release")
        require(transfer["record_ref"] in actual and transfer["before"] == transfer["after"] == actual[transfer["record_ref"]]["fingerprints"], "changed dependencies cannot inherit acceptance")
        require(file_hash(within(root, transfer["review_path"])) == transfer["review_sha256"], "transfer old receipt stale")
        old = schema_check("audit_review", read(within(root, transfer["review_path"])))
        require(old["decision"] == "accepted" and old["author_id"] != old["reviewer_id"] and transfer["record_ref"] in old["record_refs"], "transfer old review not accepted")
    require(coverage["counters"] == counters, "coverage counters differ from individual results")
    require(coverage["publication_ready"] == bool(all_publication_ready), "accepted report confused with publication readiness")
    return {"reports_accepted": True, "publication_ready": bool(all_publication_ready), "counters": counters}
