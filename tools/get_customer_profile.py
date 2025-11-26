"""
Data retrieval tool: get_customer_profile
"""

from typing import Any, Dict

from .utils import DataLoader


def get_customer_profile(customer_id: str) -> Dict[str, Any]:
    """
    Retrieves customer profile information.

    Args:
        customer_id: The customer identifier

    Returns:
        dict with customer profile details
    """
    customer = DataLoader.find_record("customers.csv", "customer_id", customer_id)

    if not customer:
        return {
            "status": "error",
            "message": f"Customer {customer_id} not found",
            "customer_id": customer_id,
        }

    return {
        "status": "success",
        "customer_id": customer_id,
        "name": customer["name"],
        "email": customer["email"],
        "phone": customer["phone"],
        "dob": customer["dob"],
        "address": customer["address"],
        "created_at": customer["created_at"],
    }
