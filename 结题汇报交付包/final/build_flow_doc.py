#!/usr/bin/env python3
"""Build the presenter flow + per-slide script booklet (DOCX).

Uses the rendered slide previews in deliverables/final/slide_previews.
Run with the bundled Python (python-docx available).
"""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
FINAL = ROOT / "deliverables" / "final"
PREVIEWS = FINAL / "slide_previews"
OUT = FINAL / "汇报流程与逐页讲稿.docx"

NAVY = "1B3A5C"
RED = "9E2B25"
GOLD = "A8762A"
GRAY = "6B7280"
MUTED = "8A8F98"
LINE = "DCD5C8"
CREAM = "F4EFE7"
WHITE = "FFFFFF"
CN = "Hiragino Sans GB"
SERIF = "Songti SC"

SLIDES = [
    dict(n=1, title="封面", time="0:20",
         one="开场：把题目和这次结题的态度说清楚。",
         script="各位老师好，我们是专业导论小组。我们的题目是《传统色彩里的中国浪漫——从故宫·敦煌配色看现代设计中的国潮审美》。这次结题汇报，我们不急着给一个漂亮结论，先说明我们怎样把「色名」变成可核查的证据。",
         tip="指一下左侧六色竖条；不要读标题里的每个字。",
         nxt="先用一页说清这次结题的结果。"),
    dict(n=2, title="一页看懂", time="0:55",
         one="这次结题，我们交付的是研究基础设施、9 条正式案例，以及一套可复核的证据链。",
         script="先看四个数字：研究口径 1.0.2，26 张表 schema、12 个词表；9 条正式案例，T0 3/6、T1 8/18 格、T2 9/36 条；对 257,665 条检索对做了数据审计，18 格标题共现为 0。我们的结论是：正式案例还少，仍不写跨品类色差结论。",
         tip="从左到右指四张卡；在「9 条」和「3/6」各停一下。",
         nxt="为什么之前会走到「0 条正式案例」？先回到问题本身。"),
    dict(n=3, title="问题", time="0:50",
         one="同一个色名，在三个品类里到底差多少？",
         script="设计稿写「月白」，产线拿不到色值；消费者记住「天青」，却分不清偏蓝还是偏绿。传统色名已经成了公共词，但它还没有公共的色值。我们原本想用 6 个色名 × 3 个品类，来回答同名色差的问题。",
         tip="指六个工作色名时，说清楚它们是设计用色示意，不是研究结论。",
         nxt="但第一步不是采样，是核对中期数据。"),
    dict(n=4, title="中期复核", time="1:15",
         one="中期 PPT 的数字自身对不上，只能作为过程记录。",
         script="我们复核了中期 PPT 第 10、11、14 页。第一，按色名的记录数是 28，但样本张数是 26，除胭脂外都对不上。第二，第 11 页说 6 个色名里 4 个超阈值，第 14 页只有 2 个待校正，阈值到底取 2 还是 3 也没定。第三，用第 14 页展示的 HEX 复算，黛蓝的偏差 PPT 写 3.4，实际 ΔE*ab 0.85，CIEDE2000 0.68；六组都复算不出来。原始数据又找不回来，所以我们把旧结论撤回，从零重建。",
         tip="停在第三张卡，让听众看清 3.4 与 0.68 的对比；不要把旧数字复述成事实。",
         nxt="撤回之后，我们重新从「源」开始。"),
    dict(n=5, title="文献复核", time="1:00",
         one="先把引文读对，再谈颜色。",
         script="我们初步核了几条引文。天青：《天工开物》原文是「入靛缸浅染，苏木水盖」，没有「其色蓝中带紫」；竹青：《说文解字》青部只有「青」「靜」两条，没有「竹青」；朱砂：《天工开物·朱》讲水澄、研朱，没有「水飞三次」。月白是靛水微染，不是白；胭脂有《天工开物·附：燕脂》的直接线索；黛蓝还待核。文献只提供可查的语境，不能直接推出 RGB。",
         tip="指三张卡片即可，不要逐字念；右下角说明这是初步核对。",
         nxt="再把文化参照放进来，然后看研究结构。"),
    dict(n=0, title="文化参照", time="1:00",
         one="两件有出处的文化参照：故宫汝窑天青釉圆洗、敦煌第220窟药师经变。",
         script="我们补了两件有出处的文化参照。故宫这边是宋代汝窑天青釉圆洗，藏品号故00145442，故宫博物院藏；图片是馆藏资料照，不是测色图。敦煌这边是莫高窟第220窟主室北壁的药师经变，初唐，东壁有贞观十六年（642）题记；图像来自数字敦煌，是现状数字采集，20 世纪 40 年代揭去上层壁画，不是原初颜色。它们只是文化语境，不是六色名的直接出处，也不从这两张图取参考色。",
         tip="左右各指一下；把「不是色名出处」「不是标准色」说清楚。",
         nxt="有了源与文化参照，再看研究结构。"),
    dict(n=6, title="五层证据链", time="0:45",
         one="源、名、色、用、意、设计实践：每一层只回答一个能被证据支持的问题。",
         script="我们把研究拆成五层：源，回答文献与文化参照；名，回答谁在这样叫；色，回答图测到什么；用，回答颜色怎么用；意，回答文案怎么说；最后是设计实践。每一层只回答一个能被证据支持的问题；没有证据的层，不写结论。",
         tip="顺着六个卡片从左往右指；强调这是证据链，不是五个并列的小研究。",
         nxt="那什么才算「可纳入」？"),
    dict(n=7, title="纳入标准", time="0:50",
         one="核心分析只使用「明示命名 + 颜色义 + 图片可对应」的案例。",
         script="证据分两类。文献证据，看原文有没有直接以这个色名指色；案例色名证据，看商品标题、详情或包装有没有明示，或者品牌官方有没有给出。核心分析只用明示命名、语境是颜色义、图片能对应上的案例。研究者视觉归类只能做补充和设计展示，不能支撑「同名不同色」的结论。",
         tip="指底部深蓝横条；强调「视觉归类不能支撑同名结论」。",
         nxt="这些规则写进了一份冻结的口径。"),
    dict(n=8, title="研究口径 v1.0.2", time="0:55",
         one="先把口径冻结，再采样；改动必须留痕。",
         script="这是《研究口径 v1.0.2》：26 张表 schema、12 个词表、48 个协议文件。我们冻结了色差公式 CIEDE2000、Lab KMeans k=5、基线原始分辨率、RQ1b 留一商品组、四类稳健性分别报告，以及主参考色预登记。v1.0.2 只登记了一个命名变体：朱砂红 → CN06，保留原文。版本改动要记录理由、影响范围和版本号。",
         tip="不要逐条念五个规则，选两条：baseline_resolution=original 与 RQ1b；再指一下 v1.0.2 的变体登记。",
         nxt="口径之后，是管线。"),
    dict(n=9, title="技术管线", time="0:55",
         one="从原图到色值，每一步都可追溯。",
         script="管线是：原图加 SHA-256，做 ICC/EXIF 和 sRGB 转换，人工画 ROI，在 Lab 里做 k=5 的 KMeans，输出簇表，再用 CIEDE2000 与参考色比较。每次运行记录 config hash、code hash、库版本、随机种子和输入 manifest 哈希。右边是正式 T1 案例 CASE-0002 phone_yanzhi 的样例输出；它是正式案例，但无可靠参考色，不能做参考色 ΔE。",
         tip="指左边的正式 ROI 局部图和右边五条簇记录；说清楚这是 T1 正式案例。",
         nxt="技术验证做了多少？"),
    dict(n=10, title="技术验证", time="1:05",
         one="9 条正式案例已落表；还有 1 条候选待核。",
         script="正式 baseline 跑了 9 条正式案例：每张 5 个簇，共 45 个；另有 1 条候选技术试跑，5 个簇。3 项单元测试通过，重复运行主簇 ΔE00 为 0。T0 3/6，T1 8/18 格，T2 9/36 条。正式案例的主簇包括 phone_zhuqing #CDE8E1、phone_yanzhi #4C222C、phone_zhu #B13042，以及月白汉服 #E6E2DF 等；候选 hanfu_yue #C1BBB2 仍未纳入。",
         tip="先指三个绿色「正式」标签，再指一个「候选」；不要把候选说成正式案例。",
         nxt="正式案例有了，为什么还不能下跨品类结论？先看数据审计。"),
    dict(n=11, title="数据可得性审计", time="1:15",
         one="257,665 条检索对，18 格标题共现 0。",
         script="我们检查了 MM-Bench-E-Commerce 的 257,665 行 query–doc 检索对，只用商品标题做六色名 × 三品类的共现筛查，18 格都是 0。含「朱砂」的标题有 110 条，但多指材质或文玩；含「天青」的 22 条也没有和三个品类同框。Hanfu-Bench 缺可验证的色名证据，M5Product 有授权和禁止再分发限制。这是标题初筛的负结果，不等于市场不存在，但说明这条数据集路径走不通。",
         tip="先指 257,665，再指 0/18；补一句「只筛标题，不含属性/图片」。",
         nxt="那候选覆盖到底有多少？"),
    dict(n=12, title="候选覆盖", time="0:55",
         one="18 格里 8 格已定案，3 格仍有候选。",
         script="这是 6 色 × 3 品类的候选矩阵：8 格已有正式案例，3 格仍有 pending 线索，2 格已排除，5 格没有候选。T0 3/6，T1 8/18 格，T2 9/36 条；T0 还差 CN04 手机壳。",
         tip="指八格绿色「正式」；T0 3/6，T1 8/18 格，T2 9/36 条；再指 T0 两行。",
         nxt="从正式案例和候选里，我们还得到几个技术提醒。"),
    dict(n=13, title="技术提醒", time="0:55",
         one="正式案例与候选试跑暴露了四个方法问题。",
         script="第一，5 个簇不等于 5 种颜色：phone_zhuqing 正式 ROI 的 5 个簇两两 ΔE00 只有 0.30 到 1.78，主簇占 98.7%，KMeans 是把一块近乎均匀的绿色切碎。第二，旧技术 ROI 会带进白纹：phone_zhuqing 的旧 ROI 有 24.6% 是 #FFFFFF；我们已重画正式 ROI，不复用旧 mask。第三，标题和正文会打架：hanfu_yue 标题写白色，正文写月白。第四，正式案例不是结论：现在有 9 条正式案例，但 T1 只有 5/18，T0 3/6，T2 9/36 条。",
         tip="指 01 的 5 个色块和 02/03 的 ROI 局部图；这条是技术提醒，不是研究发现。",
         nxt="从正式案例和候选出发，我们做了一个设计提案，然后收束。"),
    dict(n=0, title="设计提案", time="1:10",
         one="明确标注的设计提案：同一只奶茶杯，A/B/C 三种配色依据。",
         script="这是设计转化提案，不是研究结论。我们选奶茶包装，同一只杯子、同一版式做 A/B/C。A 用中期工作色作为设计基准色，来源待核；B 用旧技术试跑主簇，不随正式案例重算，也不是奶茶样本；C 只用 B 的 HEX，只改面积和位置：底色从 50% 到 68%，纹样从 30% 到 22%，点缀从 20% 到 10%，点缀也从中间移到右下。它说明我们怎样把研究转化为设计决策，但不能当正式验证。",
         tip="先指 A、B、C 三个字母，再指 C 的小点缀；强调「提案，不是结论」。",
         nxt="所以我们的结题结论是什么？"),
    dict(n=14, title="结题结论", time="0:50",
         one="结论：现在有 9 条正式案例，但仍不足以写跨品类色差。",
         script="我们完成了研究口径 v1.0.2、可复现管线、3/3 测试、数据审计、候选包、9 条正式案例（T0 3/6、T1 8/18 格、T2 9/36 条）、两例文化参照和一页设计提案；没有可靠参考色、没有跨品类色差、没有故宫敦煌实证、没有正式设计实验。因此我们不能声称「同名不同色是常态」，也不能再用中期的旧数字。研究贡献是一套可复核的基础设施、9 条可追溯的正式案例和一个可复现的负结果。",
         tip="三列依次指；在「T0 3/6、T1 8/18 格、T2 9/36 条」停一下，最后在「结论服从证据」停两秒。",
         nxt="下一步不是加结论，而是补证据。"),
    dict(n=15, title="下一步与交付", time="0:40",
         one="下一步补证据；今天交付的是一套可复核的材料。",
         script="下一步继续补证：T0 还差 3 格，T1 还差 10 格，T2 还差 27 条；继续核 hanfu_yue 等候选。合格后落正式表。若仍无证据，就记录 gap，按口径暂停设计实验与话语分析，必要时提交 v1.0.3 修订范围或副标题。今天的交付包括结题 PPT、这份流程与逐页讲稿、结题研究报告、正式案例表（9 条；T1 8/18 格）、设计提案、研究口径 v1.0.2、数据包和来源审计。",
         tip="时间不够时，可只讲「继续补证」和「本次交付」两列。",
         nxt="谢谢，欢迎提问。"),
    dict(n=16, title="谢谢", time="0:10",
         one="停在这里，等提问。",
         script="谢谢，欢迎提问。",
         tip="停在这里；不要急着翻页。",
         nxt="—"),
    dict(n=17, title="附录 A：六组 HEX 偏差复算", time="可选",
         one="如果被问「偏差 3.4 怎么来的」，翻到这一页。",
         script="这张表是六组 HEX 的复算。复算条件是 sRGB 到 CIELAB，D65/2°，CIEDE2000 kL=kC=kH=1；我们用 Sharma 测试对校验。六组的 PPT 偏差都无法用展示的 HEX 复现，所以这些旧数字不能再用。",
         tip="附录，不主动讲；被问到再翻。",
         nxt="—"),
    dict(n=18, title="附录 B：可复核文件索引", time="可选",
         one="所有可复核文件都在这里。",
         script="协议文件、数据文件、候选包和审计报告的位置。校验命令是 validate_data、validate_protocol、build_manifests。",
         tip="附录，不主动讲。",
         nxt="—"),
]

