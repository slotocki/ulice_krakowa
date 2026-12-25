"""S03-PILOT: immutable candidate import for the 24 assigned keys; no integration.

The preview calls S02's pure projection, never its accepted staging writer.
No legacy chronology, patron, measurement or act is promoted to public facts.
"""
import argparse
import copy
import json
from pathlib import Path

from scripts.curation.core import read, write, digest, file_hash, require, validate_bundle
from scripts.curation.build import project_record
from scripts.curation.registry import GROUPS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_ROOT = ROOT / "data/curation/patches/S03-PILOT"
AUTHOR = "/root/worker_s03_pilot"
READ_AT = "2026-10-08T21:03:39Z"  # UTC reading checkpoint returned by clock tool.
UNKNOWN = {"precision": "unknown", "start": None, "end": None, "original_label": None}
INPUT_FILES = {c: "data/krakow_" + c + ".geojson" for c in ("streets", "landmarks")}


def pending(reason):
    return {"decision": "unreviewed", "author_id": AUTHOR, "reviewer_id": None,
            "reviewed_at": None, "reason": reason, "evidence_read": False}


def language(value):
    if isinstance(value, dict):
        return {lang: value.get(lang) if isinstance(value.get(lang), str) else None for lang in ("pl", "en", "de")}
    return {"pl": value if isinstance(value, str) else None, "en": None, "de": None}


def source(key, title, url=None, kind="registry", content_hash=None, access="available"):
    return {"source_id": key, "title": title, "author_or_authority": None, "edition": None,
            "publication_date": copy.deepcopy(UNKNOWN), "document_url": url, "pdf_url": url if kind == "scan" else None,
            "document_kind": kind, "authority": None, "number": None, "access_status": access,
            "rights": {"status": "unknown", "license_id": None, "license_url": None, "reason": "No rights determination in pilot"},
            "content_sha256": content_hash, "status": "unreviewed", "review": pending("Candidate source awaiting independent review"),
            "dates": {k: copy.deepcopy(UNKNOWN) for k in ("adopted", "published", "effective")}, "entity_keys": [], "relations": []}


def evidence(source_id, section, excerpt=None, representation="paraphrase", method="catalogue", scope=None):
    return {"source_id": source_id, "locator": {"section": section, "page_printed": None, "page_file": None,
            "page_file_indexing": "one_based"}, "excerpt": excerpt, "representation": representation,
            "method": method, "accessed_at": READ_AT, "search_scope": scope}


def claim(claim_id, entity, kind, value, evidences, status="unreviewed"):
    return {"claim_id": claim_id, "entity_key": entity, "source_id": None, "claim_type": kind,
            "value": value, "evidence": evidences, "status": status,
            "review": pending("Author proposal, not independently accepted"), "supersedes": [], "confidence": None}


def input_checks(card, root=ROOT):
    return {p: {"expected": h, "actual": file_hash(root / p), "matches": file_hash(root / p) == h}
            for p, h in card["input_hashes"].items()}


def select_scope(registry, keys):
    require(len(keys) == 24 and len(set(keys)) == 24, "pilot requires exactly 24 assigned unique keys")
    entities = [copy.deepcopy(e) for e in registry["entities"] if e["entity_key"] in keys]
    require({e["entity_key"] for e in entities} == set(keys), "unknown assigned entity")
    assigned_scoped = {r["collection"] + ":" + r["id"]: e["entity_key"] for e in entities for r in e["legacy_refs"]}
    require(len(assigned_scoped) == 24, "pilot assignment requires 24 distinct representations")
    require(sum(s.startswith("streets:") for s in assigned_scoped) == 12, "pilot must have 12 streets and 12 landmarks")
    old_links = registry["legacy_links"]
    links = {s.split(":", 1)[1]: copy.deepcopy(old_links[s.split(":", 1)[1]]) for s in assigned_scoped}
    context_keys = {k for link in links.values() for k in link["choices"]} - set(keys)
    # A historical preferred choice can be outside this sample. Retain that opaque
    # identity as context ONLY; never import its record or claims into the pilot.
    entities.extend(copy.deepcopy(e) for e in registry["entities"] if e["entity_key"] in context_keys)
    all_keys = set(keys) | context_keys
    scoped = {r["collection"] + ":" + r["id"]: e["entity_key"] for e in entities for r in e["legacy_refs"]}
    return {**copy.deepcopy(registry), "entities": entities, "legacy_map": scoped,
            "legacy_links": links, "additional_map": {k: v for k, v in registry["additional_map"].items() if v in keys},
            "cases": [copy.deepcopy(c) for c in registry["cases"] if set(c["entity_keys"]).issubset(all_keys)]}


