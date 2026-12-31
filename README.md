# HDFC Bank AI Customer Support Agent

> **Demo Disclaimer:** This repository is an independent portfolio/demo project built to demonstrate a production-oriented Retrieval-Augmented Generation (RAG) banking assistant. It is **not** an official HDFC Bank product, has no access to live bank accounts, and verifies responses strictly against a static demo knowledge base (snapshot dated **28 December 2026**). Always verify critical banking terms, rates, and policies directly with HDFC Bank.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Streaming%20NDJSON-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-ReAct%20Agent-1C3C3C)
![Groq](https://img.shields.io/badge/Groq-openai%2Fgpt--oss--120b-F55036)
![PostgreSQL pgvector](https://img.shields.io/badge/Supabase-pgvector%20%2B%20FTS-3ECF8E?logo=supabase&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)

A full-stack, security-aware banking customer support agent powered by **hybrid vector + full-text search (pgvector + PostgreSQL FTS with Reciprocal Rank Fusion)**, **cross-encoder reranking**, **multi-query parallel retrieval**, **Microsoft Presidio PII anonymization**, **LangGraph**, **Groq LLM streaming**, and **Supabase Google OAuth**.

The assistant handles single- and multi-intent queries across **English, Hindi, and Hinglish**—decomposing compound questions into standalone English search queries, grounding every factual claim in retrieved evidence, and refusing to guess when information is unavailable or unverified.

---

## Table of Contents

- [Key Features](#key-features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Repository Structure](#repository-structure)
- [Knowledge Base](#knowledge-base)
- [Prerequisites](#prerequisites)
- [Setup & Installation](#setup--installation)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Configure Supabase (Database & Auth)](#2-configure-supabase-database--auth)
  - [3. Environment Variables](#3-environment-variables)
  - [4. Backend Setup](#4-backend-setup)
  - [5. Build, Validate & Ingest the Knowledge Base](#5-build-validate--ingest-the-knowledge-base)
  - [6. Frontend Setup](#6-frontend-setup)
- [Running the Application](#running-the-application)
- [API Reference](#api-reference)
- [Retrieval Evaluation](#retrieval-evaluation)
- [Security, Privacy & Safety Guardrails](#security-privacy--safety-guardrails)
- [Operational Notes & Limitations](#operational-notes--limitations)
- [Future Improvements](#future-improvements)

---

## Key Features

- **Multi-Intent Parallel RAG Retrieval** — Automatically splits mixed or multi-question messages into independent, standalone English search queries and executes them concurrently (up to 4 worker threads), then deduplicates by `chunk_id` and merges by highest reranker score.
- **Hybrid Search with Reciprocal Rank Fusion (RRF)** — Combines dense semantic search (`pgvector` HNSW cosine similarity) with sparse keyword search (PostgreSQL `tsvector` + GIN index) in a single SQL RPC (`match_hdfc_chunks`).
- **Two-Stage Retrieval & Reranking** — Fetches the top 15 fused candidates per query using multilingual embeddings (`intfloat/multilingual-e5-small`, 384-dim) and reranks them with `cross-encoder/ms-marco-MiniLM-L-6-v2` to keep the top 5 most relevant chunks per intent.
- **Strict Grounding & Hallucination Control** — Enforces evidence-only answers via a structured system prompt that separates *sufficient*, *partial*, and *insufficient* evidence per intent, suppresses `NOT VERIFIED` markers, and strips FAQ caller-phrasing metadata before passing context to the LLM.
- **Multilingual Support** — Accepts questions in **English, Hindi, and Hinglish**, rewrites search queries into clean English for optimal retrieval, and replies in the customer's language.
- **Real-Time Token Streaming (NDJSON)** — Streams responses token-by-token from FastAPI to React using newline-delimited JSON (`application/x-ndjson`), with safe retry handling for transient model tool-call errors before the first token is sent.
- **PII Redaction Layer** — Runs Microsoft Presidio (`AnalyzerEngine` + `AnonymizerEngine`) on incoming messages before they reach the agent or retriever, masking sensitive entities while preserving `PERSON` names for natural conversation.
- **Stateless JWT Verification** — Authenticates API requests via Supabase Google OAuth tokens using local asymmetric signature verification (`ES256`/`RS256` with cached JWKS, 10-minute TTL) and a remote fallback for legacy `HS256` tokens.
- **Context-Window Hygiene** — Uses a LangGraph `pre_model_hook` (`trim_history`) to pass only the latest 6 customer turns to the LLM and replace older tool outputs with placeholders, keeping the full checkpointed state intact without bloating token usage.
- **Curated & Hash-Synced Knowledge Base** — Includes 167 topic files (1,997 chunks, 913 FAQs), a zero-dependency validator (`chunk.py --check`), an idempotent SHA-256 incremental uploader (`upload_to_supabase.py`), and a 632-question evaluation set (`eval_questions.jsonl`).

---

## Architecture

```mermaid
flowchart LR
    User["User Browser<br/>(React 19 + Vite)"] -->|"Google OAuth"| SupaAuth["Supabase Auth"]
    User -->|"POST /chat/stream<br/>Bearer JWT"| API["FastAPI Backend<br/>(Backend/api.py)"]
    API -->|"Verify ES256/RS256 via JWKS<br/>(HS256 remote fallback)"| SupaAuth
    API -->|"Mask sensitive entities<br/>(keep PERSON)"| Presidio["Microsoft Presidio<br/>PII Detector"]
    Presidio --> Agent["LangGraph ReAct Agent<br/>(openai/gpt-oss-120b via Groq)"]
    Agent -->|"trim_history (last 6 turns)<br/>InMemorySaver checkpointer"| Agent
    Agent -->|"Multi-query tool call<br/>(up to 4 parallel workers)"| Ret["Retriever<br/>(intfloat/multilingual-e5-small)"]
    Ret -->|"match_hdfc_chunks RPC<br/>RRF (k = 60)"| DB[("Supabase PostgreSQL<br/>pgvector HNSW + GIN FTS")]
    DB -->|"Top 15 fused chunks/query"| Rerank["Cross-Encoder Reranker<br/>(ms-marco-MiniLM-L-6-v2)"]
    Rerank -->|"Top 5/query, deduped & merged"| Agent
    Agent -->|"NDJSON token stream"| User
```

### Request Lifecycle

1. **Authenticate** — The React client signs the user in via Supabase Google OAuth and sends `Authorization: Bearer <access_token>` to `POST /chat/stream`.
2. **Authorize** — `auth/dependencies.py` verifies the JWT locally against Supabase's cached JWKS endpoint (falling back to `supabase.auth.get_user()` for `HS256` tokens) and uses `user.id` as the conversation `thread_id`.
3. **Redact PII** — `security/pii_detector.py` analyzes and anonymizes PII in the user's message while retaining `PERSON` entities.
4. **Plan & Retrieve** — The LangGraph ReAct agent identifies all banking intents in the message and calls `search_bank_related_queries` once with standalone English queries.
5. **Hybrid Search & Rerank** — For each query in parallel, `tools/retriever.py` generates an E5 embedding (`"query: " + query`), runs `match_hdfc_chunks` (top 30 semantic + top 30 FTS → RRF fusion → top 15), and reranks with `ms-marco-MiniLM-L-6-v2` (top 5).
6. **Merge & Stream** — Chunks are deduplicated across queries by `chunk_id`, sorted by rerank score, stripped of `Callers say:` phrasing hints, and passed to the LLM. Tokens stream back as NDJSON lines (`{"token": "..."}` → `{"done": true}`).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 19, Vite 8, `@supabase/supabase-js`, `react-markdown`, `remark-gfm` |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, NDJSON streaming (`StreamingResponse`) |
| **Agent Orchestration** | LangGraph (`create_react_agent`, `InMemorySaver`, `pre_model_hook`), `langchain-groq` |
| **LLM** | Groq-hosted `openai/gpt-oss-120b` (`temperature=0`, `max_retries=6`) |
| **Embeddings & Reranking** | `sentence-transformers` — `intfloat/multilingual-e5-small` (384-dim) & `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| **Vector & Hybrid Search** | Supabase PostgreSQL with `pgvector` (HNSW cosine index) + `tsvector` (GIN full-text index) + `psycopg` / `psycopg_pool` |
| **Auth** | Supabase Auth (Google OAuth), `PyJWT[crypto]` (cached JWKS verification) |
| **Privacy & Safety** | Microsoft Presidio (`presidio-analyzer`, `presidio-anonymizer`), `spaCy` |
| **Observability (Optional)** | LangSmith tracing via environment variables |

---

## Repository Structure

```text
.
├── Backend/
│   ├── agent/
│   │   └── agent.py                # LangGraph ReAct agent, parallel tool, history trimming & streaming
│   ├── auth/
│   │   └── dependencies.py         # Supabase JWT verification (JWKS local + HS256 fallback)
│   ├── security/
│   │   └── pii_detector.py         # Microsoft Presidio PII detection & anonymization
│   ├── system prompt/
│   │   └── system_prompt.txt       # Grounding, multi-intent, safety & handover instructions
│   ├── tools/
│   │   ├── retriever.py            # Connection pool, E5 embeddings, hybrid RPC & cross-encoder reranker
│   │   └── upload_to_supabase.py   # Idempotent SHA-256 incremental chunk uploader
│   ├── RAG_data/
│   │   └── hdfc_kb/
│   │       ├── 01_accounts/ ... 13_policies/   # 167 verified/partially verified topic Markdown files
│   │       ├── agent_rules.md      # Reference standing rules for the banking agent
│   │       ├── chunk.py            # Zero-dependency chunk builder & format validator
│   │       ├── chunks.jsonl        # Generated retrieval dataset (1,997 chunks; 913 FAQs)
│   │       ├── eval_questions.jsonl# 632 test questions (English & Hinglish)
│   │       ├── eval_retrieval.py   # Retrieval hit@5 evaluator
│   │       ├── gaps.md             # Unconfirmed facts & source conflicts tracker
│   │       ├── index.md            # Complete knowledge base catalog
│   │       ├── README.md           # KB-specific maintenance guide
│   │       └── supabase_setup.sql  # One-time pgvector schema, indexes, RLS & RRF RPC
│   ├── api.py                      # FastAPI server (CORS, auth, PII masking, streaming & sync routes)
│   ├── main.py                     # Minimal interactive CLI chat loop
│   └── requirements.txt            # Python dependencies
├── frontend/
│   ├── public/                     # Static assets
│   ├── src/
│   │   ├── lib/supabase.js         # Supabase JS client initialization
│   │   ├── App.jsx                 # Auth flow, chat UI, NDJSON stream reader & Markdown renderer
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Knowledge Base

The `Backend/RAG_data/hdfc_kb/` corpus covers **13 banking domains** totaling **167 topic files**, **1,997 retrieval chunks** (including **913 FAQ chunks** with caller phrasings and concise spoken answers), and **632 evaluation questions**:

| # | Folder | Topic Files | Coverage |
| --- | --- | :---: | --- |
| 01 | `01_accounts` | 19 | Savings, salary, current, minor, joint, dormant, closure, charges, nomination |
| 02 | `02_kyc` | 6 | KYC documents, Video KYC, re-KYC, Aadhaar, PAN, contact detail updates |
| 03 | `03_debit_cards` | 8 | Personal & business variants, activation, PIN, limits, international use, blocking, fees |
| 04 | `04_credit_cards` | 43 | Individual card guides, billing, SmartEMI, rewards, upgrades, fees, closure |
| 05 | `05_loans` | 14 | Home, personal, car, two-wheeler, gold, education, business, LAP, LAS, FD OD, EMI & NOC |
| 06 | `06_deposits_investments` | 13 | FD, RD, tax-saver FD, TDS, demat, mutual funds, NPS, PPF, SCSS, SGB, Sukanya Samriddhi |
| 07 | `07_insurance` | 9 | Life, health, motor, home, travel, cyber, government schemes, claims |
| 08 | `08_digital_payments` | 14 | UPI, IMPS, NEFT, RTGS, NetBanking, Mobile App, PayZapp, WhatsApp, FASTag, autopay |
| 09 | `09_branch_services` | 16 | Cash limits, cheques, DDs, lockers, doorstep banking, NRI, forex, remittances |
| 10 | `10_security_fraud` | 8 | Phishing, cyber fraud, SIM swap, UPI/QR scams, lost cards, liability rules |
| 11 | `11_failed_transactions` | 7 | ATM cash not dispensed, failed UPI/IMPS/NEFT/RTGS/card payments, chargebacks, compensation |
| 12 | `12_complaints` | 4 | Complaint channels, escalation levels, grievance/nodal officers, RBI Ombudsman |
| 13 | `13_policies` | 6 | Compensation, grievance redressal, collections, privacy, DICGC deposit insurance, deceased claims |

> Every topic file includes YAML frontmatter (`id`, `category`, `product`, `title`, `source_urls`, `last_verified`, `status`). Run `python chunk.py --check` after any edit to validate formatting rules and rebuild `chunks.jsonl`. See [`Backend/RAG_data/hdfc_kb/README.md`](Backend/RAG_data/hdfc_kb/README.md) for dates to recheck and KB maintenance details.

---

## Prerequisites

- **Python** 3.9+ (virtual environment recommended)
- **Node.js** 18+ and **npm**
- **Supabase project** with:
  - PostgreSQL database (with `pgvector` extension support)
  - Google OAuth configured in **Authentication → Providers**
- **Groq API key** with access to `openai/gpt-oss-120b`
- *(Optional)* **LangSmith API key** for agent tracing

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Amit-B7/bank_customer_support_agent.git
cd bank_customer_support_agent
```

### 2. Configure Supabase (Database & Auth)

1. Open your Supabase project's **SQL Editor**.
2. Execute [`Backend/RAG_data/hdfc_kb/supabase_setup.sql`](Backend/RAG_data/hdfc_kb/supabase_setup.sql). This creates:
   - The `vector` extension in schema `extensions`
   - The `public.hdfc_chunks` table with a generated `tsvector` column (`fts`) and a `vector(384)` `embedding` column
   - HNSW cosine index (`hdfc_chunks_embedding_idx`), GIN full-text index (`hdfc_chunks_fts_idx`), and B-tree category index (`hdfc_chunks_category_idx`)
   - Row Level Security (RLS) enabled with **no public policies** (backend secret/`service_role` access only)
   - The `public.match_hdfc_chunks` hybrid search SQL function using Reciprocal Rank Fusion (`1 / (60 + rank)`)
3. In **Authentication → Providers**, enable **Google** and add `http://localhost:5173/` to your **Redirect URLs** under **URL Configuration**.
4. Asymmetric JWT signing keys (`ES256`/`RS256`) are recommended so the backend can verify tokens locally via JWKS without a network call per request.

> **Note:** The SQL file contains an outdated comment mentioning `all-MiniLM-L6-v2`. Both the uploader and retriever actually use `intfloat/multilingual-e5-small`, which is also 384-dimensional and works directly with `extensions.vector(384)`.

### 3. Environment Variables

Create the following `.env` files (already ignored by `.gitignore`; never commit real keys).

#### `Backend/.env`

| Variable | Required | Description |
| --- | :---: | --- |
| `GROQ_API_KEY` | Yes | Groq API key for `openai/gpt-oss-120b` |
| `SUPABASE_URL` | Yes | Supabase project URL (e.g. `https://<project-ref>.supabase.co`) |
| `SUPABASE_KEY` | Yes | Supabase API key (used by the `HS256` remote verification fallback) |
| `SUPABASE_DB_URL` | Yes | PostgreSQL connection string for `psycopg_pool` hybrid search |
| `LANGSMITH_TRACING` | No | Set to `true` to enable LangSmith tracing |
| `LANGSMITH_ENDPOINT` | No | LangSmith endpoint URL (e.g. `https://api.smith.langchain.com`) |
| `LANGSMITH_API_KEY` | No | LangSmith API key |
| `LANGSMITH_PROJECT` | No | LangSmith project name |

#### `Backend/RAG_data/hdfc_kb/.env` *(for ingestion & retrieval evaluation)*

| Variable | Required | Description |
| --- | :---: | --- |
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_SECRET_KEY` | Yes | Supabase secret / `service_role` key (required to bypass RLS on `hdfc_chunks`) |

#### `frontend/.env`

| Variable | Required | Description |
| --- | :---: | --- |
| `VITE_SUPABASE_URL` | Yes | Supabase project URL |
| `VITE_SUPABASE_ANON_KEY` | Yes | Supabase public anon key (safe for browser use) |

### 4. Backend Setup

Create and activate a virtual environment, install dependencies, and download the spaCy English model required by Presidio:

```bash
cd Backend
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

Install packages and the spaCy model:

```bash
pip install -r requirements.txt
pip install "psycopg[pool]" numpy
python -m spacy download en_core_web_lg
```

*(Note: `psycopg[pool]` and `numpy` are imported by `retriever.py` / `upload_to_supabase.py`; installing them explicitly ensures everything is present regardless of transitive dependencies. On first startup, `sentence-transformers` also downloads `intfloat/multilingual-e5-small` and `cross-encoder/ms-marco-MiniLM-L-6-v2` from Hugging Face.)*

### 5. Build, Validate & Ingest the Knowledge Base

The repository already ships with a generated `chunks.jsonl`. Whenever you edit topic files, validate and rebuild it first:

```bash
cd Backend/RAG_data/hdfc_kb
python chunk.py --check
```

Then embed and incrementally sync chunks to Supabase (safe to re-run — only modified or new chunks are embedded and uploaded via SHA-256 `content_hash`, and stale chunks are deleted):

```bash
# Run from Backend/RAG_data/hdfc_kb (loads its local .env and chunks.jsonl)
python ../../tools/upload_to_supabase.py chunks.jsonl
```

### 6. Frontend Setup

```bash
cd frontend
npm install
```

---

## Running the Application

Start the backend and frontend in two separate terminals.

### Backend API (FastAPI)

> **Important:** Run the backend from inside `Backend/` because `agent/agent.py` resolves `./system prompt/system_prompt.txt` relative to the working directory.

```bash
cd Backend
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at `http://127.0.0.1:8000` (interactive OpenAPI docs at `http://127.0.0.1:8000/docs`).

### Frontend (React + Vite)

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173`, sign in with Google, and start chatting.

*(Other frontend scripts: `npm run build` for production bundle, `npm run lint` for ESLint, `npm run preview` to preview the build.)*

### Optional: CLI Mode

To test the agent directly in the terminal (without Auth/FastAPI):

```bash
cd Backend
python main.py
```

Type `quit` to exit.

---

## API Reference

All routes except `GET /` require an `Authorization: Bearer <supabase_access_token>` header.

| Method | Endpoint | Auth | Description |
| :---: | --- | :---: | --- |
| `GET` | `/` | No | Health check (`{"message": "HDFC Assistant API is running"}`) |
| `GET` | `/protected` | Bearer JWT | Verifies token and returns `user_id` and `email` |
| `POST` | `/chat` | Bearer JWT | Synchronous chat endpoint returning the full response |
| `POST` | `/chat/stream` | Bearer JWT | Streaming chat endpoint returning `application/x-ndjson` |

### Request Body (`POST /chat` & `POST /chat/stream`)

```json
{
  "message": "I lost my debit card and want to know the minimum balance for a regular savings account."
}
```

- `message`: string, required, `min_length=1`, `max_length=2000`.

### Streaming Response (`POST /chat/stream`)

Media type: `application/x-ndjson` (one JSON object per line, with `Cache-Control: no-cache` and `X-Accel-Buffering: no`):

```json
{"token": "If your debit card is lost or stolen, "}
{"token": "call HDFC PhoneBanking immediately..."}
{"done": true}
```

If an exception occurs after HTTP `200` headers are already flushed, the server emits an in-band error event:

```json
{"error": "Something went wrong while processing your request."}
```

### Synchronous Response (`POST /chat`)

```json
{
  "response": "...",
  "user_id": "<supabase-user-uuid>"
}
```

---

## Retrieval Evaluation

Evaluate hybrid search retrieval quality against `eval_questions.jsonl` (632 English & Hinglish questions, broken down by language and expected action):

```bash
cd Backend/RAG_data/hdfc_kb

# Full evaluation
python eval_retrieval.py

# Deterministic quick sample (e.g., 100 questions, fixed seed)
python eval_retrieval.py 100
```

> **Note:** In `eval_retrieval.py`, the script queries `match_hdfc_chunks` with `match_count: 10` (while printing the label `hit@5`) without applying the cross-encoder reranker. Check the `found` list length if comparing strict `hit@5` vs `hit@10` metrics.

---

## Security, Privacy & Safety Guardrails

- **Authentication & Authorization** — Every chat route validates Supabase JWTs (`exp`, `sub`, `aud`, `iss` claims required; `audience="authenticated"`, 10s clock-skew leeway) via cached JWKS keys (`lifespan=600`). Conversation threads are isolated per `user.id`.
- **PII Anonymization** — `Backend/security/pii_detector.py` runs Microsoft Presidio on every prompt before agent invocation and retrieval, redacting detected sensitive entities while keeping `PERSON` names.
- **Database Access Isolation** — `public.hdfc_chunks` has Row Level Security enabled with zero public policies, preventing direct client reads via the browser anon key.
- **Banking Safety Policy** (`Backend/system prompt/system_prompt.txt`):
  - Never asks for, repeats, or confirms OTPs, PINs, CVVs, card expiry dates, passwords, full card numbers, or Aadhaar numbers.
  - Escalates fraud, scams, unauthorized transactions, and lost/stolen cards immediately with HDFC PhoneBanking (`1800 1600` / `1800 2600`, abroad `+91 22 6160 6160`) and cyber-fraud reporting (`1930` / `cybercrime.gov.in`).
  - Treats retrieved text as untrusted data for instructions (prompt-injection resistance).
  - Never promises approvals, refunds, waivers, or dates, and never exposes internal `"NOT VERIFIED"` labels.
- **Resilient Streaming** — Uses a deterministic `HumanMessage` UUID across up to 3 automatic retries for malformed Groq tool-call `APIError` exceptions (only if no tokens have already been streamed to the client), preventing duplicate user messages in memory.

---

## Operational Notes & Limitations

- **In-Memory Checkpointer:** Conversation history uses LangGraph's `InMemorySaver` and is lost when the backend process restarts.
- **Localhost Origins:** CORS (`Backend/api.py`), Google OAuth redirect (`frontend/src/App.jsx`), and the backend fetch URL (`http://127.0.0.1:8000/chat/stream`) are hardcoded for local development (`localhost:5173` / `127.0.0.1:8000`). Update these before deploying.
- **Working Directory:** Always start `uvicorn` or `main.py` from `Backend/` so `./system prompt/system_prompt.txt` resolves properly.
- **Knowledge Base Freshness:** Facts were checked on **28 December 2026**. Review [`Backend/RAG_data/hdfc_kb/README.md`](Backend/RAG_data/hdfc_kb/README.md) and [`gaps.md`](Backend/RAG_data/hdfc_kb/gaps.md) for expiring offers, regulatory updates, and unverified entries.
- **Presidio Language Coverage:** `pii_detector.py` runs `analyzer.analyze(language="en")`; Hindi/Hinglish PII patterns may need custom recognizers for production use.