# RAG Backend - Step-by-Step Learning Guide

Complete walkthrough of how the Intelligent Loan Advisor works, from startup to query response.

---

## 🎯 Big Picture First

Think of the system as **a smart librarian who:**
1. Reads all the loan policy books (PDFs)
2. Creates an index so they can find information fast
3. Understands what you're asking (semantic search)
4. Finds the right pages
5. Tells you the answer with citations ("This is on page X of book Y")

---

## 📍 Phase 1: Preparation (One-Time Setup)

### Step 1a: Start Here - `config.py`

**What it does:** Stores all settings in one place.

**Key settings to know:**
```python
# From config.py
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
  └─ This model converts text to numbers (embeddings)
  └─ 384-dimensional vectors

RETRIEVAL_TOP_K = 5
  └─ Retrieve top 5 matching documents

VECTORSTORE_DIR = "vectorstore/"
  └─ Where to store the index
```

**Think of it as:** A configuration file that all other modules read from.

---

### Step 1b: Prepare Data - `ingest.py`

**What it does:** Takes PDF files and creates a searchable database.

**The Pipeline (what you see when running `python main.py`):**

```
STEP 1: Load PDFs
├─ Reads all 9 PDFs from data/pdfs/
├─ Extracts text page by page
└─ Adds metadata: which file, which page

STEP 2: Split into Chunks
├─ Text is too long to process as-is
├─ Splits into 1000-character chunks
├─ Overlaps 100 chars (for context)
└─ Creates ~500 total chunks

STEP 3: Generate Embeddings
├─ For EACH chunk, create 384 numbers
├─ These numbers represent "meaning"
├─ Same topic → similar numbers
└─ Different topic → different numbers

STEP 4: Store in Vector Database
├─ Use Chroma (vector database)
├─ Store: embedding + text + metadata
├─ Create searchable index
└─ Save to disk (vectorstore/)
```

**Code Example - How ingest.py works:**
```python
# Inside ingest.py
class DocumentIngestionPipeline:
    def ingest_documents(self):
        # Step 1: Load
        documents = self.load_pdfs()
        
        # Step 2: Chunk
        chunks = self.chunk_documents(documents)
        
        # Step 3: Embed
        # (embeddings done automatically by Chroma)
        
        # Step 4: Store
        self.vectorstore.add_documents(chunks)
```

**Output when you run this:**
```
✓ Loaded 9 PDF files
✓ Created 500+ chunks
✓ Stored in Chroma vector database
✓ Ready for queries!
```

**Key Insight:** After this, you have a database where you can search by **meaning**, not just keywords!

---

## 🔍 Phase 2: Query Time (When Someone Asks a Question)

### Step 2a: Query Comes In - `agent.py`

**User asks:** "What are the eligibility criteria for a personal loan?"

**What happens in agent.py:**
```python
@app.post("/query")  # API endpoint
async def query_endpoint(request: QueryRequest):
    # 1. Receive question
    query = request.query
    
    # 2. Pass to agent
    result = agent.process_query(query)
    
    # 3. Return answer with citations
    return result
```

**Think of it as:** The "receptionist" receiving your question.

---

### Step 2b: Search for Information - `retriever.py`

**What it does:** Finds the most relevant documents.

**The Process:**

```
USER QUERY: "What are the eligibility criteria for a personal loan?"
    │
    ├─ Step 1: Vectorize the question
    │   └─ Convert to 384 numbers (same as documents)
    │
    ├─ Step 2: Find similar documents
    │   └─ Search vector database
    │   └─ Find 5 closest matches
    │
    ├─ Step 3: Calculate similarity scores
    │   └─ Chunk 1: 0.95 (very similar)
    │   └─ Chunk 2: 0.88 (quite similar)
    │   └─ Chunk 3: 0.82 (somewhat similar)
    │   └─ Chunk 4: 0.75 (less similar)
    │   └─ Chunk 5: 0.70 (borderline)
    │
    └─ Step 4: Extract metadata (citations)
        └─ Source file: "05_Eligibility_Criteria.pdf"
        └─ Page: 1
        └─ Actual text from the document
```

**Code in retriever.py:**
```python
class PolicyRetriever:
    def search(self, query):
        # 1. Vectorize query
        # 2. Search Chroma
        results_with_scores = self.vectorstore.similarity_search_with_score(query)
        
        # 3. Extract documents and scores
        documents = [doc for doc, _ in results_with_scores]
        scores = [score for _, score in results_with_scores]
        
        # 4. Format citations
        citations = self.format_citations(documents)
        
        # 5. Calculate confidence
        confidence = self.calculate_confidence_score(documents, scores)
        
        # 6. Return complete result
        return {
            "documents": documents,
            "citations": citations,
            "confidence": confidence
        }
```

