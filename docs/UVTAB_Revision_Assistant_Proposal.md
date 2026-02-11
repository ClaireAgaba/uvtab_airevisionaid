# UVTAB Revision Assistant – Retrieval-Augmented AI for UVTAB Business Studies

## Abstract

This project proposes the UVTAB Revision Assistant, a retrieval-augmented AI system tailored to UVTAB Business Diploma/Certificate materials. By grounding responses in authoritative sources (curricula, marking guides, and past papers), the assistant delivers concise examiner-style answers with citations, supporting effective personal study, teacher facilitation, and group discussions. The system uses a semantic search index over curated materials and synthesizes transparent, verifiable answers that improve learning efficiency and trust.

## Chapter 1: Introduction

### 1.1 Background
UVTAB candidates typically prepare using dispersed resources—curricula, marking guides, textbooks, and past papers—often stored in separate folders or shared informally. This fragmentation makes it hard to quickly find accurate, contextually relevant content during revision or discussion. In parallel, advances in Retrieval-Augmented Generation (RAG) combine information retrieval with large language models to produce grounded, cited outputs, offering an opportunity to unify UVTAB study workflows.

### 1.2 Problem Statement
There is currently no unified, domain-grounded study assistant for UVTAB Business Studies that can answer questions with authoritative citations. General-purpose chatbots are prone to hallucinations, lack UVTAB-specific scope control, and rarely provide reliable references, leading to inefficiencies and reduced trust.

### 1.3 Aim and Objectives
• Aim: Design and implement a RAG-based assistant that enables UVTAB learners and instructors to ask questions and receive concise, examiner-style answers with citations from trusted UVTAB sources.

• Specific Objectives:
  1) Ingest and index UVTAB Business materials (curricula, marking guides, past papers) into a searchable vector store.
  2) Implement question answering that retrieves top‑K relevant chunks and synthesizes an examiner-style response with citations.
  3) Provide a responsive web interface for asking questions, viewing answers, and reviewing sources.
  4) Enable reindexing to incorporate newly added PDFs and support evolving content.
  5) Evaluate the assistant qualitatively (relevance, faithfulness, citation accuracy) and refine iteratively.

### 1.4 Research Questions
1) To what extent can a RAG-based assistant retrieve and cite relevant UVTAB content for typical Business Studies questions?
2) How do prompting and scope-guard strategies affect faithfulness and citation accuracy?
3) What UX features best support students and teachers during revision and discussion?

### 1.5 Significance of the Study
• Academic/Scientific: Demonstrates an applied RAG pipeline for a specific educational context, contributing practical insights on grounding, prompt design, and evaluation.

• Pedagogical/Students: Improves study efficiency through focused, cited answers; helps learners cross-reference syllabus topics and marking cues; supports group discussions.

• Teachers/Instructors: Provides a quick way to surface authoritative passages for lesson facilitation, clarifying expectations aligned with marking guides.

• Institutional/Operational: Encourages use of permitted, centralized materials; reduces redundant searches and ad-hoc resource sharing.

### 1.6 Scope and Delimitations
• Scope (v1): UVTAB Business Diploma and Certificate materials; text-extractable PDFs; features include ingestion, indexing, retrieval, answer synthesis, citations, reindexing, and a web UI.

• Delimitations: Excludes automated grading, large-scale exam generation, analytics, user accounts, and a full OCR pipeline in the initial version.

### 1.7 Assumptions and Limitations
• Assumptions: Access to permitted UVTAB materials; PDFs are largely text-extractable; users will cross-check citations.

• Limitations: Scanned PDFs may require OCR (planned future work); occasional retrieval gaps; dependency on embedding quality and corpus coverage.

### 1.8 Definition of Key Terms
• Retrieval-Augmented Generation (RAG): A paradigm that combines information retrieval with generation to improve factual grounding.

• Vector Store/Index: A database that stores dense embeddings to support semantic similarity search.

• Faithfulness: The degree to which generated answers are supported by cited source text.

## Chapter 2: Literature Review

### 2.1 Retrieval-Augmented Generation (RAG)
RAG combines retrieval with generation to improve factuality and reduce hallucinations by grounding outputs in a curated corpus. In education, RAG enables transparent, cited answers that help learners verify claims.

### 2.2 Sentence Embeddings for Semantic Search
Sentence-BERT and related transformer models provide dense vector representations enabling semantic similarity search beyond keywords, improving recall for paraphrased or concept-based queries.

### 2.3 Vector Databases and Approximate Nearest Neighbor (ANN)
Libraries like FAISS enable efficient similarity search across large embedding spaces, supporting scalable retrieval in RAG pipelines.

