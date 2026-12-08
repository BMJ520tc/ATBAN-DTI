"""Frozen ESM-2 residue embeddings loaded from a precomputed lookup table.

The cache is keyed by the integer protein encoding from
utils.integer_label_protein, so training keeps passing the same integer
tensor that the 26-letter embedding path uses.
"""
import numpy as np
import torch
from torch import nn


class ESMEmbedding(nn.Module):
    def __init__(self, cache_path, esm_dim=640):
        super().__init__()
        blob = torch.load(cache_path, map_location="cpu", weights_only=False)
        table = blob["emb"]
        if table.dim() != 3 or table.size(-1) != esm_dim:
            raise ValueError(
                f"ESM cache {cache_path} has shape {tuple(table.shape)}, "
                f"expected [N, L, {esm_dim}]"
            )
        # Plain attribute, not a buffer: model.to(device) must leave this on CPU
        # so the 1.4 GB table does not occupy VRAM.
        self.table = table
        self.key2idx = blob["key2idx"]
        self.esm_dim = esm_dim

    def forward(self, codes):
        arr = codes.detach().to(torch.uint8).cpu().numpy()
        try:
            idx = np.fromiter(
                (self.key2idx[row.tobytes()] for row in arr),
                dtype=np.int64,
                count=arr.shape[0],
            )
        except KeyError as exc:
            raise KeyError(
                f"protein sequence not found in ESM cache {self.table.shape}; "
                "rerun precompute_esm.py over all splits that will be trained"
            ) from exc
        return self.table[torch.from_numpy(idx)]
