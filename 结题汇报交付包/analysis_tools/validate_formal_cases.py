#!/usr/bin/env python3
"""Validate the formal-case tables in data/formal_cases/ against the schemas.

Read-only. Run with a Python that has jsonschema and Pillow installed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
FC = ROOT / "data" / "formal_cases"
TABLES = [
    "sources", "cases", "case_name_evidence", "images", "case_images",
    "rois", "roi_variants", "analysis_runs", "clusters", "case_color_metrics",
]


def load_csv(name):
    with (FC / f"{name}.csv").open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def coerce(value, schema):
    if value is None or value == "":
        return None
    t = schema.get("type")
    if t == "integer":
        return int(value)
    if t == "number":
        return float(value)
    if t == "boolean":
        return value.strip().lower() == "true"
    if t == "object":
        return json.loads(value)
    return value


def main():
    tables = {name: load_csv(name) for name in TABLES}
    errors = []
    for name, rows in tables.items():
        schema = json.loads((ROOT / "schemas" / f"{name}.schema.json").read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        for i, row in enumerate(rows, 2):
            obj = {}
            for k, spec in schema["properties"].items():
                raw = row.get(k, "")
                if raw == "":
                    continue
                try:
                    obj[k] = coerce(raw, spec)
                except Exception as e:
                    errors.append(f"{name}:{i}: {k}: {e}")
                    continue
            for err in validator.iter_errors(obj):
                errors.append(f"{name}:{i}: {err.message}")
    # referential integrity and explicit inclusion checks
    ids = lambda name, key: {r[key] for r in tables[name]}
    for row in tables["cases"]:
        if row["inclusion_status"] != "included":
            errors.append(f"case not included: {row['case_id']}")
        if row["color_name_id"] not in {f"CN{i:02d}" for i in range(1, 7)}:
            errors.append(f"bad color: {row['case_id']}")
    for row in tables["case_name_evidence"]:
        if row["evidence_level"] != "explicit_product_text" or row["context_sense"] != "color":
            errors.append(f"bad evidence: {row['evidence_id']}")
    for row in tables["rois"]:
        if row["mask_sha256"] != hashlib.sha256((ROOT / row["mask_path"]).read_bytes()).hexdigest():
            errors.append(f"mask hash: {row['roi_id']}")
        with Image.open(ROOT / row["mask_path"]) as m:
            if m.size != (int(next(r["width_px"] for r in tables["images"] if r["image_id"] == row["image_id"])),
                          int(next(r["height_px"] for r in tables["images"] if r["image_id"] == row["image_id"]))):
                errors.append(f"mask size: {row['roi_id']}")
    for row in tables["images"]:
        if row["sha256"] != hashlib.sha256((ROOT / row["file_path"]).read_bytes()).hexdigest():
            errors.append(f"image hash: {row['image_id']}")
    for row in tables["sources"]:
        if row["snapshot_sha256"] != hashlib.sha256((ROOT / row["snapshot_path"]).read_bytes()).hexdigest():
            errors.append(f"snapshot hash: {row['source_id']}")
    for row in tables["case_name_evidence"]:
        if row["snapshot_sha256"] != hashlib.sha256((ROOT / row["snapshot_path"]).read_bytes()).hexdigest():
            errors.append(f"evidence snapshot hash: {row['evidence_id']}")
    # cluster checks
    by_rv = {}
    for row in tables["clusters"]:
        by_rv.setdefault(row["roi_variant_id"], []).append(row)
    for rv, rows in by_rv.items():
        if len(rows) != 5:
            errors.append(f"cluster count {rv}: {len(rows)}")
        if sorted(int(r["rank"]) for r in rows) != [1, 2, 3, 4, 5]:
            errors.append(f"cluster ranks {rv}")
        total = sum(float(r["proportion"]) for r in rows)
        if abs(total - 1.0) > 1e-6:
            errors.append(f"proportion sum {rv}: {total}")
        if [r for r in rows if r["is_primary"] == "true"] != [next(r for r in rows if r["rank"] == "1")]:
            errors.append(f"primary cluster {rv}")
    for row in tables["case_color_metrics"]:
        if row["reference_available"] != "false":
            errors.append(f"reference should be unavailable: {row['metric_id']}")
        if row["primary_proportion"] != next(r["proportion"] for r in tables["clusters"] if r["cluster_id"] == row["primary_cluster_id"]):
            errors.append(f"metric proportion: {row['metric_id']}")
    counts = {}
    for r in tables["cases"]:
        counts[r["sampling_tier"]] = counts.get(r["sampling_tier"], 0) + 1
    print("formal tables:", {k: len(v) for k, v in tables.items()})
    print("cases by tier:", counts)
    if errors:
        print("ERRORS:")
        for e in errors[:50]:
            print(" -", e)
        return 1
    print("OK: formal case tables pass schema, hash, and referential checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
