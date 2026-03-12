<div align="center">

# 🏦 Finance RAG Professional

### A fully local, privacy-first Retrieval-Augmented Generation system for financial document analysis

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black?style=for-the-badge)](https://ollama.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

> **100% local. Zero cloud dependencies. Your financial data never leaves your machine.**

![Finance RAG Demo](https://placehold.co/900x420/0f172a/38bdf8?text=Finance+RAG+Professional+—+Demo+Screenshot)

</div>

---

## 📌 Overview

**Finance RAG Professional** is a production-grade, fully offline Retrieval-Augmented Generation (RAG) pipeline purpose-built for financial document analysis. It enables analysts, researchers, and engineers to interrogate earnings reports, 10-K filings, prospectuses, and other financial PDFs through a natural-language chat interface — with zero data exposure to external APIs or cloud services.

The system is architected as a **decoupled backend/frontend** application: a FastAPI service handles all heavy lifting (semantic chunking, vector indexing, conversational memory), while a Streamlit interface provides a polished, ChatGPT-style user experience.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🔒 **100% Local & Private** | All inference runs on-device via Ollama. No API keys. No telemetry. No data egress. |
| 📄 **Dynamic PDF Ingestion** | Upload documents at runtime; ChromaDB is updated on the fly without restarting the server. |
| 🧠 **Conversational Memory** | Maintains multi-turn dialogue context so follow-up questions resolve correctly. |
| 🔍 **Semantic Chunking** | LlamaIndex orchestrates meaning-aware document splitting for higher retrieval precision. |
| 📊 **Financial Domain Focus** | Optimized for dense, structured financial text — tables, footnotes, and numerical data. |
| 🪵 **Professional Logging** | Structured logging and graceful error handling throughout the entire stack. |

---

## 🏗️ Architecture

The system follows a clean, decoupled design. The frontend communicates with the backend exclusively via a REST API, keeping concerns separated and the system horizontally extensible.

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER MACHINE                            │
│                                                                 │
│   ┌──────────────────┐          ┌───────────────────────────┐  │
│   │   Streamlit UI   │  HTTP    │      FastAPI Backend       │  │
│   │  (ui.py :8501)   │◄────────►│     (main.py :8000)       │  │
│   │                  │          │                           │  │
│   │  • Chat window   │          │  ┌─────────────────────┐  │  │
│   │  • PDF uploader  │          │  │   LlamaIndex Core   │  │  │
│   │  • Session state │          │  │  • Semantic chunker │  │  │
│   └──────────────────┘          │  │  • Query engine     │  │  │
│                                 │  │  • Memory buffer    │  │  │
│                                 │  └────────┬────────────┘  │  │
│                                 │           │               │  │
│                                 │  ┌────────▼────────────┐  │  │
│                                 │  │     ChromaDB        │  │  │
│                                 │  │  (Persistent Store) │  │  │
│                                 │  └────────┬────────────┘  │  │
│                                 └───────────┼───────────────┘  │
│                                             │                   │
│                         ┌───────────────────▼─────────────┐    │
│                         │            Ollama               │    │
│                         │   • Qwen3-Coder  (generation)   │    │
│                         │   • BGE-small-en (embeddings)   │    │
│                         └─────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Request Lifecycle

```
User Query
    │
    ▼
[Streamlit] ──POST /chat──► [FastAPI]
                                │
                    ┌───────────▼────────────┐
                    │  Embed query with BGE  │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │  Retrieve top-k chunks │◄── ChromaDB
                    │  via semantic search   │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │  Inject memory context │◄── Conversation Buffer
                    │  + retrieved chunks    │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │  Generate response     │◄── Qwen3-Coder (Ollama)
                    └───────────┬────────────┘
                                │
[Streamlit] ◄────response───── [FastAPI]
```

---

## 🛠️ Technical Stack

| Layer | Technology | Role |
|---|---|---|
| **Backend API** | [FastAPI](https://fastapi.tiangolo.com) | REST endpoints, request validation, async serving |
| **Frontend UI** | [Streamlit](https://streamlit.io) | Chat interface, PDF upload widget, session management |
| **Orchestration** | [LlamaIndex](https://www.llamaindex.ai) | RAG pipeline, semantic chunking, query engine, memory |
| **LLM (Generation)** | [Qwen3-Coder](https://ollama.com/library/qwen2.5-coder) via [Ollama](https://ollama.com) | Local language model for response generation |
| **Embeddings** | [BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) via HuggingFace | Dense vector representations for semantic search |
| **Vector Database** | [ChromaDB](https://www.trychroma.com) | Persistent local vector store for document embeddings |
| **Runtime** | [Ollama](https://ollama.com) | Local LLM server (CPU/GPU inference) |

---

## 🔒 Privacy Guarantee

This system is designed from the ground up with a **local-first, privacy-by-architecture** philosophy:

- ✅ **No OpenAI. No Anthropic. No Cohere.** All inference is handled by Ollama running on your hardware.
- ✅ **No embedding APIs.** The BGE model runs locally via HuggingFace `transformers`.
- ✅ **No cloud vector stores.** ChromaDB persists data to a local directory on disk.
- ✅ **No telemetry or analytics.** What you upload stays on your machine.
- ✅ **Air-gap ready.** Once models are downloaded, the system operates fully offline.

This makes Finance RAG Professional suitable for handling **sensitive financial documents**, internal reports, proprietary research, or any data governed by confidentiality obligations.

---

## 📁 Project Structure

```
finance-rag-professional/
│
├── main.py                  # FastAPI application & API routes
├── ui.py                    # Streamlit frontend
│
├── core/
│   ├── ingestion.py         # PDF loading & semantic chunking pipeline
│   ├── retriever.py         # LlamaIndex query engine configuration
│   ├── memory.py            # Conversational memory buffer
│   └── config.py            # Centralized configuration & constants
│
├── chroma_store/            # ChromaDB persistent storage (auto-created)
│
├── logs/                    # Application logs (auto-created)
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites

Ensure the following are installed on your system:

- **Python 3.10+**
- **[Ollama](https://ollama.com/download)** — for local LLM inference
- **Git**

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/finance-rag-professional.git
cd finance-rag-professional
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Pull the LLM via Ollama

```bash
# Pull the generation model
ollama pull qwen2.5-coder

# Verify Ollama is running
ollama list
```

> The BGE embedding model (`BAAI/bge-small-en-v1.5`) will be downloaded automatically by HuggingFace on first run.

---

## 🚀 Running the Application

The backend and frontend run as **two separate processes**. Open two terminal windows.

### Terminal 1 — Start the FastAPI Backend

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.
Interactive API docs (Swagger UI): `http://localhost:8000/docs`

### Terminal 2 — Start the Streamlit Frontend

```bash
streamlit run ui.py
```

The UI will open automatically in your browser at `http://localhost:8501`.

---

## 📖 Usage

1. **Launch both services** using the commands above.
2. **Upload a PDF** — use the sidebar uploader to ingest a financial document (e.g., an earnings report or 10-K filing). ChromaDB is updated in real time.
3. **Ask questions** — type natural-language queries in the chat input. The system retrieves relevant passages and generates a grounded response.
4. **Follow-up freely** — conversational memory preserves context across turns, enabling multi-step analytical dialogue.

**Example queries:**
```
"What was the revenue growth YoY in Q3?"
"Summarize the key risk factors mentioned in the filing."
"What does management say about their debt obligations?"
"Compare the gross margins from last year to this year."
```

---

## 🗺️ Future Roadmap

| Milestone | Description | Status |
|---|---|---|
| 🐳 **Dockerization** | Package backend + frontend into a `docker-compose` setup for one-command deployment | Planned |
| 📊 **RAG Evaluation (Ragas)** | Integrate [Ragas](https://docs.ragas.io) framework for automated faithfulness, relevancy, and context precision scoring | Planned |
| 🔄 **Multi-document Collections** | Namespace ChromaDB collections per project/client for organized document management | Planned |
| 🔎 **Hybrid Search** | Combine dense vector search with BM25 sparse retrieval for improved recall on numerical data | Planned |
| 🧮 **Table-Aware Parsing** | Add specialized parsing for financial tables using `pdfplumber` or `camelot` | Planned |
| 📈 **Analytics Dashboard** | Query history, retrieval confidence scores, and document coverage visualization | Planned |

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome.

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Built with 🧠 for AI Engineers who value **privacy**, **performance**, and **precision**.

⭐ If this project helped you, consider giving it a star!

</div>
