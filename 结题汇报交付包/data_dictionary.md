# 数据字典（《研究口径 v1》）

> 版本：`1.0.2`　|　冻结日期：`2026-12-21`　|　修订日期：`2026-12-22`　|　状态：`frozen`  
> 项目：传统色彩里的中国浪漫——从故宫·敦煌配色看现代设计中的国潮审美  
> 配套文件：`analysis_plan.md`、`config.yaml`、`schemas/`、`codebook/`、`sampling_log.csv`（冻结模板）、`data/`（工作数据）

## 1. 适用范围与数据状态

本字典定义**从零重建**时的数据结构、ID、字段语义、关系与纳入规则。原始脚本、原始图片、案例表与色卡源文件已无法找回，因此：

- 中期 PPT 的 28 条案例、26 张图、130 条主色记录、色差与结论均**不是证据**，不录入为实证数据。
- 现阶段已有 9 条正式案例（合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条；首次入库层级 3/5/1，含图片、ROI、色值）和候选技术试跑；仍无可靠参考色与跨品类色差结论。
- 根目录 `sampling_log.csv` 是冻结的空表头模板；实际日志写入 `data/sampling_log.csv`（当前仅有表头）。`codebook/*.csv` 中的编码是研究规则，不是实证结果。
- 协议文件由 `protocol_manifest.json` 校验；数据文件由 `data/manifest.json` 独立校验。
- 机器可校验的字段类型、枚举与必填约束以 `schemas/<table>.schema.json` 为准；本文件解释语义、关系与纳入规则。

## 2. 核心口径

| 术语 | 固定含义 |
|---|---|
| 案例 case | 同一品牌、同一商品（同一款式/版型）、同一被命名的颜色款式。 |
| `product_group` | 同款不同色共享的商品组；做 RQ1b 时按整个商品组留出。 |
| 图片 image | 实际保存并计算 SHA-256 的图像文件；一个案例可有多张，一张图也可关联多个案例。 |
| ROI | 图片内一个可解释的设计位置区域；原始 ROI 不可覆盖。 |
| 图测色 | 从商品图片 ROI 经 Lab K-Means 得到的颜色，**不是实物测量值**。 |
| 参考色 | 有来源的现代文献参考色或文物实测色；设计基准色不当作标准。 |
| 证据等级 | 文献证据与商品色名证据是两个独立维度。 |
| 核心案例 | 具有 `explicit_product_text` 或 `official_brand_color_name` 证据且语境为颜色义的案例。 |
| 主色 | 基线运行中 ROI 内占比最高的簇（rank 1）。 |

## 3. ID、时间与数值约定

### 3.1 固定 ID

| 对象 | 前缀与格式 | 示例 |
|---|---|---|
| 色名 | `CN01`–`CN06` | `CN01`＝天青 |
| 来源 | `SRC-0001` | `SRC-0001` |
| 文献证据 | `LIT-0001` | `LIT-0001` |
| 文化参照 | `CREF-0001` | `CREF-0001` |
| 参考色 | `REF-0001` | `REF-0001` |
| 案例 | `CASE-0001` | `CASE-0001` |
| 商品组 | `PG-0001` | `PG-0001` |
| 色名证据 | `NE-0001` | `NE-0001` |
| 图片 | `IMG-0001` | `IMG-0001` |
| 案例—图片关系 | `CI-0001` | `CI-0001` |
| ROI | `ROI-0001` | `ROI-0001` |
| ROI 变体 | `RV-0001` | `RV-0001` |
| 运行 | `RUN-...` | `RUN-BASE-001` |
| 簇 | `CL-000001` | `CL-000001` |
| 案例颜色指标 | `CCM-000001` | `CCM-000001` |
| 稳健性指标 | `STB-000001` | `STB-000001` |
| RQ1b 折 | `FOLD-0001` | `FOLD-0001` |
| RQ1b 预测 | `LOO-000001` | `LOO-000001` |
| 话语证据 | `DE-0001` | `DE-0001` |
| 话语编码 | `DC-0001` | `DC-0001` |
| 配色类型评估 | `PAL-0001` | `PAL-0001` |
| 编码复核项 | `AUD-0001` | `AUD-0001` |
| 设计方案 | `DS-A` / `DS-B` / `DS-C` | `DS-C` |
| 设计 token | `DT-0001` | `DT-0001` |
| 主张 | `CLM-001` | `CLM-001` |
| 主张—证据 | `CE-0001` | `CE-0001` |
| 采样日志 | `LOG-0001` | `LOG-0001` |
| 检索批次 | `SRCH-0001` | `SRCH-0001` |

