# BioSNAP unseen-drug — protein transpose fix (protein_fix, 150 epochs)

- Purpose: R1-3 sensitivity analysis. `ProteinCNN` output is transposed to [B, L, C] before flattening so each row corresponds to a sequence window; the length gate uses `protein_len - 15`.
- Seeds: 42, 52, 62, 72, 82 (5 seeds), 150 epochs, BioSNAP unseen-drug split.
- Result (ddof=1): AUROC 0.8881 ± 0.0031; AUPRC 0.8932 ± 0.0031.
- Original implementation: AUROC 0.8794 ± 0.0019; AUPRC 0.8821 ± 0.0026.
- Delta (fixed minus original): +0.0087 AUROC, +0.0111 AUPRC (5/5 seeds on both metrics).
- DrugBAN reference: AUROC 0.8750 ± 0.0032; AUPRC 0.8806 ± 0.0052. Fixed is higher in 5/5 seeds on both metrics (mean delta +0.0131 AUROC, +0.0126 AUPRC).
- Code: revision snapshot 返修备份/code_backup_20261206_revision; command `--protein-fix`; `PROTEIN.FIX_TRANSPOSE=True` (checked for all five seeds).
- Source: `result(1).zip` (WeChat, 2026-12-05); training log `run_protein_fix_unseen_drug.log` included.
- Duplicate: `回传1.zip` (2026-12-06) contains the same unseen-drug run; its `seed_summary_stats.csv` MD5 matches this archive.
- Note: this is a sensitivity result under Route A; the main tables retain the original protein branch for consistency.
