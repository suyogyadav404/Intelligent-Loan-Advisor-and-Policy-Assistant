import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import settings

LOG_DIR = Path(__file__).parent / "logs"
QUERY_LOG_FILE = LOG_DIR / "query_logs.jsonl"
TOOL_LOG_FILE = LOG_DIR / "tool_calls.jsonl"
TEST_LOG_FILE = LOG_DIR / "test_runs.jsonl"


def _ensure_log_dir() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def _dump_line(path: Path, payload: Dict[str, Any]) -> None:
    _ensure_log_dir()
    with open(path, "a", encoding="utf-8") as handle:
        json.dump(payload, handle, default=str)
        handle.write("\n")


def _summarize_documents(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    summaries = []
    for doc in documents:
        metadata = doc.get("metadata", {})
        summaries.append({
            "source_file": metadata.get("source_file"),
            "page_number": metadata.get("page_number", metadata.get("page")),
            "similarity_score": doc.get("similarity_score"),
            "excerpt": doc.get("content", "")[:250]
        })
    return summaries


def log_rag_request(
    query: str,
    user_context: Optional[Dict[str, Any]],
    search_result: Dict[str, Any],
    response: Optional[Dict[str, Any]] = None
) -> None:
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "query": query,
        "user_context": user_context or {},
        "status": search_result.get("status"),
        "confidence_score": search_result.get("confidence_score"),
        "num_results": search_result.get("num_results"),
        "total_chunks_in_db": search_result.get("total_chunks_in_db"),
        "citations": search_result.get("citations"),
        "documents": _summarize_documents(search_result.get("documents", [])),
        "response_summary": {
            "has_response": bool(response and response.get("response")),
            "requires_escalation": response.get("requires_escalation") if response else None,
        } if response else None,
    }
    _dump_line(QUERY_LOG_FILE, entry)


def log_tool_call(
    tool_name: str,
    tool_input: Dict[str, Any],
    result: Dict[str, Any]
) -> None:
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "tool_name": tool_name,
        "tool_input": tool_input,
        "result": {
            "status": result.get("status"),
            "confidence": result.get("confidence"),
            "citations": result.get("citations"),
            "data": result.get("data"),
        }
    }
    _dump_line(TOOL_LOG_FILE, entry)


def log_test_result(
    test_name: str,
    passed: bool,
    expected: Dict[str, Any],
    actual: Dict[str, Any],
    notes: Optional[str] = None
) -> None:
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "test_name": test_name,
        "passed": passed,
        "expected": expected,
        "actual": actual,
        "notes": notes,
    }
    _dump_line(TEST_LOG_FILE, entry)
