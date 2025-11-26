"""
Data retrieval tool: get_account_balance
"""

from typing import Any, Dict

from .utils import DataLoader


def get_account_balance(account_id: str) -> Dict[str, Any]:
    """
    Retrieves the current balance and account details.

    Args:
        account_id: The account identifier (e.g., ACC1001)

    Returns:
        dict with account_id, balance, currency, status, account_type
    """
    account = DataLoader.find_record("accounts.csv", "account_id", account_id)

    if not account:
        return {
            "status": "error",
            "message": f"Account {account_id} not found",
            "account_id": account_id,
        }

    return {
        "status": "success",
        "account_id": account_id,
        "balance": float(account["balance"]),
        "currency": account["currency"],
        "account_status": account["status"],
        "account_type": account["account_type"],
        "opened_at": account["opened_at"],
    }
