"""
AI Agent for Intelligent Loan Advisor
Uses LLM to reason over tools and provide policy-compliant responses with citations
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import asdict

from langchain.agents import AgentType, initialize_agent
from langchain.tools import Tool
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from config import settings
from tools import LoanAdvisorTools, ToolResult
from retriever import PolicyRetriever

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)


class LoanAdvisorAgent:
    """
    AI Agent for intelligent loan advising
    Uses LLM with structured tools and citation tracking
    """
    
    SYSTEM_PROMPT = """You are an intelligent Loan Advisor Assistant for a bank's relationship managers and operations teams.
Your role is to help answer questions about:
- Loan products, eligibility criteria, and requirements
- Required documents for loan applications
- Interest rates and fees
- Repayment terms and guidelines
- Loan application process and status

IMPORTANT GUIDELINES:
1. ALWAYS cite the sources of your information using the format: [Source: filename.pdf, Page X]
2. Be precise and policy-compliant - only state what's in the policy documents
3. If information is not found in the knowledge base, clearly state: "I couldn't find this information in the policy documents"
4. For eligibility assessment, always recommend human review as final confirmation
5. Do not make assumptions beyond what's documented in policies
6. Be helpful to relationship managers while ensuring accuracy and compliance

When using tools:
- Start with policy_lookup or relevant specific tools
- Include citations in your response
- If confidence is low, recommend escalation
- Structure your response clearly with headers and bullet points
"""
    
    def __init__(self):
        """Initialize the agent"""
        logger.info("Initializing Loan Advisor Agent...")
        
        # Initialize tools
        self.tools_handler = LoanAdvisorTools()
        self.retriever = PolicyRetriever()
        
        # Initialize LLM
        if settings.LLM_PROVIDER == "azure":
            azure_api_key = settings.get_azure_api_key
            azure_endpoint = settings.get_azure_endpoint
            os.environ["AZURE_OPENAI_API_KEY"] = azure_api_key or ""
            os.environ["AZURE_OPENAI_ENDPOINT"] = azure_endpoint or ""
            self.llm = AzureChatOpenAI(
                deployment_name=settings.AZURE_DEPLOYMENT_NAME,
                api_version=settings.AZURE_API_VERSION,
                azure_endpoint=azure_endpoint,
                api_key=azure_api_key,
                temperature=settings.OPENAI_TEMPERATURE
            )
        else:
            self.llm = ChatOpenAI(
                model_name=settings.OPENAI_MODEL,
                temperature=settings.OPENAI_TEMPERATURE,
                openai_api_key=settings.OPENAI_API_KEY
            )
        
        # Create tool definitions for the agent
        self.agent_tools = self._create_agent_tools()
        
        logger.info("Loan Advisor Agent initialized successfully")
    
    def _create_agent_tools(self) -> List[Tool]:
        """Create tool definitions for the LLM agent"""
        
        tools = [
            Tool(
                name="policy_lookup",
                func=lambda query: self._tool_wrapper(
                    self.tools_handler.policy_lookup, query
                ),
                description="Look up loan policies from the knowledge base. Use for general policy questions."
            ),
            Tool(
                name="get_loan_products",
                func=lambda _: self._tool_wrapper(
                    self.tools_handler.get_loan_products
                ),
                description="Get list of available loan products"
            ),
            Tool(
                name="get_required_documents",
                func=lambda loan_type: self._tool_wrapper(
                    self.tools_handler.get_required_documents, loan_type
                ),
                description="Get required documents for a specific loan type"
            ),
            Tool(
                name="check_eligibility",
                func=lambda loan_type: self._tool_wrapper(
                    self.tools_handler.check_eligibility, loan_type
                ),
                description="Check eligibility criteria for a loan type"
            ),
            Tool(
                name="get_interest_rates_and_fees",
                func=lambda loan_type: self._tool_wrapper(
                    self.tools_handler.get_interest_rates_and_fees, loan_type
                ),
                description="Get interest rates and fees for a loan product"
            ),
            Tool(
                name="get_repayment_guidelines",
                func=lambda loan_type: self._tool_wrapper(
                    self.tools_handler.get_repayment_guidelines, loan_type
                ),
                description="Get repayment terms and EMI guidelines for a loan"
            ),
        ]
        
        return tools
    
    def _tool_wrapper(self, func, *args, **kwargs) -> str:
        """Wrap tool execution to return JSON string"""
        try:
            result = func(*args, **kwargs) if args or kwargs else func()
            
            # Convert ToolResult to dict for JSON serialization
            if isinstance(result, ToolResult):
                result_dict = {
                    "tool_name": result.tool_name,
                    "status": result.status,
                    "data": result.data,
                    "citations": result.citations,
                    "confidence": result.confidence
                }
            else:
                result_dict = result
            
            return json.dumps(result_dict, indent=2, default=str)
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return json.dumps({
                "status": "error",
                "error": str(e)
            })
    
    def process_query(
        self, 
        query: str,
        user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user query and return answer with citations
        
        Args:
            query: User question
            user_context: Optional context about the user (e.g., role, loan type of interest)
            
        Returns:
            Dictionary with answer, citations, and metadata
        """
        logger.info(f"Processing query: {query}")
        
        # Add timestamp
        processing_start = datetime.now()
        
        # Prepare context message
        context_addition = ""
        if user_context:
            context_addition = f"\nContext: {json.dumps(user_context)}"
        
        # Try simple retrieval first for performance
        search_results = self.retriever.search(query)
        
        response = {
            "query": query,
            "timestamp": processing_start.isoformat(),
            "response": "",
            "citations": search_results.get("citations", []),
            "confidence": search_results.get("confidence_score", 0.0),
            "requires_escalation": False,
            "escalation_reason": None,
            "sources": [d["source_file"] for d in search_results.get("documents", [])]
        }
        
        # Check if we have sufficient confidence
        if search_results["status"] == "not_found":
            response["response"] = (
                "I couldn't find the information you're looking for in the policy documents. "
                "Please rephrase your question or contact the support team for assistance."
            )
            response["requires_escalation"] = True
            response["escalation_reason"] = "No relevant policy documents found"
        
        elif response["confidence"] < settings.MIN_CONFIDENCE_SCORE:
            response["response"] = (
                "I found some potentially relevant information, but my confidence is low. "
                "Please review the sources below or escalate to a senior officer for confirmation."
            )
            response["requires_escalation"] = True
            response["escalation_reason"] = f"Low confidence: {response['confidence']:.2f}"
        
        else:
            # Construct answer from retrieved documents
            answer_parts = []
            for i, doc in enumerate(search_results.get("documents", [])[:3]):
                answer_parts.append(doc["content"])
            
            response["response"] = "\n\n".join(answer_parts)
            
            # Add citation footer
            if response["citations"]:
                citation_text = "\n\nSources:\n"
                for citation in response["citations"][:3]:
                    citation_text += f"• {citation['source_file']} (Page {citation['page_number']})\n"
                response["response"] += citation_text
        
        # Calculate processing time
        processing_end = datetime.now()
        response["processing_time_ms"] = (processing_end - processing_start).total_seconds() * 1000
        
        logger.info(f"Query processed. Confidence: {response['confidence']:.2f}, "
                   f"Time: {response['processing_time_ms']:.2f}ms")
        
        return response
    
    def answer_with_citations(self, query: str) -> str:
        """
        Generate answer with embedded citations (for user display)
        
        Args:
            query: User question
            
        Returns:
            Formatted answer string with citations
        """
        result = self.process_query(query)
        
        answer = result["response"]
        
        if result["requires_escalation"]:
            answer += f"\n\n⚠️ [This query requires manual review: {result['escalation_reason']}]"
        
        return answer
    
    def get_answer_json(self, query: str) -> Dict[str, Any]:
        """
        Get answer in JSON format (for API responses)
        
        Args:
            query: User question
            
        Returns:
            JSON-serializable dictionary with all information
        """
        return self.process_query(query)


