"""
Main entry point for the Intelligent Loan Advisor RAG Backend
Tests ingestion and retrieval pipeline
"""

import logging
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.config import settings
from backend.ingest import DocumentIngestionPipeline
from backend.retriever import PolicyRetriever
from backend.tools import LoanAdvisorTools

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def test_ingestion():
    """Test document ingestion pipeline"""
    print("\n" + "="*70)
    print("PHASE 1: Document Ingestion")
    print("="*70)
    
    pipeline = DocumentIngestionPipeline()
    
    print("\n[1] Loading PDF documents...")
    num_ingested = pipeline.ingest_documents()
    
    print(f"✓ Successfully ingested {num_ingested} document chunks\n")
    
    stats = pipeline.get_collection_stats()
    print("[2] Vector Store Statistics:")
    for key, value in stats.items():
        print(f"  • {key}: {value}")
    
    return stats


def test_retrieval():
    """Test document retrieval"""
    print("\n" + "="*70)
    print("PHASE 2: Document Retrieval & Citations")
    print("="*70)
    
    retriever = PolicyRetriever()
    
    test_queries = [
        "What are the eligibility criteria for a personal loan?",
        "What documents are needed for a home loan?",
        "What is the maximum loan amount for a business loan?",
        "How does EMI repayment work?"
    ]
    
    print("\n[1] Testing Retrieval Queries:\n")
    
    for i, query in enumerate(test_queries, 1):
        print(f"{i}. Query: {query}")
        
        search_result = retriever.search(query)
        
        status = search_result["status"]
        confidence = search_result["confidence_score"]
        num_results = search_result["num_results"]
        
        print(f"   Status: {status} | Confidence: {confidence:.2f} | Results: {num_results}")
        
        if search_result["citations"]:
            print(f"   Sources:")
            for citation in search_result["citations"][:2]:  # Show top 2 sources
                print(f"     • {citation['source_file']} (Page {citation['page_number']})")
        
        print()
    
    print("[2] Retriever Statistics:")
    stats = retriever.get_stats()
    for key, value in stats.items():
        print(f"  • {key}: {value}")


def test_tools():
    """Test loan advisor tools"""
    print("\n" + "="*70)
    print("PHASE 3: Loan Advisor Tools")
    print("="*70)
    
    tools = LoanAdvisorTools()
    
    print("\n[1] Available Loan Products:")
    result = tools.get_loan_products()
    if result.data.get("products"):
        for product in result.data["products"]:
            print(f"  • {product}")
    else:
        print("  No products found in knowledge base")
    
    print(f"\n[2] Required Documents for Home Loan:")
    result = tools.get_required_documents("home")
    print(f"  Status: {result.status}")
    print(f"  Confidence: {result.confidence:.2f}")
    if result.citations:
        print(f"  Primary Source: {result.citations[0]['source_file']}")
    
    print(f"\n[3] Interest Rates and Fees (Personal Loan):")
    result = tools.get_interest_rates_and_fees("personal")
    print(f"  Status: {result.status}")
    print(f"  Confidence: {result.confidence:.2f}")
    if result.data.get("rate_information"):
        excerpt = result.data["rate_information"][0][:150]
        print(f"  Info: {excerpt}...")
    
    print(f"\n[4] Eligibility Check (Personal Loan):")
    result = tools.check_eligibility(
        loan_type="personal",
        age=32,
        annual_income=600000,
        employment_type="salaried",
        years_employed=5
    )
    print(f"  Status: {result.status}")
    print(f"  Confidence: {result.confidence:.2f}")


def main():
    """Main entry point"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════════════╗")
    print("║          Intelligent Loan Advisor - RAG Backend Test Suite              ║")
    print("╚══════════════════════════════════════════════════════════════════════════╝")
    
    print(f"\nProject Root: {settings.PROJECT_ROOT}")
    print(f"PDF Directory: {settings.PDF_DIR}")
    print(f"Vector Store: {settings.VECTORSTORE_DIR}")
    print(f"Embedding Model: {settings.EMBEDDING_MODEL}")
    
    try:
        # Phase 1: Ingestion
        test_ingestion()
        
        # Phase 2: Retrieval
        test_retrieval()
        
        # Phase 3: Tools
        test_tools()
        
        print("\n" + "="*70)
        print("✓ All Tests Complete!")
        print("="*70)
        print("\nNext Steps:")
        print("  1. Review vector store statistics")
        print("  2. Run FastAPI server with: python agent.py")
        print("  3. Launch Streamlit UI with: streamlit run ../frontend/app.py")
        print("\n")
        
    except Exception as e:
        logger.error(f"Error during testing: {e}", exc_info=True)
        print(f"\n✗ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
