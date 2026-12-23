# 传统色彩研究数据包

本包为可追溯的候选数据与技术试跑资料。正式核心案例为 0 条，T0 的六格采样尚未完成。候选记录不得直接用于研究结论。

## 数据文件

| 文件 | 内容 |
|---|---|
| candidate_catalog.csv | 17 条公开检索候选线索，含待核验与排除记录 |
| asset_manifest.csv | 4 张候选图的来源、图片和 mask 哈希、局部坐标 |
| technical_clusters.csv | 4 张候选图共 20 条技术取色色簇，包含 Lab、HEX、占比 |
| assets/、masks/ | 技术试跑用原图与局部 mask |
| technical/runs/ | 每图的 CSV、JSON 输出及运行环境和配置哈希 |
| sampling_log_original.csv | 原项目采样日志的副本 |
| fetch_records.json | 本轮候选页访问结果及图片来源 |
| core_cases.csv | 正式案例空模板，尚无纳入记录 |
| schemas/、codebook/ | 原项目数据结构与词表副本 |

## 使用边界

- 四张图均为待核验候选，局部 mask 仅用于程序试跑。商品款式与图片对应、色名语境和使用权利仍需复核。
- 朱砂红与朱砂的名称对应需复核。月白道袍页面的标题使用白色，正文使用月白。
- 没有完成奶茶包装的明示命名证据核验。设计方案和媒体描述不计入核心样本。
- 图测色受商品拍摄与修图影响，不能代表实物测色。包内没有可靠参考色和正式参考色差。
- 原图仅供本次研究核验，权利归原权利人。公开展示或再分发前须核查授权。

## 重跑技术试验

建议使用 Python 3.12。在解压后的目录运行

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r technical/requirements.txt
    python run_demo.py

脚本会覆盖 technical/runs/ 和 technical_clusters.csv 中的技术输出。配置来自 technical/config.yaml。CSV 的比例范围为 0–1，Lab 使用 D65/2°。HEX 是转换到 8 位 sRGB 的显示值，超出色域时会裁切，详见各 JSON 的标记。

正式采样应在原项目中按冻结口径记录证据、ROI、运行和主参考色。未取得可靠参考色时保持缺失。
