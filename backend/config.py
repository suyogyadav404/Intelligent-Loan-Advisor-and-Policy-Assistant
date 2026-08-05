"""
Configuration module for Intelligent Loan Advisor
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

PROJECT_ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    """Application settings and environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Project Paths
    PROJECT_ROOT: Path = PROJECT_ROOT
    DATA_DIR: Path = PROJECT_ROOT / "data"
    PDF_DIR: Path = DATA_DIR / "pdfs"
    VECTORSTORE_DIR: Path = PROJECT_ROOT / "vectorstore"
    
    # LLM Settings
    LLM_PROVIDER: str = "openai"  # Options: openai, azure, bedrock, vertex
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_TEMPERATURE: float = 0.7
    
    # Azure OpenAI Settings (used when LLM_PROVIDER=azure)
    AZURE_API_KEY: Optional[str] = None
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_DEPLOYMENT_NAME: Optional[str] = None
    AZURE_API_VERSION: str = "2024-02-15-preview"
    AZURE_EMBEDDINGS_DEPLOYMENT: Optional[str] = None
    
    # AWS Bedrock Settings (if using Bedrock)
    AWS_REGION: str = "us-east-1"
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    
    # Google Vertex AI Settings (if using Vertex)
    GOOGLE_PROJECT_ID: Optional[str] = None
    VERTEX_LOCATION: str = "us-central1"
    VERTEX_MODEL: str = "gemini-pro"
    
    # Embeddings Settings (Azure OpenAI text-embedding-3-large)
    EMBEDDING_MODEL: str = "text-embedding-3-large"
    EMBEDDING_DIMENSION: int = 3072
    
    # Vector Store Settings
    VECTORSTORE_TYPE: str = "chroma"  # Options: chroma, pinecone, qdrant
    VECTORSTORE_COLLECTION: str = "loan_policies"
    
    # Retrieval Settings
    RETRIEVAL_TOP_K: int = 5
    SIMILARITY_THRESHOLD: float = 0.3  # Recalibrated to match observed text-embedding-3-large query-vs-passage cosine scores

    # Hybrid Search Settings (vector + BM25 keyword search)
    ENABLE_HYBRID_SEARCH: bool = True
    HYBRID_VECTOR_WEIGHT: float = 0.6  # Weight given to vector similarity vs BM25 when combining scores (0-1)
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Monitoring & Logging
    LOG_LEVEL: str = "INFO"
    ENABLE_QUERY_LOGGING: bool = True
    ENABLE_METRICS: bool = True
    
    # Responsible AI Settings
    REQUIRE_CITATIONS: bool = True
    MIN_CONFIDENCE_SCORE: float = 0.45  # Recalibrated to match observed text-embedding-3-large query-vs-passage cosine scores
    ENABLE_HUMAN_REVIEW: bool = True
    MAX_RESPONSE_CONFIDENCE: float = 0.95
    
    # RAG Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 100
    
    @property
    def get_azure_api_key(self) -> Optional[str]:
        return self.AZURE_OPENAI_API_KEY or self.AZURE_API_KEY
    
    @property
    def get_azure_endpoint(self) -> Optional[str]:
        return self.AZURE_OPENAI_ENDPOINT or self.AZURE_ENDPOINT
    
    @property
    def get_azure_embeddings_deployment(self) -> str:
        return self.AZURE_EMBEDDINGS_DEPLOYMENT or self.EMBEDDING_MODEL


# Global settings instance
settings = Settings()