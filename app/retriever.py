from typing import List, Optional
import logging

from .embeddings import embed_text
from .vectorstore import VectorStore, DocChunk
from .config import settings

try:
    from .rerank import Reranker  # lazy import model only if used
except Exception:
    Reranker = None  # type: ignore


class Retriever:
    def __init__(self, store: VectorStore):
        self.store = store
        self._reranker = None
        if settings.RERANK and Reranker is not None:
            try:
                self._reranker = Reranker()
            except Exception as e:
                logging.exception("Failed to initialize reranker; continuing without it")
                self._reranker = None

    def query(self, text: str, top_k: int) -> List[DocChunk]:
        emb = embed_text(text)
        fetch_k = max(top_k, settings.RERANK_FETCH_K if settings.RERANK else top_k)
        scores, idxs, metas = self.store.search(emb, fetch_k)

        # No reranker -> original top_k
        if not settings.RERANK or self._reranker is None:
            out: List[DocChunk] = []
            for m in metas[:top_k]:
                if m is not None:
                    out.append(m)
            return out

        # Rerank top fetch_k using cross-encoder
        passages: List[str] = []
        valids: List[DocChunk] = []
        for m in metas:
            if m is None:
                continue
            valids.append(m)
            passages.append(m.text)

        if not passages:
            return []

        try:
            idx_scores = self._reranker.rerank(text, passages)  # type: ignore
            reranked: List[DocChunk] = [valids[i] for i, _ in idx_scores[:top_k]]
            return reranked
        except Exception:
            logging.exception("Rerank error; returning ANN results")
            out: List[DocChunk] = []
            for m in metas[:top_k]:
                if m is not None:
                    out.append(m)
            return out
