from __future__ import annotations
import hashlib
import math
import re


class HashEmbedder:
    """Deterministic bag-of-words hashing embedder. NOT semantic: used for tests
    and offline runs so the pipeline works without downloading a model."""

    def __init__(self, dim: int = 256):
        self.dim = dim

    def embed(self, texts: list) -> list:
        out = []
        for t in texts:
            v = [0.0] * self.dim
            for w in re.findall(r"[a-z0-9]+", t.lower()):
                h = int(hashlib.md5(w.encode()).hexdigest(), 16)
                v[h % self.dim] += 1.0
            norm = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / norm for x in v])
        return out
