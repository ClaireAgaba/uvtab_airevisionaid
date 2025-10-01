from functools import lru_cache
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
from .config import settings


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def embed_texts(texts: List[str]) -> np.ndarray:
    model = get_model()
    # Convert to list of strings, handle empties
    clean_texts = [t if isinstance(t, str) and t.strip() else "" for t in texts]
    embs = model.encode(clean_texts, show_progress_bar=False, normalize_embeddings=True)
    return np.array(embs, dtype=np.float32)


def embed_text(text: str) -> np.ndarray:
    return embed_texts([text])