def import_candidates(card, root=ROOT):
    checks = input_checks(card, root)
    require(all(c["matches"] for c in checks.values()), "assigned input drift; stop before candidate import")
    registry = select_scope(read(root / "data/curation/entities.json"), card["entity_keys"])
    # A pilot bundle pins its whole assigned input set, including adapter/contract.
    # This is a copy; the shared opaque identity registry is never rewritten.
    registry['baseline_hashes'] = copy.deepcopy(card['input_hashes'])
    sources, claims, records, originals, scope = [], [], [], [], []
    for collection, path in INPUT_FILES.items():
        sid = "legacy:" + collection
        sources.append(source(sid, "Frozen legacy input: " + path, content_hash=file_hash(root / path)))
        for index, feature in enumerate(read(root / path)["features"]):
            props = feature["properties"]
            ref = collection + ":" + props["id"]
            if ref not in registry["legacy_map"] or registry["legacy_map"][ref] not in card["entity_keys"]:
                continue
            key = registry["legacy_map"][ref]
            original = copy.deepcopy(feature)
            originals.append({"entity_key": key, "record_ref": ref, "input_path": path,
                              "input_index": index, "canonical_sha256": digest(original), "feature": original})
            ids = []
            for field, value in sorted(props.items()):
                cid = "legacy:" + key + ":" + field
                ids.append(cid)
                # Generic archive claims retain EXACT values, including partial translations.
                claims.append(claim(cid, key, "legacy_property", {"field": field, "value": copy.deepcopy(value)},
                                    [evidence(sid, "/features/" + str(index) + "/properties/" + field,
                                              "Archived legacy property " + field + "; exact value retained in claim.value, not historical proof.")]))
            records.append({"record_ref": ref, "entity_key": key, "collection": collection, "legacy_id": props["id"],
                            "is_landmark": collection == "landmarks", "landmark_group": props.get("landmark_group") if collection == "landmarks" else None,
                            "geometry": copy.deepcopy(feature["geometry"]),
                            "metadata": {"legacy_feature": original, "legacy_feature_sha256": digest(original), "input_index": index,
                                         "structural_status": "unreviewed", "scope": "S03-PILOT candidate only"},
                            "structural": {"name": language(props.get("name")), "prefix": language(props.get("prefix")),
                                           "full_name": language(props.get("full_name") or props.get("name")),
                                           "district": language(None), "length_meters": None, "districts": [],
                                           "primary_district": None, "district_status": "unknown", "metric_crs": None,
                                           "historical_district_claim_ids": []}, "claim_ids": ids})
            scope.append({"entity_key": key, "record_ref": ref, "name": language(props.get("name")), "prefix": language(props.get("prefix")),
                          "geometry_type": feature["geometry"]["type"], "landmark_group": props.get("landmark_group"),
                          "legacy_year": props.get("year"), "reason": "Fixed task assignment; legacy fields remain candidates"})
    additional_raw = read(root / "data/krakow_additional_landmarks.json")
    additional = []
    for section, group in GROUPS.items():
        for item in additional_raw[section]:
            ref = "landmarks:" + item["id"]
            if ref in registry["legacy_map"]:
                additional.append({"input_ref": "additional:" + section + ":" + item["id"], "entity_key": registry["legacy_map"][ref],
                                   "record_ref": ref, "group": group, "legacy_id": item["id"], "data": copy.deepcopy(item)})
    require(len(additional) == 12, "every selected landmark must retain its additional entry")
    bundle = {"schema_version": "1.0.0", "baseline_hashes": registry["baseline_hashes"], "registry": registry,
              "sources": sources, "claims": claims, "records": sorted(records, key=lambda r: r["record_ref"]),
              "additional": sorted(additional, key=lambda a: a["input_ref"]), "additional_metadata": copy.deepcopy(additional_raw.get("metadata", {})),
              "identity_decisions": [], "applied_packages": {}, "provenance": []}
    validate_bundle(bundle)
    return bundle, sorted(originals, key=lambda x: x["record_ref"]), scope, checks


def preview(bundle):
    """Unaccepted visual preview only. Public facts filtered by S02; no staging receipt."""
    validate_bundle(bundle)
    claims = {c["claim_id"]: c for c in bundle["claims"]}
    sources = {s["source_id"]: s for s in bundle["sources"]}
    return {c: {"type": "FeatureCollection", "features": [project_record(r, claims, sources) for r in bundle["records"] if r["collection"] == c]}
            for c in ("streets", "landmarks")}


def run(output, root=ROOT, card=None):
    output = Path(output).resolve()
    require(output.is_relative_to(OUTPUT_ROOT.resolve()), "output outside assigned pilot package")
    require(not output.exists(), "immutable output already exists")
    task = card or next(t for t in read(root / "data/curation/tasks.json")["tasks"] if t["task_id"] == "S03-PILOT")
    require(task["task_id"] == "S03-PILOT", "wrong task card")
    bundle, originals, scope, checks = import_candidates(task, root)
    # Scope is fixed and recorded BEFORE writing the migration result.
    write(output / "scope.json", {"entity_keys": task["entity_keys"], "items": scope,
                                 "selection": "Fixed card assignment; no sample substitution",
                                 "context_only_identity_keys": sorted(set(e["entity_key"] for e in bundle["registry"]["entities"]) - set(task["entity_keys"]))})
    write(output / "input_hash_checks.json", checks)
    write(output / "original_records.json", originals)
    write(output / "candidate_bundle.json", bundle)
    for collection, value in preview(bundle).items():
        write(output / "candidate_projection" / ("krakow_" + collection + ".geojson"), value)
    write(output / "candidate_projection/legacy_map.json", {"scoped": bundle["registry"]["legacy_map"], "links": bundle["registry"]["legacy_links"]})
    write(output / "candidate_projection/preview_status.json", {"status": "unreviewed", "accepted_base": False,
          "publication_authorized": False, "note": "Pure candidate projection; never substitute for independently accepted staging"})
    return {"records": len(bundle["records"]), "additional": len(bundle["additional"]), "claims": len(bundle["claims"]), "sha256": digest(bundle)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--input-root", default=str(ROOT))
    parser.add_argument("--card", help="Saved S03-PILOT entry card for reproduction against frozen inputs")
    args = parser.parse_args()
    print(json.dumps(run(args.output, Path(args.input_root), read(args.card) if args.card else None), ensure_ascii=False))


if __name__ == "__main__":
    main()
