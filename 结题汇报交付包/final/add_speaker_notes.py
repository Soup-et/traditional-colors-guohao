#!/usr/bin/env python3
"""Add the per-slide script to PowerPoint speaker notes (same text as the flow booklet)."""
from pathlib import Path
import sys

from pptx import Presentation

FINAL = Path(__file__).resolve().parent
sys.path.insert(0, str(FINAL))
from build_flow_doc import SLIDES  # noqa: E402

PPTX = FINAL / "传统色彩里的中国浪漫_结题汇报.pptx"
prs = Presentation(PPTX)
assert len(prs.slides) == len(SLIDES), (len(prs.slides), len(SLIDES))
for slide, s in zip(prs.slides, SLIDES):
    note = (
        f"建议用时 {s['time']}\n"
        f"一句话：{s['one']}\n\n"
        f"口播：{s['script']}\n\n"
        f"提示：{s['tip']}\n"
        f"衔接：{s['nxt']}"
    )
    slide.notes_slide.notes_text_frame.text = note
prs.save(PPTX)
print("added speaker notes to", len(SLIDES), "slides")
