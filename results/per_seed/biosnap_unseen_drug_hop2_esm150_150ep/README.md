# BioSNAP unseen-drug — frozen ESM-2 150M protein embeddings (esm150, 150 epochs)

- Purpose: R2-M2 supplementary experiment. The protein branch uses frozen ESM-2 (esm2_t30_150M_UR50D) residue embeddings (640-d, 1200-residue truncation, fp16 table) instead of the 26-letter embedding; the 3-layer 1D CNN adapter, bilinear fusion and training pipeline are unchanged. All runs use the corrected transpose (`--protein-fix`).
- Split: BioSNAP unseen-drug. Seeds 42, 52 (laptop, RTX 4060) and 62, 72, 82 (RTX 4090), batch 64, 150 epochs.
- Result (ddof=1, 5 seeds): AUROC 0.9002 ± 0.0037; AUPRC 0.9040 ± 0.0024.
  - seed 42: 0.9052 / 0.9036 (best epoch 126)
  - seed 52: 0.9000 / 0.9040 (best epoch 115)
  - seed 62: 0.9005 / 0.9050 (best epoch 124)
  - seed 72: 0.9006 / 0.9071 (best epoch 65)
  - seed 82: 0.8947 / 0.9005 (best epoch 97)
- Reference (Table 4 corrected CNN baseline): AUROC 0.8881 ± 0.0031; AUPRC 0.8932 ± 0.0031.
- Delta (ESM minus corrected CNN): +0.0121 AUROC, +0.0109 AUPRC.
- Paired bootstrap (per-seed matched, 1000 resamples; `results/per_seed/esm_vs_cnn_paired_bootstrap_20261208.txt`): ΔAUROC +0.0206/+0.0099/+0.0151/+0.0089/+0.0058 and ΔAUPRC +0.0138/+0.0123/+0.0115/+0.0089/+0.0077 for seeds 42/52/62/72/82; significant in 4/5 seeds — seed 82's 95% CI includes 0 on both metrics (AUROC [-0.0003,+0.0121]).
- ESM cache: `data/esm_cache/biosnap_esm2_150m_1200_fp16.pt` (2181 × 1200 × 640 fp16; generated on the laptop with fair-esm 2.0.0; `--verify-cache` reported 0 missing over random/unseen_drug/unseen_target; same frozen weights as the 4090-built table).
- Command: `main.py --data biosnap --split unseen_drug --hop 2 --seeds 42,52 --protein-esm --protein-fix` (laptop) and `--seeds 62,72,82` (RTX 4090). Training log for seeds 42/52: `run_esm150_unseen_drug_seeds_42_52.log`; the 62/72/82 log was not archived.
- Source: seeds 42/52: RTX 4060 Laptop run; seeds 62/72/82: RTX 4090 run (both 2026-12-08).
- Note: Supplementary comparison only; the main model is unchanged.
