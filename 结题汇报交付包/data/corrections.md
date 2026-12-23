# 数据更正记录

## 2026-12-21 — search_id 重复

- **发现**：`data/sampling_log.csv` 有 36 条 `search_run`，但只有 32 个唯一 `search_id`；`SRCH-0029`–`SRCH-0032` 各被两条不同品类/关键词的检索复用。
- **处理**：保留先出现的编号，对后出现的重复行依次分配新编号。

| log_id | 原 search_id | 新 search_id | 原重复对象 |
|---|---|---|---|
| LOG-0049 | SRCH-0029 | SRCH-0033 | LOG-0029 |
| LOG-0050 | SRCH-0030 | SRCH-0034 | LOG-0030 |
| LOG-0051 | SRCH-0031 | SRCH-0035 | LOG-0031 |
| LOG-0052 | SRCH-0032 | SRCH-0036 | LOG-0032 |

- **同时记录**：在对应行的 `notes` 末尾追加了本次校正说明。
- **未改动**：`log_id`、`logged_at`、`event_type`、`keyword`、`category`、`color_name_id` 及其他字段；未新增、删除记录。
- **复核**：`python3 analysis_tools/validate_data.py`；`data/manifest.json` 已随更正更新。

本次更正按 `search_id` 为单次检索 ID 使用；若以后改用“批次”含义，应另加 query ID 并更新 schema。