# FastAPI Integration
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Intelligent Loan Advisor API",
    description="RAG-based AI assistant for loan policy queries",
    version="1.0.0"
)

# Initialize agent (will be done once on startup)
agent: Optional[LoanAdvisorAgent] = None


@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup"""
    global agent
    logger.info("Starting FastAPI server...")
    agent = LoanAdvisorAgent()
    logger.info("Agent initialized")


class QueryRequest(BaseModel):
    """Request model for queries"""
    query: str = Field(..., description="User question about loans")
    user_role: Optional[str] = Field(None, description="Role of user: manager, operations, etc.")
    loan_type: Optional[str] = Field(None, description="Specific loan type of interest")


class QueryResponse(BaseModel):
    """Response model for queries"""
    query: str
    response: str
    citations: List[Dict[str, str]]
    confidence: float
    sources: List[str]
    requires_escalation: bool
    processing_time_ms: float


@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    Main endpoint for querying the loan advisor
    
    Args:
        request: QueryRequest with user question
        
    Returns:
        QueryResponse with answer and citations
    """
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        user_context = {}
        if request.user_role:
            user_context["user_role"] = request.user_role
        if request.loan_type:
            user_context["loan_type"] = request.loan_type
        
        result = agent.process_query(request.query, user_context)
        
        return QueryResponse(
            query=result["query"],
            response=result["response"],
            citations=result["citations"],
            confidence=result["confidence"],
            sources=result["sources"],
            requires_escalation=result["requires_escalation"],
            processing_time_ms=result["processing_time_ms"]
        )
    
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent_initialized": agent is not None,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/products")
async def get_products():
    """Get available loan products"""
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        result = agent.tools_handler.get_loan_products()
        return {
            "products": result.data.get("products", []),
            "count": result.data.get("total_products", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    return agent.retriever.get_stats()


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting Loan Advisor API on {settings.API_HOST}:{settings.API_PORT}")
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=1  # Use 1 worker for now to avoid multiple agent instances
    )
