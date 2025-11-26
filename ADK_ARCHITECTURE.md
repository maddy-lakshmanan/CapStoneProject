# Agent Tool Architecture: Google ADK vs MCP

## Current Setup: Google ADK

Your project uses **Google ADK (Agent Development Kit)**, not MCP. Here's how it works:

```
┌─────────────────────────────────────────────────────────────┐
│ agent.py: customer_triage_agent (Google ADK Agent)          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  FunctionTool Wrappers (tools parameter):                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ • FunctionTool(get_account_balance)                  │   │
│  │ • FunctionTool(get_transaction_history)              │   │
│  │ • FunctionTool(get_transaction_details)              │   │
│  │ • FunctionTool(get_customer_profile)                 │   │
│  │ • FunctionTool(get_customer_credit_score)            │   │
│  │ • FunctionTool(get_customer_location_data)           │   │
│  │ • FunctionTool(lock_card)                            │   │
│  │ • FunctionTool(issue_provisional_credit)             │   │
│  │ • FunctionTool(initiate_money_transfer)              │   │
│  │ • FunctionTool(create_loan_documents)                │   │
│  └──────────────────────────────────────────────────────┘   │
│                        ↓ (Agent Runtime)                     │
│                                                               │
└─────────────────────────────────────────────────────────────┘
         ↓ (Agent calls function)
┌─────────────────────────────────────────────────────────────┐
│ tools.py: Actual Tool Implementations                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  DataLoader (CSV Cache)                                      │
│  ├─ load_csv("accounts.csv")                                 │
│  ├─ find_record()                                            │
│  └─ find_records()                                           │
│         ↓ (Reads from disk)                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ data/golden_dataset/                                 │   │
│  │ ├─ customers.csv                                      │   │
│  │ ├─ accounts.csv                                       │   │
│  │ ├─ transactions.csv                                   │   │
│  │ ├─ credit_scores.csv                                  │   │
│  │ ├─ locations.csv                                      │   │
│  │ ├─ cards.csv                                          │   │
│  │ └─ loans.csv                                          │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## How Google ADK Works

### 1. **FunctionTool Wrapper**
```python
from google.adk.tools import FunctionTool
from tools import get_account_balance

# Wraps Python function for use by agent
tool = FunctionTool(get_account_balance)
```

The `FunctionTool` class:
- Inspects function signature (parameters, return types, docstring)
- Registers it with the agent runtime
- Makes it callable via the agent's tool execution engine
- Handles serialization/deserialization of args and responses

### 2. **Agent Execution Flow**

```
Customer Request
        ↓
[customer_triage_agent instruction]
        ↓
Agent LLM (config.worker_model)
        ↓
LLM decides: "I need get_account_balance(ACC1001)"
        ↓
Google ADK Runtime:
  • Finds FunctionTool(get_account_balance)
  • Extracts function reference
  • Calls: get_account_balance("ACC1001")
        ↓
tools.py get_account_balance():
  • Loads CSV via DataLoader
  • Searches for account
  • Returns structured result
        ↓
LLM receives result
        ↓
LLM decides next action
  (gather more data? call sub-agent? take action?)
        ↓
Response to customer
```

### 3. **Sub-Agent Coordination**

```python
sub_agents=[
    fraud_investigator_agent,
    loan_assessor_agent,
]
```

- Agent can **delegate** to sub-agents
- Sub-agents get their own tool sets
- Coordination happens at the LLM level (managed by ADK)
- Results bubble back up to parent agent

## Key Differences: Google ADK vs MCP

| Aspect | Google ADK | MCP |
|--------|-----------|-----|
| **Protocol** | Direct Python function calls | JSON-RPC over stdio/HTTP |
| **Dependencies** | `google-adk` package | `mcp` + protocol support |
| **Tool Registration** | `FunctionTool()` wrapper | MCP server startup |
| **Execution** | Synchronous/async in-process | Remote IPC or network |
| **Setup Complexity** | Simple: import + wrap | Moderate: server, discovery, transport |
| **Use Case** | Internal agent tools | External tool providers |

## Your Current Setup

### ✓ What's Working
- **Agent framework**: Google ADK (`google-adk==1.18.0`)
- **Tool binding**: `FunctionTool()` wrappers in `agent.py`
- **Tool implementations**: Pure Python functions in `tools.py`
- **Data source**: CSV files in `data/golden_dataset/`
- **Sub-agents**: Placeholder imports (need implementation)

### ⚠️ What's Missing
1. **Sub-agent implementations** — `fraud_investigator_agent` and `loan_assessor_agent` don't exist yet
2. **Config module** — `from .config import config` (not in workspace)
3. **MCP integration** — Only needed if you want **external tool providers**

## When to Add MCP?

**Use MCP if you want:**
- Tools hosted by **external servers** (e.g., third-party API providers)
- **Standardized tool discovery** across multiple providers
- **Language-agnostic** tool bindings (Node.js, Python, etc. tools in same agent)
- **Runtime tool registration** (hot-load new tools without restarting)

**Your current setup is fine if:**
- All tools are **Python functions** you own/control
- Tools run in **same process** as agent
- You don't need tool **service discovery**

## Next Steps

To make this fully functional, you need to:

### 1. Create sub-agent implementations
```python
# in sub_agents/__init__.py or sub_agents.py

fraud_investigator_agent = Agent(
    name="fraud_investigator_agent",
    model=config.worker_model,
    description="Investigates fraud indicators and disputed transactions",
    instruction="You are a fraud investigation specialist...",
    tools=[...],
)

loan_assessor_agent = Agent(
    name="loan_assessor_agent",
    model=config.worker_model,
    description="Assesses loan applications and terms",
    instruction="You are a loan assessment specialist...",
    tools=[...],
)
```

### 2. Create config module
```python
# config.py
class Config:
    worker_model = "your-model-name"  # e.g., "gemini-pro"
    # Other config...

config = Config()
```

### 3. (Optional) Add MCP if needed
Only if you have **external tool providers**:
```bash
pip install mcp
```

Then set up MCP servers for external tools.

---

## Summary

**You don't need MCP.** Your setup is correct:
- ✓ Google ADK is the agent framework
- ✓ FunctionTool wraps Python functions
- ✓ CSVs provide data
- ✓ Agent calls tools via ADK runtime

**Missing pieces:**
- Sub-agent implementations
- Config module
- Test runner

Would you like me to:
1. Create the missing sub-agent implementations?
2. Create the config module?
3. Create an end-to-end test that simulates the full agent flow?
