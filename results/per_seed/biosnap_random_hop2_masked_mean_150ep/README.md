# BioSNAP random — masked-mean-then-BAN control (150 epochs)

- Purpose: R1-2 single-variable control. Keeps the same 290 center-indexed neighborhood tokens, protein branch, bilinear fusion and parameter count; pools drug tokens by the valid-atom mean immediately before fusion.
- Seeds: 42, 52, 62, 72, 82 (5 seeds), 150 epochs, BioSNAP random split.
- Result (ddof=1): AUROC 0.8956 ± 0.0027; AUPRC 0.9007 ± 0.0024.
- Full model reference: AUROC 0.9062 ± 0.0019; AUPRC 0.9132 ± 0.0043.
- Code: revision snapshot 返修备份/code_backup_20261206_revision; flag `--ablation masked_mean` (ABLATION.MASKED_MEAN=True).
- Protein branch: original implementation (`PROTEIN.FIX_TRANSPOSE=False`), consistent with the main tables (Route A).
- Artifacts: per-seed best/final checkpoints, result_metrics.pt, test_y_pred/true.npy, plots, train/valid/test markdown tables.
- Note: `seed_42` epoch-1 smoke-check files were removed during archiving.
- Missing: the aggregate training log `run_masked_mean_random.log` was not found on disk; per-seed `train_markdowntable.txt` retains the per-epoch record.
