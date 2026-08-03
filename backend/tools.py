"""
Tools and utilities for the loan advisor agent
Provides structured tools for eligibility checking, document requirements, policy lookup, etc.
"""

import logging
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from .retriever import PolicyRetriever
from .config import settings
from .logging_utils import log_tool_call

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)


@dataclass
class ToolResult:
    """Data class for tool execution results"""
    tool_name: str
    status: str
    data: Dict[str, Any]
    citations: List[Dict[str, str]]
    confidence: float


class LoanAdvisorTools:
    """
    Structured tools for the loan advisor agent
    """
    
    def __init__(self):
        """Initialize tools with retriever"""
        self.retriever = PolicyRetriever()

    def _record_tool_result(
        self,
        tool_name: str,
        tool_input: Dict[str, Any],
        result: ToolResult
    ) -> ToolResult:
        log_tool_call(
            tool_name,
            tool_input,
            {
                "status": result.status,
                "confidence": result.confidence,
                "citations": result.citations,
                "data": result.data,
            }
        )
        return result
    
    def policy_lookup(self, query: str, loan_type: Optional[str] = None) -> ToolResult:
        """
        Look up loan policies from the knowledge base
        
        Args:
            query: Policy question
            loan_type: Optional specific loan type (e.g., "personal", "home", "business")
            
        Returns:
            ToolResult with retrieved policy information and citations
        """
        logger.info(f"Policy lookup: {query}")
        
        # Enhance query with loan type if provided
        if loan_type:
            enhanced_query = f"{loan_type} loan {query}"
        else:
            enhanced_query = query
        
        search_result = self.retriever.search(enhanced_query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        result_data = {
            "query": query,
            "loan_type": loan_type,
            "found": search_result["status"] == "found",
            "num_sources": search_result["num_results"],
            "policy_content": [doc["content"] for doc in search_result.get("documents", [])],
            "all_results": search_result
        }
        
        return self._record_tool_result(
            "policy_lookup",
            {"query": query, "loan_type": loan_type},
            ToolResult(
                tool_name="policy_lookup",
                status=search_result["status"],
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def check_eligibility(
        self, 
        loan_type: str,
        age: Optional[int] = None,
        annual_income: Optional[float] = None,
        employment_type: Optional[str] = None,
        years_employed: Optional[int] = None
    ) -> ToolResult:
        """
        Check loan eligibility based on criteria
        
        Args:
            loan_type: Type of loan
            age: Applicant age
            annual_income: Annual income in INR
            employment_type: "salaried" or "self-employed"
            years_employed: Years in current employment
            
        Returns:
            ToolResult with eligibility assessment and citations
        """
        logger.info(f"Eligibility check for {loan_type} loan")
        
        # Query eligibility criteria
        query = f"{loan_type} loan eligibility criteria requirements"
        search_result = self.retriever.search(query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        eligibility_status = {
            "loan_type": loan_type,
            "policy_found": search_result["status"] == "found",
            "provided_criteria": {
                "age": age,
                "annual_income": annual_income,
                "employment_type": employment_type,
                "years_employed": years_employed
            },
            "policy_requirements": "\n".join([doc["content"] for doc in search_result.get("documents", [])]),
            "status": "requires_manual_review"  # Loan advisor to verify against policy
        }
        
        result_data = {
            "eligibility_assessment": eligibility_status,
            "policy_snippets": [doc["content"][:300] for doc in search_result.get("documents", [])]
        }
        
        return self._record_tool_result(
            "check_eligibility",
            {
                "loan_type": loan_type,
                "age": age,
                "annual_income": annual_income,
                "employment_type": employment_type,
                "years_employed": years_employed
            },
            ToolResult(
                tool_name="check_eligibility",
                status=search_result["status"],
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def get_required_documents(self, loan_type: str) -> ToolResult:
        """
        Get required documents for a loan application
        
        Args:
            loan_type: Type of loan
            
        Returns:
            ToolResult with document requirements and citations
        """
        logger.info(f"Fetching required documents for {loan_type} loan")
        
        query = f"{loan_type} loan required documents KYC checklist"
        search_result = self.retriever.search(query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        result_data = {
            "loan_type": loan_type,
            "documents_found": search_result["status"] == "found",
            "document_requirements": [doc["content"] for doc in search_result.get("documents", [])],
            "sources": [c["source_file"] for c in citations]
        }
        
        return self._record_tool_result(
            "get_required_documents",
            {"loan_type": loan_type},
            ToolResult(
                tool_name="get_required_documents",
                status=search_result["status"],
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def get_interest_rates_and_fees(self, loan_type: str) -> ToolResult:
        """
        Get interest rates and fee information for a loan type
        
        Args:
            loan_type: Type of loan
            
        Returns:
            ToolResult with rates and fees information
        """
        logger.info(f"Fetching interest rates for {loan_type} loan")
        
        query = f"{loan_type} loan interest rate fee charges"
        search_result = self.retriever.search(query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        result_data = {
            "loan_type": loan_type,
            "rates_found": search_result["status"] == "found",
            "rate_information": [doc["content"] for doc in search_result.get("documents", [])],
            "sources": [c["source_file"] for c in citations]
        }
        
        return self._record_tool_result(
            "get_interest_rates_and_fees",
            {"loan_type": loan_type},
            ToolResult(
                tool_name="get_interest_rates_and_fees",
                status=search_result["status"],
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def get_repayment_guidelines(self, loan_type: str) -> ToolResult:
        """
        Get repayment and EMI guidelines for a loan type
        
        Args:
            loan_type: Type of loan
            
        Returns:
            ToolResult with repayment information
        """
        logger.info(f"Fetching repayment guidelines for {loan_type} loan")
        
        query = f"{loan_type} loan EMI repayment tenure foreclosure"
        search_result = self.retriever.search(query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        result_data = {
            "loan_type": loan_type,
            "guidelines_found": search_result["status"] == "found",
            "repayment_info": [doc["content"] for doc in search_result.get("documents", [])],
            "sources": [c["source_file"] for c in citations]
        }
        
        return self._record_tool_result(
            "get_repayment_guidelines",
            {"loan_type": loan_type},
            ToolResult(
                tool_name="get_repayment_guidelines",
                status=search_result["status"],
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def get_loan_products(self) -> ToolResult:
        """
        Get list of available loan products
        
        Returns:
            ToolResult with available loan products
        """
        logger.info("Fetching available loan products")
        
        query = "loan products available types"
        search_result = self.retriever.search(query)
        
        citations = search_result.get("citations", [])
        confidence = search_result.get("confidence_score", 0.0)
        
        # Extract product names
        products = []
        for doc in search_result.get("documents", []):
            content = doc["content"]
            if "personal" in content.lower():
                products.append("Personal Loan")
            if "home" in content.lower():
                products.append("Home Loan")
            if "business" in content.lower():
                products.append("Business Loan")
            if "auto" in content.lower() or "vehicle" in content.lower():
                products.append("Auto Loan")
            if "education" in content.lower():
                products.append("Education Loan")
        
        # Remove duplicates
        products = list(set(products))
        
        result_data = {
            "products": products,
            "total_products": len(products),
            "product_info": [doc["content"][:200] for doc in search_result.get("documents", [])]
        }
        
        return self._record_tool_result(
            "get_loan_products",
            {},
            ToolResult(
                tool_name="get_loan_products",
                status="found" if products else "not_found",
                data=result_data,
                citations=citations,
                confidence=confidence
            )
        )
    
    def escalate_for_human_review(
        self,
        reason: str,
        query: str,
        tool_name: str,
        confidence: float
    ) -> ToolResult:
        """
        Escalate query for human review (for high-risk or uncertain cases)
        
        Args:
            reason: Reason for escalation
            query: Original user query
            tool_name: Tool that triggered escalation
            confidence: Confidence score
            
        Returns:
            ToolResult with escalation details
        """
        logger.warning(f"Escalating to human review: {reason}")
        
        result_data = {
            "escalation_reason": reason,
            "original_query": query,
            "tool_triggered": tool_name,
            "confidence_score": confidence,
            "requires_human_review": True,
            "action": "HUMAN_REVIEW_REQUIRED"
        }
        
        return self._record_tool_result(
            "escalate_for_human_review",
            {
                "reason": reason,
                "query": query,
                "tool_name": tool_name,
                "confidence": confidence
            },
            ToolResult(
                tool_name="escalate_for_human_review",
                status="escalated",
                data=result_data,
                citations=[],
                confidence=0.0
            )
        )


def main():
    """Test the tools"""
    tools = LoanAdvisorTools()
    
    print("\n=== Loan Advisor Tools Test ===\n")
    
    # Test policy lookup
    print("1. Policy Lookup")
    result = tools.policy_lookup("What is the maximum loan amount?", loan_type="personal")
    print(f"   Status: {result.status}, Confidence: {result.confidence:.2f}")
    print(f"   Citations: {len(result.citations)}")
    print()
    
    # Test get loan products
    print("2. Get Loan Products")
    result = tools.get_loan_products()
    print(f"   Products: {result.data.get('products')}")
    print()
    
    # Test check eligibility
    print("3. Check Eligibility")
    result = tools.check_eligibility(
        loan_type="home",
        age=35,
        annual_income=750000,
        employment_type="salaried",
        years_employed=8
    )
    print(f"   Status: {result.status}, Confidence: {result.confidence:.2f}")
    print()
    
    print("✓ Tools test complete")


if __name__ == "__main__":
    main()
