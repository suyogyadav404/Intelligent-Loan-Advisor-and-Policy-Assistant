Here is the complete text extracted from your assigned capstone project (Group 1):

---

# Group 1: Banking & Financial Services - Intelligent Loan Advisor and Policy Assistant

| Category | Description |
| --- | --- |
| **Client-style need** | Clients in BFS often want secure knowledge assistants that reduce manual policy search and provide grounded, auditable responses for loan operations. |
| **Problem statement** | Build a Banking GenAI assistant that answers loan policy questions, checks basic eligibility using a simulated rule/tool, and provides source-aware answers using sample loan and banking policy documents. |
| **Core AI components** | GenAI answer generation; RAG over banking policy/SOP documents; Tool calling for simple loan eligibility check; Hybrid search for exact policy codes or product names; Answer-not-found behavior with citations |
| **Core engineering components** | Streamlit UI for user questions; FastAPI endpoint for ask and eligibility-check workflows; Vector DB using FAISS/Chroma; Dockerfile and environment-based configuration; Logging of query, latency and retrieved source IDs |

---

## Cloud, Deployment and Security Expectations

* Azure OpenAI or equivalent cloud LLM design
* Cloud deployment architecture with UI, API, vector DB and LLM layer
* Secrets in environment variables or vault design
* Cost estimation based on token usage and query volume

---

## MLOps / LLMOps Expectations

* Prompt versioning
* Golden Q&A evaluation set
* Retrieval quality checks
* Feedback capture for wrong or unhelpful answers
* Monitoring dashboard concept

---

## Minimum Features

* Upload/sample loan policy documents
* Chunk, embed and retrieve relevant policy sections
* Ask loan/product/policy questions and show citations
* Simulated eligibility check tool based on synthetic inputs
* Fallback when answer is not found in source documents

---

## Expected Deliverables

* Working Banking RAG demo
* FastAPI API contract
* Architecture and deployment diagram
* Synthetic banking documents and test questions
* README, Dockerfile, GitHub PR evidence and final presentation

---

## Business Scenario Summary (Overview Table)

* **Domain:** Banking & Financial Services
* **Project Topic:** Intelligent Loan Advisor and Policy Assistant
* **Business Scenario:** Banks need AI assistants that help relationship managers and operations teams answer loan eligibility, required document, product policy, repayment and collection guideline questions from approved policy documents.
* **Core Engineering Focus:** GenAI, RAG, policy retrieval, eligibility tool, citations, FastAPI, Streamlit, Docker

---

## Participants

* akashkumarmuratlal.yadav@wipro.com
* akshay.singh1@wipro.com
* mohammad.arshad2@wipro.com
* suyogvijayyadav.yadav@wipro.com
* babuprasanth.s@wipro.com
* manisankar.k1@wipro.com