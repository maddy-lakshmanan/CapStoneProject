"""
Data retrieval tool: get_transaction_history
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from .utils import DataLoader


def get_transaction_history(account_id: str, days: int = 30) -> Dict[str, Any]:
    """
    Retrieves transaction history for an account.

    Args:
        account_id: The account identifier
        days: Number of days to look back (default 30)

    Returns:
        dict with list of transactions and metadata
    """
    transactions = DataLoader.find_records("transactions.csv", "account_id", account_id)

    if not transactions:
        return {
            "status": "success",
            "account_id": account_id,
            "transactions": [],
            "count": 0,
            "period_days": days,
        }

    # Filter by date (simplified: check last 30 days from golden data timestamps)
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    filtered_txns = [
        t
        for t in transactions
        if datetime.fromisoformat(t["timestamp"].replace("Z", "+00:00")) >= cutoff
    ]

    return {
        "status": "success",
        "account_id": account_id,
        "transactions": [
            {
                "transaction_id": t["transaction_id"],
                "amount": float(t["amount"]),
                "currency": t["currency"],
                "type": t["type"],
                "status": t["status"],
                "timestamp": t["timestamp"],
                "merchant": t["merchant"],
                "description": t["description"],
            }
            for t in filtered_txns
        ],
        "count": len(filtered_txns),
        "period_days": days,
    }