规则：ID 一经分配不复用、不改号；所有新增编号在对应前缀下顺序递增并补零。`case_id` 的升序是 RQ1b medoid 并列时的唯一破同规则。

### 3.2 日期、路径、哈希与空值

- 日期：`YYYY-MM-DD`；时间：带时区的 ISO 8601，例如 `2026-12-21T20:30:00+08:00`。
- 路径：相对项目根目录、用 `/`；原始图片、mask、截图等文件不得只写外部链接。
- 哈希：小写 64 位 SHA-256；图片、mask、快照均记录。
- 缺失：CSV 留空；JSON 用 `null` 或省略可选字段。不得用 `0`、`NA`、`无` 代替缺失；类别未知用编码本中的 `unknown` / `uncertain`。
- 外键缺失仅允许在明确标注为可选的关系上；必填外键必须指向存在的记录。

### 3.3 数值与单位

- 颜色：sRGB 用大写 `#RRGGBB`；CIELAB 为 D65/2°，`L*`、`a*`、`b*`、`C*ab`、`h_ab` 记录为浮点数。
- 占比：`0–1` 小数；百分比变化 `proportion_change_pp` 用百分点。
- ΔE00：无量纲，`kL=kC=kH=1`；基线 CIEDE2000 实现按 Sharma 测试数据回归校验，容差 `±0.05`。
- 舍入：Lab 保留 4 位小数；占比 6 位小数；HEX 为 8-bit。比较时保留未舍入值，展示时才舍入。
- `C*ab` 是彩度；HSV 的 `S` 只作补充，写作饱和度。

## 4. 实体关系

```text
sources ─┬─< literature_evidence >─ color_names
         ├─< reference_colors >──── color_names
         ├─< cultural_references
         ├─< case_name_evidence >─ cases
         ├─< images
         └─< discourse_evidence >─ cases

color_names ─< cases >─< case_name_evidence
cases ─< case_images >─ images ─< rois ─< roi_variants ─< clusters >─ analysis_runs
cases ─< rois                         clusters ─< case_color_metrics >─ reference_colors
cases ─< discourse_evidence ─< case_discourse_codes
cases ─< palette_assessments
cases ─< coding_audit_items（多态目标）
cases ─< stability_metrics >─ analysis_runs
cases ─< rq1b_predictions >─ rq1b_fold_status
design_schemes ─< design_tokens
claims ─< claim_evidence
```

关键路径：`cases ↔ case_images ↔ images → rois → roi_variants → clusters`；`clusters` 必须带 `run_id`。`rois` 同时带 `case_id` 与 `image_id`，避免一张图里多个案例时归属混淆。

## 5. 数据表说明

### 5.1 来源、考据与参照层

#### `color_names`

六个工作色名的固定清单。`color_name_id` PK；`canonical_name_zh`、`canonical_name_en`、`name_slug` 唯一；可选 `search_variants`（检索变体，`|` 分隔）与 `notes`。取值见 `codebook/color_names.csv`。

#### `sources`

来源与证据快照档案。PK `source_id`；核心字段：`source_type`（primary_text / modern_edition / museum_or_site_record / academic_reference / product_page / brand_official_page / package_photo / other）、`title`、作者或机构、年代、版本/卷次、页码或定位、`url`、`accessed_date`、`snapshot_path`、`snapshot_sha256`、权利说明、`verification_status`。  
用途：让每条考据、参考色、文案或图片都有可追溯来源。

#### `literature_evidence`

