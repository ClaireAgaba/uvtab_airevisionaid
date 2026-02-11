from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

# Output path
OUT = Path(__file__).resolve().parents[1] / "docs" / "UVTAB_Revision_Assistant_Proposal.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

doc = Document()

# Styles
styles = doc.styles
styles['Normal'].font.name = 'Times New Roman'
sizes = {
    'title': 16,
    'h1': 14,
    'h2': 12,
    'p': 12,
}

def add_title(text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(sizes['title'])
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_heading(text: str, level: int = 1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(sizes['h1'] if level == 1 else sizes['h2'])


def add_bullet(text: str):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(sizes['p'])


def add_para(text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(sizes['p'])


# Document content
add_title('UVTAB Revision Assistant – Retrieval-Augmented AI for UVTAB Business Studies')

# Chapter 1
add_heading('Chapter 1: Introduction', level=1)
add_heading('Background', level=2)
add_para('UVTAB candidates often prepare with scattered materials (curricula, marking guides, past papers). Finding relevant content quickly is hard, especially for group discussions and targeted revision.')
add_para('Advances in Retrieval-Augmented Generation (RAG) enable systems that search a curated collection and synthesize grounded answers with citations, improving trust and learning efficiency.')

add_heading('Problem Statement', level=2)
add_para('Students and instructors lack a unified, intelligent platform to query UVTAB materials and receive concise, examiner-style answers linked to authoritative sources (curriculum, marking guides, past papers).')
add_para('Existing general-purpose chatbots are not domain-grounded and may hallucinate or omit citations.')

add_heading('Main Objective', level=2)
add_para('Design and implement a RAG-based AI assistant that enables UVTAB Business Diploma/Certificate learners to ask questions and receive concise, source-cited answers suitable for personal and group revision.')

add_heading('Specific Objectives', level=2)
for item in [
    'Ingest and index UVTAB Business materials (curricula, marking guides, past papers) into a searchable vector store.',
    'Implement question answering that retrieves top‑K relevant chunks and synthesizes an examiner-style response with citations.',
    'Provide a simple, responsive web interface for asking questions, viewing answers, and reviewing sources.',
    'Enable reindexing to incorporate newly added PDFs and support evolving content.',
    'Evaluate the assistant qualitatively (relevance, faithfulness, citation accuracy) and iteratively refine.',
]:
    add_bullet(item)

add_heading('Significance', level=2)
for item in [
    'Enhances study efficiency via focused, cited responses.',
    'Supports group discussion and teacher facilitation with grounded context.',
    'Reduces friction in accessing and relating multiple UVTAB materials.',
]:
    add_bullet(item)

add_heading('Project Scope', level=2)
for item in [
    'Initial focus: UVTAB Business Diploma and Certificate materials.',
    'Document types: PDF files with selectable text (OCR for scans is future work).',
    'Features: ingestion, indexing, retrieval, answer synthesis, citations, reindexing, web UI.',
    'Out‑of‑scope (v1): automated grading, exam generation at scale, multi-user accounts/analytics, full OCR pipeline.',
]:
    add_bullet(item)

# Chapter 2
add_heading('Chapter 2: Literature Review', level=1)
add_heading('Retrieval-Augmented Generation (RAG)', level=2)
add_para('RAG combines information retrieval with generative models to improve factuality and reduce hallucinations. It grounds outputs in a curated corpus, useful for education and domain QA.')

add_heading('Sentence Embeddings for Semantic Search', level=2)
add_para('Sentence-BERT and related transformer variants offer dense vector representations enabling semantic similarity search over documents (vs. keyword-only search).')

add_heading('Vector Databases and Approximate Nearest Neighbor (ANN)', level=2)
add_para('FAISS provides efficient similarity search over large embeddings; widely used for RAG pipelines and scalable retrieval.')

add_heading('Educational QA Systems', level=2)
add_para('Prior work highlights the importance of citation, transparency, and scope control to maintain trust and combat hallucinations. Grounding responses in authoritative sources aligns with best practices in ed-tech.')

add_heading('Prompting and Style Guidance', level=2)
add_para('System prompts can enforce structure (steps, formulas, marking cues) and citation behavior. Scope guards help decline or caution on out-of-domain questions.')

# Chapter 3
add_heading('Chapter 3: Methodology', level=1)
add_heading('System Overview', level=2)
add_para('Architecture: Web client (Vite/React) + API (FastAPI) + Embeddings + FAISS vector store.')
add_para('Data flow:')
for step in [
    'Ingestion: walk materials/, parse PDFs (PyMuPDF), chunk text with heuristics, attach metadata.',
    'Embedding: sentence-transformers/all-MiniLM-L6-v2 creates normalized vectors for chunks.',
    'Indexing: FAISS stores vectors + metadata for top‑K retrieval.',
    'QA: embed query, retrieve top‑K, synthesize an examiner-style answer with citations.',
    'Optional LLM: if OPENAI_API_KEY is provided, use OpenAI chat model; otherwise use a concise fallback summary from retrieved text.',
]:
    add_bullet(step)

add_heading('Data Collection', level=2)
add_para('UVTAB Business Diploma/Certificate curricula, marking guides, and past papers curated in materials/ organized by folders. Only text-extractable PDFs are indexed in v1.')

add_heading('“Training” vs. Indexing', level=2)
add_para('No supervised fine‑tuning on your data. The project uses a pre-trained model for embeddings (self‑supervised by its authors). Your step is indexing (embedding + FAISS), not gradient-based training.')

add_heading('Retrieval & Synthesis', level=2)
add_para('Retrieval: cosine similarity or inner-product via FAISS; TOP_K tunable. Synthesis: examiner-style prompt requests steps, formulas, marking cues, and citations. Scope guard declines out-of-scope queries based on similarity thresholds.')

add_heading('Evaluation', level=2)
for item in [
    'Relevance: do retrieved chunks align with the question?',
    'Faithfulness: are claims supported by cited text?',
    'Citation accuracy: do filenames and pages match?',
    'User testing with representative Business questions; iterative tuning.',
]:
    add_bullet(item)

add_heading('Ethical/Legal Considerations', level=2)
for item in [
    'Use only permitted materials. Respect copyright and institutional guidelines.',
    'Avoid storing personal data.',
    'Provide disclaimers and encourage verification against cited sources.',
]:
    add_bullet(item)

add_heading('Risk Mitigation', level=2)
for item in [
    'Hallucinations: citations and scope guard.',
    'OCR gaps: plan future OCR integration (Tesseract).',
    'Performance: cache embeddings; persist index; control TOP_K.',
]:
    add_bullet(item)

# Chapter 4
add_heading('Chapter 4: Budget and Timeframe', level=1)
add_heading('Timeframe (indicative 10–12 weeks)', level=2)
for item in [
    'Week 1–2: Requirements, corpus curation, data organization.',
    'Week 3–4: Ingestion and embedding pipeline; FAISS index.',
    'Week 5–6: API endpoints (/api/reindex, /api/ask) and scope guard.',
    'Week 7–8: Frontend UI, citations view, UX polish.',
    'Week 9: Evaluation with sample questions; tuning.',
    'Week 10: Documentation, presentation, and demo prep.',
    'Week 11–12 (buffer): OCR spike, deployment experiments (optional).',
]:
    add_bullet(item)

add_heading('Budget (local-first, minimal cost)', level=2)
for item in [
    'Development: existing laptop/desktop.',
    'Software: open-source (FastAPI, FAISS, PyMuPDF, Sentence-Transformers, Vite/React).',
    'Optional Cloud (later): Frontend hosting (free tiers), Backend hosting with volume (~$5–$15/month), OpenAI API (pay‑as‑you‑go).',
    'Miscellaneous: domain name (~$10–$15/year) if needed.',
]:
    add_bullet(item)

# Chapter 5
add_heading('Chapter 5: References', level=1)
for ref in [
    'Lewis, P. et al. “Retrieval-Augmented Generation for Knowledge-Intensive NLP.”',
    'Reimers, N., Gurevych, I. “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.”',
    'Johnson, J., Douze, M., Jégou, H. “Billion-scale similarity search with GPUs.” (FAISS)',
    'FastAPI Documentation: https://fastapi.tiangolo.com/',
    'Sentence-Transformers: https://www.sbert.net/',
    'FAISS: https://github.com/facebookresearch/faiss',
    'PyMuPDF (fitz): https://pymupdf.readthedocs.io/',
    'Vite: https://vitejs.dev/',
    'React: https://react.dev/',
    'OpenAI API (if used): https://platform.openai.com/',
]:
    add_bullet(ref)

# Save
doc.save(str(OUT))
print(f"Wrote {OUT}")
