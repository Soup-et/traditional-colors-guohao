#!/usr/bin/env python3
"""Read-only, row-level validation for data/sampling_log.csv.

Uses only the Python standard library. Checks:
  * CSV header matches schemas/sampling_log.schema.json;
  * every row satisfies the schema constraints used by that file
    (required, type, enum, pattern, format, minimum);
  * log_id and search_id are unique;
  * event-specific required fields are present;
  * excluded decisions have an exclusion_reason_code;
  * included decisions have an evidence_level;
  * logged_at is non-decreasing (warning only);
  * data/manifest.json has the current SHA-256 for the log.

It never edits the log or the manifest.

Usage:
    python analysis_tools/validate_data.py
    python analysis_tools/validate_data.py --no-manifest
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "data" / "sampling_log.csv"
SCHEMA_PATH = ROOT / "schemas" / "sampling_log.schema.json"
DATA_MANIFEST = ROOT / "data" / "manifest.json"

EVENT_REQUIRED = {
    "search_run": ["search_id", "platform", "keyword", "category", "color_name_id"],
    "candidate_screened": ["candidate_title", "candidate_url", "decision"],
    "gap_recorded": ["category", "color_name_id", "notes"],
}


def blank(value) -> bool:
    return value is None or str(value).strip() == ""


def valid_datetime(value: str) -> bool:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def valid_uri(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_value(value, spec):
    """Return a list of error strings for one already-coerced value."""
    errors = []
    expected = spec.get("type")
    if expected == "string" and not isinstance(value, str):
        errors.append("expected string")
    elif expected == "integer" and not isinstance(value, int):
        errors.append("expected integer")
    elif expected == "number" and not isinstance(value, (int, float)):
        errors.append("expected number")
    elif expected == "boolean" and not isinstance(value, bool):
        errors.append("expected boolean")
    elif expected not in {"string", "integer", "number", "boolean", None}:
        errors.append(f"unsupported schema type: {expected}")

    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"not in enum {spec['enum']}")
    if isinstance(value, str) and "pattern" in spec:
        if re.search(spec["pattern"], value) is None:
            errors.append(f"does not match {spec['pattern']}")
    if isinstance(value, str) and spec.get("format") == "date-time":
        if not valid_datetime(value):
            errors.append("invalid date-time")
    if isinstance(value, str) and spec.get("format") == "uri":
        if not valid_uri(value):
            errors.append("invalid uri")
    if isinstance(value, (int, float)) and "minimum" in spec and value < spec["minimum"]:
        errors.append(f"below minimum {spec['minimum']}")
    if isinstance(value, (int, float)) and "maximum" in spec and value > spec["maximum"]:
        errors.append(f"above maximum {spec['maximum']}")
    return errors


def coerce(raw: str, spec):
    """Convert one CSV string to the schema's primitive type."""
    expected = spec.get("type")
    if expected == "integer":
        return int(raw)
    if expected == "number":
        return float(raw)
    if expected == "boolean":
        return raw.strip().lower() == "true"
    return raw


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    parser.add_argument("--no-manifest", action="store_true")
    args = parser.parse_args()

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    props = schema["properties"]
    required = set(schema.get("required", []))

    errors = []
    warnings = []

    with args.log.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        rows = list(reader)

    if set(header) != set(props):
        errors.append(
            "header mismatch: "
            f"extra={sorted(set(header) - set(props))}, "
            f"missing={sorted(set(props) - set(header))}"
        )

    # Row-level schema validation.
    for line_no, row in enumerate(rows, start=2):
        log_id = row.get("log_id", "") or f"<row {line_no}>"
        for field in required:
            if blank(row.get(field)):
                errors.append(f"line {line_no} {log_id}: required field missing: {field}")
        for field, spec in props.items():
            raw = row.get(field)
            if blank(raw):
                continue
            try:
                value = coerce(raw, spec)
            except (ValueError, TypeError):
                errors.append(f"line {line_no} {log_id}: {field}: cannot convert {raw!r}")
                continue
            for problem in validate_value(value, spec):
                errors.append(f"line {line_no} {log_id}: {field}: {problem}")

    # ID uniqueness.
    log_ids = [r.get("log_id", "") for r in rows]
    for value, count in Counter(log_ids).items():
        if value and count > 1:
            errors.append(f"duplicate log_id: {value} ({count} rows)")

    search_groups = defaultdict(list)
    for row in rows:
        sid = (row.get("search_id") or "").strip()
        if sid:
            search_groups[sid].append(row.get("log_id", ""))
    for sid, group in search_groups.items():
        if len(group) > 1:
            errors.append(f"duplicate search_id: {sid} ({', '.join(group)})")

    # Event-specific and cross-field checks.
    for line_no, row in enumerate(rows, start=2):
        log_id = row.get("log_id", "") or f"<row {line_no}>"
        event = row.get("event_type", "")
        for field in EVENT_REQUIRED.get(event, []):
            if blank(row.get(field)):
                errors.append(f"line {line_no} {log_id}: {event} requires {field}")

        decision = (row.get("decision") or "").strip()
        reason = (row.get("exclusion_reason_code") or "").strip()
        evidence = (row.get("evidence_level") or "").strip()
        if decision == "excluded" and not reason:
            errors.append(f"line {line_no} {log_id}: excluded decision requires exclusion_reason_code")
        if decision == "included" and not evidence:
            errors.append(f"line {line_no} {log_id}: included decision requires evidence_level")
        if decision and decision != "excluded" and reason:
            warnings.append(f"line {line_no} {log_id}: exclusion_reason_code set while decision={decision}")
        if event != "search_run" and (row.get("search_id") or "").strip():
            if row["search_id"] not in search_groups:
                warnings.append(f"line {line_no} {log_id}: search_id not found in search_run rows")

    # Timestamp order (warning only: backfilled logs may legitimately be out of order).
    parsed_times = []
    for row in rows:
        value = row.get("logged_at", "")
        if value and valid_datetime(value):
            parsed_times.append(datetime.fromisoformat(value.replace("Z", "+00:00")))
    if any(a > b for a, b in zip(parsed_times, parsed_times[1:])):
        warnings.append("logged_at is not non-decreasing")

    # Optional manifest check.
    manifest_status = "skipped"
    if not args.no_manifest:
        try:
            manifest = json.loads(DATA_MANIFEST.read_text(encoding="utf-8"))
            entries = {item["path"]: item for item in manifest.get("files", [])}
            try:
                rel = args.log.resolve().relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                rel = None
            if rel is None or rel not in entries:
                errors.append("data/manifest.json does not list this log")
            else:
                actual = hashlib.sha256(args.log.read_bytes()).hexdigest()
                if actual != entries[rel].get("sha256"):
                    errors.append("data/manifest.json hash mismatch for this log")
                else:
                    manifest_status = "OK"
        except (OSError, ValueError) as exc:
            errors.append(f"cannot read data/manifest.json: {exc}")

    print(f"rows: {len(rows)}")
    print("event_type:", dict(Counter(r.get("event_type", "") for r in rows)))
    print("decision:", dict(Counter(r.get("decision", "") or "<blank>" for r in rows)))
    print(f"unique log_id: {len(set(log_ids))}; unique search_id: {len(search_groups)}")
    print(f"manifest hash: {manifest_status}")

    if warnings:
        print(f"WARNINGS: {len(warnings)}")
        for warning in warnings:
            print(" -", warning)

    if errors:
        print(f"FAILED: {len(errors)} issue(s)")
        for error in errors:
            print(" -", error)
        return 1

    print("OK: all row-level checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