六色文献考据表。PK `lit_evidence_id`；FK `color_name_id`、`source_id`。  
核心字段：`historical_term`（原文词形）、`original_text`（原文摘录）、`interpretation`（今译/释义）、`craft_description`、`researcher_inference`（明确标注为推定）、`evidence_level`（见文献编码本）、`context_sense`（见语境编码本）、`quote_locator`、快照路径/哈希、`review_status`、`review_notes`。  
边界：原文、解释、推定分栏保存；原文没出现该色名时不得记为直接出现。`related_craft_or_color_record` 与 `researcher_inference` 不能支撑“该色名的直接出处”表述。

#### `cultural_references`

故宫、敦煌等文化参照档案，独立于商品样本。PK `cultural_ref_id`；FK `source_id`。  
核心字段：`tradition`（forbidden_city / dunhuang / other）、`work_title`、`era`、`accession_or_cave_id`、`collection_or_site`、`image_path`、`image_sha256`、`image_state`（present_state / restored / reconstruction / facsimile / unknown）、拍摄或照明说明、色彩空间说明、权利说明、`verification_status`。  
边界：不并入商品统计；不自动成为参考色；现状色与修复/复原图必须区分。

#### `reference_colors`

参考色来源表。PK `ref_color_id`；FK `color_name_id`、`source_id`。  
核心字段：`reference_type`、`hex_srgb`、可选 Lab/来源测量信息（`measurement_method`、`instrument`、`illuminant`、`observer`）、`page_or_locator`、`is_reliable_reference`、`is_primary_reference`、`verification_status`。  
规则：只有 `modern_literature` 与有完整来源的 `cultural_measured` 可标 `is_reliable_reference=true`；`design_baseline` 必须为 `false`。没有可靠参考色时允许该色名没有行。  
主参考预登记：每个色名至多一条 `is_primary_reference=true` 的可靠参考色，且只能从 `is_reliable_reference=true` 的记录中选；选择依据为来源可核查性、测量条件与语境匹配度，不得按 ΔE00 最小挑选。其余可靠参考色只作敏感性分析；没有可靠参考色时留空。

### 5.2 案例、命名证据与图像层

#### `sampling_log.csv`（冻结模板） / `data/sampling_log.csv`（实际日志）

检索、筛选、补采和缺格的日志。根目录 `sampling_log.csv` 是冻结的 18 列表头模板，不得写入记录；实际日志写入 `data/sampling_log.csv`。列：`log_id, logged_at, event_type, search_id, platform, category, color_name_id, keyword, sort_rule, result_rank, candidate_title, candidate_url, product_group, decision, exclusion_reason_code, evidence_level, operator_id, notes`。  
`event_type`：search_run / candidate_screened / gap_recorded / case_included / case_excluded。至少记录平台、关键词、检索时间、排序方式、结果位次、筛选决定和排除原因；缺格写 `gap_recorded`。T0 合格案例可计入 T1，但必须先进入日志。

#### `cases`

独立案例主表。PK `case_id`；FK `color_name_id`；`product_group` 为同款不同色的组标识。  
核心字段：`category`、`brand`、`product_name`、`color_variant_name`、`platform`、`product_url`、`listing_title_raw`、`sampling_tier`（T0/T1/T2）、`inclusion_status`、`exclusion_reason_code`、`material_process_code`、`collected_by`、`collected_at`、`notes`。  
规则：同一品牌同款同色跨店/跨平台只保留一条；同款不同色分别建案例并共享 `product_group`；`included` 案例必须有核心色名证据且语境为颜色义。

#### `case_name_evidence`

商品色名证据库。PK `evidence_id`；FK `case_id`、`source_id`。  
字段：`source_field`（title / detail_text / package_text / brand_color_chart / image_text / other）、`verbatim_text`、截图路径与哈希、`evidence_level`、`context_sense`、`is_primary_evidence`、`coder_id`、`coded_at`、`notes`。  
核心分析资格 = `evidence_level ∈ {explicit_product_text, official_brand_color_name}` 且 `context_sense = color`。`researcher_visual_assignment` 只作补充分析和设计展示。

#### `images`

