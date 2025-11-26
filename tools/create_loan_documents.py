"""
Action tool: create_loan_documents
"""

from datetime import datetime
from typing import Any, Dict

from .utils import DataLoader, calculate_monthly_payment


def create_loan_documents(customer_id: str, terms_object: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates loan documents for a customer (e.g., promissory note, terms agreement).

    Args:
        customer_id: The customer identifier
        terms_object: Dict with keys: amount, term_months, interest_rate, purpose

    Returns:
        dict with operation result and document details
    """
    customer = DataLoader.find_record("customers.csv", "customer_id", customer_id)

    if not customer:
        return {
            "status": "error",
            "message": f"Customer {customer_id} not found",
            "customer_id": customer_id,
        }

    # Validate terms
    required_keys = {"amount", "term_months", "interest_rate", "purpose"}
    if not required_keys.issubset(terms_object.keys()):
        return {
            "status": "error",
            "message": f"Missing required terms. Expected: {required_keys}",
            "provided_keys": set(terms_object.keys()),
        }

    amount = terms_object.get("amount")
    term_months = terms_object.get("term_months")
    interest_rate = terms_object.get("interest_rate")
    purpose = terms_object.get("purpose")

    if amount <= 0 or term_months <= 0 or interest_rate < 0:
        return {
            "status": "error",
            "message": "Invalid term values: amount and term_months must be positive, interest_rate non-negative",
        }

    doc_id = f"LOANDOC_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    monthly_payment = calculate_monthly_payment(amount, interest_rate, term_months)

    return {
        "status": "success",
        "message": f"Loan documents generated for customer {customer_id}",
        "document_id": doc_id,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "loan_terms": {
            "principal_amount": amount,
            "term_months": term_months,
            "interest_rate_percent": interest_rate,
            "purpose": purpose,
            "monthly_payment": monthly_payment,
            "total_interest": (monthly_payment * term_months) - amount,
        },
        "documents": [
            "promissory_note.pdf",
            "loan_agreement.pdf",
            "disclosure_statement.pdf",
        ],
        "generated_at": datetime.now().isoformat(),
        "next_step": "Customer review and eSignature required",
    }
