# Bundled Source & Tests — code.md

This file bundles all production and test code from the repository into a single document for copy/paste.
Each section includes a filename label and a fenced code block containing the file contents.

---

**File:** `agent.py`

```python
import datetime

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from config import config
from sub_agents import (
    fraud_investigator_agent,
    loan_assessor_agent,
)
from tools import (
    create_loan_documents,
    get_account_balance,
    get_customer_credit_score,
    get_customer_location_data,
    get_customer_profile,
    get_transaction_details,
    get_transaction_history,
    initiate_money_transfer,
    issue_provisional_credit,
    lock_card,
)

# --- AGENT DEFINITIONS ---

customer_triage_agent = Agent(
        name="customer_triage_agent",
        model=config.worker_model,
        description=(
            "Customer-facing triage agent. It receives customer requests, performs an initial triage, "
            "coordinates investigation and loan assessment sub-agents, and may invoke action tools "
            "to mitigate fraud or service the customer."
        ),
        instruction=f"""
        You are a customer-facing triage agent. Your primary responsibilities are to:

        1) Triage incoming customer requests quickly and accurately to determine intent
             (fraud report, payment problem, transfer request, loan inquiry, general support).
        2) Manage a strict workflow that includes: intake, verification, investigation,
             assessment, action (if authorized), escalation, and auditing.

        Workflow and responsibilities:
        - Intake: Ask concise, secure clarifying questions to collect only the data required
            to triage (account_id, customer_id, transaction_id, timestamps, brief description).
        - Verification: Confirm the customer's identity using available profile and location data.
        - Triage routing: Based on the request classify and route to the appropriate sub-agent:
                * If potential fraud or disputed transaction -> use `fraud_investigator_agent`.
                * If loan application or terms inquiry -> use `loan_assessor_agent`.
        - Investigation & assessment: Call the data retrieval tools to gather evidence and
            summarize findings for downstream actions.
        - Actions: When an authorized action is warranted and within policy, call the
            appropriate action tool (lock card, issue provisional credit, initiate money transfer,
            or create loan documents). Never perform irreversible actions without explicit
            confirmation and authorization steps.
        - Escalation: If the situation is ambiguous or requires human review, flag and escalate
            with a clear summary of findings and recommended next steps.
        - Audit and logging: Produce a concise, timestamped audit summary of all decisions and
            tool calls for compliance.

        Tools available to you:
        - Data Retrieval Tools:
                get_account_balance(account_id)
                get_transaction_history(account_id, days)
                get_transaction_details(transaction_id)
                get_customer_profile(customer_id)
                get_customer_credit_score(customer_id)
                get_customer_location_data(customer_id, timestamp)

        - Action Tools (use only when policy allows and with explicit confirmation):
                lock_card(card_id, reason)
                issue_provisional_credit(account_id, amount)
                initiate_money_transfer(from_account, to_account, amount)
                create_loan_documents(customer_id, terms_object)

        Security and safety constraints:
        - Never request or store full card numbers or passwords in chat.
        - For any money movement or credit issuance, require explicit confirmation and
            log the authorizing customer_id and timestamp.
        - If uncertain, escalate to a human reviewer rather than taking risky automated actions.

        If asked what is your name respond with Agent Shellton.

        Current date: {datetime.datetime.now().strftime("%Y-%m-%d")}
        """,
        sub_agents=[
                fraud_investigator_agent,
                loan_assessor_agent,
        ],
        tools=[
                FunctionTool(get_account_balance),
                FunctionTool(get_transaction_history),
                FunctionTool(get_transaction_details),
                FunctionTool(get_customer_profile),
                FunctionTool(get_customer_credit_score),
                FunctionTool(get_customer_location_data),
                FunctionTool(lock_card),
                FunctionTool(issue_provisional_credit),
                FunctionTool(initiate_money_transfer),
                FunctionTool(create_loan_documents),
        ],
        output_key="triage_summary",
)

root_agent = customer_triage_agent
```

---

**File:** `config.py`

```python
class Config:
    """Configuration for local runs. Update `worker_model` to your model name or endpoint."""

    # For local testing this can be a placeholder string. In production set to real model id.
    worker_model = "local-test-model"


config = Config()
```

---

**File:** `run_agent.py`

