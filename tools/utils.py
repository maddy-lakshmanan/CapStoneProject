"""
Shared utilities for all tools: DataLoader and helper functions.
"""

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# Path to golden dataset
DATASET_DIR = Path(__file__).parent.parent / "data" / "golden_dataset"


class DataLoader:
    """Loads and caches CSV data from golden_dataset directory."""

    _cache: Dict[str, List[Dict[str, str]]] = {}

    @classmethod
    def load_csv(cls, filename: str) -> List[Dict[str, str]]:
        """Load CSV file and cache results."""
        if filename in cls._cache:
            return cls._cache[filename]

        filepath = DATASET_DIR / filename
        data = []

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                data = list(reader)
            cls._cache[filename] = data
        except FileNotFoundError:
            print(f"Warning: {filename} not found at {filepath}")
            cls._cache[filename] = []

        return data

    @classmethod
    def find_record(
        cls,
        filename: str,
        field: str,
        value: str,
    ) -> Optional[Dict[str, str]]:
        """Find first record matching field=value."""
        data = cls.load_csv(filename)
        return next((r for r in data if r.get(field) == value), None)

    @classmethod
    def find_records(
        cls,
        filename: str,
        field: str,
        value: str,
    ) -> List[Dict[str, str]]:
        """Find all records matching field=value."""
        data = cls.load_csv(filename)
        return [r for r in data if r.get(field) == value]


def identify_risk_flags(transaction: Dict[str, str]) -> List[str]:
    """Identify risk flags for a transaction."""
    flags = []

    if transaction["status"] == "pending":
        flags.append("PENDING_TRANSACTION")

    if "unknown" in transaction["merchant"].lower() or "unknown" in transaction["description"].lower():
        flags.append("UNKNOWN_MERCHANT")

    amount = float(transaction["amount"])
    if amount > 10000:
        flags.append("HIGH_VALUE_TRANSACTION")

    if transaction["type"] == "debit" and amount > 5000:
        flags.append("LARGE_DEBIT")

    return flags


def categorize_credit_score(score: int) -> str:
    """Categorize credit score into bands."""
    if score >= 750:
        return "Excellent"
    elif score >= 700:
        return "Good"
    elif score >= 650:
        return "Fair"
    elif score >= 600:
        return "Poor"
    else:
        return "Very Poor"


def detect_location_anomalies(locations: List[Dict[str, str]]) -> List[str]:
    """Detect anomalies in location data (e.g., impossible travel)."""
    anomalies = []

    if len(locations) < 2:
        return anomalies

    # Check for locations far apart in short time
    recent_locs = locations[:2]  # Most recent two
    if len(recent_locs) == 2:
        loc1 = recent_locs[0]
        loc2 = recent_locs[1]
        time1 = datetime.fromisoformat(loc1["timestamp"].replace("Z", "+00:00"))
        time2 = datetime.fromisoformat(loc2["timestamp"].replace("Z", "+00:00"))
        time_diff = abs((time1 - time2).total_seconds() / 3600)  # hours

        # Simple check: if different cities within 2 hours, flag as suspicious
        if loc1["city"] != loc2["city"] and time_diff < 2:
            anomalies.append(
                f"Impossible travel: {loc2['city']}, {loc2['state']} to {loc1['city']}, {loc1['state']} in {time_diff:.1f} hours"
            )

    return anomalies


def calculate_monthly_payment(principal: float, annual_rate: float, months: int) -> float:
    """Calculate monthly loan payment using standard amortization formula."""
    if annual_rate == 0:
        return principal / months

    monthly_rate = annual_rate / 100 / 12
    numerator = monthly_rate * (1 + monthly_rate) ** months
    denominator = (1 + monthly_rate) ** months - 1
    return principal * (numerator / denominator)
