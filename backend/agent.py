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

from langchain.agents import AgentType, initialize_agent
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
                    temperature=settings.OPENAI_TEMPERATURE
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

    def _format_tool_response(self, tool_result: ToolResult, query: str) -> str:
        name = tool_result.tool_name
        data = tool_result.data
        citations = tool_result.citations or []
        if name == "check_eligibility":
            assessment = data.get("eligibility_assessment", {})
            inputs = assessment.get("provided_criteria", {})
            policy_found = assessment.get("policy_found", False)
            if not policy_found:
                return (
                    "I could not find a matching eligibility policy for your requested loan type. "
                    "Please verify the loan type and provide additional details or consult the underwriting team."
                )

            if not all(inputs.values()):
                missing = [key for key, value in inputs.items() if not value]
                return (
                    "I found eligibility policy information, but I need more details to complete the assessment. "
                    f"Please provide: {', '.join(missing)}."
                )

            return (
                f"I found relevant eligibility criteria for a {assessment.get('loan_type', 'loan')} loan. "
                "Based on the inputs you shared, there is no obvious disqualification in the policy search. "
                "Final approval still requires full underwriting review, documentation checks, and verification of the details provided."
            )

        if name == "get_required_documents":
            loan_type = data.get("loan_type", "loan")
            docs = data.get("document_requirements", [])
            if not docs:
                return f"I could not find required document guidance for a {loan_type} loan in the policy documents."
            first_docs = docs[:2]
            formatted = "\n\n".join(first_docs)
            return (
                f"For a {loan_type} loan, the policy documents recommend these essential items:\n\n{formatted}\n\n"
                "Please review the full checklist in the source documents."
            )

        if name == "get_interest_rates_and_fees":
            loan_type = data.get("loan_type", "loan")
            rates = data.get("rate_information", [])
            if not rates:
                return f"I did not find interest rate or fee information for {loan_type} loans in the policy content."
            return (
                f"I found policy information about {loan_type} loan fees and rates. "
                f"Here is the first summary passage:\n\n{rates[0][:400]}\n\n"
                "Please consult the detailed policy document for exact numbers and conditions."
            )

        if name == "get_repayment_guidelines":
            loan_type = data.get("loan_type", "loan")
            guidelines = data.get("repayment_info", [])
            if not guidelines:
                return f"I could not locate repayment guidance for {loan_type} loans in the policy documents."
            return (
                f"I found repayment and EMI guidance for {loan_type} loans. "
                f"Summary from policy: {guidelines[0][:400]}\n\n"
                "Review the policy documents for the complete repayment terms and tenor details."
            )

        if name == "get_loan_products":
            products = data.get("products", [])
            if not products:
                return "I could not identify available loan products from the policy documents."
            return (
                "I found these loan products in the policy knowledge base:\n" + 
                "\n".join(f"- {product}" for product in products)
            )

        if name == "policy_lookup":
            content = data.get("policy_content", [])
            if not content:
                return "I could not locate the exact policy section requested. Please try a more specific query."
            preview = content[0][:500]
            return (
                f"I found relevant policy guidance. Here is the main excerpt:\n\n{preview}\n\n"
                "Refer to the source documents for full policy details."
            )

        return "I processed your request with a specialized tool and returned the most relevant policy-based information."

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
            response["response"] = self._format_tool_response(tool_result, query)
            response["status"] = tool_result.status
            if tool_result.status != "found":
                response["requires_escalation"] = True
                response["escalation_reason"] = "Tool returned no matching policy results"
        else:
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
                answer_parts = []
                for i, doc in enumerate(search_results.get("documents", [])[:3]):
                    answer_parts.append(doc["content"])
                response["response"] = "\n\n".join(answer_parts)
                if response["citations"]:
                    citation_text = "\n\nSources:\n"
                    for citation in response["citations"][:3]:
                        citation_text += f"• {citation['source_file']} (Page {citation['page_number']})\n"
                    response["response"] += citation_text

        processing_end = datetime.now()
        response["processing_time_ms"] = (processing_end - processing_start).total_seconds() * 1000
        log_rag_request(query, user_context, search_results, response)
        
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


if __name__ == "__main__":
    print("This module provides LoanAdvisorAgent. Run the FastAPI server from backend.api or use uvicorn backend.api:app")
