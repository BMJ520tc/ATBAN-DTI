# BioSNAP random — early aggregation (no_subgraph), valid-atom normalization (150 epochs)

- Purpose: R1-2 re-run of the early-aggregation variant with normalization by the number of valid atoms instead of the fixed padded size of 290.
- Seeds: 42, 52, 62, 72, 82 (5 seeds), 150 epochs, BioSNAP random split.
- Result (ddof=1): AUROC 0.8764 ± 0.0019; AUPRC 0.8803 ± 0.0045.
- Fixed-290 reference (paper Table 2): AUROC 0.8757; AUPRC 0.8782.
- Difference (valid-atom minus fixed-290): +0.0007 AUROC, +0.0021 AUPRC.
- Gap to the full model (0.9062 / 0.9132): 0.0298 AUROC / 0.0329 AUPRC (fixed-290 gap: 0.0305 / 0.0350).
- Drug encoder: `MolecularGCNStd` with `dgl.mean_nodes(..., weight='pool_mask')`, i.e. mean over valid atoms.
- Code: revision snapshot 返修备份/code_backup_20261206_revision; command `--ablation no_subgraph`.
- Protein branch: original implementation (`PROTEIN.FIX_TRANSPOSE=False`), consistent with the main tables (Route A). All five `result_metrics.pt` were checked: FIX_TRANSPOSE=False, USE_SUBGRAPH=False, MASKED_MEAN=False.
- Sources: seeds 42/52 from the A machine (`code/result/biosnap_random_hop2_no_subgraph`); seeds 62/72/82 from `biosnap_random_hop2_no_subgraph.zip` (B machine batch summary over 3 seeds: AUROC 0.8775, AUPRC 0.8821).
- Artifacts: per-seed best/final checkpoints, result_metrics.pt, test_y_pred/true.npy, plots, train/valid/test markdown tables.
- Logs: `run_A_machine.log` is a local A-machine log but is incomplete (tail at epoch 25) and does not cover the archived 150-epoch runs; do not use it as the training record. The B-machine zip contains no aggregate log. Per-seed `train_markdowntable.txt` is the reliable per-epoch record.
- Do not confuse with `results/per_seed/biosnap_random_hop2_no_subgraph`, which is the Sep-2026 fixed-290 run.
