# RAG Backend - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd intelligent-loan-advisor
pip install -r requirements.txt
```

### Step 2: Configure (Optional)
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY (if using OpenAI)
```

### Step 3: Test the Pipeline
```bash
cd backend
python main.py
```

## 📊 What's Included

### Backend Components

| Module | Purpose | Key Functions |
|--------|---------|---|
| **config.py** | Settings management | Environment variables, defaults |
| **ingest.py** | Document processing | Load PDFs, chunk, embed, store |
| **retriever.py** | Search & retrieval | Find docs, format citations, score confidence |
| **tools.py** | Agent tools | Eligibility, docs, rates, repayment checks |
| **agent.py** | LLM orchestration | Query processing, FastAPI server |

### Vector Store
- **Type:** Chroma (embedded vector DB)
- **Location:** `../vectorstore/`
- **Embeddings:** HuggingFace all-MiniLM-L6-v2
- **Collection:** loan_policies

### Data
- **9 PDF documents** in `../data/pdfs/`
- Automatically loaded and indexed
- Chunked with overlap for context
- Full citation tracking

## 🔍 Key Features

✅ **Semantic Search** - Find relevant policies by meaning, not keywords  
✅ **Citations** - Every response cites source documents and pages  
✅ **Confidence Scores** - Know how confident the system is in each response  
✅ **Structured Tools** - Specialized tools for eligibility, documents, rates  
✅ **Automatic Escalation** - Flag uncertain queries for human review  
✅ **Multiple LLM Options** - OpenAI, AWS Bedrock, Google Vertex AI  

## 📡 API Endpoints

Once you run `python agent.py`, access:

```
POST /query
├─ Input: { "query": "...", "user_role": "...", "loan_type": "..." }
└─ Output: { "response": "...", "citations": [...], "confidence": 0.92 }

GET /products
└─ Returns: Available loan products list

GET /stats
└─ Returns: Vector store statistics

GET /health
└─ Returns: System health status

GET /docs
└─ Swagger UI for API documentation
```

## 💡 Example Queries

Try these to test the system:

1. **"What are the eligibility criteria for a personal loan?"**
   - Tests: Policy lookup, eligibility tool
   - Expected: Clear eligibility criteria with sources

2. **"What documents do I need for a home loan?"**
   - Tests: Required documents tool
   - Expected: Complete document checklist with citations

3. **"What's the interest rate for a business loan?"**
   - Tests: Interest rates tool
   - Expected: Rate ranges and fee structure

4. **"How does EMI repayment work?"**
   - Tests: Repayment guidelines
   - Expected: Tenure, EMI calculation, prepayment info

## 🔧 Configuration

Edit `.env` to customize:

```env
# LLM Choice
LLM_PROVIDER=openai              # Options: openai, bedrock, vertex
OPENAI_MODEL=gpt-4-turbo-preview

# Retrieval
RETRIEVAL_TOP_K=5                # Documents to retrieve
SIMILARITY_THRESHOLD=0.5         # Minimum relevance score

# Responsible AI
MIN_CONFIDENCE_SCORE=0.6         # Escalate if below this
REQUIRE_CITATIONS=true           # Always include sources
ENABLE_HUMAN_REVIEW=true         # Flag risky queries

# Performance
CHUNK_SIZE=1000                  # Document chunk size
CHUNK_OVERLAP=100                # Context overlap between chunks
```

## 📈 Performance Metrics

After running `main.py`, you'll see:

```
Vector Store Statistics:
  • collection_name: loan_policies
  • total_documents: ~500+ chunks
  • embedding_dimension: 384
  • vectorstore_location: /path/to/vectorstore
```

Each query logs:
- Query time (ms)
- Confidence score (0-1)
- Number of sources
- Citations provided

## ✅ Quality Checks

The system ensures:

1. **Accuracy** - Responses backed by actual policy documents
2. **Transparency** - Citations show exactly where answer comes from
3. **Confidence** - Each answer has a confidence score
4. **Safety** - Uncertain answers escalated to humans
5. **Compliance** - Only stated facts from policies

## 🔗 Next Steps

After testing the RAG backend:

1. **Frontend UI** - Streamlit app for users
2. **Monitoring** - Track queries, performance, costs
3. **Evaluation** - Create test sets, measure quality
4. **Optimization** - Fine-tune prompts and retrieval
5. **Deployment** - Docker, cloud setup

## 📚 Full Documentation

See `backend/README.md` for:
- Complete architecture
- Module reference
- API documentation
- Troubleshooting
- Production deployment

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| No documents retrieved | Check PDFs in `data/pdfs/`, run `python main.py` |
| API key error | Set `OPENAI_API_KEY` in `.env` |
| Slow queries | Reduce `CHUNK_SIZE` or `RETRIEVAL_TOP_K` |
| Import errors | Ensure all requirements installed: `pip install -r requirements.txt` |

## 📞 Support

For issues:
1. Check `backend/README.md` troubleshooting section
2. Review logs with `LOG_LEVEL=DEBUG`
3. Test individual modules: `python ingest.py`, `python retriever.py`, etc.
