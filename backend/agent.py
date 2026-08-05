"""
AI Agent for Intelligent Loan Advisor
Uses LLM to reason over tools and provide policy-compliant responses with citations
"""

import logging
import json
import os
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import asdict

from langchain.tools import Tool
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from .config import settings
from .prompts import SYSTEM_PROMPT
from .logging_utils import log_rag_request, log_tool_call
from .tools import LoanAdvisorTools, ToolResult
from .retriever import PolicyRetriever

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)


class LoanAdvisorAgent:
    """
    AI Agent for intelligent loan advising
    Uses LLM with structured tools and citation tracking
    """

    SYSTEM_PROMPT = SYSTEM_PROMPT

    def __init__(self):
        """Initialize the agent"""
        logger.info("Initializing Loan Advisor Agent...")

        # Initialize tools
        self.tools_handler = LoanAdvisorTools()
        self.retriever = PolicyRetriever()
        self.llm = None
        self.llm_ready = False

        # Initialize LLM only when credentials are provided
        if settings.LLM_PROVIDER == "azure":
            azure_api_key = settings.get_azure_api_key
            azure_endpoint = settings.get_azure_endpoint
            if azure_api_key and azure_endpoint:
                os.environ["AZURE_OPENAI_API_KEY"] = azure_api_key
                os.environ["AZURE_OPENAI_ENDPOINT"] = azure_endpoint
            
                self.llm = AzureChatOpenAI(
                    deployment_name=settings.AZURE_DEPLOYMENT_NAME,
                    api_version=settings.AZURE_API_VERSION,
                    azure_endpoint=azure_endpoint,
                    api_key=azure_api_key,
                    temperature=1,
                    max_completion_tokens=3000,
                    timeout=60,
                )
                self.llm_ready = True
            else:
                logger.warning("Azure OpenAI credentials are not configured; LLM functionality is disabled.")
        else:
            api_key = settings.OPENAI_API_KEY
            if api_key and api_key.strip():
                self.llm = ChatOpenAI(
                    model_name=settings.OPENAI_MODEL,
                    temperature=settings.OPENAI_TEMPERATURE,
                    openai_api_key=api_key.strip()
                )
                self.llm_ready = True
            else:
                logger.warning("OpenAI API key is not configured or is empty; LLM functionality is disabled.")

        # Create tool definitions (kept for potential future agent-executor use)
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

            log_tool_call(result_dict.get("tool_name", "unknown_tool"), {"args": args, "kwargs": kwargs}, result_dict)
            return json.dumps(result_dict, indent=2, default=str)
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return json.dumps({
                "status": "error",
                "error": str(e)
            })

    def _detect_loan_type(self, query: str) -> Optional[str]:
        normalized = query.lower()
        if "vehicle" in normalized or "car" in normalized or "auto" in normalized:
            return "auto"
        if "home" in normalized:
            return "home"
        if "personal" in normalized:
            return "personal"
        if "business" in normalized or "small business" in normalized:
            return "business"
        if "education" in normalized or "student" in normalized:
            return "education"
        return None

    def _choose_tool_for_query(self, query: str) -> Optional[str]:
        normalized = query.lower()
        patterns = {
            "check_eligibility": [
                r"\b(eligi|eligible|ineligible|can i get|can i apply|meet.*criteria|requirements)\b",
                r"\b(age|income|employment|salary|revenue|years employed)\b"
            ],
            "get_required_documents": [
                r"\b(document|required documents|checklist|kyc|supporting documents|proof)\b"
            ],
            "get_interest_rates_and_fees": [
                r"\b(interest rate|interest rates|fees|charges|apr|rate information)\b"
            ],
            "get_repayment_guidelines": [
                r"\b(repayment|emi|tenor|foreclosure|prepayment|loan term|installment)\b"
            ],
            "get_loan_products": [
                r"\b(types of loans|loan products|available loan|offer.*loan|loan options|types of loan)\b"
            ],
            "policy_lookup": [
                r"\b(policy|guideline|rule|approval|maximum loan amount|application status|underwriting|kyc requirements)\b"
            ]
        }

        for tool_name, regex_list in patterns.items():
            for regex in regex_list:
                if re.search(regex, normalized):
                    return tool_name
        return None

    def _parse_eligibility_inputs(self, query: str) -> Dict[str, Optional[Any]]:
        normalized = query.lower()
        parsed = {
            "age": None,
            "annual_income": None,
            "employment_type": None,
            "years_employed": None
        }

        age_match = re.search(r"(\d{1,2})\s*(?:years old|yrs old|age|years)", normalized)
        if age_match:
            parsed["age"] = int(age_match.group(1))

        income_match = re.search(r"(\d+(?:\.\d+)?)\s*(lakhs|lakh|crore|cr|million|m|)", normalized)
        if income_match:
            amount = float(income_match.group(1))
            unit = income_match.group(2)
            if unit.startswith("lakh") or unit == "lakhs":
                parsed["annual_income"] = int(amount * 100000)
            elif unit.startswith("crore") or unit == "cr":
                parsed["annual_income"] = int(amount * 10000000)
            elif unit in {"million", "m"}:
                parsed["annual_income"] = int(amount * 1000000)
            else:
                parsed["annual_income"] = int(amount)

        years_match = re.search(r"(\d{1,2})\s*(?:years in business|years employed|yrs employed|years of employment|years)", normalized)
        if years_match:
            parsed["years_employed"] = int(years_match.group(1))

        if "salaried" in normalized or "salary" in normalized:
            parsed["employment_type"] = "salaried"
        if "self-employed" in normalized or "self employed" in normalized or "business owner" in normalized:
            parsed["employment_type"] = "self-employed"

        return parsed

    def _run_tool_for_query(self, query: str) -> Optional[ToolResult]:
        tool_name = self._choose_tool_for_query(query)
        loan_type = self._detect_loan_type(query)
        if not tool_name:
            return None

        if tool_name == "check_eligibility":
            eligibility_inputs = self._parse_eligibility_inputs(query)
            return self.tools_handler.check_eligibility(
                loan_type=loan_type or "personal",
                age=eligibility_inputs.get("age"),
                annual_income=eligibility_inputs.get("annual_income"),
                employment_type=eligibility_inputs.get("employment_type"),
                years_employed=eligibility_inputs.get("years_employed")
            )

        if tool_name == "get_required_documents":
            return self.tools_handler.get_required_documents(loan_type or "home")

        if tool_name == "get_interest_rates_and_fees":
            return self.tools_handler.get_interest_rates_and_fees(loan_type or "personal")

        if tool_name == "get_repayment_guidelines":
            return self.tools_handler.get_repayment_guidelines(loan_type or "home")

        if tool_name == "get_loan_products":
            return self.tools_handler.get_loan_products()

        if tool_name == "policy_lookup":
            return self.tools_handler.policy_lookup(query, loan_type=loan_type)

        return None

    # ------------------------------------------------------------------
    # LLM synthesis (replaces the old template-only _format_tool_response)
    # ------------------------------------------------------------------
    def _format_tool_response(self, tool_result: ToolResult) -> List[str]:
        """Pull the raw text passages out of a ToolResult regardless of which
        tool produced it, so we can feed them to the LLM as context."""
        data = tool_result.data
        for key in (
            "policy_content", "document_requirements", "rate_information",
            "repayment_info", "product_info"
        ):
            if key in data and data[key]:
                return data[key]
        if "eligibility_assessment" in data:
            req = data["eligibility_assessment"].get("policy_requirements")
            return [req] if req else []
        return []

    def _synthesize_answer(
        self,
        query: str,
        passages: List[str],
        citations: List[Dict[str, str]],
        user_context: Optional[Dict[str, Any]],
        fallback_text: str
    ) -> str:
        """Call the LLM to turn raw retrieved passages into a natural-language
        answer. Falls back to fallback_text if the LLM isn't available or the
        call fails for any reason."""
        if not self.llm_ready or not passages:
            return fallback_text

        try:
            context_blocks = []
            for i, passage in enumerate(passages[:5]):
                source = citations[i]["source_file"] if i < len(citations) else "Unknown"
                page = citations[i].get("page_number", "N/A") if i < len(citations) else "N/A"
                context_blocks.append(f"[Source: {source}, Page {page}]\n{passage}")
            context_text = "\n\n".join(context_blocks)

            context_addition = f"\nContext: {json.dumps(user_context)}" if user_context else ""

            user_prompt = (
                f"Question: {query}{context_addition}\n\n"
                f"Relevant policy excerpts:\n{context_text}\n\n"
                "Based ONLY on the excerpts above, write a clear, well-organized answer "
                "to the question. Use bullet points where helpful, and cite sources inline "
                "using the format [Source: filename.pdf, Page X]. If the excerpts don't "
                "fully answer the question, say so explicitly."
            )

            llm_response = self.llm.invoke([
                SystemMessage(content=self.SYSTEM_PROMPT),
                HumanMessage(content=user_prompt)
            ])
            return llm_response.content

        except Exception as e:
            logger.error(f"LLM synthesis failed, falling back: {e}")
            return fallback_text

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

        processing_start = datetime.now()

        tool_result = self._run_tool_for_query(query)
        search_results = self.retriever.search(query)

        response = {
            "query": query,
            "status": search_results.get("status", "unknown"),
            "timestamp": processing_start.isoformat(),
            "response": "",
            "citations": search_results.get("citations", []),
            "confidence": search_results.get("confidence_score", 0.0),
            "requires_escalation": False,
            "escalation_reason": None,
            "sources": [d["source_file"] for d in search_results.get("documents", [])]
        }

        if tool_result:
            response["tool_name"] = tool_result.tool_name
            response["tool_status"] = tool_result.status
            response["tool_confidence"] = tool_result.confidence
            response["tool_result"] = {
                "tool_name": tool_result.tool_name,
                "status": tool_result.status,
                "confidence": tool_result.confidence,
                "data": tool_result.data,
                "citations": tool_result.citations,
            }
            response["status"] = tool_result.status

            if tool_result.status != "found":
                response["requires_escalation"] = True
                response["escalation_reason"] = "Tool returned no matching policy results"
                response["response"] = (
                    "I could not find a matching policy answer for this request in the "
                    "knowledge base. Please rephrase your question or escalate to a "
                    "senior officer for confirmation."
                )
            else:
                passages = self._format_tool_response(tool_result)
                fallback_text = (
                    "\n\n".join(passages[:3]) if passages else
                    "I found a policy match but could not extract readable content from it."
                )
                response["response"] = self._synthesize_answer(
                    query, passages, tool_result.citations, user_context, fallback_text
                )
        else:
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
                docs = search_results.get("documents", [])[:5]
                passages = [d["content"] for d in docs]
                fallback_parts = [d["content"] for d in docs[:3]]
                fallback_text = "\n\n".join(fallback_parts)
                if response["citations"]:
                    fallback_text += "\n\nSources:\n" + "\n".join(
                        f"• {c['source_file']} (Page {c['page_number']})"
                        for c in response["citations"][:3]
                    )
                response["response"] = self._synthesize_answer(
                    query, passages, response["citations"], user_context, fallback_text
                )

        processing_end = datetime.now()
        response["processing_time_ms"] = (processing_end - processing_start).total_seconds() * 1000
        log_rag_request(query, user_context, search_results, response)

        logger.info(f"Query processed. Confidence: {response['confidence']:.2f}, "
                   f"Time: {response['processing_time_ms']:.2f}ms")

        return response

    def answer_with_citations(self, query: str) -> str:
        result = self.process_query(query)
        answer = result["response"]
        if result["requires_escalation"]:
            answer += f"\n\n⚠️ [This query requires manual review: {result['escalation_reason']}]"
        return answer

    def get_answer_json(self, query: str) -> Dict[str, Any]:
        return self.process_query(query)


if __name__ == "__main__":
    print("This module provides LoanAdvisorAgent. Run the FastAPI server from backend.api or use uvicorn backend.api:app")