实际图片文件登记。PK `image_id`；FK `source_id`。  
字段：`file_path`、`sha256`、`mime_type`、`width_px`、`height_px`、ICC 信息（`icc_profile_present`、`icc_profile_sha256`、`icc_description`）、`color_space_assumption`、`photo_type`、`origin_url`、`downloaded_or_captured_at`、`rights_or_usage_note`、`notes`。  
规则：有 ICC 先转 sRGB；没有 ICC 明确记 sRGB 假设。原图文件不修改。

#### `case_images`

案例与图片的多对多关联。PK `case_image_id`；FK `case_id`、`image_id`；`relation_type`（primary / supporting / packaging / detail / other）、`is_primary`、`notes`。  
允许一图多案例、一案例多图；同款同色重复图不新建案例。

#### `rois`

人工原始 ROI 定义，永不覆盖。PK `roi_id`；FK `case_id`、`image_id`。  
字段：`position_code`（按品类受控词表）、`design_role`、`mask_path`、`mask_sha256`、`bbox_x0..y1`、`area_px`、`annotator_id`、`annotated_at`、`annotation_notes`、`is_original`（必须 true）、`is_case_primary`。  
规则：每个纳入核心分析的案例必须且只能有一个 `is_case_primary=true` 的原始 ROI；它用于 RQ1b 的案例主色。ROI 应在同质色块内部绘制，避免抗锯齿边界；**基线不自动腐蚀 ROI**。其他位置 ROI 用于 RQ2/RQ3。

#### `roi_variants`

原始 ROI 及其所有派生 mask。PK `roi_variant_id`；FK `roi_id`。  
字段：`variant_kind`（original / erosion / dilation / redraw）、`parameter_json`、`mask_path`、`mask_sha256`、`area_px`、`status`（valid / empty / invalid）、`removed_area_px`、`removed_area_fraction`、`removed_area_mean_Cab`、`removed_area_max_Cab`、`removed_region_review`、`removed_region_review_notes`。  
规则：每个原始 ROI 至少有一个 `original` 变体；腐蚀产生的新 mask 单独保存。必须检查被移除区域是否为真正的小面积点缀，记录 review 分类；若为 `true_accent`，不得把该腐蚀结果当作边界清理。

### 5.3 取色、色差与稳健性层

基线取色在**原始图像分辨率**上使用原始 ROI mask 内有效像素（`baseline_resolution: original`）：不缩放、不腐蚀。256/512/1024 px 仅用于 §6 的缩放稳健性变体，不作为基线。

#### `analysis_runs`

一次取色或稳健性运行的审计记录。PK `run_id`。  
字段：`run_role`（baseline / robustness / sensitivity / pilot_test）、`perturbation_type`（none / roi / clustering / compression / scaling）、`perturbation_variant`、`config_hash`、`protocol_version`、`code_version`、`library_versions_json`、`input_manifest_sha256`、`random_seed`、`started_at`、`finished_at`、`status`、`notes`。  
规则：baseline 只有一套；每个扰动变体单独 run；所有参数从 `config.yaml` 固化并记录哈希。

#### `clusters`

某次 run 在某个 ROI 变体上的 K-Means 簇。PK `cluster_id`；FK `run_id`、`roi_variant_id`。  
字段：`rank`、`centroid_L/a/b/C/h`、`hex_srgb`、`proportion`、`pixel_count`、`is_primary`。  
排序：占比降序，再按 L、a、b 升序破同；`proportion` 分母是该 mask 内有效像素数。`rank=1` 为基线主色。

#### `case_color_metrics`

每个案例在某 run 的汇总取色指标。PK `metric_id`；FK `run_id`、`case_id`、`roi_variant_id`、`primary_cluster_id`、可选 `aux_nearest_cluster_id`、`reference_color_id`。  
核心字段：`primary_hex_srgb`、主簇 Lab/C/h、`primary_proportion`、`reference_available`、`deltaE00_primary_to_reference`、`aux_deltaE00_to_reference`、`aux_cluster_proportion`、`aux_eligible_cluster_count`、`total_roi_pixels`。  
规则：主指标＝rank 1 对主参考色的 ΔE00；辅助指标只在占比 ≥0.10 的簇中选对主参考色最近者；无可靠参考色时相应字段留空，但仍可参与 RQ1b 与两两分析。

