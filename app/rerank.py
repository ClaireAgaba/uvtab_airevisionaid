from typing import List, Tuple

from sentence_transformers import CrossEncoder

from .config import settings


class Reranker:
    def __init__(self):
        self.model = CrossEncoder(settings.RERANK_MODEL)

    def rerank(self, query: str, passages: List[str]) -> List[Tuple[int, float]]:
        """Return list of (index, score) sorted by score descending."""
        pairs = [[query, p] for p in passages]
        scores = self.model.predict(pairs)  # type: ignore
        # Pair original index with score
        idx_scores = list(enumerate(scores))
        idx_scores.sort(key=lambda x: x[1], reverse=True)
        return idx_scores
