"""
Action tool: lock_card
"""

from datetime import datetime
from typing import Any, Dict

from .utils import DataLoader


def lock_card(card_id: str, reason: str) -> Dict[str, Any]:
    """
    Locks a payment card (fraud prevention).

    Args:
        card_id: The card identifier
        reason: Reason for locking (e.g., "Suspected fraud", "Customer request")

    Returns:
        dict with operation result
    """
    card = DataLoader.find_record("cards.csv", "card_id", card_id)

    if not card:
        return {
            "status": "error",
            "message": f"Card {card_id} not found",
            "card_id": card_id,
        }

    if card["status"] == "locked":
        return {
            "status": "warning",
            "message": f"Card {card_id} is already locked",
            "card_id": card_id,
            "previous_status": "locked",
        }

    return {
        "status": "success",
        "message": f"Card {card_id} has been locked",
        "card_id": card_id,
        "previous_status": card["status"],
        "new_status": "locked",
        "reason": reason,
        "locked_at": datetime.now().isoformat(),
        "last_four": card["last_four"],
        "account_id": card["account_id"],
    }
