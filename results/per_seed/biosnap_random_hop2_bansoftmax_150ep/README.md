# biosnap_random_hop2_bansoftmax_150ep — softmax 归一化对照

> BioSNAP random 的 BAN 融合 softmax 归一化变体（GCN-token 侧无需改动；仅打开 softmax）。
> 完整配置见 `results/results_manifest.csv` 或主表 Table 1。

## 运行设置
- 数据：BioSNAP random
- 配置：`--ban-softmax --tag bansoftmax`（成对关联分数经 softmax 归一化；其余结构与完整配置相同）
- 预算：150 epochs；checkpoint = 验证集 AUROC 最优
- seeds：42/52/62/72/82
- 机器：C 机 RTX 4060（2026-12-05 完成）；seed 42 曾冒烟 1 epoch，产物已剔除

## 5-seed 结果
| seed | AUROC | AUPRC | best_epoch |
|---|---|---|---|
| 42 | 0.9026 | 0.9088 | 110 |
| 52 | 0.9006 | 0.9096 | 146 |
| 62 | 0.9011 | 0.9103 | 145 |
| 72 | 0.9009 | 0.9080 | 129 |
| 82 | 0.9024 | 0.9111 | 142 |
| **mean±SD** | **0.9015±0.0009** | **0.9096±0.0012** | |

## 与完整配置对比（BioSNAP random, 150 epochs）
| 配置 | AUROC | AUPRC |
|---|---|---|
| ATBAN-DTI（未归一化） | 0.9062±0.0019 | 0.9132±0.0043 |
| softmax 归一化 | 0.9015±0.0009 | 0.9096±0.0012 |
| Δ（softmax − 完整） | −0.0047 | −0.0036 |

结论：softmax 归一化在本设置下略低，幅度小；未归一化的 sum pooling 略有利，但差异不改变整体结论。

## 材料清单
- [x] seed_summary.csv / seed_summary_stats.csv
- [x] 五组 test_y_true.npy / test_y_pred.npy
- [x] 五个 result_metrics.pt + best checkpoint + model_epoch_150
- [x] plots（roc / pr / threshold）
- [x] 测试集：n=5491，与 random 测试集一致
