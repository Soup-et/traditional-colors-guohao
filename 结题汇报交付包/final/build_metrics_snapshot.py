#!/usr/bin/env python3
"""Create a small, reproducible metrics snapshot for the final deck.

Reads the current protocol/data/candidate files; writes only
deliverables/final/metrics_snapshot.json.
"""
from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "final" / "metrics_snapshot.json"
PKG = ROOT / "deliverables" / "traditional_color_dataset_v1"


def srgb_to_lab(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = lin(r), lin(g), lin(b)
    X = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    Y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    Z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
    Xn, Yn, Zn = 0.95047, 1.0, 1.08883
    def f(t):
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(X / Xn), f(Y / Yn), f(Z / Zn)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def de76(a, b):
    return math.dist(a, b)


def de2000(lab1, lab2):
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cbar = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cbar**7 / (Cbar**7 + 25**7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dh = h2p - h1p
    if C1p * C2p == 0:
        dhp = 0
    elif abs(dh) <= 180:
        dhp = dh
    elif dh > 180:
        dhp = dh - 360
    else:
        dhp = dh + 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbar, Cbarp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbarp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbarp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbarp = (h1p + h2p + 360) / 2
    else:
        hbarp = (h1p + h2p - 360) / 2
    T = (
        1
        - 0.17 * math.cos(math.radians(hbarp - 30))
        + 0.24 * math.cos(math.radians(2 * hbarp))
        + 0.32 * math.cos(math.radians(3 * hbarp + 6))
        - 0.20 * math.cos(math.radians(4 * hbarp - 63))
    )
    dtheta = 30 * math.exp(-(((hbarp - 275) / 25) ** 2))
    RC = 2 * math.sqrt(Cbarp**7 / (Cbarp**7 + 25**7))
    SL = 1 + 0.015 * (Lbar - 50) ** 2 / math.sqrt(20 + (Lbar - 50) ** 2)
    SC = 1 + 0.045 * Cbarp
    SH = 1 + 0.015 * Cbarp * T
    RT = -math.sin(math.radians(2 * dtheta)) * RC
    return math.sqrt(
        (dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH)
    )


def main():
    with (ROOT / "data" / "sampling_log.csv").open(encoding="utf-8-sig") as fh:
        log = list(csv.DictReader(fh))
    with (PKG / "candidate_catalog.csv").open(encoding="utf-8-sig") as fh:
        catalog = list(csv.DictReader(fh))
    with (PKG / "technical_clusters.csv").open(encoding="utf-8-sig") as fh:
        tc = list(csv.DictReader(fh))
    with (ROOT / "deliverables" / "source_audit" / "mbe_title_screen.csv").open(
        encoding="utf-8-sig"
    ) as fh:
        mbe = list(csv.DictReader(fh))

    names = {
        r["color_name_id"]: r["canonical_name_zh"]
        for r in csv.DictReader((ROOT / "codebook" / "color_names.csv").open(encoding="utf-8-sig"))
    }
    cats = ["phone_case", "hanfu", "milk_tea_packaging"]
    cells = {}
    for c in [f"CN{i:02d}" for i in range(1, 7)]:
        for cat in cats:
            statuses = {r["evidence_status"] for r in catalog if r["color_name_id"] == c and r["category"] == cat}
            cells[f"{c}|{cat}"] = sorted(statuses) if statuses else []
    pending_cells = sum(any(s in {"pending", "pending_review"} for s in v) for v in cells.values())
    excluded_cells = sum(v == ["excluded"] for v in cells.values())
    none_cells = sum(not v for v in cells.values())

    by_key = {}
    for r in tc:
        by_key.setdefault(r["candidate_key"], []).append(r)
    candidates = []
    for key, rows in by_key.items():
        rows = sorted(rows, key=lambda x: int(x["rank"]))
        main = rows[0]
        labs = [(float(r["L"]), float(r["a"]), float(r["b"])) for r in rows]
        pair = [de2000(labs[i], labs[j]) for i in range(len(labs)) for j in range(i + 1, len(labs))]
        candidates.append(
            {
                "key": key,
                "color_name_id": main["color_name_id"],
                "color_name": names.get(main["color_name_id"], ""),
                "category": main["category"],
                "hex": main["hex_srgb"],
                "share": float(main["proportion"]),
                "L": float(main["L"]),
                "a": float(main["a"]),
                "b": float(main["b"]),
                "C": float(main["C"]),
                "pair_dE00_min": round(min(pair), 2),
                "pair_dE00_max": round(max(pair), 2),
                "n_clusters": len(rows),
                "shares": [round(float(r["proportion"]), 3) for r in rows],
                "hexes": [r["hex_srgb"] for r in rows],
            }
        )

    ppt_pairs = {
        "天青": ("#228FBD", "#2E8FBB", 2.1),
        "竹青": ("#789262", "#7A9160", 1.4),
        "黛蓝": ("#415065", "#3F4E63", 3.4),
        "月白": ("#D6ECF0", "#DCEBEE", 1.8),
        "胭脂": ("#9D2933", "#A02C35", 1.6),
        "朱砂": ("#FF461F", "#F74A22", 2.9),
    }
    midterm = []
    for name, (a, b, claim) in ppt_pairs.items():
        la, lb = srgb_to_lab(a), srgb_to_lab(b)
        midterm.append(
            {
                "name": name,
                "reference_hex": a,
                "measured_hex": b,
                "ppt_deviation": claim,
                "de76": round(de76(la, lb), 2),
                "de00": round(de2000(la, lb), 2),
            }
        )

    # Formal cases (data/formal_cases/) are separate from the pending candidate
    # package. Keep their primary-cluster values distinct from technical pilots.
    fc_dir = ROOT / "data" / "formal_cases"
    formal_cases = list(csv.DictReader((fc_dir / "cases.csv").open(encoding="utf-8-sig")))
    formal_metrics = {r["case_id"]: r for r in csv.DictReader(
        (fc_dir / "case_color_metrics.csv").open(encoding="utf-8-sig"))}
    formal_clusters = list(csv.DictReader((fc_dir / "clusters.csv").open(encoding="utf-8-sig")))
    image_stem = {r["image_id"]: Path(r["file_path"]).stem for r in csv.DictReader(
        (fc_dir / "images.csv").open(encoding="utf-8-sig"))}
    formal_images = {r["case_id"]: image_stem[r["image_id"]] for r in csv.DictReader(
        (fc_dir / "case_images.csv").open(encoding="utf-8-sig"))}
    formal_assets = []
    for c in formal_cases:
        cid = c["case_id"]
        rv = formal_metrics[cid]["roi_variant_id"]
        rows = [r for r in formal_clusters if r["roi_variant_id"] == rv]
        rows = sorted(rows, key=lambda x: int(x["rank"]))
        main = rows[0]
        labs = [(float(r["centroid_L"]), float(r["centroid_a"]), float(r["centroid_b"])) for r in rows]
        pair = [de2000(labs[i], labs[j]) for i in range(len(labs)) for j in range(i + 1, len(labs))]
        formal_assets.append({
            "key": formal_images.get(cid, ""),
            "case_id": cid,
            "color_name_id": c["color_name_id"],
            "color_name": names.get(c["color_name_id"], ""),
            "category": c["category"],
            "tier": c["sampling_tier"],
            "brand": c["brand"],
            "product_name": c["product_name"],
            "hex": main["hex_srgb"],
            "share": float(main["proportion"]),
            "L": float(main["centroid_L"]),
            "a": float(main["centroid_a"]),
            "b": float(main["centroid_b"]),
            "C": float(main["centroid_C"]),
            "pair_dE00_min": round(min(pair), 2),
            "pair_dE00_max": round(max(pair), 2),
            "n_clusters": len(rows),
            "shares": [round(float(r["proportion"]), 3) for r in rows],
            "hexes": [r["hex_srgb"] for r in rows],
        })
    formal_cells = [
        {"color_name_id": c["color_name_id"], "category": c["category"], "tier": c["sampling_tier"],
         "case_id": c["case_id"]}
        for c in formal_cases
    ]
    formal_cell_counts = Counter((c["color_name_id"], c["category"]) for c in formal_cases)
    formal_category_counts = Counter(c["category"] for c in formal_cases)
    formal_tier_counts = Counter(c["sampling_tier"] for c in formal_cases)

    snapshot = {
        "protocol_version": json.loads((ROOT / "protocol_manifest.json").read_text())["protocol"]["version"],
        "protocol_files": json.loads((ROOT / "protocol_manifest.json").read_text())["file_count"],
        "data_files": json.loads((ROOT / "data" / "manifest.json").read_text())["file_count"],
        "schema_count": len(list((ROOT / "schemas").glob("*.schema.json"))),
        "codebook_csv_count": len(list((ROOT / "codebook").glob("*.csv"))),
        "log": {
            "rows": len(log),
            "event_type": dict(Counter(r["event_type"] for r in log)),
            "decision": dict(Counter(r["decision"] or "blank" for r in log)),
        },
        "catalog": {
            "rows": len(catalog),
            "status": dict(Counter(r["evidence_status"] for r in catalog)),
            "cells_pending": pending_cells,
            "cells_excluded": excluded_cells,
            "cells_none": none_cells,
            "cells_total": 18,
            "cells": cells,
        },
        "candidate_assets": candidates,
        "formal_cases": {
            "count": len(formal_cases),
            "T0_cases": formal_tier_counts["T0"],
            "T0_target": 6,
            "T1_covered_cells": len(formal_cell_counts),
            "T1_target": 18,
            "T2_cases": len(formal_cases),
            "T2_target": 36,
            "cells_with_two_cases": sum(v >= 2 for v in formal_cell_counts.values()),
            "cells_target": 18,
            "category_counts": {k: formal_category_counts.get(k, 0)
                                for k in ["phone_case", "hanfu", "milk_tea_packaging"]},
            "first_tier_counts": {"T0": formal_tier_counts["T0"],
                                  "T1": formal_tier_counts["T1"],
                                  "T2": formal_tier_counts["T2"]},
            "cells": formal_cells,
        },
        "formal_assets": formal_assets,
        "mbe": {
            "rows": 257665,
            "cells": len(mbe),
            "zero_cells": sum(int(r["doc_title_and_category_hits"]) == 0 for r in mbe),
            "title_hits_by_color": {
                r["color_name"]: int(r["doc_title_name_hits_all"])
                for r in mbe
            },
        },
        "midterm_de": midterm,
    }
    OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
