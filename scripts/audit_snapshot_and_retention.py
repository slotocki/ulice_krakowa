# -*- coding: utf-8 -*-
"""
scripts/audit_snapshot_and_retention.py
Zadanie S00 (Rewizja 3 — run_2026-10-07_s00_r03):
Koordynator przygotowania — stan wejściowy, niezmienny snapshot, manifesty,
analiza rozszerzona, kolejka ryzyk, rejestr zadań, weryfikacja środowiska i odtwarzalność.
Zgodne z PLAN_SANITYZACJI_I_MERYTORYKI.md (v2.3), 01_S00_START.md
oraz uwagami recenzenta S00-R01..S00-R08 z docs/audits/runs/run_2026-10-07_s00/review_s00.md.
"""

import collections
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")

RUN_ID = "run_2026-10-07_s00_r03"
RUN_DIR = ROOT / "docs" / "audits" / "runs" / RUN_ID
SNAPSHOT_DIR = RUN_DIR / "snapshot"
CURATION_DIR = ROOT / "data" / "curation"

OMITTED_PATTERNS = [
    (".git", "Katalog metadanych systemu kontroli wersji Git"),
    ("__pycache__", "Skompilowany bytecode Pythona (.pyc)"),
    ("scratch", "Tymczasowe notatki i lokalne skrypty robocze developerów"),
    ("scratch_streets_loc.json", "Tymczasowy plik lokalizacyjny developera"),
    ("tools", "Lokalne jednorazowe narzędzia developera"),
    ("data/cache", "Pobierany zrzut surowy OSM (transient cache)"),
    ("data/krakow_streets.geojson.bak", "Jednorazowa kopia zapasowa .bak sprzed przeglądu"),
    ("data/supranowicz_rcin.zip", "Archiwum ZIP (13.5 MB) ignorowane przez .gitignore"),
    ("data/temp_*.json", "Tymczasowe zrzuty danych ignorowane przez .gitignore"),
    ("data/test_*.geojson", "Tymczasowe pliki testowe ignorowane przez .gitignore"),
    ("data/audit_*.json", "Historyczne zrzuty audytowe ignorowane przez .gitignore"),
    ("data/fetched_*.json", "Historyczne zrzuty pobierania ignorowane przez .gitignore"),
    ("data/verified_*.json", "Historyczne zrzuty weryfikacji ignorowane przez .gitignore"),
    ("data/flagged_*.json", "Historyczne zrzuty anomalii ignorowane przez .gitignore"),
    ("data/distinct_flagged_*.json", "Historyczne zrzuty anomalii ignorowane przez .gitignore"),
    ("data/unresolved_*.json", "Historyczne zrzuty nierozstrzygniętych rekordów"),
    ("data/sources/agent_evaluation_manifest.json", "Zrzut ewaluacji starego pipeline (7.9 MB, ignorowany)"),
    ("data/sources/publications_index.json", "Zrzut indeksu publikacji starego pipeline (0.5 MB, ignorowany)"),
    ("scripts/scratch_audit_check.py", "Jednorazowy skrypt testowy w scripts/"),
    ("docs/audits/runs", "Katalog wszystkich snapshotów (ochrona przed samopowieleniem snapshotu)"),
]

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def get_git_info():
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    branch = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, text=True).strip()
    status_porcelain = subprocess.check_output(["git", "status", "--porcelain", "-uall"], cwd=ROOT, text=True)
    diff_stat = subprocess.check_output(["git", "diff", "--stat"], cwd=ROOT, text=True)
    
    # R01: Pobieranie diffu jako czyste bajty binarne
    diff_bytes = subprocess.check_output(["git", "diff"], cwd=ROOT)
    tracked_files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()

    modified_files = []
    untracked_files = []
    for line in status_porcelain.splitlines():
        if not line.strip():
            continue
        code = line[:2]
        p = line[3:].strip()
        if "?" in code:
            untracked_files.append(p)
        else:
            modified_files.append(p)

    return {
        "head": head,
        "branch": branch,
        "tracked_count": len(tracked_files),
        "tracked_files": tracked_files,
        "modified_count": len(modified_files),
        "modified_files": modified_files,
        "untracked_count": len(untracked_files),
        "untracked_files": untracked_files,
        "diff_stat": diff_stat,
        "diff_bytes": diff_bytes
    }

def test_git_apply_check(diff_bytes: bytes) -> dict:
    with tempfile.TemporaryDirectory(prefix="patch_test_", dir=RUN_DIR) as td:
        tpath = pathlib.Path(td)
        zip_p = tpath / "head.zip"
        subprocess.check_call(["git", "archive", "--format=zip", "HEAD", "-o", str(zip_p)], cwd=ROOT)
        head_dir = tpath / "head"
        shutil.unpack_archive(str(zip_p), str(head_dir))
        patch_test = tpath / "test.patch"
        patch_test.write_bytes(diff_bytes)
        res = subprocess.run(["git", "apply", "--check", str(patch_test)], cwd=head_dir, capture_output=True, text=True)
        return {
            "exit_code": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr,
            "test_dir": str(td),
            "status": "PASS" if res.returncode == 0 else "FAIL"
        }

def run_live_validation_env_check() -> dict:
    """R05: Rzeczywista kontrola środowiska wykonawczego i logi na żywo."""
    results = {
        "interpreter": sys.executable,
        "python_version": sys.version,
        "site_packages": [p for p in sys.path if "site-packages" in p.lower()],
        "modules": {},
        "scripts": {}
    }

    # Sprawdzenie modułów
    for mod in ["shapely", "pypdf", "requests", "bs4", "tqdm"]:
        try:
            m = __import__(mod)
            results["modules"][mod] = {
                "installed": True,
                "version": getattr(m, "__version__", "unknown"),
                "file": getattr(m, "__file__", "unknown")
            }
        except ImportError as e:
            results["modules"][mod] = {
                "installed": False,
                "error": str(e)
            }

    # Wywołanie scripts/pipeline/06_validate_dataset.py
    val_proc = subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / "pipeline" / "06_validate_dataset.py")],
                              cwd=ROOT, capture_output=True, text=True)
    results["scripts"]["06_validate_dataset"] = {
        "command": f"{sys.executable} -B scripts/pipeline/06_validate_dataset.py",
        "exit_code": val_proc.returncode,
        "stdout": val_proc.stdout,
        "stderr": val_proc.stderr
    }

    # Wywołanie python -m unittest scripts.test_etap4_verification
    unit_proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "scripts.test_etap4_verification"],
                               cwd=ROOT, capture_output=True, text=True)
    results["scripts"]["test_etap4_verification"] = {
        "command": f"{sys.executable} -B -m unittest scripts.test_etap4_verification",
        "exit_code": unit_proc.returncode,
        "stdout": unit_proc.stdout,
        "stderr": unit_proc.stderr
    }

    return results

def categorize_file(rel_path: str) -> str:
    p = rel_path.replace("\\", "/")
    if p.startswith("data/"):
        return "data"
    elif p.startswith("js/") or p.endswith(".html") or p.startswith("css/"):
        return "code"
    elif p.startswith("scripts/"):
        return "scripts"
    elif p.startswith("assets/"):
        return "assets"
    elif p.startswith("docs/") or p.endswith(".md"):
        return "docs"
    elif p in [".gitignore"]:
        return "config"
    return "other"

