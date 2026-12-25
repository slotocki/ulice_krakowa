"""Deterministic staging projection from an accepted adapter and accepted packages."""
import copy
from pathlib import Path

from .core import read, write, digest, file_hash, require, validate_bundle, retention, illustration_check, current_public_claims
from .packages import validate_tasks, load_package, apply_package, within

MAX_GEOJSON_BYTES = 6.5 * 1024 * 1024
PUBLIC_STATUSES = {"verified", "uncertain", "disputed"}
TEXT_TYPES = {"biography", "etymology", "literal_meaning", "summary", "category"}


def accepted_base(bundle, receipt, tasks_registry, root, input_root):
    tasks = validate_tasks(tasks_registry)
    require(receipt.get("task_id") in tasks, "adapter task missing")
    task = tasks[receipt["task_id"]]
    require(task["status"] in ("accepted", "integrated") and receipt.get("decision") == "accepted", "adapter has no independent acceptance")
    require(receipt.get("bundle_sha256") == digest(bundle), "adapter acceptance stale")
    require(receipt.get("reviewer_id") and receipt["reviewer_id"] != receipt.get("author_id") and
            receipt["reviewer_id"] == task.get("reviewer_id"), "adapter independent reviewer missing")
    require(task.get("review_artifact") and file_hash(within(root, task["review_artifact"])) == task.get("review_artifact_sha256"), "adapter task receipt stale")
    require(read(within(root, task["review_artifact"])) == receipt, "adapter receipt differs from task")
    require(bundle["baseline_hashes"] == task["input_hashes"], "adapter baseline differs from assigned inputs")
    for path, expected in bundle["baseline_hashes"].items():
        require(file_hash(within(input_root, path)) == expected, "adapter input stale: " + path)
    # Dependencies of the accepted adapter must themselves still have valid receipts.
    from .packages import dependency_check
    for dep in task["depends_on"]:
        require(dep in tasks, "missing adapter dependency")
        d = tasks[dep]
        dependency_check({"task_id": dep, "review_path": d.get("review_artifact"),
                          "review_sha256": d.get("review_artifact_sha256")}, tasks, root)


def project_record(record, claims, sources):
    structural = record["structural"]
    props = {"id": record["legacy_id"], "entity_key": record["entity_key"],
             "is_landmark": record["is_landmark"], "landmark_group": record["landmark_group"],
             "name": structural["name"], "prefix": structural["prefix"], "full_name": structural["full_name"],
             "district": structural["district"], "districts": structural["districts"],
             "primary_district": structural["primary_district"], "district_status": structural["district_status"],
             "year": None, "patron": None, "sources": [], "source": None,
             "chronology": {"events": [], "naming_year": None, "earliest_attestation_year": None},
             "resolution": {"has_resolution": False, "documents": []}, "claim_statuses": {}}
    if structural["length_meters"] is not None:
        props["length_meters"] = structural["length_meters"]
    used = {}
    public_ids = {c["claim_id"] for c in current_public_claims(claims, record["claim_ids"])}
    for claim_id in sorted(record["claim_ids"]):
        claim = claims[claim_id]
        props["claim_statuses"][claim_id] = claim["status"]
        if claim_id not in public_ids:
            continue
        for evidence in claim["evidence"]:
            used.setdefault(evidence["source_id"], set()).add(claim_id)
        kind, value = claim["claim_type"], claim["value"]
        if kind in TEXT_TYPES:
            require(isinstance(value, dict) and set(value) == {"pl", "en", "de"}, "text claim must have explicit PL/EN/DE")
            require(kind not in props, "multiple current claims for public field " + kind)
            props[kind] = copy.deepcopy(value)
        elif kind == "chronology_event":
            props["chronology"]["events"].append(copy.deepcopy(value))
            date = value["date"]
            year = date["start"] if date["precision"] == "year" else int(date["start"][:4]) if date["precision"] == "day" else None
            if claim["status"] == "verified" and year is not None:
                if value["event_type"] in ("name_assigned", "name_changed"):
                    previous = props["chronology"]["naming_year"]
                    props["chronology"]["naming_year"] = max(previous, year) if previous is not None else year
                elif value["event_type"] == "name_attested":
                    previous = props["chronology"]["earliest_attestation_year"]
                    props["chronology"]["earliest_attestation_year"] = min(previous, year) if previous is not None else year
        elif kind == "patronage":
            require("patronage" not in props, "conflicting current patronage claims")
            if value["kind"] in ("person", "multiple_people", "fictional"):
                require(all(claims[c]["status"] == "verified" and claims[c]["entity_key"] == record["entity_key"]
                            for c in value["identity_claim_ids"]), "patron dedication unresolved")
                require(props["patron"] is None, "multiple patronage claims")
                props["patron"] = copy.deepcopy(value)
            props["patronage"] = copy.deepcopy(value)
        elif kind == "document_link":
            require(isinstance(value, dict) and set(value) == {"source_id", "relation"}, "invalid document link")
            require(value["source_id"] in sources, "unknown document")
            source = sources[value["source_id"]]
            require(record["entity_key"] in source["entity_keys"], "document does not cover entity")
            props["resolution"]["documents"].append(value)
            if claim["status"] == "verified" and source["document_kind"] == "adopted_act" and value["relation"] in ("names", "renames"):
                props["resolution"]["has_resolution"] = True
        elif kind == "illustration":
            illustration_check(claim, claims)
            props.setdefault("illustrations", []).append(copy.deepcopy(value))
    props["year"] = props["chronology"]["naming_year"]
    for source_id in sorted(used):
        source = sources[source_id]
        props["sources"].append({"source_id": source_id, "name": source["title"], "url": source["document_url"], "claim_ids": sorted(used[source_id])})
    props["source"] = props["sources"][0] if props["sources"] else None
    return {"type": "Feature", "id": record["legacy_id"], "geometry": copy.deepcopy(record["geometry"]), "properties": props}


