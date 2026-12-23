# T0 前置技术验证

本目录使用两张待核验候选图进行程序冒烟测试，均未纳入核心案例。来源见 ../candidates/leads.json，检索与筛选见 ../sampling_log.csv。

- phone_zhu 为九机朱砂红手机壳页面图。复合色名与具体款式仍待核验。
- hanfu_yue 为虎窝淘道袍页面图。页面正文称月白，标题称白色，图片与颜色款的对应仍待核验。
- pack_yue_concept 是设计方案候选图，不作为商品核心样本，也未用于本次取色。

两个局部矩形 mask 使用原图方向坐标，右下边界为开区间。它们只用于技术试跑，后续正式 ROI 需独立复核。每图输出 5 个 Lab 聚类簇，重复运行的主簇 ΔE00 见 pilot_checks.json。JSON/CSV 输出记录色值、占比、图像与配置哈希及依赖版本。ΔE00 实现另用 Sharma 测试对校验。

尚无经过核验的主参考色，所以本次没有计算商品图对参考色的研究指标。尚未完成六格 T0，正式纳入数为 0。候选图不得作为正式结论或公开展示素材，使用前核查权利。

在项目根目录安装 Python 3.12 环境及 analysis_tools/requirements.txt 后运行

    python -m unittest discover -s tests -v
    python analysis_tools/run_candidate_pilot.py
    python analysis_tools/color_pipeline.py --image data/candidates/phone_zhu.jpg --mask data/pilot_technical/phone_zhu_mask.png --output data/pilot_technical/phone_zhu
    python analysis_tools/color_pipeline.py --image data/candidates/hanfu_yue.webp --mask data/pilot_technical/hanfu_yue_mask.png --output data/pilot_technical/hanfu_yue

两张图是技术样本，不能计入 T1。正式样本需核验来源、名称语境、款式和图片对应，建立完整关联表后再纳入。
