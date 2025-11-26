# Refactored Tools Package Structure

## Overview

The `tools/` package has been refactored from a monolithic `tools.py` file into a modular structure with individual tool modules for better organization, maintainability, and scalability.

## Directory Structure

```
tools/
├── __init__.py                           # Package exports
├── utils.py                              # Shared utilities (DataLoader, helpers)
├── get_account_balance.py                # Data retrieval tool
├── get_transaction_history.py            # Data retrieval tool
├── get_transaction_details.py            # Data retrieval tool
├── get_customer_profile.py               # Data retrieval tool
├── get_customer_credit_score.py          # Data retrieval tool
├── get_customer_location_data.py         # Data retrieval tool
├── lock_card.py                          # Action tool
├── issue_provisional_credit.py           # Action tool
├── initiate_money_transfer.py            # Action tool
└── create_loan_documents.py              # Action tool
```

## Benefits of Modular Structure

✅ **Single Responsibility** — Each tool module has one clear purpose  
✅ **Easier Testing** — Test individual tools in isolation  
✅ **Better Reusability** — Import only what you need  
✅ **Cleaner Dependencies** — Circular imports avoided  
✅ **Team Development** — Multiple developers can work on different tools  
✅ **Easier Maintenance** — Locate and fix issues quickly  
✅ **Better Version Control** — Smaller diffs, easier merges  

## Module Details

### `utils.py` — Shared Utilities

Core classes and helper functions used by all tools:

**Classes:**
- `DataLoader` — Loads and caches CSV data from golden_dataset

**Functions:**
- `identify_risk_flags(transaction)` — Detects fraud risk indicators
- `categorize_credit_score(score)` — Maps score to category (Excellent/Good/Fair/Poor/Very Poor)
- `detect_location_anomalies(locations)` — Detects impossible travel patterns
- `calculate_monthly_payment(principal, annual_rate, months)` — Amortization calculation

### Data Retrieval Tools

| Module | Function | Returns |
|--------|----------|---------|
| `get_account_balance.py` | `get_account_balance(account_id)` | Account balance, type, status |
| `get_transaction_history.py` | `get_transaction_history(account_id, days)` | List of recent transactions |
| `get_transaction_details.py` | `get_transaction_details(transaction_id)` | Full transaction details + risk flags |
| `get_customer_profile.py` | `get_customer_profile(customer_id)` | Customer profile (name, email, etc.) |
| `get_customer_credit_score.py` | `get_customer_credit_score(customer_id)` | Credit score + category |
| `get_customer_location_data.py` | `get_customer_location_data(customer_id, timestamp)` | Location history + anomalies |

### Action Tools

| Module | Function | Effect |
|--------|----------|--------|
| `lock_card.py` | `lock_card(card_id, reason)` | Locks a payment card |
| `issue_provisional_credit.py` | `issue_provisional_credit(account_id, amount)` | Issues dispute credit |
| `initiate_money_transfer.py` | `initiate_money_transfer(from_acc, to_acc, amount)` | Initiates fund transfer |
| `create_loan_documents.py` | `create_loan_documents(customer_id, terms)` | Generates loan documents |

## Importing Tools

### Import Everything from Package

```python
from tools import (
    # Data retrieval
    get_account_balance,
    get_transaction_history,
    get_transaction_details,
    get_customer_profile,
    get_customer_credit_score,
    get_customer_location_data,
    # Actions
    lock_card,
    issue_provisional_credit,
    initiate_money_transfer,
    create_loan_documents,
)
```

### Import Utilities

```python
from tools import (
    DataLoader,
    identify_risk_flags,
    categorize_credit_score,
    detect_location_anomalies,
    calculate_monthly_payment,
)
```

### Import from Specific Modules

```python
from tools.get_account_balance import get_account_balance
from tools.utils import DataLoader
from tools.lock_card import lock_card
```

### Use in Agent Framework (agent.py)

```python
from google.adk.tools import FunctionTool
from tools import (
    get_account_balance,
    lock_card,
    # ... all 10 tools
)

tools = [
    FunctionTool(get_account_balance),
    FunctionTool(lock_card),
    # ... etc
]
```

## Adding New Tools

To add a new tool to the package:

### 1. Create Tool Module

Create `tools/my_new_tool.py`:

```python
"""
Action/Data Retrieval tool: my_new_tool
"""

from typing import Any, Dict
from .utils import DataLoader

def my_new_tool(parameter_id: str) -> Dict[str, Any]:
    """
    Tool description.
    
    Args:
        parameter_id: Description
    
    Returns:
        dict with result
    """
    record = DataLoader.find_record("data_source.csv", "id_field", parameter_id)
    
    if not record:
        return {
            "status": "error",
            "message": f"Record {parameter_id} not found",
        }
    
    return {
        "status": "success",
        # ... tool-specific fields
    }
```

### 2. Export from Package

Update `tools/__init__.py`:

```python
from .my_new_tool import my_new_tool

__all__ = [
    # ... existing tools ...
    "my_new_tool",
]
```

### 3. Test the Tool

```python
from tools import my_new_tool

result = my_new_tool("PARAM123")
print(result)
```

## Testing

Run the complete test suite:

```bash
python3 test_tools_refactored.py
```

This tests:
- ✓ All 10 tools work correctly
- ✓ Package imports are functional
- ✓ Error handling is robust
- ✓ Data loading from CSVs works

## Migration Notes

**Old Structure (Before):**
```
tools.py (500+ lines)
```

**New Structure (After):**
```
tools/
├── __init__.py (50 lines)
├── utils.py (120 lines)
├── get_*.py (6 files, ~40 lines each)
└── *.py (4 action tools, ~45 lines each)
```

All functionality is preserved. The refactoring is backward-compatible via the `tools/__init__.py` exports.

## Performance

- **CSV Caching** — DataLoader caches on first load (same as before)
- **Memory** — No increase (same classes/functions, just organized differently)
- **Import Speed** — Slightly faster (lazily load only needed modules)

## Future Enhancements

- Add database backend (replace CSV)
- Add caching layer (Redis/Memcached)
- Add async tool support
- Add tool metrics/tracing
- Add tool versioning
- Add tool access control

---

**Status**: ✓ Refactoring complete | ✓ All tests passing | ✓ Agent.py updated | ✓ Backwards compatible