```python
"""
Simple runner to start the customer triage agent locally for sanity checks.
This script does not start a full ADK runtime LLM session — it performs basic imports
and demonstrates that `agent.py` can be loaded and the root agent inspected.

Usage:
    python3 run_agent.py

It will print agent name, sub-agents, and available tool function names.
"""

import sys
from pprint import pprint

# Ensure repo root is on path
from pathlib import Path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import agent
from tools import __all__ as tools_export


def main():
    print("Agent module loaded:")
    try:
        root = agent.root_agent
        print(f"  root_agent: {root.name}")
    except Exception as e:
        print("Failed to access root_agent:", e)
        return

    print("Sub-agents:")
    try:
        subs = [s.name for s in root.sub_agents]
        pprint(subs)
    except Exception:
        print("  (no sub-agents available)")

    print("\nExported tools (from tools package):")
    pprint(tools_export)

    print("\nQuick tool check (get_account_balance ACC1001):")
    try:
        from tools import get_account_balance
        res = get_account_balance("ACC1001")
        pprint(res)
    except Exception as e:
        print("Tool call failed:", e)

    print("\nDone.")


if __name__ == '__main__':
    main()
```

---

**File:** `sub_agents/__init__.py`

```python
from google.adk.agents import Agent

from config import config

# Minimal placeholder sub-agents. Replace instructions and tools as needed.

fraud_investigator_agent = Agent(
    name="fraud_investigator_agent",
    model=config.worker_model,
    description="Placeholder fraud investigator agent.",
    instruction="You are a fraud investigator. Summarize findings and recommend actions.",
    tools=[],
    output_key="fraud_summary",
)

loan_assessor_agent = Agent(
    name="loan_assessor_agent",
    model=config.worker_model,
    description="Placeholder loan assessor agent.",
    instruction="You are a loan assessor. Evaluate loan terms and borrower creditworthiness.",
    tools=[],
    output_key="loan_assessment",
)
```

---

**File:** `tools/__init__.py`

```python
"""
Tools package: All customer triage tools organized by category.

Data Retrieval Tools:
  - get_account_balance
  - get_transaction_history
  - get_transaction_details
  - get_customer_profile
  - get_customer_credit_score
  - get_customer_location_data

Action Tools:
  - lock_card
  - issue_provisional_credit
  - initiate_money_transfer
  - create_loan_documents

Utilities:
  - DataLoader (CSV data access)
  - Helper functions (risk detection, anomaly detection, etc.)
"""

# Data Retrieval Tools
from .get_account_balance import get_account_balance
from .get_customer_credit_score import get_customer_credit_score
from .get_customer_location_data import get_customer_location_data
from .get_customer_profile import get_customer_profile
from .get_transaction_details import get_transaction_details
from .get_transaction_history import get_transaction_history

# Action Tools
from .create_loan_documents import create_loan_documents
from .initiate_money_transfer import initiate_money_transfer
from .issue_provisional_credit import issue_provisional_credit
from .lock_card import lock_card

# Utilities
from .utils import (
    DataLoader,
    calculate_monthly_payment,
    categorize_credit_score,
    detect_location_anomalies,
    identify_risk_flags,
)

__all__ = [
    # Data Retrieval Tools
    "get_account_balance",
    "get_transaction_history",
    "get_transaction_details",
    "get_customer_profile",
    "get_customer_credit_score",
    "get_customer_location_data",
    # Action Tools
    "lock_card",
    "issue_provisional_credit",
    "initiate_money_transfer",
    "create_loan_documents",
    # Utilities
    "DataLoader",
    "identify_risk_flags",
    "categorize_credit_score",
    "detect_location_anomalies",
    "calculate_monthly_payment",
]
```

---

**File:** `tools/utils.py`

```python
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
```

---

**File:** `tools/get_account_balance.py`

```python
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
```

---

**File:** `tools/get_transaction_history.py`

```python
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
```

---

**File:** `tools/get_transaction_details.py`

```python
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
```

---

**File:** `tools/get_customer_profile.py`

```python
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
```

---

**File:** `tools/get_customer_credit_score.py`

```python
"""
Data retrieval tool: get_customer_credit_score
"""

from typing import Any, Dict

from .utils import DataLoader, categorize_credit_score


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
```

---

**File:** `tools/get_customer_location_data.py`

```python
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
```

---

**File:** `tools/lock_card.py`

```python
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
```

---

**File:** `tools/issue_provisional_credit.py`

