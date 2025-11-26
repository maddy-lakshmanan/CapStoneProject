# Mock Tool Implementations for Customer Triage Agent

This directory contains mock implementations of customer service tools that simulate a real banking system by reading data from golden CSV files.

## Files Overview

### Golden Dataset (`data/golden_dataset/`)
CSV files containing representative customer, account, transaction, and loan data:

- **`customers.csv`** — Customer profiles (4 records)
- **`accounts.csv`** — Bank accounts (5 records including edge cases)
- **`transactions.csv`** — Transaction history (6 records with fraud indicators)
- **`credit_scores.csv`** — Customer credit scores
- **`locations.csv`** — Geolocation data with travel anomalies
- **`cards.csv`** — Payment cards (debit, credit, locked)
- **`loans.csv`** — Loan records (pending, approved, rejected, funded)

### Implementation Files

#### `tools.py` (Main Implementation)
Contains all 10 tool functions and supporting utilities:

**Data Retrieval Tools:**
- `get_account_balance(account_id)` — Returns current balance and account status
- `get_transaction_history(account_id, days=30)` — Returns transactions from last N days
- `get_transaction_details(transaction_id)` — Returns full transaction details with risk flags
- `get_customer_profile(customer_id)` — Returns customer contact and demographic info
- `get_customer_credit_score(customer_id)` — Returns credit score with category (Excellent/Good/Fair/Poor/Very Poor)
- `get_customer_location_data(customer_id, timestamp=None)` — Returns location history with anomaly detection

**Action Tools:**
- `lock_card(card_id, reason)` — Locks a card for fraud prevention
- `issue_provisional_credit(account_id, amount)` — Issues dispute credit (pending investigation)
- `initiate_money_transfer(from_account, to_account, amount)` — Initiates account-to-account transfer
- `create_loan_documents(customer_id, terms_object)` — Generates loan documents with amortization

#### `test_tools.py` (Test Suite)
Comprehensive test script that exercises all 10 tools, verifies correct responses, and tests error handling.

## Quick Start

### Run Tests
```bash
python3 test_tools.py
```

This runs all 10 tools, error cases, and prints detailed output showing success/failure.

### Use Tools in Your Code
```python
from tools import (
    get_account_balance,
    get_transaction_history,
    get_customer_profile,
    lock_card,
    issue_provisional_credit,
    create_loan_documents,
)

# Data retrieval
balance_info = get_account_balance("ACC1001")
print(f"Balance: ${balance_info['balance']}")

# Fraud mitigation
lock_result = lock_card("CARD0001", "Suspected fraud")
print(f"Card locked: {lock_result['new_status']}")

# Dispute resolution
credit_result = issue_provisional_credit("ACC1001", 500.00)
print(f"Credit ID: {credit_result['credit_id']}")
```

## Data Features

### Fraud Testing Scenarios
The golden dataset includes realistic fraud signals:
- **Pending transaction** (TXN0006): `$500 from Unknown merchant`
- **High-value transaction** (TXN0004): `$99,999.99 to private seller`
- **Failed transaction** (TXN0003): Declined $1,200 payment
- **Location anomaly** (CUST001): Activity in two cities within 18 hours

### Edge Cases
- **Low balance account** (ACC2001): $45.20 (tests insufficient funds)
- **Closed account** (ACC4001): Tests inactive account validation
- **Locked card** (CARD0005): Tests idempotent card locking
- **Subprime credit** (CUST002): 580 credit score (high-risk customer)
- **Pending loan** (LOAN0002): Not yet funded (tests loan workflow)

## Tool Behavior

### Data Retrieval
All retrieval tools return structured JSON with:
- `status`: "success" or "error"
- Requested data fields
- Metadata (counts, timestamps, categories)
- Anomaly detection flags (for locations, transactions)

### Actions
Action tools return:
- `status`: "success", "error", or "warning"
- `message`: Human-readable summary
- Operation-specific fields (IDs, new balances, etc.)
- Detailed audit trail (who, what, when)

### Error Handling
Tools gracefully handle:
- Missing records → error response with message
- Insufficient funds → error with available/requested amounts
- Invalid input → validation error
- Status conflicts → warning (e.g., card already locked)

## Risk Detection

### Transaction Risk Flags
Automatically identified:
- `PENDING_TRANSACTION` — Not yet settled
- `UNKNOWN_MERCHANT` — Unrecognized recipient
- `HIGH_VALUE_TRANSACTION` — >$10,000
- `LARGE_DEBIT` — Debit >$5,000

### Location Anomalies
Detected by:
- Impossible travel (different cities within 2 hours)
- Unusual geographic patterns

### Credit Score Categories
- **750+**: Excellent
- **700-749**: Good
- **650-699**: Fair
- **600-649**: Poor
- **<600**: Very Poor

## Loan Amortization

`create_loan_documents()` calculates exact monthly payments using standard amortization:
- Formula: Principal × (rate × (1+rate)^months) / ((1+rate)^months - 1)
- Supports 0% APR edge case
- Generates full term breakdown

Example: $25,000 at 4.5% for 60 months = $466.08/month

## Integration with Agent

The tools are designed to be called by your customer triage agent:

```python
# In agent.py, tools are wrapped with FunctionTool:
from google.adk.tools import FunctionTool
from tools import (
    get_account_balance,
    lock_card,
    issue_provisional_credit,
    # ... all tools
)

tools=[
    FunctionTool(get_account_balance),
    FunctionTool(lock_card),
    # ... etc
]
```

The agent can then:
1. **Triage** customer requests
2. **Gather data** via retrieval tools
3. **Detect fraud** using risk flags and anomalies
4. **Take action** via action tools (with confirmation)
5. **Document** everything in audit trail

## Notes

- **CSV Caching**: DataLoader caches CSV files in memory on first load for performance
- **Timezone Handling**: All timestamps are UTC; location queries use 7-day lookback
- **Simulation vs. Real**: These are mocks; real implementation would use database/API
- **Thread Safety**: Add locks if using in concurrent environments
- **Audit Trail**: All operations include timestamps for compliance logging

## Next Steps

1. **Integrate with agent.py** — Ensure FunctionTool wrappers are configured
2. **Add sub-agent implementations** — fraud_investigator_agent, loan_assessor_agent
3. **Add authorization checks** — Require confirmation before card locks, credits, transfers
4. **Expand golden dataset** — Add more edge cases, negative cases, happy paths
5. **Wire to real backend** — Replace CSV reads with actual database/API calls

---

**Test Status**: ✓ All 10 tools passing | ✓ Error handling validated | ✓ Edge cases covered
