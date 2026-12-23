# 结题汇报交付包 · 使用说明

> 2026 年 12 月　|　研究口径 v1.0.2　|　专业导论

这是最终交付目录。建议按以下顺序使用：

1. 先读 **《汇报流程与逐页讲稿》**（PDF 或 DOCX）：它把 20 页 PPT 拆成 15 分钟流程、逐页口播、提示与衔接，并附 11 个问答、易错说法、术语速查和现场清单。
2. 再打开 **《传统色彩里的中国浪漫_结题汇报.pptx》**：20 页，含 2 页可选附录。PPT 的备注栏也写有同一段口播。
3. 需要看完整论证时读 **《结题研究报告》**：10 页，含摘要、方法、结果、讨论、参考来源与附录。

## 文件

| 文件 | 说明 |
|---|---|
| `传统色彩里的中国浪漫_结题汇报.pptx` | 结题汇报 PPT，20 页，含逐页备注 |
| `传统色彩里的中国浪漫_结题汇报.pdf` | PPT 的 PDF 备份（防字体替换） |
| `汇报流程与逐页讲稿.docx` | 汇报流程 + 逐页讲稿（27 页，含每页幻灯片缩略图） |
| `汇报流程与逐页讲稿.pdf` | 同上，PDF 阅读版 |
| `结题研究报告.docx` | 结题研究报告（10 页） |
| `结题研究报告.pdf` | 同上，PDF 版 |
| `slide_previews/` | 20 张 1334×751 幻灯片预览 |
| `figures/` | 候选图、ROI 局部图、文化参照图 |
| `metrics_snapshot.json` | 本交付包引用的数字快照（由脚本从当前文件计算） |
| `../data/formal_cases/` | 9 条正式案例；合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条（首次入库 3/5/1）：页面快照、新 ROI、正式 baseline run、证据与图片登记 |
| `literature_audit.md` | 六色文献线索的初步复核 |
| `cultural_references.md` | 故宫与敦煌两例文化参照的出处、图像状态与边界 |
| `design_proposal.md` | 奶茶包装 A/B/C 设计提案的色值、面积与边界 |
| `outline.md` | 内容大纲（工作稿） |
| `SHA256SUMS.csv` | 本目录文件的 SHA-256 校验清单 |
| `build_*.py`、`make_figures.py`、`add_speaker_notes.py` | 生成脚本，可复现 |

## 15 分钟怎么走

- **必须讲到的关键节点**：P1 封面 → P2 一页看懂 → P4 中期复核 → P6 文化参照 → P11 技术验证 → P12 数据审计 → P15 设计提案 → P16 结论。
- **讲稿目标时长 14:20**，留约 40 秒到 15 分钟；问答另计；附录 P19–P20 不主动讲。
- **10 分钟版**：P1 → P2 → P4 → P6 → P11 → P12 → P13 → P15 → P16 → P17 → P18。
- **3 分钟版**：P2 → P4 → P12 → P16。
- **30 秒版**：见《汇报流程与逐页讲稿》第 2 页。

## 口径提醒（讲的时候不要说错）

- 中期 PPT 的 28 条 / 26 张 / 130 条只是过程记录，**不是数据**。
- 原候选包 4 张图中 3 条已转正式（T1 2、T0 1）；另有 6 条来自新提交；当前 9 条正式案例。
- 5 个簇不等于 5 种颜色；KMeans 是强制 k=5。
- 六个工作色是设计用色示意，不是「古代标准色」；没有可靠参考色。
- 目前正式案例 **9 条（T0 3/6 · T1 8/18 格 · T2 9/36 条）**；仍不能声称「同名不同色是常态」。
- 每格达到 2 条 **1/18 格**；品类分布：手机壳 4、汉服 5、奶茶包装 0；首次入库层级 3/5/1。
- 文化参照只补了两例（故宫汝窑天青釉圆洗、莫高窟第220窟药师经变），不是实证；引用要说明图像状态与权利。
- 设计提案（P15）只作展示，不是正式设计实验，不进入研究结论。
- 结论服从证据。

## 复现与校验

在项目根目录运行：

```bash
python3 analysis_tools/validate_data.py
python3 analysis_tools/validate_formal_cases.py
python3 tools/validate_protocol.py
python3 deliverables/final/build_metrics_snapshot.py
python3 deliverables/final/make_figures.py
python3 deliverables/final/build_deck.py
python3 deliverables/final/build_flow_doc.py
python3 deliverables/final/build_report.py
python3 deliverables/final/add_speaker_notes.py
```

生成 PDF 时，用 office 转换工具将三个 DOCX/PPTX 转出；已生成的 PDF 与 PPTX/DOCX 在同目录。

- 研究口径：`../analysis_plan.md`、`../data_dictionary.md`、`../config.yaml`
- 协议哈希：`../protocol_manifest.json`（48 个文件）
- 数据哈希：`../data/manifest.json`（73 个文件）
- 来源审计：`../deliverables/source_audit/`
- 候选数据包：`../deliverables/traditional_color_dataset_v1/`
- 正式案例：`../data/formal_cases/`（9 条：T0 3/6、T1 8/18 格、T2 9/36 条）

**注意**：PPT 使用 Hiragino Sans GB / Songti SC；换到没有这些字体的机器可能被替换。已附 PDF 备份。所有候选图、文化参照图仅用于课堂研究核验，公开展示或再分发前须核查原权利人授权。

## 待你们确认（未写入封面）

- 组号：中期 PPT 第 20 页写「第 3 小组」，第 1 页讲稿备注写「第 5 组」，现有材料冲突，暂未写入封面。
- 成员姓名与分工：现有文件里没有成员名单，未编造；确认后补到封面/分工页即可。
