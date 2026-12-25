"""Canonical hashing and fail-closed offline schema/semantic validation."""
import copy
import datetime as dt
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from .schema_definitions import ROOT, SCHEMAS, VERSION


class GateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(canonical(value))


@lru_cache(maxsize=None)
def schema_validator(name):
    contract = read(SCHEMAS / "contract.schema.json")
    resource = Resource.from_contents(contract)
    registry = Registry().with_resource(contract["$id"], resource)
    schema = read(SCHEMAS / (name + ".schema.json"))
    return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())


def schema_check(name, value):
    validator = schema_validator(name)
    errors = sorted(validator.iter_errors(value), key=lambda e: str(e.json_path))
    require(not errors, f"G-SCHEMA {name}: " + "; ".join(f"{e.json_path}: {e.message}" for e in errors[:6]))
    return value


def validate_date(value):
    schema_check("date", value)
    p, start, end = value["precision"], value["start"], value["end"]
    integer = lambda v: isinstance(v, int) and not isinstance(v, bool)
    if p == "unknown":
        require(start is None and end is None, "unknown date must have null boundaries")
    elif p == "day":
        require(isinstance(start, str) and end is None, "day requires ISO day and null end")
        try:
            require(dt.date.fromisoformat(start).isoformat() == start, "noncanonical ISO day")
        except ValueError as e:
            raise GateError("invalid calendar day") from e
    elif p in ("year", "circa"):
        require(integer(start) and end is None, "year/circa requires integer start and null end")
    elif p in ("range", "century"):
        require(integer(start) and integer(end) and start <= end, "range requires ordered integer years")
        if p == "century":
            require(end - start == 99, "century requires exact 100-year interval, no midpoint")
    require(p == "unknown" or bool(value["original_label"]), "known date requires original_label")


def review_check(review, accepted=False):
    schema_check("review", review)
    if accepted or review["decision"] == "accepted":
        require(review["decision"] == "accepted" and review["reviewer_id"] and
                review["reviewer_id"] != review["author_id"] and review["reviewed_at"] and
                review["evidence_read"], "independent evidence review required")


def geometry_check(geometry):
    schema_check("geometry", geometry)
    def point(p):
        require(isinstance(p, list) and 2 <= len(p) <= 3, "invalid geographic point")
        require(all(isinstance(x, (float, int)) and not isinstance(x, bool) and math.isfinite(x) for x in p), "nonfinite coordinates")
        require(-180 <= p[0] <= 180 and -90 <= p[1] <= 90, "coordinates outside geographic bounds")
    def line(points):
        require(isinstance(points, list) and len(points) >= 2, "line needs two points")
        for p in points:
            point(p)
    def polygon(rings):
        require(bool(rings), "polygon needs rings")
        for r in rings:
            line(r)
            require(len(r) >= 4 and r[0] == r[-1], "unclosed polygon ring")
    kind, c = geometry["type"], geometry["coordinates"]
    if kind == "Point":
        point(c)
    elif kind == "MultiPoint":
        for p in c:
            point(p)
    elif kind == "LineString":
        line(c)
    elif kind == "MultiLineString":
        for l in c:
            line(l)
    elif kind == "Polygon":
        polygon(c)
    elif kind == "MultiPolygon":
        for p in c:
            polygon(p)


def unique_index(items, key):
    result = {}
    for item in items:
        require(item[key] not in result, f"duplicate {key}: {item[key]}")
        result[item[key]] = item
    return result


PUBLIC_STATUSES = {"verified", "uncertain", "disputed"}


def verified_dependency(claims, claim_id, entity_key, kind):
    require(claim_id in claims, "unknown dependency claim " + str(claim_id))
    dependency = claims[claim_id]
    require(dependency["status"] == "verified" and dependency["entity_key"] == entity_key and
            dependency["claim_type"] == kind, "dependency status/subject/role mismatch: " + claim_id)
    review_check(dependency["review"], True)
    return dependency["value"]


