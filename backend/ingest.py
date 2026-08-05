"""
Document ingestion pipeline for Intelligent Loan Advisor
Loads PDF documents, chunks them, and stores in vector database with metadata
"""

import logging
from pathlib import Path
from typing import List, Optional
import hashlib

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import AzureOpenAIEmbeddings
from langchain.schema import Document

from config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)


class DocumentIngestionPipeline:
    """
    Pipeline for ingesting PDF documents into vector store
    """
    
    def __init__(self):
        """Initialize the ingestion pipeline"""
        self.pdf_dir = settings.PDF_DIR
        self.vectorstore_dir = settings.VECTORSTORE_DIR
        
        # Create vectorstore directory if it doesn't exist
        self.vectorstore_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize embeddings (Azure OpenAI text-embedding-3-large)
        logger.info(f"Loading Azure OpenAI embeddings model: {settings.EMBEDDING_MODEL}")
        self.embeddings = AzureOpenAIEmbeddings(
            azure_deployment=settings.get_azure_embeddings_deployment,
            azure_endpoint=settings.get_azure_endpoint,
            api_key=settings.get_azure_api_key,
            api_version=settings.AZURE_API_VERSION
        )
        
        # Initialize vector store
        self.vectorstore = None
        self._init_vectorstore()
        
    def _init_vectorstore(self):
        """Initialize or load existing vector store"""
        try:
            # Try to load existing collection
            self.vectorstore = Chroma(
                collection_name=settings.VECTORSTORE_COLLECTION,
                embedding_function=self.embeddings,
                persist_directory=str(self.vectorstore_dir),
                collection_metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"Loaded existing vector store from {self.vectorstore_dir}")
        except Exception as e:
            logger.info(f"Creating new vector store: {e}")
            self.vectorstore = Chroma(
                collection_name=settings.VECTORSTORE_COLLECTION,
                embedding_function=self.embeddings,
                persist_directory=str(self.vectorstore_dir),
                collection_metadata={"hnsw:space": "cosine"}
            )
    
    def load_pdfs(self) -> List[Document]:
        """
        Load all PDF documents from the pdf_dir
        
        Returns:
            List of Document objects
        """
        documents = []
        pdf_files = sorted(self.pdf_dir.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {self.pdf_dir}")
            return documents
        
        logger.info(f"Found {len(pdf_files)} PDF files to load")
        
        for pdf_file in pdf_files:
            try:
                logger.info(f"Loading {pdf_file.name}...")
                loader = PyPDFLoader(str(pdf_file))
                docs = loader.load()
                
                # Add source metadata
                for doc in docs:
                    doc.metadata["source_file"] = pdf_file.name
                    doc.metadata["source_type"] = "pdf"
                
                documents.extend(docs)
                logger.info(f"  ✓ Loaded {len(docs)} pages from {pdf_file.name}")
            except Exception as e:
                logger.error(f"Error loading {pdf_file.name}: {e}")
                continue
        
        logger.info(f"Total documents loaded: {len(documents)} pages")
        return documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks with overlap
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of chunked Document objects
        """
        logger.info(f"Chunking {len(documents)} documents...")
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        chunked_docs = splitter.split_documents(documents)
        logger.info(f"Created {len(chunked_docs)} chunks from {len(documents)} documents")
        
        return chunked_docs
    
    def add_chunk_metadata(self, chunks: List[Document]) -> List[Document]:
        """
        Add enhanced metadata to chunks for better tracking
        
        Args:
            chunks: List of Document chunks
            
        Returns:
            List of chunks with enhanced metadata
        """
        for i, chunk in enumerate(chunks):
            # Add chunk index
            chunk.metadata["chunk_id"] = f"{chunk.metadata.get('source_file', 'unknown')}_{i}"
            
            # Add content hash for deduplication
            content_hash = hashlib.md5(chunk.page_content.encode()).hexdigest()
            chunk.metadata["content_hash"] = content_hash
            
            # Add page number if available
            if "page" in chunk.metadata:
                chunk.metadata["page_number"] = chunk.metadata["page"]
        
        return chunks
    
    def ingest_documents(self, documents: Optional[List[Document]] = None) -> int:
        """
        Main ingestion pipeline: load, chunk, and store documents
        
        Args:
            documents: Optional pre-loaded documents. If None, loads from PDF directory.
            
        Returns:
            Number of documents ingested
        """
        logger.info("Starting document ingestion pipeline...")
        
        # Load documents if not provided
        if documents is None:
            documents = self.load_pdfs()
        
        if not documents:
            logger.warning("No documents to ingest")
            return 0
        
        # Chunk documents
        chunks = self.chunk_documents(documents)
        
        # Add enhanced metadata
        chunks = self.add_chunk_metadata(chunks)
        
        # Store in vector database
        logger.info(f"Storing {len(chunks)} chunks in vector store...")
        self.vectorstore.add_documents(chunks, embedding_function=self.embeddings)
        
        # Persist to disk
        self.vectorstore.persist()
        logger.info("Vector store persisted to disk")
        
        logger.info(f"✓ Ingestion complete: {len(chunks)} chunks stored")
        return len(chunks)
    
    def get_collection_stats(self) -> dict:
        """Get statistics about the vector store collection"""
        try:
            collection = self.vectorstore._collection
            count = collection.count()
            return {
                "collection_name": settings.VECTORSTORE_COLLECTION,
                "total_documents": count,
                "embedding_dimension": settings.EMBEDDING_DIMENSION,
                "vectorstore_location": str(self.vectorstore_dir)
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}


def main():
    """Run document ingestion"""
    pipeline = DocumentIngestionPipeline()
    num_ingested = pipeline.ingest_documents()
    stats = pipeline.get_collection_stats()
    
    print(f"\n✓ Successfully ingested {num_ingested} document chunks")
    print(f"Collection stats: {stats}")


if __name__ == "__main__":
    main()