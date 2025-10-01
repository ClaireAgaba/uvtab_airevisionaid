import json
import os
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np

from .config import settings


INDEX_FILE = os.path.join(settings.INDEX_DIR, "faiss.index")
META_FILE = os.path.join(settings.INDEX_DIR, "meta.jsonl")


@dataclass
class DocChunk:
    id: str
    text: str
    source_file: str
    page: int
    section: Optional[str] = None
    year: Optional[str] = None
    semester: Optional[str] = None


class VectorStore:
    def __init__(self, dim: int):
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)  # using cosine with normalized embeddings
        self.meta: List[DocChunk] = []

    @staticmethod
    def _normalize(v: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
        return v / norms

    def add(self, embeddings: np.ndarray, metas: List[DocChunk]):
        if embeddings.dtype != np.float32:
            embeddings = embeddings.astype(np.float32)
        # Assume embeddings already normalized from model; safe-guard
        normed = self._normalize(embeddings)
        self.index.add(normed)
        self.meta.extend(metas)

    def search(self, query_emb: np.ndarray, top_k: int) -> Tuple[np.ndarray, np.ndarray, List[DocChunk]]:
        if query_emb.ndim == 1:
            query_emb = query_emb[np.newaxis, :]
        if query_emb.dtype != np.float32:
            query_emb = query_emb.astype(np.float32)
        normed = self._normalize(query_emb)
        scores, idxs = self.index.search(normed, top_k)
        result_meta: List[DocChunk] = []
        for i in idxs[0]:
            if i == -1:
                result_meta.append(None)  # type: ignore
            else:
                result_meta.append(self.meta[i])
        return scores[0], idxs[0], result_meta

    def save(self):
        os.makedirs(settings.INDEX_DIR, exist_ok=True)
        faiss.write_index(self.index, INDEX_FILE)
        with open(META_FILE, "w", encoding="utf-8") as f:
            for m in self.meta:
                f.write(json.dumps(asdict(m), ensure_ascii=False) + "\n")

    @classmethod
    def load(cls) -> Optional["VectorStore"]:
        if not (os.path.exists(INDEX_FILE) and os.path.exists(META_FILE)):
            return None
        index = faiss.read_index(INDEX_FILE)
        # Determine dim
        dim = index.d
        vs = cls(dim)
        vs.index = index
        meta: List[DocChunk] = []
        with open(META_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                meta.append(DocChunk(**obj))
        vs.meta = meta
        return vs
