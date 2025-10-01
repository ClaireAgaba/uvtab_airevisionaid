import os
import re
from typing import List, Dict, Any

from .config import settings

try:
    from openai import OpenAI  # type: ignore
except Exception:  # openai may not be installed yet
    OpenAI = None  # type: ignore


EXAMINER_SYSTEM_PROMPT = (
    "You are a UVTAB Electronics examiner and instructor. "
    "Given a student's question and retrieved excerpts from past papers, "
    "produce a concise, step-by-step answer with key formulas, units, and marking-scheme cues. "
    "Cite sources by filename and page when relevant. If something is inferred beyond the sources, "
    "label it as 'Examiner guidance (inferred)'."
)


def _format_context(chunks: List[Dict[str, Any]]) -> str:
    lines = []
    for ch in chunks:
        file = ch.get("file")
        page = ch.get("page")
        text = ch.get("text", "").replace("\n", " ")
        lines.append(f"[Source: {file} p.{page}] {text}")
    return "\n".join(lines)


def _extract_related_questions(chunks: List[Dict[str, Any]], limit: int = 8) -> List[str]:
    """Heuristically extract 'Question ...' lines from retrieved text to list past-paper items."""
    seen = set()
    out: List[str] = []
    pattern = re.compile(r"(?mi)^\s*(question\s+\w+[^\n]*)")
    for ch in chunks:
        txt = ch.get("text") or ""
        for m in pattern.findall(txt):
            line = re.sub(r"\s+", " ", m).strip()
            if line.lower() in seen:
                continue
            seen.add(line.lower())
            out.append(line)
            if len(out) >= limit:
                return out
    return out


def synthesize_answer(question: str, retrieved: List[Dict[str, Any]], mode: str = "answer") -> str:
    """Generate an examiner-style answer. Uses OpenAI if configured; otherwise returns a placeholder using retrieved text."""
    # If no OpenAI available or no API key, fall back
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    if not api_key or OpenAI is None:
        # Fallback: concise summary from top snippet + related questions list
        top_snip = ""
        for r in retrieved:
            t = (r.get("text") or "").strip()
            if len(t) > 60:
                top_snip = re.sub(r"\s+", " ", t)[:500]
                break
        related = _extract_related_questions(retrieved)
        answer_lines = [
            "Examiner-style answer (concise, fallback):",
        ]
        if top_snip:
            answer_lines += [
                f"Summary from sources: {top_snip}...",
            ]
        answer_lines += [
            "\nKey steps:",
            "1) Identify the concept and knowns.",
            "2) Write the governing relations/formulas (with units).",
            "3) Compute/derive and interpret the result.",
        ]
        if related:
            answer_lines += ["\nRelated UVTAB past questions:"]
            for ql in related:
                answer_lines.append(f"- {ql}")
        return "\n".join(answer_lines)

    # Use OpenAI
    client = OpenAI(api_key=api_key)
    context = _format_context(retrieved)
    related_list = _extract_related_questions(retrieved)
    related_block = "\n".join(f"- {q}" for q in related_list) if related_list else "(none found)"

    messages = [
        {"role": "system", "content": EXAMINER_SYSTEM_PROMPT},
        {"role": "user", "content": (
            f"Mode: {mode}\n\n"
            f"Student Question:\n{question}\n\n"
            f"Retrieved Excerpts (use for citations):\n{context}\n\n"
            f"Related UVTAB question headings extracted from sources:\n{related_block}\n\n"
            "Instructions: Answer in UVTAB examiner style with steps, formulas, and marking cues. "
            "Cite sources by filename and page in-line where used (e.g., [ELECTRONICS... p.2]). "
            "If unsure or extrapolating beyond sources, mark it as 'Examiner guidance (inferred)'."
        )},
    ]

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
        )
        base = resp.choices[0].message.content or ""
        if related_list:
            base += "\n\nRelated UVTAB past questions:\n" + "\n".join(f"- {q}" for q in related_list)
        return base
    except Exception:
        # On any error, fallback
        excerpts = []
        for r in retrieved:
            preview = (r.get("text", "").strip() or "").replace("\n", " ")
            excerpts.append(f"[Source: {r.get('file')} p.{r.get('page')}] {preview[:350]}...")
        header = "Examiner-style guidance (fallback due to LLM error):\n- Identify the core concept(s).\n- Outline key formulas and units.\n- Provide a concise step-by-step solution.\n\nRelevant excerpts:\n"
        return header + ("\n\n".join(excerpts) if excerpts else "No relevant context found.")