def build(base, packages):
    validate_bundle(base)
    current = copy.deepcopy(base)
    seen_targets = set()
    for package in sorted(packages, key=lambda p: p["manifest"]["package_id"]):
        if package["manifest"]["package_id"] not in current["applied_packages"]:
            targets = {(o["target"], o["key"]) for o in package["proposals"]["operations"]}
            require(not targets & seen_targets, "overlapping package assignments")
            seen_targets |= targets
        current = apply_package(current, package)
    retention_report = retention(base, current)
    claims = {c["claim_id"]: c for c in current["claims"]}
    sources = {s["source_id"]: s for s in current["sources"]}
    outputs = {"bundle.json": current, "retention.json": retention_report}
    for collection in ("streets", "landmarks"):
        outputs[f"krakow_{collection}.geojson"] = {"type": "FeatureCollection", "features": [
            project_record(r, claims, sources) for r in sorted(current["records"], key=lambda r: r["record_ref"]) if r["collection"] == collection]}
    # Preserve additional metadata and full candidate entries verbatim, outside public fact projection.
    additional = {"metadata": current["additional_metadata"], "entries": current["additional"]}
    outputs["additional_inputs.json"] = additional
    outputs["legacy_map.json"] = {"scoped": current["registry"]["legacy_map"], "links": current["registry"]["legacy_links"], "additional": current["registry"]["additional_map"],
        "redirects": {e["entity_key"]: e["merged_into"] for e in current["registry"]["entities"] if e["merged_into"]},
        "aliases": {e["entity_key"]: e["aliases"] for e in current["registry"]["entities"]}}
    outputs["applied_packages.json"] = {"packages": current["applied_packages"], "provenance": current["provenance"]}
    published_illustrations = [illustration_check(c, claims) for r in current["records"] for c in current_public_claims(claims, r["claim_ids"])
                              if c["claim_type"] == "illustration"]
    outputs["published_sources.json"] = {"sources": [sources[k] for k in sorted(sources) if any(
        e["source_id"] == k for c in claims.values() if c["status"] in PUBLIC_STATUSES for e in c["evidence"])],
        "illustrations": [v for _, v in sorted({digest(v): v for v in published_illustrations}.items())]}
    from .core import canonical
    for name in ("krakow_streets.geojson", "krakow_landmarks.geojson"):
        require(len(canonical(outputs[name])) < MAX_GEOJSON_BYTES, "GeoJSON exceeds configured size budget: " + name)
    outputs["build_manifest.json"] = {"schema_version": "1.0.0", "base_sha256": digest(base), "output_sha256": {k: digest(v) for k, v in sorted(outputs.items())},
                                      "applied_packages": current["applied_packages"], "publication_authorized": False}
    return outputs


def staging(base_path, receipt_path, task_path, package_dirs, output, root, input_root):
    root, output = Path(root).absolute().resolve(), Path(output).absolute().resolve()
    require(output.is_relative_to(root / "data/curation/patches/S02") or
            output.is_relative_to(root / "staging"), "output must be staging/ or S02 package staging; production target forbidden")
    require(not output.exists(), "staging directory already exists; immutable build")
    require(not Path(base_path).resolve().is_relative_to(output), "output overlaps input")
    base, tasks = read(base_path), read(task_path)
    accepted_base(base, read(receipt_path), tasks, root, input_root)
    packages = [load_package(p, tasks, root, input_root) for p in package_dirs]
    outputs = build(base, packages)
    # All validation finishes before the first write.
    output.mkdir(parents=True)
    for name, value in outputs.items():
        write(output / name, value)
    return outputs["build_manifest.json"]