**Output:**
```python
{
    "status": "found",
    "num_results": 5,
    "confidence": 0.87,
    "citations": [
        {
            "source_file": "05_Eligibility_Criteria.pdf",
            "page_number": "1",
            "excerpt": "Age: Between 21-65 years..."
        }
    ]
}
```

**Think of it as:** The "librarian" finding the right books and pages.

---

### Step 2c: Generate Answer - `agent.py` (LLM Part)

**What it does:** Creates a human-friendly answer from the documents.

**Note:** Currently simplified, but here's how it would work with full LLM:

```python
class LoanAdvisorAgent:
    def process_query(self, query):
        # 1. Retrieve documents
        search_result = self.retriever.search(query)
        
        # 2. Check confidence
        if search_result["confidence"] < THRESHOLD:
            # Low confidence → escalate
            response = "I found some info but I'm not sure. Let me escalate this..."
        else:
            # Good confidence → use documents
            response = search_result["documents"][0].page_content
        
        # 3. Add citations
        response += "\n\nSources:\n"
        for citation in search_result["citations"]:
            response += f"• {citation['source_file']} (Page {citation['page_number']})\n"
        
        # 4. Return everything
        return {
            "response": response,
            "citations": search_result["citations"],
            "confidence": search_result["confidence"]
        }
```

**Key points:**
- Response is grounded in actual documents
- Every claim has a source
- Confidence score shows how sure we are
- If uncertain → escalate to human

---

## 🔄 Complete Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                   ONE-TIME SETUP (Phase 1)                  │
└─────────────────────────────────────────────────────────────┘

data/pdfs/ (9 PDF files)
    │
    ▼
┌──────────────────┐
│   ingest.py      │
│                  │
│ 1. Load PDFs     │
│ 2. Chunk text    │
│ 3. Embed chunks  │
│ 4. Store in DB   │
└──────────────────┘
    │
    ▼
vectorstore/ (Chroma Database)
└─ ~500 chunks with embeddings
└─ Searchable by meaning
└─ Metadata: source, page, content


┌─────────────────────────────────────────────────────────────┐
│                   EVERY QUERY (Phase 2)                     │
└─────────────────────────────────────────────────────────────┘

User Question (via Streamlit/API)
    │
    ▼
┌──────────────────┐
│   agent.py       │
│ Receive query    │
└──────────────────┘
    │
    ▼
┌──────────────────┐
│  retriever.py    │
│                  │
│ 1. Vectorize Q   │
│ 2. Search DB     │
│ 3. Get top 5     │
│ 4. Score them    │
│ 5. Extract meta  │
└──────────────────┘
    │
    ▼
┌──────────────────┐
│   agent.py       │
│ Format Answer    │
│ + Citations      │
│ + Confidence     │
└──────────────────┘
    │
    ▼
Response to User
└─ Answer text
└─ Citations (source files, pages)
└─ Confidence score
└─ Processing time
```

---

## 💡 Let Me Show You with a Real Example

### Example Query: "What documents do I need for a home loan?"

**STEP 1: You run the code**
```bash
cd backend
python agent.py
```

**STEP 2: Backend starts up**
```
✓ Loading embeddings model...
✓ Loading vector store from disk...
✓ Agent initialized
✓ FastAPI server running on http://localhost:8000
```

**STEP 3: Someone queries via API/UI**
```json
{
  "query": "What documents do I need for a home loan?"
}
```

**STEP 4: Inside retriever.py - Search Phase**

```python
# The query "What documents do I need for a home loan?" 
# gets converted to: [0.32, 0.15, 0.78, ..., 0.42] (384 numbers)

# Search finds similar documents:
# Chunk from "06_Documentation_and_KYC_Checklist.pdf": 0.93 match
# Chunk from "02_Loan_Policy_Reference.pdf": 0.81 match  
# Chunk from "01_Loan_Product_Catalog.pdf": 0.75 match
```

**STEP 5: Inside agent.py - Response Phase**

```python
response = {
    "query": "What documents do I need for a home loan?",
    "response": "Home Loan Required Documents:\n1. Photo Identity Proof\n2. Address Proof\n3. 2 years ITR...",
    "citations": [
        {
            "source_file": "06_Documentation_and_KYC_Checklist.pdf",
            "page_number": "1",
            "excerpt": "Photo Identity Proof, Address Proof..."
        }
    ],
    "confidence": 0.93,
    "processing_time_ms": 245
}
```

**STEP 6: User receives answer with sources**
```
ANSWER:
Home Loan Required Documents:
1. Photo Identity Proof
2. Address Proof
3. 2 years ITR
...

CONFIDENCE: 93%

