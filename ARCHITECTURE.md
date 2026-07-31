# Intelligent Loan Advisor - Architecture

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
│         FastAPI Backend (backend/agent.py)                  │
│                                                              │
│  POST /query          GET /products       GET /stats        │
│  GET /health          GET /docs                             │
└──────────┬───────────────────────────────────────────────────┘
           │
      ┌────┴──────────────────────────────────┐
      │                                       │
      ▼                                       ▼
┌──────────────────┐              ┌──────────────────────┐
│   LLM Provider   │              │  Policy Retriever    │
│                  │              │                      │
│ • OpenAI GPT-4   │              │ • Semantic Search    │
│ • AWS Bedrock    │              │ • Citation Tracking  │
│ • Vertex AI      │              │ • Confidence Score   │
└──────────────────┘              └──────────┬───────────┘
                                             │
                                    ┌────────▼──────────┐
                                    │  Vector Database   │
                                    │  (Chroma)          │
                                    │                    │
                                    │ Collection:        │
                                    │ loan_policies      │
                                    │                    │
                                    │ • ~500 chunks      │
                                    │ • Embeddings       │
                                    │ • Metadata         │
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

### Ingestion Pipeline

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
│ • ~500 total chunks          │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Step 3: Generate Embeddings  │
│ • HuggingFace model          │
│ • Dimension: 384             │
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

## Retrieval & Citation System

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
│ Semantic Similarity Search     │
│ • Find nearest neighbors       │
│ • Calculate distances          │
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

## Tool Architecture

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

### Monitoring Points

```
Request → Query Logging
    ├─ Query text
    ├─ User context
    ├─ Timestamp
    └─ Request ID
            │
            ▼
        Processing
    ├─ Time taken
    ├─ Documents retrieved
    └─ Confidence score
            │
            ▼
        Response Logging
    ├─ Response text
    ├─ Citations
    ├─ Escalation status
    └─ Performance metrics
```

## Responsible AI Components

```
┌────────────────────────────────────────────────┐
│  Responsible AI Control Layer                  │
└────────────────────────────────────────────────┘
         │          │          │          │
         ▼          ▼          ▼          ▼
    ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
    │Citation│ │Confidence│Access│Human
    │Tracking│ │Scoring  │Control│Review
    │        │ │        │      │
    │Every   │ │0-1 score│Role-based│Auto-
    │response│ │with     │logging   │escalate
    │has     │ │threshold│         │risky
    │sources │ │for      │         │cases
    │+ page  │ │action   │         │
    └────────┘ └────────┘ └────────┘ └────────┘
         │          │          │          │
         └────────────┬────────────────────┘
                      │
              ┌───────▼────────┐
              │  Safe Response │
              │  Trustworthy   │
              │  Auditable     │
              └────────────────┘
```

## Deployment Architecture

### Container Setup

```
┌─────────────────────────────────────────────┐
│            Docker Container                 │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  FastAPI Application (Port 8000)      │ │
│  │                                       │ │
│  │  ├─ Agent                             │ │
│  │  ├─ Tools                             │ │
│  │  ├─ Retriever                         │ │
│  │  └─ Embeddings                        │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  Vector Store (Chroma)                │ │
│  │  /app/vectorstore/                    │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  PDF Documents (Data)                 │ │
│  │  /app/data/pdfs/                      │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  Logs & Metrics                       │ │
│  │  /app/logs/                           │ │
│  └───────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
         │
         ├─ Port 8000: API
         ├─ Volume: /vectorstore
         ├─ Volume: /data
         └─ Volume: /logs
```

### Cloud Deployment Options

```
┌──────────────────────────────────────────────────────────┐
│              Cloud Deployment (Any Platform)             │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────┐ │
│  │  Streamlit UI  │  │  Monitoring    │  │  Logging   │ │
│  │  (Streamlit    │  │  Dashboard     │  │  System    │ │
│  │   Cloud)       │  │  (Prometheus)  │  │  (CloudLog)│ │
│  └────────────────┘  └────────────────┘  └────────────┘ │
│         │                  │                    │        │
│         └──────────────────┼────────────────────┘        │
│                            │                             │
│                   ┌────────▼────────┐                   │
│                   │  Load Balancer  │                   │
│                   │  (Auto-scaling) │                   │
│                   └────────┬────────┘                   │
│                            │                             │
│          ┌─────────────────┼─────────────────┐          │
│          │                 │                 │          │
│    ┌─────▼─────┐    ┌─────▼─────┐    ┌─────▼─────┐   │
│    │  API Pod  │    │  API Pod  │    │  API Pod  │   │
│    │  Instance │    │  Instance │    │  Instance │   │
│    └─────┬─────┘    └─────┬─────┘    └─────┬─────┘   │
│          │                 │                 │         │
│          └─────────────────┼─────────────────┘         │
│                            │                           │
│                   ┌────────▼────────┐                  │
│                   │  Vector Store   │                  │
│                   │  (Managed DB)   │                  │
│                   └────────────────┘                   │
│                                                        │
│    Options:                                           │
│    • AWS: ECS/Fargate + RDS                          │
│    • Google: Cloud Run + Vertex AI                    │
│    • Azure: Container Instances + Cosmos DB           │
│                                                        │
└──────────────────────────────────────────────────────────┘
```

## Key Design Decisions

1. **Modular Architecture**
   - Separation of concerns
   - Easy to test and maintain
   - Independent scaling

2. **RAG over Fine-tuning**
   - Faster updates when policies change
   - Better traceability (citations)
   - No training data collection needed

3. **Chroma Vector DB**
   - Lightweight and embeddable
   - Easy to persist and version
   - Good for development and testing

4. **HuggingFace Embeddings**
   - Free and open source
   - No API costs
   - Fast local inference

5. **FastAPI**
   - High performance
   - Built-in documentation
   - Easy integration

6. **Citation Tracking**
   - Compliance requirement
   - Trust building
   - Audit trail

7. **Confidence Scoring**
   - Transparent to users
   - Risk management
   - Automatic escalation
