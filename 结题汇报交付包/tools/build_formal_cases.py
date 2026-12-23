#!/usr/bin/env python3
"""Build the nine formal cases (3 from the first round + 6 from Madeline's submission).

Requires the saved page snapshots in data/formal_cases/snapshots/ and the
candidate package images. The formal ROI rectangles are deliberately new and
differ from the technical-pilot masks. Run with the analysis venv that has
Pillow, numpy, scipy and scikit-learn available.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageCms, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "deliverables" / "traditional_color_dataset_v1"
OUT = ROOT / "data" / "formal_cases"
RUN_ID = "RUN-BASE-001"

CASES = [
    {
        "key": "phone_zhuqing", "case_id": "CASE-0001", "source_id": "SRC-0001",
        "evidence_id": "NE-0001", "image_id": "IMG-0001", "case_image_id": "CI-0001",
        "roi_id": "ROI-0001", "roi_variant_id": "RV-0001", "metric_id": "CCM-000001",
        "color_name_id": "CN02", "color_name": "竹青", "tier": "T1", "group": "PG-0001",
        "brand": "猿气", "product_name": "iPhone 14系列 MagSafe磁吸 水墨系列 苹果保护壳",
        "variant": "竹青",
        "title": "猿气 iPhone 14系列 MagSafe磁吸 水墨系列 苹果保护壳 竹青 iPhone 14 Pro",
        "url": "https://www.9ji.com/product/191389",
        "image_url": "https://img2.ch999img.com/newstatic/23163/05a73e8594b2bff5.jpg",
        "bbox": (447, 623, 507, 683),
        "note": "用户 2026-12-22 确认标题与主图对应；T1 覆盖 2/18 之一。",
    },
    {
        "key": "phone_yanzhi", "case_id": "CASE-0002", "source_id": "SRC-0002",
        "evidence_id": "NE-0002", "image_id": "IMG-0002", "case_image_id": "CI-0002",
        "roi_id": "ROI-0002", "roi_variant_id": "RV-0002", "metric_id": "CCM-000002",
        "color_name_id": "CN05", "color_name": "胭脂", "tier": "T1", "group": "PG-0002",
        "brand": "乐物", "product_name": "iPhone 18 Pro/17 Pro Qsoft系列肤感硅胶旋转支点磁吸保护壳",
        "variant": "胭脂",
        "title": "乐物 iPhone 18 Pro/17 Pro Qsoft系列肤感硅胶旋转支点磁吸保护壳 胭脂",
        "url": "https://www.9ji.com/product/505581",
        "image_url": "https://img2.ch999img.com/newstatic/88493/31c7cb600880e975.jpg",
        "bbox": (320, 653, 420, 753),
        "note": "用户 2026-12-22 确认标题与主图对应；T1 覆盖 2/18 之一。",
    },
    {
        "key": "phone_zhu", "case_id": "CASE-0003", "source_id": "SRC-0003",
        "evidence_id": "NE-0003", "image_id": "IMG-0003", "case_image_id": "CI-0003",
        "roi_id": "ROI-0003", "roi_variant_id": "RV-0003", "metric_id": "CCM-000003",
        "color_name_id": "CN06", "color_name": "朱砂", "tier": "T0", "group": "PG-0003",
        "brand": "图拉斯", "product_name": "iPhone 17 Pro Max 旋转支点 Q3Mono系列硅胶保护壳",
        "variant": "朱砂红",
        "title": "图拉斯 iPhone 17 Pro Max 旋转支点 Q3Mono系列硅胶保护壳 朱砂红",
        "url": "https://www.9ji.com/product/485793",
        "image_url": "https://img2.ch999img.com/newstatic/72161/1f18315128ebc2eb.jpg",
        "bbox": (217, 195, 292, 270),
        "note": "用户 2026-12-22 确认标题与主图对应；v1.0.2 将「朱砂红」登记为 CN06 命名变体并保留原文；T0 覆盖 1/6 之一。",
    },
    {
        "key": "cand02", "case_id": "CASE-0004", "source_id": "SRC-0004",
        "evidence_id": "NE-0004", "image_id": "IMG-0004", "case_image_id": "CI-0004",
        "roi_id": "ROI-0004", "roi_variant_id": "RV-0004", "metric_id": "CCM-000004",
        "color_name_id": "CN04", "color_name": "月白", "category": "hanfu", "tier": "T0", "group": "PG-0004",
        "brand": "钟灵记", "product_name": "星辰 女士立领衬衣 ZLJ812", "variant": "月白",
        "title": "钟灵记 汉元素 星辰 女士立领衬衣 ZLJ812 月白 XS",
        "url": "https://wiki.smzdm.com/p/81zxprn/",
        "image_url": "https://wiki.smzdm.com/p/81zxprn/",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-02/main.jpg",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-02/snapshot.html",
        "bbox": (420, 300, 510, 520), "platform": "什么值得买", "edition": "商品资料页",
        "source_field": "title", "evidence_text": "月白", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "hf_main_fabric", "roi_role": "main",
        "note": "Madeline 2026-12-22 采集并核对主图；标题与规格均明示月白；T0 覆盖 1/6 之一。",
        "source_note": "什么值得买商品资料页；Madeline 采集；本组复核标题与主图；非品牌官方页。",
        "evidence_note": "标题与规格颜色字段均明示月白；主图为月白色立领衬衣平铺原图。",
        "image_note": "什么值得买商品资料页主图；Madeline 采集。",
    },
    {
        "key": "cand04", "case_id": "CASE-0005", "source_id": "SRC-0005",
        "evidence_id": "NE-0005", "image_id": "IMG-0005", "case_image_id": "CI-0005",
        "roi_id": "ROI-0005", "roi_variant_id": "RV-0005", "metric_id": "CCM-000005",
        "color_name_id": "CN06", "color_name": "朱砂", "category": "hanfu", "tier": "T0", "group": "PG-0005",
        "brand": "斜塘衣庄", "product_name": "Ming Dynasty Hanfu Feiyufu Ling Yun",
        "variant": "Cinnabar Red（朱砂红）",
        "title": "Authentic Imperial Granted Feiyufu Robe - Ming Dynasty Luxury Hanfu",
        "url": "https://jianxihanfu.com/products/ming-dynasty-hanfu-feiyufu-ling-yun",
        "image_url": "https://jianxihanfu.com/products/ming-dynasty-hanfu-feiyufu-ling-yun",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-04/main.jpg",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-04/snapshot.html",
        "bbox": (288, 446, 311, 541), "platform": "Jianxi Hanfu", "edition": "品牌商品页",
        "source_field": "detail_text", "evidence_text": "Cinnabar Red (朱砂红)", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "hf_main_fabric", "roi_role": "main",
        "note": "Madeline 2026-12-22 采集并核对主图；详情颜色款明示 Cinnabar Red（朱砂红）；T0 覆盖 1/6 之一。",
        "source_note": "Jianxi Hanfu 品牌商品页；Madeline 采集；详情页颜色说明明示 Cinnabar Red（朱砂红）；主图为红色飞鱼服款。",
        "evidence_note": "详情页颜色说明原文；页面 Color 选项 Gold/Red/Dark Green，Red/S 的 featured_image 为 ...5419313.jpg，下载 SHA-256 453a216e… 与 main.jpg 一致；标题本身未写色名。",
        "image_note": "品牌商品页红色飞鱼服主图；Madeline 采集。",
    },
    {
        "key": "cand05", "case_id": "CASE-0006", "source_id": "SRC-0006",
        "evidence_id": "NE-0006", "image_id": "IMG-0006", "case_image_id": "CI-0006",
        "roi_id": "ROI-0006", "roi_variant_id": "RV-0006", "metric_id": "CCM-000006",
        "color_name_id": "CN01", "color_name": "天青", "category": "phone_case", "tier": "T1", "group": "PG-0006",
        "brand": "CASETIFY", "product_name": "炫彩/纯色波漾手机壳 MagSafe（iPhone17 Pro Max）",
        "variant": "天青色MagSafe",
        "title": "CASETIFY 炫彩/纯色/hello kitty波漾手机壳 MagSafe 适用于苹果iPhone 18/17/16 Pro/Max手机壳 天青色MagSafe iPhone17 Pro Max",
        "url": "https://item.jd.com/10178945860913.html",
        "image_url": "https://item.jd.com/10178945860913.html",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-05/main.png",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-05/snapshot.html",
        "bbox": (340, 480, 490, 630), "platform": "京东（CASETIFY官方旗舰店）", "edition": "京东商品页",
        "source_field": "title", "evidence_text": "天青色MagSafe", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "pc_base", "roi_role": "background",
        "note": "Madeline 2026-12-22 采集并核对主图；京东 CASETIFY 官方旗舰店；标题与规格明示天青色MagSafe；证据等级保守记为 explicit_product_text；T1 覆盖 1/18 之一。",
        "source_note": "京东 CASETIFY 官方旗舰店商品页；Madeline 采集；本组复核；未按 official_brand_color_name 计，保守记为 explicit_product_text。",
        "evidence_note": "京东商品标题与规格颜色明示天青色MagSafe；官方旗舰店页面；主图为天青色专属图。",
        "image_note": "京东商品主图；含平台水印与促销角标；ROI 避开。",
    },
    {
        "key": "cand06", "case_id": "CASE-0007", "source_id": "SRC-0007",
        "evidence_id": "NE-0007", "image_id": "IMG-0007", "case_image_id": "CI-0007",
        "roi_id": "ROI-0007", "roi_variant_id": "RV-0007", "metric_id": "CCM-000007",
        "color_name_id": "CN03", "color_name": "黛蓝", "category": "hanfu", "tier": "T1", "group": "PG-0007",
        "brand": "花朝记", "product_name": "宋制汉服 明前雨后 女士三裥裙 SLY20HZ022",
        "variant": "黛蓝色",
        "title": "花朝记 宋制汉服 明前雨后 女士三裥裙 SLY20HZ022 黛蓝色 S",
        "url": "https://wiki.smzdm.com/p/jyw6d57/",
        "image_url": "https://wiki.smzdm.com/p/jyw6d57/",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-06/main.jpg",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-06/snapshot.html",
        "bbox": (527, 250, 542, 550), "platform": "什么值得买", "edition": "商品资料页",
        "source_field": "title", "evidence_text": "黛蓝色", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "hf_main_fabric", "roi_role": "main",
        "note": "Madeline 2026-12-22 采集并核对主图；标题与规格均明示黛蓝色；T1 覆盖 1/18 之一。",
        "source_note": "什么值得买商品资料页；Madeline 采集；本组复核标题与主图；非品牌官方页。",
        "evidence_note": "标题与规格颜色均明示黛蓝色；主图为黛蓝色三裥裙平铺原图。",
        "image_note": "什么值得买商品资料页主图；Madeline 采集。",
    },
    {
        "key": "cand07", "case_id": "CASE-0008", "source_id": "SRC-0008",
        "evidence_id": "NE-0008", "image_id": "IMG-0008", "case_image_id": "CI-0008",
        "roi_id": "ROI-0008", "roi_variant_id": "RV-0008", "metric_id": "CCM-000008",
        "color_name_id": "CN05", "color_name": "胭脂", "category": "hanfu", "tier": "T1", "group": "PG-0008",
        "brand": "镜水桐光", "product_name": "明制汉服 重雪 女士方领半袖 CX001", "variant": "胭脂",
        "title": "镜水桐光 明制汉服 重雪 女士方领半袖 CX001 胭脂 S",
        "url": "https://wiki.smzdm.com/p/d1po446/",
        "image_url": "https://wiki.smzdm.com/p/d1po446/",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-07/main.jpg",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-07/snapshot.html",
        "bbox": (200, 270, 320, 380), "platform": "什么值得买", "edition": "商品资料页",
        "source_field": "title", "evidence_text": "胭脂", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "hf_main_fabric", "roi_role": "main",
        "note": "Madeline 2026-12-22 采集并核对主图；标题与规格均明示胭脂；T1 覆盖 1/18 之一。",
        "source_note": "什么值得买商品资料页；Madeline 采集；本组复核标题与主图；非品牌官方页。",
        "evidence_note": "标题与规格颜色均明示胭脂；主图为深红胭脂色方领半袖平铺原图。",
        "image_note": "什么值得买商品资料页主图；Madeline 采集。",
    },
    {
        "key": "cand08", "case_id": "CASE-0009", "source_id": "SRC-0009",
        "evidence_id": "NE-0009", "image_id": "IMG-0009", "case_image_id": "CI-0009",
        "roi_id": "ROI-0009", "roi_variant_id": "RV-0009", "metric_id": "CCM-000009",
        "color_name_id": "CN05", "color_name": "胭脂", "category": "hanfu", "tier": "T2", "group": "PG-0009",
        "brand": "汉客丝路", "product_name": "明制汉服 不折不扣系列 兔衔璎珞 女士马面裙",
        "variant": "胭脂",
        "title": "汉客丝路 明制汉服 不折不扣系列 兔衔璎珞 女士马面裙 胭脂 62/100",
        "url": "https://wiki.smzdm.com/p/705vv1o/",
        "image_url": "https://wiki.smzdm.com/p/705vv1o/",
        "image_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-08/main.png",
        "snapshot_source": "deliverables/formal_case_submission_Madeline_20261222/CAND-20261222-08/snapshot.html",
        "bbox": (244, 282, 354, 350), "platform": "什么值得买", "edition": "商品资料页",
        "source_field": "title", "evidence_text": "胭脂", "collected_by": "Madeline",
        "downloaded_at": "2026-12-22", "roi_position": "hf_main_fabric", "roi_role": "main",
        "note": "Madeline 2026-12-22 采集并核对主图；标题明示胭脂；T2 覆盖 1/36；CN05 汉服第二独立案例。",
        "source_note": "什么值得买商品资料页；Madeline 采集；本组复核标题与主图；非品牌官方页。",
        "evidence_note": "标题明示胭脂；商品介绍亦称胭脂马面裙；主图为红色织金马面裙原图。",
        "image_note": "什么值得买商品资料页主图；Madeline 采集。",
    },
]

NEW_LOG_IDS = [f"LOG-{i:04d}" for i in range(54, 72)]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for sub in ["images", "masks", "snapshots", "runs"]:
        (OUT / sub).mkdir(parents=True, exist_ok=True)

    started_at = datetime.now().astimezone().isoformat(timespec="seconds")
    sources, cases, evidence, images, case_images = [], [], [], [], []
    rois, roi_variants, clusters, metrics = [], [], [], []
    img_paths = {}
    run_version = None
    library_versions = None
    config_hash = sha(ROOT / "config.yaml")
    code_hash = sha(ROOT / "analysis_tools" / "color_pipeline.py")

    for ci, c in enumerate(CASES, 1):
        key = c["key"]
        # image and snapshot copy
        src_img = ROOT / c["image_source"] if c.get("image_source") else PKG / "assets" / f"{key}.jpg"
        img = OUT / "images" / f"{key}{src_img.suffix.lower()}"
        shutil.copyfile(src_img, img)
        img_paths[key] = img
        snap = OUT / "snapshots" / f"{key}.html"
        if not snap.exists() and c.get("snapshot_source"):
            shutil.copyfile(ROOT / c["snapshot_source"], snap)
        if not snap.exists():
            raise FileNotFoundError(f"missing snapshot: {snap}")
        with Image.open(img) as im:
            icc = im.info.get("icc_profile")
            width, height = im.size
            icc_sha = hashlib.sha256(icc).hexdigest() if icc else ""
            icc_desc = ""
            if icc:
                try:
                    icc_desc = ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip()
                except Exception:
                    icc_desc = ""

        # new formal ROI mask (not the old technical-pilot mask)
        mask = OUT / "masks" / f"{key}_formal.png"
        m = Image.new("L", (width, height), 0)
        x0, y0, x1, y1 = c["bbox"]
        ImageDraw.Draw(m).rectangle((x0, y0, x1 - 1, y1 - 1), fill=255)
        m.save(mask)
        area = m.histogram()[255]

        # run the baseline pipeline on the new formal ROI
        run_dir = OUT / "runs" / RUN_ID / key
        subprocess.run(
            [sys.executable, str(ROOT / "analysis_tools" / "color_pipeline.py"),
             "--image", str(img), "--mask", str(mask), "--config", str(ROOT / "config.yaml"),
             "--output", str(run_dir), "--run-role", "baseline"],
            check=True,
        )
        result = json.loads((run_dir / "clusters.json").read_text(encoding="utf-8"))
        if result["protocol_version"] != "1.0.2" or result["run_role"] != "baseline":
            raise RuntimeError(f"unexpected run metadata for {key}: {result['protocol_version']} / {result['run_role']}")
        if result["valid_pixels"] != area:
            raise RuntimeError(f"area mismatch for {key}: {area} vs {result['valid_pixels']}")
        run_version = result["protocol_version"]
        library_versions = result["versions"]

        # sources
        sources.append({
            "source_id": c["source_id"], "source_type": c.get("source_type", "product_page"),
            "title": c.get("source_title", c["title"]),
            "author_or_organization": c.get("platform", "九机"), "year_or_period": "2026",
            "publisher_or_site": c.get("platform", "九机"),
            "edition_or_version": c.get("edition", "零售商品页"), "volume_section": "", "page_or_locator": "商品页",
            "url": c["url"], "accessed_date": "2026-12-22",
            "snapshot_path": snap.relative_to(ROOT).as_posix(), "snapshot_sha256": sha(snap),
            "rights_note": c.get("rights_note", "版权归原权利人；仅课堂研究引用，公开展示或再分发需授权。"),
            "verification_status": "verified",
            "notes": c.get("source_note", "九机零售页面；标题与主图对应已由用户核对；仅支持零售页面明示命名，不等于品牌官方命名。"),
        })
        cases.append({
            "case_id": c["case_id"], "color_name_id": c["color_name_id"], "category": c.get("category", "phone_case"),
            "brand": c["brand"], "product_name": c["product_name"], "color_variant_name": c["variant"],
            "product_group": c["group"], "platform": c.get("platform", "九机"), "product_url": c["url"],
            "listing_title_raw": c["title"], "sampling_tier": c["tier"], "inclusion_status": "included",
            "exclusion_reason_code": "", "material_process_code": "unknown",
            "collected_by": c.get("collected_by", "research_group"), "collected_at": "2026-12-22",
            "notes": c["note"] + " 零售页面明示，品牌官方命名需另有证据。",
        })
        evidence.append({
            "evidence_id": c["evidence_id"], "case_id": c["case_id"], "source_id": c["source_id"],
            "source_field": c.get("source_field", "title"), "verbatim_text": c.get("evidence_text", c["title"]),
            "snapshot_path": snap.relative_to(ROOT).as_posix(), "snapshot_sha256": sha(snap),
            "evidence_level": c.get("evidence_level", "explicit_product_text"), "context_sense": "color",
            "is_primary_evidence": "true", "coder_id": "research_group", "coded_at": "2026-12-22",
            "notes": c.get("evidence_note", "页面标题与主图对应已由用户核对；仅支持零售页面明示命名，不等于品牌官方命名。")
                     + (" v1.0.2：朱砂红为 CN06 命名变体，保留原文。" if key == "phone_zhu" else ""),
        })
        mime_type = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                     "webp": "image/webp"}.get(img.suffix.lower().lstrip("."), "other")
        images.append({
            "image_id": c["image_id"], "source_id": c["source_id"],
            "file_path": img.relative_to(ROOT).as_posix(), "sha256": sha(img), "mime_type": mime_type,
            "width_px": width, "height_px": height, "icc_profile_present": "true" if icc else "false",
            "icc_profile_sha256": icc_sha, "icc_description": icc_desc,
            "color_space_assumption": "sRGB", "photo_type": c.get("photo_type", "unknown"),
            "origin_url": c.get("image_url", c["url"]),
            "downloaded_or_captured_at": c.get("downloaded_at", "2026-12-21"),
            "rights_or_usage_note": "版权归原权利人；仅课堂研究引用，公开展示或再分发需授权。",
            "notes": c.get("image_note", "九机零售页商品主图；拍摄类型未独立核实。"),
        })
        case_images.append({
            "case_image_id": c["case_image_id"], "case_id": c["case_id"], "image_id": c["image_id"],
            "relation_type": "primary", "is_primary": "true", "notes": "正式案例主图；已核对标题与主图对应。",
        })
        rois.append({
            "roi_id": c["roi_id"], "case_id": c["case_id"], "image_id": c["image_id"],
            "position_code": c.get("roi_position", "pc_base"), "design_role": c.get("roi_role", "background"),
            "mask_path": mask.relative_to(ROOT).as_posix(), "mask_sha256": sha(mask),
            "bbox_x0": x0, "bbox_y0": y0, "bbox_x1": x1, "bbox_y1": y1, "area_px": area,
            "annotator_id": "research_group", "annotated_at": "2026-12-22",
            "annotation_notes": c.get("roi_note", "重新绘制正式 ROI：矩形位于主色同质区，避开图案、logo 与高光；不复用技术试跑 ROI。"),
            "is_original": "true", "is_case_primary": "true",
        })
        roi_variants.append({
            "roi_variant_id": c["roi_variant_id"], "roi_id": c["roi_id"], "variant_kind": "original",
            "parameter_json": json.dumps({"roi_type": "rectangle", "bbox": [x0, y0, x1, y1],
                                           "redrawn_for": "formal_case", "date": "2026-12-22"}, ensure_ascii=False),
            "mask_path": mask.relative_to(ROOT).as_posix(), "mask_sha256": sha(mask),
            "area_px": area, "status": "valid", "removed_region_review": "not_applicable",
        })
        # clusters and metrics
        cids = []
        for rank, cl in enumerate(result["clusters"], 1):
            cid = f"CL-{len(clusters) + 1:06d}"
            cids.append(cid)
            clusters.append({
                "cluster_id": cid, "run_id": RUN_ID, "roi_variant_id": c["roi_variant_id"], "rank": rank,
                "centroid_L": cl["lab"][0], "centroid_a": cl["lab"][1], "centroid_b": cl["lab"][2],
                "centroid_C": cl["chroma"], "centroid_h": cl["hsv"][0],
                "hex_srgb": cl["hex_srgb"], "proportion": cl["proportion"],
                "pixel_count": cl["pixel_count"], "is_primary": "true" if rank == 1 else "false",
            })
        main = result["clusters"][0]
        metrics.append({
            "metric_id": c["metric_id"], "run_id": RUN_ID, "case_id": c["case_id"],
            "roi_variant_id": c["roi_variant_id"], "primary_cluster_id": cids[0],
            "primary_hex_srgb": main["hex_srgb"], "primary_L": main["lab"][0],
            "primary_a": main["lab"][1], "primary_b": main["lab"][2], "primary_C": main["chroma"],
            "primary_h": main["hsv"][0], "primary_proportion": main["proportion"],
            "reference_available": "false", "total_roi_pixels": result["valid_pixels"],
        })

    # input manifest for the run
    input_manifest = {
        "run_id": RUN_ID, "protocol_version": "1.0.2", "created_at": started_at,
        "config_sha256": config_hash, "code_sha256": code_hash,
        "cases": [{"case_id": c["case_id"], "key": c["key"], "image_sha256": sha(img_paths[c["key"]]),
                   "mask_sha256": sha(OUT / "masks" / f"{c['key']}_formal.png"),
                   "roi_variant_id": c["roi_variant_id"]} for c in CASES],
    }
    input_manifest_path = OUT / "input_manifest.json"
    input_manifest_path.write_text(json.dumps(input_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    finished_at = datetime.now().astimezone().isoformat(timespec="seconds")
    analysis_runs = [{
        "run_id": RUN_ID, "run_role": "baseline", "perturbation_type": "none",
        "perturbation_variant": "", "config_hash": config_hash, "protocol_version": run_version,
        "code_version": code_hash, "library_versions_json": json.dumps(library_versions, ensure_ascii=False),
        "input_manifest_sha256": sha(input_manifest_path), "random_seed": 20261221,
        "started_at": started_at, "finished_at": finished_at, "status": "success",
        "notes": "Formal baseline run for CASE-0001..CASE-0009; new formal ROI masks; 9 formal cases (T0 3, T1 5, T2 1).",
    }]

    # write tables
    def F(name):
        return list(rows[0].keys()) if rows else []
    write_csv(OUT / "sources.csv", sources, ["source_id", "source_type", "title", "author_or_organization", "year_or_period", "publisher_or_site", "edition_or_version", "volume_section", "page_or_locator", "url", "accessed_date", "snapshot_path", "snapshot_sha256", "rights_note", "verification_status", "notes"])
    write_csv(OUT / "cases.csv", cases, ["case_id", "color_name_id", "category", "brand", "product_name", "color_variant_name", "product_group", "platform", "product_url", "listing_title_raw", "sampling_tier", "inclusion_status", "exclusion_reason_code", "material_process_code", "collected_by", "collected_at", "notes"])
    write_csv(OUT / "case_name_evidence.csv", evidence, ["evidence_id", "case_id", "source_id", "source_field", "verbatim_text", "snapshot_path", "snapshot_sha256", "evidence_level", "context_sense", "is_primary_evidence", "coder_id", "coded_at", "notes"])
    write_csv(OUT / "images.csv", images, ["image_id", "source_id", "file_path", "sha256", "mime_type", "width_px", "height_px", "icc_profile_present", "icc_profile_sha256", "icc_description", "color_space_assumption", "photo_type", "origin_url", "downloaded_or_captured_at", "rights_or_usage_note", "notes"])
    write_csv(OUT / "case_images.csv", case_images, ["case_image_id", "case_id", "image_id", "relation_type", "is_primary", "notes"])
    write_csv(OUT / "rois.csv", rois, ["roi_id", "case_id", "image_id", "position_code", "design_role", "mask_path", "mask_sha256", "bbox_x0", "bbox_y0", "bbox_x1", "bbox_y1", "area_px", "annotator_id", "annotated_at", "annotation_notes", "is_original", "is_case_primary"])
    write_csv(OUT / "roi_variants.csv", roi_variants, ["roi_variant_id", "roi_id", "variant_kind", "parameter_json", "mask_path", "mask_sha256", "area_px", "status", "removed_region_review"])
    write_csv(OUT / "analysis_runs.csv", analysis_runs, ["run_id", "run_role", "perturbation_type", "perturbation_variant", "config_hash", "protocol_version", "code_version", "library_versions_json", "input_manifest_sha256", "random_seed", "started_at", "finished_at", "status", "notes"])
    write_csv(OUT / "clusters.csv", clusters, ["cluster_id", "run_id", "roi_variant_id", "rank", "centroid_L", "centroid_a", "centroid_b", "centroid_C", "centroid_h", "hex_srgb", "proportion", "pixel_count", "is_primary"])
    write_csv(OUT / "case_color_metrics.csv", metrics, ["metric_id", "run_id", "case_id", "roi_variant_id", "primary_cluster_id", "primary_hex_srgb", "primary_L", "primary_a", "primary_b", "primary_C", "primary_h", "primary_proportion", "reference_available", "total_roi_pixels"])

    # summary: distinguish first-inclusion tier groups from merged coverage.
    tier_counts = Counter(c["tier"] for c in CASES)
    cell_counts = Counter((c["color_name_id"], c.get("category", "phone_case")) for c in CASES)
    category_counts = Counter(c.get("category", "phone_case") for c in CASES)
    summary = {
        "protocol_version": "1.0.2", "run_id": RUN_ID,
        "formal_cases": len(cases),
        "T0_cases": tier_counts["T0"], "T0_target": 6,
        "T1_covered_cells": len(cell_counts), "T1_target": 18,
        "T2_cases": len(cases), "T2_target": 36,
        "cells_with_two_cases": sum(v >= 2 for v in cell_counts.values()), "cells_target": 18,
        "category_counts": {k: category_counts.get(k, 0) for k in ["phone_case", "hanfu", "milk_tea_packaging"]},
        "first_tier_counts": {"T0": tier_counts["T0"], "T1": tier_counts["T1"], "T2": tier_counts["T2"]},
        "by_tier": {"T0": [c["case_id"] for c in CASES if c["tier"] == "T0"],
                    "T1": [c["case_id"] for c in CASES if c["tier"] == "T1"],
                    "T2": [c["case_id"] for c in CASES if c["tier"] == "T2"]},
        "status": {"included": len(cases), "pending": 0},
    }
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # append sampling log events (idempotent by fixed ids)
    log_path = ROOT / "data" / "sampling_log.csv"
    with log_path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        log_fields = reader.fieldnames
        log_rows = list(reader)
    log_rows = [r for r in log_rows if r.get("log_id") not in NEW_LOG_IDS]
    new_rows = []
    for i, c in enumerate(CASES):
        for j, ev in enumerate(["candidate_screened", "case_included"]):
            new_rows.append({
                "log_id": NEW_LOG_IDS[i * 2 + j], "logged_at": f"2026-12-22T08:50:{i*2+j:02d}+08:00",
                "event_type": ev, "platform": c.get("platform", "九机"), "category": c.get("category", "phone_case"),
                "color_name_id": c["color_name_id"], "candidate_title": c["title"],
                "candidate_url": c["url"], "product_group": c["group"], "decision": "included",
                "evidence_level": c.get("evidence_level", "explicit_product_text"), "operator_id": "research_group",
                "notes": f"v1.0.2：{c['tier']} 正式案例 {c['case_id']}；{c['note']}",
            })
    log_rows.extend(new_rows)
    log_rows.sort(key=lambda r: r["log_id"])
    with log_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=log_fields)
        w.writeheader()
        w.writerows(log_rows)

    print("formal cases written:", len(cases), "clusters:", len(clusters), "metrics:", len(metrics))
    print("run:", RUN_ID, "input manifest:", sha(input_manifest_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