SOURCES:
📄 06_Documentation_and_KYC_Checklist.pdf (Page 1)
   Excerpt: Photo Identity Proof, Address Proof...
```

---

## 🏗️ How the Pieces Connect

### Connection Map

```
config.py (Settings)
    │
    ├─→ Used by ingest.py (what to embed, where to store)
    ├─→ Used by retriever.py (how many to retrieve, min score)
    ├─→ Used by agent.py (confidence threshold, citation requirements)
    └─→ Used by tools.py (which retriever instance to use)

ingest.py (Document Processing)
    │
    ├─→ Creates vectorstore/
    ├─→ Calls retriever.py indirectly (via Chroma setup)
    └─→ Data consumed by retriever.py

retriever.py (Search & Citations)
    │
    ├─→ Reads from vectorstore/
    ├─→ Returns formatted results
    ├─→ Called by tools.py for specialized searches
    └─→ Called by agent.py for general searches

tools.py (Specialized Functions)
    │
    ├─→ Uses retriever.py for all searches
    ├─→ Adds business logic on top
    └─→ Returns ToolResult objects

agent.py (Orchestration & API)
    │
    ├─→ Uses retriever.py for simple queries
    ├─→ Uses tools.py for structured queries
    ├─→ Exposes FastAPI endpoints
    └─→ Returns JSON responses
```

---

## 🚀 How to Start - The Real Steps

### Step 1: First Time Only - Build the Vector Store

```bash
cd intelligent-loan-advisor

# Install packages
pip install -r requirements.txt

# Build the index
cd backend
python main.py
```

**What this does:**
- Loads 9 PDFs
- Creates ~500 chunks
- Generates embeddings
- Stores in vectorstore/
- Saves to disk (so you only do this once)

**Output you'll see:**
```
✓ Loaded 9 PDF files
✓ Created 500 chunks
✓ Stored in Chroma vector database
✓ Test queries completed
✓ All systems ready!
```

### Step 2: Every Time - Start the API Server

```bash
cd backend
python agent.py
```

**What this does:**
- Loads existing vector store (no re-indexing)
- Starts FastAPI server
- Waits for queries

**Output you'll see:**
```
✓ Loading embeddings model...
✓ Loaded vector store from vectorstore/
✓ FastAPI server running on http://localhost:8000
✓ Visit http://localhost:8000/docs for API docs
```

### Step 3: Query the System

**Option A: Via API (curl)**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the eligibility criteria for a personal loan?"
  }'
```

**Option B: Via Python**
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"query": "What documents do I need for a home loan?"}
)

print(response.json())
# Output: { "response": "...", "citations": [...], "confidence": 0.92 }
```

**Option C: Via Streamlit UI** (coming in Phase 2)
- Just type your question
- See answer with sources

---

## 📊 File Dependencies

```
config.py
├─ Imported by: ingest.py, retriever.py, agent.py, tools.py
└─ Provides: All settings and configuration

ingest.py
├─ Imports: config.py, HuggingFaceEmbeddings, Chroma, PyPDFLoader
├─ Called by: main.py (one time)
└─ Creates: vectorstore/ directory with embeddings

retriever.py
├─ Imports: config.py, Chroma, HuggingFaceEmbeddings
├─ Called by: agent.py, tools.py (every query)
└─ Provides: search() method that returns documents + citations

tools.py
├─ Imports: retriever.py, config.py
├─ Called by: agent.py (for specific query types)
└─ Provides: Specialized tools (eligibility, documents, rates, etc.)

agent.py
├─ Imports: retriever.py, tools.py, config.py, FastAPI
├─ Calls: retriever.search() for basic queries
├─ Calls: tools.* for specialized queries
└─ Exposes: HTTP endpoints (/query, /products, /stats, /health, /docs)

main.py
├─ Imports: ingest.py, retriever.py, tools.py, agent.py
├─ Runs: Complete pipeline test
└─ For: Verification and debugging
```

---

## 🎓 Understanding Key Concepts

### What is an Embedding?
```
Text: "What are eligibility criteria for personal loans?"
Embedding: [0.32, 0.15, 0.78, ..., 0.42]  ← 384 numbers

Why 384 numbers?
- Chosen by the embedding model
- Captures meaning of the text
- Similar texts have similar numbers
- Used to find related documents fast
```

### What is Semantic Search?
```
Traditional Keyword Search:
  Query: "personal loan eligibility"
  Match: Only exact word matches
  Problem: Misses related information

Semantic Search (What we use):
  Query: "Who can get a personal loan?"
  Match: Documents about eligibility
  Advantage: Understands meaning, not just keywords
```

### What is a Vector Store?
```
Regular Database:
  SELECT * FROM documents WHERE title LIKE "%personal%"
  └─ Only matches keywords

