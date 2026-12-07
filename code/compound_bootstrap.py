# -*- coding: utf-8 -*-
"""Compound-level paired bootstrap for the unseen-drug comparison.

Samples test compounds with replacement, keeps all test pairs belonging to each
sampled compound, and uses the same resample for both models and all seeds.
The difference is computed within each seed and averaged across seeds.

Example:
  python compound_bootstrap.py --test-csv ../data/biosnap/unseen_drug/test.csv \
      --a-dir ../results/per_seed/biosnap_unseen_drug_hop2_full_150ep \
      --b-dir ../results/stats_input/biosnap_unseen_drug/DrugBAN --n-boot 10000
"""
import argparse
import os

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score


def load_preds(directory, seed, model):
    if model == "a":
        y_true = np.load(os.path.join(directory, f"seed_{seed}", "test_y_true.npy"), allow_pickle=True)
        y_pred = np.load(os.path.join(directory, f"seed_{seed}", "test_y_pred.npy"), allow_pickle=True)
    else:
        y_true = np.load(os.path.join(directory, f"seed_{seed}_y_true.npy"), allow_pickle=True)
        y_pred = np.load(os.path.join(directory, f"seed_{seed}_y_pred.npy"), allow_pickle=True)
    return y_true.astype(int), y_pred


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-csv", required=True)
    parser.add_argument("--a-dir", required=True, help="Model A, seeds stored as seed_<seed>/test_y_*.npy")
    parser.add_argument("--b-dir", required=True, help="Model B, seeds stored as seed_<seed>_y_*.npy")
    parser.add_argument("--seeds", default="42,52,62,72,82")
    parser.add_argument("--n-boot", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    seeds = [int(s) for s in args.seeds.split(",")]
    df = pd.read_csv(args.test_csv)
    labels = df["Y"].values.astype(int)
    smiles = df["SMILES"].values
    groups = [np.where(smiles == s)[0] for s in pd.unique(smiles)]

    preds = {}
    for seed in seeds:
        y_a, p_a = load_preds(args.a_dir, seed, "a")
        y_b, p_b = load_preds(args.b_dir, seed, "b")
        if not (np.array_equal(y_a, labels) and np.array_equal(y_b, labels)):
            raise ValueError(f"prediction order does not match {args.test_csv} for seed {seed}")
        preds[seed] = (p_a, p_b)

    rng = np.random.RandomState(args.seed)
    deltas = {"auroc": [], "auprc": []}
    for _ in range(args.n_boot):
        sampled = rng.randint(0, len(groups), size=len(groups))
        idx = np.concatenate([groups[g] for g in sampled])
        y = labels[idx]
        if y.min() == y.max():
            continue
        diffs = {"auroc": [], "auprc": []}
        for seed in seeds:
            p_a, p_b = preds[seed]
            diffs["auroc"].append(roc_auc_score(y, p_a[idx]) - roc_auc_score(y, p_b[idx]))
            diffs["auprc"].append(
                average_precision_score(y, p_a[idx]) - average_precision_score(y, p_b[idx])
            )
        for metric in diffs:
            deltas[metric].append(np.mean(diffs[metric]))

    for metric, values in deltas.items():
        values = np.asarray(values)
        lo, hi = np.percentile(values, [2.5, 97.5])
        print(f"{metric.upper()}: mean delta={values.mean():+.6f}  95% CI [{lo:+.6f}, {hi:+.6f}]")


if __name__ == "__main__":
    main()
