import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except Exception:
        return default

def _bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "y", "on")

def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except Exception:
        return default


@dataclass
class Settings:
    PAPERS_DIR: str = os.getenv("PAPERS_DIR", "./papers")
    INDEX_DIR: str = os.getenv("INDEX_DIR", "./data/index")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    TOP_K: int = _int("TOP_K", 5)
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = _int("PORT", 8000)
    # Reranker configuration
    RERANK: bool = _bool("RERANK", False)
    RERANK_FETCH_K: int = _int("RERANK_FETCH_K", 30)
    RERANK_MODEL: str = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
    # Scope guard configuration
    SCOPE_NAME: str = os.getenv("SCOPE_NAME", "UVTAB Electronics")
    SCOPE_MIN_SCORE: float = _float("SCOPE_MIN_SCORE", 0.35)


settings = Settings()

# Ensure directories exist
os.makedirs(settings.PAPERS_DIR, exist_ok=True)
os.makedirs(settings.INDEX_DIR, exist_ok=True)
