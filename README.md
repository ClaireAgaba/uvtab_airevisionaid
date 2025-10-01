# UVTAB AI Revision Assistant (Electronics)

MVP for a RAG-based web app to help candidates revise UVTAB Electronics exams (Year 1 Sem 1 and Year 2 Sem 1).

## Quick start

1. Create a `.env` by copying `.env.example` and adjust paths if needed.
2. Ensure your PDFs are in `papers/`.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the API:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
5. Index papers (first run or when papers change):
   ```bash
   curl -X POST http://localhost:8000/api/reindex
   ```
6. Ask a question:
   ```bash
   curl -X POST http://localhost:8000/api/ask -H 'Content-Type: application/json' \
     -d '{"question": "Explain the function of a Zener diode in voltage regulation.", "mode": "answer"}'
   ```

## Endpoints
- `GET /api/health`: Service status.
- `POST /api/reindex`: Parse PDFs in `PAPERS_DIR`, build embeddings, save FAISS index in `INDEX_DIR`.
- `POST /api/ask`: Retrieve top-k relevant chunks and return synthesized placeholder answer with citations.

## Notes
- OCR: This MVP extracts text from PDFs. If a PDF is a scanned image, text may be empty; OCR will be added later.
- Vector store: FAISS is persisted to disk. Metadata is stored in `meta.jsonl` alongside the index.
- Embeddings: Uses `sentence-transformers/all-MiniLM-L6-v2` by default. Configure via `EMBEDDING_MODEL`.

## Project structure
```
app/
  main.py
  config.py
  ingest.py
  embeddings.py
  vectorstore.py
  retriever.py
papers/
requirements.txt
.env.example
```
