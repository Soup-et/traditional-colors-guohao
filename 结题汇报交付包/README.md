# 结题交付总览

**交接先看：[交接说明.md](交接说明.md)。** 详细入口：[final/README.md](final/README.md)。那里是最终交付包的入口：PPT、汇报流程、逐页讲稿、结题研究报告与校验清单。

| 目录/文件 | 内容 |
|---|---|
| [final/](final/) | **最终交付包**：结题汇报 PPT（20 页）、汇报流程与逐页讲稿（27 页）、结题研究报告（10 页），均含 DOCX/PPTX 与 PDF；另有 20 张幻灯片预览、文化参照与设计提案说明、生成脚本 |
| [source_audit/](source_audit/) | 商品色名数据来源核查：MBE 257,665 行标题筛查、18 格结果、可复现脚本与来源说明 |
| [traditional_color_dataset_v1/](traditional_color_dataset_v1/) | 候选数据与技术试跑包：17 条候选线索、4 张候选图、20 个技术簇；`core_cases.csv` 为空 |
| [traditional_color_dataset_v1.zip](traditional_color_dataset_v1.zip) | 上述候选包的压缩版 |
| `data/formal_cases/`（仓库中为 `../data/formal_cases/`） | 9 条正式案例；合并覆盖 T0 3/6、T1 8/18 格、T2 9/36 条（首次入库 3/5/1）：页面快照、新 ROI、正式 baseline run、证据与图片登记 |
| [formal_case_submission_Madeline_20261222/](formal_case_submission_Madeline_20261222/) | Madeline 原始提交包与验收意见：6 条纳入、2 条退回补证 |
| `结题汇报交付包.zip` | 最终交付包 + 来源审计 + 候选数据包 + 正式案例数据 + Madeline 提交包 + 协议/校验文件 |

## 状态

- 研究口径 v1.0.2 已冻结；协议与数据清单哈希通过。
- 9 条正式案例已落表（**T0 3/6、T1 8/18 格、T2 9/36 条**）；无可靠参考色，无跨品类色差结论。
- 每格达到 2 条 **1/18 格**；品类分布：手机壳 4、汉服 5、奶茶包装 0。
- 中期 PPT 的数字与结论不作为证据。
- 项目没有正式跨品类色差结论；请按最终报告的口径表述。

## 校验

```bash
python3 ../analysis_tools/validate_data.py
python3 ../analysis_tools/validate_formal_cases.py
python3 ../tools/validate_protocol.py
```

`final/SHA256SUMS.csv` 是最终交付目录的校验清单。
