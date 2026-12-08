"""Precompute frozen ESM-2 residue embeddings for every unique protein sequence.

The table is keyed by the integer encoding from utils.integer_label_protein, so
the training code can keep passing the same integer tensor it always has.
Run this once per dataset; the resulting .pt file is ~1.4 GB for BioSNAP
(2,181 unique proteins, 1200 residues, 640 dims, fp16).
"""
import argparse
import logging
import os

import numpy as np
import pandas as pd
import torch
from tqdm import tqdm

from utils import integer_label_protein

logging.getLogger().setLevel(logging.ERROR)


def parse_args():
    p = argparse.ArgumentParser(description="Precompute frozen ESM-2 protein embeddings")
    p.add_argument("--data", default="biosnap", type=str, choices=["biosnap", "bindingdb"])
    p.add_argument("--splits", default="random,unseen_drug,unseen_target", type=str,
                   help="comma-separated splits whose CSVs define the protein set")
    p.add_argument("--max-len", default=1200, type=int, help="residue truncation (matches integer encoding)")
    p.add_argument("--batch-size", default=8, type=int)
    p.add_argument("--model", default="esm2_t30_150M_UR50D", type=str,
                   help="fair-esm model name, e.g. esm2_t30_150M_UR50D or esm2_t12_35M_UR50D")
    p.add_argument("--weights", default=None, type=str,
                   help="local fair-esm .pt checkpoint; skips the automatic download")
    p.add_argument("--repr-layer", default=None, type=int, help="defaults to the model's last layer")
    p.add_argument("--device", default="auto", type=str, choices=["auto", "cuda", "cpu"])
    p.add_argument("--fp16", action="store_true", help="run the ESM forward in half precision on CUDA")
    p.add_argument("--store-dtype", default="fp16", type=str, choices=["fp16", "fp32"])
    p.add_argument("--out", default="../data/esm_cache/biosnap_esm2_150m_1200_fp16.pt", type=str)
    p.add_argument("--dry-run", action="store_true", help="only scan CSVs and report the protein set")
    p.add_argument("--verify-cache", default=None, type=str,
                   help="check that a cache file covers every protein in the selected splits")
    return p.parse_args()


def csv_path(data, split, part):
    return os.path.join("../data", data, split, f"{part}.csv")


def collect_sequences(data, splits, max_len):
    """Unique raw sequences, deduplicated by string, across all selected splits."""
    seen = {}
    for split in splits:
        for part in ("train", "val", "test"):
            path = csv_path(data, split, part)
            if not os.path.exists(path):
                raise FileNotFoundError(path)
            df = pd.read_csv(path, usecols=["Protein"])
            for seq in df["Protein"].astype(str).unique():
                seen.setdefault(seq, None)
    seqs = list(seen.keys())
    print(f"[esm] {len(seqs)} unique protein sequences from splits: {', '.join(splits)}")
    print(f"[esm] truncation at {max_len} residues; "
          f"sequences longer: {sum(len(s) > max_len for s in seqs)}")
    return seqs


def key_for(seq, max_len):
    codes = integer_label_protein(seq, max_len)
    return codes.astype(np.uint8).tobytes()


def report_coverage(data, splits, seqs, max_len, key2idx):
    missing = 0
    for split in splits:
        for part in ("train", "val", "test"):
            df = pd.read_csv(csv_path(data, split, part), usecols=["Protein"])
            keys = {key_for(s, max_len) for s in df["Protein"].astype(str).unique()}
            miss = keys - set(key2idx)
            missing += len(miss)
            print(f"[verify] {split}/{part}: {len(keys)} unique, {len(miss)} missing")
    if missing:
        raise SystemExit(f"[verify] FAILED: {missing} proteins missing from cache")
    print("[verify] OK: all proteins covered")


def main():
    args = parse_args()
    splits = [s.strip() for s in args.splits.split(",") if s.strip()]
    seqs = collect_sequences(args.data, splits, args.max_len)

    total_res = sum(min(len(s), args.max_len) for s in seqs)
    est_gb = total_res * 640 * (2 if args.store_dtype == "fp16" else 4) / 1e9
    print(f"[esm] table size: {len(seqs)} x {args.max_len} x 640, "
          f"dtype={args.store_dtype}, about {est_gb:.2f} GB")

    if args.verify_cache is not None:
        blob = torch.load(args.verify_cache, map_location="cpu", weights_only=False)
        table = blob["emb"]
        print(f"[verify] cache {args.verify_cache}: shape={tuple(table.shape)}, "
              f"dtype={table.dtype}, keys={len(blob['key2idx'])}")
        report_coverage(args.data, splits, seqs, args.max_len, blob["key2idx"])
        return

    if args.dry_run:
        keys = [key_for(s, args.max_len) for s in seqs]
        print(f"[dry-run] unique keys: {len(set(keys))} (duplicates: {len(keys) - len(set(keys))})")
        print("[dry-run] no model loaded; rerun without --dry-run to build the cache")
        return

    import esm  # imported lazily so --dry-run / --verify-cache work without fair-esm

    if args.device == "auto":
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    else:
        device = torch.device(args.device)
    use_half = args.fp16 and device.type == "cuda"
    print(f"[esm] loading {args.model} on {device} (fp16={use_half})")

    if args.weights:
        model, alphabet = esm.pretrained.load_model_and_alphabet_local(args.weights)
    else:
        model, alphabet = getattr(esm.pretrained, args.model)()
    model.eval()
    if device.type == "cuda":
        model = model.cuda()
        if use_half:
            model = model.half()
    batch_converter = alphabet.get_batch_converter()
    repr_layer = args.repr_layer if args.repr_layer is not None else model.num_layers

    dim = getattr(model, "embed_dim", 640)
    store_dtype = torch.float16 if args.store_dtype == "fp16" else torch.float32
    table = torch.zeros(len(seqs), args.max_len, dim, dtype=store_dtype)

    key2idx = {}
    for idx, seq in enumerate(seqs):
        key2idx.setdefault(key_for(seq, args.max_len), idx)

    order = sorted(range(len(seqs)), key=lambda i: len(seqs[i]))
    for start in tqdm(range(0, len(order), args.batch_size), desc="ESM-2", unit="batch"):
        ids = order[start:start + args.batch_size]
        batch = [(str(i), seqs[i][:args.max_len]) for i in ids]
        _, _, tokens = batch_converter(batch)
        tokens = tokens.to(device)
        with torch.no_grad():
            out = model(tokens, repr_layers=[repr_layer], return_contacts=False)
        hidden = out["representations"][repr_layer]
        for j, i in enumerate(ids):
            length = min(len(seqs[i]), args.max_len)
            table[i, :length] = hidden[j, 1:1 + length].to(store_dtype).cpu()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    torch.save({
        "emb": table,
        "key2idx": key2idx,
        "meta": {
            "model": args.model,
            "repr_layer": repr_layer,
            "max_len": args.max_len,
            "dtype": args.store_dtype,
            "splits": splits,
        },
    }, args.out)
    print(f"[esm] saved {args.out} ({os.path.getsize(args.out) / 1e9:.2f} GB)")

    report_coverage(args.data, splits, seqs, args.max_len, key2idx)


if __name__ == "__main__":
    main()
