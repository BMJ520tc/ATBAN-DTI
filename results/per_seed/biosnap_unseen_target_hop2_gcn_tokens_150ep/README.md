# biosnap_unseen_target_hop2_gcn_tokens_150ep — unseen-target GCN-token 对照

> BioSNAP exact-protein-sequence unseen-target 的 Full vs GCN atom-token 对照（GCN-token 侧）。
> Full 侧见 `stats_input/biosnap_unseen_target/SGBANDTI/` 或主表 Table 4。

## 运行设置
- 数据：BioSNAP unseen_target（exact protein sequence 蛋白互斥）
- 配置：GCN-token（whole-graph GCN atom tokens，无 rooted K-hop 子图），[B,290,128]，参数量约 1,070,342
- 预算：150 epochs；checkpoint = 验证集 AUROC 最优
- seeds：42/52/62/72/82
- 机器：本机 RTX 4060（2026-12-04 完成）

## 5-seed 结果
| seed | AUROC | AUPRC | best_epoch |
|---|---|---|---|
| 42 | 0.6005 | 0.5890 | 59 |
| 52 | 0.6593 | 0.6317 | 27 |
| 62 | 0.6558 | 0.6429 | 53 |
| 72 | 0.6487 | 0.6449 | 43 |
| 82 | 0.6127 | 0.5792 | 59 |
| **mean±SD** | **0.6354±0.0269** | **0.6176±0.0311** | |

## 对照结论
Full（ATBAN-DTI）在 unseen-target 上为 0.6345±0.0182 / 0.6124±0.0212；Δ(Full − GCN) = −0.0008 AUROC / −0.0051 AUPRC，差异与种子间波动同量级。分子编码器的选择不能解释 unseen-target 的低性能。

## 材料清单
- [x] seed_summary.csv / seed_summary_stats.csv
- [x] 五组 test_y_true.npy / test_y_pred.npy
- [x] 五个 result_metrics.pt + best checkpoint + model_epoch_150
- [x] plots（roc / pr / threshold）
- [x] 运行日志：`run_本机4060日志.log`
- [x] 测试集：n=4903，pos=2201，与 Table 4 的 unseen-target 一致

逐 seed 对比见 `results/unseen_target_full_vs_gcntoken_对比表.md`。
