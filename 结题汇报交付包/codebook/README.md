# 编码本说明（《研究口径 v1》）

本目录只放**编码规则与受控词表**，不填实证案例、考据结论或色值。

- 版本：`v1.0.2`；冻结日期：`2026-12-21`；修订日期：`2026-12-22`（CN06 增加命名变体「朱砂红」）。
- 编码本的取值应与 `schemas/*.schema.json` 中的枚举一致。
- 先编码、后看结果：正式分析前不得因为结果不理想而合并或改写编码。
- `position_codes.csv` 的 `default_design_role` 只是初始建议；每条 ROI 仍须结合该位置的实际设计功能确认 `design_role`，无法判断时记 `unassigned`。
- 文献证据等级与案例色名证据等级是两个独立维度，不互相替代。
- 商品色名的核心分析只纳入 `explicit_product_text` 与 `official_brand_color_name`，并且语境须为颜色义；`researcher_visual_assignment` 只作补充分析和设计展示。
- `discourse_codes.csv` 为多标签编码；同一原文可以同时具有多种话语功能，无法归类时记 `other` 并写说明。
- 计划对 20%–30% 的样本由第二编码者独立复核，记录原始一致率和可估计时的 Cohen's κ，分歧先讨论再裁决。

## 文件

| 文件 | 用途 |
|---|---|
| `color_names.csv` | 六个工作色名的固定 ID、规范名与检索用变体 |
| `literature_evidence_levels.csv` | 文献考据证据等级 |
| `case_name_evidence_levels.csv` | 商品色名证据等级 |
| `context_senses.csv` | 词语语境义项 |
| `position_codes.csv` | 分品类的设计位置编码 |
| `design_roles.csv` | 位置到主色/辅色/点缀/背景的角色编码 |
| `discourse_codes.csv` | 商品文案的多标签话语编码 |
| `material_process.csv` | 材质/工艺混杂变量 |
| `photo_types.csv` | 拍摄类型混杂变量 |
| `palette_types.csv` | 配色类型的可选人工编码 |
| `reference_types.csv` | 参考色来源类型与是否可作为可靠参考 |
| `exclusion_reasons.csv` | 采样与筛选排除原因 |
