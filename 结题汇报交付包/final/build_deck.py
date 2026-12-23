#!/usr/bin/env python3
"""Build the final course-presentation deck from the verified project state.

Run with the bundled Python (python-pptx + Pillow available):
    python3 deliverables/final/build_deck.py
"""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
FINAL = ROOT / "deliverables" / "final"
FIG = FINAL / "figures"
OUT = FINAL / "传统色彩里的中国浪漫_结题汇报.pptx"
M = json.loads((FINAL / "metrics_snapshot.json").read_text(encoding="utf-8"))
FORMAL = {x["key"]: x for x in M["formal_assets"]}

# --- design system -----------------------------------------------------------
CREAM = "F4EFE7"
PAPER = "FBF8F2"
WHITE = "FFFFFF"
INK = "1B3A5C"
RED = "9E2B25"
GOLD = "A8762A"
GRAY = "6B7280"
MUTED = "8A8F98"
LINE = "DCD5C8"
PALE_GOLD = "F3E7CF"
PALE_RED = "F0DAD4"
PALE_GRAY = "ECE6DB"
PALE_GREEN = "E4EBDD"
GREEN = "4E6B4A"
WORK = [
    ("天青", "228FBD"),
    ("竹青", "789262"),
    ("黛蓝", "415065"),
    ("月白", "D6ECF0"),
    ("胭脂", "9D2933"),
    ("朱砂", "FF461F"),
]
BODY = "Hiragino Sans GB"
SERIF = "Songti SC"
LATIN = "Avenir Next"
TOTAL = 20

prs = Presentation()
prs.slide_width = Inches(13.333333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def c(hex_color):
    return RGBColor.from_string(hex_color.lstrip("#"))


def new_slide(bg=CREAM):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = c(bg)
    return slide


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE, radius=None):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = c(fill)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = c(line)
        shp.line.width = Pt(lw)
    try:
        shp.shadow.inherit = False
    except Exception:
        pass
    if radius is not None:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    return shp


