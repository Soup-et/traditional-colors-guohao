#!/usr/bin/env python3
"""Prepare crop/ROI images for the final deck and presenter flow."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / "deliverables" / "traditional_color_dataset_v1"
OUT = ROOT / "deliverables" / "final" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size):
    return ImageFont.truetype(FONT, size)


def roi_rect(im: Image.Image, box, scale=1.0):
    """Draw a red ROI outline on a copy of the image."""
    out = im.copy()
    d = ImageDraw.Draw(out)
    x0, y0, x1, y1 = [int(round(v * scale)) for v in box]
    for off, col in [(3, "white"), (1, "#D32F2F")]:
        d.rectangle((x0 - off, y0 - off, x1 + off, y1 + off), outline=col, width=2)
    return out


def main():
    rows = list(csv.DictReader((PKG / "asset_manifest.csv").open(encoding="utf-8")))
    for row in rows:
        key = row["candidate_key"]
        img = Image.open(PKG / row["image_path"]).convert("RGB")
        box = json.loads(row["bbox_xyxy_exclusive"])
        # Full image with ROI outline.
        roi_rect(img, box).save(OUT / f"{key}_full_roi.png")
        # Square crop around ROI, with outline.
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        side = int(max(x1 - x0, y1 - y0) * 2.2)
        side = min(side, img.width, img.height)
        left = int(round(cx - side / 2))
        top = int(round(cy - side / 2))
        left = max(0, min(left, img.width - side))
        top = max(0, min(top, img.height - side))
        crop = img.crop((left, top, left + side, top + side))
        local_box = [x0 - left, y0 - top, x1 - left, y1 - top]
        roi_rect(crop, local_box).save(OUT / f"{key}_roi_zoom.png")
        print("wrote", key, "crop", side)


    # Formal-case ROIs (data/formal_cases/), deliberately different from the
    # technical-pilot masks used above.
    FC = ROOT / "data" / "formal_cases"
    img_by_id = {r["image_id"]: r for r in csv.DictReader((FC / "images.csv").open(encoding="utf-8-sig"))}
    cases_by_id = {r["case_id"]: r for r in csv.DictReader((FC / "cases.csv").open(encoding="utf-8-sig"))}
    for roi in csv.DictReader((FC / "rois.csv").open(encoding="utf-8-sig")):
        key = Path(img_by_id[roi["image_id"]]["file_path"]).stem
        img = Image.open(ROOT / img_by_id[roi["image_id"]]["file_path"]).convert("RGB")
        box = [int(roi[k]) for k in ("bbox_x0", "bbox_y0", "bbox_x1", "bbox_y1")]
        roi_rect(img, box).save(OUT / f"{key}_formal_full_roi.png")
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        side = int(max(x1 - x0, y1 - y0) * 2.2)
        side = min(side, img.width, img.height)
        left = int(round(cx - side / 2))
        top = int(round(cy - side / 2))
        left = max(0, min(left, img.width - side))
        top = max(0, min(top, img.height - side))
        crop = img.crop((left, top, left + side, top + side))
        local_box = [x0 - left, y0 - top, x1 - left, y1 - top]
        roi_rect(crop, local_box).save(OUT / f"{key}_formal_roi_zoom.png")
        print("wrote formal", key, "crop", side)


if __name__ == "__main__":
    main()
