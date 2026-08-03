"""
Intelligent Loan Advisor - RAG Backend Package

This package provides the core RAG (Retrieval-Augmented Generation) 
capabilities for the Intelligent Loan Advisor system.

Components:
- config: Configuration management
- ingest: Document ingestion and vector store creation
- retriever: Document retrieval with citations
- tools: Structured tools for agent
- agent: LLM agent and FastAPI server

Example:
    >>> from backend.agent import LoanAdvisorAgent
    >>> agent = LoanAdvisorAgent()
    >>> result = agent.process_query("What are the eligibility criteria?")
    >>> print(result['response'])
"""

__version__ = "1.0.0"
__author__ = "Intelligent Loan Advisor Team"

from .config import settings
from .retriever import PolicyRetriever
from .tools import LoanAdvisorTools
from .agent import LoanAdvisorAgent

__all__ = [
    'settings',
    'PolicyRetriever', 
    'LoanAdvisorTools',
    'LoanAdvisorAgent'
]
