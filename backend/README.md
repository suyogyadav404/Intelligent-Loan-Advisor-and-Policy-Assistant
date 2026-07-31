# Intelligent Loan Advisor - RAG Backend

## Overview

The RAG (Retrieval-Augmented Generation) backend provides the core intelligence for the Loan Advisor system. It combines:

- **Document Ingestion**: Loads and indexes loan policy PDFs
- **Vector Storage**: Uses Chroma for semantic search
- **Retrieval**: Finds relevant policy documents based on queries
- **Citation Tracking**: Maintains source attribution for all responses
- **Structured Tools**: Provides specialized tools for eligibility, documents, rates, etc.
- **LLM Agent**: Uses OpenAI/Bedrock/Vertex AI for reasoning and response generation

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                 Loan Advisor Backend                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   ingest.py  │  │ retriever.py │  │   tools.py   │    │
│  │              │  │              │  │              │    │
│  │ • Load PDFs  │  │ • Search Vec │  │ • Eligibility│    │
│  │ • Chunk      │  │   Store      │  │ • Documents  │    │
│  │ • Embed      │  │ • Citations  │  │ • Rates      │    │
│  │ • Store      │  │ • Scores     │  │ • Repayment  │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
│         │                 │                 │             │
│         └─────────────────┼─────────────────┘             │
│                           │                              │
│                    ┌──────▼────────┐                     │
│                    │   agent.py    │                     │
│                    │               │                     │
│                    │ • LLM Agent   │                     │
│                    │ • Tool Chain  │                     │
│                    │ • FastAPI     │                     │
│                    └──────┬────────┘                     │
│                           │                              │
│                  ┌────────▼─────────┐                   │
│                  │   Vector Store   │                   │
│                  │  (Chroma/Pinecone)                   │
│                  │  loan_policies   │                   │
│                  └──────────────────┘                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r ../requirements.txt
```

### 2. Configure Environment

```bash
cp ../.env.example ../.env
```

Edit `.env` with your settings:
- Set `OPENAI_API_KEY` for OpenAI, or configure Bedrock/Vertex AI
- Configure `VECTORSTORE_LOCATION`
- Adjust `CHUNK_SIZE`, `RETRIEVAL_TOP_K`, etc.

### 3. Prepare PDF Documents

Place loan policy PDFs in `data/pdfs/`:
- 01_Loan_Product_Catalog.pdf
- 02_Loan_Policy_Reference.pdf
- 03_Loan_FAQ_Knowledge_Base.pdf
- 04_Interest_Rates_and_Fees.pdf
- 05_Eligibility_Criteria.pdf
- 06_Documentation_and_KYC_Checklist.pdf
- 07_EMI_Repayment_and_Foreclosure_Guide.pdf
- 08_Credit_Risk_and_Approval_Rules.pdf
- 09_Loan_Application_Process_and_Status.pdf

## Usage

### Run Backend Tests

Test the complete RAG pipeline:

```bash
python main.py
```

This runs:
1. **Document Ingestion** - Loads and chunks PDF documents
2. **Vector Store Creation** - Creates embeddings and stores in Chroma
3. **Retrieval Tests** - Tests various query types
4. **Tool Tests** - Tests eligibility, documents, rates, etc.

### Start FastAPI Server

```bash
python agent.py
```

Server runs on `http://localhost:8000`

API endpoints:
- `POST /query` - Query the loan advisor
- `GET /products` - Get available loan products
- `GET /stats` - Get system statistics
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation (Swagger UI)

### Example API Usage

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the eligibility criteria for a personal loan?",
    "user_role": "relationship_manager",
    "loan_type": "personal"
  }'