Vector Store (Chroma):
  FIND documents most similar to [0.32, 0.15, 0.78, ...]
  └─ Finds by meaning
  └─ Super fast lookup
  └─ Returns similarity scores
```

### What is a Citation?
```
Without Citation:
  User: "What's the eligibility criteria?"
  System: "Age 21-65, income 3L+, credit score 650+"
  User: "Where did you get this?" ← Can't verify!

With Citation (What we do):
  User: "What's the eligibility criteria?"
  System: "Age 21-65, income 3L+, credit score 650+
          [Source: 05_Eligibility_Criteria.pdf, Page 1]"
  User: "Perfect! I can check the actual policy document"
```

---

## 🔍 Tracing a Query Through the Code

### Trace Example: "What's the interest rate for home loans?"

```
1. USER QUERY ARRIVES
   └─ API receives: {"query": "What's the interest rate for home loans?"}

2. AGENT RECEIVES REQUEST (agent.py)
   └─ @app.post("/query") decorator catches it
   └─ Calls: agent.process_query("What's the interest rate...")

3. AGENT PROCESSES QUERY (agent.py)
   └─ Calls: result = self.retriever.search(query)
   
4. RETRIEVER SEARCHES (retriever.py)
   └─ Step 1: Vectorize query using HuggingFace model
      "What's the interest rate..." → [num1, num2, num3, ..., num384]
   
   └─ Step 2: Search Chroma vector store
      similarity_search_with_score(query, k=5)
      └─ Returns top 5 most similar chunks
   
   └─ Step 3: Extract and score
      Chunk A (from doc1): similarity 0.95
      Chunk B (from doc2): similarity 0.88
      Chunk C (from doc3): similarity 0.82
      ...
   
   └─ Step 4: Extract metadata
      For each chunk, extract:
      - source_file (e.g., "04_Interest_Rates_and_Fees.pdf")
      - page_number (e.g., 1)
      - content (actual text)
   
   └─ Step 5: Format citations
      Create list of {"source_file": "...", "page": "...", "excerpt": "..."}
   
   └─ Step 6: Calculate confidence
      confidence = avg of top 3 scores = (0.95 + 0.88 + 0.82) / 3 = 0.88
   
   └─ Step 7: Return result
      return {
          "status": "found",
          "documents": [...],
          "citations": [...],
          "confidence": 0.88
      }

5. AGENT FORMATS RESPONSE (agent.py)
   └─ Assembles from retriever result:
      - Extract text from documents
      - Add citations
      - Include confidence score
      - Calculate processing time
   
   └─ Returns JSON:
      {
          "query": "What's the interest rate for home loans?",
          "response": "Interest Rate: 6.5% - 7.5% per annum...",
          "citations": [
              {"source_file": "04_Interest_Rates_and_Fees.pdf", "page": 1}
          ],
          "confidence": 0.88,
          "processing_time_ms": 312
      }

6. USER RECEIVES ANSWER
   └─ Sees response with sources cited
   └─ Can verify by checking actual PDF
   └─ Knows confidence level (88%)
```

---

## 📝 Code You Would Modify

To customize behavior, you'd edit:

**To change retrieval quality:**
```python
# In config.py
RETRIEVAL_TOP_K = 5  # Get more/fewer documents
SIMILARITY_THRESHOLD = 0.5  # Set minimum relevance
```

**To change behavior for low confidence:**
```python
# In agent.py, process_query()
if confidence < 0.6:
    response = "I'm not confident. Escalating..."
```

**To add new tools:**
```python
# In tools.py, add new method
def check_loan_amount(self, loan_type):
    query = f"{loan_type} loan maximum amount limit"
    search_result = self.retriever.search(query)
    # Format and return result
```

**To add new LLM provider:**
```python
# In agent.py, __init__
if settings.LLM_PROVIDER == "bedrock":
    self.llm = BedrockLLM(...)
```

---

## 🎯 Summary: The Journey

```
ONCE AT STARTUP:
  ingest.py: PDFs → Chunks → Embeddings → Vector DB
  
EVERY TIME A QUERY COMES IN:
  user asks question
    ↓
  agent receives it
    ↓
  retriever searches vector DB
    ↓
  finds top 5 similar documents
    ↓
  extracts citations
    ↓
  calculates confidence
    ↓
  agent formats response
    ↓
  user gets answer + sources + confidence
```

---

**Now you understand the complete flow! Ready to explore the code?**

Try running:
```bash
cd backend
python main.py  # See everything in action
```

Then read through each module in this order:
1. `config.py` - Understand the settings
2. `ingest.py` - See how PDFs become searchable
3. `retriever.py` - Learn how search works
4. `tools.py` - See specialized queries
5. `agent.py` - Put it all together
