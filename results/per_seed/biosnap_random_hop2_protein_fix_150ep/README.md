# BioSNAP random — protein transpose fix (protein_fix, 150 epochs)

- Purpose: R1-3 sensitivity analysis. `ProteinCNN` output is transposed to [B, L, C] before flattening so each row corresponds to a sequence window; the length gate uses `protein_len - 15`.
- Seeds: 42, 52, 62, 72, 82 (5 seeds), 150 epochs, BioSNAP random split.
- Result (ddof=1): AUROC 0.9143 ± 0.0031; AUPRC 0.9217 ± 0.0052.
- Original implementation: AUROC 0.9062 ± 0.0019; AUPRC 0.9132 ± 0.0043.
- Delta (fixed minus original): +0.0081 AUROC (5/5 seeds), +0.0085 AUPRC (4/5 seeds; seed 42 -0.0026).
- DrugBAN reference: AUROC 0.9100 ± 0.0023; AUPRC 0.9172 ± 0.0031. Fixed means are higher (AUROC 4/5 seeds, AUPRC 3/5).
- Code: revision snapshot 返修备份/code_backup_20261206_revision; command `--protein-fix`; `PROTEIN.FIX_TRANSPOSE=True` (checked for all five seeds).
- Source: `result(1).zip` (WeChat, 2026-12-05); training log `run_protein_fix_random.log` included.
- Note: this is a sensitivity result under Route A; the main tables retain the original protein branch for consistency.