_NEW_TIMES = {
    "封面": "0:20",
    "一页看懂": "0:45",
    "问题": "0:45",
    "中期复核": "1:05",
    "文献复核": "0:50",
    "文化参照": "1:00",
    "五层证据链": "0:40",
    "纳入标准": "0:45",
    "研究口径 v1.0.2": "0:50",
    "技术管线": "0:50",
    "技术验证": "1:00",
    "数据可得性审计": "1:10",
    "候选覆盖": "0:50",
    "技术提醒": "0:50",
    "设计提案": "1:10",
    "结题结论": "0:45",
    "下一步与交付": "0:35",
    "谢谢": "0:10",
    "附录 A：六组 HEX 偏差复算": "可选",
    "附录 B：可复核文件索引": "可选",
}
for _i, _s in enumerate(SLIDES, 1):
    _s["n"] = _i
    _s["time"] = _NEW_TIMES[_s["title"]]

PHASES = [
    ("开场与结论", "P1–P2", "1:05"),
    ("问题、复核与文化", "P3–P6", "3:40"),
    ("框架与口径", "P7–P9", "2:15"),
    ("技术与数据", "P10–P14", "4:40"),
    ("设计提案与结论", "P15–P18", "2:40"),
    ("附录（可选）", "P19–P20", "按需"),
]
TOTAL_TALK = "14:20"