#### `stability_metrics`

每个案例每个扰动变体相对基线的变化。PK `stability_id`；FK `baseline_run_id`、`variant_run_id`、`case_id`。  
字段：`perturbation_type`、`perturbation_variant`、基线主色 HEX、`matched_cluster_id`、`matched_hex_srgb`、`deltaE00_vs_baseline`、`baseline_proportion`、`variant_proportion`、`proportion_change_pp`、`status`。  
规则：四类扰动（ROI / clustering / compression / scaling）分别汇总为变化范围，另报每类最敏感案例；不得合并成单一区间，不得称为置信区间。

#### `rq1b_fold_status`

RQ1b 每一折（每个 `product_group`）的可用性。PK `fold_id`。  
字段：`held_out_product_group`、`held_out_case_count`、`training_case_count`、`missing_color_names`、`complete_evaluation`、`status`、`notes`。  
规则：训练集缺少任一色名 → `incomplete_missing_name`，该折不进入完整 6×6 主混淆矩阵；所有折状态与有效案例数都要报告。

#### `rq1b_predictions`

RQ1b 逐案例预测。PK `prediction_id`；FK `fold_id`、`case_id`。  
字段：`true_color_name_id`、`predicted_color_name_id`、`predicted_medoid_case_id`、`distance_to_predicted_medoid_deltaE00`、`training_complete`、`is_primary_evaluable`、`status`。  
规则：查询色为基线案例主色；训练集每个色名的 medoid 是实际案例主色中组内 ΔE00 总和最小者；并列按 `case_id` 升序。`is_primary_evaluable=true` 才计入主混淆矩阵。

### 5.4 话语、编码一致性、设计与主张层

#### `discourse_evidence`

商品文案原文库。PK `discourse_evidence_id`；FK `case_id`、`source_id`。  
字段：`source_field`（title / detail_text / package_text / social_copy / other）、`verbatim_text`、快照、`captured_at`、`collected_by`、五个 `mentions_*` 布尔字段（故宫、敦煌、汝窑、古法、非遗）及 `mentions_other_cultural`、`notes`。  
多标签话语编码放 `case_discourse_codes`，不在本表硬塞单标签。

#### `case_discourse_codes`

多标签话语编码。PK `discourse_code_id`；FK `discourse_evidence_id`；`code` 取自 `discourse_codes.csv`（direct_naming / natural_imagery / material_craft / cultural_reference / emotional_atmosphere / other）；另有 `coder_id`、`is_final`、`notes`。  
规则：一条原文可多码；不同编码者独立记录，裁决后的最终码标 `is_final=true`。

#### `palette_assessments`

可选的配色类型人工编码。PK `assessment_id`；FK `case_id`、`image_id`（可空）、`roi_variant_id`（可空）；`palette_type` 取 `palette_types.csv`；`coder_id`、`coded_at`、`notes`。

#### `coding_audit_items`

20%–30% 样本双编码复核。PK `audit_item_id`；`code_system`、`target_table`、`target_id`、`coder_primary`、`code_primary`、`coder_second`、`code_second`、`match`、`adjudicated_code`、`status`、`notes`。  
可复核对象：文献证据等级、案例色名证据等级、位置编码、设计角色、话语码、配色类型。报告原始一致率与可估计时的 Cohen's κ。

#### `design_schemes`

三套设计方案元数据。PK `scheme_id`（`DS-A`/`DS-B`/`DS-C`）。  
字段：`category`（开始设计前锁定一个品类）、`scheme_name`、`color_source_rule`、`rationale`、`status`、`created_at`、`constants_locked`、`success_criteria_locked_at`、`notes`。  
A＝有出处的现代文献参考色或明确标注的设计基准色；B＝商品图测色代表色；C＝**使用 B 的色值，仅调整面积比例和位置**。名称、版式、字体、图案、展示尺寸、光照和导出设置在三套中一致。

#### `design_tokens`

