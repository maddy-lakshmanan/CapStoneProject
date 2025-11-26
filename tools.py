"""
Mock tool implementations for customer triage agent.
These tools read from golden_dataset CSV files and simulate responses.
"""

import csv
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Path to golden dataset
DATASET_DIR = Path(__file__).parent / "data" / "golden_dataset"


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


# --- DATA RETRIEVAL TOOLS ---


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
    from datetime import timezone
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
        "status": txn["status"],
        "timestamp": txn["timestamp"],
        "merchant": txn["merchant"],
        "description": txn["description"],
        "risk_flags": identify_risk_flags(txn),
    }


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
        from datetime import timezone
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


# --- ACTION TOOLS ---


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

    transfer_id = f"TRF_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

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


def create_loan_documents(customer_id: str, terms_object: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates loan documents for a customer (e.g., promissory note, terms agreement).

    Args:
        customer_id: The customer identifier
        terms_object: Dict with keys: amount, term_months, interest_rate, purpose

    Returns:
        dict with operation result and document details
    """
    customer = DataLoader.find_record("customers.csv", "customer_id", customer_id)

    if not customer:
        return {
            "status": "error",
            "message": f"Customer {customer_id} not found",
            "customer_id": customer_id,
        }

    # Validate terms
    required_keys = {"amount", "term_months", "interest_rate", "purpose"}
    if not required_keys.issubset(terms_object.keys()):
        return {
            "status": "error",
            "message": f"Missing required terms. Expected: {required_keys}",
            "provided_keys": set(terms_object.keys()),
        }

    amount = terms_object.get("amount")
    term_months = terms_object.get("term_months")
    interest_rate = terms_object.get("interest_rate")
    purpose = terms_object.get("purpose")

    if amount <= 0 or term_months <= 0 or interest_rate < 0:
        return {
            "status": "error",
            "message": "Invalid term values: amount and term_months must be positive, interest_rate non-negative",
        }

    doc_id = f"LOANDOC_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    monthly_payment = calculate_monthly_payment(amount, interest_rate, term_months)

    return {
        "status": "success",
        "message": f"Loan documents generated for customer {customer_id}",
        "document_id": doc_id,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "loan_terms": {
            "principal_amount": amount,
            "term_months": term_months,
            "interest_rate_percent": interest_rate,
            "purpose": purpose,
            "monthly_payment": monthly_payment,
            "total_interest": (monthly_payment * term_months) - amount,
        },
        "documents": [
            "promissory_note.pdf",
            "loan_agreement.pdf",
            "disclosure_statement.pdf",
        ],
        "generated_at": datetime.now().isoformat(),
        "next_step": "Customer review and eSignature required",
    }


# --- HELPER FUNCTIONS ---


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