QA = [
    ("中期不是有 28 条案例吗？现在有多少正式案例？",
     "中期 PPT 是过程记录；原始表、图片、脚本找不回，而且 28 条与 26 张、逐色计数、阈值和 ΔE 都对不上。按新口径，只有可回溯的正式案例才算；目前 9 条正式案例，T0 3/6、T1 8/18 格、T2 9/36 条。不是把 28 条删掉，而是它们不能作为证据。"),
    ("你们这个项目到底完成了什么？",
     "一套 v1.0.2 研究口径（26 个 schema、12 个词表、48 个协议文件）、9 条正式案例（T0 3/6，T1 8/18 格，T2 9/36 条）、可重跑取色管线（3/3 测试，重复运行 ΔE00=0）、257,665 条数据审计、17 条候选线索与 4 张候选图、来源审计报告、两例文化参照与一页设计提案。"),
    ("为什么不用现成数据集？",
     "查了 MBE 257,665 行，18 格标题共现 0；Hanfu-Bench 没有可验证的色名证据；M5Product 有授权申请和禁止再分发限制。数据集普遍缺「商品明示色名」这个字段，只能回到逐案采集。"),
    ("没有参考色，怎么算色差？",
     "没有可靠参考色就不计算参考色 ΔE；设计基准色和中期 HEX 不能当标准。正式案例只输出主簇、占比与 C*ab 等；参考色 ΔE 留空。只有同名案例之间才可做两两 ΔE00，目前样本不足。"),
    ("为什么是这 6 个色名？",
     "这是六个工作色名，不是「代表中国传统色的六个标准色」。选择是为了让研究范围可控；报告里也明确它不是穷尽性的。"),
    ("5 个簇就是 5 种颜色吗？",
     "不是。KMeans 强制 k=5；phone_zhuqing 正式 ROI 的 5 个簇两两 ΔE00 只有 0.30–1.78，主簇占 98.7%。正式分析里应结合 top1 占比、top2 ΔE00、有效颜色数等指标，不能拿簇数当配色数量。"),
    ("什么是 CIEDE2000？",
     "国际照明委员会提出的色差公式，比 ΔE*ab 更接近视觉差异。我们统一 sRGB→Lab D65/2°，kL=kC=kH=1，并用 Sharma 测试对校验实现。"),
    ("你们是不是没做出来？",
     "我们现在有 9 条正式案例，但 T0 3/6、T1 8/18 格、T2 9/36 条，样本不够，不能给跨品类色差结论；但我们完成了可复核的口径、管线、测试、数据审计与正式案例落表，并撤回了不能成立的旧结论。结论服从证据。"),
    ("故宫、敦煌在哪里？",
     "我们补了两例有出处的参照：故宫博物院藏汝窑天青釉圆洗（宋，故00145442），莫高窟第220窟主室北壁药师经变（初唐，642年题记）。前者是馆藏资料照，后者是数字敦煌现状采集、不是原初色；它们只是文化语境，不是色名出处，也不是实证。"),
    ("下一步怎么做？",
     "继续补证：T0 还差 3 格，T1 还差 10 格，T2 还差 27 条；核 hanfu_yue 等候选。合格后落正式表；18 格不足就按口径暂停设计实验与话语分析。"),
    ("为什么没有设计成果 / A2 海报？",
     "我们只做了一页明确标注的设计提案（奶茶包装 A/B/C），不是正式设计实验；A2 海报等设计成品还没做。研究结论还没成立，不能把设计提案当研究结论；正式设计转化要等合格数据。"),
]