设计元素颜色与面积。PK `token_id`；FK `scheme_id`；可选 `source_color_token_id` 用于追踪 C 与 B 的色值对应。  
字段：`element_id`、`position_code`、`design_role`、`hex_srgb`、可选 Lab/C/h、`area_share`、`evidence_ids`、`notes`。  
规则：C 的每一个 HEX 必须来自 B，只允许面积比例和位置变化；成功标准（如主色占比范围、点缀面积）须在渲染前写入 `config.yaml`，不能事后以“更美观”判定。

#### `claims`

可追溯结论/主张。PK `claim_id`；字段：`layer`（source / name / color / use / meaning / design）、`research_question`（RQ0 / RQ1 / RQ1b / RQ2 / RQ3 / RQ4 / RQ5）、`claim_text`、`status`、`scope_statement`、`n_cases`、`n_images`、`n_valid`、`run_ids`、`created_by`、`created_at`、`notes`。  
规则：每条结论要挂案例编号、统计表或图；样本不足时用 `limited`，不能写“常态”“决定”或外推。

#### `claim_evidence`

主张与证据链接。PK `claim_evidence_id`；FK `claim_id`；字段：`evidence_type`（case / image / roi / cluster / statistic / literature / cultural_reference / design_token）、`evidence_ref`、`role`（supports / contradicts / context）、`notes`。

## 6. 纳入、排除与停止规则

1. **核心样本**：`cases.inclusion_status=included`，并且 `case_name_evidence` 至少有一条 `evidence_level ∈ {explicit_product_text, official_brand_color_name}` 且 `context_sense=color`。视觉归类只能补充，不得计入“同名”核心分析。
2. **单位与去重**：案例按“品牌＋商品款式＋颜色款式”唯一；同款不同色共用 `product_group`；同款同色跨平台只记一次。
3. **图片与 ROI**：每案例至少有一张可用图片和一个可复核的原始主 ROI；无可用 ROI 记 `roi_unusable`，不得用模糊图片硬取色。
4. **采样层级**：T0＝6 条技术试跑（2 色 × 3 品类，固定为朱砂、月白）；T1＝18 格覆盖；T2＝36 条正式目标。T0 合格可计入 T1，但必须先写采样日志；缺格记原因。
5. **停止规则**：18 格覆盖都做不到时，先暂停设计实验与话语分析，完成基础证据与取色闭环；不得为了凑数降低色名证据标准。
6. **参考色缺失**：没有可靠参考色时不补造；该案例不进入参考色 ΔE00 指标，但仍可进入同名两两 ΔE00 与 RQ1b。
7. **修订**：只有证据不足或技术验证失败才修订口径；在 `analysis_plan.md` 的变更记录中写明日期、理由、影响范围与版本。

## 7. 交付前校验清单

- [ ] 所有主键唯一，外键可解析；`cases ↔ case_images ↔ images → rois → roi_variants → clusters` 路径完整。
- [ ] 每个核心案例有至少一条核心色名证据，且语境为颜色义。
- [ ] 每个核心案例恰有一个 `is_case_primary=true` 的原始 ROI。
- [ ] 每个原始 ROI 有 `original` 变体；腐蚀/膨胀变体保留原 mask 与移除区域复核记录。
- [ ] 每个 run 有 `config_hash`、代码/库版本、随机种子与输入 manifest 哈希。
- [ ] 每个参考色有 `source_id`；`design_baseline` 从不标为可靠参考。
- [ ] 每个色名至多一个 `is_primary_reference=true`，且仅 `is_reliable_reference=true` 的记录可为 true。
- [ ] 根目录 `sampling_log.csv` 仍为空模板；实际日志在 `data/sampling_log.csv`；`data/manifest.json` 已更新。
- [ ] RQ1b 每折的 `complete_evaluation` 与 `missing_color_names` 已记录；混淆矩阵报告有效案例数。
- [ ] 稳健性按四类扰动分别报告，并列出最敏感案例；没有把稳定性范围写成置信区间。
- [ ] 每条结论有 `claim_evidence` 链接和 `scope_statement`。
