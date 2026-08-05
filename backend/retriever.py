"""
Retriever module for querying the vector store and retrieving relevant documents with citations
"""

import logging
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from langchain_community.vectorstores import Chroma
from langchain_openai import AzureOpenAIEmbeddings
from langchain.schema import Document
from rank_bm25 import BM25Okapi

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
        
        # Initialize embeddings (Azure OpenAI text-embedding-3-large)
        logger.info(f"Initializing retriever with Azure OpenAI embeddings model: {settings.EMBEDDING_MODEL}")
        self.embeddings = AzureOpenAIEmbeddings(
            azure_deployment=settings.get_azure_embeddings_deployment,
            azure_endpoint=settings.get_azure_endpoint,
            api_key=settings.get_azure_api_key,
            api_version=settings.AZURE_API_VERSION
        )
        
        # Load vector store
        self.vectorstore = Chroma(
            collection_name=settings.VECTORSTORE_COLLECTION,
            embedding_function=self.embeddings,
            persist_directory=str(self.vectorstore_dir),
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        # Build BM25 keyword index for hybrid search (vector + keyword)
        self.bm25_index = self._build_bm25_index() if settings.ENABLE_HYBRID_SEARCH else None
        
        logger.info("PolicyRetriever initialized")
    
    def _build_bm25_index(self) -> Optional[Dict]:
        """
        Build an in-memory BM25 keyword index from every chunk currently stored
        in the vector store, so hybrid search can combine keyword matching with
        semantic similarity.
        
        Returns:
            Dict with "bm25" (BM25Okapi instance) and "docs" (aligned Document list),
            or None if the collection is empty or indexing fails
        """
        try:
            raw = self.vectorstore.get(include=["documents", "metadatas"])
            texts = raw.get("documents") or []
            metadatas = raw.get("metadatas") or []
            
            if not texts:
                logger.warning("Vector store is empty; BM25 keyword index disabled")
                return None
            
            docs = [
                Document(page_content=text, metadata=meta or {})
                for text, meta in zip(texts, metadatas)
            ]
            tokenized_corpus = [self._tokenize(doc.page_content) for doc in docs]
            bm25 = BM25Okapi(tokenized_corpus)
            
            logger.info(f"Built BM25 keyword index from {len(docs)} chunks")
            return {"bm25": bm25, "docs": docs}
        except Exception as e:
            logger.warning(f"Failed to build BM25 index, hybrid search will fall back to vector-only: {e}")
            return None
    
    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple lowercase alphanumeric tokenizer for BM25"""
        return re.findall(r"[a-z0-9]+", text.lower())
    
    @staticmethod
    def _doc_key(doc: Document) -> str:
        """Stable identity key for a chunk, used to merge/dedupe results across retrievers"""
        return (
            doc.metadata.get("content_hash")
            or doc.metadata.get("chunk_id")
            or doc.page_content[:200]
        )
    
    @staticmethod
    def _minmax_normalize(scores: Dict[str, float]) -> Dict[str, float]:
        """Rescale a dict of scores to the 0-1 range so vector and BM25 scores are comparable"""
        if not scores:
            return {}
        values = list(scores.values())
        lo, hi = min(values), max(values)
        if hi - lo < 1e-9:
            return {key: 1.0 for key in scores}
        return {key: (value - lo) / (hi - lo) for key, value in scores.items()}
    
    @staticmethod
    def _dedupe_by_content(results: List[Tuple[Document, float]]) -> List[Tuple[Document, float]]:
        """Remove duplicate/near-duplicate chunks, keeping the first (highest-scored) occurrence"""
        seen = set()
        deduped = []
        for doc, score in results:
            key = doc.metadata.get("content_hash") or doc.page_content
            if key in seen:
                continue
            seen.add(key)
            deduped.append((doc, score))
        return deduped
    
    def retrieve_hybrid(
        self,
        query: str,
        top_k: Optional[int] = None,
        vector_weight: Optional[float] = None
    ) -> List[Tuple[Document, float]]:
        """
        Retrieve documents using a hybrid of vector similarity and BM25 keyword
        matching, then merge/dedupe/rank by a weighted combined score. This
        catches queries that rely on exact keywords/terms (e.g. specific loan
        types, numbers) that pure embedding similarity can sometimes miss.
        
        Args:
            query: Search query
            top_k: Number of results to return
            vector_weight: Weight (0-1) given to vector similarity vs BM25 score
            
        Returns:
            List of (Document, combined_score) tuples, sorted descending, deduped
        """
        if top_k is None:
            top_k = settings.RETRIEVAL_TOP_K
        if vector_weight is None:
            vector_weight = settings.HYBRID_VECTOR_WEIGHT
        
        if not self.bm25_index:
            # No BM25 index available (empty collection or build failure) - vector-only
            return self.retrieve_with_scores(query, top_k=top_k)
        
        fetch_k = max(top_k * 4, 20)
        
        # Vector candidates (Chroma returns distance; convert to similarity)
        vector_hits = self.vectorstore.similarity_search_with_score(query, k=fetch_k)
        vector_scores: Dict[str, float] = {}
        doc_lookup: Dict[str, Document] = {}
        for doc, distance in vector_hits:
            key = self._doc_key(doc)
            vector_scores[key] = 1 - distance
            doc_lookup[key] = doc
        
        # BM25 keyword candidates
        bm25 = self.bm25_index["bm25"]
        bm25_docs = self.bm25_index["docs"]
        query_tokens = self._tokenize(query)
        raw_bm25_scores = bm25.get_scores(query_tokens)
        top_bm25_idx = sorted(
            range(len(raw_bm25_scores)), key=lambda i: raw_bm25_scores[i], reverse=True
        )[:fetch_k]
        
        bm25_scores: Dict[str, float] = {}
        for i in top_bm25_idx:
            if raw_bm25_scores[i] <= 0:
                continue  # skip non-matching docs, don't force zero-relevance chunks into the mix
            doc = bm25_docs[i]
            key = self._doc_key(doc)
            bm25_scores[key] = raw_bm25_scores[i]
            doc_lookup.setdefault(key, doc)
        
        # Normalize each score set to 0-1 so they're comparable, then combine
        vector_norm = self._minmax_normalize(vector_scores)
        bm25_norm = self._minmax_normalize(bm25_scores)
        
        all_keys = set(vector_norm) | set(bm25_norm)
        combined = []
        for key in all_keys:
            v_score = vector_norm.get(key, 0.0)
            b_score = bm25_norm.get(key, 0.0)
            combined_score = vector_weight * v_score + (1 - vector_weight) * b_score
            combined.append((doc_lookup[key], combined_score))
        
        combined.sort(key=lambda pair: pair[1], reverse=True)
        deduped = self._dedupe_by_content(combined)
        
        return deduped[:top_k]
    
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
        
        return self._dedupe_by_content(results_with_similarity)
    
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
            # Weight the top result more heavily so one or two weaker
            # runner-up matches don't drag down an otherwise strong top hit
            top_scores = scores[:min(3, len(scores))]
            if len(top_scores) == 1:
                weighted_score = top_scores[0]
            elif len(top_scores) == 2:
                weighted_score = 0.65 * top_scores[0] + 0.35 * top_scores[1]
            else:
                weighted_score = 0.5 * top_scores[0] + 0.3 * top_scores[1] + 0.2 * top_scores[2]
            return min(weighted_score, settings.MAX_RESPONSE_CONFIDENCE)
        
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
        
        # Retrieve documents with scores (hybrid vector + BM25 keyword search when enabled)
        if settings.ENABLE_HYBRID_SEARCH:
            results_with_scores = self.retrieve_hybrid(query)
        else:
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