DONT_SAY = [
    ("我们有 28 条数据。", "中期有 28 条过程记录，不能作为证据。"),
    ("4 张候选图就是样本。", "原 4 张中 3 条已转正式（T1 2、T0 1），1 条仍是候选；另有 6 条新提交已纳入。"),
    ("5 个簇就是 5 种颜色。", "KMeans 强制 k=5，簇数不等于配色数量。"),
    ("参考色是古代标准色。", "六色是设计工作色，参考色来源待核。"),
    ("同名不同色是常态。", "目前只有 9 条正式案例，不能下这个结论。"),
    ("我们什么都没做出来。", "完成了口径、管线、审计与 9 条正式案例；缺的是足够样本。"),
    ("没有正式案例就说明市场不存在。", "只是当前数据路径的负结果。"),
    ("候选转正就能下结论。", "9 条正式案例仍不足以回答跨品类色差。"),
    ("我们验证了故宫和敦煌。", "只补了两例文化参照，不是实证。"),
    ("设计提案就是设计实验。", "只是提案，不是正式设计实验。"),
]

TERMS = [
    ("图测色", "从商品图 ROI 经 Lab KMeans 得到的颜色，不是实物测量值。"),
    ("参考色", "有来源的现代文献参考色或文物实测色；设计基准色不是标准。"),
    ("核心案例", "明示命名 + 颜色义 + 图片可对应。"),
    ("T0 / T1 / T2", "6 条技术试跑 / 18 格覆盖 / 36 条目标。"),
    ("RQ1b", "Leave-One-Product-Group-Out：留出整个商品组做判别力验证。"),
    ("medoid", "组内两两 ΔE00 总和最小的真实案例主色，不是 Lab 均值。"),
    ("baseline_resolution", "original：原始 ROI 像素；不缩放、不腐蚀。"),
    ("稳健性", "ROI / clustering / compression / scaling 四类扰动分别报告，不是置信区间。"),
]


