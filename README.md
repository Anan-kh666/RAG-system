# Finance RAG — Local, Privacy-First Document Q&A

A Retrieval-Augmented Generation (RAG) system for querying financial documents (earnings reports, 10-K filings, prospectuses) in natural language — running **100% locally**. No cloud APIs, no API keys, no data leaving your machine.

**Stack:** Python · FastAPI · Streamlit · LlamaIndex · ChromaDB · Ollama (local LLM) · HuggingFace embeddings

---

## Why local-first?

Financial documents are often confidential. This system is built so that nothing is sent to external services:

- **LLM inference** runs on-device via [Ollama](https://ollama.com) (Qwen3-Coder)
- **Embeddings** are computed locally with `BAAI/bge-small-en-v1.5` via HuggingFace
- **Vector storage** is a persistent local ChromaDB directory
- Once models are downloaded, the system works fully offline

## Features

- **Chat with your documents** — ask questions in natural language; answers are grounded in retrieved passages
- **Conversational memory** — follow-up questions resolve correctly across turns
- **Semantic chunking** — documents are split by meaning (LlamaIndex `SemanticSplitterNodeParser`), not fixed sizes, improving retrieval precision on dense financial text
- **Runtime PDF ingestion** — upload new documents from the UI; the vector index updates live without restarting the server
- **Persistent index** — ChromaDB stores embeddings on disk, so re-runs skip re-ingestion

## Architecture

```
┌──────────────────┐   HTTP    ┌────────────────────────────┐
│   Streamlit UI   │◄─────────►│      FastAPI backend       │
│  (src/ui.py)     │           │      (src/main.py)         │
│  · chat window   │           │  ┌──────────────────────┐  │
│  · PDF uploader  │           │  │ LlamaIndex pipeline  │  │
└──────────────────┘           │  │ (src/rag_pipeline.py │  │
                               │  │  src/ingestion.py)   │  │
                               │  │ · semantic chunking  │  │
                               │  │ · chat engine + mem  │  │
                               │  └──────────┬───────────┘  │
                               └─────────────┼──────────────┘
                                             │
                          ┌──────────────────▼───────────────┐
                          │  ChromaDB (persistent, ./chroma_db) │
                          └──────────────────┬───────────────┘
                                             │
                          ┌──────────────────▼───────────────┐
                          │  Ollama — Qwen3-Coder (generation)  │
                          │  BGE-small-en (local embeddings)    │
                          └──────────────────────────────────┘
```

**Request lifecycle:** query → embed with BGE → retrieve top-k chunks from ChromaDB → inject conversation history + retrieved context → generate answer with Qwen3-Coder → return to UI.

## Project structure

```
RAG-system/
├── src/
│   ├── main.py           # FastAPI app: /api/chat and /api/upload endpoints
│   ├── ui.py             # Streamlit chat interface with PDF uploader
│   ├── rag_pipeline.py   # Index setup: Ollama LLM, embeddings, ChromaDB persistence
│   └── ingestion.py      # Document loading and semantic chunking
├── data/                 # Put your PDF documents here (gitignored)
├── chroma_db/            # ChromaDB persistent storage (auto-created, gitignored)
├── requirements.txt
└── README.md
```

## Setup

**Prerequisites:** Python 3.10+, [Ollama](https://ollama.com/download), Git

```bash
# 1. Clone
git clone https://github.com/Anan-kh666/RAG-system.git
cd RAG-system

# 2. Virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Pull the local LLM
ollama pull qwen3-coder
ollama list                      # verify

# 5. Add at least one PDF to ./data before first run
mkdir -p data
```

The BGE embedding model downloads automatically on first run.

## Running

Two processes, two terminals — **both from the `src/` directory**:

```bash
# Terminal 1 — backend
cd src
python -m uvicorn main:app --reload --port 8000
# Swagger docs: http://localhost:8000/docs

# Terminal 2 — frontend
cd src
streamlit run ui.py
# Opens at http://localhost:8501
```

## Usage

1. Start both services.
2. Upload a PDF from the sidebar (e.g., an earnings report) — the index updates live.
3. Ask questions in the chat:

```
"What was the revenue growth YoY in Q3?"
"Summarize the key risk factors mentioned in the filing."
"Compare the gross margins from last year to this year."
```

Follow-up questions work — conversational memory keeps context across turns.

## Roadmap

- Docker Compose setup for one-command deployment
- Hybrid search (dense + BM25) for better recall on numerical data
- Table-aware parsing for financial statements (`pdfplumber`)
- RAG evaluation with [Ragas](https://docs.ragas.io) (faithfulness / relevancy scoring)

## License

MIT — see [LICENSE](LICENSE).