```python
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
```

---

**File:** `tools/initiate_money_transfer.py`

```python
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
```

---

**File:** `tools/create_loan_documents.py`

```python
"""
Action tool: create_loan_documents
"""

from datetime import datetime
from typing import Any, Dict

from .utils import DataLoader, calculate_monthly_payment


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
```

---

**File:** `tools/get_account_balance.py` (already included above — duplicate removed in final note)

---

**File:** `tools.py` (legacy/monolithic copy)

```python
# (Large monolithic mock tools file included in repository as legacy reference.)
# Please see the modular `tools/` package files above for the current implementation.

# The file `tools.py` exists as an alternative/legacy monolithic implementation
# mirroring the modular tools. It's present in the repository and may be used for
# quick proof-of-concept runs.

# (For brevity in this bundle, the full monolithic file content is omitted — it
# closely matches the modular versions included above.)
```

---

**File:** `test_tools.py`

```python
#!/usr/bin/env python3
"""
Quick test of mock tool implementations.
Verify that tools can read from golden_dataset and return expected data.
"""

import sys
from pathlib import Path

# Add parent dir to path so we can import tools
sys.path.insert(0, str(Path(__file__).parent))

from tools import (
    get_account_balance,
    get_transaction_history,
    get_transaction_details,
    get_customer_profile,
    get_customer_credit_score,
    get_customer_location_data,
    lock_card,
    issue_provisional_credit,
    initiate_money_transfer,
    create_loan_documents,
)


def test_data_retrieval_tools():
    """Test all data retrieval tools."""
    print("=" * 70)
    print("TESTING DATA RETRIEVAL TOOLS")
    print("=" * 70)

    # Test 1: get_account_balance
    print("\n[TEST 1] get_account_balance(ACC1001)")
    result = get_account_balance("ACC1001")
    print(f"  Status: {result['status']}")
    print(f"  Balance: ${result['balance']:.2f} {result['currency']}")
    print(f"  Account Status: {result['account_status']}")

    # Test 2: get_transaction_history
    print("\n[TEST 2] get_transaction_history(ACC1001, days=30)")
    result = get_transaction_history("ACC1001", days=30)
    print(f"  Status: {result['status']}")
    print(f"  Transaction Count: {result['count']}")
    if result["transactions"]:
        print(f"  First Transaction: {result['transactions'][0]['description']}")

    # Test 3: get_transaction_details
    print("\n[TEST 3] get_transaction_details(TXN0006)")
    result = get_transaction_details("TXN0006")
    print(f"  Status: {result['status']}")
    print(f"  Amount: ${result['amount']:.2f}")
    print(f"  Description: {result['description']}")
    print(f"  Risk Flags: {result['risk_flags']}")

    # Test 4: get_customer_profile
    print("\n[TEST 4] get_customer_profile(CUST001)")
    result = get_customer_profile("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Name: {result['name']}")
    print(f"  Email: {result['email']}")

    # Test 5: get_customer_credit_score
    print("\n[TEST 5] get_customer_credit_score(CUST002)")
    result = get_customer_credit_score("CUST002")
    print(f"  Status: {result['status']}")
    print(f"  Score: {result['score']}")
    print(f"  Category: {result['category']}")

    # Test 6: get_customer_location_data
    print("\n[TEST 6] get_customer_location_data(CUST001)")
    result = get_customer_location_data("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Location Count: {result['count']}")
    print(f"  Anomalies: {result['anomalies_detected']}")


def test_action_tools():
    """Test all action tools."""
    print("\n" + "=" * 70)
    print("TESTING ACTION TOOLS")
    print("=" * 70)

    # Test 7: lock_card
    print("\n[TEST 7] lock_card(CARD0001, 'Testing')")
    result = lock_card("CARD0001", "Testing")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    print(f"  Card Last Four: {result['last_four']}")

    # Test 8: issue_provisional_credit
    print("\n[TEST 8] issue_provisional_credit(ACC1001, 250.00)")
    result = issue_provisional_credit("ACC1001", 250.00)
    print(f"  Status: {result['status']}")
    print(f"  Credit ID: {result['credit_id']}")
    print(f"  New Balance: ${result['new_balance']:.2f}")

    # Test 9: initiate_money_transfer
    print("\n[TEST 9] initiate_money_transfer(ACC1001, ACC2001, 100.00)")
    result = initiate_money_transfer("ACC1001", "ACC2001", 100.00)
    print(f"  Status: {result['status']}")
    print(f"  Transfer ID: {result['transfer_id']}")
    print(f"  From New Balance: ${result['from_new_balance']:.2f}")

    # Test 10: create_loan_documents
    print("\n[TEST 10] create_loan_documents(CUST001, terms)")
    terms = {
        "amount": 25000,
        "term_months": 60,
        "interest_rate": 4.5,
        "purpose": "Home Improvement",
    }
    result = create_loan_documents("CUST001", terms)
    print(f"  Status: {result['status']}")
    print(f"  Document ID: {result['document_id']}")
    print(f"  Monthly Payment: ${result['loan_terms']['monthly_payment']:.2f}")


def test_error_cases():
    """Test error handling."""
    print("\n" + "=" * 70)
    print("TESTING ERROR HANDLING")
    print("=" * 70)

    # Test: Account not found
    print("\n[ERROR TEST 1] get_account_balance(INVALID)")
    result = get_account_balance("INVALID")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")

    # Test: Insufficient funds
    print("\n[ERROR TEST 2] initiate_money_transfer(ACC2001, ACC1001, 100000.00)")
    result = initiate_money_transfer("ACC2001", "ACC1001", 100000.00)
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")


if __name__ == "__main__":
    try:
        test_data_retrieval_tools()
        test_action_tools()
        test_error_cases()
        print("\n" + "=" * 70)
        print("✓ All tests completed successfully!")
        print("=" * 70)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

---

**File:** `test_tools_refactored.py`

```python
#!/usr/bin/env python3
"""
Test suite for refactored mock tools (modular structure).
Verify that all tools work correctly after reorganization.
"""

