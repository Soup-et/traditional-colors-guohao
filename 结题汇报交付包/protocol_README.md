# 传统色彩里的中国浪漫 · 《研究口径 v1》

> 版本 `1.0.2`　|　冻结日期 `2026-12-21`　|　修订日期 `2026-12-22`　|　状态 `frozen`  
> 数据状态：`rebuild_from_zero`（原始数据无法找回，从零重建）

这是**研究口径与可复核工作数据**，不是研究结论。当前工作区已有 9 条正式案例（合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条；首次入库层级 3/5/1，含图片、ROI、色值与证据链）和 4 张候选图；没有可靠参考色、跨品类色差结论或设计成品。中期 PPT 中的 28 条、26 张、130 条、色差与结论只作待核查的历史记录，**不作为证据，不录入数据表**。

## 先读这五份

| 文件 | 作用 |
|---|---|
| [data_dictionary.md](data_dictionary.md) | 字段、ID、实体关系、纳入/排除规则、停止规则 |
| [analysis_plan.md](analysis_plan.md) | 五层研究结构、RQ0–RQ5、指标、RQ1b 验证、稳健性、结论边界、修订记录 |
| [config.yaml](config.yaml) | 已冻结的方法参数；数据依赖项先留 `null`，到指定时点再锁定 |
| [schemas/README.md](schemas/README.md) | 26 张数据表的 JSON Schema 索引与关键约束 |
| [codebook/README.md](codebook/README.md) | 文献证据、色名证据、语境、位置、话语等受控词表 |

其他：

- [sampling_log.csv](sampling_log.csv) — 冻结的空表头模板（18 列），**不要写入数据**。
- [data/sampling_log.csv](data/sampling_log.csv) — 实际检索、筛选、纳入、排除、缺格日志（当前仅有表头）。
- [data/README.md](data/README.md) — 数据工作区说明。
- [protocol_manifest.json](protocol_manifest.json) — 协议冻结文件的 SHA-256 清单。
- [data/manifest.json](data/manifest.json) — 数据文件的独立 SHA-256 清单。
- [tools/validate_protocol.py](tools/validate_protocol.py) — 只依赖标准库的结构校验脚本。
- [tools/build_manifests.py](tools/build_manifests.py) — 重新生成协议与数据清单。

协议文件与数据文件分开：**冻结模板属于协议**，实际记录属于 `data/`。向 `data/sampling_log.csv` 写入记录后，运行 `python3 tools/build_manifests.py` 更新数据清单；协议清单不受影响。

## 研究主线

**源 → 名 → 色 → 用 → 意 → 设计实践**

- RQ0 文献考据、故宫/敦煌文化参照（研究基础，不当作假设检验）
- RQ1 同名图测色分布与色差；RQ1b 色名对图测色的判别力
- RQ2 彩度、明度、面积与设计位置
- RQ3 三个品类的配色结构差异
- RQ4 商品文案如何赋予传统色名文化意义
- RQ5 依据上述发现构建并验证现代设计配色方案

完整表述与“不能声称”的边界见 [analysis_plan.md](analysis_plan.md) 第 2 节。

## 已冻结的关键口径

- **两类证据分开**：文献证据（direct_color_name / related_craft_or_color_record / researcher_inference）与案例色名证据（explicit_product_text / official_brand_color_name / researcher_visual_assignment）是两个独立维度。
- **核心分析**只使用明示命名且语境为颜色义的案例；研究者视觉归类只作补充。
- **三层采样**：T0＝6 条技术试跑（CN06 朱砂、CN04 月白 × 3 品类）；T1＝18 格覆盖；T2＝36 条目标。18 格覆盖做不到时暂停设计实验与话语分析。
- **RQ1b**＝Leave-One-Product-Group-Out；medoid 取组内两两 ΔE00 总和最小的真实案例主色，并列按 `case_id` 升序；训练集缺任一色名的折标为不可完整评估，不计入主混淆矩阵。
- **稳健性**按 ROI / clustering / compression / scaling 四类分别报告，另报最敏感案例；不是置信区间，也不能推断实物色差。
- **基线分辨率**：`baseline_resolution: original`——原始 ROI 像素，不缩放、不腐蚀；256/512/1024 只用于缩放稳健性测试。
- **主参考色**：每个色名至多一条 `is_primary_reference=true` 的可靠参考色，按来源可核查性、测量条件与语境匹配度预登记；其余可靠参考色只作敏感性分析，不得按 ΔE00 最小挑选。
- **设计转化**：A＝有出处的参考色或明确标注的设计基准色；B＝图测代表色；C 使用 B 的 HEX，仅调整面积比例和位置；成功标准在渲染前登记，不把“更美观”当自动结论。
- **尚待锁定的数据依赖项**（在 `config.yaml` 中为 `null`）：`chroma_analysis.high_low_threshold`、`design.category`、`design.success_criteria.primary_share_range`、`design.success_criteria.accent_area_share_range`。

## 如何开始

1. 读 [data_dictionary.md](data_dictionary.md) 与 [analysis_plan.md](analysis_plan.md)。
2. 任何检索、筛选、纳入、排除、缺格，先写 [data/sampling_log.csv](data/sampling_log.csv)（表头已给出）；根目录模板保持空白。
3. 按 [schemas/README.md](schemas/README.md) 建表；枚举值只用 `codebook/`；每条记录保留来源、截图与时间。
4. 原始图片与 ROI mask 只读保存，不覆盖；每次运行记录 config hash、代码/库版本、输入 manifest 哈希与随机种子。
5. 只在 `analysis_plan.md` 第 14 节记录口径修订，并递增 `protocol.version`；不得因结果不理想改口径。

## 校验

```bash
python3 tools/validate_protocol.py
```

当前结果：26 个 schema 通过结构检查，15 组 schema 枚举与 codebook 一致，冻结模板与实际日志表头均与 schema 一致，`color_names.csv` 列与 schema 一致，协议清单与数据清单的哈希均一致。

该脚本只检查**结构与清单的一致性**，不校验 YAML 语法、真实数据的语义或研究结论。