def illustration_check(claim, claims):
    """Shared by bundle validation and every public projection, including the catalog."""
    value = claim["value"]
    require(claim["status"] == "verified", "illustration requires verified status")
    require(all(value[k] for k in ("image_url", "file_page_url", "author", "license_id", "license_url", "credit")), "illustration missing attribution")
    identity = verified_dependency(claims, value["identity_claim_id"], claim["entity_key"], "illustration_identity")
    rights = verified_dependency(claims, value["rights_claim_id"], claim["entity_key"], "illustration_rights")
    require(identity == {k: value[k] for k in ("image_url", "kind")}, "illustration identity depicts a different file/kind")
    require(rights == {k: value[k] for k in rights}, "illustration rights cover a different file/attribution")
    return value


def current_public_claims(claims, claim_ids):
    selected = [claims[k] for k in claim_ids if claims[k]["status"] in PUBLIC_STATUSES]
    superseded = {k for c in selected for k in c["supersedes"]}
    return [c for c in selected if c["claim_id"] not in superseded]


def validate_registry(registry):
    schema_check("registry", registry)
    entities = unique_index(registry["entities"], "entity_key")
    mapping = {}
    for entity in entities.values():
        for legacy in entity["legacy_refs"]:
            scoped = legacy["collection"] + ":" + legacy["id"]
            require(scoped not in mapping, "legacy reference belongs to two entities: " + scoped)
            mapping[scoped] = entity["entity_key"]
        if entity["merged_into"]:
            require(entity["merged_into"] in entities and entity["merged_into"] != entity["entity_key"], "bad redirect")
        seen = {entity["entity_key"]}
        current = entity
        while current["merged_into"]:
            target = current["merged_into"]
            require(target not in seen, "redirect cycle")
            seen.add(target)
            current = entities[target]
        for relation in entity["relations"]:
            require(relation["entity_key"] in entities, "unknown related entity")
            require(relation["entity_key"] != entity["entity_key"], "identity relation self-reference")
    # Equivalence can be reciprocal; directed containment/temporal/split edges cannot cycle.
    def visit(key, chain, done):
        require(key not in chain, "directed identity relation cycle")
        if key in done:
            return
        for relation in entities[key]["relations"]:
            if relation["kind"] != "same_entity":
                visit(relation["entity_key"], chain | {key}, done)
        done.add(key)
    done = set()
    for key in entities:
        visit(key, set(), done)
    require(mapping == registry["legacy_map"], "legacy_map is not exact")
    require(registry["next_key"] > max([int(k.split(":")[1]) for k in entities] or [0]), "next_key could reuse identity")
    for target in registry["additional_map"].values():
        require(target in entities, "unknown additional entity")
    for link in registry["legacy_links"].values():
        require(link["preferred"] in link["choices"] and all(k in entities for k in link["choices"]), "invalid old link")
    expected_links = {}
    for scoped, key in mapping.items():
        legacy_id = scoped.split(":", 1)[1]
        expected_links.setdefault(legacy_id, set()).add(key)
    require(set(registry["legacy_links"]) == set(expected_links), "old links lost")
    for legacy_id, choices in expected_links.items():
        require(set(registry["legacy_links"][legacy_id]["choices"]) == choices, "old link choices lost")
        # Preferred is historical. Retention compares it against the previous registry;
        # newly introduced streets must not change the preference of an old park link.
        if len(choices) > 1:
            require(any(c["legacy_id"] == legacy_id and set(c["entity_keys"]) == choices for c in registry["cases"]), "collision without explicit case")
    return entities


