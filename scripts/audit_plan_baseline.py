"""Read-only inventory for the sanitation plan review; standard library only."""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=pathlib.Path, help="Optional inventory JSON under docs/audits; source datasets are never modified")
args = parser.parse_args()
if args.output:
    args.output = args.output.resolve()
    if not args.output.is_relative_to((ROOT / "docs" / "audits").resolve()):
        parser.error("--output must be inside this project's docs/audits directory")

def read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))

def localized(value):
    return value.get("pl", "") if isinstance(value, dict) else str(value or "")

def inventory(rel):
    raw = (ROOT / rel).read_bytes()
    features = json.loads(raw)["features"]
    counts = collections.Counter()
    ids = collections.defaultdict(list)
    names = collections.defaultdict(list)
    examples = collections.defaultdict(list)
    for feature in features:
        p = feature.get("properties", {})
        gid = p.get("id")
        name = localized(p.get("full_name")) or localized(p.get("name"))
        ids[gid].append(name)
        names[localized(p.get("name"))].append(gid)
        counts["records"] += 1
        if gid is None or gid == "":
            counts["missing_id"] += 1
        def flag(key):
            counts[key] += 1
            if len(examples[key]) < 5:
                examples[key].append({"id": gid, "name": name})
        if p.get("year") is None:
            flag("null_year")
        if localized(p.get("district")) == "Kraków":
            flag("generic_district")
        if isinstance(p.get("length_meters"), (int, float)) and p["length_meters"] < 15:
            flag("length_under_15m_candidate")
        patron = p.get("patron")
        if isinstance(patron, dict):
            counts["patrons"] += 1
            if p.get("year") is not None and patron.get("birth_year") is not None and str(p["year"]) == str(patron["birth_year"]):
                flag("year_equals_birth_year_candidate")
            if any("http" in str(patron.get(k, "")) for k in ("birth_year", "death_year")):
                flag("url_in_patron_date")
            if localized(patron.get("role")) in ("Postać historyczna / patron", "Patron ulicy", ""):
                flag("stub_patron_role")
            if patron.get("image"):
                counts["portraits"] += 1
        src = p.get("source")
        if isinstance(src, dict):
            url = src.get("url", "")
            parts = urlsplit(url)
            if parts.scheme in ("http", "https") and parts.path in ("", "/") and not parts.query and not parts.fragment:
                flag("source_homepage")
            if "Supranowicz" in src.get("name", "") or src.get("label") == "RCIN PAN":
                counts["supranowicz_source"] += 1
                if re.search(r"(?:s\.|str\.|strona)\s*\d+", src.get("name", "") + " " + localized(p.get("etymology"))):
                    counts["supranowicz_page_in_name_or_text"] += 1
        else:
            flag("source_not_object")
        if isinstance(p.get("resolution"), dict) and p["resolution"].get("has_resolution"):
            counts["has_resolution"] += 1
        etym = p.get("etymology")
        for lang in ("pl", "en", "de"):
            if not isinstance(etym, dict) or not etym.get(lang):
                flag("missing_etymology_" + lang)
        for lang, markers in (("en", ("Historical street. Located in Kraków.", "Street name meaning:")), ("de", ("Historische Straße. Gelegen in Krakau.", "Gelegen in Krakau."))):
            text = etym.get(lang, "") if isinstance(etym, dict) else ""
            if any(marker in text for marker in markers):
                flag("boilerplate_" + lang)
    duplicates = {str(k): v for k, v in ids.items() if len(v) > 1}
    return {"file": rel, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "MiB": round(len(raw) / 1024 ** 2, 3), "counts": dict(counts), "duplicate_ids": duplicates, "duplicate_names": {k: v for k, v in names.items() if len(v) > 1}, "examples": dict(examples)}, set(ids)

streets, street_ids = inventory("data/krakow_streets.geojson")
landmarks, landmark_ids = inventory("data/krakow_landmarks.geojson")
corpus = []
for entry in read("data/sources/catalog.json"):
    source = read(entry["file"])
    meta = source.get("metadata", {})
    items = source.get("streets", [])
    corpus.append({"id": entry["id"], "file": entry["file"], "sha256": hashlib.sha256((ROOT / entry["file"]).read_bytes()).hexdigest(), "catalog_count": entry.get("streets_count"), "actual_count": len(items), "pdf_url": meta.get("pdf_url"), "quotes": sum(bool(x.get("quote")) for x in source.get("debates", [])), "quotes_with_page_printed": sum(bool(x.get("quote")) and bool(x.get("page_printed")) for x in source.get("debates", [])), "dangling_geojson_ids": [{"id": x.get("id"), "geojson_id": x.get("geojson_id")} for x in items if x.get("geojson_id") and x["geojson_id"] not in street_ids | landmark_ids]})
bip = read("data/cache_bip_full.json")
result = {"scope": "Local structural signals; these are not historical verification results. Marker counts are review candidates, not proven errors.", "streets": streets, "landmarks": landmarks, "cross_dataset_id_overlap": sorted(street_ids & landmark_ids), "source_corpus": corpus, "bip_cache": {"records": len(bip), "with_street": sum(bool(x.get("street")) for x in bip), "with_street_key": sum(bool(x.get("street_key")) for x in bip), "with_justification": sum(bool(x.get("justification_excerpt") or x.get("official_justification")) for x in bip)}}
serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
if args.output:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(serialized, encoding="utf-8")
    print(f"Saved inventory: {args.output}")
else:
    print(serialized, end="")