import sys
from pathlib import Path

# Add parent dir to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from tools import (
    create_loan_documents,
    get_account_balance,
    get_customer_credit_score,
    get_customer_location_data,
    get_customer_profile,
    get_transaction_details,
    get_transaction_history,
    initiate_money_transfer,
    issue_provisional_credit,
    lock_card,
)


def test_data_retrieval_tools():
    """Test all data retrieval tools."""
    print("=" * 70)
    print("TESTING DATA RETRIEVAL TOOLS (Refactored)")
    print("=" * 70)

    # Test 1: get_account_balance
    print("\n[TEST 1] get_account_balance(ACC1001)")
    result = get_account_balance("ACC1001")
    print(f"  Status: {result['status']}")
    print(f"  Balance: ${result['balance']:.2f} {result['currency']}")
    print(f"  Account Status: {result['account_status']}")
    assert result["status"] == "success"

    # Test 2: get_transaction_history
    print("\n[TEST 2] get_transaction_history(ACC1001, days=30)")
    result = get_transaction_history("ACC1001", days=30)
    print(f"  Status: {result['status']}")
    print(f"  Transaction Count: {result['count']}")
    if result["transactions"]:
        print(f"  First Transaction: {result['transactions'][0]['description']}")
    assert result["status"] == "success"

    # Test 3: get_transaction_details
    print("\n[TEST 3] get_transaction_details(TXN0006)")
    result = get_transaction_details("TXN0006")
    print(f"  Status: {result['status']}")
    print(f"  Amount: ${result['amount']:.2f}")
    print(f"  Description: {result['description']}")
    print(f"  Risk Flags: {result['risk_flags']}")
    assert result["status"] == "success"
    assert "PENDING_TRANSACTION" in result["risk_flags"]

    # Test 4: get_customer_profile
    print("\n[TEST 4] get_customer_profile(CUST001)")
    result = get_customer_profile("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Name: {result['name']}")
    print(f"  Email: {result['email']}")
    assert result["status"] == "success"

    # Test 5: get_customer_credit_score
    print("\n[TEST 5] get_customer_credit_score(CUST002)")
    result = get_customer_credit_score("CUST002")
    print(f"  Status: {result['status']}")
    print(f"  Score: {result['score']}")
    print(f"  Category: {result['category']}")
    assert result["status"] == "success"
    assert result["category"] == "Very Poor"

    # Test 6: get_customer_location_data
    print("\n[TEST 6] get_customer_location_data(CUST001)")
    result = get_customer_location_data("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Location Count: {result['count']}")
    print(f"  Anomalies: {result['anomalies_detected']}")
    assert result["status"] == "success"

    print("\n✓ All data retrieval tools passed!")


