from typing import Any, Dict, List, Optional, Iterable
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json

from .config import settings
from .embeddings import embed_texts, embed_text
from .ingest import ingest_papers
from .retriever import Retriever
from .vectorstore import VectorStore, DocChunk
from .synthesis import synthesize_answer
from .websearch import web_search

app = FastAPI(title="UVTAB AI Revision Assistant - Electronics")

# CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state (simple MVP)
VS: Optional[VectorStore] = VectorStore.load()
RT: Optional[Retriever] = Retriever(VS) if VS else None


class AskRequest(BaseModel):
    question: str
    mode: Optional[str] = "answer"  # future: "answer" | "discuss"
    use_web: Optional[bool] = None   # if None, fallback to env USE_WEB


class AskResponse(BaseModel):
    answer: str
    citations: List[Dict[str, Any]]


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "papers_dir": settings.PAPERS_DIR,
        "index_dir": settings.INDEX_DIR,
        "has_index": bool(VS is not None),
        "top_k": settings.TOP_K,
    }


@app.post("/api/reindex")
def reindex() -> Dict[str, Any]:
    global VS, RT
    # Ingest
    chunks: List[DocChunk] = ingest_papers()
    if not chunks:
        raise HTTPException(status_code=400, detail="No text extracted from PDFs. Ensure PDFs contain text; OCR will be added later.")

    # Embed
    texts = [c.text for c in chunks]
    embs = embed_texts(texts)

    # Build store
    dim = embs.shape[1]
    store = VectorStore(dim)
    store.add(embs, chunks)
    store.save()

    VS = store
    RT = Retriever(VS)

    return {"indexed_chunks": len(chunks), "dim": dim}


@app.post("/api/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="question is required")
    if RT is None:
        raise HTTPException(status_code=503, detail="Index not loaded. Run /api/reindex first.")

    # Simple gate: greetings/too-short
    q = req.question.strip()
    if len(q.split()) < 3 or q.lower() in {"hi", "hello", "hey", "yo"}:
        return AskResponse(
            answer=(
                "Hi, how are you? Welcome to the UVTAB revision classroom. How may I help you today?"
            ),
            citations=[],
        )

    # Small-talk detector (no citations, just a friendly reply)
    ql = q.lower()
    SMALLTALK = (
        "how are you",
        "how are you?",
        "what can you do",
        "who are you",
        "help",
        "what is this",
        "tell me about yourself",
    )
    if any(phrase in ql for phrase in SMALLTALK):
        return AskResponse(
            answer=(
                "Hi, how are you? Welcome to the UVTAB revision classroom. How may I help you today?"
            ),
            citations=[],
        )

    top_k = settings.TOP_K
    # Get FAISS scores to judge relevance
    q_emb = embed_text(q)
    scores, idxs, metas = VS.search(q_emb, top_k)  # type: ignore

    # Prepare retrieved payload with text for synthesis and citations for response
    retrieved_payload: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    for i, r in enumerate(metas):
        if r is None:
            continue
        retrieved_payload.append({
            "file": r.source_file,
            "page": r.page,
            "text": r.text,
            "year": r.year,
            "semester": r.semester,
            "chunk_id": r.id,
            "score": float(scores[i]) if i < len(scores) else None,
        })
        citations.append({
            "file": r.source_file,
            "page": r.page,
            "year": r.year,
            "semester": r.semester,
            "chunk_id": r.id,
        })

    # Optionally augment with web results
    use_web_flag = req.use_web
    if use_web_flag is None:
        use_web_flag = os.getenv("USE_WEB", "false").lower() in ("1", "true", "yes", "y")
    if use_web_flag:
        web_results = web_search(req.question, max_results=3)
        if web_results:
            for wr in web_results:
                retrieved_payload.append(wr)
                citations.append({
                    "file": wr.get("file"),
                    "page": wr.get("page", 0),
                    "url": wr.get("url"),
                    "chunk_id": wr.get("url", "web"),
                })

    # Scope guard: if top local similarity is too low and no web results, decline as out-of-scope
    max_score = float(max(scores)) if scores is not None and len(scores) > 0 else 0.0
    has_web = any(c.get("url") for c in citations)
    if max_score < settings.SCOPE_MIN_SCORE and not has_web:
        return AskResponse(
            answer=(
                f"Out of scope: This assistant focuses on {settings.SCOPE_NAME}.\n\n"
                "Please ask an exam-style question within this scope (e.g., Zener diode regulation, RLC resonance, PN junction V–I)."
            ),
            citations=[],
        )

    answer = synthesize_answer(req.question, retrieved_payload, mode=req.mode or "answer")

    return AskResponse(answer=answer, citations=citations)


def _stream_text_chunks(text: str, chunk_size: int = 40) -> Iterable[bytes]:
    """Yield Server-Sent Events (SSE) data frames for the given text."""
    # Send small chunks to simulate typing
    for i in range(0, len(text), chunk_size):
        delta = text[i:i+chunk_size]
        payload = {"delta": delta}
        yield f"data: {json.dumps(payload)}\n\n".encode("utf-8")


@app.post("/api/ask_stream")
def ask_stream(req: AskRequest):
    """Stream the assistant's answer as it is generated (typing effect).

    Note: For now we stream after synthesis is ready to ensure compatibility
    even without OpenAI streaming support.
    """
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="question is required")
    if RT is None:
        raise HTTPException(status_code=503, detail="Index not loaded. Run /api/reindex first.")

    # Use the same retrieval pipeline as /api/ask
    q = req.question.strip()
    q_emb = embed_text(q)
    top_k = settings.TOP_K
    scores, idxs, metas = VS.search(q_emb, top_k)  # type: ignore

    retrieved_payload: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    for i, r in enumerate(metas):
        if r is None:
            continue
        retrieved_payload.append({
            "file": r.source_file,
            "page": r.page,
            "text": r.text,
            "year": r.year,
            "semester": r.semester,
            "chunk_id": r.id,
            "score": float(scores[i]) if i < len(scores) else None,
        })
        citations.append({
            "file": r.source_file,
            "page": r.page,
            "year": r.year,
            "semester": r.semester,
            "chunk_id": r.id,
        })

    # Scope guard
    max_score = float(max(scores)) if scores is not None and len(scores) > 0 else 0.0
    if max_score < settings.SCOPE_MIN_SCORE:
        final_text = (
            f"Out of scope: This assistant focuses on {settings.SCOPE_NAME}. "
            "Please ask within this scope."
        )

        def gen_decline():
            for b in _stream_text_chunks(final_text):
                yield b
            yield f"data: {json.dumps({'done': True, 'citations': []})}\n\n".encode("utf-8")

        return StreamingResponse(gen_decline(), media_type="text/event-stream")

    # Synthesize full answer, then stream it as chunks
    answer = synthesize_answer(q, retrieved_payload, mode=req.mode or "answer")

    def gen():
        for b in _stream_text_chunks(answer):
            yield b
        yield f"data: {json.dumps({'done': True, 'citations': citations})}\n\n".encode("utf-8")

    return StreamingResponse(gen(), media_type="text/event-stream")
