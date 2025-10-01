import os
import re
from typing import Dict, Iterable, List, Tuple

import fitz  # PyMuPDF

from .config import settings
from .vectorstore import DocChunk


QUESTION_SPLIT_RE = re.compile(r"(?mi)^(?:question\s*\d+\.?|q\s*\d+\.?|\d+\.)\s")
SUBPART_RE = re.compile(r"(?m)(\([a-z]\))\s|")


def _extract_text_per_page(pdf_path: str) -> List[str]:
    texts: List[str] = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            txt = page.get_text("text") or ""
            texts.append(txt)
    return texts


def _infer_metadata_from_filename(fname: str) -> Tuple[str, str]:
    # crude parse: ... year X semester Y ...
    low = fname.lower()
    year = ""
    sem = ""
    m = re.search(r"year\s*(\d)", low)
    if m:
        year = m.group(1)
    m2 = re.search(r"semester\s*(\d)", low)
    if m2:
        sem = m2.group(1)
    return year, sem


def _chunk_page_text(text: str) -> List[str]:
    # Try to split by question markers; fallback to large paragraphs
    chunks: List[str] = []
    lines = [l.strip() for l in text.splitlines()]
    buf: List[str] = []
    def flush():
        if buf:
            t = "\n".join(buf).strip()
            if len(t) > 30:  # skip tiny fragments
                chunks.append(t)
            buf.clear()
    for ln in lines:
        if QUESTION_SPLIT_RE.match(ln):
            flush()
            buf.append(ln)
        else:
            buf.append(ln)
    flush()
    # If no question markers, make coarse chunks by length
    if not chunks and text:
        words = text.split()
        step = 180
        cur: List[str] = []
        for w in words:
            cur.append(w)
            if len(cur) >= step:
                chunks.append(" ".join(cur))
                cur = []
        if cur:
            chunks.append(" ".join(cur))
    return chunks


def ingest_papers() -> List[DocChunk]:
    """Walk `settings.PAPERS_DIR`, parse PDFs, chunk into DocChunk list."""
    base = settings.PAPERS_DIR
    chunks: List[DocChunk] = []
    for root, _, files in os.walk(base):
        for f in files:
            if not f.lower().endswith(".pdf"):
                continue
            path = os.path.join(root, f)
            try:
                pages = _extract_text_per_page(path)
            except Exception:
                # skip unreadable for now (OCR later)
                continue
            year, sem = _infer_metadata_from_filename(f)
            for i, ptxt in enumerate(pages, start=1):
                if not (ptxt and ptxt.strip()):
                    continue
                parts = _chunk_page_text(ptxt)
                for j, part in enumerate(parts):
                    cid = f"{f}::p{i}::c{j}"
                    chunks.append(DocChunk(
                        id=cid,
                        text=part,
                        source_file=f,
                        page=i,
                        year=year or None,
                        semester=sem or None,
                    ))
    return chunks
