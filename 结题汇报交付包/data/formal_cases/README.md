# 正式案例（T0 / T1 / T2）

研究口径 v1.0.2。当前正式案例 **9 条**；首次入库层级为 T0 3 条、T1 5 条、T2 1 条。合并覆盖 **T0 3/6 条、T1 8/18 格、T2 9/36 条**；每格达到 2 条 **1/18 格**；品类分布为手机壳 4、汉服 5、奶茶包装 0。

| 案例 | 色名 | 品牌 / 商品 | 层级 | 正式主簇 | 占比 | C*ab | L* |
|---|---|---|---|---|---|---|---|
| CASE-0001 | CN02 竹青 | 猿气 iPhone 14系列 MagSafe磁吸 水墨系列 苹果保护壳 | T1 | #CDE8E1 | 98.7% | 10.2 | 89.9 |
| CASE-0002 | CN05 胭脂 | 乐物 iPhone 18 Pro/17 Pro Qsoft系列肤感硅胶旋转支点磁吸保护壳 | T1 | #4C222C | 38.8% | 21.3 | 19.5 |
| CASE-0003 | CN06 朱砂 | 图拉斯 iPhone 17 Pro Max 旋转支点 Q3Mono系列硅胶保护壳（朱砂红） | T0 | #B13042 | 38.8% | 56.5 | 41.1 |
| CASE-0004 | CN04 月白 | 钟灵记 汉元素 星辰 女士立领衬衣 ZLJ812 | T0 | #E6E2DF | 25.4% | 2.1 | 90.1 |
| CASE-0005 | CN06 朱砂 | 斜塘衣庄 Ming Dynasty Hanfu Feiyufu Ling Yun（Cinnabar Red） | T0 | #8B102D | 31.9% | 52.9 | 29.6 |
| CASE-0006 | CN01 天青 | CASETIFY 炫彩/纯色波漾手机壳 MagSafe（天青色MagSafe） | T1 | #C5E0E7 | 34.6% | 9.9 | 87.6 |
| CASE-0007 | CN03 黛蓝 | 花朝记 宋制汉服 明前雨后 女士三裥裙 SLY20HZ022 | T1 | #6A7D96 | 34.6% | 15.5 | 51.8 |
| CASE-0008 | CN05 胭脂 | 镜水桐光 明制汉服 重雪 女士方领半袖 CX001 | T1 | #6B0924 | 25.5% | 43.4 | 21.9 |
| CASE-0009 | CN05 胭脂 | 汉客丝路 明制汉服 不折不扣系列 兔衔璎珞 女士马面裙 | T2 | #A32430 | 35.7% | 57.4 | 36.4 |

## 证据与边界

- 9 条均来自公开商品页；页面标题/详情明示色名，证据等级均为 `explicit_product_text`，`context_sense=color`。
- CASE-0003 使用「朱砂红」原文；v1.0.2 已将其登记为 CN06 的命名变体。
- CASE-0005 的色名证据在英文详情颜色说明：`Cinnabar Red (朱砂红)`；标题本身未写色名。已核 `Red` SKU 的 `featured_image` 与 `main.jpg` 的 SHA-256 一致（453a216e…），选项名是 `Red`，颜色说明称 `Cinnabar Red (朱砂红)`。
- CASE-0006 来自京东 CASETIFY 官方旗舰店；为避免把零售旗舰店页面当作品牌官方色卡，证据等级**保守记为 `explicit_product_text`**，不按 `official_brand_color_name` 计。
- CASE-0009 是 CN05 汉服的第二个独立案例，记为 T2；CN05 汉服的 T1 案例是 CASE-0008。
- 9 条均为九机 / 什么值得买 / 品牌商品页 / 京东商品页；`photo_type` 记为 `unknown`，未独立核实拍摄类型。
- 正式 ROI 为重新绘制的矩形；不复用技术试跑 mask。正式 run：`RUN-BASE-001`（baseline），45 个簇、9 条 `case_color_metrics`。
- 没有可靠主参考色，`reference_available=false`，不计算参考色 ΔE。

## 来源与提交

- 第一轮：CASE-0001～0003，用户确认的九机页面（见 `snapshots/` 与 `sources.csv`）。
- 第二轮：CASE-0004～0009，Madeline 2026-12-22 提交；原始包与验收意见在 `deliverables/formal_case_submission_Madeline_20261222/`。
- 提交包中 6 条纳入；CAND-20261222-01（Redmi 月白手机壳）与 CAND-20261222-03（重回汉唐月白长袄）因主图无法单独对应月白款，退回补证，未计入正式案例。

## 尚未纳入

- `hanfu_yue`（CN04 月白）仍为候选：页面标题写「白色」、商品名写「月白」，图款与颜色款的对应关系仍待核。
- CAND-20261222-01 与 CAND-20261222-03 已退回补证；补到单色主图后可重新提交。

## 校验

```bash
python3 analysis_tools/validate_formal_cases.py
python3 analysis_tools/validate_data.py
python3 tools/validate_protocol.py
```