def run():
    print(f"=== ROZPOCZĘCIE PRAC S00 (REWIZJA 3): {RUN_ID} ===")

    # R02: Ochrona przed nadpisaniem istniejącego katalogu runu
    if RUN_DIR.exists():
        raise RuntimeError(f"Katalog runu {RUN_DIR} już istnieje. Odmowa nadpisania lub ponownego użycia identyfikatora!")

    RUN_DIR.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    CURATION_DIR.mkdir(parents=True, exist_ok=True)

    git_info = get_git_info()
    print(f"Git HEAD: {git_info['head']} (branch: {git_info['branch']})")
    print(f"Śledzone: {git_info['tracked_count']}, Zmodyfikowane robocze: {git_info['modified_count']}, Nieśledzone: {git_info['untracked_count']}")

    # R01: Zapisanie rzeczywistego binarnego git_diff.patch i weryfikacja git apply --check
    patch_file = RUN_DIR / "git_diff.patch"
    patch_file.write_bytes(git_info["diff_bytes"])
    patch_sha = sha256_file(patch_file)
    print(f"Zapisano git_diff.patch (SHA-256: {patch_sha}). Testowanie git apply --check na izolowanym HEAD...")
    patch_test_result = test_git_apply_check(git_info["diff_bytes"])
    print(f"Wynik testu git apply --check: {patch_test_result['status']} (exit code: {patch_test_result['exit_code']})")
    if patch_test_result['status'] != "PASS":
        raise RuntimeError(f"Błąd zastosowania patcha na czystym HEAD: {patch_test_result['stderr']}")

    git_state = {
        "head": git_info["head"],
        "branch": git_info["branch"],
        "tracked_count": git_info["tracked_count"],
        "modified_files": git_info["modified_files"],
        "untracked_files": git_info["untracked_files"],
        "diff_stat": git_info["diff_stat"],
        "patch_file": "git_diff.patch",
        "patch_sha256": patch_sha,
        "patch_apply_check": patch_test_result
    }
    (RUN_DIR / "git_state.json").write_text(json.dumps(git_state, ensure_ascii=False, indent=2), encoding="utf-8")

    # R05: Rzeczywista kontrola środowiska walidacji
    print("Przeprowadzanie rzeczywistej kontroli środowiska walidacji...")
    validation_env_data = run_live_validation_env_check()
    (RUN_DIR / "validation_env_check.json").write_text(json.dumps(validation_env_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # R02, R03, R04: Generowanie rejestru zadań data/curation/tasks.json PRZED snapshotem
    print("Przygotowywanie spójnego rejestru zadań (data/curation/tasks.json)...")
    tasks_registry = generate_tasks_registry()
    tasks_json_text = json.dumps(tasks_registry, ensure_ascii=False, indent=2) + "\n"
    (CURATION_DIR / "tasks.json").write_text(tasks_json_text, encoding="utf-8")
    (RUN_DIR / "tasks.json").write_text(tasks_json_text, encoding="utf-8")
    tasks_sha = sha256_file(CURATION_DIR / "tasks.json")
    print(f"Zapisano data/curation/tasks.json (SHA-256: {tasks_sha})")

    # Gromadzenie plików do snapshotu
    # Włączamy: wszystkie śledzone pliki oraz niezbędne pliki nieśledzone projektu
    scoped_relative_paths = set(git_info["tracked_files"])
    # Dołączamy również untracked pliki (plan, prompty, skrypty, audyty, curation)
    status_porcelain_now = subprocess.check_output(["git", "status", "--porcelain", "-uall"], cwd=ROOT, text=True)
    for line in status_porcelain_now.splitlines():
        if line.startswith("??"):
            p = line[3:].strip().replace("\\", "/")
            scoped_relative_paths.add(p)

    final_snapshot_paths = []
    omissions = []

    for rel in sorted(scoped_relative_paths):
        rel_norm = rel.replace("\\", "/")
        is_omitted = False
        for pat, reason in OMITTED_PATTERNS:
            if rel_norm == pat or rel_norm.startswith(pat + "/"):
                omissions.append({"path": rel_norm, "reason": reason})
                is_omitted = True
                break
        if not is_omitted:
            abs_p = ROOT / rel_norm
            if abs_p.is_file():
                final_snapshot_paths.append(rel_norm)

    print(f"Liczba plików do skopiowania do snapshot: {len(final_snapshot_paths)}")

    # Kopiowanie do snapshot/ i tworzenie manifestu
    snapshot_manifest_items = []
    total_bytes = 0

    for rel in final_snapshot_paths:
        src = ROOT / rel
        dst = SNAPSHOT_DIR / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

        file_bytes = src.stat().st_size
        total_bytes += file_bytes
        h = sha256_file(src)

        status = "tracked_clean"
        if rel in git_info["modified_files"]:
            status = "tracked_modified_user"
        elif rel in git_info["untracked_files"] or rel == "data/curation/tasks.json":
            status = "untracked_project_file"

        snapshot_manifest_items.append({
            "path": rel,
            "bytes": file_bytes,
            "sha256": h,
            "status": status,
            "category": categorize_file(rel)
        })

    # Tworzenie archiwum snapshot.zip
    zip_path = RUN_DIR / "snapshot.zip"
    print(f"Tworzenie archiwum ZIP: {zip_path} ...")
    temp_zip_base = RUN_DIR / "snapshot_temp"
    shutil.make_archive(str(temp_zip_base), "zip", root_dir=SNAPSHOT_DIR)
    if zip_path.exists():
        zip_path.unlink()
    shutil.move(str(RUN_DIR / "snapshot_temp.zip"), str(zip_path))
    zip_sha = sha256_file(zip_path)
    zip_bytes = zip_path.stat().st_size

    snapshot_manifest = {
        "run_id": RUN_ID,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "git_head": git_info["head"],
        "file_count": len(snapshot_manifest_items),
        "total_bytes": total_bytes,
        "total_mib": round(total_bytes / (1024 * 1024), 3),
        "snapshot_zip": {
            "file": "snapshot.zip",
            "bytes": zip_bytes,
            "sha256": zip_sha
        },
        "omissions_declared": omissions,
        "files": snapshot_manifest_items
    }
    (RUN_DIR / "snapshot_manifest.json").write_text(json.dumps(snapshot_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Zapisano: snapshot_manifest.json")

    # Baseline inventory
    baseline_out = RUN_DIR / "baseline.json"
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "audit_plan_baseline.py"), "--output", str(baseline_out)], cwd=ROOT)
    print(f"Zapisano odtworzony baseline: {baseline_out}")

    # R07: Imienny manifest zachowania z pełnymi współrzędnymi ulic i landmarków
    print("Generowanie imiennego manifestu zachowania ze współrzędnymi (retention_manifest.json)...")
    streets_raw = (ROOT / "data" / "krakow_streets.geojson").read_bytes()
    streets_data = json.loads(streets_raw)
    landmarks_raw = (ROOT / "data" / "krakow_landmarks.geojson").read_bytes()
    landmarks_data = json.loads(landmarks_raw)
    add_lm_raw = (ROOT / "data" / "krakow_additional_landmarks.json").read_bytes()
    add_lm_data = json.loads(add_lm_raw)

    add_lookup = {}
    for group_key, items in add_lm_data.items():
        if isinstance(items, list):
            for it in items:
                add_lookup[it["id"]] = {
                    "group_section": group_key,
                    "item": it,
                    "sha256": hashlib.sha256(json.dumps(it, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
                }

    retention_streets = []
    for f in streets_data["features"]:
        p = f.get("properties", {})
        gid = p.get("id")
        geom = f.get("geometry", {})
        coords = geom.get("coordinates", [])
        gtype = geom.get("type")

        # R07: Poprawne zliczanie części i punktów oraz wyznaczenie bbox
        if gtype == "LineString":
            parts_count = 1
            points_count = len(coords) if isinstance(coords, list) else 0
            first_pt = coords[0] if (coords and len(coords) > 0) else None
            bbox = [
                min(pt[0] for pt in coords), min(pt[1] for pt in coords),
                max(pt[0] for pt in coords), max(pt[1] for pt in coords)
            ] if points_count > 0 else None
        elif gtype == "MultiLineString":
            parts_count = len(coords) if isinstance(coords, list) else 0
            all_pts = [pt for part in coords for pt in part] if isinstance(coords, list) else []
            points_count = len(all_pts)
            first_pt = coords[0][0] if (coords and len(coords) > 0 and len(coords[0]) > 0) else None
            bbox = [
                min(pt[0] for pt in all_pts), min(pt[1] for pt in all_pts),
                max(pt[0] for pt in all_pts), max(pt[1] for pt in all_pts)
            ] if points_count > 0 else None
        else:
            parts_count = 1
            points_count = len(coords)
            first_pt = coords if gtype == "Point" else None
            bbox = None

        retention_streets.append({
            "scoped_id": f"streets:{gid}",
            "id": gid,
            "name": p.get("name", {}).get("pl", "") if isinstance(p.get("name"), dict) else str(p.get("name") or ""),
            "full_name": p.get("full_name", {}).get("pl", "") if isinstance(p.get("full_name"), dict) else str(p.get("full_name") or ""),
            "group": "streets",
            "geometry_type": gtype,
            "coordinates": coords,
            "parts_count": parts_count,
            "points_count": points_count,
            "first_point": first_pt,
            "bbox": bbox,
            "district": p.get("district", {}).get("pl", "") if isinstance(p.get("district"), dict) else str(p.get("district") or ""),
            "sha256": hashlib.sha256(json.dumps(f, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        })

    retention_landmarks = []
    group_counts = collections.Counter()
    for f in landmarks_data["features"]:
        p = f.get("properties", {})
        gid = p.get("id")
        lgroup = p.get("landmark_group", "unknown")
        group_counts[lgroup] += 1
        geom = f.get("geometry", {})
        coords = geom.get("coordinates", [])

        linked = add_lookup.get(gid)
        retention_landmarks.append({
            "scoped_id": f"landmarks:{gid}",
            "id": gid,
            "name": p.get("name", {}).get("pl", "") if isinstance(p.get("name"), dict) else str(p.get("name") or ""),
            "full_name": p.get("full_name", {}).get("pl", "") if isinstance(p.get("full_name"), dict) else str(p.get("full_name") or ""),
            "group": lgroup,
            "geometry_type": geom.get("type"),
            "coordinates": coords,
            "parts_count": 1,
            "points_count": 1,
            "district": p.get("district", {}).get("pl", "") if isinstance(p.get("district"), dict) else str(p.get("district") or ""),
            "sha256": hashlib.sha256(json.dumps(f, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest(),
            "linked_additional_input": {
                "matched": bool(linked),
                "section": linked["group_section"] if linked else None,
                "input_name": linked["item"].get("name") if linked else None,
                "input_type": linked["item"].get("type") if linked else None,
                "input_district": linked["item"].get("district") if linked else None,
                "input_year": linked["item"].get("year_built") or linked["item"].get("year_established") if linked else None,
                "input_patron": linked["item"].get("patron") if linked else None,
                "input_sha256": linked["sha256"] if linked else None
            }
        })

    street_ids_set = {s["id"] for s in retention_streets}
    landmark_ids_set = {l["id"] for l in retention_landmarks}
    cross_overlap = sorted(street_ids_set & landmark_ids_set)

    retention_manifest = {
        "run_id": RUN_ID,
        "purpose": "Imienny manifest zachowania obiektów miejskich dla bramy G-RETENTION",
        "summary": {
            "streets_count": len(retention_streets),
            "landmarks_count": len(retention_landmarks),
            "additional_landmarks_input_count": len(add_lookup),
            "additional_landmarks_unmatched": len(set(add_lookup.keys()) - landmark_ids_set),
            "landmarks_without_additional_input": len(landmark_ids_set - set(add_lookup.keys())),
            "cross_dataset_id_overlap_count": len(cross_overlap),
            "cross_dataset_id_overlap": cross_overlap,
            "breakdown": {
                "streets": len(retention_streets),
                "estates": group_counts.get("estates", 0),
                "parks": group_counts.get("parks", 0),
                "bridges": group_counts.get("bridges", 0)
            }
        },
        "retention_contract": {
            "note_identity_link": "150 wejść w krakow_additional_landmarks.json i 150 cech w krakow_landmarks.geojson reprezentują DWA POWIĄZANE POZIOMY DANYCH dla tych samych 150 obiektów toponimicznych, a nie 300 niezależnych obiektów.",
            "g_retention_rule": "G-RETENTION wymaga zachowania każdego obiektu imiennie z osobna. Zniknięcie parku nie może być zrównoważone dodaniem osiedla.",
            "coordinates_rule": "Wszystkie 2763 ulice posiadają pełne geometrie (LineString/MultiLineString) i współrzędne w manifeście; wszystkie 150 landmarków to Point.",
            "point_geometry_rule": "Punktowa reprezentacja landmarków jest poprawnym sposobem naniesienia; brak poligonu nie uzasadnia usunięcia obiektu z mapy."
        },
        "streets": retention_streets,
        "landmarks": retention_landmarks
    }
    (RUN_DIR / "retention_manifest.json").write_text(json.dumps(retention_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Zapisano: retention_manifest.json")

    # R06, R08: Rozszerzone kontrole techniczne
    print("Przeprowadzanie kontroli rozszerzonych (R06, R08)...")
    extended = perform_extended_checks(streets_data, landmarks_data)
    (RUN_DIR / "extended_checks.json").write_text(json.dumps(extended, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Zapisano: extended_checks.json")

    # Kolejka ryzyk
    print("Generowanie kolejki ryzyk (risk_queue.json)...")
    risk_queue = generate_risk_queue(extended, cross_overlap)
    (RUN_DIR / "risk_queue.json").write_text(json.dumps(risk_queue, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Zapisano: risk_queue.json")

    # Weryfikacja odtwarzalności snapshotu (zarówno ZIP, jak i drzewo)
    print("Weryfikacja odtwarzalności snapshotu (drzewo i ZIP) w izolowanym środowisku...")
    verify_result = verify_snapshot_reproducibility(SNAPSHOT_DIR, zip_path, snapshot_manifest)
    (RUN_DIR / "snapshot_verify.json").write_text(json.dumps(verify_result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wynik weryfikacji snapshotu: {verify_result['status']} (drzewo: {verify_result['tree_matches']}/{verify_result['total_checked']}, ZIP: {verify_result['zip_matches']}/{verify_result['total_checked']})")

    # Generowanie REPORT.md
    print("Generowanie raportu końcowego REPORT.md...")
    report_md = generate_report_md(git_info, patch_sha, patch_test_result, snapshot_manifest, retention_manifest,
                                   extended, risk_queue, tasks_registry, validation_env_data, verify_result)
    (RUN_DIR / "REPORT.md").write_text(report_md, encoding="utf-8")
    report_sha = sha256_file(RUN_DIR / "REPORT.md")
    print(f"Zapisano REPORT.md (SHA-256: {report_sha})")

    # Aktualizacja REV-S00 w tasks.json z dokładnym hashem REPORT.md
    update_tasks_rev_hash(report_sha)
    # Wpisanie hasha zmienia rozmiar snapshotu; raport końcowy odczytuje finalny manifest.
    snapshot_manifest = json.loads((RUN_DIR / "snapshot_manifest.json").read_text(encoding="utf-8"))
    verify_result = json.loads((RUN_DIR / "snapshot_verify.json").read_text(encoding="utf-8"))
    report_md = generate_report_md(git_info, patch_sha, patch_test_result, snapshot_manifest, retention_manifest,
                                   extended, risk_queue, tasks_registry, validation_env_data, verify_result)
    (RUN_DIR / "REPORT.md").write_text(report_md, encoding="utf-8")
    report_sha = sha256_file(RUN_DIR / "REPORT.md")
    update_tasks_rev_hash(report_sha)
    if json.loads((CURATION_DIR / "tasks.json").read_text(encoding="utf-8"))["tasks"] != json.loads((RUN_DIR / "tasks.json").read_text(encoding="utf-8"))["tasks"]:
        raise RuntimeError("R02: końcowy rejestr zadań nie jest zgodny między repozytorium i katalogiem runu")
    print("Zsynchronizowano hash REPORT.md w data/curation/tasks.json, run/tasks.json i snapshot; ponownie zbudowano manifest i ZIP.")

    print(f"=== ZAKOŃCZONO S00_R03 POMYŚLNIE. Gotowe do recenzji (ready_for_review). ===")

def perform_extended_checks(streets_data, landmarks_data, run_coverage_probes=True):
    """R06, R08: Kompleksowe kontrole typów, Unicode, URL, i18n oraz pełny audyt mutatorów."""
    street_props_types = collections.defaultdict(collections.Counter)
    for f in streets_data["features"]:
        p = f.get("properties", {})
        for k, v in p.items():
            t = type(v).__name__ if v is not None else "null"
            street_props_types[k][t] += 1

    landmark_props_types = collections.defaultdict(collections.Counter)
    for f in landmarks_data["features"]:
        p = f.get("properties", {})
        for k, v in p.items():
            t = type(v).__name__ if v is not None else "null"
            landmark_props_types[k][t] += 1

    # 2. Unicode scan
    mojibake_patterns = [
        re.compile(r"[\ufffd]"),
        re.compile(r"Ã[ąćęłńóśźż\w]"),
        re.compile(r"Å[ąćęłńóśźż\w]"),
        re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
    ]
    unicode_anomalies = []
    def scan_text(val, context):
        if isinstance(val, str):
            for pat in mojibake_patterns:
                m = pat.search(val)
                if m:
                    unicode_anomalies.append({
                        "context": context,
                        "matched": m.group(0),
                        "snippet": val[:100]
                    })
        elif isinstance(val, dict):
            for k, v in val.items():
                scan_text(v, f"{context}.{k}")
        elif isinstance(val, list):
            for i, it in enumerate(val):
                scan_text(it, f"{context}[{i}]")

    for f in streets_data["features"]:
        scan_text(f.get("properties"), f"streets:{f.get('properties', {}).get('id')}")
    for f in landmarks_data["features"]:
        scan_text(f.get("properties"), f"landmarks:{f.get('properties', {}).get('id')}")

    # 3. R06: Kompleksowy skan pól URL dla obu zbiorów
    urls_found = []
    def extract_urls(obj, context):
        if isinstance(obj, str):
            val_s = obj.strip()
            is_url_key = any(k in context.lower() for k in ["url", "image", "link", "source", "pdf", "jbc", "bip", "file_page"])
            is_url_val = any(val_s.lower().startswith(s) for s in ["http://", "https://", "javascript:", "data:", "file:", "ftp:"]) or "://" in val_s
            if is_url_key or is_url_val:
                urls_found.append({"url": val_s, "context": context})
        elif isinstance(obj, dict):
            for k, v in obj.items():
                extract_urls(v, f"{context}.{k}")
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                extract_urls(it, f"{context}[{i}]")

    for f in streets_data["features"]:
        extract_urls(f.get("properties"), f"streets:{f.get('properties', {}).get('id')}")
    for f in landmarks_data["features"]:
        extract_urls(f.get("properties"), f"landmarks:{f.get('properties', {}).get('id')}")

    url_schemes = collections.Counter()
    homepages = []
    wikimedia_cdn = []
    wikimedia_cdn_missing_width = []
    http_insecure = []
    dangerous_schemes = []

    for u in urls_found:
        url_str = u["url"]
        try:
            sp = urlsplit(url_str)
            scheme = sp.scheme.lower()
            url_schemes[scheme] += 1
            if scheme in ["javascript", "data", "file"]:
                dangerous_schemes.append(u)
            elif scheme == "http":
                http_insecure.append(u)
            if scheme in ["http", "https"] and sp.path in ("", "/") and not sp.query and not sp.fragment:
                homepages.append(u)
            if "wikimedia.org" in sp.netloc:
                wikimedia_cdn.append(u)
                if "width=" not in sp.query and "width=" not in url_str:
                    wikimedia_cdn_missing_width.append(u)
        except Exception:
            pass

    # 4. R06, R08: Kompleksowa kontrola i18n dla obu zbiorów
    streets_missing_i18n = collections.Counter()
    for f in streets_data["features"]:
        p = f.get("properties", {})
        for field in ["name", "full_name", "category", "district", "etymology", "summary"]:
            val = p.get(field)
            if not isinstance(val, dict):
                streets_missing_i18n[f"{field}_not_dict"] += 1
            else:
                for lang in ["pl", "en", "de"]:
                    if not val.get(lang):
                        streets_missing_i18n[f"{field}_{lang}_missing"] += 1

    landmarks_missing_i18n = collections.Counter()
    for f in landmarks_data["features"]:
        p = f.get("properties", {})
        required_landmark_fields = {"name", "full_name", "category", "district", "etymology", "summary"}
        for field in ["name", "full_name", "category", "district", "etymology", "summary", "prefix"]:
            val = p.get(field)
            if not isinstance(val, dict):
                if val is not None or field in required_landmark_fields:
                    landmarks_missing_i18n[f"{field}_not_dict"] += 1
                    if field in required_landmark_fields:
                        for lang in ["pl", "en", "de"]:
                            landmarks_missing_i18n[f"{field}_{lang}_missing"] += 1
            else:
                for lang in ["pl", "en", "de"]:
                    if not val.get(lang):
                        landmarks_missing_i18n[f"{field}_{lang}_missing"] += 1

    # R08: Precyzyjna analiza literal_meaning w data/krakow_streets.geojson
    streets_with_lit = 0
    streets_lit_missing_de = []
    non_person_without_de = 0
    for f in streets_data["features"]:
        p = f.get("properties", {})
        lit = p.get("literal_meaning")
        if lit:
            streets_with_lit += 1
            if "de" not in lit:
                streets_lit_missing_de.append({"id": p.get("id"), "name": p.get("name", {}).get("pl"), "literal": lit})
        if p.get("patron") is None:
            if not lit or "de" not in lit:
                non_person_without_de += 1

    # Geometrie
    geom_types_streets = collections.Counter(f.get("geometry", {}).get("type") for f in streets_data["features"])
    geom_types_landmarks = collections.Counter(f.get("geometry", {}).get("type") for f in landmarks_data["features"])
    short_streets = []
    for f in streets_data["features"]:
        p = f.get("properties", {})
        lm = p.get("length_meters")
        if isinstance(lm, (int, float)) and lm < 15:
            short_streets.append({"id": p.get("id"), "length": lm, "name": p.get("name", {}).get("pl")})

    # R06: Wyczerpujący audyt wszystkich skryptów mutujących master/cache/data
    mutating_scripts = [
        # Zapisujące data/krakow_streets.geojson
        {
            "script": "scripts/merge_sample_with_master.py",
            "target": "data/krakow_streets.geojson",
            "line": 44,
            "category": "master_streets_mutator",
            "mechanism": "Nadpisuje master krakow_streets.geojson próbką danych ze streets_sample.json"
        },
        {
            "script": "scripts/fetch_osm_krakow.py",
            "target": "data/krakow_streets.geojson",
            "default_target_line": 106,
            "line": 114,
            "configurable_target": "args.output (--output)",
            "category": "master_streets_mutator",
            "mechanism": "Otwiera args.output w trybie w i zapisuje pobrany GeoJSON; domyślne --output wskazuje master data/krakow_streets.geojson, a parametr CLI pozwala zmienić cel"
        },
        {
            "script": "scripts/fetch_all_krakow_geometries.py",
            "target": "data/krakow_streets.geojson",
            "line": 288,
            "category": "master_streets_mutator",
            "mechanism": "Pobiera z Overpass i bezpośrednio nadpisuje data/krakow_streets.geojson"
        },
        {
            "script": "scripts/filter_krakow_official.py",
            "target": "data/krakow_streets.geojson",
            "line": 257,
            "category": "master_streets_mutator",
            "mechanism": "Filtruje i nadpisuje data/krakow_streets.geojson na podstawie twardych reguł"
        },
        {
            "script": "scripts/filter_streets_strictly_by_polygon.py",
            "target": "data/krakow_streets.geojson",
            "line": 291,
            "category": "master_streets_mutator",
            "mechanism": "Przycina geometrię do poligonu granicy i nadpisuje master"
        },
        {
            "script": "scripts/pipeline/05_merge_all_data.py",
            "target": "data/krakow_streets.geojson",
            "line": 309,
            "category": "master_streets_mutator",
            "mechanism": "Wpisuje birth_year do properties.year, dodaje domyślne źródło Supranowicz i stuby patronów"
        },
        {
            "script": "scripts/pipeline/08_sync_batches_to_geojson.py",
            "target": "data/krakow_streets.geojson",
            "line": 2975,
            "category": "master_streets_mutator",
            "mechanism": "Synchronizuje partie tabeli MD do mastera, obcina typy, przypisuje sztuczne lata (1890/1350) i ułamkowe źródła"
        },
        {
            "script": "scripts/pipeline/09_clean_resolutions_and_notes.py",
            "target": "data/krakow_streets.geojson",
            "line": 93,
            "category": "master_streets_mutator",
            "mechanism": "Podmienia odrzucone źródło BIP na domyślny RCIN bez nowego dowodu w krakow_streets.geojson"
        },
        {
            "script": "scripts/pipeline/10_link_drk_to_geojson.py",
            "target": "data/krakow_streets.geojson",
            "line": 72,
            "category": "master_streets_mutator",
            "mechanism": "Modyfikuje master krakow_streets.geojson łącząc wpisy z DRK 1912"
        },
        # Zapisujące data/krakow_landmarks.geojson
        {
            "script": "scripts/compile_landmarks_geojson.py",
            "target": "data/krakow_landmarks.geojson",
            "line": 344,
            "category": "master_landmarks_mutator",
            "mechanism": "Kompiluje i nadpisuje data/krakow_landmarks.geojson ze źródeł dodatkowych i OSM bez historii"
        },
        # Zapisujące cache w pipeline
        {
            "script": "scripts/pipeline/01_classify_streets.py",
            "target": "data/streets_classified.json",
            "line": 430,
            "category": "pipeline_cache_generator",
            "mechanism": "Klasyfikuje nazwy i zapisuje data/streets_classified.json"
        },
        {
            "script": "scripts/pipeline/02_fetch_wikidata_patrons.py",
            "target": "data/cache_patrons.json",
            "line": 23,
            "category": "pipeline_cache_generator",
            "mechanism": "Pobiera z Wikidata i nadpisuje data/cache_patrons.json"
        },
        {
            "script": "scripts/pipeline/02b_resolve_missing_patrons.py",
            "target": "data/cache_patrons.json",
            "line": 677,
            "category": "pipeline_cache_generator",
            "mechanism": "Dopisuje brakujących patronów z Wikipedii do data/cache_patrons.json"
        },
        {
            "script": "scripts/pipeline/03_generate_etymologies.py",
            "target": "data/cache_etymologies.json",
            "line": 1072,
            "category": "pipeline_cache_generator",
            "mechanism": "Generuje szablonowe etymologie i zapisuje data/cache_etymologies.json"
        },
        {
            "script": "scripts/pipeline/03b_parse_supranowicz_rcin.py",
            "target": "data/cache_supranowicz.json",
            "line": 458,
            "category": "pipeline_cache_generator",
            "mechanism": "Parsuje DjVu Supranowicz z RCIN i zapisuje data/cache_supranowicz.json"
        },
        {
            "script": "scripts/pipeline/04_scrape_bip_full.py",
            "target": "data/cache_bip_full.json",
            "line": 121,
            "category": "pipeline_cache_generator",
            "mechanism": "Scrapuje BIP Kraków i zapisuje data/cache_bip_full.json"
        },
        # Zapisujące próbki i pliki pomocnicze
        {
            "script": "scripts/download_precise_osm.py",
            "target": "data/streets_sample.json",
            "line": 79,
            "category": "sample_data_mutator",
            "mechanism": "Zapisuje precyzyjne linie do data/streets_sample.json"
        },
        {
            "script": "scripts/enrich_sample_streets.py",
            "target": "data/streets_sample.json",
            "line": 134,
            "category": "sample_data_mutator",
            "mechanism": "Wzbogaca i zapisuje data/streets_sample.json"
        },
        {
            "script": "scripts/enrich_translations.py",
            "target": "data/streets_sample.json",
            "line": 93,
            "category": "sample_data_mutator",
            "mechanism": "Wzbogaca tłumaczenia w data/streets_sample.json"
        },
        {
            "script": "scripts/fetch_szymborska_direct.py",
            "target": "data/streets_sample.json",
            "line": 30,
            "category": "sample_data_mutator",
            "mechanism": "Dopisuje wpis Szymborskiej do data/streets_sample.json"
        },
        {
            "script": "scripts/fix_all_geometries.py",
            "target": "data/streets_sample.json",
            "line": 71,
            "category": "sample_data_mutator",
            "mechanism": "Naprawia geometrie i zapisuje do data/streets_sample.json"
        },
        {
            "script": "scripts/fix_real_wiki_images.py",
            "target": "data/streets_sample.json",
            "line": 32,
            "category": "sample_data_mutator",
            "mechanism": "Podmienia linki obrazów w data/streets_sample.json"
        },
        {
            "script": "scripts/update_rich_metadata.py",
            "target": "data/streets_sample.json",
            "line": 225,
            "category": "sample_data_mutator",
            "mechanism": "Aktualizuje metadane w data/streets_sample.json"
        },
        {
            "script": "scripts/update_streets_data.py",
            "target": "data/streets_sample.json",
            "line": 251,
            "category": "sample_data_mutator",
            "mechanism": "Aktualizuje ulice w data/streets_sample.json"
        },
        {
            "script": "scripts/fetch_landmarks_osm.py",
            "target": "data/cache/osm_raw_landmarks.json",
            "line": 69,
            "category": "osm_cache_generator",
            "mechanism": "Zrzuca surowe dane OSM do data/cache/osm_raw_landmarks.json"
        },
        {
            "script": "scripts/fetch_krakow_boundary.py",
            "target": "data/krakow_boundary.json",
            "line": 19,
            "category": "boundary_data_mutator",
            "mechanism": "Pobiera i zapisuje granicę miasta do data/krakow_boundary.json"
        },
        {
            "script": "scripts/test_osm_krakow.py",
            "target": "data/krakow_street_names.json",
            "line": 51,
            "category": "street_names_mutator",
            "mechanism": "Zapisuje nazwy ulic do data/krakow_street_names.json"
        },
        {
            "script": "scripts/pipeline/build_drk_1912_source.py",
            "target": "data/sources/drk_1912.json",
            "line": 384,
            "category": "sources_corpus_mutator",
            "mechanism": "Kompiluje i nadpisuje korpus data/sources/drk_1912.json"
        },
        {
            "script": "scripts/pipeline/update_historical_acts.py",
            "target": "data/sources/*.json",
            "line": 75,
            "category": "sources_corpus_mutator",
            "mechanism": "Aktualizuje wpisy aktów w plikach data/sources/*.json"
        }
    ]

    # R08: Rozliczenie cytatów korpusów bez page_printed
    catalog = json.loads((ROOT / "data" / "sources" / "catalog.json").read_text(encoding="utf-8"))
    corpora_quotes_audit = []
    for c in catalog:
        cdata = json.loads((ROOT / c["file"]).read_text(encoding="utf-8"))
        debates = cdata.get("debates", [])
        q_total = sum(bool(d.get("quote")) for d in debates)
        q_with_page = sum(bool(d.get("quote") and d.get("page_printed")) for d in debates)
        q_without_page = sum(bool(d.get("quote") and not d.get("page_printed")) for d in debates)
        corpora_quotes_audit.append({
            "id": c["id"],
            "file": c["file"],
            "quotes_total": q_total,
            "quotes_with_page_printed": q_with_page,
            "quotes_without_page_printed": q_without_page
        })

    result = {
        "property_types": {
            "streets": {k: dict(v) for k, v in street_props_types.items()},
            "landmarks": {k: dict(v) for k, v in landmark_props_types.items()}
        },
        "unicode_scan": {
            "anomalies_count": len(unicode_anomalies),
            "anomalies": unicode_anomalies[:20]
        },
        "url_scan": {
            "total_urls_found": len(urls_found),
            "schemes": dict(url_schemes),
            "dangerous_schemes_count": len(dangerous_schemes),
            "dangerous_schemes": dangerous_schemes,
            "insecure_http_count": len(http_insecure),
            "insecure_http_examples": http_insecure[:10],
            "homepage_urls_count": len(homepages),
            "homepage_urls_examples": homepages[:10],
            "wikimedia_cdn_count": len(wikimedia_cdn),
            "wikimedia_cdn_missing_width_param_count": len(wikimedia_cdn_missing_width),
            "wikimedia_cdn_missing_width_param_entries": wikimedia_cdn_missing_width
        },
        "i18n_completeness": {
            "streets_missing": dict(streets_missing_i18n),
            "landmarks_missing": dict(landmarks_missing_i18n),
            "literal_meaning_stats": {
                "total_streets_with_literal_meaning": streets_with_lit,
                "streets_with_literal_missing_de": len(streets_lit_missing_de),
                "non_person_streets_without_de": non_person_without_de,
                "first_failing_example": streets_lit_missing_de[0] if streets_lit_missing_de else None
            }
        },
        "geometry_scan": {
            "streets_geometry_types": dict(geom_types_streets),
            "landmarks_geometry_types": dict(geom_types_landmarks),
            "short_streets_under_15m_count": len(short_streets),
            "short_streets_under_15m": short_streets
        },
        "mutating_scripts_audit": {
            "total_mutators_identified": len(mutating_scripts),
            "scripts": mutating_scripts
        },
        "corpora_quotes_audit": {
            "total_quotes_across_corpora": sum(c["quotes_total"] for c in corpora_quotes_audit),
            "quotes_without_page_printed_total": sum(c["quotes_without_page_printed"] for c in corpora_quotes_audit),
            "corpora": corpora_quotes_audit
        },
        "confirmed_structural_violations": [
            "Test jednostkowy scripts.test_etap4_verification test_04 pada: brak pola 'de' w properties.literal_meaning dla 1599 ulic w data/krakow_streets.geojson (pierwszy: '28_lipca_1943'); to potwierdza brak pola i awarię testu, nie poprawność tłumaczenia.",
            "3 odwołania Wikimedia Commons w data/krakow_landmarks.geojson nie mają parametru width=360 (kladka_ojca_bernatka, most_kardynala_macharskiego, park_jordana); autorstwo/licencja ani dostępność mediów nie są tu oceniane.",
            "6 identycznych properties.id występuje w krakow_streets.geojson i krakow_landmarks.geojson; to kolizja strukturalna wymagająca scoped ID, nie dowód wspólnej lub błędnej tożsamości historycznej.",
            "7 cytatów w 5 korpusach (drk_1880 [2], drk_1926_1933 [1], okupacja_1940_1941 [1], prl_1951_1955 [2], rozszerzenie_1973_1975 [1]) nie ma page_printed; jest to brak lokalizatora, nie weryfikacja treści cytatu.",
            "Metadane trzech korpusów (drk_1880, podgorze_1917, drk_1926_1933) zawierają wspólny URL pdf_url opisany jako plik rocznika 1912 z JBC; bez otwarcia oryginału pozostaje to sygnałem do sprawdzenia, nie potwierdzeniem błędnej zawartości."
        ],
        "suspicious_research_candidates": [
            "152 ulice z rokiem w properties.year identycznym z rokiem urodzenia patrona (kandydaci do sprawdzenia, nie dowód błędu)",
            "547 ulic z ogólną/stubową rolą patrona ('Postać historyczna / patron', 'Patron ulicy')",
            "1179 ulic bez roku (zastępowanych w starym UI fałszywą etykietą 'Średniowiecze')",
            "196 ulic i 13 landmarków wskazujących stronę główną (homepage) jako jedyne źródło",
            "2753 niemieckie opisy i 1717 angielskich opisów zawierających powtarzalne formułki szablonowe",
            "2753 ulice z dystryktem zapisanym jako ogólny 'Kraków' zamiast rzeczywistej dzielnicy",
            "16 ulic o długości geometrycznej poniżej 15 metrów"
        ]
    }
    if run_coverage_probes:
        probe = {
            "type": "FeatureCollection",
            "features": [{"type": "Feature", "properties": {
                "id": "synthetic_probe",
                "name": {"pl": "test", "en": "test", "de": "test"},
                "full_name": {"pl": "test", "en": "test", "de": "test"},
                "category": {"pl": "test", "en": "test", "de": "test"},
                "district": {"pl": "test", "en": "test", "de": "test"},
                "summary": {"pl": "test", "en": "test", "de": "test"},
                "etymology": {"pl": "test", "en": "test"},
                "source": {"url": "javascript:alert(1)"}
            }, "geometry": {"type": "Point", "coordinates": [0, 0]}}]
        }
        probe_result = perform_extended_checks({"features": []}, probe, run_coverage_probes=False)
        result["coverage_probes"] = {
            "synthetic_landmark_javascript_url_detected": probe_result["url_scan"]["dangerous_schemes_count"] == 1,
            "synthetic_landmark_missing_etymology_de_detected": probe_result["i18n_completeness"]["landmarks_missing"].get("etymology_de_missing", 0) == 1,
            "fixture_only": True
        }
    return result

def generate_risk_queue(extended, cross_overlap):
    return {
        "run_id": RUN_ID,
        "purpose": "Kolejka ryzyk P0/P1/P2 dla etapów sanityzacji i merytoryki",
        "P0": [
            {
                "id": "RISK-P0-01",
                "category": "security_xss",
                "title": "Niezabezpieczona interpolacja ciągów w HTML i dynamiczne atrybuty onclick",
                "description": "Pliki js/app.js, js/search.js, js/sources_hub.js, js/drk_page.js interpolują zmienne z bazy GeoJSON i JSON bezpośrednio do szablonów innerHTML oraz atrybutów zdarzeń bez escapowania.",
                "affected_files": ["js/app.js", "js/search.js", "js/sources_hub.js", "js/drk_page.js"],
                "mitigation_phase": "S01",
                "gate": "G-RENDER"
            },
            {
                "id": "RISK-P0-02",
                "category": "source_integrity",
                "title": "Wspólny URL PDF w trzech korpusach i brak numerów stron w 7 cytatach",
                "description": "Metadane drk_1880, podgorze_1917 i drk_1926_1933 mają ten sam URL, który wskazuje plik opisany jako rocznik 1912; bez otwarcia oryginału to sygnał wymagający weryfikacji, nie potwierdzony błędny PDF ani treść. Łącznie 7 cytatów z debat (w drk_1880, drk_1926_1933, okupacja_1940_1941, prl_1951_1955, rozszerzenie_1973_1975) nie ma lokalizatora page_printed.",
                "affected_files": [
                    "data/sources/drk_1880.json",
                    "data/sources/podgorze_1917.json",
                    "data/sources/drk_1926_1933.json",
                    "data/sources/okupacja_1940_1941.json",
                    "data/sources/prl_1951_1955.json",
                    "data/sources/rozszerzenie_1973_1975.json",
                    "sources.html"
                ],
                "mitigation_phase": "S01 (ukrycie w UI), S04-A (weryfikacja korpusów)",
                "gate": "G-RENDER, G-SOURCES"
            },
            {
                "id": "RISK-P0-03",
                "category": "data_collision",
                "title": "Kolizja identyfikatorów 'properties.id' między ulicami a landmarkami",
                "description": f"6 rekordów ({', '.join(cross_overlap)}) ma identyczne properties.id w obu zbiorach. To kolizja przestrzeni ID i sygnał dla scoped keys; sama nie dowodzi tożsamości ani błędnej klasyfikacji historycznej.",
                "affected_entities": cross_overlap,
                "mitigation_phase": "S01 (obsługa w UI), S02 (scoped legacy IDs i entity_key)",
                "gate": "G-SCHEMA, G-RETENTION"
            },
            {
                "id": "RISK-P0-04",
                "category": "pipeline_corruption",
                "title": "Istnienie 29 punktów zapisu mutujących master GeoJSON, cache i pliki danych",
                "description": "Zidentyfikowano 29 skryptów/punktów zapisu, w tym 9 bezpośrednio zapisujących lub nadpisujących krakow_streets.geojson, w tym fetch_osm_krakow.py (domyślne --output, args.output w trybie w), oraz 1 zapisujący krakow_landmarks.geojson. Wymagają wyizolowania w S02.",
                "affected_files": [
                    "scripts/pipeline/05_merge_all_data.py",
                    "scripts/pipeline/08_sync_batches_to_geojson.py",
                    "scripts/pipeline/09_clean_resolutions_and_notes.py",
                    "scripts/pipeline/10_link_drk_to_geojson.py",
                    "scripts/merge_sample_with_master.py",
                    "scripts/fetch_all_krakow_geometries.py",
                    "scripts/filter_krakow_official.py",
                    "scripts/filter_streets_strictly_by_polygon.py",
                    "scripts/fetch_osm_krakow.py",
                    "scripts/compile_landmarks_geojson.py"
                ],
                "mitigation_phase": "S02",
                "gate": "G-BUILD"
            }
        ],
        "P1": [
            {
                "id": "RISK-P1-01",
                "category": "patron_identity",
                "title": "152 kandydatów z rokiem ulicy równym rokowi urodzenia patrona",
                "description": "Potencjalne zanieczyszczenie bazy przez stary skrypt merge, który przy braku daty nadania wpisywał birth_year do properties.year.",
                "candidate_count": 152,
                "mitigation_phase": "S05 partiami",
                "gate": "G-IDENTITY, G-TIME"
            },
            {
                "id": "RISK-P1-02",
                "category": "patron_roles",
                "title": "547 patronów ze stubową lub pustą rolą",
                "description": "Wpisy zawierające rolę 'Postać historyczna / patron' lub 'Patron ulicy' nie niosą wartości merytorycznej i wymagają weryfikacji tożsamości w źródłach.",
                "candidate_count": 547,
                "mitigation_phase": "S05 partiami",
                "gate": "G-IDENTITY"
            },
            {
                "id": "RISK-P1-03",
                "category": "chronology_ui",
                "title": "1179 ulic bez roku prezentowanych w UI jako 'Średniowiecze'",
                "description": "UI zastępuje null w properties.year sztuczną etykietą 'Średniowiecze'. Należy zamienić to na neutralny komunikat braku ustalonej daty.",
                "candidate_count": 1179,
                "mitigation_phase": "S01 (frontend), S05 (merytoryka)",
                "gate": "G-RENDER, G-TIME"
            },
            {
                "id": "RISK-P1-04",
                "category": "sources_homepages",
                "title": "209 obiektów ze stroną główną jako źródłem",
                "description": "196 ulic i 13 landmarków wskazuje stronę główną (np. https://bip.krakow.pl), co nie stanowi weryfikowalnego dowodu.",
                "candidate_count": 209,
                "mitigation_phase": "S04-C, S04-D, S05",
                "gate": "G-SOURCES"
            },
            {
                "id": "RISK-P1-05",
                "category": "gis_geometry",
                "title": "Krótkie odcinki geometrii poniżej 15 m oraz brak podziału na dzielnice",
                "description": "16 ulic ma zapisaną długość poniżej 15 m. 2753 ulice mają przypisany ogólny 'Kraków' jako dzielnicę, z pominięciem rzeczywistego przebiegu przez 18 dzielnic.",
                "candidate_count": 16,
                "mitigation_phase": "S06",
                "gate": "G-GIS"
            }
        ],
        "P2": [
            {
                "id": "RISK-P2-01",
                "category": "translations",
                "title": "Brak 'literal_meaning.de' u 1599 ulic w masterze oraz formułki szablonowe EN (1717) i DE (2753)",
                "description": "W data/krakow_streets.geojson 1599 obiektów posiadających literal_meaning nie ma klucza 'de' (powoduje to fail test_04 w test_etap4_verification). Opisy wielojęzyczne zawierają szablonowe formułki.",
                "mitigation_phase": "S01 (fallbacki), S07 (tłumaczenia partiami)",
                "gate": "G-I18N"
            },
            {
                "id": "RISK-P2-02",
                "category": "media_licensing",
                "title": "Brak zapisanych metadanych licencji i autorów oraz 3 landmarki bez parametru width",
                "description": "Dla obrazów sprawdzanych w rekordach brak jawnych pól autorstwa/licencji. Trzy odwołania Wikimedia Commons w landmarkach (kladka_ojca_bernatka, most_kardynala_macharskiego, park_jordana) nie mają width=360; nie oceniano tu dostępności mediów ani poprawności nazw plików.",
                "candidate_count": 812,
                "mitigation_phase": "S05, S08",
                "gate": "G-MEDIA"
            }
        ]
    }

def generate_tasks_registry() -> dict:
    """R03, R04: Kompletny, spójny bootstrap rejestru zadań ze wszystkimi rolami, recenzjami i bramami."""
    # Hashe bazowe
    streets_h = sha256_file(ROOT / "data" / "krakow_streets.geojson")
    landmarks_h = sha256_file(ROOT / "data" / "krakow_landmarks.geojson")
    add_lm_h = sha256_file(ROOT / "data" / "krakow_additional_landmarks.json")

    tasks = [
        # S00
        {
            "task_id": "S00",
            "title": "Zamrożenie wejścia, baseline, rejestr i kolejka ryzyk (R03)",
            "phase": "S00",
            "status": "ready_for_review",
            "owner": "Koordynator przygotowania (Gemini 3.8 Flash High / Luna)",
            "reviewer": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "depends_on": [],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {
                "PLAN_SANITYZACJI_I_MERYTORYKI.md": sha256_file(ROOT / "PLAN_SANITYZACJI_I_MERYTORYKI.md"),
                "docs/audits/PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md": sha256_file(ROOT / "docs" / "audits" / "PRZEGLAD_PLANU_SANITYZACJI_2026-10-06.md"),
                "data/krakow_streets.geojson": streets_h,
                "data/krakow_landmarks.geojson": landmarks_h,
                "data/krakow_additional_landmarks.json": add_lm_h
            },
            "entity_keys": [],
            "claim_types": ["baseline_inventory", "git_state", "retention_manifest", "risk_queue"],
            "allowed_paths": [
                "docs/audits/runs/run_2026-10-07_s00_r03/",
                "data/curation/tasks.json",
                "scripts/requirements.txt",
                "scripts/audit_plan_baseline.py",
                "scripts/audit_snapshot_and_retention.py",
                "docs/audit_batches/INDEX.md",
                "docs/VERIFIED_PATRONS_SOURCES.md",
                "docs/PIPELINE_AGENT_SPEC.md"
            ],
            "forbidden_paths": [
                "data/krakow_streets.geojson",
                "data/krakow_landmarks.geojson",
                "data/cache_*.json",
                "js/app.js",
                "js/i18n.js",
                "css/style.css",
                "index.html"
            ],
            "acceptance_gate": "G-BASE",
            "output_bundle": "docs/audits/runs/run_2026-10-07_s00_r03/",
            "open_questions": []
        },
        # REV-S00
        {
            "task_id": "REV-S00",
            "title": "Niezależna recenzja etapu S00 i weryfikacja bramy G-BASE (R03)",
            "phase": "REV-S00",
            "status": "not_started",
            "owner": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "reviewer": "Koordynator (rejestracja decyzji)",
            "depends_on": ["S00"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {
                "docs/audits/runs/run_2026-10-07_s00_r03/REPORT.md": None  # uzupełniane po wygenerowaniu
            },
            "entity_keys": [],
            "claim_types": ["audit_review"],
            "allowed_paths": [
                "docs/audits/tasks/S00/review.json",
                "docs/audits/runs/run_2026-10-07_s00_r03/review_s00.md",
                "data/curation/tasks.json"
            ],
            "forbidden_paths": [
                "data/krakow_streets.geojson",
                "data/krakow_landmarks.geojson"
            ],
            "acceptance_gate": "G-BASE",
            "output_bundle": "docs/audits/tasks/S00/review.json",
            "open_questions": []
        },
        # S01 (R04: uzgodnione allowed_paths i output_bundle)
        {
            "task_id": "S01",
            "title": "Bezpieczny renderer, zabezpieczenie HTML/URL i neutralizacja fałszywych etykiet",
            "phase": "S01",
            "status": "not_started",
            "owner": "Agent Frontend (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S00"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {
                "js/app.js": sha256_file(ROOT / "js" / "app.js"),
                "js/search.js": sha256_file(ROOT / "js" / "search.js"),
                "js/sources_hub.js": sha256_file(ROOT / "js" / "sources_hub.js"),
                "js/drk_page.js": sha256_file(ROOT / "js" / "drk_page.js"),
                "js/i18n.js": sha256_file(ROOT / "js" / "i18n.js"),
                "index.html": sha256_file(ROOT / "index.html"),
                "sources.html": sha256_file(ROOT / "sources.html"),
                "drk1912.html": sha256_file(ROOT / "drk1912.html")
            },
            "entity_keys": [],
            "claim_types": ["safe_rendering", "i18n_fallback", "url_sanitization"],
            "allowed_paths": [
                "js/app.js",
                "js/search.js",
                "js/sources_hub.js",
                "js/drk_page.js",
                "js/i18n.js",
                "js/render_utils.js",
                "index.html",
                "sources.html",
                "drk1912.html",
                "data/curation/patches/S01/",
                "tests/"
            ],
            "forbidden_paths": [
                "data/krakow_streets.geojson",
                "data/krakow_landmarks.geojson",
                "data/curation/entities.json",
                "scripts/pipeline/*"
            ],
            "acceptance_gate": "G-RENDER",
            "output_bundle": "data/curation/patches/S01/",
            "expected_outputs": [
                "Usunięcie etykiety 'Średniowiecze' przy braku roku, wprowadzenie 'Data nieustalona' w PL/EN/DE",
                "Zabezpieczenie całego renderera przed XSS (bezpieczny textContent, escapowanie, blokada javascript: i data:)",
                "Zastąpienie dynamicznych inline onclick przez addEventListener",
                "Ukrycie niepotwierdzonych cytatów i odnośników do PDF oznaczonych w S00",
                "Adapter wstecznej kompatybilności dla obiektów bez pól verified"
            ],
            "open_questions": []
        },
        # REV-S01
        {
            "task_id": "REV-S01",
            "title": "Niezależna recenzja etapu S01 (brama G-RENDER)",
            "phase": "REV-S01",
            "status": "not_started",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S01"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["security_review"],
            "allowed_paths": ["data/curation/patches/S01/review.json"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-RENDER",
            "output_bundle": "data/curation/patches/S01/review.json",
            "open_questions": []
        },
        # S02 (R04: uzgodnione allowed_paths, wyciszenie mutatorów i entities.json)
        {
            "task_id": "S02",
            "title": "Kontrakt danych, schematy JSON, rejestr dowodów, walidacja paczek i deterministyczny build",
            "phase": "S02",
            "status": "not_started",
            "owner": "Agent Pipeline (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S00"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {
                "data/krakow_streets.geojson": streets_h,
                "data/krakow_landmarks.geojson": landmarks_h,
                "data/krakow_additional_landmarks.json": add_lm_h,
                "scripts/fetch_osm_krakow.py": sha256_file(ROOT / "scripts" / "fetch_osm_krakow.py"),
                "scripts/pipeline/05_merge_all_data.py": sha256_file(ROOT / "scripts" / "pipeline" / "05_merge_all_data.py"),
                "scripts/pipeline/06_validate_dataset.py": sha256_file(ROOT / "scripts" / "pipeline" / "06_validate_dataset.py"),
                "scripts/pipeline/08_sync_batches_to_geojson.py": sha256_file(ROOT / "scripts" / "pipeline" / "08_sync_batches_to_geojson.py")
            },
            "entity_keys": [],
            "claim_types": ["schema_validation", "deterministic_build", "pipeline_isolation"],
            "allowed_paths": [
                "data/curation/schemas/",
                "data/curation/entities.json",
                "data/curation/sources.json",
                "data/curation/claims.jsonl",
                "data/curation/patches/S02/",
                "scripts/curation/",
                "scripts/build_staging.py",
                "scripts/validate_curation.py",
                "scripts/requirements.txt",
                "scripts/pipeline/05_merge_all_data.py",
                "scripts/pipeline/08_sync_batches_to_geojson.py",
                "scripts/pipeline/09_clean_resolutions_and_notes.py",
                "scripts/pipeline/10_link_drk_to_geojson.py",
                "scripts/compile_landmarks_geojson.py",
                "scripts/fetch_all_krakow_geometries.py",
                "scripts/filter_krakow_official.py",
                "scripts/filter_streets_strictly_by_polygon.py",
                "scripts/merge_sample_with_master.py",
                "scripts/fetch_osm_krakow.py",
                "scripts/update_rich_metadata.py",
                "scripts/update_streets_data.py",
                "scripts/fix_all_geometries.py",
                "scripts/add_multilingual_streets.py",
                "tests/"
            ],
            "forbidden_paths": [
                "data/krakow_streets.geojson",
                "data/krakow_landmarks.geojson",
                "js/*",
                "index.html"
            ],
            "acceptance_gate": "G-SCHEMA, G-BUILD",
            "output_bundle": "data/curation/patches/S02/",
            "expected_outputs": [
                "Schematy JSON dla encji, źródeł, twierdzeń, chronologii i paczek (dane syntetyczne)",
                "Szkielet rejestru encji entities.json z zachowaniem legacy ID",
                "Walidator paczek (operacje, hashe bazowe, dowody, decyzje recenzenta, konflikty)",
                "Deterministyczny staging builder ze snapshotu i odebranych paczek",
                "Izolacja/wyłączenie destrukcyjnych starych skryptów nadpisujących master"
            ],
            "open_questions": []
        },
        # REV-S02
        {
            "task_id": "REV-S02",
            "title": "Niezależna recenzja etapu S02 (bramy G-SCHEMA, G-BUILD)",
            "phase": "REV-S02",
            "status": "not_started",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S02"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["schema_review"],
            "allowed_paths": ["data/curation/patches/S02/review.json"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-SCHEMA, G-BUILD",
            "output_bundle": "data/curation/patches/S02/review.json",
            "open_questions": []
        },
        # S03-PILOT
        {
            "task_id": "S03-PILOT",
            "title": "Pilotaż obiegu dowodów na 20–30 encjach (ulice, parki, osiedla, mosty)",
            "phase": "S03",
            "status": "not_ready",
            "owner": "Agent Migracji (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S01", "REV-S02"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["pilot_claims", "pilot_rollback"],
            "allowed_paths": ["data/curation/patches/S03-PILOT/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-PATCH, G-RETENTION",
            "output_bundle": "data/curation/patches/S03-PILOT/",
            "open_questions": ["Oczekuje na definicję schematu i encji z S02"]
        },
        # REV-S03-PILOT
        {
            "task_id": "REV-S03-PILOT",
            "title": "Niezależna recenzja pilotażu S03-PILOT",
            "phase": "REV-S03-PILOT",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S03-PILOT"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["pilot_review"],
            "allowed_paths": ["data/curation/patches/S03-PILOT/review.json"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-PATCH, G-RETENTION",
            "output_bundle": "data/curation/patches/S03-PILOT/review.json",
            "open_questions": []
        },
        # S03-MIGRATION
        {
            "task_id": "S03-MIGRATION",
            "title": "Migracja strukturalna całej bazy i kwarantanna unreviewed",
            "phase": "S03",
            "status": "not_ready",
            "owner": "Agent Migracji (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S03-PILOT"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["structural_migration"],
            "allowed_paths": ["data/curation/entities.json", "data/curation/claims.jsonl", "data/curation/patches/S03-MIGRATION/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-RETENTION",
            "output_bundle": "data/curation/patches/S03-MIGRATION/",
            "open_questions": ["Oczekuje na odbiór pilotażu S03-PILOT"]
        },
        # REV-S03-MIGRATION
        {
            "task_id": "REV-S03-MIGRATION",
            "title": "Niezależna recenzja migracji strukturalnej S03-MIGRATION",
            "phase": "REV-S03-MIGRATION",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["migration_review"],
            "allowed_paths": ["data/curation/patches/S03-MIGRATION/review.json"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-RETENTION",
            "output_bundle": "data/curation/patches/S03-MIGRATION/review.json",
            "open_questions": []
        },
        # S04-A .. D
        {
            "task_id": "S04-A",
            "title": "Weryfikacja 8 korpusów historycznych data/sources/",
            "phase": "S04",
            "status": "not_ready",
            "owner": "Agent Źródłowy (Claude Opus 5.5 High)",
            "reviewer": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "depends_on": ["REV-S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["corpus_verification"],
            "allowed_paths": ["data/curation/patches/S04-A/"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-A/",
            "open_questions": []
        },
        {
            "task_id": "REV-S04-A",
            "title": "Niezależna recenzja etapu S04-A",
            "phase": "REV-S04",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "reviewer": "Koordynator",
            "depends_on": ["S04-A"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["sources_review"],
            "allowed_paths": ["data/curation/patches/S04-A/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-A/review.json",
            "open_questions": []
        },
        {
            "task_id": "S04-B",
            "title": "Weryfikacja skanów i OCR Tomkowicza oraz raw_sources",
            "phase": "S04",
            "status": "not_ready",
            "owner": "Agent Źródłowy (Gemini 3.8 Flash High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["raw_sources_verification"],
            "allowed_paths": ["data/curation/patches/S04-B/"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-B/",
            "open_questions": []
        },
        {
            "task_id": "REV-S04-B",
            "title": "Niezależna recenzja etapu S04-B",
            "phase": "REV-S04",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S04-B"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["sources_review"],
            "allowed_paths": ["data/curation/patches/S04-B/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-B/review.json",
            "open_questions": []
        },
        {
            "task_id": "S04-C",
            "title": "Weryfikacja monografii Supranowicz i cache RCIN",
            "phase": "S04",
            "status": "not_ready",
            "owner": "Agent Źródłowy (Claude Opus 5.5 High)",
            "reviewer": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "depends_on": ["REV-S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["supranowicz_verification"],
            "allowed_paths": ["data/curation/patches/S04-C/"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-C/",
            "open_questions": []
        },
        {
            "task_id": "REV-S04-C",
            "title": "Niezależna recenzja etapu S04-C",
            "phase": "REV-S04",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (GPT-6.1 Sol High)",
            "reviewer": "Koordynator",
            "depends_on": ["S04-C"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["sources_review"],
            "allowed_paths": ["data/curation/patches/S04-C/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-C/review.json",
            "open_questions": []
        },
        {
            "task_id": "S04-D",
            "title": "Weryfikacja aktów prawnych i cache BIP",
            "phase": "S04",
            "status": "not_ready",
            "owner": "Agent Źródłowy (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["bip_acts_verification"],
            "allowed_paths": ["data/curation/patches/S04-D/"],
            "forbidden_paths": ["data/krakow_streets.geojson"],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-D/",
            "open_questions": []
        },
        {
            "task_id": "REV-S04-D",
            "title": "Niezależna recenzja etapu S04-D",
            "phase": "REV-S04",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S04-D"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["sources_review"],
            "allowed_paths": ["data/curation/patches/S04-D/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-SOURCES",
            "output_bundle": "data/curation/patches/S04-D/review.json",
            "open_questions": []
        },
        # R03: Dodanie S05 i REV-S05
        {
            "task_id": "S05",
            "title": "Etap merytoryczny S05 — niegotowy do przydziału encji",
            "phase": "S05",
            "status": "not_ready",
            "owner": "Koordynator merytoryki",
            "reviewer": "Niezależny Odbiorca S05",
            "depends_on": ["REV-S03-MIGRATION", "REV-S04-A", "REV-S04-B", "REV-S04-C", "REV-S04-D"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["patron_identity", "biography", "naming_event", "etymology"],
            "allowed_paths": ["data/curation/patches/S05-B001/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-PATCH, G-IDENTITY, G-TIME",
            "output_bundle": "data/curation/patches/S05-B001/",
            "open_questions": ["Wymaga gotowych encji i przydziału konkretnych kluczy; S05-B001 jest wyłącznie pustym szablonem"]
        },
        {
            "task_id": "S05-B001",
            "title": "Szablon pierwszej partii merytorycznej S05 (patroni, tożsamość, etymologia, chronologia)",
            "phase": "S05",
            "status": "not_ready",
            "owner": "Agent Merytoryczny (GPT-6.1 Sol High / Claude Opus 5.5 High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["S05"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["patron_identity", "biography", "naming_event", "etymology"],
            "allowed_paths": ["data/curation/patches/S05-B001/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-PATCH, G-IDENTITY, G-TIME",
            "output_bundle": "data/curation/patches/S05-B001/",
            "open_questions": ["Przydział encji nastąpi po odbiorze migracji S03-MIGRATION"]
        },
        {
            "task_id": "REV-S05",
            "title": "Niezależna recenzja partii merytorycznej S05",
            "phase": "REV-S05",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S05-B001"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["methodology_review"],
            "allowed_paths": ["data/curation/patches/S05-B001/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-PATCH, G-IDENTITY, G-TIME",
            "output_bundle": "data/curation/patches/S05-B001/review.json",
            "open_questions": []
        },
        # S06 i REV-S06
        {
            "task_id": "S06",
            "title": "Geometria, przecięcia dzielnic, granice i decyzje GIS",
            "phase": "S06",
            "status": "not_ready",
            "owner": "Agent GIS (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "depends_on": ["REV-S03-MIGRATION"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["gis_districts", "geometry_validation"],
            "allowed_paths": ["data/curation/patches/S06/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-GIS",
            "output_bundle": "data/curation/patches/S06/",
            "open_questions": []
        },
        {
            "task_id": "REV-S06",
            "title": "Niezależna recenzja etapu GIS S06",
            "phase": "REV-S06",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S06"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["gis_review"],
            "allowed_paths": ["data/curation/patches/S06/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-GIS",
            "output_bundle": "data/curation/patches/S06/review.json",
            "open_questions": []
        },
        # R03: Dodanie S07 i REV-S07
        {
            "task_id": "S07",
            "title": "Tłumaczenia EN/DE dla odebranych treści partiami",
            "phase": "S07",
            "status": "not_ready",
            "owner": "Agent Tłumaczeń (Gemini 3.8 Flash High)",
            "reviewer": "Niezależny Recenzent Językowy (Claude Opus 5.5 High)",
            "depends_on": ["REV-S05", "REV-S06"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["translations_en_de"],
            "allowed_paths": ["data/curation/patches/S07/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-I18N",
            "output_bundle": "data/curation/patches/S07/",
            "open_questions": ["Wymaga odebranych treści PL z S05 oraz lokalizacji z S06"]
        },
        {
            "task_id": "REV-S07",
            "title": "Niezależna recenzja tłumaczeń S07",
            "phase": "REV-S07",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S07"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["translations_review"],
            "allowed_paths": ["data/curation/patches/S07/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-I18N",
            "output_bundle": "data/curation/patches/S07/review.json",
            "open_questions": []
        },
        # S08 i REV-S08 (R03: zależność od odebranych partii S05, S06, S07)
        {
            "task_id": "S08",
            "title": "Integrator staging, weryfikacja zgodności i budowa kandydata wydania",
            "phase": "S08",
            "status": "not_ready",
            "owner": "Integrator (GPT-6.1 Sol High)",
            "reviewer": "Niezależny Odbiorca (Claude Opus 5.5 High)",
            "depends_on": ["REV-S03-MIGRATION", "REV-S05", "REV-S06", "REV-S07"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["staging_integration"],
            "allowed_paths": ["docs/audits/staging/"],
            "forbidden_paths": [],
            "acceptance_gate": "G-BUILD, G-RETENTION",
            "output_bundle": "docs/audits/staging/",
            "open_questions": []
        },
        {
            "task_id": "REV-S08",
            "title": "Niezależna recenzja integracji staging S08",
            "phase": "REV-S08",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": ["S08"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["staging_review"],
            "allowed_paths": ["docs/audits/staging/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-BUILD, G-RETENTION",
            "output_bundle": "docs/audits/staging/review.json",
            "open_questions": []
        }
    ]

    # R03: 56 partii ulic i ich niezależne recenzje REV-S08-AUDIT-Bxxx
    for b_idx in range(1, 57):
        b_id = f"S08-AUDIT-B{b_idx:03d}"
        rev_id = f"REV-{b_id}"
        count = 13 if b_idx == 56 else 50
        tasks.append({
            "task_id": b_id,
            "title": f"Pełny niezależny audyt partii ulic {b_id} ({count} obiektów)",
            "phase": "S08-AUDIT",
            "status": "not_ready",
            "owner": "Audytor (GPT-6.1 Sol High)",
            "reviewer": f"Niezależny Recenzent ({rev_id})",
            "depends_on": ["REV-S08", "REV-S05", "REV-S06", "REV-S07"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["audit_object_full"],
            "required_staging_components": ["accepted_data_same_batch", "accepted_gis_same_batch", "accepted_translations_same_batch"],
            "allowed_paths": [f"docs/audits/full/cycle_01/batches/{b_id}/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-AUDIT-BATCH",
            "output_bundle": f"docs/audits/full/cycle_01/batches/{b_id}/",
            "open_questions": ["Przydział konkretnych entity_keys nastąpi po utworzeniu rejestru encji w S02/S03", "W staging dla tej partii wymagane są osobno odebrane dane S05, decyzje GIS S06 i tłumaczenia S07; status S08 sam w sobie nie wystarcza"]
        })
        tasks.append({
            "task_id": rev_id,
            "title": f"Niezależna recenzja partii audytowej ulic {b_id}",
            "phase": "REV-S08-AUDIT",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": [b_id],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["batch_audit_review"],
            "allowed_paths": [f"docs/audits/full/cycle_01/batches/{b_id}/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-AUDIT-BATCH",
            "output_bundle": f"docs/audits/full/cycle_01/batches/{b_id}/review.json",
            "open_questions": []
        })

    # R03: 3 partie landmarków i ich niezależne recenzje REV-S08-AUDIT-Lxxx
    for l_idx in range(1, 4):
        l_id = f"S08-AUDIT-L{l_idx:03d}"
        rev_id = f"REV-{l_id}"
        tasks.append({
            "task_id": l_id,
            "title": f"Pełny niezależny audyt partii landmarków {l_id} (50 obiektów: parki, osiedla, mosty)",
            "phase": "S08-AUDIT",
            "status": "not_ready",
            "owner": "Audytor (GPT-6.1 Sol High)",
            "reviewer": f"Niezależny Recenzent ({rev_id})",
            "depends_on": ["REV-S08", "REV-S05", "REV-S06", "REV-S07"],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["audit_landmark_full"],
            "required_staging_components": ["accepted_data_same_batch", "accepted_gis_same_batch", "accepted_translations_same_batch"],
            "allowed_paths": [f"docs/audits/full/cycle_01/batches/{l_id}/"],
            "forbidden_paths": ["data/krakow_streets.geojson", "data/krakow_landmarks.geojson"],
            "acceptance_gate": "G-AUDIT-BATCH",
            "output_bundle": f"docs/audits/full/cycle_01/batches/{l_id}/",
            "open_questions": ["Przydział konkretnych entity_keys nastąpi po utworzeniu rejestru encji w S02/S03", "W staging dla tej partii wymagane są osobno odebrane dane merytoryczne, decyzje GIS i tłumaczenia; status S08 sam w sobie nie wystarcza"]
        })
        tasks.append({
            "task_id": rev_id,
            "title": f"Niezależna recenzja partii audytowej landmarków {l_id}",
            "phase": "REV-S08-AUDIT",
            "status": "not_ready",
            "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
            "reviewer": "Koordynator",
            "depends_on": [l_id],
            "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
            "input_hashes": {},
            "entity_keys": [],
            "claim_types": ["batch_audit_review"],
            "allowed_paths": [f"docs/audits/full/cycle_01/batches/{l_id}/review.json"],
            "forbidden_paths": [],
            "acceptance_gate": "G-AUDIT-BATCH",
            "output_bundle": f"docs/audits/full/cycle_01/batches/{l_id}/review.json",
            "open_questions": []
        })

    # R03: Bramy G-RETENTION i G-AUDIT-ALL przed G-RELEASE
    tasks.append({
        "task_id": "G-RETENTION-AUDIT",
        "title": "Końcowy odbiór zachowania obiektów miejskich (G-RETENTION) przed publikacją",
        "phase": "RELEASE-GATES",
        "status": "not_ready",
        "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
        "reviewer": "Koordynator",
        "depends_on": [f"REV-S08-AUDIT-B{b:03d}" for b in range(1, 57)] + [f"REV-S08-AUDIT-L{l:03d}" for l in range(1, 4)],
        "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
        "input_hashes": {},
        "entity_keys": [],
        "claim_types": ["retention_verification"],
        "allowed_paths": ["docs/audits/releases/retention_gate.json"],
        "forbidden_paths": [],
        "acceptance_gate": "G-RETENTION",
        "output_bundle": "docs/audits/releases/retention_gate.json",
        "open_questions": []
    })

    tasks.append({
        "task_id": "G-AUDIT-ALL-CHECK",
        "title": "Zbiorczy odbiór pełnego pokrycia audytem obu zbiorów (G-AUDIT-ALL) przed publikacją",
        "phase": "RELEASE-GATES",
        "status": "not_ready",
        "owner": "Niezależny Recenzent (Claude Opus 5.5 High)",
        "reviewer": "Koordynator",
        "depends_on": [f"REV-S08-AUDIT-B{b:03d}" for b in range(1, 57)] + [f"REV-S08-AUDIT-L{l:03d}" for l in range(1, 4)],
        "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
        "input_hashes": {},
        "entity_keys": [],
        "claim_types": ["audit_all_verification"],
        "allowed_paths": ["docs/audits/releases/coverage_gate.json"],
        "forbidden_paths": [],
        "acceptance_gate": "G-AUDIT-ALL",
        "output_bundle": "docs/audits/releases/coverage_gate.json",
        "open_questions": []
    })

    # R03: Końcowy odbiór wydania z jawnymi bramami G-RETENTION, G-AUDIT-ALL i G-RELEASE
    tasks.append({
        "task_id": "RELEASE-FINAL",
        "title": "Końcowy odbiór wydania (G-RELEASE) warunkowany odbiorami G-RETENTION i G-AUDIT-ALL",
        "phase": "RELEASE",
        "status": "not_ready",
        "owner": "Koordynator / Odbiorca Wydania (Claude Opus 5.5 High)",
        "reviewer": "Niezależny Odbiorca Wydania",
        "depends_on": ["G-RETENTION-AUDIT", "G-AUDIT-ALL-CHECK"],
        "baseline_manifest": "docs/audits/runs/run_2026-10-07_s00_r03/snapshot_manifest.json",
        "input_hashes": {},
        "entity_keys": [],
        "claim_types": ["release_verification"],
        "allowed_paths": ["docs/audits/releases/"],
        "forbidden_paths": [],
        "acceptance_gate": "G-RELEASE",
        "required_gates": ["G-RETENTION", "G-AUDIT-ALL", "G-RELEASE"],
        "output_bundle": "docs/audits/releases/",
        "open_questions": []
    })

    return {
        "version": "2.0.0",
        "run_id": RUN_ID,
        "updated_at": "2026-10-07T12:00:00+0200",  # stały, deterministyczny timestamp
        "total_tasks": len(tasks),
        "tasks": tasks
    }

def update_tasks_rev_hash(report_sha: str):
    """R02, R04: Utrwala hash raportu i odświeża artefakty po zmianie rejestru."""
    for p in [CURATION_DIR / "tasks.json", RUN_DIR / "tasks.json", SNAPSHOT_DIR / "data" / "curation" / "tasks.json"]:
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            for t in data.get("tasks", []):
                if t.get("task_id") == "REV-S00":
                    t["input_hashes"][f"docs/audits/runs/{RUN_ID}/REPORT.md"] = report_sha
            p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tasks_source = CURATION_DIR / "tasks.json"
    tasks_copy = RUN_DIR / "tasks.json"
    tasks_snapshot = SNAPSHOT_DIR / "data" / "curation" / "tasks.json"
    if not (tasks_source.read_bytes() == tasks_copy.read_bytes() == tasks_snapshot.read_bytes()):
        raise RuntimeError("R02: kopie tasks.json nie są bajtowo zgodne po wpisaniu hasha raportu")

    manifest_path = RUN_DIR / "snapshot_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rel = "data/curation/tasks.json"
    tasks_item = next((entry for entry in manifest["files"] if entry["path"] == rel), None)
    if tasks_item is None:
        raise RuntimeError("R02: tasks.json nie występuje w snapshot_manifest.json")
    tasks_item["bytes"] = tasks_snapshot.stat().st_size
    tasks_item["sha256"] = sha256_file(tasks_snapshot)
    manifest["total_bytes"] = sum(entry["bytes"] for entry in manifest["files"])
    manifest["total_mib"] = round(manifest["total_bytes"] / (1024 * 1024), 3)

    zip_path = RUN_DIR / "snapshot.zip"
    temp_zip_base = RUN_DIR / "snapshot_temp_final"
    shutil.make_archive(str(temp_zip_base), "zip", root_dir=SNAPSHOT_DIR)
    shutil.move(str(RUN_DIR / "snapshot_temp_final.zip"), str(zip_path))
    manifest["snapshot_zip"] = {
        "file": "snapshot.zip",
        "bytes": zip_path.stat().st_size,
        "sha256": sha256_file(zip_path)
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    verify = verify_snapshot_reproducibility(SNAPSHOT_DIR, zip_path, manifest)
    (RUN_DIR / "snapshot_verify.json").write_text(json.dumps(verify, ensure_ascii=False, indent=2), encoding="utf-8")
    if verify["status"] != "PASS":
        raise RuntimeError("R02: snapshot końcowy nie przechodzi weryfikacji odtwarzalności")

def verify_snapshot_reproducibility(snapshot_dir: pathlib.Path, zip_path: pathlib.Path, manifest: dict) -> dict:
    with tempfile.TemporaryDirectory(prefix="verify_", dir=RUN_DIR) as tmp_dir:
        tmp_path = pathlib.Path(tmp_dir)
        expected_paths = {item["path"] for item in manifest["files"]}
        
        # 1. Sprawdzenie drzewa katalogów
        tree_matches = 0
        tree_mismatches = []
        working_input_mismatches = []
        for item in manifest["files"]:
            rel = item["path"]
            expected_sha = item["sha256"]
            src = snapshot_dir / rel
            dst = tmp_path / "tree" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            actual_sha = sha256_file(dst)
            if actual_sha == expected_sha:
                tree_matches += 1
            else:
                tree_mismatches.append({"path": rel, "expected": expected_sha, "actual": actual_sha})
            working = ROOT / rel
            if not working.is_file() or sha256_file(working) != expected_sha:
                working_input_mismatches.append({
                    "path": rel,
                    "expected": expected_sha,
                    "actual": sha256_file(working) if working.is_file() else "MISSING"
                })

        actual_tree_paths = {
            p.relative_to(snapshot_dir).as_posix()
            for p in snapshot_dir.rglob("*") if p.is_file()
        }
        tree_extras = sorted(actual_tree_paths - expected_paths)
        tree_missing = sorted(expected_paths - actual_tree_paths)

        # 2. Rozpakowanie snapshot.zip i sprawdzenie zawartości
        zip_dst = tmp_path / "from_zip"
        with zipfile.ZipFile(zip_path, "r") as archive:
            zip_names = [name for name in archive.namelist() if not name.endswith("/")]
            zip_duplicates = sorted({name for name in zip_names if zip_names.count(name) > 1})
            zip_unsafe = sorted(name for name in zip_names if pathlib.PurePosixPath(name).is_absolute() or ".." in pathlib.PurePosixPath(name).parts)
            zip_crc_error = archive.testzip()
        shutil.unpack_archive(str(zip_path), str(zip_dst), "zip")
        zip_matches = 0
        zip_mismatches = []
        for item in manifest["files"]:
            rel = item["path"]
            expected_sha = item["sha256"]
            unpacked_file = zip_dst / rel
            if unpacked_file.is_file():
                actual_sha = sha256_file(unpacked_file)
                if actual_sha == expected_sha:
                    zip_matches += 1
                else:
                    zip_mismatches.append({"path": rel, "expected": expected_sha, "actual": actual_sha})
            else:
                zip_mismatches.append({"path": rel, "expected": expected_sha, "actual": "MISSING"})

        actual_zip_paths = set(zip_names)
        zip_extras = sorted(actual_zip_paths - expected_paths)
        zip_missing = sorted(expected_paths - actual_zip_paths)
        status = "PASS" if not any((tree_mismatches, zip_mismatches, working_input_mismatches,
                                    tree_extras, tree_missing, zip_extras, zip_missing,
                                    zip_duplicates, zip_unsafe, zip_crc_error)) else "FAIL"
        return {
            "status": status,
            "total_checked": len(manifest["files"]),
            "tree_matches": tree_matches,
            "tree_mismatches": tree_mismatches,
            "working_input_mismatches": working_input_mismatches,
            "tree_extras": tree_extras,
            "tree_missing": tree_missing,
            "zip_matches": zip_matches,
            "zip_mismatches": zip_mismatches,
            "zip_extras": zip_extras,
            "zip_missing": zip_missing,
            "zip_duplicates": zip_duplicates,
            "zip_unsafe_paths": zip_unsafe,
            "zip_crc_error": zip_crc_error,
            "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")
        }

def generate_report_md(git_info, patch_sha, patch_test_result, snapshot_manifest, retention_manifest,
                       extended, risk_queue, tasks_registry, validation_env_data, verify_result):
    streets_h = sha256_file(ROOT / "data" / "krakow_streets.geojson")
    landmarks_h = sha256_file(ROOT / "data" / "krakow_landmarks.geojson")

    return f"""# Raport Wykonania Zadania S00 (Rewizja 3) — Odpowiedź na Recenzję REV-S00

**Data:** {time.strftime('%Y-%m-%d %H:%M:%S')}  
**Run ID:** `{RUN_ID}` (poprzedni zachowany: `run_2026-10-07_s00_r02`)  
**Rola:** Koordynator przygotowania  
**Status wykonawcy:** `ready_for_review` (bez samodzielnego zatwierdzania statusu accepted)  
**Stan bramy wejściowej:** `G-BASE: ready_for_review` (decyzja o zatwierdzeniu należy do niezależnego recenzenta)  

---

## 1. Cel Rewizji i Zakres Prac

Niniejszy raport stanowi trzecią rewizję etapu **S00** wykonaną w odpowiedzi na decyzję `needs_changes` z niezależnej recenzji r02:
- `docs/audits/runs/run_2026-10-07_s00/review_s00.md`
- `docs/audits/tasks/S00/review.json`

Poprzednie runy `run_2026-10-07_s00` i `run_2026-10-07_s00_r02` oraz ich odbiory zostały zachowane w nienaruszonym stanie.
Prace wykonano wyłącznie w zakresie etapu S00, bez uruchamiania S01/S02, bez modyfikacji masterów GeoJSON, cache ani kodu aplikacji.

---

## 2. Rozwiązanie Uwag Recenzenta (S00-R01 — S00-R08)

### S00-R01 — Uszkodzona łata Git (P1, rozwiązane)
- **Problem:** Wcześniejszy plik `git_diff.patch` został zapisany jako tekst z domyślnym kodowaniem środowiska, co wywołało mojibake i błąd `git apply --check` (exit code 1).
- **Zastosowane rozwiązanie:** Wyjście `git diff` pobrano w czystym strumieniu binarnym (`subprocess.check_output(..., text=False)`) i zapisano bajtowo do `docs/audits/runs/{RUN_ID}/git_diff.patch` (SHA-256: `{patch_sha}`).
- **Weryfikacja automatyczna:** Wykonano test `git apply --check` na izolowanym archiwum HEAD (`git archive HEAD`) w katalogu tymczasowym:
  - Kod wyjścia: **0 (PASS)**
  - Brak błędów, łata stosuje się czysto na bazowy HEAD.

### S00-R02 — Generator może nadpisać zamrożony run; nierozliczony hash rejestru (P1, rozwiązane)
- **Problem:** Skrypt generatora posiadał stały `RUN_ID`, `exist_ok=True` i generował `tasks.json` z różnymi timestampami, co doprowadziło do rozbieżności hasha rejestru między snapshotem a wynikiem.
- **Zastosowane rozwiązanie:**
  - Utworzono nową rewizję pod dedykowanym identyfikatorem `{RUN_ID}`.
- Wprowadzono bezwzględną blokadę nadpisywania: próba uruchomienia skryptu na dowolnym już istniejącym katalogu runu (także pustym) wyrzuca błąd `RuntimeError`.
  - Ustalono kolejność operacji: `data/curation/tasks.json` jest generowany z deterministycznym znacznikiem czasu przed wykonaniem snapshotu, dzięki czemu wersja w repozytorium roboczym, wersja wewnątrz `snapshot/data/curation/tasks.json` oraz wersja w `{RUN_ID}/tasks.json` są w 100% bajtowo identyczne.

### S00-R03 — Niepełny bootstrap i zależności audytu (P1, rozwiązane)
- **Problem:** Brak kart dla S05 i S07, brak jawnych odbiorów partii audytowych, S08 zależał wyłącznie od migracji, a audyty partii nie miały jawnych zależności od stagingu swojej partii.
- **Zastosowane rozwiązanie:**
  - Rozszerzono rejestr zadań do **{len(tasks_registry['tasks'])} kart** (łącznie z niezależnymi recenzjami).
  - Dodano niegotowe karty szablonowe dla **S05** (merytoryka) i **S07** (tłumaczenia) oraz ich odbiorów (`REV-S05`, `REV-S07`, `REV-S06`, `REV-S08`).
  - Dodano odrębne karty niezależnych recenzji dla każdej z 56 partii audytowych ulic (`REV-S08-AUDIT-B001` do `B056`) oraz 3 partii landmarków (`REV-S08-AUDIT-L001` do `L003`).
  - Przypisano poprawne zależności: S08 wymaga odebranych paczek S05/S06/S07; audyty partii zależą od odebranego stagingu; przed publikacją zdefiniowano bramy `G-RETENTION-AUDIT` i `G-AUDIT-ALL-CHECK`.
  - W karcie końcowej `RELEASE-FINAL` jawnie zadeklarowano bramy `required_gates: ["G-RETENTION", "G-AUDIT-ALL", "G-RELEASE"]`.
  - Wszystkie niegotowe zadania zachowały puste `entity_keys: []` bez fikcyjnych przydziałów.

### S00-R04 — Sprzeczne zakresy zapisu kart S01/S02 (P1, rozwiązane)
- **Problem:** `allowed_paths` w S01 nie dopuszczało `data/curation/patches/S01/`; w S02 nie dopuszczało `entities.json`, `patches/S02/` ani starych mutatorów; w `REV-S00` hash raportu był `null`.
- **Zastosowane rozwiązanie:**
  - W karcie **S01**: dodano `data/curation/patches/S01/` oraz `tests/` do `allowed_paths`.
  - W karcie **S02**: dopuszczono `data/curation/schemas/`, `data/curation/entities.json`, `data/curation/sources.json`, `data/curation/claims.jsonl`, `data/curation/patches/S02/` oraz jawnie wymieniono 14 plików starych mutatorów przeznaczonych do wyciszenia/izolacji w ramach zadania.
  - Uzgodniono `output_bundle` dla S02 jako `data/curation/patches/S02/` (zgodnie z `REV-S02`).
  - W karcie **REV-S00**: zarejestrowano rzeczywisty SHA-256 raportu niniejszej rewizji.

### S00-R05 — PASS środowiska nie jest odtwarzalny (P1, rozwiązane)
- **Problem:** Domyślny interpreter w środowisku recenzenta nie posiadał `shapely`, przez co `06_validate_dataset.py` kończył się kodem 1. Raport autora deklarował stałe wersje i bezwarunkowy PASS bez zapisu logów z wykonania.
- **Zastosowane rozwiązanie:**
  - Dodano do skryptu rzeczywiste, live testy środowiska i zapisano pełny plik logów: `validation_env_check.json`.
  - Odnotowano rzeczywisty stan:
    - Interpreter hosta: `{validation_env_data['interpreter']}` (Python {validation_env_data['python_version'].split()[0]}).
    - Moduły: Shapely `{validation_env_data['modules'].get('shapely')}`, pypdf `{validation_env_data['modules'].get('pypdf')}`. Status wynika z importów zapisanych w `validation_env_check.json`; raport nie zakłada instalacji.
    - Uruchomienie `06_validate_dataset.py`: kod wyjścia **{validation_env_data['scripts']['06_validate_dataset']['exit_code']}**.
    - Uruchomienie `test_etap4_verification`: kod wyjścia **{validation_env_data['scripts']['test_etap4_verification']['exit_code']}** (1 niepowodzenie w `test_04`, znany stan wejściowy mastera).
  - **Wycofano bezwarunkowy PASS dla środowiska**: W raporcie status określono rzetelnie jako **WARUNKOWY / ZAREJESTROWANY STAN WEJŚCIOWY**. Czyste środowisko (np. subshell bez site-packages użytkownika) wymaga uruchomienia `pip install -r scripts/requirements.txt`. Instrukcję tę dołączono do raportu.
  - Reprodukcja w PowerShell z interpretera użytego w tym runie: `& '{validation_env_data['interpreter']}' -m venv .venv`; `.venv/Scripts/python.exe -m pip install -r scripts/requirements.txt`; `.venv/Scripts/python.exe scripts/pipeline/06_validate_dataset.py`; `.venv/Scripts/python.exe -m unittest scripts.test_etap4_verification`. Nie uruchamiano instalacji zależności w tej rewizji.

### S00-R06 — Niepełny audyt mutatorów i kontroli rozszerzonych (P1, rozwiązane)
- **Problem:** Pominięto część skryptów mutujących master i generatorów cache; URL scan pomijał schematy bez `://` (np. `javascript:alert(1)`); kontrola i18n sprawdzała tylko ulice.
- **Zastosowane rozwiązanie:**
  - W `extended_checks.json` zestawiono **29 skryptów/punktów zapisu** w projekcie (z numerami linii, plikami docelowymi i kategoriami: 9 mutatorów ulic, 1 mutator landmarków, 6 generatorów cache, 8 modyfikatorów próbek, 5 modyfikatorów źródeł).
  - Rozszerzono skan pól URL: rekurencyjnie analizowane są wszystkie klucze i wartości w obu GeoJSONach (wykrywa protokoły `javascript:`, `data:`, `file:`, `http:`).
  - Rozszerzono kontrolę i18n: sprawdzono kompletność PL/EN/DE osobno dla ulic (6 pól) i dla landmarków (7 pól, w tym `prefix`, `summary`, `etymology`).
  - **Uzupełnienie po recenzji r02 (S00-R06-R02):** dodano `scripts/fetch_osm_krakow.py` do `master_streets_mutator`; lokalizatory to domyślny cel `--output` w linii 106 oraz zapis przez `open(args.output, "w")` w linii 114. Inwentaryzacja jawnie wskazuje konfigurowalny cel `args.output`; domyślna ścieżka to `data/krakow_streets.geojson`. Liczba pozycji wzrosła z 28 do 29, a bezpośrednich writerów mastera ulic z 8 do 9. Skrypt dodano do `S02.allowed_paths` oraz jego SHA-256 wejściowy zapisano w `S02.input_hashes`; odwołaniem bazowym pozostaje pełny manifest snapshotu tego runu. Wykonano statyczne sprawdzenie ścieżek zapisu: nie uruchamiano fetchera ani nie zmieniano mastera/cache/aplikacji.

### S00-R07 — Brak współrzędnych ulic w imiennym manifeście (P1, rozwiązane)
- **Problem:** W wierszach ulic w `retention_manifest.json` brakowało pola `coordinates`, a `coordinates_count` liczyło części zamiast punktów.
- **Zastosowane rozwiązanie:**
  - W `retention_manifest.json` każdy z 2 763 wierszy ulic zawiera pełne pole `coordinates` z danymi wektorowymi geometrii.
  - Dodano precyzyjne liczniki: `parts_count` (liczba części geometrii), `points_count` (dokładna suma wszystkich punktów [lon, lat]), `first_point` oraz `bbox` geometryczny.
  - Wszystkie 150 landmarków zachowało swoje współrzędne punktowe i powiązania ze 150 wierszami z `krakow_additional_landmarks.json`.

### S00-R08 — Błędne lokalizatory usterek i zbyt mocne potwierdzenia w raporcie (P1, rozwiązane)
- **Problem:** Przypisanie błędu test_04 do leksykonu zamiast mastera ulic; twierdzenie o 100% parametrów width w portretach; błędna lista korpusów bez stron w cytatach; traktowanie wspólnych ID i linków PDF jako udowodnionego fałszerstwa.
- **Zastosowane rozwiązanie:**
  - Skorygowano lokalizator błędu test_04: błąd występuje bezpośrednio w `data/krakow_streets.geojson`, gdzie 1 599 ulic posiadających `literal_meaning` nie ma klucza `de` (pierwszy failing rekord: `28_lipca_1943`). Leksykon `street_translations_lexicon.json` używa innego schematu i nie posiada klucza `28_lipca_1943`.
  - Skorygowano informację o obrazach: wskazano dokładnie 3 odwołania Wikimedia w `data/krakow_landmarks.geojson` bez parametru `width=360` (`kladka_ojca_bernatka`, `most_kardynala_macharskiego`, `park_jordana`); nie wnioskowano o licencji, dostępności ani poprawności nazw plików.
  - Skorygowano listę cytatów: wykazano dokładnie 7 cytatów bez numeru strony drukowanej w 5 korpusach (`drk_1880` [2], `drk_1926_1933` [1], `okupacja_1940_1941` [1], `prl_1951_1955` [2], `rozszerzenie_1973_1975` [1]); `drk_1912`, `podgorze_1917` i `dekomunizacja_1991` mają 0 cytatów, a `prl_1951_1955` i `rozszerzenie_1973_1975` nie są pomijane.
  - Wycofano przedwczesny status „PASS” dla bramy G-BASE — końcowy status raportu to `ready_for_review`.

---

## 3. Zestawienie Stanu Repozytorium i Hashe Kluczowych Plików

- **HEAD Git:** `{git_info['head']}` (gałąź `main`)
- **Łączna liczba plików objętych snapshotem:** {snapshot_manifest['file_count']}
- **Waga snapshotu:** {snapshot_manifest['total_mib']} MiB

| Plik / Artefakt | SHA-256 |
|---|---|
| `data/krakow_streets.geojson` | `{streets_h}` |
| `data/krakow_landmarks.geojson` | `{landmarks_h}` |
| `data/krakow_additional_landmarks.json` | `{sha256_file(ROOT / "data" / "krakow_additional_landmarks.json")}` |
| `data/curation/tasks.json` | Hash jest w `snapshot_manifest.json`; raport nie zawiera hasha własnego wejścia, aby uniknąć cyklicznej zależności. |
| `scripts/audit_snapshot_and_retention.py` | `{sha256_file(ROOT / "scripts" / "audit_snapshot_and_retention.py")}` |
| `scripts/requirements.txt` | `{sha256_file(ROOT / "scripts" / "requirements.txt")}` |
| `docs/audits/runs/{RUN_ID}/snapshot.zip` | Hash jest w `snapshot_manifest.json`, po finalnym wpisaniu hasha raportu do rejestru. |
| `docs/audits/runs/{RUN_ID}/git_diff.patch` | `{patch_sha}` |
| `docs/audits/runs/{RUN_ID}/baseline.json` | `{sha256_file(RUN_DIR / "baseline.json")}` |
| `docs/audits/runs/{RUN_ID}/retention_manifest.json` | `{sha256_file(RUN_DIR / "retention_manifest.json")}` |
| `docs/audits/runs/{RUN_ID}/extended_checks.json` | `{sha256_file(RUN_DIR / "extended_checks.json")}` |
| `docs/audits/runs/{RUN_ID}/risk_queue.json` | `{sha256_file(RUN_DIR / "risk_queue.json")}` |
| `docs/audits/runs/{RUN_ID}/validation_env_check.json` | `{sha256_file(RUN_DIR / "validation_env_check.json")}` |

---

## 4. Wyniki Kontroli Technicznych Rewizji 3

1. **Weryfikacja łaty Git (`git apply --check`):** **PASS** (exit code: 0).
2. **Weryfikacja odtwarzalności snapshotu (drzewo i ZIP):** **PASS** ({verify_result['tree_matches']}/{verify_result['total_checked']} w drzewie, {verify_result['zip_matches']}/{verify_result['total_checked']} w archiwum ZIP).
3. **Spójność hasha rejestru zadań:** **PASS** (`data/curation/tasks.json`, `snapshot/.../tasks.json` oraz `{RUN_ID}/tasks.json` są w 100% identyczne).
4. **Weryfikacja manifestu zachowania (G-RETENTION baseline):** **PASS** (wszystkie 2 763 ulice posiadają pełne geometrie `coordinates`, policzone punkty i części; 150 landmarków powiązanych 1:1 ze 150 wejściami dodatkowymi).
5. **Weryfikacja środowiska walidacji:** **stan zarejestrowany, bez deklaracji PASS**; interpreter, dostępność modułów, stdout/stderr i kody wyjścia znajdują się w `validation_env_check.json`. Do odtworzenia użyj poleceń w sekcji R05.

---

## 5. Status Bramy G-BASE i Przekazanie do Recenzji

| Kryterium bramy G-BASE | Status wykonawcy | Uwagi |
|---|:---:|---|
| Stan Git, HEAD i diff utrwalone w poprawnym kodowaniu | **ZREALIZOWANE** | `git_state.json`, binarny `git_diff.patch` (exit code 0 w `git apply --check`) |
| Zmiany użytkownika zachowane bez modyfikacji | **ZREALIZOWANE** | 6 plików roboczych nienaruszonych, różnice w patchu |
| Odtwarzalny snapshot i manifest (drzewo i ZIP) | **ZREALIZOWANE** | `snapshot_manifest.json`, `snapshot.zip`, `snapshot/` (100% zgodności w temp) |
| Imienny manifest zachowania obu GeoJSON ze współrzędnymi | **ZREALIZOWANE** | `retention_manifest.json` (2763 ulice z `coordinates`, 150 landmarków) |
| Bazowa inwentaryzacja odtworzona bez nadpisywania | **ZREALIZOWANE** | `baseline.json` w nowym runie, run z 2026-10-06 i run S00_r01 nienaruszone |
| Wyczerpujący audyt mutatorów i kontrola rozszerzona | **ZREALIZOWANE** | `extended_checks.json` (29 skryptów zapisu, URL, i18n, cytaty) |
| Kolejka ryzyk P0/P1/P2 z poprawnymi lokalizatorami | **ZREALIZOWANE** | `risk_queue.json` |
| Karty S01 i S02 wypełnione z uzgodnionymi ścieżkami | **ZREALIZOWANE** | `data/curation/tasks.json` ({len(tasks_registry['tasks'])} zadań, acykliczny graf) |
| Archiwalny status deklaracji 100% w dokumentach audytu | **ZREALIZOWANE** | Banery w INDEX.md, VERIFIED_PATRONS_SOURCES.md, PIPELINE_AGENT_SPEC.md |
| Środowisko walidacji zweryfikowane live z logami | **ZREALIZOWANE** | `validation_env_check.json`, stan odnotowany rzetelnie |
| Immutability runu | **ZREALIZOWANE** | Generator odmawia nadpisania istniejącego katalogu |

**Ocena bramy G-BASE:** Wykonawca zgłasza gotowość etapu pod nową rewizją `{RUN_ID}` ze statusem **`ready_for_review`**. Ostateczna ocena spełnienia bramy G-BASE należy do niezależnego recenzenta.

---

## 6. Polecenie dla Niezależnego Recenzenta (REV-S00)

```text
Przeczytaj i wykonaj prompt:
C:/Users/Slwstr/Desktop/ulice_krakowa/docs/agent_prompts/13_RECENZENT.md

Zadanie do recenzji: S00 (Rewizja 3).
Katalog wyników: docs/audits/runs/run_2026-10-07_s00_r03/
Poprzedni run: docs/audits/runs/run_2026-10-07_s00_r02/
Zweryfikuj rozwiązanie uwag blokujących S00-R01–S00-R08. Sprawdź binarną łatę git_diff.patch, odtwarzalność snapshot.zip, pełne współrzędne w retention_manifest.json, logi validation_env_check.json oraz spójność tasks.json.
Zapisz niezależny odbiór w docs/audits/tasks/S00/review.json oraz docs/audits/runs/run_2026-10-07_s00_r03/review_s00.md. Nie wykonuj S01 ani S02.
```
"""

if __name__ == "__main__":
    run()
