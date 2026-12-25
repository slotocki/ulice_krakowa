"""Generate the pinned JSON Schema 2020-12 contract (offline, no remote refs)."""
import json
from pathlib import Path

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "data/curation/schemas"


def obj(properties, required=None, extra=False):
    return {"type": "object", "properties": properties,
            "required": list(properties) if required is None else required,
            "additionalProperties": extra}


def arr(item, minimum=0, unique=False):
    return {"type": "array", "items": item, "minItems": minimum, "uniqueItems": unique}


def ref(name):
    return {"$ref": "#/$defs/" + name}


S = {"type": "string", "minLength": 1}
N = {"type": ["string", "null"]}
H = {"type": "string", "pattern": "^[a-f0-9]{64}$"}
KEY = {"type": "string", "pattern": "^krk:[0-9]{6,}$"}
STATUS = {"enum": ["unreviewed", "verified", "uncertain", "disputed", "unresolved", "rejected"]}
HASHES = {"type": "object", "additionalProperties": H}
LANG = obj({"pl": N, "en": N, "de": N})
URL = {"type": ["string", "null"], "pattern": "^https://[^/@]+(?:/.*)?$"}
DEFS = {}
DEFS["date"] = obj({"precision": {"enum": ["day", "year", "range", "circa", "century", "unknown"]},
                    "start": {"type": ["integer", "string", "null"]},
                    "end": {"type": ["integer", "string", "null"]}, "original_label": N})
DEFS["date"]["oneOf"] = [
    {"properties": {"precision": {"const": "unknown"}, "start": {"type": "null"}, "end": {"type": "null"}}},
    {"properties": {"precision": {"const": "day"}, "start": {"type": "string", "format": "date"}, "end": {"type": "null"}, "original_label": S}},
    {"properties": {"precision": {"enum": ["year", "circa"]}, "start": {"type": "integer"}, "end": {"type": "null"}, "original_label": S}},
    {"properties": {"precision": {"enum": ["range", "century"]}, "start": {"type": "integer"}, "end": {"type": "integer"}, "original_label": S}}]
DEFS["locator"] = obj({"section": N, "page_printed": N,
                       "page_file": {"type": ["integer", "null"], "minimum": 1},
                       "page_file_indexing": {"const": "one_based"}})
DEFS["evidence"] = obj({"source_id": S, "locator": ref("locator"),
                        "excerpt": N, "representation": {"enum": ["quote", "paraphrase", "negative_search"]},
                        "method": {"enum": ["original", "scan", "ocr_candidate", "catalogue", "search"]},
                        "accessed_at": {"type": "string", "format": "date-time"}, "search_scope": N})
DEFS["review"] = obj({"decision": {"enum": ["unreviewed", "accepted", "needs_changes", "rejected"]},
                      "author_id": S, "reviewer_id": N, "reviewed_at": {"type": ["string", "null"], "format": "date-time"},
                      "reason": S, "evidence_read": {"type": "boolean"}})
DEFS["review"]["allOf"] = [{"if": {"properties": {"decision": {"const": "accepted"}}},
                             "then": {"properties": {"reviewer_id": S, "reviewed_at": {"type": "string", "format": "date-time"}, "evidence_read": {"const": True}}}}]
# Technical stage receipts are closed reviews with explicit task and frozen artifacts.
DEFS["stage_receipt"] = obj({**DEFS["review"]["properties"], "task_id": S, "review_task_id": S,
                              "revision": S, "artifact_hashes": {**HASHES, "minProperties": 1}, "input_hashes": HASHES,
                              "gates": {"type": "object", "minProperties": 1, "additionalProperties": {"enum": ["accepted", "needs_changes", "deferred"]}},
                              "model": obj({"id": S, "reasoning_effort": S}), "required_access": arr(S, 1)})
DEFS["stage_receipt"]["allOf"] = DEFS["review"]["allOf"]
DEFS["revision_manifest"] = obj({"task_id": S, "revision": S, "status": {"const": "ready_for_review"}, "author_id": S,
                                 "artifacts": {"type": "object", "minProperties": 1, "additionalProperties": obj({"bytes": {"type": "integer", "minimum": 0}, "sha256": H})}}, extra=True)