### 2.4 Educational QA Systems and Trust
Research emphasizes citation, transparency, and scope control to maintain trust. Aligning responses with authoritative materials and marking guides is key in assessment-aligned study settings.

### 2.5 Prompting, Style, and Safety
System prompts can enforce structure (steps, formulas, marking cues) and citation behavior. Scope guards prevent out-of-domain answers by checking similarity thresholds and providing cautions or declines.

## Chapter 3: Methodology

### 3.1 Research/Development Design
A design–build–evaluate cycle. We iteratively construct the system, test with representative UVTAB questions, and refine prompts, retrieval, and UI.

### 3.2 System Architecture
• Client: Vite/React web UI for queries, answers, and citation inspection.

• Server/API: FastAPI endpoints for reindexing and question answering.

• Retrieval Layer: Sentence-Transformers embeddings with FAISS index for ANN search.

• Generation Layer: Examiner-style synthesis using retrieved chunks; optional LLM (OpenAI) if enabled.

### 3.3 Data Sources and Collection
• Sources: UVTAB Business curricula, marking guides, and past papers curated in `materials/`, organized by level/topic.

• Inclusion: Only text-extractable PDFs in v1; scanned PDFs queued for future OCR.

### 3.4 Ingestion and Preprocessing
• Parsing: PyMuPDF extracts text and metadata (filename, page).

• Chunking: Heuristic segmentation (heading-aware where feasible) to balance context and retrieval precision.

• Embeddings: `sentence-transformers/all-MiniLM-L6-v2` with normalized vectors.

• Indexing: FAISS (cosine/inner-product) with metadata for citations.

### 3.5 Question Answering Pipeline
1) Embed query and retrieve top‑K chunks.
2) Apply examiner-style prompt to synthesize steps, formulas, and marking cues.
3) Attach citations (filename and page) and display retrieved snippets.
4) Scope guard: if similarity below threshold, caution/decline to avoid hallucinations.

### 3.6 Evaluation Strategy
• Qualitative metrics: relevance, faithfulness, citation accuracy.

• Procedure: Create a set of representative Business questions; perform user testing with students/teachers; iterate on prompts and `TOP_K`.

### 3.7 Ethical and Legal Considerations
• Use only permitted materials; respect copyright.

• Avoid storing personal data; provide disclaimers; encourage verification against cited sources.

### 3.8 Risk Management
• Hallucinations: enforce citations and scope guard.

• OCR gaps: plan Tesseract integration.

• Performance: cache embeddings, persist index, control `TOP_K`.

## Chapter 4: Work Plan and Budget

### 4.1 Work Plan (10–12 weeks)
• Week 1–2: Requirements, corpus curation, data organization.

• Week 3–4: Ingestion and embedding pipeline; FAISS index.

• Week 5–6: API endpoints (`/api/reindex`, `/api/ask`) and scope guard.

• Week 7–8: Frontend UI, citations panel, UX polish.

• Week 9: Evaluation with sample questions; tuning.

• Week 10: Documentation, presentation, and demo prep.

• Week 11–12 (buffer): OCR spike and deployment experiments (optional).

### 4.2 Deliverables
• Curated `materials/` corpus and index artifacts.

• Functional web app with citation-backed QA.

• Evaluation notes and iteration log.

• Final report, slide deck, and demo.

### 4.3 Budget (minimal, local-first)
• Development: existing laptop/desktop.

• Software: open-source (FastAPI, FAISS, PyMuPDF, Sentence-Transformers, Vite/React).

• Optional Cloud (later):
  – Frontend hosting: Free tier (Netlify/Vercel/Cloudflare Pages).
  – Backend hosting with volume: ~$5–$15/month depending on provider and disk.
  – OpenAI API: pay‑as‑you‑go (only if enabled).

• Miscellaneous: domain name (~$10–$15/year) if needed.

## Chapter 5: References

- Lewis, P. et al. “Retrieval-Augmented Generation for Knowledge-Intensive NLP.”
- Reimers, N., Gurevych, I. “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.”
- Johnson, J., Douze, M., Jégou, H. “Billion-scale similarity search with GPUs.” (FAISS)
- FastAPI Documentation: https://fastapi.tiangolo.com/
- Sentence-Transformers: https://www.sbert.net/
- FAISS: https://github.com/facebookresearch/faiss
- PyMuPDF (fitz): https://pymupdf.readthedocs.io/
- Vite: https://vitejs.dev/
- React: https://react.dev/
- OpenAI API (if used): https://platform.openai.com/

