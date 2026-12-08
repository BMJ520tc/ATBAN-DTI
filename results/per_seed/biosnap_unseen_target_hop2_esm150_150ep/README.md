# BioSNAP unseen-target — frozen ESM-2 150M protein embeddings (esm150, 150 epochs)

- Purpose: R2-M2 supplementary experiment. The protein branch uses frozen ESM-2 (esm2_t30_150M_UR50D) residue embeddings (640-d, 1200-residue truncation, fp16 table) instead of the 26-letter embedding; the 3-layer 1D CNN adapter, bilinear fusion and training pipeline are unchanged. All runs use the corrected transpose (`--protein-fix`).
- Split: BioSNAP unseen-target. Seeds 42, 52, 62, 72, 82 (5 seeds), 150 epochs, batch 64, run on the RTX 4090.
- Result (ddof=1): AUROC 0.8336 ± 0.0079; AUPRC 0.8328 ± 0.0053.
  - seed 42: 0.8470 / 0.8406 (best epoch 106)
  - seed 52: 0.8265 / 0.8318 (best epoch 143)
  - seed 62: 0.8323 / 0.8347 (best epoch 119)
  - seed 72: 0.8300 / 0.8300 (best epoch 72)
  - seed 82: 0.8319 / 0.8266 (best epoch 109)
- Reference (original CNN baseline, `biosnap_unseen_target_hop2_full_150ep`): AUROC 0.6345 ± 0.0182; AUPRC 0.6124 ± 0.0212. No corrected-CNN baseline exists for this split, so this comparison uses the original implementation.
- Delta (ESM minus original CNN): +0.1991 AUROC, +0.2204 AUPRC; 5/5 seeds far above the baseline.
- Paired bootstrap (per-seed matched, 1000 resamples; `results/per_seed/esm_vs_cnn_paired_bootstrap_20261208.txt`): ΔAUROC mean +0.1990 and ΔAUPRC mean +0.2203; every seed's 95% CI lies entirely above 0.
- Config check (`seed_42/result_metrics.pt`): USE_ESM=True, FIX_TRANSPOSE=True, BATCH_SIZE=64, MAX_EPOCH=150, ESM_DIM=640.
- Command: `main.py --data biosnap --split unseen_target --hop 2 --seeds 42,52,62,72,82 --protein-esm --protein-fix`.
- Source: RTX 4090 runs, 2026-12-08.
- Note: Supplementary comparison only; the main model is unchanged.