DEFS["legacy_ref"] = obj({"collection": {"enum": ["streets", "landmarks"]}, "id": S})
DEFS["entity"] = obj({"entity_key": KEY, "legacy_refs": arr(ref("legacy_ref"), 1), "aliases": arr(S),
                      "object_type": N, "status": STATUS, "merged_into": {"type": ["string", "null"], "pattern": "^krk:[0-9]{6,}$"},
                      "relations": arr(obj({"kind": {"enum": ["same_entity", "part_of", "successor_of", "split_from"]},
                                            "entity_key": KEY, "claim_id": S})),
                      "initial_record_hashes": HASHES})
DEFS["registry"] = obj({"schema_version": {"const": VERSION}, "baseline_hashes": HASHES,
                        "next_key": {"type": "integer", "minimum": 1}, "entities": arr(ref("entity")),
                        "legacy_map": {"type": "object", "additionalProperties": KEY},
                        "additional_map": {"type": "object", "additionalProperties": KEY},
                        "legacy_links": {"type": "object", "additionalProperties": obj({"preferred": KEY, "choices": arr(KEY, 1, True)})},
                        "cases": arr(obj({"case_id": S, "legacy_id": S, "entity_keys": arr(KEY, 2, True),
                                          "status": {"const": "unresolved"}, "reason": S}))})
DEFS["source"] = obj({"source_id": S, "title": S, "author_or_authority": N, "edition": N, "publication_date": ref("date"),
                      "document_url": URL, "pdf_url": URL, "document_kind": {"enum": ["adopted_act", "draft", "opinion", "petition", "amendment", "repeal", "book", "scan", "registry", "image", "other", "unknown"]},
                      "authority": N, "number": N, "access_status": {"enum": ["available", "unavailable", "not_checked"]},
                      "rights": obj({"status": {"enum": ["verified", "unknown"]}, "license_id": N, "license_url": URL, "reason": S}),
                      "content_sha256": {"anyOf": [H, {"type": "null"}]}, "status": STATUS, "review": ref("review"),
                      "dates": obj({"adopted": ref("date"), "published": ref("date"), "effective": ref("date")}),
                      "entity_keys": arr(KEY, unique=True),
                      "relations": arr(obj({"kind": {"enum": ["amends", "repeals", "replaces"]}, "source_id": S, "claim_id": S}))})
DEFS["sources_registry"] = obj({"schema_version": {"const": VERSION}, "sources": arr(ref("source"))})
DEFS["patronage"] = obj({"kind": {"enum": ["person", "multiple_people", "family", "fictional", "collective", "indirect", "none", "unknown"]},
                         "people": arr(obj({"person_id": S, "name": S, "birth": ref("date"), "death": ref("date"), "claim_ids": arr(S, 1, True)}), unique=True),
                         "identity_claim_ids": arr(S, unique=True), "label": N})
DEFS["patronage"]["allOf"] = [
    {"if": {"properties": {"kind": {"const": "person"}}}, "then": {"properties": {"people": {"minItems": 1, "maxItems": 1}}}},
    {"if": {"properties": {"kind": {"const": "multiple_people"}}}, "then": {"properties": {"people": {"minItems": 2}}}}]
DEFS["patronage_dedication"] = obj({"kind": DEFS["patronage"]["properties"]["kind"], "person_ids": arr(S, unique=True), "label": N})
DEFS["person_identity"] = obj({"person_id": S, "name": S})
DEFS["person_biography"] = obj({"person_id": S, "text": LANG, "birth": ref("date"), "death": ref("date")})
DEFS["illustration"] = obj({"kind": {"enum": ["portrait", "sculpture", "grave", "other"]}, "image_url": URL,
                            "file_page_url": URL, "author": N, "license_id": N, "license_url": URL,
                            "credit": N, "modifications": N, "identity_claim_id": S, "rights_claim_id": S, "caption": LANG})
DEFS["illustration_identity"] = obj({k: DEFS["illustration"]["properties"][k] for k in ("image_url", "kind")})
DEFS["illustration_rights"] = obj({k: DEFS["illustration"]["properties"][k] for k in ("image_url", "file_page_url", "author", "license_id", "license_url", "credit", "modifications")})
DEFS["identity_relation"] = obj({"kind": {"enum": ["same_entity", "part_of", "successor_of", "split_from"]}, "entity_key": KEY})
DEFS["event"] = obj({"event_type": {"enum": ["object_created", "name_attested", "name_assigned", "name_changed", "act_adopted", "act_published", "act_effective", "geometry_changed"]},
                     "claim_id": S, "subject_label": S, "date": ref("date")})
