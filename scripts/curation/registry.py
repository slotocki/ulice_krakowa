"""Allocate opaque keys once, preserving an existing mapping on every subsequent run."""
import argparse
import copy
from pathlib import Path

from .core import read, write, file_hash, digest, require, validate_registry
from .schema_definitions import VERSION

FILES = {"streets": "data/krakow_streets.geojson", "landmarks": "data/krakow_landmarks.geojson",
         "additional": "data/krakow_additional_landmarks.json"}
GROUPS = {"bridges_footbridges": "bridges", "housing_estates": "estates", "boulevards_parks_greenery": "parks"}


def allocate(streets, landmarks, additional, hashes, existing=None):
    if existing:
        validate_registry(existing)
    registry = copy.deepcopy(existing) if existing else {"schema_version": VERSION, "baseline_hashes": hashes,
        "next_key": 1, "entities": [], "legacy_map": {}, "additional_map": {}, "legacy_links": {}, "cases": []}
    entities = {e["entity_key"]: e for e in registry["entities"]}
    seen = set()
    by_id = {}
    for collection, data in (("streets", streets), ("landmarks", landmarks)):
        for feature in sorted(data["features"], key=lambda f: f["properties"]["id"]):
            legacy_id = feature["properties"]["id"]
            scoped = collection + ":" + legacy_id
            require(scoped not in seen, "duplicate input scoped ID " + scoped)
            seen.add(scoped)
            if scoped not in registry["legacy_map"]:
                key = f"krk:{registry['next_key']:06d}"
                registry["next_key"] += 1
                require(key not in entities, "identity allocator reuse")
                entity = {"entity_key": key, "legacy_refs": [{"collection": collection, "id": legacy_id}],
                          "aliases": [], "object_type": None, "status": "unreviewed", "merged_into": None,
                          "relations": [], "initial_record_hashes": {scoped: digest(feature)}}
                registry["entities"].append(entity)
                registry["legacy_map"][scoped] = key
                entities[key] = entity
            key = registry["legacy_map"][scoped]
            by_id.setdefault(legacy_id, []).append(key)
    # Removing or renaming a legacy ID requires a separately reviewed identity package.
    require(set(registry["legacy_map"]) == seen, "registry input lost a representation; identity decision required")
    expected_additional = set()
    for section, group in GROUPS.items():
        require(section in additional, "missing additional section " + section)
        for item in additional[section]:
            scoped = "landmarks:" + item["id"]
            require(scoped in registry["legacy_map"], "additional input without landmark " + scoped)
            feature = next(f for f in landmarks["features"] if f["properties"]["id"] == item["id"])
            require(feature["properties"]["landmark_group"] == group, "additional/landmark group mismatch")
            input_ref = "additional:" + section + ":" + item["id"]
            require(input_ref not in expected_additional, "duplicate additional input")
            expected_additional.add(input_ref)
            key = registry["legacy_map"][scoped]
            require(registry["additional_map"].get(input_ref, key) == key, "additional identity changed")
            registry["additional_map"][input_ref] = key
    require(set(registry["additional_map"]) == expected_additional, "additional position disappeared")
    require({f['properties']['id'] for f in landmarks['features']} ==
            {item['id'] for section in GROUPS for item in additional[section]}, "landmark without additional mapping")
    for legacy_id, choices in by_id.items():
        previous = registry["legacy_links"].get(legacy_id)
        registry["legacy_links"][legacy_id] = {"preferred": previous["preferred"] if previous else choices[0],
                                                "choices": list(dict.fromkeys((previous["choices"] if previous else []) + choices))}
        if len(choices) > 1 and not any(c["legacy_id"] == legacy_id and set(c["entity_keys"]) == set(choices) for c in registry["cases"]):
            registry["cases"].append({"case_id": "legacy-collision:" + legacy_id, "legacy_id": legacy_id,
                                      "entity_keys": choices, "status": "unresolved",
                                      "reason": "Shared ID across collections; no evidence of common identity. Preserve streets-first old link."})
    validate_registry(registry)
    return registry


def from_snapshot(snapshot, manifest, existing=None):
    snapshot = Path(snapshot).absolute().resolve()
    m = read(manifest)
    entries = {f["path"]: f for f in m["files"]}
    hashes = {}
    data = {}
    for scope, path in FILES.items():
        require(path in entries, "snapshot manifest missing " + path)
        actual = file_hash(snapshot / path)
        require(actual == entries[path]["sha256"], "snapshot hash mismatch " + path)
        hashes[path] = actual
        data[scope] = read(snapshot / path)
    return allocate(data["streets"], data["landmarks"], data["additional"], hashes, existing)


def main():
    parser = argparse.ArgumentParser(description="Allocate identities only; does not migrate historical facts")
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    out = Path(args.output)
    existing = read(out) if out.exists() else None
    registry = from_snapshot(args.snapshot, args.manifest, existing)
    if not existing or existing != registry:
        write(out, registry)
    print(f"G-SCHEMA: {len(registry['entities'])} identities, {len(registry['cases'])} unresolved collisions")


if __name__ == "__main__":
    main()
