# 商品色名数据来源核查

本次未找到可确认满足六色三品类、明示命名及图片对应要求的现成数据集。以下是筛查记录，未导入正式数据，未做取色。

## 已实际检查的公开文件

[MM-Bench-E-Commerce](https://huggingface.co/datasets/Daoze/MM-Bench-E-Commerce) 的数据卡称数据来自淘宝，标注 Apache-2.0。核查的是公开 `MBE_test.json`，固定提交 `ddb0b7b4d66d2be2a63c34a8cf70702978a506ac`，共 257,665 行。文件 SHA-256 为 `18ec65a74ff568bbaea628bc39c93d5d63e41e786826ed55c985194877f85981`，与仓库文件对象记录一致。[下载入口](https://huggingface.co/datasets/Daoze/MM-Bench-E-Commerce/resolve/ddb0b7b4d66d2be2a63c34a8cf70702978a506ac/MBE_test.json)

字段包括 `doc_title`、`doc_image`、`doc_attributes`、分类，以及另一组 `query_title`、`query_image`。检索查询与商品为检索配对，不保证是同一商品。筛查只使用商品侧 `doc_title`，以六个完整色名和各品类词在同一标题中共现为条件。18 格均为 0 条。详细规则见 `screen_mbe.py`，结果见 `mbe_title_screen.csv`。例如，含“朱砂”的标题有 110 行，其中许多指材质或文玩。不能直接当作朱砂色商品。

这是保守的标题初筛，未穷尽属性、详情、同义名和图片中的证据。该结果不能证明数据集中所有可能的案例都不存在。数据卡没有给出可核验的逐条采集时间，商品款式与图片的对应仍需检查。数据卡许可证不能单独证明第三方商品图可公开展示。

## 其他来源

- [M5Product 使用条款](https://github.com/Xiaodongsuper/M5Product_dataset/blob/main/terms_of_use.html) 限定申请主体和非商业研究用途，禁止向第三方分发。未取得授权，不作为可直接共享的项目数据包。
- [Hanfu-Bench](https://huggingface.co/datasets/lizhou21/hanfu-bench) 提供汉服图像和形制问答，数据卡列有 CC BY-NC-SA 4.0 及额外用途限制。卡中展示的字段无法证明商品明示色名，且不覆盖另外两品类。

## 可回查的单条线索

这些线索没有完成全部验收，不计入覆盖数。

- [九机猿气水墨系列竹青保护壳](https://www.9ji.com/product/191389) 页面列出“颜色：竹青”和对应商品图。来源为零售页面，需核对图款、采集信息及展示权。
- [唐书汉旗月白马面裙套装](https://detail.youzan.com/show/goods?alias=1y4otm9fu5o6d3g&from_source=gbox_seo) 页面标题含“月白”，有商品图。需核对“月白”是否为颜色款而非款名，并核图及权利。
- [桂花乌龙奶茶包装设计](https://www.packdesigner.com/gallery/cn/work/detail?id=2651) 的设计说明提到月白渐变。未确认是实际销售商品及商品方明示命名，不能计入 CN04 奶茶包装。
- [禧尚茶梢报道](https://finance.sina.cn/2024-08-08/detail-inchwtrp8766512.d.html?cid=76775&node_id=76775&vt=4) 将杯体描述为朱砂红。该色名来自报道叙述，未核到品牌原始命名与对应图，不能计入 CN06 奶茶包装。

## 复现标题筛查

下载上述固定版本文件后执行 `python3 screen_mbe.py MBE_test.json`。脚本先核对 SHA-256，再生成 CSV。该脚本只做标题共现筛查。

## 验收状态

正式案例数仍为 0。未修改 `data/sampling_log.csv`、协议或数据清单。尤其 CN04、CN06 奶茶包装两格仍缺符合要求的证据。公开展示商品图前应逐图核查权利。