DEFS["document_link"] = obj({"source_id": S, "relation": {"enum": ["names", "renames", "constructs", "amends", "repeals", "mentions"]}})
DEFS["claim"] = obj({"claim_id": S, "entity_key": {"anyOf": [KEY, {"type": "null"}]}, "source_id": N,
                     "claim_type": S, "value": {}, "evidence": arr(ref("evidence")), "status": STATUS,
                     "review": ref("review"), "supersedes": arr(S), "confidence": {"type": ["number", "null"], "minimum": 0, "maximum": 1}})
DEFS["claim"]["allOf"] = [
    {"if": {"properties": {"claim_type": {"const": kind}}}, "then": {"properties": {"value": ref(schema)}}}
    for kind, schema in (("chronology_event", "event"), ("patronage", "patronage"), ("illustration", "illustration"), ("document_link", "document_link"),
                         ("patronage_dedication", "patronage_dedication"), ("person_identity", "person_identity"), ("person_biography", "person_biography"),
                         ("illustration_identity", "illustration_identity"), ("illustration_rights", "illustration_rights"), ("identity_relation", "identity_relation"),
                         ("metric_measurement", "metric_measurement"), ("district_measurement", "district_measurement"), ("historical_district", "historical_district"))]
DEFS["claim"]["allOf"].append({"if": {"properties": {"claim_type": {"enum": ["biography", "etymology", "literal_meaning", "summary", "category"]}}},
                              "then": {"properties": {"value": LANG}}})
DEFS["claim"]["oneOf"] = [{"properties": {"entity_key": KEY, "source_id": {"type": "null"}}},
                           {"properties": {"entity_key": {"type": "null"}, "source_id": S}}]
DEFS["geometry"] = obj({"type": {"enum": ["Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon"]}, "coordinates": {"type": "array", "minItems": 1}})
DEFS["metric_measurement"] = obj({"metric": {"const": "length_meters"}, "value": {"type": "number", "minimum": 0},
                                  "method": S, "metric_crs": S, "geometry": ref("geometry")})
DEFS["district_measurement"] = obj({"district_id": S, "boundary_layer": S, "basis": {"enum": ["length", "area"]},
                                    "share": {"type": "number", "minimum": 0, "maximum": 1}, "method": S, "metric_crs": S, "geometry": ref("geometry")})
DEFS["historical_district"] = obj({"label": S, "period": ref("date")})
DEFS["record"] = obj({"record_ref": S, "entity_key": KEY, "collection": {"enum": ["streets", "landmarks"]},
                      "legacy_id": S, "landmark_group": N, "is_landmark": {"type": "boolean"},
                      "geometry": ref("geometry"), "metadata": {"type": "object"},
                      "structural": obj({"name": LANG, "prefix": LANG, "full_name": LANG, "district": LANG,
                                         "length_meters": {"type": ["number", "null"], "minimum": 0},
                                         "length_measurement_claim_id": N,
                                         "districts": arr(obj({"district_id": S, "boundary_layer": S,
                                                               "share": {"type": ["number", "null"], "minimum": 0, "maximum": 1},
                                                               "basis": {"enum": ["length", "area", "point", "unknown"]}, "measurement_claim_id": N},
                                                              ["district_id", "boundary_layer", "share", "basis"])),
                                         "primary_district": N, "district_status": {"enum": ["assigned", "boundary", "no_intersection", "missing_geometry", "unknown"]},
                                         "metric_crs": N, "historical_district_claim_ids": arr(S)},
                                        ["name", "prefix", "full_name", "district", "length_meters", "districts", "primary_district", "district_status", "metric_crs", "historical_district_claim_ids"]), "claim_ids": arr(S, unique=True)})
DEFS["additional"] = obj({"input_ref": S, "entity_key": KEY, "record_ref": S, "group": S,
                          "legacy_id": S, "data": {"type": "object"}})
DEFS["identity_decision"] = obj({"decision_id": S, "kind": {"enum": ["change", "merge", "split", "delete", "move", "add"]},
                                 "before_hashes": HASHES, "after_hashes": HASHES, "entity_keys": arr(KEY, 1),
                                 "claim_ids": arr(S, 1), "reason": S, "review": ref("review")})
