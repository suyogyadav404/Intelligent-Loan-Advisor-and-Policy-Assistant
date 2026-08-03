import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional

# Ensure package imports work when launching directly from the backend folder
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.config import settings
from backend.agent import LoanAdvisorAgent

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Intelligent Loan Advisor API",
    description="RAG-based AI assistant for loan policy questions",
    version="1.0.0"
)

agent: Optional[LoanAdvisorAgent] = None


@app.on_event("startup")
async def startup_event():
    global agent
    logger.info("Starting FastAPI server...")
    agent = LoanAdvisorAgent()
    logger.info("Agent initialized")


class QueryRequest(BaseModel):
    query: str = Field(..., description="User question about loans")
    user_role: Optional[str] = Field(None, description="Role of user: manager, operations, etc.")
    loan_type: Optional[str] = Field(None, description="Specific loan type of interest")


class QueryResponse(BaseModel):
    query: str
    response: str
    citations: List[Dict[str, str]]
    confidence: float
    sources: List[str]
    requires_escalation: bool
    processing_time_ms: float
    tool_name: Optional[str] = None
    tool_status: Optional[str] = None
    tool_confidence: Optional[float] = None
    tool_result: Optional[Dict[str, Any]] = None


@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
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
    return {
        "status": "healthy",
        "agent_initialized": agent is not None,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.get("/products")
async def get_products():
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    try:
        result = agent.tools_handler.get_loan_products()
        return {
            "products": result.data.get("products", []),
            "count": result.data.get("total_products", 0)
        }
    except Exception as e:
        logger.error(f"Error fetching products: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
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
        workers=1
    )
