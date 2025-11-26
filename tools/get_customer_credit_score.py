"""
Data retrieval tool: get_customer_credit_score
"""

from typing import Any, Dict

from .utils import DataLoader, categorize_credit_score


def get_customer_credit_score(customer_id: str) -> Dict[str, Any]:
    """
    Retrieves customer credit score.

    Args:
        customer_id: The customer identifier

    Returns:
        dict with credit score and source
    """
    credit = DataLoader.find_record("credit_scores.csv", "customer_id", customer_id)

    if not credit:
        return {
            "status": "error",
            "message": f"Credit score for {customer_id} not found",
            "customer_id": customer_id,
        }

    score = int(credit["score"])
    score_category = categorize_credit_score(score)

    return {
        "status": "success",
        "customer_id": customer_id,
        "score": score,
        "category": score_category,
        "source": credit["source"],
        "last_updated": credit["last_updated"],
    }
