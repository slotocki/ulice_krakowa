"""Read-only whole-scope verification, with durable evidence under the S02 package."""
import importlib.metadata
import platform
from pathlib import Path

from .core import read, write, file_hash, digest, validate_registry, require
from .packages import validate_tasks, load_package
from .registry import from_snapshot, FILES, GROUPS
from .schema_definitions import ROOT


def main():
    output = ROOT / "data/curation/patches/S02"
    entry = read(output / "entry_state.json")
    tasks = read(ROOT / "data/curation/tasks.json")
    task_index = validate_tasks(tasks)
    card = task_index["S02"]
    require(task_index["S00"]["status"] == task_index["REV-S00"]["status"] == "accepted", "S00 prerequisite not accepted")
    receipt = ROOT / task_index["REV-S00"]["review_artifact"]
    require(file_hash(receipt) == task_index["REV-S00"]["review_artifact_sha256"] and read(receipt)["decision"] == "accepted", "S00 receipt stale")
    manifest_path = ROOT / card["baseline_manifest"]
    snapshot = manifest_path.parent / "snapshot"
    snapshot_errors = []
    manifest = read(manifest_path)
    for item in manifest["files"]:
        path = snapshot / item["path"]
        if not path.is_file() or file_hash(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            snapshot_errors.append(item["path"])
    require(not snapshot_errors, "accepted snapshot changed: " + str(snapshot_errors))
    registry = read(ROOT / "data/curation/entities.json")
    validate_registry(registry)
    require(from_snapshot(snapshot, manifest_path, registry) == registry, "second registry run changes keys/content")
    count_refs = {}
    for collection in ("streets", "landmarks"):
        source = read(snapshot / FILES[collection])
        count_refs[collection] = len(source["features"])
        for f in source["features"]:
            scoped = collection + ":" + f["properties"]["id"]
            key = registry["legacy_map"][scoped]
            entity = next(e for e in registry["entities"] if e["entity_key"] == key)
            require(entity["initial_record_hashes"][scoped] == digest(f), "initial feature fingerprint differs")
    additional = read(snapshot / FILES["additional"])
    count_refs["additional"] = sum(len(additional[s]) for s in GROUPS)
    groups = {g: len(additional[s]) for s, g in GROUPS.items()}
    protected = [*FILES.values(), "data/curation/tasks.json"]
    protected_equal = {p: file_hash(ROOT / p) == entry["files_sha256"][p] for p in protected}
    require(all(protected_equal.values()), "master or coordinator registry changed during S02")
    proposal = read(output / "task_registry_proposal.json")
    require(proposal["base_tasks_sha256"] == file_hash(ROOT / "data/curation/tasks.json"), "bootstrap proposal stale")
    proposed = validate_tasks(proposal["registry"])
    require(set(proposed) == set(task_index), "bootstrap cards lost")
    require(all(proposed[k] == v for k, v in task_index.items() if k != "S02"), "unassigned bootstrap card modified")
    require(proposed["S02"]["input_hashes"] == card["input_hashes"] and proposed["S02"]["status"] == "ready_for_review", "bootstrap hashes/status altered")
    sample = output / "example_environment"
    load_package(sample / "patches/example", read(sample / "tasks.json"), sample, sample)
    equality = {p.name: file_hash(p) == file_hash(sample / "staging/build_02" / p.name) for p in (sample / "staging/build_01").iterdir()}
    require(all(equality.values()), "sample builds differ")
    changes = [p for p, h in entry["files_sha256"].items() if (ROOT / p).is_file() and file_hash(ROOT / p) != h]
    result = {"task_id": "S02", "status": "ready_for_review", "schema_version": "1.0.0", "plan_version": "2.3",
              "snapshot_files_verified": len(manifest["files"]), "counts": count_refs, "groups": groups,
              "entities": len(registry["entities"]), "collision_cases": len(registry["cases"]), "registry_repeat_identical": True,
              "protected_inputs_equal": protected_equal, "bootstrap_cards": len(proposed), "bootstrap_non_S02_cards_equal": True,
              "sample_build_files_equal": equality, "existing_files_changed_since_entry": changes,
              "python": platform.python_version(), "jsonschema": importlib.metadata.version("jsonschema"),
              "model_required": card["model"], "runtime_model_id": None, "runtime_reasoning_effort": None,
              "runtime_configuration_note": "Exact execution settings are not exposed by this session; coordinator must attach runtime evidence.",
              "independent_review": "pending", "production_build": "not_run", "publication": "not_authorized"}
    write(output / "verification.json", result)
    print("S02 technical verification PASS:", count_refs, groups, "protected inputs unchanged")


if __name__ == "__main__":
    main()
