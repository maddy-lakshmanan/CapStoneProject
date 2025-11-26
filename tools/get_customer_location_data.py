"""
Data retrieval tool: get_customer_location_data
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from .utils import DataLoader, detect_location_anomalies


def get_customer_location_data(
    customer_id: str, timestamp: Optional[str] = None
) -> Dict[str, Any]:
    """
    Retrieves customer location history.

    Args:
        customer_id: The customer identifier
        timestamp: Optional ISO timestamp to filter by recency

    Returns:
        dict with recent location data
    """
    locations = DataLoader.find_records("locations.csv", "customer_id", customer_id)

    if not locations:
        return {
            "status": "success",
            "customer_id": customer_id,
            "locations": [],
            "count": 0,
        }

    # Sort by most recent first
    locations.sort(key=lambda x: x["timestamp"], reverse=True)

    # If no timestamp specified, return last 7 days
    if not timestamp:
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        locations = [
            l
            for l in locations
            if datetime.fromisoformat(l["timestamp"].replace("Z", "+00:00")) >= cutoff
        ]

    return {
        "status": "success",
        "customer_id": customer_id,
        "locations": [
            {
                "country": l["country"],
                "city": l["city"],
                "state": l["state"],
                "latitude": float(l["latitude"]),
                "longitude": float(l["longitude"]),
                "timestamp": l["timestamp"],
            }
            for l in locations
        ],
        "count": len(locations),
        "anomalies_detected": detect_location_anomalies(locations),
    }