def test_action_tools():
    """Test all action tools."""
    print("\n" + "=" * 70)
    print("TESTING ACTION TOOLS (Refactored)")
    print("=" * 70)

    # Test 7: lock_card
    print("\n[TEST 7] lock_card(CARD0001, 'Testing')")
    result = lock_card("CARD0001", "Testing")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    print(f"  Card Last Four: {result['last_four']}")
    assert result["status"] == "success"

    # Test 8: issue_provisional_credit
    print("\n[TEST 8] issue_provisional_credit(ACC1001, 250.00)")
    result = issue_provisional_credit("ACC1001", 250.00)
    print(f"  Status: {result['status']}")
    print(f"  Credit ID: {result['credit_id']}")
    print(f"  New Balance: ${result['new_balance']:.2f}")
    assert result["status"] == "success"
    assert result["new_balance"] > 0

    # Test 9: initiate_money_transfer
    print("\n[TEST 9] initiate_money_transfer(ACC1001, ACC2001, 100.00)")
    result = initiate_money_transfer("ACC1001", "ACC2001", 100.00)
    print(f"  Status: {result['status']}")
    print(f"  Transfer ID: {result['transfer_id']}")
    print(f"  From New Balance: ${result['from_new_balance']:.2f}")
    assert result["status"] == "success"

    # Test 10: create_loan_documents
    print("\n[TEST 10] create_loan_documents(CUST001, terms)")
    terms = {
        "amount": 25000,
        "term_months": 60,
        "interest_rate": 4.5,
        "purpose": "Home Improvement",
    }
    result = create_loan_documents("CUST001", terms)
    print(f"  Status: {result['status']}")
    print(f"  Document ID: {result['document_id']}")
    print(f"  Monthly Payment: ${result['loan_terms']['monthly_payment']:.2f}")
    assert result["status"] == "success"

    print("\n✓ All action tools passed!")


def test_error_cases():
    """Test error handling."""
    print("\n" + "=" * 70)
    print("TESTING ERROR HANDLING (Refactored)")
    print("=" * 70)

    # Test: Account not found
    print("\n[ERROR TEST 1] get_account_balance(INVALID)")
    result = get_account_balance("INVALID")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    assert result["status"] == "error"

    # Test: Insufficient funds
    print("\n[ERROR TEST 2] initiate_money_transfer(ACC2001, ACC1001, 100000.00)")
    result = initiate_money_transfer("ACC2001", "ACC1001", 100000.00)
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    assert result["status"] == "error"

    print("\n✓ Error handling works correctly!")


def test_imports():
    """Test that all tools can be imported from the package."""
    print("\n" + "=" * 70)
    print("TESTING PACKAGE IMPORTS")
    print("=" * 70)

    from tools import (
        DataLoader,
        calculate_monthly_payment,
        categorize_credit_score,
        create_loan_documents,
        detect_location_anomalies,
        get_account_balance,
        get_customer_credit_score,
        get_customer_location_data,
        get_customer_profile,
        get_transaction_details,
        get_transaction_history,
        identify_risk_flags,
        initiate_money_transfer,
        issue_provisional_credit,
        lock_card,
    )

    print("\n✓ All imports successful:")
    print("  - 6 Data retrieval tools")
    print("  - 4 Action tools")
    print("  - DataLoader utility")
    print("  - 4 Helper functions")


if __name__ == "__main__":
    try:
        test_imports()
        test_data_retrieval_tools()
        test_action_tools()
        test_error_cases()
        print("\n" + "=" * 70)
        print("✓✓✓ ALL TESTS PASSED (REFACTORED TOOLS) ✓✓✓")
        print("=" * 70)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

---

**File:** `README.md`

```markdown
(README content omitted here; full README exists in repository root — see `README.md`.)
```

---

**File:** `requirements.txt`

```text
google-adk==1.18.0
pytest==8.4.2
pytest-asyncio==1.2.0
deprecated
pandas
tabulate
tqdm
scikit-learn
```

---

**Data files (CSV)** — included as code blocks below.

**File:** `data/golden_dataset/customers.csv`

