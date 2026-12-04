# BioSNAP unseen_target：Full（rooted K=2）vs GCN atom tokens — 逐 seed 对比

> 该对照用于检验 molecular encoder 的选择能否解释 unseen-target 上的低性能。
> 两配置同数据 / 同 150ep / 同种子 / 同 token 形状与参数量，唯一差异 = 是否显式 rooted K-hop 子图。
> Δ = Full − GCN-token。GCN-token 侧为本机(4060) 2026-12-04 新跑，产物见 `per_seed/biosnap_unseen_target_hop2_gcn_tokens_150ep/`。

## 对比表

| seed | Full AUROC | GCN AUROC | ΔAUROC | Full AUPRC | GCN AUPRC | ΔAUPRC |
|---|---|---|---|---|---|---|
| 42 | 0.6567 | 0.6005 | +0.0562 | 0.6282 | 0.5890 | +0.0392 |
| 52 | 0.6154 | 0.6593 | −0.0439 | 0.5861 | 0.6317 | −0.0456 |
| 62 | 0.6461 | 0.6558 | −0.0097 | 0.6355 | 0.6429 | −0.0074 |
| 72 | 0.6167 | 0.6487 | −0.0320 | 0.5953 | 0.6449 | −0.0496 |
| 82 | 0.6378 | 0.6127 | +0.0251 | 0.6170 | 0.5792 | +0.0378 |
| **mean±SD** | **0.6345±0.0182** | **0.6354±0.0269** | **−0.0008** | **0.6124±0.0212** | **0.6176±0.0311** | **−0.0051** |

**逐 seed 统计：**
- ΔAUROC 为正方向（Full 优）的 seed：2/5（42/82）；其余 52/62/72 为 GCN 高
- ΔAUPRC 为正方向的 seed：2/5（42/82）
- 样本对齐：两配置同 unseen_target test（4903），标签一致

## 判定
两编码器在 unseen-target 上均值接近（ΔAUROC −0.0008、ΔAUPRC −0.0051），且方向在 seed 间不一致，差异与种子波动同量级。结论：分子编码器选择不能解释 unseen-target 的低性能，问题更可能来自蛋白侧或融合。

## 材料引用
- Full 侧：`stats_input/biosnap_unseen_target/SGBANDTI/`
- GCN-token 侧：`per_seed/biosnap_unseen_target_hop2_gcn_tokens_150ep/`
