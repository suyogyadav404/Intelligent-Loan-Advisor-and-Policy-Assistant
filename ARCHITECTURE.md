# Intelligent Loan Advisor - Architecture Before Backend Restructuring

## System Architecture Overview

```
┌────────────────────────────────────────────────────────────────────────────┐
│                      Intelligent Loan Advisor System                       │
└────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────┐
│   Streamlit UI       │
│   (frontend/app.py)  │
└──────────┬───────────┘
           │ HTTP
           ▼
┌──────────────────────────────────────────────────────────────┐
│         FastAPI Backend (backend/agent.py)                   │
│                                                              │
│  • FastAPI app instantiation                                │
│  • LoanAdvisorAgent class (business logic)                  │
│  • Global `agent` instance shared across route handlers      │
│  • POST /query   GET /products   GET /stats   GET /health    │
└──────────┬───────────────────────────────────────────────────┘
           │
      ┌────┴──────────────────────────────────┐
      │                                       │
      ▼                                       ▼
┌──────────────────┐              ┌──────────────────────┐
│   LLM Provider   │              │  Policy Retriever    │
│                  │              │  (backend/retriever.py)│
│ • Azure OpenAI   │              │                      │
│ • OpenAI GPT-4   │              │ • Hybrid Search      │
│ • AWS Bedrock    │              │   (Vector + BM25)    │
│ • Vertex AI      │              │ • Citation Tracking  │
└──────────────────┘              │ • Confidence Score   │
                                   └──────────┬───────────┘
                                             │
                                    ┌────────▼──────────┐
                                    │  Vector Database   │
                                    │  (Chroma)          │
                                    │                    │
                                    │ Collection:        │
                                    │ loan_policies      │
                                    │                    │
                                    │ • Chunks           │
                                    │ • Embeddings        │
                                    │ • Metadata          │
                                    └────────┬───────────┘
                                             │
                                    ┌────────▼──────────┐
                                    │  Source Documents  │
                                    │  (data/pdfs/)      │
                                    │                    │
                                    │ • Product Catalog  │
                                    │ • Policies         │
                                    │ • FAQ              │
                                    │ • Rates & Fees     │
                                    │ • Eligibility      │
                                    │ • Documents        │
                                    │ • Repayment        │
                                    │ • Credit Rules     │
                                    │ • Application      │
                                    └────────────────────┘
```

## Data Flow

### Query Processing Flow

Identical logical flow to the current architecture — this part of the system
was never file-path-dependent, it's just that all the code lived in
`backend/agent.py`, `backend/retriever.py`, and `backend/tools.py` directly.

```
User Query
    │
    ▼
┌─────────────────────────┐
│  Query Parser           │
│  • Extract intent       │
│  • Add context          │
│  • Set parameters       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Policy Retriever       │
│  (retriever.py)         │
│  • Search embeddings    │
│  • Filter by threshold  │
│  • Calculate similarity │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Retrieved Documents    │
│  (Top K results)        │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Citation Formatter     │
│  • Extract sources      │
│  • Page numbers         │
│  • Confidence score     │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Confidence Evaluator   │
│  • Score threshold?     │
│  • Require escalation?  │
│  • Safe to respond?     │
└──────────┬──────────────┘
           │
      ┌────┴─────────────────────────────┐
      │                                  │
    YES (Good confidence)          NO (Low confidence)
      │                                  │
      ▼                                  ▼
┌─────────────────┐            ┌──────────────────┐
│ LLM Response    │            │  Escalate        │
│ Generate answer │            │  Flag for review │
│ + Citations     │            │  Return status   │
└────────┬────────┘            └──────────┬───────┘
         │                               │
         └───────────────┬───────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │  Log Query   │
                  │  • Query     │
                  │  • Response  │
                  │  • Time      │
                  │  • Confidence│
                  │  • Sources   │
                  └──────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │  API Response│
                  │  JSON format │
                  └──────────────┘
```

## RAG Pipeline

### Ingestion Pipeline (backend/ingest.py)

```
PDF Files (data/pdfs/)
    │
    ▼
┌──────────────────────────────┐
│ Step 1: Load Documents       │
│ • PyPDFLoader                │
│ • Extract text per page      │
│ • Add source metadata        │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Step 2: Split into Chunks    │
│ • RecursiveCharacterSplitter │
│ • Size: 1000 chars           │
│ • Overlap: 100 chars         │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Step 3: Generate Embeddings  │
│ • Azure OpenAI                │
│   text-embedding-3-large     │
│ • Dimension: 3072            │
│ • Batch processing           │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Step 4: Store in Vector DB   │
│ • Chroma collection          │
│ • Index for search           │
│ • Persist to disk            │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Vector Store Ready           │
│ (Ready for queries)          │
└──────────────────────────────┘
```

## Retrieval & Citation System (backend/retriever.py)