def set_font(run, name=CN, size=None, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def para(doc, text="", size=10.5, color=NAVY, bold=False, font=CN,
         space_after=4, space_before=0, line=1.18, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line
    p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r, font, size, color, bold)
    return p


def add_rich(doc, runs, size=10.5, space_after=4, space_before=0, line=1.18):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line
    for text, color, bold, font in runs:
        r = p.add_run(text)
        set_font(r, font, size, color, bold)
    return p


def page_break(doc):
    doc.add_page_break()


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)


def add_hr(doc, color=LINE, size=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def simple_table(doc, rows, widths, header=None, font_size=9.5):
    table = doc.add_table(rows=len(rows) + (1 if header else 0), cols=len(widths))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, w in enumerate(widths):
        for cell in table.columns[i].cells:
            cell.width = Inches(w)
    start = 0
    if header:
        for j, h in enumerate(header):
            cell = table.rows[0].cells[j]
            shade_cell(cell, NAVY)
            cell.paragraphs[0].text = ""
            r = cell.paragraphs[0].add_run(h)
            set_font(r, CN, font_size, WHITE, True)
        start = 1
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.rows[i + start].cells[j]
            if i % 2 == 0:
                shade_cell(cell, "FBF8F2")
            cell.paragraphs[0].text = ""
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            r = cell.paragraphs[0].add_run(str(value))
            set_font(r, CN, font_size, NAVY, j == 0)
    return table


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.6)
    sec.bottom_margin = Inches(0.55)
    sec.left_margin = Inches(0.65)
    sec.right_margin = Inches(0.65)

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = CN
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    normal.paragraph_format.space_after = Pt(4)

    # Header / footer
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("传统色彩里的中国浪漫 · 结题汇报流程")
    set_font(hr, CN, 8, MUTED)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("内部材料 · 研究口径 v1.0.2 · 2026-12-22　|　")
    set_font(fr, CN, 8, MUTED)
    add_page_number(fp)

    # ---------------- cover ----------------
    para(doc, "专业导论 · 结题汇报", 12, RED, True, space_before=48, space_after=18)
    para(doc, "传统色彩里的中国浪漫", 32, NAVY, True, SERIF, space_after=4)
    para(doc, "汇报流程与逐页讲稿", 30, RED, True, SERIF, space_after=18)
    para(doc, "从故宫 · 敦煌配色看现代设计中的国潮审美", 15, "415065", False, space_after=30)
    para(doc, "给负责汇报的同学：先看「先看这一页」，再按 P01–P20 的顺序走。", 12, GOLD, True)
    para(doc, "核心原则：结论服从证据。候选不是样本，正式案例也不等于结论，旧 PPT 不是数据。", 14, NAVY, True, space_before=16)
    doc.add_picture(str(PREVIEWS / "slide_01.png"), width=Inches(6.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(doc, "2026 年 12 月　·　研究口径 v1.0.2", 10, MUTED, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6)
    page_break(doc)

    # ---------------- front: elevator ----------------
    para(doc, "先看这一页", 24, NAVY, True, space_after=4)
    add_hr(doc)
    para(doc, "30 秒版本", 11, GOLD, True, space_before=4)
    para(doc, "我们原本想问：同一个传统色名，在手机壳、汉服、奶茶包装里，色值差多少？"
              "复核中期数据后，发现旧数字不能复算、来源不能核查，于是把研究口径冻结，重建取色管线，并做了数据可得性审计。"
              "最后：研究口径 v1.0.2、可重跑管线、257,665 条检索对审计；9 条正式案例（T0 3/6，T1 8/18 格，T2 9/36 条），仍不写跨品类色差结论。",
         12.5, NAVY, line=1.3)
    para(doc, "请记住三句话", 11, GOLD, True, space_before=10)
    for t in [
        "我们交付的是「可复核的研究基础设施」，不是三条未经证明的结论。",
        "中期 PPT 是过程记录，不能当数据；正式案例必须按证据链落表，候选仍不能当样本。",
        "正式案例只有 2 条，仍没有跨品类色差结论。结论服从证据。",
    ]:
        para(doc, "· " + t, 11.5, NAVY, space_after=3)
    para(doc, "核心数字速查", 11, GOLD, True, space_before=10)
    simple_table(doc, [
        ("研究口径", "v1.0.2；26 schema；12 codebook；48 协议文件"),
        ("数据清单", "73 个数据文件；73 条采样日志"),
        ("候选与正式", "17 条线索；4 张候选图；20 个技术簇；9 条正式案例（T0 3/6 · T1 8/18 格 · T2 9/36 条）"),
        ("数据审计", "257,665 条 query–doc 检索对；18 格标题共现 0"),
        ("T0", "3 / 6 正式案例（3 格正式 + 1 格候选待核 + 2 格已排除）"),
    ], [1.35, 5.4], font_size=9.8)
    para(doc, "本文件中的「口播」是可直接照读的讲稿；「提示」是手势、停顿与口径提醒。", 9.5, MUTED, space_before=8)
    page_break(doc)

    # ---------------- front: flow + timing ----------------
    para(doc, "15 分钟流程", 24, NAVY, True, space_after=4)
    add_hr(doc)
    para(doc, "汇报主线：问题 → 中期复核 → 源与文化 → 重建口径 → 技术验证 → 数据审计 → 设计提案 → 结论 → 下一步。", 12, NAVY, True)
    para(doc, "先讲结论，再讲我们怎么走到这里；不要把 20 页平均用力。", 11, GRAY)
    para(doc, "时间分配（讲稿总长 " + TOTAL_TALK + "；留约 40 秒到 15 分钟；问答另计）", 11, GOLD, True, space_before=8)
    simple_table(doc, [(a, b, c) for a, b, c in PHASES], [1.5, 1.3, 1.1], ["段落", "页码", "建议时长"], 9.8)
    para(doc, "10 分钟版：P1 → P2 → P4 → P6 → P11 → P12 → P13 → P15 → P16 → P17 → P18。", 10.5, NAVY, True, space_before=10)
    para(doc, "3 分钟版：P2 → P4 → P12 → P16。", 10.5, NAVY, True)
    para(doc, "30 秒版：用上面的「30 秒版本」。", 10.5, NAVY, True)
    para(doc, "如果时间不够：附录 P19–P20 不主动讲；P5、P7、P8、P9、P10、P14 可压缩为一句话。", 10, GRAY)
    doc.add_picture(str(PREVIEWS / "slide_02.png"), width=Inches(6.4))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ---------------- slide pages ----------------
    for s in SLIDES:
        para(doc, f"P{s['n']:02d} · {s['title']}", 19, NAVY, True, space_after=2)
        add_rich(doc, [(f"建议用时 {s['time']}　　", GOLD, True, CN),
                       (s["one"], GRAY, False, CN)], size=10.5, space_after=4)
        doc.add_picture(str(PREVIEWS / f"slide_{s['n']:02d}.png"), width=Inches(6.5))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        para(doc, "口播", 10, RED, True, space_before=6, space_after=1)
        para(doc, s["script"], 11, NAVY, line=1.28, space_after=4)
        para(doc, "提示｜" + s["tip"], 9.2, MUTED, space_after=1)
        para(doc, "衔接｜" + s["nxt"], 9.2, MUTED, space_after=0)
        if s["n"] < len(SLIDES):
            page_break(doc)

    # ---------------- QA ----------------
    page_break(doc)
    para(doc, "可能被问到的问题", 24, NAVY, True, space_after=4)
    add_hr(doc)
    para(doc, "回答原则：不确定就回到口径——「这个点我们目前没有可靠证据，所以没有下结论。」不要即兴编数字。", 10.5, GOLD, True)
    for i, (q, a) in enumerate(QA, 1):
        para(doc, f"Q{i}. {q}", 11.5, RED, True, space_before=6, space_after=1)
        para(doc, a, 10.3, NAVY, line=1.22, space_after=2)

    page_break(doc)
    para(doc, "不要说错 / 术语速查", 24, NAVY, True, space_after=4)
    add_hr(doc)
    para(doc, "不要这样说 → 可以这样说", 12, GOLD, True)
    simple_table(doc, DONT_SAY, [2.55, 4.2], ["不要说", "改成这样说"], 9.5)
    para(doc, "术语速查", 12, GOLD, True, space_before=10)
    simple_table(doc, TERMS, [1.55, 5.2], ["术语", "一句话"], 9.2)
    para(doc, "如果被问到不知道的细节：先承认「这个我们没核到」，再说明会如何补证据。", 10, RED, True, space_before=8)

    # ---------------- checklist ----------------
    para(doc, "现场操作清单", 24, NAVY, True, space_after=4)
    add_hr(doc)
    for t in [
        "提前打开 PPT，确认从第 1 页开始放映；本文件另存一份在手机/打印稿上。",
        "检查字体：本文件使用 Hiragino Sans GB / Songti SC；若换电脑字体被替换，以 PDF 备份为准。",
        "P1 封面 → P2 一页看懂 → P4 中期复核 → P6 文化参照 → P11 技术验证 → P12 数据审计 → P15 设计提案 → P16 结论，是必须讲到的关键节点。",
        "P19–P20 是附录，不主动翻；被问到旧偏差数字或文件位置时再翻。",
        "不要把「候选」说成「样本」，不要把「正式案例」说成「结论」，不要把「工作色」说成「参考色」，不要用中期旧数字。",
        "最后一句：「结论服从证据。谢谢，欢迎提问。」然后停住。",
    ]:
        para(doc, "□ " + t, 11.5, NAVY, space_after=5)
    para(doc, "文件索引", 12, GOLD, True, space_before=12)
    para(doc, "PPT：deliverables/final/传统色彩里的中国浪漫_结题汇报.pptx", 10, GRAY)
    para(doc, "本流程：deliverables/final/汇报流程与逐页讲稿.docx / .pdf", 10, GRAY)
    para(doc, "报告：deliverables/final/结题研究报告.docx / .pdf", 10, GRAY)
    para(doc, "来源审计：deliverables/source_audit/README.md", 10, GRAY)
    para(doc, "候选包：deliverables/traditional_color_dataset_v1/README.md", 10, GRAY)
    para(doc, "正式案例：data/formal_cases/README.md", 10, GRAY)

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
