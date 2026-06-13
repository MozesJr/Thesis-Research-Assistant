# Thesis Research Assistant

An AI-powered research assistant for managing, summarizing, and querying academic
papers — built as both a practical research tool and a dogfooding showcase for
**Adaptive Multimodal RAG (AM-RAG)** research conducted as part of an S2 (Master's)
thesis in Computer Science at Universitas Gadjah Mada (UGM).

The tool ingests PDF papers (focused on AM-RAG, RAG, and Outlier Detection
literature), extracts structured metadata, builds a multimodal vector index
(text + figures/diagrams), and provides:

- A searchable **paper library** with auto-generated summaries
- **Cross-paper Q&A** with page-level citations
- An **AI-generated literature review draft** generator with academic citations

---

## 1. Project Goals

As an S2 student working with dozens of PDF papers on AM-RAG, RAG, and Outlier
Detection, this tool helps to:

1. Upload papers and automatically extract title, authors, year, abstract,
   methods, dataset, and key findings.
2. Get a one-paragraph summary + key points per paper.
3. Ask questions across the entire paper collection (e.g. _"Which papers use
   dataset X?"_, _"Compare outlier detection methods in paper A and B"_) and
   get answers with `[paper, page]` citations.
4. Select a subset of papers and generate a structured literature review draft
   (Introduction → Thematic Review → Research Gaps → Conclusion) with
   `[Author, Year]` citations.
5. Extract and browse figures/diagrams from papers — directly relevant to the
   AM-RAG multimodal indexing approach being researched.

---

## 2. Tech Stack

| Layer       | Technology                                                   |
| ----------- | ------------------------------------------------------------ |
| Backend     | Python + FastAPI                                             |
| PDF Parsing | PyMuPDF (`fitz`) — text per page + embedded images           |
| Chunking    | LangChain `RecursiveCharacterTextSplitter`                   |
| Vector DB   | ChromaDB (local, persistent, embedded)                       |
| Embeddings  | sentence-transformers (local, default) — pluggable to OpenAI |
| LLM         | Pluggable: Ollama (local) / OpenAI / Anthropic               |
| Multimodal  | CLIP (`open-clip-torch`) for image embeddings/captioning     |
| Database    | SQLite (paper metadata, image records)                       |
| Frontend    | Vue 3 (Composition API) + Quasar                             |
| Infra       | Docker + Docker Compose                                      |

---

## 3. Architecture

### 3.1 High-Level Flow

┌─────────────┐ ┌──────────────────┐ ┌─────────────────┐

│ Vue/Quasar │────▶│ FastAPI Backend │────▶│ SQLite (meta) │

│ Dashboard │◀────│ │◀────│ ChromaDB (vecs) │

└─────────────┘ └──────────────────┘ └─────────────────┘

### 3.2 Ingestion Pipeline (RAG + Multimodal)

PDF Upload

│

▼

PyMuPDF extraction

├──▶ Text per page ──▶ Section-aware chunking ──▶ Embedding ──▶ ChromaDB

│ (paper_id, page, section)

│

└──▶ Images/diagrams (size-filtered) ──▶ saved to /storage/images/{paper_id}/

└──▶ (optional) CLIP / vision LLM

captioning for multimodal index

│

▼

LLM metadata extraction (first pages)

└──▶ title, authors, year, abstract, methods, dataset, key_findings, summary

│

▼

SQLite: Paper record (status: uploaded → processing → indexed → metadata_extracted)

**Multimodal note:** Figures/diagrams extracted via PyMuPDF are stored per paper
and surfaced in the Paper Detail page. The pipeline is structured so these
images can be embedded via CLIP and indexed alongside text chunks — the core
mechanism being explored in the AM-RAG research this tool dogfoods.

### 3.3 Query / RAG Flow

User question

│

▼

Embed question ──▶ ChromaDB similarity search (top-k chunks, optionally

scoped to one paper)

│

▼

Build numbered context [1], [2], ... with paper title + page + section

│

▼

LLM generates answer, citing markers inline (e.g. "...uses XGBoost [2]")

│

▼

Response: { answer, citations: [{marker, title, page, section}], has_context }

### 3.4 Literature Review Generation

Select N papers (checkboxes in UI)

│

▼

For each paper: title, authors, year, summary, abstract, methods,

dataset, key_findings + deterministic citation key [Surname et al., Year]

│

▼

LLM generates structured Markdown draft:
Introduction
Thematic Review (grouped by topic/method, ### sub-headings)
Research Gaps
Conclusion
│

▼

Draft returned with used papers + citation keys → copy / export as .md

### 3.5 Directory Structure

thesis-research-assistant/

├── docker-compose.yml

├── .env.example

├── backend/

│ ├── main.py

│ ├── config.py

│ ├── database.py

│ ├── models/ # SQLAlchemy + Pydantic schemas

│ ├── routers/ # papers, chat, literature_review

│ ├── services/ # pdf_extractor, chunking, embedding, vector_store,

│ │ # llm_service, metadata_extractor, rag_service,

│ │ # literature_review_service, ingestion_service

│ └── storage/

│ ├── pdfs/ # uploaded PDFs

│ ├── images/ # extracted figures/diagrams per paper

│ └── chroma_db/ # ChromaDB persistence

└── frontend/

└── src/

├── pages/ # PaperLibrary, PaperDetail, ChatPage, LiteratureReview

├── components/ # UploadDialog, PaperCard, ChatMessage, ImageGallery

└── services/api.js

---

## 4. Getting Started

### 4.1 Prerequisites

- Docker + Docker Compose
- (Optional) [Ollama](https://ollama.com) running locally if using
  `LLM_PROVIDER=ollama` (default) — pull a model first, e.g.:

```bash
  ollama pull llama3.1
```

- (Optional) OpenAI or Anthropic API key if using those providers instead.

### 4.2 Setup

```bash
git clone <your-repo-url>
cd thesis-research-assistant

# Copy and configure environment variables
cp .env.example .env
# Edit .env: set LLM_PROVIDER, embedding provider, API keys, etc.
```

### 4.3 Run

```bash
docker compose up --build
```

- Backend API: **http://localhost:8000** (docs at `/docs`)
- Frontend dashboard: **http://localhost:9000**
- Health check: `GET http://localhost:8000/health`

First startup will download the sentence-transformers and (if enabled) CLIP
models — this may take a few minutes.

### 4.4 Stopping / Resetting

```bash
docker compose down          # stop containers, keep data (named volumes)
docker compose down -v       # stop and wipe all data (SQLite, ChromaDB, files)
```

---

## 5. Daily Usage for AM-RAG Research

A typical research workflow:

1. **Upload papers**: Go to _Paper Library → Upload Paper_, select a PDF.
   The pipeline extracts text/images, chunks + embeds into ChromaDB, and runs
   LLM metadata extraction automatically. Progress is shown (upload % →
   "processing" status).

2. **Browse the library**: Each paper appears as a card with title, authors,
   year, and auto-generated summary. Click _Detail_ to see the full abstract,
   methods, dataset, key findings, and extracted figures/diagrams (useful for
   reviewing AM-RAG-relevant visualizations).

3. **Ask cross-paper questions** (_Chat / QA_ tab):
   - _"Paper mana yang menggunakan dataset KDD Cup 99 untuk outlier detection?"_
   - _"Bandingkan pendekatan multimodal RAG di paper-paper yang sudah diupload."_
   - Optionally scope a question to a single paper using the paper selector.
   - Each answer includes citation badges showing `[n] Paper Title (hal. X)` —
     hover for section info.

4. **Generate a literature review draft** (_Literature Review_ tab):
   - Check the papers relevant to a section of your thesis (e.g. all papers
     on "outlier detection methods").
   - Click _Generate Literature Review_ — the LLM produces a structured draft
     with Introduction, Thematic Review (grouped by method/topic), Research
     Gaps, and Conclusion, citing each paper as `[Author et al., Year]`.
   - Use _Copy_ to paste into your thesis draft, or _Export .md_ to save as a
     Markdown file for further editing.

5. **Iterate**: As new papers are added, re-run Q&A or regenerate literature
   review sections to incorporate the latest sources — the index updates
   incrementally per paper.

---

## 6. Environment Variables

All variables are set in `.env` (copy from `.env.example`).

### App

| Variable   | Default                     | Description           |
| ---------- | --------------------------- | --------------------- |
| `APP_NAME` | `Thesis Research Assistant` | Application name      |
| `APP_ENV`  | `development`               | Environment label     |
| `DEBUG`    | `true`                      | Enables debug logging |

### Database & Storage

| Variable             | Default                   | Description                           |
| -------------------- | ------------------------- | ------------------------------------- |
| `DATABASE_URL`       | `sqlite:///./data/app.db` | SQLite connection string              |
| `PDF_STORAGE_DIR`    | `./storage/pdfs`          | Uploaded PDF storage path             |
| `IMAGE_STORAGE_DIR`  | `./storage/images`        | Extracted figure/diagram storage path |
| `CHROMA_PERSIST_DIR` | `./storage/chroma_db`     | ChromaDB persistence path             |

### Embeddings

| Variable                 | Default                  | Description                                 |
| ------------------------ | ------------------------ | ------------------------------------------- |
| `EMBEDDING_PROVIDER`     | `local`                  | `local` (sentence-transformers) or `openai` |
| `EMBEDDING_MODEL_LOCAL`  | `all-MiniLM-L6-v2`       | Local embedding model                       |
| `EMBEDDING_MODEL_OPENAI` | `text-embedding-3-small` | OpenAI embedding model                      |

### LLM Provider

| Variable            | Default                             | Description                          |
| ------------------- | ----------------------------------- | ------------------------------------ |
| `LLM_PROVIDER`      | `ollama`                            | `ollama`, `openai`, or `anthropic`   |
| `OPENAI_API_KEY`    | _(empty)_                           | Required if `LLM_PROVIDER=openai`    |
| `OPENAI_MODEL`      | `gpt-4o-mini`                       | OpenAI chat model                    |
| `ANTHROPIC_API_KEY` | _(empty)_                           | Required if `LLM_PROVIDER=anthropic` |
| `ANTHROPIC_MODEL`   | `claude-sonnet-4-6`                 | Anthropic chat model                 |
| `OLLAMA_BASE_URL`   | `http://host.docker.internal:11434` | Ollama server URL                    |
| `OLLAMA_MODEL`      | `llama3.1`                          | Ollama model name                    |

### Multimodal

| Variable                   | Default    | Description                                                                            |
| -------------------------- | ---------- | -------------------------------------------------------------------------------------- |
| `ENABLE_MULTIMODAL`        | `true`     | Enables multimodal/image extraction features                                           |
| `CLIP_MODEL_NAME`          | `ViT-B-32` | CLIP model architecture                                                                |
| `CLIP_PRETRAINED`          | `openai`   | CLIP pretrained weights source                                                         |
| `ENABLE_VISION_CAPTIONING` | `false`    | Use a vision-capable LLM for image captions (falls back to CLIP zero-shot if disabled) |

### Chunking

| Variable        | Default | Description                        |
| --------------- | ------- | ---------------------------------- |
| `CHUNK_SIZE`    | `1000`  | Max characters per text chunk      |
| `CHUNK_OVERLAP` | `200`   | Overlap between consecutive chunks |

### CORS

| Variable       | Default                                       | Description                                      |
| -------------- | --------------------------------------------- | ------------------------------------------------ |
| `CORS_ORIGINS` | `http://localhost:9000,http://127.0.0.1:9000` | Comma-separated allowed origins for the frontend |

---

## 7. Known Limitations / Next Steps

- Ingestion runs **synchronously** on upload — large PDFs may take a while.
  Consider moving to background tasks (Celery / FastAPI `BackgroundTasks`) for
  larger collections.
- Image captioning (CLIP / vision LLM) is scaffolded but not yet wired into
  the ingestion pipeline — figures are extracted and stored, but `caption`
  fields remain empty until this is implemented.
- Section detection uses keyword-based heuristics; layout-aware parsing could
  improve chunk-to-section accuracy for multi-column papers.
- `LLM_PROVIDER=ollama` requires Ollama running on the host
  (`host.docker.internal:11434`); ensure the model is pulled before first use.

---

## 8. License

Internal research tool — for personal/academic use as part of an S2 thesis
project at Universitas Gadjah Mada.
