# Intelligent Loan Advisor & Policy Assistant

**Domain:** Banking & Financial Services

An intelligent AI assistant that helps relationship managers and operations teams answer loan eligibility, required document, product policy, repayment and collection guideline questions from approved policy documents. Built with GenAI and RAG (Retrieval-Augmented Generation) technology for accurate, policy-compliant responses with full citation tracking.

## Business Scenario

Banks need AI assistants to:
- Answer loan eligibility questions from relationship managers
- Provide document requirements guidance
- Explain product policies accurately
- Guide repayment and collection procedures
- Source answers from approved policy documents with citations

## Core Technologies

- **GenAI & LLMs** - Language model-based reasoning and response generation
- **RAG (Retrieval-Augmented Generation)** - Document retrieval with semantic search
- **Policy Retrieval** - Vector-based search over policy documents
- **Eligibility Tools** - Structured tools for checking loan requirements
- **FastAPI** - High-performance REST API backend
- **Streamlit** - Interactive web UI for end-user demo
- **Docker** - Container-based deployment

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure (optional)
cp .env.example .env
# Edit .env and add OPENAI_API_KEY if using OpenAI

# 3. Test the RAG pipeline
cd backend
python main.py

# 4. Start the FastAPI server
python agent.py

# 5. Launch the Streamlit UI (in another terminal)
cd frontend
streamlit run app.py
```

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 3 steps
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design and data flow
- **[backend/README.md](backend/README.md)** - Backend API and modules

## 🏗️ Project Structure

```
intelligent-loan-advisor/
│
├── data/
│   └── pdfs/              # 9 loan policy documents
│       ├── 01_Loan_Product_Catalog.pdf
│       ├── 02_Loan_Policy_Reference.pdf
│       ├── 03_Loan_FAQ_Knowledge_Base.pdf
│       ├── 04_Interest_Rates_and_Fees.pdf
│       ├── 05_Eligibility_Criteria.pdf
│       ├── 06_Documentation_and_KYC_Checklist.pdf
│       ├── 07_EMI_Repayment_and_Foreclosure_Guide.pdf
│       ├── 08_Credit_Risk_and_Approval_Rules.pdf
│       └── 09_Loan_Application_Process_and_Status.pdf
│
├── vectorstore/           # Chroma vector database
│   ├── loan_policies/     # Indexed embeddings
│   └── .chroma/          # Database files
│
├── backend/              # RAG Backend
│   ├── config.py         # Configuration management
│   ├── ingest.py         # PDF ingestion pipeline
│   ├── retriever.py      # Document retrieval with citations
│   ├── tools.py          # Structured tools for agent
│   ├── agent.py          # LLM agent + FastAPI server
│   ├── main.py           # Testing and initialization
│   ├── __init__.py       # Package initialization
│   └── README.md         # Backend documentation
│
├── frontend/             # User Interface
│   └── app.py           # Streamlit UI (coming next)
│
├── requirements.txt      # Python dependencies
├── .env.example         # Configuration template
├── QUICKSTART.md        # Quick start guide
├── ARCHITECTURE.md      # System architecture
└── README.md           # This file
```

## 🎯 Core Features

### RAG (Retrieval-Augmented Generation)
- **Semantic Search**: Find relevant policies using embeddings
- **Citation Tracking**: Every response includes source documents and page numbers
- **Confidence Scoring**: Know how confident the system is in each response

### Intelligent Tools
- **Policy Lookup**: Search loan policies
- **Eligibility Checking**: Verify loan eligibility criteria
- **Document Requirements**: Get list of required documents
- **Interest Rates & Fees**: Check pricing information
- **Repayment Guidelines**: Understand EMI and tenure options

### Responsible AI
- **Always Cite Sources**: Transparency and compliance
- **Confidence Thresholds**: Automatic escalation for uncertain answers
- **Human Review Flag**: High-risk queries flagged for manual review
- **Access Control**: Role-based logging and tracking
- **Audit Trail**: Full query and response logging

### Multiple LLM Support
- **OpenAI**: GPT-4, GPT-3.5-turbo
- **AWS Bedrock**: Claude, Llama models
- **Google Vertex AI**: Gemini and other models

## 🔧 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Vector DB** | Chroma | Semantic search and document storage |
| **Embeddings** | Sentence-Transformers | Convert text to vectors |
| **LLM** | OpenAI/Bedrock/Vertex | Answer generation and reasoning |
| **Backend Framework** | FastAPI | High-performance API |
| **Frontend** | Streamlit | User-friendly interface |
| **Document Processing** | LangChain | PDF loading and chunking |
| **Monitoring** | Prometheus | Metrics and performance tracking |

## 📡 API Endpoints

Once the FastAPI server is running on `http://localhost:8000`:

```bash
# Query the loan advisor
POST /query
{
  "query": "What are the eligibility criteria for a personal loan?",
  "user_role": "relationship_manager",
  "loan_type": "personal"
}

# Get available products
GET /products

# Get system statistics
GET /stats

# Health check
GET /health

# API documentation (interactive)
GET /docs
```

## 📊 System Statistics

After running `python main.py`:

- **~500+ document chunks** indexed
- **384-dimensional embeddings** for semantic search
- **9 source PDFs** covering all loan products
- **Multiple loan types** supported:
  - Personal Loans
  - Home Loans
  - Business Loans
  - Auto Loans
  - Education Loans

## ✨ Key Highlights

✅ **Production-Ready** - Error handling, logging, monitoring  
✅ **Modular Design** - Easy to extend and maintain  
✅ **Transparent** - Full citation tracking and confidence scores  
✅ **Scalable** - Can handle high query volume  
✅ **Compliant** - Policy-based responses with audit trails  
✅ **Multi-LLM** - Works with multiple AI providers  

## 🚀 Next Steps

Phase 2 components (coming soon):
- **Frontend UI** - Streamlit web interface
- **Monitoring Dashboard** - Query analytics and metrics
- **Evaluation Framework** - RAG quality assessment
- **Fine-tuning** - Optimize prompts and parameters
- **Docker Deployment** - Container-ready setup
- **Cloud Integration** - AWS/Azure/GCP deployment guides

## 📚 Dependencies

See `requirements.txt`. Key packages:
- `langchain` - RAG framework
- `chromadb` - Vector database
- `sentence-transformers` - Embeddings
- `fastapi` - Web API
- `streamlit` - Frontend UI
- `openai` - LLM provider
- `boto3` - AWS integration

## 🆘 Troubleshooting

### Common Issues

**Import errors**: `pip install -r requirements.txt`

**No documents retrieved**: Verify PDFs in `data/pdfs/`, run `python main.py`

**API key error**: Set `OPENAI_API_KEY` in `.env`

**Slow queries**: Reduce `CHUNK_SIZE` or `RETRIEVAL_TOP_K` in config

For more help, see [backend/README.md](backend/README.md#troubleshooting)

## 📞 Support & Documentation

- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Backend Docs**: [backend/README.md](backend/README.md)
- **API Reference**: Run `python agent.py` then visit `http://localhost:8000/docs`

## 👥 Team

| Member | Email |
| :--- | :--- |
| Member 1 | akashkumarmuratlal.yadav@wipro.com |
| Member 2 | akshay.singh1@wipro.com |
| Member 3 | mohammad.arshad2@wipro.com |
| Member 4 | suyogvijayyadav.yadav@wipro.com |
| Member 5 | babuprasanth.s@wipro.com |
| Member 6 | manisankar.k1@wipro.com |