DEFS["dependency"] = obj({"task_id": S, "review_path": S, "review_sha256": H})
DEFS["bundle"] = obj({"schema_version": {"const": VERSION}, "baseline_hashes": HASHES,
                      "registry": ref("registry"), "sources": arr(ref("source")), "claims": arr(ref("claim")),
                      "records": arr(ref("record"), 1), "additional": arr(ref("additional")),
                      "additional_metadata": {"type": "object"}, "identity_decisions": arr(ref("identity_decision")),
                      "applied_packages": HASHES, "provenance": arr(obj({"package_id": S, "package_sha256": H, "review_sha256": H}))})
DEFS["operation"] = obj({"op_id": S, "target": {"enum": ["entity", "source", "claim", "record", "additional"]},
                         "action": {"enum": ["put", "delete"]}, "key": S,
                         "before_hash": {"anyOf": [H, {"type": "null"}]}, "before": {}, "after": {}})
DEFS["manifest"] = obj({"schema_version": {"const": VERSION}, "package_id": S, "task_id": S, "author_id": S,
                        "baseline_hashes": HASHES, "evidence_hashes": HASHES,
                        "entity_keys": arr(KEY, unique=True), "claim_types": arr(S, unique=True),
                        "source_ids": arr(S, unique=True), "allowed_targets": arr({"enum": ["entity", "source", "claim", "record", "additional"]}, unique=True),
                        "depends_on": arr(ref("dependency")), "files_sha256": HASHES})
# S02 manifests predate task-local evidence pins; only the new field is optional.
DEFS["manifest"]["required"].remove("evidence_hashes")
DEFS["package_review"] = obj({"package_id": S, "package_sha256": H, "reviewer_id": S,
                              "decision": {"enum": ["accepted", "needs_changes", "rejected"]},
                              "reviewed_at": {"type": "string", "format": "date-time"},
                              "operations": arr(obj({"op_id": S, "decision": {"enum": ["accepted", "needs_changes", "rejected"]}, "reason": S})),
                              "reason": S})
DEFS["proposals"] = obj({"operations": arr(ref("operation"), 1), "identity_decisions": arr(ref("identity_decision"))})
DEFS["package_evidence"] = obj({"claims": arr(ref("claim")), "sources": arr(ref("source"))})
DEFS["task_registry"] = obj({"version": S, "run_id": S, "updated_at": S, "total_tasks": {"type": "integer"},
                             "tasks": arr(obj({"task_id": S, "status": {"enum": ["not_ready", "not_started", "in_progress", "ready_for_review", "accepted", "integrated", "needs_changes", "blocked"]},
                                               "depends_on": arr(S), "input_hashes": HASHES, "evidence_hashes": HASHES,
                                               "entity_keys": arr(KEY),
                                               "model": obj({"id": S, "reasoning_effort": S}),
                                               "required_access": arr(S, 1)},
                                              ["task_id", "status", "depends_on", "input_hashes", "entity_keys"], True))}, extra=True)

# Full audit formats. A row is a representation, never just an entity count.
DEFS["fingerprints"] = obj({"record": H, "entity": H, "sources": HASHES, "renderer": HASHES, "additional": HASHES})
DEFS["audit_item"] = obj({"record_ref": S, "entity_key": KEY, "collection": {"enum": ["streets", "landmarks"]},
                          "group": N, "additional_refs": arr(S, unique=True), "fingerprints": ref("fingerprints")})
DEFS["scope_manifest"] = obj({"schema_version": {"const": VERSION}, "audit_cycle_id": S, "release_id": S,
                              "staging_sha256": H, "ordering_rule": S, "items": arr(ref("audit_item")),
                              "assignments": arr(obj({"batch_id": S, "collection": {"enum": ["streets", "landmarks"]}, "record_refs": arr(S, 1, True)}))})
DEFS["batch_manifest"] = obj({"batch_id": S, "audit_revision": S, "release_id": S, "scope_sha256": H,
                              "scope_path": S,
                              "author_id": S, "model": obj({"id": S, "reasoning_effort": S}), "required_access": arr(S, 1),
                              "items": arr(ref("audit_item"), 1), "dependencies": HASHES})
DEFS["aspect"] = obj({"status": {"enum": ["pass", "fail", "unresolved", "not_applicable", "not_checked"]},
                      "reason": S, "evidence": arr(S), "checked_at": {"type": ["string", "null"], "format": "date-time"},
                      "tools": arr(S)})
ASPECTS = ["identity", "patronage_biography", "etymology_literal", "chronology_names", "acts_sources_quotes",
           "illustration_rights", "translations", "geometry_districts", "ui_drawer", "ui_search", "ui_map",
           "ui_sources_links", "landmark_group_filters", "additional_inputs", "legacy_links"]
