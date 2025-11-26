"""
Data retrieval tool: get_transaction_details
"""

from typing import Any, Dict

from .utils import DataLoader, identify_risk_flags


def get_transaction_details(transaction_id: str) -> Dict[str, Any]:
    """
    Retrieves details for a specific transaction.

    Args:
        transaction_id: The transaction identifier

    Returns:
        dict with full transaction details
    """
    txn = DataLoader.find_record("transactions.csv", "transaction_id", transaction_id)

    if not txn:
        return {
            "status": "error",
            "message": f"Transaction {transaction_id} not found",
            "transaction_id": transaction_id,
        }

    return {
        "status": "success",
        "transaction_id": transaction_id,
        "account_id": txn["account_id"],
        "amount": float(txn["amount"]),
        "currency": txn["currency"],
        "type": txn["type"],
        "transaction_status": txn["status"],
        "timestamp": txn["timestamp"],
        "merchant": txn["merchant"],
        "description": txn["description"],
        "risk_flags": identify_risk_flags(txn),
    }
