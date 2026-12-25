"""Validate complete proposal directories and apply independently accepted operations."""
import copy
import os
import shutil
import tempfile
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

from .core import (require, read, digest, file_hash, schema_check, validate_bundle,
                   unique_index, review_check, retention)
from .schema_definitions import runtime_schema

TABLES = {"entity": ("registry", "entities", "entity_key"), "source": (None, "sources", "source_id"),
          "claim": (None, "claims", "claim_id"), "record": (None, "records", "record_ref"),
          "additional": (None, "additional", "input_ref")}
SCHEMA_NAMES = {"entity": "entity", "source": "source", "claim": "claim", "record": "record", "additional": "additional"}


def within(root, path):
    root = Path(root).absolute().resolve()
    target = (root / path).resolve()
    require(target.is_relative_to(root), "path escapes workspace")
    return target


def validate_tasks(registry):
    schema_check("task_registry", registry)
    tasks = unique_index(registry["tasks"], "task_id")
    require(registry["total_tasks"] == len(tasks), "task counter mismatch")
    def visit(key, chain):
        require(key in tasks, "unknown task dependency " + key)
        require(key not in chain, "task dependency cycle")
        for dep in tasks[key]["depends_on"]:
            visit(dep, chain | {key})
    for key in tasks:
        visit(key, set())
    return tasks


def dependency_check(spec, tasks, root):
    require(spec["task_id"] in tasks, "missing dependency " + spec["task_id"])
    task = tasks[spec["task_id"]]
    require(task["status"] in ("accepted", "integrated"), "dependency has no acceptance: " + spec["task_id"])
    require(task.get("review_artifact") == spec["review_path"] and
            task.get("review_artifact_sha256") == spec["review_sha256"], "dependency receipt differs from task")
    path = within(root, spec["review_path"])
    require(path.is_file() and file_hash(path) == spec["review_sha256"], "stale dependency receipt")
    review = read(path)
    if "bundle_sha256" in review:
        return base_dependency_check(review, task, spec["task_id"], tasks, root)
    stage_dependency_check(review, task, spec["task_id"], root, tasks)


