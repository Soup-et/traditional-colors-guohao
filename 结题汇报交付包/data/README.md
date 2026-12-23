# 数据工作区

协议冻结文件位于项目根目录。工作数据放在本目录，独立维护哈希清单。

- sampling_log.csv 记录公开检索、候选筛选及当前缺格情况。聚合搜索结果的排名无法还原，日志如实标注。
- candidates/ 保存候选图与来源记录。候选图片和文字对应关系仍待核验。
- pilot_technical/ 保存两张候选图的技术试跑、mask 和取色输出。
- formal_cases/ 保存 9 条正式案例（首次入库 T0 3、T1 5、T2 1）：页面快照、新 ROI、正式 baseline run、证据与图片登记。合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条；每格达到 2 条 1/18 格；品类分布手机壳 4、汉服 5、奶茶包装 0。
- corrections.md 保存数据更正记录（2026-12-21：search_id 重复更正）。

逐行校验日志：`python3 analysis_tools/validate_data.py`。正式案例表校验：`python3 analysis_tools/validate_formal_cases.py`。更新数据后运行 python3 tools/build_manifests.py，再运行 python3 tools/validate_protocol.py。冻结协议修订需按 analysis_plan.md 第 14 节记录并升级版本。
