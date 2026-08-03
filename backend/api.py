import json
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
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from backend.config import settings
from backend.agent import LoanAdvisorAgent

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Intelligent Loan Advisor API",
    description="RAG-based AI assistant for loan policy questions",
    version="1.0.0"
)

LOG_FILE = Path("logs/query_logs.jsonl")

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


@app.get("/logs", response_class=HTMLResponse)
async def view_logs(limit: int = 50):
    if not LOG_FILE.exists():
        return """
        <html><body><h2>No log file found</h2></body></html>
        """

    logs = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            try:
                logs.append(json.loads(line))
            except Exception:
                continue

    logs = logs[-limit:]

    rows = ""
    for log in reversed(logs):
        confidence = log.get('confidence_score', 0)
        badge_color = "#28a745" if confidence >= 0.7 else "#ffc107" if confidence >= 0.4 else "#dc3545"
        rows += f"""
        <tr>
            <td>{log.get('timestamp', '')}</td>
            <td>{log.get('query', '')}</td>
            <td>{log.get('status', '')}</td>
            <td><span style="background:{badge_color};color:white;padding:2px 8px;border-radius:12px;font-size:0.85em">{round(confidence, 2)}</span></td>
            <td>{log.get('num_results', 0)}</td>
        </tr>
        """

    total = len(logs)
    success = sum(1 for l in logs if l.get('status') == 'found')
    success_rate = f"{round((success / total) * 100)}%" if total else "N/A"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Loan Advisor Logs</title>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f6f9; padding: 20px; }}
            h2 {{ color: #003366; text-align: center; }}
            .stats {{ display: flex; gap: 20px; justify-content: center; margin-bottom: 20px; }}
            .card {{ background: white; padding: 16px 28px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); text-align: center; }}
            .card h3 {{ margin: 0; font-size: 1.8em; color: #003366; }}
            .card p {{ margin: 4px 0 0; color: #666; font-size: 0.9em; }}
            table {{ border-collapse: collapse; width: 100%; background: white; box-shadow: 0 2px 10px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }}
            th {{ background: #003366; color: white; padding: 12px; text-align: left; }}
            td {{ padding: 10px 12px; border-bottom: 1px solid #ddd; }}
            tr:nth-child(even) {{ background: #f8f9fa; }}
            tr:hover {{ background: #e8f4ff; }}
        </style>
    </head>
    <body>
        <h2>Loan Advisor Query Logs</h2>
        <div class="stats">
            <div class="card"><h3>{total}</h3><p>Total Queries</p></div>
            <div class="card"><h3>{success}</h3><p>Successful</p></div>
            <div class="card"><h3>{success_rate}</h3><p>Success Rate</p></div>
        </div>
        <table>
            <thead>
                <tr>
                    <th>Timestamp</th><th>Query</th><th>Status</th><th>Confidence</th><th>Results</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
    </body>
    </html>
    """


@app.get("/logs/json")
async def get_logs_json(limit: int = 50):
    if not LOG_FILE.exists():
        return {"logs": [], "count": 0}

    logs = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            try:
                logs.append(json.loads(line))
            except Exception:
                continue

    return {"count": len(logs[-limit:]), "logs": logs[-limit:]}


if __name__ == "__main__":
    import uvicorn

    logger.info(f"Starting Loan Advisor API on {settings.API_HOST}:{settings.API_PORT}")
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=1
    )