def tb(slide, x, y, w, h, text, size=16, color=INK, bold=False, font=BODY,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.05,
       space_after=0, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = c(color)
    return box


def rich(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP):
    """paras: [{'runs': [(text, size, color, bold, font)], 'align':..., 'space_after':...}]"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        p.line_spacing = para.get("line_spacing", 1.05)
        p.space_after = Pt(para.get("space_after", 0))
        for run in para["runs"]:
            text, size, color, bold, font = run
            r = p.add_run()
            r.text = text
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = c(color)
    return box


def pic(slide, path, x, y, w=None, h=None):
    if w is not None and h is not None:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if w is not None:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))


def small_six(slide, x=11.35, y=0.42, size=0.16, gap=0.04):
    for i, (_, hexv) in enumerate(WORK):
        rect(slide, x + i * (size + gap), y, size, size, fill=hexv)


def footer(slide, page):
    rect(slide, 0.8, 7.08, 11.73, 0.012, fill=LINE)
    tb(slide, 0.8, 7.16, 6.0, 0.22, "传统色彩里的中国浪漫 · 结题汇报", size=9, color=MUTED)
    tb(slide, 11.65, 7.16, 0.9, 0.22, f"{page:02d} / {TOTAL}", size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def header(slide, kicker, title, subtitle=None, page=None, title_size=30):
    tb(slide, 0.8, 0.38, 9.8, 0.28, kicker, size=11, color=GOLD, bold=True)
    tb(slide, 0.8, 0.65, 10.9, 0.62, title, size=title_size, color=INK, bold=True, line_spacing=1.0)
    if subtitle:
        tb(slide, 0.8, 1.29, 11.5, 0.4, subtitle, size=14.5, color=GRAY)
    small_six(slide)
    if page:
        footer(slide, len(prs.slides))


def card(slide, x, y, w, h, fill=PAPER, line=LINE, radius=0.06):
    return rect(slide, x, y, w, h, fill=fill, line=line, lw=0.8,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)


def arrow(slide, x, y, w, h, color=LINE):
    return rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.RIGHT_ARROW)


def tag(slide, x, y, w, text, fill=PALE_GOLD, color=GOLD, size=10.5):
    rect(slide, x, y, w, 0.3, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
    tb(slide, x, y + 0.035, w, 0.22, text, size=size, color=color, bold=True, align=PP_ALIGN.CENTER)


def six_vertical_bars(slide, x=0.0, y=0.0, total_w=4.0, height=7.5):
    bw = total_w / 6
    for i, (_, hexv) in enumerate(WORK):
        rect(slide, x + i * bw, y, bw, height, fill=hexv)


# =============================================================================
# 01 — cover
# =============================================================================
s = new_slide()
six_vertical_bars(s)
tb(s, 4.55, 1.15, 8.0, 0.3, "专业导论 · 结题汇报", size=16, color=RED, bold=True)
tb(s, 4.4, 1.72, 8.0, 0.8, "传统色彩里的", size=51, color=INK, bold=True, font=SERIF)
tb(s, 4.4, 2.53, 8.0, 0.85, "中国浪漫", size=55, color=RED, bold=True, font=SERIF)
tb(s, 4.4, 3.55, 8.3, 0.4, "从故宫 · 敦煌配色看现代设计中的国潮审美", size=21, color="415065")
tb(s, 4.4, 4.12, 8.3, 0.3, "CHINESE TRADITIONAL COLOR NAMES · GUOCHAO DESIGN", size=12.5, color="A8A29A")
rect(s, 4.4, 4.75, 1.5, 0.035, fill=RED)
tb(s, 4.4, 5.05, 8.0, 0.3, "研究口径 v1.0.2　·　可复核的研究设计", size=14, color=GOLD, bold=True)
tb(s, 4.4, 6.25, 8.0, 0.3, "2026 年 12 月　·　专业导论", size=14.5, color="8A8F98")
tb(s, 11.65, 7.16, 0.9, 0.22, f"01 / {TOTAL}", size=9, color=MUTED, align=PP_ALIGN.RIGHT)

# =============================================================================
# 02 — one-page summary
# =============================================================================
s = new_slide()
header(s, "00 / 一页看懂", "把「看起来成立」改成「可以被核查」",
       "这次结题，我们交付的是研究基础设施，不是三条未经证明的结论。", 2)

cards = [
    ("v1.0.2", "研究口径", "26 张表 · 12 个词表\n48 个协议文件", GOLD),
    ("9 条", "正式案例（T0/T1/T2）", "T0 3/6 · T1 8/18 格\nT2 9/36 条", INK),
    ("257,665 → 0", "数据可得性审计", "18 格标题共现 0\n3 个公开数据集检查", INK),
    ("3 / 6", "T0 正式案例", "1 格候选待核\n2 格已排除", RED),
]
for i, (num, label, desc, col) in enumerate(cards):
    x = 0.8 + i * 3.03
    card(s, x, 1.95, 2.82, 2.35)
    tb(s, x + 0.22, 2.13, 2.45, 0.55, num, size=34 if len(num) < 8 else 25, color=col, bold=True, font=LATIN)
    tb(s, x + 0.22, 2.82, 2.45, 0.3, label, size=13.5, color=INK, bold=True)
    tb(s, x + 0.22, 3.24, 2.45, 0.8, desc, size=12, color=GRAY, line_spacing=1.25)

tb(s, 0.8, 4.62, 11.6, 0.45, "9 条正式案例已落表，但仍不够下跨品类色差结论。", size=24, color=RED, bold=True)
tb(s, 0.8, 5.18, 11.6, 0.4, "我们完成了：可复核的口径、可重跑的管线、9 条正式案例与可复现的负结果。", size=16, color=INK)
tb(s, 0.8, 5.75, 11.6, 0.4, "正式案例 9 条，均按 v1.0.2 证据链落表；每格2条 1/18 格；手机壳 4 / 汉服 5 / 奶茶 0。", size=12, color=MUTED)

# =============================================================================
# 03 — problem
# =============================================================================
s = new_slide()
header(s, "01 / 问题", "同一个名字，一定是同一种颜色吗？",
       "色名已经成了公共词；色值却还没有共识。", 3)

tb(s, 0.8, 1.95, 6.3, 0.5, "设计稿写「月白」，产线拿不到色值。", size=23, color=INK, bold=True)
tb(s, 0.8, 2.55, 6.3, 0.9, "消费者记住「天青」，\n却分不清偏蓝还是偏绿。", size=23, color=INK, bold=True, line_spacing=1.12)
tb(s, 0.8, 3.35, 6.4, 0.85,
   "我们最初想问：6 个传统色名 × 3 个品类，同名的图测色到底差多少？",
   size=17, color=GRAY, line_spacing=1.25)

# right: three category cards with question mark
for i, cat in enumerate(["手机壳", "汉服", "奶茶包装"]):
    x = 7.5 + i * 1.75
    card(s, x, 1.95, 1.55, 1.5, fill=PAPER)
    tb(s, x, 2.22, 1.55, 0.4, "?", size=40, color=GOLD, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, 2.93, 1.55, 0.3, cat, size=13, color=INK, bold=True, align=PP_ALIGN.CENTER)
tb(s, 7.5, 3.62, 5.25, 0.35, "同一个色名 → 图测色到底像不像？", size=14, color=RED, bold=True)

# six working colour chips
tb(s, 0.8, 4.7, 5.0, 0.3, "六个工作色名（设计用色示意，非研究结论）", size=11, color=MUTED)
for i, (name, hexv) in enumerate(WORK):
    x = 0.8 + i * 1.62
    rect(s, x, 5.12, 0.56, 0.56, fill=hexv)
    tb(s, x + 0.68, 5.15, 0.85, 0.26, name, size=13.5, color=INK, bold=True)
    tb(s, x + 0.68, 5.45, 0.9, 0.22, "#" + hexv, size=9, color=GRAY)
tb(s, 0.8, 6.2, 11.6, 0.35, "不是「哪个色号最中国」，而是「同一个色名在真实商品图里有多稳定」。", size=14, color=GOLD)

# =============================================================================
# 04 — midterm audit
# =============================================================================
s = new_slide()
header(s, "02 / 中期复核", "第一步：把中期结论撤回",
       "原始数据无法找回；中期 PPT 只能作为过程记录，不能作为证据。", 4)

cards = [
    ("28 ↔ 26", "记录数 vs 样本数", "天青 7→4　竹青 3→6　黛蓝 2→3\n月白 6→5　朱砂 6→4　胭脂 4=4", RED),
    ("4 vs 2", "超阈值 vs 待校正", "第 11 页：4 个超阈值\n第 14 页：2 个待校正\n阈值取 2 还是 3 未定", RED),
    ("3.4 → 0.68", "PPT 偏差 vs CIEDE2000", "黛蓝 #415065→#3F4E63\nΔE*ab = 0.85　ΔE00 = 0.68\n六组偏差都无法复算", RED),
]
for i, (num, label, desc, col) in enumerate(cards):
    x = 0.8 + i * 4.0
    card(s, x, 1.95, 3.75, 2.55)
    tb(s, x + 0.22, 2.12, 3.2, 0.55, num, size=33, color=col, bold=True, font=LATIN)
    tb(s, x + 0.22, 2.82, 3.25, 0.3, label, size=13.5, color=INK, bold=True)
    tb(s, x + 0.22, 3.25, 3.25, 0.95, desc, size=11.5, color=GRAY, line_spacing=1.25)

tb(s, 0.8, 4.82, 11.6, 0.4, "处理：不沿用旧数字，从零重建。", size=21, color=INK, bold=True)
tb(s, 0.8, 5.35, 11.6, 0.35, "六组复算见附录 A；中期 PPT 的 28 条、26 张、130 条均不作为证据。", size=13, color=GRAY)
tb(s, 0.8, 6.1, 11.6, 0.3, "结论：撤回的不是「研究」，是那些不能由数据支持的说法。", size=14, color=RED, bold=True)

# =============================================================================
# 05 — literature audit
# =============================================================================
s = new_slide()
header(s, "03 / 源", "先把引文读对，再谈颜色",
       "初步核对：维基文库校本；最终以纸本/校注本为准。", 5)

lit = [
    ("天青", "《天工开物·诸色质料》", "「入靛缸浅染，苏木水盖。」", "原文没有「其色蓝中带紫」——\n那可能是今译或释义。"),
    ("竹青", "《说文解字》青部", "只有「青」「靜」两条，没有「竹青」条。", "「青，东方色也」是「青」的释义，\n不能当竹青的色名出处。"),
    ("朱砂", "《天工开物·朱》", "讲水澄、研朱，没有「水飞三次」。", "该句更接近本草类表述；\n须另核，不能记在《天工开物》名下。"),
]
for i, (name, src, quote, finding) in enumerate(lit):
    x = 0.8 + i * 4.0
    card(s, x, 1.95, 3.75, 2.75)
    tb(s, x + 0.22, 2.10, 0.8, 0.35, name, size=22, color=RED, bold=True, font=SERIF)
    tb(s, x + 1.1, 2.17, 2.4, 0.25, src, size=10.5, color=GOLD)
    tb(s, x + 0.22, 2.62, 3.3, 0.75, quote, size=12.5, color=INK, font=SERIF, line_spacing=1.25)
    tb(s, x + 0.22, 3.45, 3.3, 0.8, finding, size=11.5, color=GRAY, line_spacing=1.25)

tb(s, 0.8, 5.0, 11.6, 0.35,
   "月白：靛水微染，不是白　·　胭脂：以《天工开物·附：燕脂》为直接线索　·　黛蓝：待核",
   size=12.5, color=INK, bold=True)
tb(s, 0.8, 5.6, 11.6, 0.3,
   "文献只提供可查的语境，不能直接推出 RGB；原文、释义、推定必须分栏。", size=13, color=RED)
tb(s, 0.8, 6.15, 11.6, 0.25,
   "来源入口：zh.wikisource.org/wiki/天工開物/諸色質料 · /朱 · /附：燕脂 · 說文解字/05", size=9.5, color=MUTED)

# =============================================================================
# 06 — cultural references (故宫 / 敦煌)
# =============================================================================
s = new_slide()
header(s, "04 / 文化参照", "文化参照：两件有出处的实例",
       "不是色名出处，也不是标准色；只是把「传统」放回具体的物与图像里。", 6)

culture = [
    dict(
        x=0.8, tag="故宫", tag_fill=PALE_RED, tag_color=RED,
        image=FIG / "cultural" / "ru_washer.jpg",
        name="汝窑天青釉圆洗 · 宋 · 故宫博物院 · 故00145442",
        source="图源/记录：故宫博物院官方藏品页 dpm.org.cn/collection/ceramic/227122.html",
        state="图像状态：馆藏资料照（现状；非测色标准图）",
        color_note="颜色观察：淡天青釉；受拍摄/灯光/屏幕影响，不能直接当参考色。",
        rights="仅课堂研究引用；版权归原权利人。",
    ),
    dict(
        x=6.78, tag="敦煌", tag_fill=PALE_GOLD, tag_color=GOLD,
        image=FIG / "cultural" / "dunhuang220_north.jpg",
        name="莫高窟第220窟 主室北壁 药师经变 · 初唐",
        source="图源：数字敦煌（敦煌研究院）· 洞窟编号 220 · 642 年题记",
        state="图像状态：现状数字采集；20 世纪 40 年代揭去上层壁画；非原初色。",
        color_note="颜色观察：石青、石绿、朱砂等；不是六色名的直接书证。",
        rights="数字敦煌版权归敦煌研究院；公开使用需授权。",
    ),
]
for cc in culture:
    card(s, cc["x"], 1.72, 5.75, 4.95)
    tag(s, cc["x"] + 0.22, 1.82, 0.75, cc["tag"], fill=cc["tag_fill"], color=cc["tag_color"], size=10)
    pic(s, cc["image"], cc["x"] + 0.47, 2.12, w=4.8)
    tb(s, cc["x"] + 0.22, 5.56, 5.3, 0.28, cc["name"], size=10.5, color=INK, bold=True)
    tb(s, cc["x"] + 0.22, 5.84, 5.3, 0.22, cc["source"], size=7.5, color=MUTED)
    tb(s, cc["x"] + 0.22, 6.03, 5.3, 0.22, cc["state"], size=7.9, color=GRAY)
    tb(s, cc["x"] + 0.22, 6.22, 5.3, 0.22, cc["color_note"], size=7.9, color=GRAY)
    tb(s, cc["x"] + 0.22, 6.41, 5.3, 0.2, cc["rights"], size=7.2, color=MUTED)
tb(s, 0.8, 6.80, 11.6, 0.25,
   "使用边界：文化参照 ≠ 色名出处；不从这两张图取色，也不把「传统」等同于某一 RGB。",
   size=9.2, color=RED)

# =============================================================================
# 07 — five-layer framework
# =============================================================================
s = new_slide()
header(s, "05 / 研究结构", "五层证据链：从「名」到「设计实践」",
       "每一层只回答一个能被证据支持的问题。", 6)

layers = [
    ("源", "文献 · 文化参照", "RQ0", GOLD),
    ("名", "命名证据 · 语境", "RQ1 · 1b · 4", INK),
    ("色", "图测色 · ΔE00", "RQ1 · 1b", INK),
    ("用", "彩度 · 面积 · 位置", "RQ2 · 3", INK),
    ("意", "文案话语", "RQ4", INK),
    ("设计实践", "A/B/C 方案", "RQ5", RED),
]
for i, (name, desc, rq, col) in enumerate(layers):
    x = 0.8 + i * 1.97
    card(s, x, 2.15, 1.76, 2.75, fill=PAPER)
    rect(s, x, 2.15, 1.76, 0.08, fill=col)
    tb(s, x + 0.12, 2.43, 1.5, 0.45, name, size=23 if len(name) < 4 else 17, color=INK, bold=True, font=SERIF)
    tb(s, x + 0.12, 3.18, 1.5, 0.55, desc, size=10.5, color=GRAY, line_spacing=1.2)
    tb(s, x + 0.12, 4.1, 1.5, 0.3, rq, size=10.5, color=GOLD, bold=True)
    if i < 5:
        arrow(s, x + 1.78, 3.28, 0.15, 0.38, color=LINE)
tb(s, 0.8, 5.5, 11.6, 0.4, "没有证据的层，不写结论。", size=20, color=RED, bold=True)
tb(s, 0.8, 6.02, 11.6, 0.35, "源：文献与参照　·　名：谁在这样叫　·　色：图测到什么　·　用：怎么用　·　意：文案怎么说　·　设计实践：如何转化", size=11, color=MUTED)

# =============================================================================
# 07 — evidence gate
# =============================================================================
s = new_slide()
header(s, "06 / 纳入标准", "什么才算「可纳入」的案例？",
       "两类证据分开记录，不能互相替代。", 7)

# two cards
for i, (title, sub) in enumerate([("文献证据", "关于「这个名字从哪来」"), ("案例色名证据", "关于「这个商品这样叫」")]):
    x = 0.8 + i * 5.95
    card(s, x, 1.95, 5.55, 3.05)
    tb(s, x + 0.3, 2.13, 4.8, 0.4, title, size=22, color=INK, bold=True)
    tb(s, x + 0.3, 2.55, 4.8, 0.25, sub, size=11.5, color=GRAY)

rows_left = [
    ("直接以该色名指色", GREEN, "原文直接出现并用于颜色义"),
    ("相关工艺或颜色记载", GOLD, "记载染制、材料或颜色，未直接指色"),
    ("研究者推定", GRAY, "由原文或工艺推得，原文未明说"),
]
rows_right = [
    ("商品标题 / 详情 / 包装明示", GREEN, "商品文本直接写出该色名"),
    ("品牌官方色名", GREEN, "品牌官方色卡、规格或账号给出"),
    ("研究者视觉归类", GRAY, "商品未如此命名，由研究者按色卡归类"),
]
for i, (label, col, desc) in enumerate(rows_left):
    y = 2.95 + i * 0.65
    rect(s, 1.1, y + 0.05, 0.13, 0.13, fill=col)
    tb(s, 1.35, y - 0.03, 4.6, 0.3, label, size=13.5, color=INK, bold=True)
    tb(s, 1.35, y + 0.27, 4.6, 0.25, desc, size=10.5, color=GRAY)
for i, (label, col, desc) in enumerate(rows_right):
    y = 2.95 + i * 0.65
    rect(s, 7.05, y + 0.05, 0.13, 0.13, fill=col)
    tb(s, 7.3, y - 0.03, 4.5, 0.3, label, size=13.5, color=INK, bold=True)
    tb(s, 7.3, y + 0.27, 4.5, 0.25, desc, size=10.5, color=GRAY)

rect(s, 0.8, 5.35, 11.6, 0.55, fill=INK)
tb(s, 0.8, 5.44, 11.6, 0.35, "核心分析 = 明示命名 + 颜色义 + 图片可对应", size=17, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
tb(s, 0.8, 6.15, 11.6, 0.35, "视觉归类只能用于补充分析与设计展示，不能支撑「同名不同色」的结论。", size=12.5, color=GRAY)

# =============================================================================
# 08 — protocol
# =============================================================================
s = new_slide()
header(s, "07 / 研究口径", "先冻结口径，再采样",
       "《研究口径 v1.0.2》— 可审计，不是一张 PPT。", 8)

# file stack
files = ["data_dictionary.md", "analysis_plan.md", "config.yaml", "schemas/  (26)", "codebook/  (12)", "protocol_manifest.json"]
for i, name in enumerate(files):
    rect(s, 0.8, 1.95 + i * 0.5, 4.3, 0.42, fill=PAPER, line=LINE, lw=0.6)
    tb(s, 0.98, 2.0 + i * 0.5, 3.9, 0.25, name, size=11, color=INK, font=LATIN)
tb(s, 0.8, 5.05, 4.3, 0.3, "48 个协议文件 · 73 个数据文件", size=12, color=GOLD, bold=True)

rules = [
    ("01", "色差", "CIEDE2000 · sRGB → Lab D65/2° · k=5"),
    ("02", "基线", "baseline_resolution = original；不缩放、不腐蚀"),
    ("03", "判别力", "RQ1b 留一商品组验证；medoid 用真实案例色"),
    ("04", "稳健性", "ROI / clustering / compression / scaling 四类分报"),
    ("05", "参考色", "主参考预登记；其余可靠参考色只做敏感性分析"),
]
for i, (n, label, desc) in enumerate(rules):
    y = 1.95 + i * 0.64
    tb(s, 5.55, y, 0.45, 0.3, n, size=13, color=RED, bold=True, font=LATIN)
    tb(s, 6.05, y - 0.02, 1.0, 0.3, label, size=13.5, color=INK, bold=True)
    tb(s, 7.15, y - 0.01, 5.2, 0.3, desc, size=11.5, color=GRAY)
tb(s, 5.55, 5.35, 6.9, 0.35, "改动必须记录：版本号 + 理由 + 影响范围。", size=12, color=RED)
tb(s, 5.55, 5.85, 6.9, 0.3, "已冻结：版本 1.0.2　|　协议哈希与清单全部通过", size=11, color=MUTED)
tb(s, 5.55, 6.22, 6.9, 0.25, "v1.0.2：朱砂红 → CN06 命名变体（保留原文）", size=10, color=GOLD)

# =============================================================================
# 09 — pipeline
# =============================================================================
s = new_slide()
header(s, "08 / 技术管线", "从一张图，到一个可追溯的色值",
       "所有参数可重跑，所有输出可回溯。", 9)

steps = ["原图\n+SHA-256", "ICC / EXIF\n转 sRGB", "人工 ROI\n原始像素", "Lab KMeans\nk=5", "簇表\nHEX · Lab · share", "CIEDE2000\n与参考色"]
for i, label in enumerate(steps):
    x = 0.8 + i * 1.97
    rect(s, x, 1.95, 1.76, 0.95, fill=INK if i == 3 else PAPER, line=None if i == 3 else LINE, lw=0.8,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    tb(s, x + 0.08, 2.07, 1.6, 0.6, label, size=10.5 if i != 3 else 10.5,
       color=WHITE if i == 3 else INK, bold=i == 3, align=PP_ALIGN.CENTER, line_spacing=1.05)
    if i < 5:
        arrow(s, x + 1.78, 2.27, 0.15, 0.3, color=LINE)

# sample image and cluster rows
pic(s, FIG / "phone_yanzhi_formal_roi_zoom.png", 0.8, 3.25, w=1.9)
tb(s, 0.8, 5.22, 2.4, 0.25, "phone_yanzhi · 正式 ROI 局部", size=9.5, color=MUTED)
tb(s, 2.95, 3.22, 4.0, 0.3, "样例输出（正式 T1 案例 CASE-0002）", size=11, color=GOLD, bold=True)
for i, (rank, hexv, share, cab) in enumerate([
    (1, "4C222C", "0.388", "21.3"), (2, "4C232B", "0.201", "20.7"),
    (3, "4D232D", "0.184", "21.2"), (4, "4B212B", "0.174", "21.3"), (5, "4D222B", "0.053", "21.7"),
]):
    y = 3.58 + i * 0.39
    rect(s, 2.95, y, 0.26, 0.26, fill=hexv)
    tb(s, 3.32, y - 0.02, 0.85, 0.25, f"#{hexv}", size=9.5, color=INK, font=LATIN)
    tb(s, 4.45, y - 0.02, 0.75, 0.25, f"rank {rank}", size=9, color=GRAY)
    tb(s, 5.1, y - 0.02, 0.9, 0.25, f"share {share}", size=9, color=GRAY)
    tb(s, 6.05, y - 0.02, 0.9, 0.25, f"C*ab {cab}", size=9, color=GRAY)

# bottom audit strip
rect(s, 0.8, 5.95, 11.6, 0.62, fill=INK)
tb(s, 0.8, 6.08, 11.6, 0.35,
   "运行审计：config hash　·　code hash　·　library versions　·　random seed　·　输入 manifest SHA-256",
   size=11, color=WHITE, align=PP_ALIGN.CENTER)
tb(s, 7.6, 3.23, 4.6, 0.3, "基线：原始分辨率；k=5；seed 20261221", size=10.5, color=GOLD)

# =============================================================================
# 10 — formal case board
# =============================================================================
s = new_slide()
header(s, "09 / 技术验证", "9 条正式案例落表：T0 3/6 · T1 8/18 格 · T2 9/36 条",
       "45 个正式簇 · 3/3 测试通过 · 重复运行主簇 ΔE00 = 0 · 无可靠参考色，仍不做参考色 ΔE", 10, title_size=25)

cat_zh = {"phone_case": "手机壳", "hanfu": "汉服", "milk_tea_packaging": "奶茶包装"}
headers = ["案例", "色名 / 品类", "层", "主簇", "占比", "C*ab", "L*", "品牌 / 商品"]
widths = [1.0, 2.0, 0.5, 0.95, 0.7, 0.6, 0.55, 5.3]
table_shape = s.shapes.add_table(len(M["formal_assets"]) + 1, len(headers), Inches(0.8), Inches(1.95), Inches(11.6), Inches(4.0))
table = table_shape.table
for i, w in enumerate(widths):
    table.columns[i].width = Inches(w)
table.rows[0].height = Inches(0.4)
for j, h in enumerate(headers):
    cell = table.cell(0, j)
    cell.text = ""
    cell.fill.solid(); cell.fill.fore_color.rgb = c(INK)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = h; r.font.name = BODY; r.font.size = Pt(8.5); r.font.color.rgb = c(WHITE); r.bold = True
for i, case in enumerate(M["formal_assets"], 1):
    table.rows[i].height = Inches(0.35)
    product = case["brand"] + " · " + case["product_name"]
    if len(product) > 38:
        product = product[:37] + "…"
    vals = [case["case_id"], f'{case["color_name_id"]} {case["color_name"]} · {cat_zh[case["category"]]}', case["tier"],
            case["hex"], f'{case["share"]*100:.1f}%', f'{case["C"]:.1f}', f'{case["L"]:.1f}', product]
    for j, val in enumerate(vals):
        cell = table.cell(i, j)
        cell.text = ""
        cell.fill.solid()
        cell.fill.fore_color.rgb = c(PALE_GREEN if case["tier"] == "T1" else PALE_GOLD if case["tier"] == "T0" else PALE_GRAY)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = str(val); r.font.name = BODY if j != 3 else LATIN; r.font.size = Pt(8.2)
        r.font.color.rgb = c(INK); r.bold = (j in (0, 2))
tb(s, 0.8, 6.08, 11.6, 0.3,
   "全部 9 条按 v1.0.2 证据链落表；层列为首次入库层级；T2 是 CN05 汉服第二案例（CASE-0009）；候选见 P13。", size=10, color=MUTED)

# =============================================================================
# 11 — data availability audit
# =============================================================================
s = new_slide()
header(s, "10 / 数据审计", "257,665 条检索对，18 格标题共现 0",
       "数据可得性审计：一条可复现的负结果。", 11)

tb(s, 0.8, 1.9, 5.8, 0.9, "257,665", size=64, color=INK, bold=True, font=LATIN)
tb(s, 0.8, 2.82, 5.7, 0.3, "MBE_test.json 行 / query–doc 检索对", size=12.5, color=GRAY)
tb(s, 0.8, 3.45, 5.8, 0.9, "0 / 18", size=58, color=RED, bold=True, font=LATIN)
tb(s, 0.8, 4.34, 5.7, 0.3, "六色名 × 三品类：标题共现为 0 的格子", size=12.5, color=GRAY)

# small title hit bars
tb(s, 0.8, 4.82, 5.0, 0.3, "含色名的标题命中（与品类无关）", size=10.5, color=GOLD, bold=True)
hits = M["mbe"]["title_hits_by_color"]
maxv = max(hits.values())
for i, (name, hexv) in enumerate(WORK):
    y = 5.13 + i * 0.22
    tb(s, 0.8, y - 0.04, 0.6, 0.22, name, size=9.5, color=INK)
    w = 2.6 * hits[name] / maxv if maxv else 0
    rect(s, 1.4, y, max(w, 0.02), 0.15, fill=hexv)
    tb(s, 4.15, y - 0.04, 0.5, 0.22, str(hits[name]), size=9.5, color=GRAY)

# right dataset cards
dataset_cards = [
    ("MM-Bench-E-Commerce", "257,665 行 · 标题初筛 0/18", "Apache-2.0 数据卡；图片再分发权另核", GOLD),
    ("Hanfu-Bench", "汉服图像 / 形制问答", "缺少可验证的商品色名证据", GRAY),
    ("M5Product", "授权申请 · 禁止再分发", "未取得授权，不纳入数据包", GRAY),
]
for i, (name, desc, note, col) in enumerate(dataset_cards):
    y = 1.95 + i * 1.3
    card(s, 7.2, y, 5.2, 1.05)
    tb(s, 7.42, y + 0.1, 4.7, 0.28, name, size=14, color=col, bold=True)
    tb(s, 7.42, y + 0.42, 4.7, 0.25, desc, size=10.5, color=INK)
    tb(s, 7.42, y + 0.7, 4.7, 0.22, note, size=9.5, color=GRAY)

tb(s, 0.8, 6.62, 11.6, 0.25,
   "只筛 doc_title，不含 attributes / 图片；0 不等于市场不存在，只说明这条数据集路径走不通。",
   size=9.5, color=MUTED)

# =============================================================================
# 12 — coverage matrix
# =============================================================================
s = new_slide()
header(s, "11 / 候选覆盖", "18 格里，8 格已定案，3 格仍有候选",
       "正式案例 9 条（T0 3/6 · T1 8/18 格 · T2 9/36 条）　·　每格2条 1/18 格　·　候选 3 / 排除 2 / 无候选 5", 12)
formal_cells = {}
for x in M["formal_cases"]["cells"]:
    formal_cells.setdefault((x["color_name_id"], x["category"]), []).append(x["tier"])

# headers
col_x = [3.9, 7.0, 10.1]
for i, label in enumerate(["手机壳", "汉服", "奶茶包装"]):
    tb(s, col_x[i], 1.82, 2.8, 0.3, label, size=13, color=INK, bold=True, align=PP_ALIGN.CENTER)
for i, (name, hexv) in enumerate(WORK):
    y = 2.25 + i * 0.64
    cid = f"CN{i+1:02d}"
    tb(s, 0.85, y + 0.07, 0.6, 0.25, cid, size=9, color=GRAY, font=LATIN)
    rect(s, 1.55, y + 0.04, 0.22, 0.22, fill=hexv)
    tb(s, 1.85, y + 0.01, 1.7, 0.3, name, size=16, color=INK, bold=True, font=SERIF)
    if i in (3, 5):  # CN04 / CN06: T0 rows
        tb(s, 1.85, y + 0.31, 1.2, 0.2, "T0 关注", size=8.5, color=RED, bold=True)
    for j, cat in enumerate(["phone_case", "hanfu", "milk_tea_packaging"]):
        statuses = M["catalog"]["cells"][f"{cid}|{cat}"]
        if (cid, cat) in formal_cells:
            tiers = sorted(formal_cells[(cid, cat)], key=lambda t: int(t[1:]))
            fill, col, txt = PALE_GREEN, GREEN, "正式 " + "/".join(tiers)
        elif any(s in {"pending", "pending_review"} for s in statuses):
            fill, col, txt = PALE_GOLD, GOLD, "候选"
        elif statuses == ["excluded"]:
            fill, col, txt = PALE_RED, RED, "排除"
        else:
            fill, col, txt = PALE_GRAY, MUTED, "—"
        rect(s, col_x[j], y, 2.7, 0.52, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
        tb(s, col_x[j], y + 0.13, 2.7, 0.28, txt, size=12, color=col, bold=True, align=PP_ALIGN.CENTER)

# legend
for i, (fill, col, txt) in enumerate([(PALE_GREEN, GREEN, "正式案例"), (PALE_GOLD, GOLD, "候选待核"), (PALE_RED, RED, "已排除"), (PALE_GRAY, MUTED, "无候选")]):
    x = 0.85 + i * 1.3
    rect(s, x, 6.55, 0.2, 0.2, fill=fill)
    tb(s, x + 0.28, 6.52, 1.2, 0.25, txt, size=9.5, color=GRAY)
tb(s, 7.0, 6.48, 5.4, 0.25, "T0 六格：3 格正式 + 1 格候选待核 + 2 格已排除 → 正式 3/6", size=10, color=RED, bold=True, align=PP_ALIGN.RIGHT)

# =============================================================================
# 13 — technical cautions
# =============================================================================
s = new_slide()
header(s, "12 / 技术提醒", "正式案例与候选告诉我们的四件事",
       "即使已落表，簇数、ROI、命名与结论边界仍要守住。", 13)

# 4 cards
card(s, 0.8, 1.95, 2.82, 3.9)
tb(s, 1.0, 2.1, 2.5, 0.3, "01", size=12, color=RED, bold=True, font=LATIN)
tb(s, 1.0, 2.45, 2.5, 0.3, "5 簇 ≠ 5 种颜色", size=16, color=INK, bold=True)
for i, hexv in enumerate(FORMAL["phone_zhuqing"]["hexes"]):
    rect(s, 1.0 + i * 0.43, 2.95, 0.36, 0.36, fill=hexv)
tb(s, 1.0, 3.45, 2.4, 0.6, "phone_zhuqing 正式 ROI\n5 簇两两 ΔE00 0.30–1.78", size=10.5, color=GRAY, line_spacing=1.2)
tb(s, 1.0, 4.35, 2.4, 0.8, "K-Means 会把一块\n近乎均匀的绿色切碎。", size=11, color=INK, line_spacing=1.25)
tb(s, 1.0, 5.3, 2.4, 0.3, "不要把簇数当配色数量", size=10, color=RED, bold=True)

card(s, 3.9, 1.95, 2.82, 3.9)
tb(s, 4.1, 2.1, 2.5, 0.3, "02", size=12, color=RED, bold=True, font=LATIN)
tb(s, 4.1, 2.45, 2.5, 0.3, "ROI 会带进白纹", size=16, color=INK, bold=True)
pic(s, FIG / "phone_zhuqing_roi_zoom.png", 4.1, 2.95, w=1.9)
tb(s, 4.1, 4.95, 2.4, 0.3, "phone_zhuqing", size=10, color=GOLD, font=LATIN)
tb(s, 4.1, 5.25, 2.4, 0.3, "24.6% 是 #FFFFFF", size=11, color=RED, bold=True)
tb(s, 4.1, 5.55, 2.4, 0.3, "旧 ROI 已弃用；正式 ROI 重画", size=9.5, color=GRAY)

card(s, 7.0, 1.95, 2.82, 3.9)
tb(s, 7.2, 2.1, 2.5, 0.3, "03", size=12, color=RED, bold=True, font=LATIN)
tb(s, 7.2, 2.45, 2.5, 0.3, "标题和正文会打架", size=16, color=INK, bold=True)
pic(s, FIG / "hanfu_yue_roi_zoom.png", 7.2, 2.95, w=1.9)
tb(s, 7.2, 4.95, 2.4, 0.3, "hanfu_yue", size=10, color=GOLD, font=LATIN)
tb(s, 7.2, 5.25, 2.4, 0.3, "标题：白色　正文：月白", size=10.5, color=RED, bold=True)
tb(s, 7.2, 5.55, 2.4, 0.3, "命名与图款对应待核", size=10, color=GRAY)

card(s, 10.1, 1.95, 2.3, 3.9)
tb(s, 10.3, 2.1, 2.0, 0.3, "04", size=12, color=RED, bold=True, font=LATIN)
tb(s, 10.3, 2.45, 1.9, 0.3, "正式 ≠ 结论", size=16, color=INK, bold=True)
tb(s, 10.3, 2.95, 1.9, 0.7, "9", size=52, color=RED, bold=True, font=LATIN)
tb(s, 10.3, 3.85, 1.9, 0.5, "正式案例", size=11, color=INK, bold=True)
tb(s, 10.3, 4.3, 1.9, 0.8, "T1 8/18 格；T0 3/6\nT2 9/36 条 · 无可靠参考色", size=10, color=GRAY, line_spacing=1.2)
tb(s, 10.3, 5.3, 1.9, 0.3, "不能写「同名不同色」", size=9.5, color=RED, bold=True)

# =============================================================================
# 15 — design proposal (A/B/C, milk tea packaging; not a research result)
# =============================================================================
s = new_slide()
header(s, "13 / 设计转化（提案）", "设计提案：同一只奶茶杯，三种配色依据",
       "同版式 A/B/C · 设计提案，不是研究结论；不进入正式分析。", 15)

designs = [
    dict(letter="A", label="设计基准色", sub="中期工作色，来源待核",
         base="D6ECF0", pattern="228FBD", accent="FF461F",
         shares=(60, 25, 15), band_h=0.52, label_w=0.85, label_h=0.55, label_dx=0, label_dy=0),
    dict(letter="B", label="技术试跑测色", sub="旧试跑主簇，不是正式案例值",
         base="C1BBB2", pattern="CDE8E1", accent="BA3548",
         shares=(50, 30, 20), band_h=0.65, label_w=1.00, label_h=0.65, label_dx=0, label_dy=0),
    dict(letter="C", label="调整比例", sub="仅使用 B 的 HEX",
         base="C1BBB2", pattern="CDE8E1", accent="BA3548",
         shares=(68, 22, 10), band_h=0.42, label_w=0.64, label_h=0.42, label_dx=0.42, label_dy=0.30),
]
for i, d in enumerate(designs):
    x = 0.8 + i * 3.99
    card(s, x, 1.78, 3.75, 4.82)
    tb(s, x + 0.2, 1.86, 0.55, 0.45, d["letter"], size=30, color=GOLD, bold=True, font=LATIN)
    tb(s, x + 0.78, 1.93, 2.8, 0.3, d["label"], size=15, color=INK, bold=True)
    tb(s, x + 0.78, 2.22, 2.8, 0.22, d["sub"], size=8.3, color=GRAY)

    cx = x + 1.87
    # straw, lid, cup body
    rect(s, cx + 0.22, 2.34, 0.12, 0.45, fill="D9D2C6")
    rect(s, cx - 0.86, 2.62, 1.72, 0.18, fill="E6DED1",
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
    body = rect(s, cx - 0.78, 2.74, 1.56, 2.12, fill=d["base"],
                shape=MSO_SHAPE.TRAPEZOID)
    body.rotation = 180
    # sleeve / pattern band
    rect(s, cx - 0.79, 3.30, 1.58, d["band_h"], fill=d["pattern"],
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    # accent label (position and size are the only C changes vs B)
    lw, lh = d["label_w"], d["label_h"]
    label_x = cx - lw / 2 + d["label_dx"]
    label_y = 3.45 + (0.65 - lh) / 2 + d["label_dy"]
    rect(s, label_x, label_y, lw, lh, fill=d["accent"],
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.16)
    tb(s, label_x, label_y + 0.04, lw, lh * 0.7, "茶",
       size=15 if lh > 0.5 else 12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

    # stacked area bar
    total_w = 3.2
    xbar = x + 0.26
    ybar = 5.02
    cursor = xbar
    for share, hexv in zip(d["shares"], [d["base"], d["pattern"], d["accent"]]):
        wseg = total_w * share / 100
        rect(s, cursor, ybar, wseg, 0.18, fill=hexv)
        cursor += wseg
    tb(s, x + 0.24, 5.24, 3.2, 0.2, "目标面积比例（设计设定，非测量）", size=7.5, color=MUTED)

    # colour rows
    labels = [("底色 · 杯身", "base"), ("纹样 · 杯套", "pattern"), ("点缀 · 标签", "accent")]
    for j, (lab, key) in enumerate(labels):
        y = 5.52 + j * 0.32
        rect(s, x + 0.25, y + 0.03, 0.2, 0.2, fill=d[key])
        tb(s, x + 0.55, y - 0.02, 1.1, 0.22, lab, size=8.3, color=GRAY)
        tb(s, x + 1.55, y - 0.02, 0.95, 0.22, "#" + d[key], size=8.3, color=INK, font=LATIN)
        tb(s, x + 2.55, y - 0.02, 0.85, 0.22, f"{d['shares'][j]}%", size=9, color=INK, bold=True, align=PP_ALIGN.RIGHT)

tb(s, 0.8, 6.68, 11.6, 0.22,
   "同版式：杯型、杯盖、吸管、字体、示例产品「桂香乌龙」与展示尺寸一致；C 只改面积与位置。",
   size=8.8, color=RED)
tb(s, 0.8, 6.90, 11.6, 0.18,
   "A 的色值来自中期工作色（来源待核）；B 的色值来自技术试跑主簇（旧值，不随正式案例重算；不是奶茶样本）；C 使用 B 的 HEX。",
   size=7.5, color=MUTED)

# =============================================================================
# 16 — conclusion
# =============================================================================
s = new_slide()
header(s, "14 / 结题结论", "结论：我们把不能证明的删掉了",
       "本项目从「证明一个结论」转为「建立一套能检验结论的方法」。", 14)

cols = [
    ("已完成", INK, [
        "研究口径 v1.0.2",
        "可复现管线 · 3/3 测试",
        "257,665 条数据审计",
        "正式案例 9 条（T1 8/18 格）",
        "候选包 17 条 / 4 图 / 20 簇",
        "文献复核 · 文化参照 2 例",
        "设计提案（非结论）",
    ]),
    ("未完成", GOLD, [
        "T0 仍差 3/6",
        "T1 仍差 10/18 格",
        "T2 仍差 27/36 条",
        "无可靠主参考色",
        "无跨品类色差",
        "无故宫 / 敦煌实证",
        "无正式设计实验（仅提案）",
    ]),
    ("不能声称", RED, [
        "「同名不同色是常态」",
        "「高饱和做识别」",
        "「品类决定手法」",
        "中期 PPT 的旧数字",
    ]),
]
for i, (title, col, items) in enumerate(cols):
    x = 0.8 + i * 4.0
    card(s, x, 1.95, 3.75, 3.65)
    rect(s, x, 1.95, 3.75, 0.06, fill=col)
    tb(s, x + 0.25, 2.15, 3.2, 0.35, title, size=19, color=col, bold=True)
    for j, item in enumerate(items):
        tb(s, x + 0.25, 2.7 + j * 0.40, 3.2, 0.3, "· " + item, size=11.2, color=INK if i < 2 else RED)

tb(s, 0.8, 5.95, 11.6, 0.5, "结论服从证据。", size=30, color=RED, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
tb(s, 0.8, 6.55, 11.6, 0.25, "研究贡献：一套可复核的研究基础设施 + 一个可复现的负结果。", size=11.5, color=GRAY, align=PP_ALIGN.CENTER)

# =============================================================================
# 15 — next steps & delivery
# =============================================================================
s = new_slide()
header(s, "15 / 下一步与交付", "下一步不是加结论，而是补证据",
       "在数据不足时，最有价值的动作是把边界说清楚。", 15)

cards3 = [
    ("继续补证", INK, [
        "T0 差 3；T1 差 10 格；T2 差 27 条",
        "核 hanfu_yue 等候选",
        "合格后落正式表，更新数据清单",
    ]),
    ("如果仍无证据", GOLD, [
        "记录 gap，不降低标准",
        "按口径暂停设计实验与话语分析",
        "必要时提交 v1.0.3 修订范围或副标题",
    ]),
    ("本次交付", RED, [
        "结题汇报 PPT",
        "汇报流程与逐页讲稿",
        "结题研究报告 + 设计提案",
        "正式案例表（9 条；T1 8/18 格）",
        "研究口径 v1.0.2 + 数据包 + 来源审计",
    ]),
]
for i, (title, col, items) in enumerate(cards3):
    x = 0.8 + i * 4.0
    card(s, x, 1.95, 3.75, 3.65)
    rect(s, x, 1.95, 3.75, 0.06, fill=col)
    tb(s, x + 0.25, 2.15, 3.2, 0.35, title, size=19, color=col, bold=True)
    for j, item in enumerate(items):
        tb(s, x + 0.25, 2.75 + j * 0.58, 3.25, 0.4, "· " + item, size=11, color=INK, line_spacing=1.2)

tb(s, 0.8, 5.9, 11.6, 0.35, "今天能讲清的三件事：我们做了什么；为什么停；下一步怎么做。", size=16, color=INK, bold=True)
tb(s, 0.8, 6.35, 11.6, 0.25, "暂不制作新的中期式承诺；所有新增结论必须有正式数据。", size=11, color=MUTED)

# =============================================================================
# 16 — thanks
# =============================================================================
s = new_slide()
six_vertical_bars(s, total_w=4.0, height=7.5)
tb(s, 4.55, 1.4, 8.0, 0.4, "THANK YOU", size=14, color=GOLD, bold=True, font=LATIN)
tb(s, 4.4, 1.95, 8.0, 1.2, "谢谢", size=76, color=INK, bold=True, font=SERIF)
tb(s, 4.45, 3.45, 8.0, 0.5, "欢迎提问", size=28, color=RED, bold=True)
rect(s, 4.45, 4.25, 1.5, 0.035, fill=RED)
tb(s, 4.45, 4.55, 8.0, 0.4, "结论服从证据。", size=22, color=GOLD, font=SERIF)
tb(s, 4.45, 6.25, 8.0, 0.3, "研究口径 v1.0.2　·　2026 年 12 月　·　专业导论", size=12, color=MUTED)
tb(s, 11.65, 7.16, 0.9, 0.22, f"{len(prs.slides):02d} / {TOTAL}", size=9, color=MUTED, align=PP_ALIGN.RIGHT)

# =============================================================================
# 17 — appendix A: ΔE recompute table
# =============================================================================
s = new_slide()
header(s, "附录 A", "六组 HEX 的偏差复算",
       "复算条件：sRGB → CIELAB（D65/2°），CIEDE2000（kL=kC=kH=1），Sharma 测试对校验。", 17)

# table using shapes for precise styling
cols = [0.8, 2.05, 4.55, 7.15, 9.4]
headers = ["色名", "参考 → 实测", "PPT「偏差」", "ΔE*ab", "CIEDE2000"]
for i, h in enumerate(headers):
    x = cols[i]
    w = [1.2, 2.4, 2.4, 2.1, 2.3][i]
    tb(s, x, 1.95, w, 0.3, h, size=10.5, color=GOLD, bold=True, align=PP_ALIGN.CENTER if i else PP_ALIGN.LEFT)

for j, row in enumerate(M["midterm_de"]):
    y = 2.38 + j * 0.58
    if j % 2 == 0:
        rect(s, 0.8, y - 0.04, 11.6, 0.5, fill=PAPER)
    tb(s, 0.9, y, 1.1, 0.3, row["name"], size=15, color=INK, bold=True, font=SERIF)
    tb(s, 2.05, y + 0.02, 2.4, 0.25, f"{row['reference_hex']} → {row['measured_hex']}", size=10.5, color=GRAY, font=LATIN)
    tb(s, 4.55, y + 0.02, 2.4, 0.25, str(row["ppt_deviation"]), size=11, color=RED, bold=True, align=PP_ALIGN.CENTER)
    tb(s, 7.15, y + 0.02, 2.1, 0.25, str(row["de76"]), size=11, color=INK, align=PP_ALIGN.CENTER, font=LATIN)
    tb(s, 9.4, y + 0.02, 2.3, 0.25, str(row["de00"]), size=11, color=INK, bold=True, align=PP_ALIGN.CENTER, font=LATIN)

tb(s, 0.8, 6.15, 11.6, 0.3,
   "结论：用展示的 HEX 无法复现中期「偏差」列；本表只用于说明旧数字不可用，不作为新参考色。", size=11.5, color=RED)
tb(s, 0.8, 6.55, 11.6, 0.25, "注：参考/实测 HEX 来自中期 PPT 第 14 页；不是已核参考色。", size=9.5, color=MUTED)

# =============================================================================
# 18 — appendix B: file index
# =============================================================================
s = new_slide()
header(s, "附录 B", "可复核文件索引",
       "所有文件都在项目目录中；协议哈希与数据哈希分开维护。", 18)

blocks = [
    ("研究口径", [
        "README.md / data_dictionary.md",
        "analysis_plan.md / config.yaml",
        "schemas/（26）· codebook/（12）",
        "protocol_manifest.json（48 files）",
    ]),
    ("数据与候选", [
        "data/sampling_log.csv（73 行）",
        "data/manifest.json（73 files）",
        "data/formal_cases/（9 条）",
        "data/pilot_technical/ · 候选包 v1",
    ]),
    ("审计与交付", [
        "deliverables/source_audit/",
        "deliverables/final/（PPT / 流程 / 报告）",
        "analysis_tools/validate_data.py",
        "analysis_tools/validate_formal_cases.py",
        "tools/validate_protocol.py",
    ]),
]
for i, (title, lines) in enumerate(blocks):
    x = 0.8 + i * 4.0
    card(s, x, 1.95, 3.75, 3.05)
    tb(s, x + 0.25, 2.15, 3.2, 0.35, title, size=17, color=INK, bold=True)
    for j, line in enumerate(lines):
        tb(s, x + 0.25, 2.7 + j * 0.48, 3.3, 0.3, line, size=10.5, color=GRAY, font=LATIN if line.isascii() else BODY)

tb(s, 0.8, 5.35, 11.6, 0.3, "校验命令", size=11, color=GOLD, bold=True)
tb(s, 0.8, 5.65, 11.6, 0.25, "python3 analysis_tools/validate_data.py　·　python3 analysis_tools/validate_formal_cases.py",
   size=10, color=INK, font=LATIN)
tb(s, 0.8, 5.93, 11.6, 0.25, "python3 tools/validate_protocol.py　·　python3 tools/build_manifests.py",
   size=10, color=INK, font=LATIN)
tb(s, 0.8, 6.32, 11.6, 0.3, "交付物版本：研究口径 v1.0.2 · 2026-12-22 · 专业导论", size=10, color=MUTED)

# Save
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
