"""
Retriever module for querying the vector store and retrieving relevant documents with citations
"""

import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document

from .config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)


@dataclass
class RetrievalResult:
    """Data class for retrieval results with citation information"""
    query: str
    answer: str
    retrieved_docs: List[Document]
    sources: List[Dict[str, str]]
    confidence_score: float
    num_retrieved: int
    total_chunks_in_db: int


class PolicyRetriever:
    """
    Retriever for querying loan policy documents with citation tracking
    """
    
    def __init__(self):
        """Initialize the retriever"""
        self.vectorstore_dir = settings.VECTORSTORE_DIR
        
        # Initialize embeddings
        logger.info(f"Initializing retriever with embeddings model: {settings.EMBEDDING_MODEL}")
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            encode_kwargs={"normalize_embeddings": True}
        )
        
        # Load vector store
        self.vectorstore = Chroma(
            collection_name=settings.VECTORSTORE_COLLECTION,
            embedding_function=self.embeddings,
            persist_directory=str(self.vectorstore_dir),
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        logger.info("PolicyRetriever initialized")
    
    def retrieve_documents(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        score_threshold: Optional[float] = None
    ) -> List[Document]:
        """
        Retrieve documents relevant to the query
        
        Args:
            query: Search query
            top_k: Number of top results to return (uses settings.RETRIEVAL_TOP_K if not specified)
            score_threshold: Minimum similarity score threshold
            
        Returns:
            List of relevant Document objects
        """
        if top_k is None:
            top_k = settings.RETRIEVAL_TOP_K
        
        if score_threshold is None:
            score_threshold = settings.SIMILARITY_THRESHOLD
        
        logger.info(f"Retrieving documents for query: {query}")
        
        # Use similarity search with scores
        results_with_scores = self.vectorstore.similarity_search_with_score(
            query, 
            k=top_k
        )
        
        # Filter by score threshold
        filtered_results = [
            (doc, score) for doc, score in results_with_scores 
            if (1 - score) >= score_threshold  # Chroma returns distance, convert to similarity
        ]
        
        documents = [doc for doc, _ in filtered_results]
        logger.info(f"Retrieved {len(documents)} documents (filtered from {len(results_with_scores)})")
        
        return documents
    
    def retrieve_with_scores(
        self, 
        query: str, 
        top_k: Optional[int] = None
    ) -> List[Tuple[Document, float]]:
        """
        Retrieve documents with similarity scores
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of (Document, similarity_score) tuples
        """
        if top_k is None:
            top_k = settings.RETRIEVAL_TOP_K
        
        results = self.vectorstore.similarity_search_with_score(query, k=top_k)
        
        # Convert distances to similarity scores (1 - distance)
        results_with_similarity = [
            (doc, 1 - distance) for doc, distance in results
        ]
        
        return results_with_similarity
    
    def format_citations(self, documents: List[Document]) -> List[Dict[str, str]]:
        """
        Format document metadata into citations
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of citation dictionaries
        """
        citations = []
        seen_sources = set()
        
        for i, doc in enumerate(documents, 1):
            source_file = doc.metadata.get("source_file", "Unknown")
            page_number = doc.metadata.get("page_number", doc.metadata.get("page", "N/A"))
            chunk_id = doc.metadata.get("chunk_id", f"chunk_{i}")
            
            # Avoid duplicate source citations
            citation_key = f"{source_file}:{page_number}"
            if citation_key not in seen_sources:
                citations.append({
                    "citation_id": chunk_id,
                    "source_file": source_file,
                    "page_number": str(page_number),
                    "excerpt": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                    "full_content": doc.page_content
                })
                seen_sources.add(citation_key)
        
        return citations
    
    def calculate_confidence_score(
        self, 
        documents: List[Document],
        scores: Optional[List[float]] = None
    ) -> float:
        """
        Calculate overall confidence score for retrieved documents
        
        Args:
            documents: Retrieved documents
            scores: Similarity scores for documents
            
        Returns:
            Confidence score between 0 and 1
        """
        if not documents:
            return 0.0
        
        if scores:
            # Average similarity score of top results
            avg_score = sum(scores[:min(3, len(scores))]) / min(3, len(scores))
            return min(avg_score, settings.MAX_RESPONSE_CONFIDENCE)
        
        # Default confidence based on number of relevant docs
        confidence = min(len(documents) / settings.RETRIEVAL_TOP_K, settings.MAX_RESPONSE_CONFIDENCE)
        return confidence
    
    def search(
        self,
        query: str,
        return_all_data: bool = False
    ) -> Dict:
        """
        Comprehensive search with citations and metadata
        
        Args:
            query: Search query
            return_all_data: Whether to return full document content
            
        Returns:
            Dictionary with results and citations
        """
        logger.info(f"Executing comprehensive search for: {query}")
        
        # Retrieve documents with scores
        results_with_scores = self.retrieve_with_scores(query)
        
        documents = [doc for doc, _ in results_with_scores]
        scores = [score for _, score in results_with_scores]
        
        # Format citations
        citations = self.format_citations(documents)
        
        # Calculate confidence
        confidence = self.calculate_confidence_score(documents, scores)
        
        # Get collection stats
        try:
            total_docs = self.vectorstore._collection.count()
        except:
            total_docs = 0
        
        result = {
            "query": query,
            "status": "found" if documents else "not_found",
            "num_results": len(documents),
            "documents": [
                {
                    "content": doc.page_content,
                    "metadata": dict(doc.metadata),
                    "similarity_score": score
                } if return_all_data else {
                    "content": doc.page_content[:500],  # Limit content length
                    "source_file": doc.metadata.get("source_file"),
                    "page_number": doc.metadata.get("page_number", doc.metadata.get("page")),
                    "similarity_score": score
                }
                for doc, score in zip(documents, scores)
            ],
            "citations": citations,
            "confidence_score": confidence,
            "total_chunks_in_db": total_docs
        }
        
        logger.info(f"Search complete. Found {len(documents)} documents with confidence {confidence:.2f}")
        return result
    
    def get_stats(self) -> Dict:
        """Get retriever and vector store statistics"""
        try:
            total_docs = self.vectorstore._collection.count()
        except:
            total_docs = 0
        
        stats = {
            "vectorstore_collection": settings.VECTORSTORE_COLLECTION,
            "total_chunks": total_docs,
            "embedding_model": settings.EMBEDDING_MODEL,
            "embedding_dimension": settings.EMBEDDING_DIMENSION,
            "top_k": settings.RETRIEVAL_TOP_K,
            "similarity_threshold": settings.SIMILARITY_THRESHOLD,
            "vectorstore_location": str(self.vectorstore_dir)
        }
        
        return stats


def main():
    """Test the retriever"""
    retriever = PolicyRetriever()
    
    # Test queries
    test_queries = [
        "What are the eligibility criteria for a personal loan?",
        "What documents are needed for a home loan?",
        "What is the maximum loan amount for a business loan?",
        "How does the EMI repayment work?"
    ]
    
    print("\n=== Policy Retriever Test ===\n")
    for query in test_queries:
        print(f"Query: {query}")
        results = retriever.search(query)
        print(f"Status: {results['status']}")
        print(f"Confidence: {results['confidence_score']:.2f}")
        print(f"Results: {results['num_results']}")
        if results['citations']:
            print(f"Sources: {[c['source_file'] for c in results['citations']]}")
        print("-" * 60)


if __name__ == "__main__":
    main()
