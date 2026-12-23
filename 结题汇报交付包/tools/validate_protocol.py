#!/usr/bin/env python3
"""Validate the 《研究口径 v1》 skeleton and its frozen/working manifests.

This is a structural check only; it does not judge the meaning of real data.
It uses the Python standard library so it can run before the analysis
environment is installed.

Checks:
  1. every schemas/*.schema.json parses and has the expected top-level shape;
  2. required fields and x-primary-key fields exist and primary keys are required;
  3. schema enums equal the corresponding codebook values;
  4. the frozen sampling_log.csv template is header-only and matches the schema;
  5. the working data/sampling_log.csv exists and its header matches the schema;
  6. codebook/color_names.csv columns equal the color_names schema properties;
  7. codebook code columns are unique;
  8. protocol_manifest.json hashes match and it contains no data/ files;
  9. data/manifest.json hashes match and its protocol_version matches config.

Usage: python3 tools/validate_protocol.py
Exit code 0 = all checks pass.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
CODEBOOK_DIR = ROOT / "codebook"

# (codebook file, code column, schema file, schema field)
ENUM_CHECKS = [
    ("literature_evidence_levels.csv", "code", "literature_evidence.schema.json", "evidence_level"),
    ("case_name_evidence_levels.csv", "code", "case_name_evidence.schema.json", "evidence_level"),
    ("context_senses.csv", "code", "literature_evidence.schema.json", "context_sense"),
    ("context_senses.csv", "code", "case_name_evidence.schema.json", "context_sense"),
    ("position_codes.csv", "position_code", "rois.schema.json", "position_code"),
    ("position_codes.csv", "position_code", "design_tokens.schema.json", "position_code"),
    ("design_roles.csv", "code", "rois.schema.json", "design_role"),
    ("design_roles.csv", "code", "design_tokens.schema.json", "design_role"),
    ("discourse_codes.csv", "code", "case_discourse_codes.schema.json", "code"),
    ("material_process.csv", "code", "cases.schema.json", "material_process_code"),
    ("photo_types.csv", "code", "images.schema.json", "photo_type"),
    ("palette_types.csv", "code", "palette_assessments.schema.json", "palette_type"),
    ("exclusion_reasons.csv", "code", "cases.schema.json", "exclusion_reason_code"),
    ("exclusion_reasons.csv", "code", "sampling_log.schema.json", "exclusion_reason_code"),
    ("reference_types.csv", "code", "reference_colors.schema.json", "reference_type"),
]


def read_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def read_protocol_version():
    """Read the top-level protocol.version value from config.yaml (no PyYAML)."""
    lines = (ROOT / "config.yaml").read_text(encoding="utf-8").splitlines()
    in_protocol = False
    for line in lines:
        if not in_protocol:
            if line.strip() == "protocol:" and not line.startswith((" ", "\t")):
                in_protocol = True
            continue
        if line and not line.startswith((" ", "\t")):
            break
        match = re.match(r'^\s+version:\s*["\']?([^"\'\s]+)', line)
        if match:
            return match.group(1)
    return None


def fail(errors, message):
    errors.append(message)


def main() -> int:
    errors = []

    schema_files = sorted(SCHEMA_DIR.glob("*.schema.json"))
    if not schema_files:
        print("ERROR: no schema files found", file=sys.stderr)
        return 1

    schemas = {}
    for path in schema_files:
        try:
            schema = read_json(path)
        except Exception as exc:  # noqa: BLE001
            fail(errors, f"{path.name}: JSON parse failed: {exc}")
            continue
        schemas[path.name] = schema

        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(errors, f"{path.name}: unexpected $schema")
        if schema.get("type") != "object":
            fail(errors, f"{path.name}: type must be object")
        if schema.get("additionalProperties") is not False:
            fail(errors, f"{path.name}: additionalProperties must be false")
        if not schema.get("x-primary-key"):
            fail(errors, f"{path.name}: missing x-primary-key")

        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in props:
                fail(errors, f"{path.name}: required field not in properties: {key}")
        for key in schema.get("x-primary-key", []):
            if key not in props:
                fail(errors, f"{path.name}: primary key not in properties: {key}")
            if key not in schema.get("required", []):
                fail(errors, f"{path.name}: primary key is not required: {key}")

        if schema.get("x-table") != path.name[: -len(".schema.json")]:
            fail(errors, f"{path.name}: x-table does not match filename")

    # Enum / codebook consistency
    for cb_name, code_col, schema_name, field in ENUM_CHECKS:
        cb_path = CODEBOOK_DIR / cb_name
        if cb_path not in {p for p in CODEBOOK_DIR.glob("*.csv")}:
            fail(errors, f"missing codebook: {cb_name}")
            continue
        rows = read_csv(cb_path)
        if not rows:
            fail(errors, f"{cb_name}: empty")
            continue
        if code_col not in rows[0]:
            fail(errors, f"{cb_name}: missing code column {code_col}")
            continue
        codes = [row[code_col] for row in rows]
        if len(codes) != len(set(codes)):
            fail(errors, f"{cb_name}: duplicate values in {code_col}")
        schema = schemas.get(schema_name)
        if not schema:
            fail(errors, f"missing schema: {schema_name}")
            continue
        enum = schema.get("properties", {}).get(field, {}).get("enum")
        if enum is None:
            fail(errors, f"{schema_name}: {field} has no enum")
            continue
        if set(codes) != set(enum):
            fail(
                errors,
                f"enum mismatch {schema_name}:{field} <-> {cb_name}: "
                f"only_codebook={sorted(set(codes) - set(enum))}, "
                f"only_schema={sorted(set(enum) - set(codes))}",
            )

    # Frozen template and working sampling log: header vs schema properties
    log_schema = schemas.get("sampling_log.schema.json", {})
    expected_log_header = set(log_schema.get("properties", {}))

    def read_log(path: Path, label: str):
        if not path.is_file():
            fail(errors, f"{label} not found: {path.relative_to(ROOT)}")
            return None
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh))
        if not rows:
            fail(errors, f"{label} is empty")
            return None
        if set(rows[0]) != expected_log_header:
            fail(
                errors,
                f"{label} header mismatch: "
                f"extra={sorted(set(rows[0]) - expected_log_header)}, "
                f"missing={sorted(expected_log_header - set(rows[0]))}",
            )
        return rows

    template_rows = read_log(ROOT / "sampling_log.csv", "frozen sampling_log.csv template")
    if template_rows and any(any(cell.strip() for cell in row) for row in template_rows[1:]):
        fail(errors, "frozen sampling_log.csv template must contain no data rows")
    actual_rows = read_log(ROOT / "data" / "sampling_log.csv", "data/sampling_log.csv")
    actual_data_rows = max(0, len(actual_rows) - 1) if actual_rows else 0

    cn_rows = read_csv(CODEBOOK_DIR / "color_names.csv")
    cn_schema = schemas.get("color_names.schema.json", {})
    if cn_rows and set(cn_rows[0]) != set(cn_schema.get("properties", {})):
        fail(
            errors,
            "color_names.csv columns mismatch: "
            f"extra={sorted(set(cn_rows[0]) - set(cn_schema.get('properties', {})))}, "
            f"missing={sorted(set(cn_schema.get('properties', {})) - set(cn_rows[0]))}",
        )

    protocol_version = read_protocol_version()
    if protocol_version is None:
        fail(errors, "cannot read protocol.version from config.yaml")

    manifest_path = ROOT / "protocol_manifest.json"
    manifest_checked = 0
    if manifest_path.exists():
        manifest = read_json(manifest_path)
        if manifest.get("protocol", {}).get("version") != protocol_version:
            fail(errors, "protocol_manifest.json version does not match config.yaml")
        for item in manifest.get("files", []):
            if item["path"].startswith("data/"):
                fail(errors, f"protocol manifest must not contain data files: {item['path']}")
            target = ROOT / item["path"]
            if not target.is_file():
                fail(errors, f"manifest file missing: {item['path']}")
                continue
            actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
            if actual_hash != item.get("sha256"):
                fail(errors, f"manifest hash mismatch: {item['path']}")
            manifest_checked += 1
    else:
        fail(errors, "protocol_manifest.json not found")

    data_manifest_path = ROOT / "data" / "manifest.json"
    data_manifest_checked = 0
    if data_manifest_path.exists():
        data_manifest = read_json(data_manifest_path)
        if data_manifest.get("protocol_version") != protocol_version:
            fail(errors, "data/manifest.json protocol_version does not match config.yaml")
        listed = {item["path"] for item in data_manifest.get("files", [])}
        if "data/sampling_log.csv" not in listed:
            fail(errors, "data/manifest.json does not list data/sampling_log.csv")
        for item in data_manifest.get("files", []):
            if not item["path"].startswith("data/"):
                fail(errors, f"data manifest contains a non-data path: {item['path']}")
            target = ROOT / item["path"]
            if not target.is_file():
                fail(errors, f"data manifest file missing: {item['path']}")
                continue
            actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
            if actual_hash != item.get("sha256"):
                fail(errors, f"data manifest hash mismatch: {item['path']}")
            data_manifest_checked += 1
    else:
        fail(errors, "data/manifest.json not found")

    if errors:
        print(f"FAILED: {len(errors)} issue(s)")
        for error in errors:
            print(" -", error)
        return 1

    print(f"OK: {len(schema_files)} schemas parsed and structurally checked")
    print(f"OK: {len(ENUM_CHECKS)} schema-enum <-> codebook checks passed")
    print("OK: frozen sampling_log.csv template is header-only and matches schema")
    print(
        "OK: data/sampling_log.csv header matches schema "
        f"({actual_data_rows} data row(s))"
    )
    print("OK: color_names.csv columns match color_names schema")
    print("OK: codebook code columns are unique")
    if manifest_checked:
        print(f"OK: protocol_manifest.json hashes match ({manifest_checked} files)")
    if data_manifest_checked:
        print(f"OK: data/manifest.json hashes match ({data_manifest_checked} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