def validate_bundle(bundle):
    schema_check("bundle", bundle)
    entities = validate_registry(bundle["registry"])
    sources = unique_index(bundle["sources"], "source_id")
    claims = unique_index(bundle["claims"], "claim_id")
    records = unique_index(bundle["records"], "record_ref")
    additional = unique_index(bundle["additional"], "input_ref")
    require(bundle["baseline_hashes"] == bundle["registry"]["baseline_hashes"], "registry/bundle baseline differs")
    for source in sources.values():
        review_check(source["review"])
        validate_date(source["publication_date"])
        for date in source["dates"].values():
            validate_date(date)
        for url in [source["document_url"], source["pdf_url"], source["rights"]["license_url"]]:
            if url:
                parsed = urlsplit(url)
                require(parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password, "unsafe source URL")
        if source["status"] in ("verified", "uncertain", "disputed"):
            review_check(source["review"], True)
            require(source["access_status"] == "available", "reviewed source unavailable")
        require(all(k in entities for k in source["entity_keys"]), "source refers to unknown entity")
        for rel in source["relations"]:
            require(rel["source_id"] in sources and rel["claim_id"] in claims, "bad document relation")
    for claim in claims.values():
        require((claim["entity_key"] is None) != (claim["source_id"] is None), "claim needs exactly one subject")
        require(claim["entity_key"] in entities if claim["entity_key"] else claim["source_id"] in sources, "unknown claim subject")
        review_check(claim["review"])
        require(all(c in claims and c != claim["claim_id"] for c in claim["supersedes"]), "bad supersedes")
        for old_id in claim["supersedes"]:
            old = claims[old_id]
            require(old["entity_key"] == claim["entity_key"] and old["source_id"] == claim["source_id"] and
                    old["claim_type"] == claim["claim_type"], "supersedes changes subject/role")
        for evidence in claim["evidence"]:
            require(evidence["source_id"] in sources, "unknown evidence source")
            loc = evidence["locator"]
            require(any(loc[x] is not None for x in ("section", "page_printed", "page_file")) or evidence["search_scope"], "evidence needs locator or search scope")
            require(evidence["excerpt"] or evidence["representation"] == "negative_search", "missing excerpt/paraphrase")
            if evidence["representation"] == "negative_search":
                require(bool(evidence["search_scope"]), "negative evidence needs search scope")
        if claim["status"] in ("verified", "uncertain", "disputed"):
            review_check(claim["review"], True)
            require(bool(claim["evidence"]), "public claim without evidence")
            require(all(e["method"] != "ocr_candidate" and sources[e["source_id"]]["status"] == "verified" for e in claim["evidence"]), "candidate source/OCR cannot establish claim")
        if claim["status"] == "unresolved":
            require(bool(claim["evidence"]), "unresolved requires recorded attempt")
        if claim["claim_type"] == "chronology_event":
            schema_check("event", claim["value"])
            require(claim["value"]["claim_id"] == claim["claim_id"], "event claim mismatch")
            validate_date(claim["value"]["date"])
        if claim["claim_type"] == "patronage":
            schema_check("patronage", claim["value"])
            patron = claim["value"]
            person_ids = [p["person_id"] for p in patron["people"]]
            require(len(person_ids) == len(set(person_ids)), "patron people contain duplicate person_id")
            require(all(k in claims for k in patron["identity_claim_ids"]), "unknown patron identity claim")
            if patron["kind"] in ("person", "multiple_people"):
                require(bool(patron["identity_claim_ids"]) and bool(patron["people"]), "patron needs dedication evidence")
                require(len(set(person_ids)) == 1 if patron["kind"] == "person" else len(set(person_ids)) >= 2, "patron people cardinality mismatch")
            if patron["kind"] == "fictional" and claim["status"] in ("verified", "uncertain", "disputed"):
                require(bool(patron["identity_claim_ids"]), "fictional patron needs dedication evidence")
            if patron["kind"] in ("none", "unknown", "family", "collective"):
                require(not patron["people"], "family/collective cannot borrow one person's lifespan")
            for person in patron["people"]:
                validate_date(person["birth"])
                validate_date(person["death"])
                require(all(k in claims for k in person["claim_ids"]), "unknown person claim")
            if claim["status"] in PUBLIC_STATUSES:
                if patron["kind"] in ("person", "multiple_people", "fictional"):
                    require(bool(patron["identity_claim_ids"]), "patron needs dedication evidence")
                for dep_id in patron["identity_claim_ids"]:
                    dedication = verified_dependency(claims, dep_id, claim["entity_key"], "patronage_dedication")
                    require(dedication["kind"] == patron["kind"] and
                            set(dedication["person_ids"]) == set(person_ids) and
                            dedication["label"] == patron["label"], "patron dedication identifies different people/kind/label")
                for person in patron["people"]:
                    identities, biographies = [], []
                    for dep_id in person["claim_ids"]:
                        dep = claims[dep_id]
                        require(dep["claim_type"] in ("person_identity", "person_biography"), "person dependency has wrong role")
                        value = verified_dependency(claims, dep_id, claim["entity_key"], dep["claim_type"])
                        require(value["person_id"] == person["person_id"], "person dependency identifies a different person")
                        (identities if dep["claim_type"] == "person_identity" else biographies).append(value)
                    require(identities and all(v["name"] == person["name"] for v in identities), "person identity/name unresolved")
                    for field in ("birth", "death"):
                        if person[field]["precision"] != "unknown":
                            require(biographies and all(v[field] == person[field] for v in biographies), "person date lacks matching verified biography")
        if claim["claim_type"] == "person_biography":
            for field in ("birth", "death"):
                validate_date(claim["value"][field])
        if claim["claim_type"] == "historical_district":
            validate_date(claim["value"]["period"])
        if claim["claim_type"] == "illustration":
            schema_check("illustration", claim["value"])
            value = claim["value"]
            require(all(value[k] in claims for k in ("identity_claim_id", "rights_claim_id")), "unknown illustration claims")
            if claim["status"] in PUBLIC_STATUSES:
                illustration_check(claim, claims)
        if claim["claim_type"] == "document_link":
            value = claim["value"]
            require(value["source_id"] in sources, "unknown linked document")
            if claim["status"] in ("verified", "uncertain", "disputed"):
                require(sources[value["source_id"]]["status"] == "verified" and claim["entity_key"] in sources[value["source_id"]]["entity_keys"] and
                        any(e["source_id"] == value["source_id"] for e in claim["evidence"]), "document link lacks evidence for correct entity/document")
    for entity in entities.values():
        for relation in entity["relations"]:
            value = verified_dependency(claims, relation["claim_id"], entity["entity_key"], "identity_relation")
            require(value == {k: relation[k] for k in ("kind", "entity_key")}, "identity relation evidence does not match edge")
        if entity["merged_into"]:
            require(any(d["kind"] == "merge" and entity["entity_key"] in d["entity_keys"] and entity["merged_into"] in d["entity_keys"]
                        for d in bundle["identity_decisions"]), "redirect requires accepted merge decision")
    for record in records.values():
        key, scoped = record["entity_key"], record["collection"] + ":" + record["legacy_id"]
        require(key in entities and bundle["registry"]["legacy_map"].get(scoped) == key, "unknown/mismatched record entity")
        require(record["record_ref"] == scoped, "record_ref must be scoped legacy ID")
        require(record["is_landmark"] == (record["collection"] == "landmarks"), "wrong landmark flag")
        require(bool(record["landmark_group"]) if record["is_landmark"] else record["landmark_group"] is None, "wrong landmark group")
        geometry_check(record["geometry"])
        require(bool(record["structural"]["name"]["pl"]), "missing structural name")
        structural = record["structural"]
        shape = record["geometry"]["type"]
        lines, areas = {"LineString", "MultiLineString"}, {"Polygon", "MultiPolygon"}
        def measurement(dep_id, kind, basis):
            value = verified_dependency(claims, dep_id, key, kind)
            geometry_check(value["geometry"])
            require(value["geometry"]["type"] in (lines if basis == "length" else areas), "measurement geometry incompatible with basis")
            require(value["metric_crs"] == structural["metric_crs"] and value["metric_crs"] in
                    {"EPSG:2180", "EPSG:2178", "geodesic:WGS84"}, "measurement CRS missing/invalid")
            return value
        if structural["length_meters"] is not None:
            value = measurement(structural.get("length_measurement_claim_id"), "metric_measurement", "length")
            require(value["value"] == structural["length_meters"], "length differs from verified measurement")
        for district in structural["districts"]:
            if district["basis"] in ("point", "unknown"):
                require(district["share"] is None, "point/unknown district cannot publish area/length share")
                require(district["basis"] != "point" or shape in ("Point", "MultiPoint"), "point membership requires point geometry")
            else:
                value = measurement(district.get("measurement_claim_id"), "district_measurement", district["basis"])
                require(all(value[k] == district[k] for k in ("district_id", "boundary_layer", "basis", "share")), "district share differs from verified measurement")
        for dep_id in structural["historical_district_claim_ids"]:
            verified_dependency(claims, dep_id, key, "historical_district")
        for claim_id in record["claim_ids"]:
            require(claim_id in claims and claims[claim_id]["entity_key"] == key, "record claim belongs to different entity")
        current = current_public_claims(claims, record["claim_ids"])
        require(sum(c["claim_type"] == "patronage" for c in current) <= 1, "conflicting current patronage claims")
    # Supersession is directed and must terminate (also for unlinked claims).
    def claim_visit(claim_id, chain, done):
        require(claim_id not in chain, "claim supersedes cycle")
        if claim_id in done:
            return
        for old_id in claims[claim_id]["supersedes"]:
            claim_visit(old_id, chain | {claim_id}, done)
        done.add(claim_id)
    done = set()
    for claim_id in claims:
        claim_visit(claim_id, set(), done)
    for item in additional.values():
        require(item["record_ref"] in records, "additional input missing representation")
        record = records[item["record_ref"]]
        require(record["collection"] == "landmarks" and record["entity_key"] == item["entity_key"] and
                record["landmark_group"] == item["group"] and record["legacy_id"] == item["legacy_id"] and
                bundle["registry"]["additional_map"].get(item["input_ref"]) == item["entity_key"], "additional input mapping mismatch")
    require(set(bundle["registry"]["additional_map"]) == set(additional), "unrepresented additional input")
    for decision in bundle["identity_decisions"]:
        review_check(decision["review"], True)
        require(all(c in claims and claims[c]["status"] == "verified" for c in decision["claim_ids"]), "identity decision without verified evidence")
    unique_index(bundle["identity_decisions"], "decision_id")
    require(set(bundle["applied_packages"]) == {p["package_id"] for p in bundle["provenance"]}, "applied ledger/provenance differs")
    require(len(bundle["provenance"]) == len(bundle["applied_packages"]), "duplicate application provenance")
    for p in bundle["provenance"]:
        require(bundle["applied_packages"][p["package_id"]] == p["package_sha256"], "applied hash differs")
    return bundle