def stage_dependency_check(receipt, task, task_id, root, tasks):
    """Validate historical pins on exact receipt-pinned bytes after live edits.

    A replacement is admissible only if this same immutable receipt explicitly
    pins the existing copy under the identical SHA256. No unpinned preimage or
    rewritten manifest/receipt is accepted.
    """
    schema_check("stage_receipt", receipt)
    pins = receipt["artifact_hashes"]
    sources = {}
    missing = []
    for relative, expected in pins.items():
        path = within(root, relative)
        if path.is_file() and file_hash(path) == expected:
            sources[relative] = path
        else:
            missing.append(relative)
    if not missing:
        return stage_receipt_check(receipt, task, task_id, root, tasks)
    for relative in missing:
        candidates = [sources[p] for p, expected in pins.items()
                      if expected == pins[relative] and p in sources]
        if not candidates:
            # Preserve the standard validator's original refusal and diagnostics.
            return stage_receipt_check(receipt, task, task_id, root, tasks)
        sources[relative] = candidates[0]
    # Replay the unchanged stage validator with its original workspace layout.
    temporary = tempfile.TemporaryDirectory(prefix="curation_dependency_")
    if os.name == "nt":
        temporary.name = "\\\\?\\" + temporary.name
    with temporary as temp:
        snapshot = Path(temp)
        for relative, source in sources.items():
            target = within(snapshot, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for owner in (task, tasks.get(receipt["task_id"], {})):
            require(bool(owner.get("review_artifact")), "stage dependency receipt path missing")
            source = within(root, owner["review_artifact"])
            require(source.is_file() and file_hash(source) == owner.get("review_artifact_sha256") and
                    read(source) == receipt, "stage dependency receipt stale")
            target = within(snapshot, owner["review_artifact"])
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        stage_receipt_check(receipt, task, task_id, snapshot, tasks)


def base_dependency_check(receipt, task, task_id, tasks, root):
    """Replay the custom adapter contract; stage receipts retain their validator."""
    adapter = tasks.get(receipt.get("task_id"))
    require(adapter is not None, "base receipt adapter task missing")
    require(task_id in (adapter["task_id"], adapter.get("review_task_id")),
            "base receipt belongs to other task")
    review_task = tasks.get(adapter.get("review_task_id"))
    require(review_task is not None and review_task["task_id"] != adapter["task_id"] and
            review_task["status"] in ("accepted", "integrated"), "base review task not accepted")
    require(adapter["task_id"] in review_task["depends_on"], "base review dependency mismatch")
    require(review_task.get("current_revision") == adapter.get("current_revision") and
            bool(adapter.get("current_revision")), "base review revision stale")
    require(receipt.get("revision") == adapter["current_revision"], "base receipt revision stale")
    require(receipt.get("review_task_id") == review_task["task_id"],
            "base receipt belongs to other review task")
    required_gates = {"G-BASE"} | {gate.strip() for owner in (adapter, task, review_task)
                                  for gate in owner.get("acceptance_gate", "").split(",") if gate.strip()}
    require(isinstance(receipt.get("gates"), dict) and
            all(receipt["gates"].get(gate) == "accepted" for gate in required_gates),
            "base receipt required gate not accepted")
    require(all(t.get("review_artifact") == adapter.get("review_artifact") and
                t.get("review_artifact_sha256") == adapter.get("review_artifact_sha256")
                for t in (task, review_task)), "base review task receipt differs from adapter")
    require(review_task.get("review_agent_id", review_task.get("reviewer_id")) == receipt.get("reviewer_id"),
            "base review task reviewer differs from assignment")
    require(receipt.get("author_id") == adapter.get("author_agent_id") and bool(receipt.get("author_id")),
            "base receipt author differs from adapter")
    review_check({k: receipt.get(k) for k in
                  ("decision", "author_id", "reviewer_id", "reviewed_at", "reason", "evidence_read")}, True)
    require(receipt.get("baseline_hashes") == adapter["input_hashes"], "base receipt baseline differs from adapter")
    require(bool(adapter.get("base_bundle_path")) and bool(adapter.get("input_root")),
            "base adapter bundle/input root assignment missing")
    bundle = read(within(root, adapter["base_bundle_path"]))
    # Import lazily: build imports this module for package loading/application.
    from .build import accepted_base
    registry = {"version": "1.0.0", "run_id": "package-base-dependency-replay",
                "updated_at": "runtime", "total_tasks": len(tasks), "tasks": list(tasks.values())}
    accepted_base(bundle, receipt, registry, root, within(root, adapter["input_root"]))
    return {"task_id": adapter["task_id"], "baseline_hashes": bundle["baseline_hashes"]}


def manifest_check(value):
    """Use current DEFS explicitly; core.schema_check keeps pinned S02 schemas."""
    validator = Draft202012Validator(runtime_schema("manifest"), format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(value), key=lambda e: str(e.json_path))
    require(not errors, "G-SCHEMA manifest: " + "; ".join(
        f"{e.json_path}: {e.message}" for e in errors[:6]))
    return value


def stage_receipt_check(receipt, task, task_id, root, tasks=None):
    schema_check("stage_receipt", receipt)
    require(receipt["decision"] == "accepted", "dependency receipt not accepted")
    require(receipt["task_id"] == task_id or receipt["review_task_id"] == task_id, "dependency receipt belongs to other task")
    require(receipt["task_id"] != receipt["review_task_id"], "stage and review task IDs must differ")
    # Both dependency spellings resolve to the same current stage revision.
    stage = task if receipt["task_id"] == task_id else (tasks or {}).get(receipt["task_id"])
    require(stage is not None and stage["task_id"] == receipt["task_id"], "stage receipt assessed task missing")
    require(stage["status"] in ("accepted", "integrated"), "stage receipt assessed task not accepted")
    require(stage.get("review_task_id") == receipt["review_task_id"], "stage receipt belongs to other review task")
    require(stage.get("current_revision") == receipt["revision"], "stage receipt revision stale")
    require(stage.get("author_agent_id") == receipt["author_id"], "stage receipt author differs from revision author")
    review_check({k: receipt[k] for k in ("decision", "author_id", "reviewer_id", "reviewed_at", "reason", "evidence_read")}, True)
    require(receipt["reviewer_id"] == stage.get("reviewer_id") and
            receipt["reviewer_id"] != stage["author_agent_id"], "stage receipt reviewer differs from independent assignment")
    require(receipt["input_hashes"] == stage["input_hashes"], "stage receipt input hashes stale")
    require(stage.get("review_artifact") and file_hash(within(root, stage["review_artifact"])) == stage.get("review_artifact_sha256") and
            read(within(root, stage["review_artifact"])) == receipt, "stage receipt differs from current stage card")
    review_task = (tasks or {}).get(receipt["review_task_id"])
    if tasks is not None:
        require(review_task is not None and review_task["status"] in ("accepted", "integrated"), "stage receipt review task not accepted")
        require(review_task.get("review_agent_id", review_task.get("reviewer_id")) == receipt["reviewer_id"], "review task reviewer differs from assignment")
        require(review_task.get("current_revision") == receipt["revision"], "review task revision stale")
        require(review_task.get("review_artifact") == stage["review_artifact"] and
                review_task.get("review_artifact_sha256") == stage["review_artifact_sha256"], "review task receipt differs from stage card")
    manifest_path = stage.get("frozen_manifest")
    require(bool(manifest_path) and bool(stage.get("frozen_manifest_sha256")), "stage receipt frozen manifest assignment missing")
    required = {manifest_path: stage["frozen_manifest_sha256"]}
    for path_field, hash_field in (("versioned_report", "versioned_report_sha256"), ("contract_revision", "contract_sha256")):
        require(bool(stage.get(path_field)) and bool(stage.get(hash_field)), "stage receipt required artifact assignment missing: " + path_field)
        required[stage[path_field]] = stage[hash_field]
    diff_path = stage.get("repair_diff") or (Path(manifest_path).parent / "assigned_diff.patch").as_posix()
    require(bool(stage.get("repair_delta_sha256")), "stage receipt diff assignment missing")
    required[diff_path] = stage["repair_delta_sha256"]
    require(all(receipt["artifact_hashes"].get(p) == h for p, h in required.items()), "stage receipt missing or stale required frozen artifact")
    require(file_hash(within(root, manifest_path)) == required[manifest_path], "stage receipt frozen manifest stale")
    manifest = schema_check("revision_manifest", read(within(root, manifest_path)))
    require(manifest["task_id"] == stage["task_id"] and manifest["revision"] == stage["current_revision"] and
            manifest["author_id"] == stage["author_agent_id"], "stage receipt manifest revision/author mismatch")
    require(manifest["status"] == "ready_for_review", "stage receipt manifest not frozen for review")
    for artifact, spec in manifest["artifacts"].items():
        require(artifact != manifest_path, "revision manifest cannot pin itself")
        require(artifact not in required or required[artifact] == spec["sha256"], "revision manifest differs from required artifact")
        required[artifact] = spec["sha256"]
        require(receipt["artifact_hashes"].get(artifact) == spec["sha256"], "stage receipt missing or stale manifest artifact pin: " + artifact)
    require(all(p in manifest["artifacts"] for p in required if p != manifest_path), "revision manifest omits required output")
    if review_task is not None:
        require(bool(review_task["input_hashes"]) and all(required.get(p) == h for p, h in review_task["input_hashes"].items()), "review task frozen input hashes stale")
    for artifact, spec in manifest["artifacts"].items():
        path = within(root, artifact)
        require(path.is_file() and path.stat().st_size == spec["bytes"] and file_hash(path) == spec["sha256"], "revision manifest artifact stale: " + artifact)
    require(all(receipt["artifact_hashes"].get(p) == h for p, h in required.items()), "stage receipt missing or stale manifest artifact pin")
    for artifact, expected in receipt["artifact_hashes"].items():
        artifact_path = within(root, artifact)
        require(artifact_path.is_file() and file_hash(artifact_path) == expected, "stage receipt artifact stale: " + artifact)
    required_gates = [g.strip() for t in (stage, task) for g in t.get("acceptance_gate", "").split(",") if g.strip()]
    require(all(receipt["gates"].get(g) == "accepted" for g in required_gates) if required_gates else
            all(v == "accepted" for v in receipt["gates"].values()), "stage receipt required gate not accepted")


def load_package(directory, tasks_registry, root, input_root=None):
    directory = Path(directory).absolute().resolve()
    root = Path(root).absolute().resolve()
    require(directory.is_relative_to(root), "package outside task workspace")
    for name in ("manifest.json", "proposals.json", "evidence.json", "review.json", "REPORT.md"):
        require((directory / name).is_file(), "incomplete package: " + name)
    manifest = manifest_check(read(directory / "manifest.json"))
    tasks = validate_tasks(tasks_registry)
    require(manifest["task_id"] in tasks, "unknown package task")
    task = tasks[manifest["task_id"]]
    require(task["status"] in ("accepted", "integrated"), "package task not accepted")
    relative = directory.relative_to(root).as_posix() + "/"
    require(any(relative.startswith(p.rstrip("/") + "/") for p in task["allowed_paths"]), "package outside assigned paths")
    require(not any(relative.startswith(p.rstrip("/") + "/") for p in task.get("forbidden_paths", [])), "forbidden package path")
    for field in ("entity_keys", "claim_types", "source_ids", "allowed_targets"):
        require(set(manifest[field]).issubset(set(task.get(field, []))), "package exceeds task " + field)
    separate_evidence = "evidence_hashes" in manifest or "evidence_hashes" in task
    if separate_evidence:
        require("evidence_hashes" in manifest and "evidence_hashes" in task and
                manifest["evidence_hashes"] == task["evidence_hashes"], "task/package evidence hashes differ")
        for path, expected in manifest["evidence_hashes"].items():
            require(file_hash(within(input_root or root, path)) == expected, "package evidence hash stale " + path)
    else:
        require(manifest["baseline_hashes"] == task["input_hashes"], "task/package input hashes differ")
        for path, expected in manifest["baseline_hashes"].items():
            require(file_hash(within(input_root or root, path)) == expected, "package input hash stale " + path)
    require(set(manifest["files_sha256"]) == {"proposals.json", "evidence.json", "REPORT.md"}, "package must pin all payload files")
    for path, expected in manifest["files_sha256"].items():
        require(file_hash(directory / path) == expected, "package payload hash mismatch " + path)
    require({d["task_id"] for d in manifest["depends_on"]} == set(task["depends_on"]), "missing/extra package dependency")
    require(len(manifest["depends_on"]) == len(task["depends_on"]), "duplicate package dependency")
    bases = [dependency_check(spec, tasks, root) for spec in manifest["depends_on"]]
    if separate_evidence:
        bases = [base for base in bases if base is not None]
        require(bool(bases), "separate evidence requires an accepted base dependency")
        require(all(manifest["baseline_hashes"] == base["baseline_hashes"] for base in bases),
                "package/accepted base baseline mismatch")
    proposals = schema_check("proposals", read(directory / "proposals.json"))
    evidence = schema_check("package_evidence", read(directory / "evidence.json"))
    review = schema_check("package_review", read(directory / "review.json"))
    package_hash = digest(manifest)
    require(review["package_id"] == manifest["package_id"] and review["package_sha256"] == package_hash, "review not bound to package")
    require(review["decision"] == "accepted" and review["reviewer_id"] != manifest["author_id"] and
            review["reviewer_id"] == task.get("reviewer_id"), "independent assigned package reviewer required")
    review_path = (directory / "review.json").relative_to(root).as_posix()
    require(task.get("review_artifact") == review_path and task.get("review_artifact_sha256") == file_hash(directory / "review.json"), "task receipt does not pin package review")
    ops = unique_index(proposals["operations"], "op_id")
    reviews = unique_index(review["operations"], "op_id")
    require(set(ops) == set(reviews) and all(r["decision"] == "accepted" for r in reviews.values()), "not every operation accepted")
    require(len({(o["target"], o["key"]) for o in ops.values()}) == len(ops), "conflicting operations within package")
    evidence_claims = unique_index(evidence["claims"], "claim_id")
    evidence_sources = unique_index(evidence["sources"], "source_id")
    changed_claims, changed_sources = {}, {}
    for op in ops.values():
        require(op["target"] in manifest["allowed_targets"], "operation target outside task")
        require(op["before_hash"] == (digest(op["before"]) if op["before"] is not None else None), "incorrect before value/hash")
        require(op["before"] is not None or op["after"] is not None, "empty operation")
        require((op["after"] is None) == (op["action"] == "delete"), "action/value mismatch")
        require(op["target"] in ("record", "additional") or op["action"] != "delete", "archive entity/source/claim instead of deletion")
        if op["target"] == "entity" and op["before"] is not None:
            require(all(ref in op["after"]["legacy_refs"] for ref in op["before"]["legacy_refs"]), "G-RETENTION historical legacy reference removed: " + op["key"])
        for value in (op["before"], op["after"]):
            if value is None:
                continue
            schema_check(SCHEMA_NAMES[op["target"]], value)
            require(value[TABLES[op["target"]][2]] == op["key"], "operation key/value mismatch")
            if op["target"] == "source":
                require(op["key"] in manifest["source_ids"], "source outside assignment")
                require(set(value["entity_keys"]).issubset(manifest["entity_keys"]), "source entities outside assignment")
            else:
                require(value["entity_key"] in manifest["entity_keys"] or
                        (op["target"] == "claim" and value["entity_key"] is None and value["source_id"] in manifest["source_ids"]), "entity outside assignment")
            if op["target"] == "claim":
                require(value["claim_type"] in manifest["claim_types"], "claim type outside assignment")
        if op["target"] == "claim" and op["after"]:
            changed_claims[op["key"]] = op["after"]
        if op["target"] == "source" and op["after"]:
            changed_sources[op["key"]] = op["after"]
        if op["target"] in ("claim", "source") and op["after"] and op["after"]["review"]["decision"] == "accepted":
            require(op["after"]["review"]["author_id"] == manifest["author_id"] and
                    op["after"]["review"]["reviewer_id"] == review["reviewer_id"], "claim/source review not bound to assigned author/reviewer")
    require(changed_claims == evidence_claims and changed_sources == evidence_sources, "evidence payload differs from proposed claims/sources")
    for decision in proposals["identity_decisions"]:
        review_check(decision["review"], True)
        require(decision["review"]["reviewer_id"] == review["reviewer_id"] and
                decision["review"]["author_id"] == manifest["author_id"] and
                set(decision["entity_keys"]).issubset(manifest["entity_keys"]), "identity decision outside review/scope")
    return {"manifest": manifest, "proposals": proposals, "review": review,
            "sha256": package_hash, "review_sha256": file_hash(directory / "review.json")}


def apply_package(bundle, package):
    manifest = package["manifest"]
    package_id = manifest["package_id"]
    if package_id in bundle["applied_packages"]:
        require(bundle["applied_packages"][package_id] == package["sha256"], "same package ID with different bytes")
        return copy.deepcopy(bundle)
    require(manifest["baseline_hashes"] == bundle["baseline_hashes"], "package/bundle baseline mismatch")
    result = copy.deepcopy(bundle)
    for op in package["proposals"]["operations"]:
        parent, table_name, key = TABLES[op["target"]]
        owner = result[parent] if parent else result
        table = unique_index(owner[table_name], key)
        actual = table.get(op["key"])
        require(actual == op["before"] and (digest(actual) if actual is not None else None) == op["before_hash"],
                "conflict: " + op["target"] + ":" + op["key"])
        if op["after"] is None:
            table.pop(op["key"])
        else:
            table[op["key"]] = copy.deepcopy(op["after"])
        if op["target"] == "entity" and actual is not None:
            require(all(ref in op["after"]["legacy_refs"] for ref in actual["legacy_refs"]), "G-RETENTION historical legacy reference removed: " + op["key"])
        owner[table_name] = [table[k] for k in sorted(table)]
    # Maps derive only from opaque assigned keys and legacy refs, never names/types.
    result["registry"]["legacy_map"] = {r["collection"] + ":" + r["id"]: e["entity_key"]
                                         for e in result["registry"]["entities"] for r in e["legacy_refs"]}
    result["registry"]["additional_map"] = {a["input_ref"]: a["entity_key"] for a in result["additional"]}
    by_id = {}
    for scoped, entity_key in sorted(result["registry"]["legacy_map"].items(), key=lambda kv: (kv[0].split(":", 1)[1], 0 if kv[0].startswith("streets:") else 1)):
        by_id.setdefault(scoped.split(":", 1)[1], []).append(entity_key)
    previous_links = bundle["registry"]["legacy_links"]
    result["registry"]["legacy_links"] = {legacy: {"preferred": previous_links[legacy]["preferred"] if legacy in previous_links else choices[0],
        "choices": list(dict.fromkeys((previous_links[legacy]["choices"] if legacy in previous_links else []) + choices))} for legacy, choices in by_id.items()}
    for legacy, choices in by_id.items():
        if len(set(choices)) > 1 and not any(c["legacy_id"] == legacy and set(c["entity_keys"]) == set(choices) for c in result["registry"]["cases"]):
            result["registry"]["cases"].append({"case_id": "legacy-collision:" + legacy + ":" + manifest["package_id"],
                "legacy_id": legacy, "entity_keys": list(dict.fromkeys(choices)), "status": "unresolved", "reason": "Accepted addition produced a scoped legacy collision; do not merge automatically."})
    result["registry"]["next_key"] = max(result["registry"]["next_key"], max(int(e["entity_key"].split(":")[1]) for e in result["registry"]["entities"]) + 1)
    result["identity_decisions"].extend(copy.deepcopy(package["proposals"]["identity_decisions"]))
    result["applied_packages"][package_id] = package["sha256"]
    result["provenance"].append({"package_id": package_id, "package_sha256": package["sha256"], "review_sha256": package["review_sha256"]})
    validate_bundle(result)
    retention(bundle, result)
    return result