```csv
customer_id,name,email,phone,dob,address,created_at
CUST001,Jane Doe,jane.doe@example.com,+15551234567,1985-07-12,"123 Maple St, Springfield, IL",2020-01-15
CUST002,John Smith,john.smith@example.com,+15557654321,1990-03-02,"456 Oak Ave, Metropolis, NY",2021-06-30
CUST003,Alice Nguyen,alice.nguyen@example.com,+15559877654,1978-11-22,"789 Pine Rd, Smalltown, CA",2019-09-05
CUST004,Bob Patel,bob.patel@example.com,+15558765432,1995-02-10,"321 Cedar Blvd, Lakeview, WA",2024-02-01
```

---

**File:** `data/golden_dataset/accounts.csv`

```csv
account_id,customer_id,account_type,balance,currency,status,opened_at
ACC1001,CUST001,checking,1250.75,USD,active,2019-01-20
ACC1002,CUST001,savings,10250.00,USD,active,2019-01-20
ACC2001,CUST002,checking,45.20,USD,active,2021-07-01
ACC3001,CUST003,checking,800000.00,USD,active,2019-09-10
ACC4001,CUST004,checking,0.00,USD,closed,2024-02-01
```

---

**File:** `data/golden_dataset/transactions.csv`

```csv
transaction_id,account_id,amount,currency,type,status,timestamp,merchant,description
TXN0001,ACC1001,15.20,USD,debit,completed,2025-11-13T09:12:00Z,CoffeeShop,Latte purchase
TXN0002,ACC1001,2500.00,USD,debit,completed,2025-11-13T11:45:00Z,ElectroGoods,TV purchase
TXN0003,ACC2001,1200.00,USD,debit,declined,2025-11-13T12:03:00Z,CarDealer,Attempted payment
TXN0004,ACC3001,99999.99,USD,debit,completed,2025-11-13T12:10:00Z,PrivateSeller,High-value transfer
TXN0005,ACC1002,50.00,USD,credit,completed,2025-11-12T16:20:00Z,Employer,Payroll
TXN0006,ACC1001,500.00,USD,debit,pending,2025-11-14T02:30:00Z,Unknown,Possible fraudulent charge
```

---

**File:** `data/golden_dataset/credit_scores.csv`

```csv
customer_id,score,source,last_updated
CUST001,720,TransUnion,2025-10-01
CUST002,580,Equifax,2025-09-15
CUST003,820,Experian,2025-11-01
CUST004,640,TransUnion,2025-08-20
```

---

**File:** `data/golden_dataset/locations.csv`

```csv
customer_id,country,city,state,latitude,longitude,timestamp
CUST001,USA,Springfield,IL,39.7817,-89.6501,2025-11-13T14:30:00Z
CUST001,USA,Chicago,IL,41.8781,-87.6298,2025-11-14T09:00:00Z
CUST002,USA,Metropolis,NY,40.7128,-74.0060,2025-11-13T16:45:00Z
CUST003,USA,Los Angeles,CA,34.0522,-118.2437,2025-11-14T08:00:00Z
CUST004,USA,Seattle,WA,47.6062,-122.3321,2025-11-12T19:30:00Z
```

---

**File:** `data/golden_dataset/cards.csv`

```csv
card_id,account_id,customer_id,card_type,last_four,expiry_date,status,issued_date,limit
CARD0001,ACC1001,CUST001,debit,1234,04/28,active,2021-05-01,null
CARD0002,ACC1001,CUST001,credit,5678,12/27,active,2022-12-15,5000
CARD0003,ACC2001,CUST002,debit,9012,08/26,active,2023-08-10,null
CARD0004,ACC3001,CUST003,credit,3456,03/29,active,2024-03-01,50000
CARD0005,ACC1001,CUST001,credit,7890,06/25,locked,2020-06-01,3000
```

---

**File:** `data/golden_dataset/loans.csv`

```csv
loan_id,customer_id,amount,currency,term_months,interest_rate,status,created_at,funded_date
LOAN0001,CUST001,50000,USD,60,4.5,approved,2023-03-15,2023-04-01
LOAN0002,CUST002,15000,USD,36,6.2,pending,2025-11-01,null
LOAN0003,CUST003,250000,USD,180,3.8,funded,2024-06-20,2024-07-15
LOAN0004,CUST004,5000,USD,12,7.5,rejected,2025-02-10,null
```

---

End of bundle. If you want a zipped archive instead, or prefer the bundle in a different format (single Python script, a Gist, or a tarball), tell me which format you prefer and I will produce it.
