#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
NAVY = RGBColor(0x1B, 0x3A, 0x5C)
RED = RGBColor(0x9E, 0x2B, 0x25)
GOLD = RGBColor(0xA8, 0x76, 0x2A)
GRAY = RGBColor(0x6B, 0x72, 0x80)
INK = RGBColor(0x23, 0x2B, 0x35)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CN = "Hiragino Sans GB"
SERIF = "Songti SC"


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_cell_text(cell, text, size=9.5, color=INK, bold=False, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    run = p.add_run(str(text))
    run.font.name = CN
    run._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def body(doc, text, size=10.5, color=INK, bold=False, before=0, after=3, indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.25
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(text)
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.bold = bold
    return p


def bullet(doc, text, size=10.5, color=INK):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.2
    r = p.add_run(text)
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(size)
    r.font.color.rgb = color
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(15)
    r.bold = True
    r.font.color.rgb = NAVY
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(11.5)
    r.bold = True
    r.font.color.rgb = RED
    return p


def table(doc, rows, widths, header=True, font_size=9.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            if header and i == 0:
                shade(cell, "1B3A5C")
                set_cell_text(cell, val, size=font_size, color=WHITE, bold=True)
            else:
                if i % 2 == 0:
                    shade(cell, "F4EFE7")
                set_cell_text(cell, val, size=font_size)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    return t


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)


def main():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = CN
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    normal.font.size = Pt(10.5)

    # header / footer
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("正式案例补充采集任务书 · 研究口径 v1.0.2")
    hr.font.name = CN
    hr._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    hr.font.size = Pt(8)
    hr.font.color.rgb = GRAY
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("专业导论结题小组 · 2026-12-22　|　")
    fr.font.name = CN
    fr._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    fr.font.size = Pt(8)
    fr.font.color.rgb = GRAY
    add_page_number(fp)

    # title block
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(26)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("正式案例补充采集任务书")
    r.font.name = SERIF
    r._element.rPr.rFonts.set(qn("w:eastAsia"), SERIF)
    r.font.size = Pt(28)
    r.bold = True
    r.font.color.rgb = NAVY

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("《传统色彩里的中国浪漫》结题研究")
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(15)
    r.font.color.rgb = RED
    r.bold = True

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("2026-12-22　·　研究口径 v1.0.2　·　第一轮截止 2026-12-25 22:00")
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(10)
    r.font.color.rgb = GRAY

    body(doc, "我们想请你帮忙找“正式案例”：公开商品页上，商品标题或详情明确写出一个传统色名，"
              "并且主图能对应上这一颜色款。你负责找页面、留快照、交主图和填写模板；"
              "我们负责复核、画正式 ROI、跑 baseline，并决定是否计入正式案例。"
              "你不需要写结论、做 PPT、跑分析，也不需要购买商品。", size=12, color=NAVY, bold=True, after=8)

    h1(doc, "1　任务目标与当前缺口")
    body(doc, "当前已有 3 条正式案例：CN02 竹青手机壳、CN05 胭脂手机壳（T1），"
              "CN06 朱砂手机壳（T0，原文“朱砂红”，v1.0.2 命名变体）。"
              "按研究口径：T1 覆盖 2/18 格，T0 覆盖 1/6 格。")
    body(doc, "第一轮建议提交 6 条合格候选，其中至少 3 条来自 T0 的三个未定案格：")
    table(doc, [
        ("优先级", "要找的格子", "当前状态"),
        ("T0 最高", "CN04 月白 · 手机壳", "已有候选，未定案"),
        ("T0 最高", "CN04 月白 · 汉服", "已有候选，未定案"),
        ("T0 最高", "CN06 朱砂 · 汉服", "已有候选，未定案"),
        ("T1 补缺", "其余未定案格（见附录 A）", "部分有候选、部分无候选"),
        ("暂不重复", "CN04 / CN06 奶茶包装", "已排除；除非有一手新证据"),
    ], [2.2, 7.3, 7.5], font_size=9.6)
    body(doc, "已有候选的格子可以继续核，但优先找新线索。每个格子最多提交 2 条，避免重复。", size=9.8, color=GRAY)

    h1(doc, "2　什么才算“正式案例”")
    body(doc, "一个案例 = 同一品牌 + 同一商品（同一款式/版型）+ 同一被命名的颜色款式。"
              "必须同时满足下面五条；缺一条就先按“候选”处理，不要硬写成正式。")
    for t in [
        "明确命名：商品标题、详情页、包装文字或品牌官方色卡直接写出这个色名。保留原文，不改写。",
        "颜色义：这个词在语境里指的是颜色，不是工艺、产地、人物、比喻或商品系列名。",
        "图片能对应：主图是同一品牌、同一款式、同一颜色款；若有颜色选项，要能看出选的是哪个色。",
        "来源可追溯：公开可访问的商品页 URL，保存完整页面快照，记录访问日期。",
        "品类在范围内：手机壳、汉服、奶茶包装；其他品类不收。",
    ]:
        bullet(doc, t)
    body(doc, "零售页面标题明示可算 explicit_product_text；品牌官方命名需另有证据（官方色卡、规格或官方账号）。"
              "研究者自己看图归类、媒体报道、文章提到、没有商品链接的色卡，都不算。", size=10, color=NAVY)
    body(doc, "找不到可靠主参考色不影响它先成为正式案例；但不要自己编参考色，也不要拿设计工作色当标准。", size=9.8, color=GRAY)

    h1(doc, "3　你要交什么")
    body(doc, "请把每一轮提交打包成一个文件夹，结构如下：")
    table(doc, [
        ("位置", "文件", "要求"),
        ("批次根目录", "submission.csv", "每条候选一行，字段见随附模板"),
        ("CAND-日期-01/", "snapshot.html 或 snapshot.pdf", "完整页面；能看到标题、色名、URL；不要只截一小块"),
        ("CAND-日期-01/", "main.jpg / main.png / main.webp", "原始主图；不要用网页截图代替；不要改成别的颜色款"),
        ("CAND-日期-01/", "notes.md", "3–6 行：色名原文在哪里、图片怎么对应、还有什么不确定"),
    ], [3.2, 5.6, 8.2], font_size=9.6)
    body(doc, "submission.csv 至少要有：candidate_id、color_name_id、category、brand、product_name、"
              "color_variant_text（原文）、listing_title_raw（原文）、platform、product_url、"
              "source_type、evidence_level、source_field、title_main_image_match、snapshot_file、"
              "image_file、notes、submitted_by、submitted_at。随附表头模板、填写示例和字段取值说明；"
              "也可以用带下拉选项的 XLSX 模板。", size=9.5, color=GRAY)
    body(doc, "关键字段请用英文枚举：category 填 phone_case / hanfu / milk_tea_packaging；"
              "source_type 填 product_page / brand_official_page / package_photo / other；"
              "evidence_level 填 explicit_product_text / official_brand_color_name；"
              "source_field 填 title / detail_text / package_text / brand_color_chart / image_text / other；"
              "title_main_image_match 填 yes / no / uncertain。", size=9.3, color=NAVY)
    body(doc, "命名示例：CAND-20261223-01。正式 CASE 编号由研究组复核后分配，不要自己占用 CASE 编号。", size=9.5, color=GRAY)

    h1(doc, "4　验收标准")
    body(doc, "满足下面 8 条，才算“可进入复核”的合格候选：")
    for t in [
        "品类是手机壳、汉服或奶茶包装；",
        "商品标题/详情/包装/品牌官方页有明确色名，原文可复制；",
        "色名是颜色义，不是“黛蓝苑”之类的商品名或比喻；",
        "主图与这一颜色款对应，不是同款另一色；",
        "有公开 URL，页面能打开；",
        "有完整页面快照（HTML/PDF/全页截图），包含标题与色名；",
        "主图是原始图片文件，不是网页截图；",
        "不是已有正式案例的重复，也不是旧候选的重复提交。",
    ]:
        bullet(doc, t)
    body(doc, "合格候选由研究组分配正式 CASE 编号、画新的正式 ROI、跑 baseline 后，才计入正式案例。"
              "你提交了不等于已经计入；不合格会退回并写明原因，可以补证据后再交。", size=10, color=RED, bold=True)

    h1(doc, "5　不建议交 / 不要做")
    for t in [
        "只发一条链接，没有快照和主图；",
        "只有文章、测评、小红书/微博帖子提到色名，没有商品页；",
        "色名只是商品名的一部分，实际不是颜色义（例如“黛蓝苑”需要先核）；",
        "用同款另一颜色的图片、模特图或 AI 生成图代替主图；",
        "从旧 PPT、旧报告或二手转载里抄数字；",
        "自己把“月白”改成“白色”、把“朱砂红”改成“朱砂”后提交；变体要保留原文，由研究组确认；",
        "为了凑数量，把不确定的候选写成确定。",
    ]:
        bullet(doc, t)
    body(doc, "如果拿不准，照实标 title_main_image_match=uncertain，并在 notes 里写清楚。"
              "不确定比编造有用。", size=10, color=GOLD, bold=True)

    h1(doc, "6　建议的找法")
    body(doc, "先找零售商品详情页（品牌旗舰店、京东/天猫商品页、品牌官网），再看商品标题和颜色选项。"
              "搜索时把色名和品类一起搜，例如“月白 手机壳”“月白 汉服 道袍”“朱砂 汉服 长褙子”“胭脂 手机壳”。"
              "可用的检索变体见下表；未登记的变体先保留原文并问研究组。")
    table(doc, [
        ("ID", "工作色名", "检索词示例"),
        ("CN01", "天青", "天青 / 天青色"),
        ("CN02", "竹青", "竹青 / 竹青色"),
        ("CN03", "黛蓝", "黛蓝 / 黛蓝色"),
        ("CN04", "月白", "月白 / 月白色"),
        ("CN05", "胭脂", "胭脂 / 燕脂"),
        ("CN06", "朱砂", "朱砂 / 朱砂色 / 辰砂 / 朱砂红"),
    ], [1.6, 2.6, 8.6], font_size=9.5)
    body(doc, "可以优先接着核这两条已有线索：钟灵记 星辰 立领衬衣 ZLJ812 月白（CN04 汉服，"
              "https://wiki.smzdm.com/p/81zxprn/）和 镜水桐光 重雪 方领半袖 CX001 胭脂（CN05 汉服，"
              "https://wiki.smzdm.com/p/d1po446/）。它们来自什么值得买商品资料页，不是品牌官方页；"
              "先确认标题与主图的对应关系，再按模板提交。", size=9.6, color=GRAY)

    h1(doc, "7　任务量、时限与提交")
    body(doc, "第一轮截止：2026-12-25（周五）22:00。建议提交 6 条合格候选："
              "先交 3 条 T0 优先格，再补 3 条 T1。如果时间不够，先交 1–3 条完整的也可以，先交先审。")
    body(doc, "提交给：项目整合同学（群内 @ 项目整合同学，或直接私发）。"
              "打包文件名：正式案例候选_提交者_日期.zip。如果拿不准，先在群里问，不要自己改口径。")
    body(doc, "记住一句话：一条完整证据包，胜过十条只有链接的“看起来像”。", size=12, color=RED, bold=True, before=8)
    h2(doc, "提交前 30 秒自检")
    for t in [
        "颜色名原文在商品标题或详情里，不是商品名或比喻；",
        "主图是同一颜色款，不是同款另一色；",
        "有公开 URL 和完整页面快照；",
        "图片是原始图片文件，不是网页截图；",
        "文件夹结构正确，submission.csv 一行一条；",
        "不确定的地方写在 notes 里。",
    ]:
        body(doc, "□  " + t, size=10, after=1, indent=0.3)

    doc.add_page_break()
    h1(doc, "附录 A　当前 18 格矩阵")
    body(doc, "状态按 2026-12-22 当前数据；正式案例 3 条（T1 2、T0 1），候选 7 格，排除 2 格，无候选 6 格。", size=9.8, color=GRAY)
    rows = [("ID", "色名", "手机壳", "汉服", "奶茶包装")]
    matrix = list(csv.DictReader((OUT / "当前18格矩阵.csv").open(encoding="utf-8-sig")))
    by = {(r["color_name_id"], r["category"]): r["current_status"] for r in matrix}
    for i in range(1, 7):
        cid = f"CN{i:02d}"
        rows.append((cid, matrix[(i - 1) * 3]["color_name"], by[(cid, "phone_case")], by[(cid, "hanfu")], by[(cid, "milk_tea_packaging")]))
    table(doc, rows, [1.3, 2.0, 4.3, 4.3, 4.3], font_size=9.0)
    body(doc, "优先级：T0 优先 = CN04 手机壳、CN04 汉服、CN06 汉服；"
              "CN04/CN06 奶茶已排除，除非有一手新证据；其余为 T1 补缺或无候选。", size=9.5, color=GRAY)

    h1(doc, "附录 B　三条现有正式案例（格式示例）")
    table(doc, [
        ("案例", "色名 / 品类", "页面标题明示", "来源"),
        ("CASE-0001", "CN02 竹青 / 手机壳", "猿气 iPhone 14系列 MagSafe磁吸 水墨系列 苹果保护壳 竹青", "九机 product/191389"),
        ("CASE-0002", "CN05 胭脂 / 手机壳", "乐物 iPhone 18 Pro/17 Pro Qsoft系列肤感硅胶旋转支点磁吸保护壳 胭脂", "九机 product/505581"),
        ("CASE-0003", "CN06 朱砂 / 手机壳", "图拉斯 iPhone 17 Pro Max 旋转支点 Q3Mono系列硅胶保护壳 朱砂红", "九机 product/485793"),
    ], [2.2, 2.5, 7.6, 3.6], font_size=8.8)
    body(doc, "这三条都保存了页面快照、主图、来源、证据等级，并重新画了正式 ROI；"
              "零售页面明示只算 explicit_product_text，不等于品牌官方命名。", size=9.3, color=GRAY)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    r = p.add_run("随附文件：正式案例候选提交模板.csv　·　当前18格矩阵.csv　·　本任务书 DOCX/PDF")
    r.font.name = CN
    r._element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    r.font.size = Pt(9)
    r.font.color.rgb = GRAY

    out = OUT / "正式案例补充采集任务书.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