def retention(before, after):
    """Account for each named representation and additional position, including substitutions."""
    decisions = after["identity_decisions"]
    rows = []
    old_registry, new_registry = before["registry"], after["registry"]
    old_entities, new_entities = [unique_index(r["entities"], "entity_key") for r in (old_registry, new_registry)]
    for key, entity in old_entities.items():
        require(key in new_entities, "G-RETENTION historical entity removed: " + key)
        require(all(ref in new_entities[key]["legacy_refs"] for ref in entity["legacy_refs"]), "G-RETENTION historical legacy reference removed: " + key)
    for scoped, key in old_registry["legacy_map"].items():
        require(new_registry["legacy_map"].get(scoped) == key, "G-RETENTION historical scoped mapping changed: " + scoped)
        rows.append({"ref": scoped, "kind": "legacy_map", "status": "retained", "entity_key": key})
    for legacy, link in old_registry["legacy_links"].items():
        next_link = new_registry["legacy_links"].get(legacy)
        require(next_link and next_link["preferred"] == link["preferred"] and
                set(link["choices"]).issubset(next_link["choices"]), "G-RETENTION historical link preference/choices changed: " + legacy)
        rows.append({"ref": legacy, "kind": "legacy_link", "status": "retained", "preferred": link["preferred"], "choices": link["choices"]})
    for category, key in (("records", "record_ref"), ("additional", "input_ref")):
        old, new = unique_index(before[category], key), unique_index(after[category], key)
        for scoped in sorted(set(old) | set(new)):
            a, b = old.get(scoped), new.get(scoped)
            ah, bh = digest(a) if a else None, digest(b) if b else None
            if ah == bh:
                rows.append({"ref": scoped, "kind": category, "status": "retained", "before": ah, "after": bh, "decision_id": None})
                continue
            matches = [d for d in decisions if d["before_hashes"].get(scoped) == ah and d["after_hashes"].get(scoped) == bh and
                       (scoped in d["before_hashes"] or scoped in d["after_hashes"])]
            require(len(matches) == 1, "G-RETENTION unaccounted change/substitution: " + scoped)
            d = matches[0]
            review_check(d["review"], True)
            required_kind = "add" if a is None else "delete" if b is None else None
            require(required_kind is None or d["kind"] == required_kind or d["kind"] in ("merge", "split", "move"), "wrong disposition kind")
            require(all(x["entity_key"] in d["entity_keys"] for x in (a, b) if x), "identity disposition wrong entity")
            rows.append({"ref": scoped, "kind": category, "status": d["kind"], "before": ah, "after": bh, "decision_id": d["decision_id"]})
    require(before["additional_metadata"] == after["additional_metadata"], "additional top-level metadata changed without supported disposition")
    return {"gate": "G-RETENTION", "passed": True, "rows": rows}