```

Response:
```json
{
  "query": "What are the eligibility criteria for a personal loan?",
  "response": "...",
  "citations": [
    {
      "citation_id": "...",
      "source_file": "05_Eligibility_Criteria.pdf",
      "page_number": "1",
      "excerpt": "..."
    }
  ],
  "confidence": 0.92,
  "sources": ["05_Eligibility_Criteria.pdf"],
  "requires_escalation": false,
  "processing_time_ms": 234.5
}
```

## Module Reference

### config.py
Configuration management with environment variable support.

**Key Settings:**
- `LLM_PROVIDER`: "openai", "bedrock", or "vertex"
- `EMBEDDING_MODEL`: HuggingFace model for embeddings
- `RETRIEVAL_TOP_K`: Number of documents to retrieve
- `SIMILARITY_THRESHOLD`: Minimum similarity score
- `REQUIRE_CITATIONS`: Always include citations
- `MIN_CONFIDENCE_SCORE`: Minimum confidence for direct response

### ingest.py
Document ingestion pipeline.

**Key Methods:**
- `load_pdfs()` - Load all PDFs from directory
- `chunk_documents()` - Split into overlapping chunks
- `add_chunk_metadata()` - Add tracking metadata
- `ingest_documents()` - Main pipeline
- `get_collection_stats()` - Vector store statistics

### retriever.py
Document retrieval with citation tracking.

**Key Methods:**
- `retrieve_documents()` - Retrieve relevant docs
- `retrieve_with_scores()` - Get similarity scores
- `format_citations()` - Format citations
- `calculate_confidence_score()` - Confidence metric
- `search()` - Comprehensive search

### tools.py
Structured tools for the LLM agent.

**Tools:**
- `policy_lookup()` - General policy queries
- `check_eligibility()` - Eligibility assessment
- `get_required_documents()` - Document requirements
- `get_interest_rates_and_fees()` - Rate information
- `get_repayment_guidelines()` - Repayment terms
- `get_loan_products()` - Available products
- `escalate_for_human_review()` - Escalation

### agent.py
LLM agent orchestration and FastAPI server.

**Key Methods:**
- `process_query()` - Process user query with context
- `answer_with_citations()` - Return formatted answer
- `get_answer_json()` - Return API response

**API Endpoints:**
- `POST /query` - Main query endpoint
- `GET /products` - List products
- `GET /stats` - System stats
- `GET /health` - Health check

## Monitoring & Logging

### Enabled Features

1. **Query Logging** - Every query logged with timestamp and confidence
2. **Performance Metrics** - Processing time tracked
3. **Error Tracking** - All errors logged with context
4. **Citation Audit Trail** - Source attribution tracked

### Log Levels

Set `LOG_LEVEL` in `.env`:
- `INFO` - Normal operation logs
- `DEBUG` - Detailed debugging information
- `WARNING` - Warning messages only
- `ERROR` - Error messages only

### Metrics to Track

- **Query Count** - Total queries processed
- **Confidence Scores** - Distribution of response confidence
- **Retrieval Performance** - Documents retrieved per query
- **Processing Time** - Query processing latency
- **Escalation Rate** - Queries requiring human review
- **Error Rate** - Failed queries percentage

## Responsible AI Features

### Citations
Every response includes source citations:
- Source file name
- Page number
- Excerpt of relevant content

### Confidence Scoring
Responses include confidence scores based on:
- Similarity of retrieved documents
- Number of relevant sources
- Consistency across sources

### Answer-Not-Found Handling
- Graceful handling when policy not found
- Clear communication to user
- Escalation to human review

### Human Review
Automatic escalation for:
- Low confidence queries (< 0.6)
- No relevant documents found
- High-risk eligibility questions

### Access Control
- User role tracking (manager, operations, etc.)
- Loan type context preserved
- Audit trail maintained

## Troubleshooting

### No Documents Retrieved
- Check PDFs are in `data/pdfs/` directory
- Run `main.py` to re-ingest documents
- Check `LOG_LEVEL=DEBUG` for ingestion logs

### Low Confidence Scores
- Review `SIMILARITY_THRESHOLD` setting
- Check PDF quality and content
- Verify embedding model is loaded

### API Connection Issues
- Ensure `OPENAI_API_KEY` is set
- Check network connectivity
- Review agent initialization logs

### Slow Queries
- Check vector store size
- Optimize `CHUNK_SIZE`
- Consider indexing strategy

## Next Steps

1. **Frontend UI** - Streamlit app for user interface
2. **Monitoring Dashboard** - Track metrics and logs
3. **Evaluation Framework** - Test RAG quality
4. **Fine-tuning** - Optimize prompts and parameters
5. **Production Deployment** - Docker and cloud setup
