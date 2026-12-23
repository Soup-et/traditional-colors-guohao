#!/usr/bin/env python3
"""Build the final course report DOCX from the verified project state."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from build_flow_doc import (
    CN, SERIF, NAVY, RED, GOLD, GRAY, MUTED, LINE,
    para, add_hr, simple_table, set_font, add_page_number,
)

ROOT = Path(__file__).resolve().parents[2]
FINAL = ROOT / "deliverables" / "final"
OUT = FINAL / "结题研究报告.docx"
M = json.loads((FINAL / "metrics_snapshot.json").read_text(encoding="utf-8"))


def h1(doc, text):
    return para(doc, text, 20, NAVY, True, space_before=10, space_after=6)


def h2(doc, text):
    return para(doc, text, 13.5, RED, True, space_before=8, space_after=3)


def body(doc, text, size=10.5, color=NAVY, **kw):
    return para(doc, text, size, color, line=1.3, **kw)


def bullet(doc, text):
    return para(doc, "· " + text, 10.3, NAVY, line=1.25, space_after=2)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.55)
    sec.left_margin = Inches(0.72)
    sec.right_margin = Inches(0.72)

    normal = doc.styles["Normal"]
    normal.font.name = CN
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    normal.paragraph_format.space_after = Pt(4)

    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(hp.add_run("传统色彩里的中国浪漫 · 结题研究报告"), CN, 8, MUTED)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(fp.add_run("研究口径 v1.0.2 · 2026-12-22　|　"), CN, 8, MUTED)
    add_page_number(fp)

    # ---------------- cover ----------------
    para(doc, "专业导论 · 结题研究报告", 12, RED, True, space_before=72, space_after=18)
    para(doc, "传统色彩里的中国浪漫", 30, NAVY, True, SERIF, space_after=4)
    para(doc, "从故宫 · 敦煌配色看现代设计中的国潮审美", 16, "415065", space_after=20)
    para(doc, "研究口径 v1.0.2", 18, GOLD, True, space_after=6)
    para(doc, "一次从「看起来成立」到「可以被核查」的研究重建", 15, RED, True)
    para(doc, "本报告如实记录：原始数据无法找回，项目从零重建；"
              "最终完成研究设计、技术验证、数据可得性审计与 9 条正式案例落表"
              "（T0 3/6，T1 8/18 格，T2 9/36 条）。", 11, GRAY, space_before=22)
    para(doc, "2026 年 12 月", 11, MUTED, space_before=80)
    doc.add_page_break()

    # ---------------- abstract ----------------
    h1(doc, "摘要")
    body(doc, "本研究面对的问题是：同一个传统色名，在不同设计品类中是否对应稳定的图测色。"
              "项目原计划以六色名 × 三品类为范围，结合文献考据、商品图像取色与 CIEDE2000 色差比较。"
              "复核中期材料时发现原始数据无法找回，且中期 PPT 中的样本计数、阈值与偏差不能由所展示的 HEX 复算。"
              "为此，本研究撤回旧结论，按《研究口径 v1.0.2》从零重建：冻结五层证据链（源、名、色、用、意、设计实践）"
              "与证据等级，建立 26 张数据表 schema 与 12 个受控词表，实现 Lab KMeans + CIEDE2000 的取色管线，"
              "并对公开数据集做数据可得性审计。")
    body(doc, "执行结果：9 条正式案例（T0 3/6，T1 8/18 格，T2 9/36 条）完成页面快照、来源与图片登记、"
              "正式 ROI 重画和 baseline run；正式 baseline 产出 45 个 Lab 簇，另有 1 条候选技术试跑 5 个簇；"
              "3 项单元测试通过，重复运行主簇 ΔE00 = 0；257,665 条 MBE 检索对的 18 格标题共现为 0；"
              "候选线索 17 条。由于 T0 3/6 且没有可靠参考色，本研究不报告跨品类色差结论；"
              "中期三条判断不再使用。研究的主要产出是一套可复核的研究基础设施、9 条可追溯的正式案例（T1 8/18 格），"
              "以及一个可复现的负结果。"
              "另补两例有出处的文化参照（故宫汝窑天青釉圆洗、莫高窟第220窟药师经变）"
              "和一页明确标注的奶茶包装 A/B/C 设计提案；两者均不改变正式结论。")
    body(doc, "关键词：传统色名；国潮；CIEDE2000；Lab KMeans；可复现研究；数据可得性", 10.5, GOLD, space_before=6)

    doc.add_picture(str(FINAL / "slide_previews" / "slide_02.png"), width=Inches(6.3))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(doc, "图 1　研究概览（结题汇报 PPT 第 2 页）", 8.5, MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # ---------------- 1 ----------------
    h1(doc, "1　问题与目标")
    h2(doc, "1.1　色名已经流行，色值仍缺少共识")
    body(doc, "设计稿写「月白」，产线拿不到色值；消费者记住「天青」，却分不清偏蓝还是偏绿。"
              "传统色名已经成为公共词，却还没有公共的色值。我们最初的问题是："
              "同一个传统色名，在手机壳、汉服、奶茶包装中，图测色差有多大？")
    body(doc, "我们的目标不是给传统色指定一个唯一标准，而是建立一条可核查的证据链："
              "源（文献与文化参照）→ 名（现代商品如何命名）→ 色（图测色与色差）→ 用（位置与配色结构）"
              "→ 意（文案话语）→ 设计实践。")
    h2(doc, "1.2　中期复核：先撤回不能复算的结论")
    body(doc, "中期 PPT 的数字自身对不上：第 10 页按色名的记录数为 28，第 14 页的样本张数为 26，"
              "只有胭脂一项能对上；第 11 页说 6 个色名里 4 个跨品类偏差超阈值，第 14 页只有 2 个「待校正」，"
              "而阈值取 2 还是 3 尚未确定；用第 14 页展示的 HEX 复算，黛蓝的「偏差 3.4」实际 ΔE*ab 为 0.85、"
              "CIEDE2000 为 0.68，六组偏差均无法复算。原始脚本、原始图片、28 条案例表与色卡源文件无法找回。")
    body(doc, "因此，本报告不把中期 PPT 作为实证证据，所有数字从零重建；六组复算见附录 A。")

    # ---------------- 2 ----------------
    h1(doc, "2　研究设计与方法")
    h2(doc, "2.1　五层证据链")
    body(doc, "每一层只回答一个能被证据支持的问题：源回答文献与文化参照；名回答商品如何命名；"
              "色回答图测色与色差；用回答位置、面积与配色结构；意回答文案话语；设计实践回答如何转化。"
              "没有证据的层，不写结论。")
    h2(doc, "2.2　两类证据，不能互相替代")
    simple_table(doc, [
        ("文献证据", "直接以该色名指色 / 相关工艺或颜色记载 / 研究者推定"),
        ("案例色名证据", "商品标题、详情或包装明示 / 品牌官方色名 / 研究者视觉归类"),
    ], [1.35, 5.3], ["证据类型", "等级"], 9.5)
    body(doc, "核心分析只纳入「明示命名 + 颜色义 + 图片可对应」的案例。"
              "研究者视觉归类只能用于补充分析与设计展示，不能支撑「同名不同色」的结论。", space_before=4)
    h2(doc, "2.3　采样层级与停止规则")
    simple_table(doc, [
        ("T0", "6 条", "2 色（朱砂、月白）× 3 品类", "技术试跑"),
        ("T1", "18 条", "6 色 × 3 品类 × 1", "覆盖检查"),
        ("T2", "36 条", "6 色 × 3 品类 × 2 独立案例", "正式目标"),
    ], [0.55, 0.75, 3.3, 1.7], ["层", "目标", "设计", "用途"], 9.2)
    body(doc, "任何纳入、排除、补采、缺格都先写 data/sampling_log.csv；"
              "缺格记录原因，不降低色名证据标准。若连 18 格覆盖都无法完成，暂停设计实验与话语分析。", space_before=4)
    h2(doc, "2.4　技术管线")
    for text in [
        "原图与 mask 记录 SHA-256；有 ICC 时转 sRGB，无 ICC 时记录 sRGB 假设；Alpha=0 像素排除。",
        "基线在原始图像分辨率上使用人工 ROI：不缩放、不腐蚀（baseline_resolution = original）。",
        "在 CIELAB 中做 KMeans，k=5，k-means++，n_init=20，random_state=20261221。",
        "色差统一 CIEDE2000（kL=kC=kH=1），sRGB → CIELAB 使用 D65/2°；实现用 Sharma 测试对校验。",
        "主指标 = 主簇（占比最高）对主参考色的 ΔE00；辅助指标 = 占比 ≥0.10 的簇中最近者，只作辅助；"
        "无可靠参考色时留空。",
        "每次运行记录 config hash、code hash、库版本、随机种子与输入 manifest 哈希。",
    ]:
        bullet(doc, text)
    h2(doc, "2.5　验证与边界")
    body(doc, "RQ1b 使用 Leave-One-Product-Group-Out：每次留出整个商品组，用其余案例计算各色名 medoid，"
              "再判断被留出案例最接近哪个色名；训练集缺任一色名的折记为不可完整评估。"
              "稳健性按 ROI / clustering / compression / scaling 四类扰动分别报告，另报最敏感案例；"
              "这些范围只描述已测试扰动下的稳定性，不是置信区间，也不能推断实物颜色差异。")

    # ---------------- 3 ----------------
    h1(doc, "3　执行与结果")
    h2(doc, "3.1　研究口径 v1.0.2")
    body(doc, "已冻结《研究口径 v1.0.2》：26 张数据表 schema、12 个受控词表、48 个协议文件、73 个数据文件；"
              "protocol_manifest 与 data/manifest 的哈希校验通过。v1.0.2 将「朱砂红」登记为 CN06 的命名变体"
              "（保留原文）；九机零售页面标题可作 explicit_product_text，品牌官方命名需另有证据。")
    h2(doc, "3.2　文献初步复核")
    body(doc, "按维基文库校本初步核对（最终需核纸本/校注本）：天青《天工开物·诸色质料》原文为"
              "「入靛缸浅染，苏木水盖」，没有「其色蓝中带紫」；竹青在《说文解字》青部没有条目，"
              "「青，东方色也」是「青」的释义；朱砂《天工开物·朱》讲水澄、研朱，没有「水飞三次」。"
              "月白为靛水微染，不是白；胭脂以《天工开物·附：燕脂》为直接线索；黛蓝待核。"
              "文献只提供可查语境，不能直接推出 RGB。")
    h2(doc, "3.3　文化参照：故宫与敦煌各一例")
    body(doc, "按「文化参照 ≠ 色名出处」的边界，补两件有出处的实例：故宫博物院藏 汝窑天青釉圆洗"
              "（宋，藏品号故00145442，馆藏资料照，非测色图）；莫高窟第220窟 主室北壁 药师经变"
              "（初唐，东壁存贞观十六年 642 年题记；数字敦煌现状采集，20 世纪 40 年代揭去上层壁画，非原初色）。"
              "两例只说明文化语境，不从图像取参考色，也不与六色名一一对应。"
              "图像与来源详见 deliverables/final/cultural_references.md。")
    h2(doc, "3.4　数据可得性审计")
    body(doc, "MM-Bench-E-Commerce 的公开 MBE_test.json（固定提交 ddb0b7b4…，SHA-256 已核）共 257,665 行"
              "query–doc 检索对。只用 doc_title 做六色名 × 三品类的共现筛查，18 格均为 0；"
              "含「朱砂」的标题有 110 条，但多指材质或文玩。Hanfu-Bench 缺少可验证的商品色名证据；"
              "M5Product 有授权申请与禁止再分发限制，未纳入。")
    body(doc, "这是标题初筛的负结果，不等于市场不存在；但说明现成数据集路径走不通。", 10.5, RED, bold=True)
    h2(doc, "3.5　正式案例（T0 / T1 / T2）")
    body(doc, "按 2026-12-22 的确认，第一轮 3 条（phone_zhuqing、phone_yanzhi、phone_zhu）与 Madeline 提交的 6 条"
              "合格候选纳入正式表，共 9 条；首次入库层级为 T0 3 条、T1 5 条、T2 1 条，"
              "合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条。"
              "九条均来自公开商品页，页面标题或详情明示色名，证据等级为 explicit_product_text、语境为 color；"
              "标题与主图对应已核对。零售页面明示不等于品牌官方命名；CASE-0006 来自京东 CASETIFY 官方旗舰店，"
              "证据等级按更严口径保守记为 explicit_product_text。"
              "正式 ROI 重新绘制，不复用技术试跑 mask；页面快照、来源、图片、ROI 与运行记录见 data/formal_cases/。")
    rows = []
    for c in M["formal_assets"]:
        rows.append((c["case_id"], c["color_name_id"] + " " + c["color_name"], c["hex"],
                     f"{c['share']*100:.1f}%", f"{c['C']:.1f}", f"{c['L']:.1f}",
                     f"{c['pair_dE00_min']:.2f}–{c['pair_dE00_max']:.2f}"))
    candidate_table = simple_table(doc, rows, [1.05, 0.85, 0.78, 0.65, 0.55, 0.55, 1.3],
                                   ["案例", "色名", "主簇 HEX", "占比", "C*ab", "L*", "簇间 ΔE00"], 8.3)
    for _i, _w in enumerate([1.05, 0.85, 0.78, 0.65, 0.55, 0.55, 1.3]):
        candidate_table.columns[_i].width = Inches(_w)
    body(doc, "正式 baseline run RUN-BASE-001 产出 45 个簇、9 条 case_color_metrics；reference_available=false。"
              "正式 ROI 与旧技术试跑不同，数值不得混用。当前 T0 3/6，T1 8/18 格，T2 9/36 条。", space_before=4)
    h2(doc, "3.6　候选技术试跑（仍待核）")
    body(doc, "余下 1 条候选 hanfu_yue（CN04 月白）仍是 pending；技术试跑 5 个簇。"
              "它的标题写「白色」、正文写「月白」，命名与图款对应仍待核。")
    body(doc, "Madeline 提交的 CAND-20261222-01（Redmi 月白手机壳）与 CAND-20261222-03（重回汉唐月白长袄）"
              "因主图无法单独对应月白款，已退回补证，不计入正式案例。")
    formal_keys = {c["key"] for c in M["formal_assets"]}
    rows = []
    for c in M["candidate_assets"]:
        if c["key"] in formal_keys:
            continue
        rows.append((c["key"], c["color_name_id"] + " " + c["color_name"], c["hex"],
                     f"{c['share']*100:.1f}%", f"{c['C']:.1f}", f"{c['L']:.1f}",
                     f"{c['pair_dE00_min']:.2f}–{c['pair_dE00_max']:.2f}"))
    candidate_table = simple_table(doc, rows, [1.25, 0.85, 0.78, 0.65, 0.55, 0.55, 1.3],
                                   ["候选", "色名", "主簇 HEX", "占比", "C*ab", "L*", "簇间 ΔE00"], 8.3)
    for _i, _w in enumerate([1.25, 0.85, 0.78, 0.65, 0.55, 0.55, 1.3]):
        candidate_table.columns[_i].width = Inches(_w)
    body(doc, "技术试跑提醒：旧技术试跑 phone_zhuqing 的 ROI 含 24.6% #FFFFFF，已重画正式 ROI，不复用。"
              "hanfu_yue 的标题写「白色」、正文写「月白」。候选仍不能进入研究结论。", space_before=4)
    h2(doc, "3.7　候选覆盖")
    body(doc, "候选线索 17 条、候选图 4 张。按 6 色 × 3 品类矩阵：8 格已有正式案例"
              "（CN01 手机壳、CN02 手机壳、CN03 汉服、CN04 汉服、CN05 手机壳/汉服、CN06 手机壳/汉服），"
              "3 格有 pending 线索，2 格（奶茶包装的 CN04 月白、CN06 朱砂）已排除，5 格无候选；"
              "T0 六格中 3 格正式、1 格候选待核、2 格已排除，T0 3/6；T1 8/18 格；T2 9/36 条；"
              "每格达到 2 条 1/18 格；品类分布为手机壳 4、汉服 5、奶茶包装 0。")
    h2(doc, "3.8　设计提案：同版式 A/B/C（非研究结论）")
    body(doc, "为回应设计实践要求，另做一页奶茶包装 A/B/C 设计提案：A 用中期工作色作设计基准色（来源待核）；"
              "B 用旧技术试跑主簇（不随正式案例重算，非奶茶样本）；C 只用 B 的 HEX，仅调整面积与位置"
              "（底色 50%→68%，纹样 30%→22%，点缀 20%→10%）。同版式、同一示例产品「桂香乌龙」。"
              "它是设计提案，不是正式设计实验，不进入研究结论。")
    body(doc, "已有 9 条正式案例（T0 3/6、T1 8/18 格、T2 9/36 条）；没有可靠主参考色、没有跨品类色差、没有故宫/敦煌实证、"
              "没有正式设计实验（仅一页提案）。本报告只能报告方法、数据可得性、9 条正式案例与设计提案。")

    # ---------------- 4 ----------------
    h1(doc, "4　讨论")
    h2(doc, "4.1　中期数字为什么不能收尾")
    rows = [(r["name"], f"{r['reference_hex']} → {r['measured_hex']}", str(r["ppt_deviation"]),
             str(r["de76"]), str(r["de00"])) for r in M["midterm_de"]]
    simple_table(doc, rows, [0.6, 1.85, 1.0, 0.85, 1.15],
                 ["色名", "参考 → 实测", "PPT 偏差", "ΔE*ab", "CIEDE2000"], 8.8)
    body(doc, "用展示的 HEX 无法复现中期「偏差」列；本表只用于说明旧数字不可用，不作为新参考色。", 9.5, RED)
    h2(doc, "4.2　贡献与边界")
    body(doc, "贡献：一套可复核的研究口径与数据结构；一条可重跑的取色管线；一次可复现的数据可得性审计；"
              "9 条可追溯的正式案例（T1 8/18 格）；一个诚实、可复核的负结果。")
    body(doc, "边界：已有 9 条正式案例（T0 3/6、T1 8/18 格、T2 9/36 条），但 T0 仍差 3/6，因此不能回答「同名跨品类色差有多大」；"
              "没有可靠参考色，因此不做参考色 ΔE；文化参照层仅补两例有出处的参照，仍不是实证；"
              "设计实验未开始，仅有一页设计提案。本研究不把候选图、设计用色、文化参照或中期旧数字当作结论。")

    # ---------------- 5 ----------------
    h1(doc, "5　结论与下一步")
    body(doc, "结论：在合格案例出现之前，我们不写跨品类色差结论。"
              "本项目完成了研究口径、可复现管线、测试、数据审计、候选包、9 条正式案例、两例文化参照与一页设计提案，"
              "并将「找不到足够合格样本」转化为一条可复现的负结果。")
    body(doc, "下一步：继续补证——T0 还差 3 格、T1 还差 10 格、T2 还差 27 条；核 hanfu_yue 等候选；"
              "合格后落正式表并更新数据清单。"
              "若 18 格覆盖仍无法完成，按口径暂停设计实验与话语分析，必要时提交 v1.0.3 修订范围或副标题。")
    body(doc, "若未来补到更多正式案例，首先应锁定主参考色（每色名最多一条 is_primary_reference=true），"
              "再计算主簇与参考色的 ΔE00、同色名内两两 ΔE00 与 RQ1b 判别力；"
              "在此之前，所有「同名不同色」的判断都只能停留在待核状态。")

    # ---------------- references ----------------
    h1(doc, "参考来源")
    refs = [
        "宋应星《天工开物·诸色质料》《天工开物·朱》《天工开物·附：燕脂》，维基文库校本："
        "https://zh.wikisource.org/wiki/天工開物/諸色質料；/朱；/附：燕脂（初步核对，非终校）",
        "《说文解字》卷五（含青部），维基文库：https://zh.wikisource.org/wiki/說文解字/05",
        "MM-Bench-E-Commerce：https://huggingface.co/datasets/Daoze/MM-Bench-E-Commerce"
        "（MBE_test.json，固定提交 ddb0b7b4d66d2be2a63c34a8cf70702978a506ac）",
        "Hanfu-Bench：https://huggingface.co/datasets/lizhou21/hanfu-bench",
        "M5Product 使用条款：https://github.com/Xiaodongsuper/M5Product_dataset/blob/main/terms_of_use.html",
        "Sharma, Wu, Dalal (2005), The CIEDE2000 color-difference formula: implementation notes, "
        "supplementary test data, and mathematical observations.",
        "故宫博物院：汝窑天青釉圆洗（官方藏品页，故00145442），"
        "https://www.dpm.org.cn/collection/ceramic/227122.html",
        "故宫博物院数字文物库：汝窑天青釉圆洗（故00145442），"
        "https://digicol.dpm.org.cn/cultural/detail?id=563375785cf248cb9e2a38728904abc3&source=6",
        "数字敦煌：莫高窟第220窟，敦煌研究院，"
        "https://www.e-dunhuang.com/cave/10.0001/0001.0001.0220",
        "敦煌研究院：莫高窟第220窟，https://www.dha.ac.cn/info/1425/3598.htm"
        "（该页写 1943 年剥离；数字敦煌页写 1944 年；本报告用「20 世纪 40 年代」）。",
        "九机商品页：phone_zhuqing https://www.9ji.com/product/191389；"
        "phone_yanzhi https://www.9ji.com/product/505581；"
        "phone_zhu（T0，朱砂红）https://www.9ji.com/product/485793。",
        "项目内：deliverables/source_audit/README.md；deliverables/final/literature_audit.md；"
        "deliverables/final/cultural_references.md；deliverables/final/design_proposal.md；"
        "data/formal_cases/README.md；deliverables/final/metrics_snapshot.json。",
    ]
    for ref in refs:
        para(doc, "· " + ref, 9.3, GRAY, line=1.2, space_after=2)
    body(doc, "说明：中期 PPT 仅作为过程记录，不作为本报告的实证来源。", 9.5, MUTED)

    # ---------------- appendix ----------------
    doc.add_page_break()
    h1(doc, "附录 A　18 格候选覆盖矩阵")
    # build matrix from snapshot
    cat_names = {"phone_case": "手机壳", "hanfu": "汉服", "milk_tea_packaging": "奶茶包装"}
    color_names = ["天青", "竹青", "黛蓝", "月白", "胭脂", "朱砂"]
    formal_cells = {}
    for x in M["formal_cases"]["cells"]:
        formal_cells.setdefault((x["color_name_id"], x["category"]), []).append(x["tier"])
    rows = []
    for i in range(1, 7):
        cid = f"CN{i:02d}"
        name = color_names[i - 1]
        vals = []
        for cat in ["phone_case", "hanfu", "milk_tea_packaging"]:
            st = M["catalog"]["cells"][f"{cid}|{cat}"]
            if (cid, cat) in formal_cells:
                tiers = sorted(formal_cells[(cid, cat)], key=lambda t: int(t[1:]))
                vals.append("正式 " + "/".join(tiers))
            elif any(s in {"pending", "pending_review"} for s in st):
                vals.append("候选")
            elif st == ["excluded"]:
                vals.append("排除")
            else:
                vals.append("—")
        rows.append((cid, name, *vals))
    simple_table(doc, rows, [0.6, 0.8, 1.3, 1.3, 1.3], ["ID", "色名", "手机壳", "汉服", "奶茶包装"], 9.3)
    body(doc, "8 格正式（合并覆盖 T1 8/18 格；每格达到 2 条 1/18 格）、3 格候选、2 格排除、5 格无候选；"
              "T0 3/6、T1 8/18 格、T2 9/36 条。", 9.5, GRAY)

    h2(doc, "附录 B　可复核文件")
    for text in [
        "研究口径：README.md、data_dictionary.md、analysis_plan.md、config.yaml、schemas/、codebook/、protocol_manifest.json",
        "数据：data/sampling_log.csv、data/manifest.json、data/pilot_technical/、data/formal_cases/、data/corrections.md",
        "候选包：deliverables/traditional_color_dataset_v1/（17 条线索、4 张图、20 个技术簇）",
        "文化参照与设计提案：deliverables/final/cultural_references.md、design_proposal.md",
        "审计与流程：deliverables/source_audit/、deliverables/final/、analysis_tools/validate_data.py",
        "校验：python3 analysis_tools/validate_data.py；python3 analysis_tools/validate_formal_cases.py；"
        "python3 tools/validate_protocol.py；python3 tools/build_manifests.py",
    ]:
        bullet(doc, text)

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
