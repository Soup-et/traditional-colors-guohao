# 数据表 Schema 索引

本目录是《研究口径 v1》的空表结构，采用 JSON Schema Draft 2020-12。字段语义、关系与纳入规则见 `../data_dictionary.md`，受控词表见 `../codebook/`。

- 版本：`v1.0.2`；与 `config.yaml → protocol.version` 同步。
- 这些文件只定义结构，不含任何实证记录。
- `x-primary-key` 标注主键；外键关系在字段说明和 `data_dictionary.md` 中说明。
- 所有表默认 `additionalProperties: false`；可选字段可缺省，缺失不应用 `0` 或猜测值填充。
- CSV 模板使用相同列名；布尔值写 `true`/`false`，数值按 schema 转换，数组/对象列在 CSV 中用 JSON 字符串保存。
- 枚举值与 `codebook/*.csv` 一致；`position_code` 的品类归属需按 `codebook/position_codes.csv` 交叉检查。
- 建议后续用任意 JSON Schema 2020-12 校验器按表逐行验证，并在 CI 中加一条“schema 枚举 = codebook 取值”的检查。

## 表清单

| Schema | 层 | 用途 |
|---|---|---|
| `color_names.schema.json` | 参照 | 六个工作色名 |
| `sources.schema.json` | 来源 | 来源、书目、页面与快照 |
| `literature_evidence.schema.json` | 源 | 六色文献考据 |
| `cultural_references.schema.json` | 源 | 故宫/敦煌文化参照档案 |
| `reference_colors.schema.json` | 源 | 参考色来源与可靠性 |
| `cases.schema.json` | 案例 | 独立案例主表 |
| `case_name_evidence.schema.json` | 名 | 商品色名证据库 |
| `images.schema.json` | 案例 | 图片、ICC 与拍摄类型 |
| `case_images.schema.json` | 案例 | 案例—图片多对多关系 |
| `rois.schema.json` | 案例 | 人工原始 ROI |
| `roi_variants.schema.json` | 案例 | ROI 变体与腐蚀移除区复核 |
| `analysis_runs.schema.json` | 色 | 运行、版本、哈希与种子 |
| `clusters.schema.json` | 色 | K-Means 簇结果 |
| `case_color_metrics.schema.json` | 色 | 案例主色、参考色 ΔE00 与辅助指标 |
| `discourse_evidence.schema.json` | 意 | 商品文案原文库 |
| `case_discourse_codes.schema.json` | 意 | 多标签话语编码 |
| `palette_assessments.schema.json` | 用 | 配色类型可选人工编码 |
| `coding_audit_items.schema.json` | 意 | 双编码复核 |
| `stability_metrics.schema.json` | 色 | 四类扰动逐案例稳定性指标 |
| `rq1b_fold_status.schema.json` | 色 | 留一商品组每折状态 |
| `rq1b_predictions.schema.json` | 色 | 留一商品组逐案例预测 |
| `design_schemes.schema.json` | 设计 | A/B/C 方案元数据 |
| `design_tokens.schema.json` | 设计 | 色值、面积、位置与证据 |
| `claims.schema.json` | 结论 | 可追溯主张 |
| `claim_evidence.schema.json` | 结论 | 主张—证据链接 |
| `sampling_log.schema.json` | 采样 | 检索与筛选日志 |

## 关键约束提醒

1. `cases` 的 `product_group` 是 RQ1b 的折单位；同款不同色必须共享它。
2. `rois` 只存原始 ROI，`is_original` 必须为 `true`；每个核心案例恰有一个 `is_case_primary=true`。
3. `roi_variants` 的腐蚀变体必须带 `removed_region_review`；`true_accent` 不得当作噪声清理。
4. `reference_colors` 中 `design_baseline` 的 `is_reliable_reference` 必须为 `false`。
5. `rq1b_fold_status.complete_evaluation=false` 的折不进入完整 6×6 主混淆矩阵；报告有效案例数。
6. `design_tokens` 中 `DS-C` 的每个 HEX 只能来自 `DS-B`，并用 `source_color_token_id` 对应。
7. `reference_colors.is_primary_reference=true` 每个色名至多一条，且只能出现在 `is_reliable_reference=true` 的记录中。
8. 基线 `baseline_resolution=original`；根目录 `sampling_log.csv` 是冻结空模板，实际日志在 `data/sampling_log.csv`。
9. 协议清单 `../protocol_manifest.json` 与数据清单 `../data/manifest.json` 分开；修改数据后运行 `tools/build_manifests.py`。