DEFS["result"] = obj({"record_ref": S, "entity_key": KEY, "fingerprints": ref("fingerprints"), "card_path": S,
                      "card_sha256": H, "aspects": obj({a: ref("aspect") for a in ASPECTS}), "finding_ids": arr(S),
                      "unconfirmed_fact_as_certain": {"type": "boolean"}})
DEFS["results"] = obj({"batch_id": S, "audit_revision": S, "items": arr(ref("result"))})
DEFS["finding_evidence"] = obj({"path": S, "sha256": H, "record_refs": arr(S, 1, True), "locator": N})
DEFS["findings"] = obj({"batch_id": S, "items": arr(obj({"finding_id": S, "record_refs": arr(S, 1),
                                                        "priority": {"enum": ["P0", "P1", "P2"]}, "status": {"enum": ["open", "closed"]},
                                                        "aspect": {"enum": ASPECTS}, "reason": S, "evidence": arr(ref("finding_evidence"), 1),
                                                        "affected_class": N, "followup_task_id": N}))})
DEFS["progress"] = obj({"batch_id": S, "audit_revision": S, "completed_record_refs": arr(S, unique=True),
                        "last_record_ref": N, "checkpoint_sequence": {"type": "integer", "minimum": 0},
                        "objects_since_checkpoint": {"type": "integer", "minimum": 0, "maximum": 5},
                        "updated_at": {"type": "string", "format": "date-time"}})
DEFS["audit_review"] = obj({"batch_id": S, "audit_revision": S, "author_id": S, "reviewer_id": S,
                            "model": obj({"id": S, "reasoning_effort": S}), "required_access": arr(S, 1),
                            "decision": {"enum": ["accepted", "needs_changes", "rejected"]},
                            "artifact_hashes": HASHES, "record_refs": arr(S, unique=True), "reason": S,
                            "reviewed_at": {"type": "string", "format": "date-time"}})
DEFS["transfer"] = obj({"from_release_id": S, "to_release_id": S, "record_ref": S,
                        "before": ref("fingerprints"), "after": ref("fingerprints"),
                        "review_path": S, "review_sha256": H, "review": ref("review")})
DEFS["retention_review"] = obj({"gate": {"const": "G-RETENTION"}, "decision": {"enum": ["accepted", "needs_changes", "rejected"]},
                                "bundle_sha256": H, "author_id": S, "reviewer_id": S, "reason": S})
DEFS["coverage"] = obj({"audit_cycle_id": S, "release_id": S, "scope_sha256": H,
                        "items": arr(obj({"record_ref": S, "entity_key": KEY, "collection": {"enum": ["streets", "landmarks"]},
                                          "group": N, "batch_id": S, "review_sha256": H, "fingerprints": ref("fingerprints"),
                                          "checked_aspects": arr({"enum": ASPECTS}, unique=True), "unchecked_aspects": arr({"enum": ASPECTS}, unique=True),
                                          "open_finding_ids": arr(S), "unresolved_aspects": arr({"enum": ASPECTS}),
                                          "reaudited": {"type": "boolean"}, "current_for_release": {"type": "boolean"}})),
                        "counters": {"type": "object", "additionalProperties": obj({k: {"type": "integer", "minimum": 0} for k in
                          ["assigned", "checked", "reports_accepted", "needs_changes", "reaudited", "current_for_release", "unresolved"]})},
                        "transfers": arr(ref("transfer")), "retention_passed": {"type": "boolean"},
                        "retention_receipt": {"anyOf": [obj({"path": S, "sha256": H}), {"type": "null"}]}, "publication_ready": {"type": "boolean"}})


def runtime_schema(name):
    """Self-contained current schema, without rewriting pinned historical files."""
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            "$ref": "#/$defs/" + name, "$defs": DEFS}


def generate():
    SCHEMAS.mkdir(parents=True, exist_ok=True)
    contract = {"$schema": "https://json-schema.org/draft/2020-12/schema",
                "$id": "urn:cracoscope:contract:" + VERSION, "$defs": DEFS}
    (SCHEMAS / "contract.schema.json").write_text(json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name in DEFS:
        schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:cracoscope:" + name + ":" + VERSION,
                  "$ref": "urn:cracoscope:contract:" + VERSION + "#/$defs/" + name}
        (SCHEMAS / (name + ".schema.json")).write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate()
