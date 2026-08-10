# 🤖 NEXUS AI RESEARCH PLATFORM

> **A modular multi-agent research platform built with LangGraph, LangChain, and FastAPI. It combines intelligent intent routing, autonomous planning, 2-stage hybrid retrieval (Web + Local Documents), reflection-based validation, human-in-the-loop plan reviews, and persistent conversational memory.**

[![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Stateful_Workflows-FF6F61?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/langgraph)
[![LangChain](https://img.shields.io/badge/LangChain-RAG_Framework-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![FlashRank](https://img.shields.io/badge/FlashRank-Re--Ranking-FFD700?style=for-the-badge)](https://github.com/PrithivirajDamodaran/FlashRank)
[![LangSmith](https://img.shields.io/badge/LangSmith-Observability-000000?style=for-the-badge&logo=langchain&logoColor=white)](https://smith.langchain.com/)
[![Pytest](https://img.shields.io/badge/Pytest-31_Passed-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)

---

## 🌟 Core Engineering Achievements

### 1. 🔄 Self-Correcting Reflection Audit Loop
Unlike standard linear pipelines, Nexus AI incorporates a closed-loop quality control node (`reflection_node`). It audits retrieved search context for completeness. If key information is missing, it generates targeted supplementary sub-queries and automatically triggers a re-search loop (capped at max 2 iterations).

### 2. 🔀 Smart 4-Way Intent Router
An LLM intent classifier routes incoming prompts to 1 of 4 optimized execution paths (`DIRECT`, `WEB`, `DOC`, `HYBRID`). By bypassing web search for local document or memory queries, it prevents unnecessary API credit consumption and reduces response latency.

### 3. 🎯 2-Stage Hybrid RAG Retrieval (FAISS + FlashRank Re-Ranking)
Combines fast Bi-Encoder similarity retrieval (FAISS) with a local Cross-Encoder ONNX model (`ms-marco-TinyBERT-L-2-v2` via `FlashRank`). FlashRank re-scores candidate chunks in < 15ms, selecting the top 4 most relevant matches before report synthesis.

### 4. 🛑 Human-in-the-Loop Plan Review
Pauses graph execution after the Planner Agent decomposes a research topic into sub-queries. The user can **Approve (`y`)**, **Edit (`e`)**, or **Cancel (`n`)** the plan in terminal before web search credits are spent.

### 5. 💾 Persistent SQLite Memory & Token-Efficient Summarization
Retains stateful conversation memory across terminal restarts using `SqliteSaver` connected to `nexus_memory.db`. Uses a sliding window history + running LLM summaries to keep token consumption low.

### 6. 📊 LangSmith Observability & Telemetry
Full integration with LangSmith. Traces LLM calls, node execution latency, token usage, and graph flow in real time on the LangSmith dashboard.

### 7. 🌐 FastAPI REST API & Interactive Swagger UI
Exposes production REST API endpoints (`/health`, `/api/research`, `/api/upload`) with CORS enabled for seamless integration with future web dashboards (React, Next.js, Streamlit).

### 8. 🔀 Centralized Multi-Provider Model Factory
Allows project-wide model switching (Local Ollama, OpenAI GPT-4o, Anthropic Claude) by modifying settings in `app/config/settings.py`.

---

## 🧠 Master Graph Architecture

```mermaid
graph TD
    START([START]) --> Router{🤔 Smart 4-Way Intent Router}
    
    Router -- "DIRECT (Memory/Chat)" --> DirectResponder[💬 Direct Responder Node]
    Router -- "WEB (Live News)" --> PlannerWeb[🎯 Autonomous Planner Node]
    Router -- "DOC (Local RAG)" --> RAGDoc[📚 2-Stage FlashRank RAG Node]
    Router -- "HYBRID (Web + Docs)" --> PlannerHybrid[🎯 Autonomous Planner Node]
    
    PlannerWeb --> HumanApproval[🛑 Human Plan Approval Node<br/>Approve / Edit / Cancel]
    PlannerHybrid --> HumanApproval
    
    HumanApproval --> RouteApproval{👉 User Choice Edge}
    RouteApproval -- "Approve / Edit [y/e]" --> SearcherWeb[🔍 Parallel Web Searcher Node]
    RouteApproval -- "Cancel [n]" --> Writer[✍️ Writer Node]

    SearcherWeb --> Reflection[🧐 Reflection Audit Node]
    RAGDoc --> Reflection

    Reflection --> RouteReflection{🔄 Re-Search Router Edge}
    RouteReflection -- "INCOMPLETE & loop < 2" --> SearcherWeb
    RouteReflection -- "COMPLETE or max loops" --> Writer

    DirectResponder --> END([END])
    Writer --> END([END])
```

---

## ⚡ 4-Way Intent Router Matrix

| Intent Route | Description | Workflow Path | Tavily Search API Calls | FAISS Vector Store Calls |
|---|---|---|---|---|
| 💡 **`DIRECT`** | Casual greetings, personal memory, coding, math, general knowledge | `direct_responder` $\rightarrow$ `END` | **0** | **0** |
| 🌐 **`WEB`** | Real-time live web news, stock market updates, online research | `planner` $\rightarrow$ `human_review` $\rightarrow$ `searcher` $\rightarrow$ `reflection` $\rightarrow$ `writer` | **Parallel (3)** | **0** |
| 📚 **`DOC`** | Explicit queries regarding local files in `data/` (PDF, CSV, Word, TXT) | `rag_searcher` $\rightarrow$ `reflection` $\rightarrow$ `writer` | **0 (Saved!)** | **Top-4 Re-ranked** |
| 🔀 **`HYBRID`** | Complex queries comparing local document data with live web news | `planner` $\rightarrow$ `human_review` $\rightarrow$ `searcher` $\rightarrow$ `rag_searcher` $\rightarrow$ `reflection` $\rightarrow$ `writer` | **Parallel (3)** | **Top-4 Re-ranked** |

---

## 📁 Domain-Grouped Directory Structure

```text
nexus-ai/
├── app/
│   ├── api/                 # 📁 FastAPI Request Schemas & REST API Routes
│   │   ├── routes.py        # /health, /api/research, /api/upload
│   │   └── schemas.py       # Pydantic API Request/Response models
│   ├── config/              # Centralized environment settings & Model Factory
│   ├── graph/
│   │   ├── state.py         # AgentState TypedDict schema
│   │   └── workflow.py      # Clean LangGraph edge wiring & graph compilation
│   ├── manager/             # ResearchManager streaming execution engine
│   ├── models/              # Pydantic data contracts
│   ├── nodes/               # 📁 Domain-Grouped Workflow Nodes
│   │   ├── direct_nodes.py  # Router & Direct Responder nodes
│   │   ├── web_search_nodes.py # Planner, Searcher, & Reflection nodes
│   │   ├── human_nodes.py   # Human-in-the-Loop plan approval node
│   │   ├── rag_nodes.py     # Local 2-Stage FlashRank RAG searcher node
│   │   └── writer_node.py   # Markdown Report Writer node
│   ├── services/            # FAISS + FlashRank RAG Service & Report Exporter
│   ├── tools/               # Web search tools & custom wrappers
│   └── utils/               # SQLite memory saver & token summarizer helpers
├── data/                    # 📁 Drop your local PDFs, CSVs, Word docs here
├── rag_storage/             # Persistent local FAISS vector database
├── reports/                 # Output generated Markdown research reports
├── tests/                   # 🧪 Comprehensive 31-test Pytest suite
├── .env.example             # Environment configuration template
├── main.py                  # Terminal Interactive CLI entry point
├── server.py                # 🌐 FastAPI REST API Server entry point
└── requirements.txt         # Project dependencies
```

---

## 🚀 Quickstart & Setup Guide

### 1. Environment Setup (`.env`)
Copy `.env.example` to `.env` and fill in your API keys:
```bash
cp .env.example .env
```

```env
# Required for Web Search
TAVILY_API_KEY=tvly-your-actual-api-key-here

# LangSmith Observability & Tracing (Optional)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your_langsmith_api_key_here
LANGCHAIN_PROJECT=nexus-ai

# Local Ollama Server URL
OLLAMA_BASE_URL=http://localhost:11434
```

### 2. Configure Model Selection in `app/config/settings.py`
```python
# Choose provider: "ollama", "openai", or "anthropic"
LLM_PROVIDER = "ollama"
LLM_MODEL_NAME = "qwen3:4b"

# Choose embedding: "huggingface", "ollama", or "openai"
EMBEDDING_PROVIDER = "huggingface"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
```

### 3. Run Interactive Terminal CLI
```bash
python main.py
```

### 4. Launch FastAPI REST API Server
```bash
python server.py
```
- **Swagger Interactive API Docs**: `http://localhost:8000/docs`
- **ReDoc Interactive API Docs**: `http://localhost:8000/redoc`

---

## 🧪 Running Unit Tests

Run the complete 31-test Pytest suite:
```bash
myenv/bin/python -m pytest
```

```text
======================== 31 passed, 3 warnings in 7.68s ========================
```

---

## 📜 License & Acknowledgments

Built with ❤️ by **Arjun Singh Pundir** using [FastAPI](https://fastapi.tiangolo.com/), [LangGraph](https://www.langchain.com/langgraph), [LangSmith](https://smith.langchain.com/), and [Ollama](https://ollama.ai/).