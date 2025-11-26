"""
Action tool: issue_provisional_credit
"""

from datetime import datetime
from typing import Any, Dict

from .utils import DataLoader


def issue_provisional_credit(account_id: str, amount: float) -> Dict[str, Any]:
    """
    Issues a provisional credit to an account (for disputed transactions).

    Args:
        account_id: The account identifier
        amount: Credit amount in USD

    Returns:
        dict with operation result
    """
    account = DataLoader.find_record("accounts.csv", "account_id", account_id)

    if not account:
        return {
            "status": "error",
            "message": f"Account {account_id} not found",
            "account_id": account_id,
        }

    if account["status"] != "active":
        return {
            "status": "error",
            "message": f"Account {account_id} is not active (status: {account['status']})",
            "account_id": account_id,
        }

    if amount <= 0:
        return {
            "status": "error",
            "message": "Credit amount must be positive",
            "account_id": account_id,
            "amount": amount,
        }

    new_balance = float(account["balance"]) + amount
    credit_id = f"PROV_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "success",
        "message": f"Provisional credit of ${amount:.2f} issued",
        "account_id": account_id,
        "credit_id": credit_id,
        "amount": amount,
        "currency": "USD",
        "previous_balance": float(account["balance"]),
        "new_balance": new_balance,
        "issued_at": datetime.now().isoformat(),
        "provisional": True,
        "note": "Credit is provisional pending fraud investigation outcome",
    }
