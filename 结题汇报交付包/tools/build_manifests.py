#!/usr/bin/env python3
"""Rebuild the two frozen manifests.

  protocol_manifest.json  -> frozen protocol files only
  data/manifest.json      -> working data files under data/

Protocol files must not contain working data. Data files must not contain
protocol files. Run this after a permitted data change, or after a
documented protocol revision (which also requires bumping the version in
config.yaml and adding a row to analysis_plan.md section 14).

Usage: python3 tools/build_manifests.py
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROTOCOL_TOP = [
    "README.md",
    "analysis_plan.md",
    "data_dictionary.md",
    "config.yaml",
    "sampling_log.csv",
]
PROTOCOL_DIRS = ["codebook", "schemas", "tools"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_protocol_version() -> str:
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
    raise RuntimeError("cannot read protocol.version from config.yaml")


def iter_protocol_files() -> list[Path]:
    files = [ROOT / name for name in PROTOCOL_TOP]
    for dirname in PROTOCOL_DIRS:
        for path in (ROOT / dirname).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
                files.append(path)
    return sorted(set(files))


def iter_data_files() -> list[Path]:
    data_dir = ROOT / "data"
    files = []
    for path in data_dir.rglob("*"):
        if (
            path.is_file()
            and path.name not in {"manifest.json", ".DS_Store"}
            and "__pycache__" not in path.parts
        ):
            files.append(path)
    return sorted(files)


def entries(paths: list[Path]) -> list[dict]:
    result = []
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
        result.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            }
        )
    return result


def main() -> int:
    version = read_protocol_version()
    now = datetime.now().astimezone().isoformat(timespec="seconds")

    protocol_files = iter_protocol_files()
    protocol_manifest = {
        "manifest_schema": "protocol-manifest/v1",
        "protocol": {
            "id": "traditional-color-research",
            "version": version,
            "frozen_at": "2026-12-21",
            "status": "frozen",
        },
        "data_status": "rebuild_from_zero",
        "generated_at": now,
        "note": (
            "协议冻结文件清单。SHA-256 按生成时文件内容计算。"
            "修改协议须按 analysis_plan.md 第 14 节记录并升级版本；"
            "数据文件清单见 data/manifest.json。"
        ),
        "excluded": [
            "传统色彩里的中国浪漫-中期检查(2).pptx",
            "data/ (see data/manifest.json)",
        ],
        "data_manifest": "data/manifest.json",
        "file_count": len(protocol_files),
        "files": entries(protocol_files),
    }

    data_files = iter_data_files()
    data_manifest = {
        "manifest_schema": "data-manifest/v1",
        "protocol_version": version,
        "generated_at": now,
        "note": (
            "工作数据文件清单，独立于 protocol_manifest.json。"
            "新增或修改数据后运行 tools/build_manifests.py 更新本清单；"
            "验证脚本会检查列出的文件哈希。"
        ),
        "file_count": len(data_files),
        "files": entries(data_files),
    }

    (ROOT / "protocol_manifest.json").write_text(
        json.dumps(protocol_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "data" / "manifest.json").write_text(
        json.dumps(data_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"protocol_manifest.json: {len(protocol_files)} files, version {version}")
    print(f"data/manifest.json: {len(data_files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