```
Query: "What's the loan eligibility?"
    │
    ▼
┌────────────────────────────────┐
│ Vectorize Query                │
│ Using same embeddings model    │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Hybrid Retrieval               │
│ • Vector: cosine similarity    │
│ • Keyword: BM25 (rank_bm25)    │
│ • Weighted score fusion        │
│ • De-duplicate by content hash │
│ • Top-K (default: 5)           │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Retrieved Chunks               │
│ • Chunk 1 (similarity: 0.95)   │
│ • Chunk 2 (similarity: 0.88)   │
│ • Chunk 3 (similarity: 0.82)   │
│ • Chunk 4 (similarity: 0.75)   │
│ • Chunk 5 (similarity: 0.70)   │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Extract Metadata               │
│ From each chunk:               │
│ • source_file                  │
│ • page_number                  │
│ • chunk_id                     │
│ • content_hash                 │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Format Citations               │
│ {                              │
│   "source_file": "05_*.pdf",   │
│   "page_number": "1",          │
│   "excerpt": "...",            │
│   "full_content": "..."        │
│ }                              │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Calculate Confidence           │
│ • Avg similarity score         │
│ • Number of sources            │
│ • Capped at MAX (0.95)         │
│ Result: 0.87                   │
└────────┬───────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ Final Response Package         │
│ {                              │
│   "query": "...",              │
│   "documents": [...],          │
│   "citations": [...],          │
│   "confidence": 0.87,          │
│   "status": "found"            │
│ }                              │
└────────────────────────────────┘
```

## Tool Architecture (backend/tools.py)

```
┌─────────────────────────────────────────────────────────────┐
│            LoanAdvisorTools (Structured Tools)              │
└─────────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┬──────────────────┐
        │                  │                  │                  │
        ▼                  ▼                  ▼                  ▼
  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
  │get_loan_     │  │check_        │  │get_required_ │  │get_interest_ │
  │products()   │  │eligibility() │  │documents()   │  │rates_and_fees│
  │             │  │             │  │             │  │()            │
  │ Returns:    │  │ Returns:    │  │ Returns:    │  │ Returns:     │
  │ • Products  │  │ • Criteria  │  │ • Doc list  │  │ • Rates      │
  │ • Types     │  │ • Assessment│  │ • Checklist │  │ • Fees       │
  │ • Info      │  │ • Sources   │  │ • Sources   │  │ • Sources    │
  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
        │                  │                  │                  │
        └──────────────────┼──────────────────┴──────────────────┘
                           │
        ┌──────────────────┼──────────────────┬──────────────────┐
        │                  │                  │                  │
        ▼                  ▼                  ▼                  ▼
  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
  │policy_       │  │get_repayment_│  │escalate_for_ │  │(Future Tools)│
  │lookup()      │  │guidelines()  │  │human_review()│  │              │
  │             │  │             │  │             │  │              │
  │ Returns:    │  │ Returns:    │  │ Returns:    │  │ - Eligibility│
  │ • Policy    │  │ • Tenure    │  │ • Reason    │  │   Scoring    │
  │ • Content   │  │ • EMI Info  │  │ • Status    │  │ - Document   │
  │ • Sources   │  │ • Sources   │  │ • Action    │  │   Validation │
  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
        │                  │                  │                  │
        └──────────────────┼──────────────────┴──────────────────┘
                           │
                   ┌───────▼────────┐
                   │  PolicyRetriever│
                   │   (Common core) │
                   └─────────────────┘
```

## Agent + API Layer (backend/agent.py — monolithic)

```
┌─────────────────────────────────────────────────────────────┐
│                    backend/agent.py                          │
├─────────────────────────────────────────────────────────────┤
│  • LoanAdvisorAgent class                                    │
│      - SYSTEM_PROMPT                                         │
│      - __init__ (tools, retriever, LLM setup)                 │
│      - _create_agent_tools()                                  │
│      - process_query() / answer_with_citations()              │
│      - get_answer_json()                                      │
│                                                               │
│  • Pydantic request/response models (QueryRequest,            │
│    QueryResponse) defined inline                              │
│                                                               │
│  • FastAPI app = FastAPI(...)                                 │
│      - global `agent` instance (module-level variable)        │
│      - @app.on_event("startup") -> agent = LoanAdvisorAgent()  │
│      - POST /query, GET /health, GET /products, GET /stats     │
│                                                               │
│  • if __name__ == "__main__": uvicorn.run(...)                │
└─────────────────────────────────────────────────────────────┘
```


## Configuration & Monitoring

### Settings Hierarchy

```
┌──────────────────────────┐
│  System Defaults         │
│  (config.py)             │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│  Environment Variables   │
│  (.env file)             │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│  Runtime Configuration   │
│  (settings object)       │
└──────────────────────────┘
```


