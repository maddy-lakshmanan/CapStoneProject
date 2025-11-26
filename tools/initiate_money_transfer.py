"""
Action tool: initiate_money_transfer
"""

from datetime import datetime
from typing import Any, Dict

from .utils import DataLoader


def initiate_money_transfer(
    from_account: str, to_account: str, amount: float
) -> Dict[str, Any]:
    """
    Initiates a money transfer between accounts.

    Args:
        from_account: Source account ID
        to_account: Destination account ID
        amount: Transfer amount in USD

    Returns:
        dict with operation result
    """
    from_acc = DataLoader.find_record("accounts.csv", "account_id", from_account)
    to_acc = DataLoader.find_record("accounts.csv", "account_id", to_account)

    if not from_acc:
        return {
            "status": "error",
            "message": f"Source account {from_account} not found",
            "from_account": from_account,
        }

    if not to_acc:
        return {
            "status": "error",
            "message": f"Destination account {to_account} not found",
            "to_account": to_account,
        }

    if from_acc["status"] != "active":
        return {
            "status": "error",
            "message": f"Source account {from_account} is not active",
            "from_account": from_account,
        }

    if to_acc["status"] != "active":
        return {
            "status": "error",
            "message": f"Destination account {to_account} is not active",
            "to_account": to_account,
        }

    from_balance = float(from_acc["balance"])
    if from_balance < amount:
        return {
            "status": "error",
            "message": f"Insufficient funds. Available: ${from_balance:.2f}, Requested: ${amount:.2f}",
            "from_account": from_account,
            "available_balance": from_balance,
            "requested_amount": amount,
        }

    transfer_id = f"TRF_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "success",
        "message": f"Transfer of ${amount:.2f} initiated",
        "transfer_id": transfer_id,
        "from_account": from_account,
        "to_account": to_account,
        "amount": amount,
        "currency": "USD",
        "from_new_balance": from_balance - amount,
        "to_new_balance": float(to_acc["balance"]) + amount,
        "initiated_at": datetime.now().isoformat(),
        "status_enum": "pending_approval",
    }
