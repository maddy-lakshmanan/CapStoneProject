# Customer Triage Agent (Capstone Project)

A local, developer-friendly reference implementation of a bank-facing customer triage agent. The project demonstrates how an agent can triage customer requests, gather data, detect fraud signals, and (when authorized) perform actions such as locking cards, issuing provisional credit, initiating transfers, and generating loan documents.

The repository provides:
- A modular `tools/` package (10 tools) that reads a golden CSV dataset for testing.
- A `customer_triage_agent` defined in `agent.py` using Google ADK `Agent` + `FunctionTool` wrappers.
- Simple placeholder sub-agents in `sub_agents/` for fraud investigation and loan assessment.
- Tests and a small runner to verify behavior locally.

## Key Features

- Data retrieval tools: account balance, transaction history, transaction details, customer profile, credit score, location history.
- Action tools: lock card, issue provisional credit, initiate money transfer, create loan documents.
- Modular tool implementations (each tool in `tools/*.py`) with a shared `tools/utils.py` for CSV loading and helpers.
- Golden dataset for deterministic testing located at `data/golden_dataset/`.
- Built-in risk detection (transaction flags) and location anomaly detection.
- Simple runner `run_agent.py` to sanity-check imports and a sample tool call.

## Architecture (high-level)

- agent.py: defines `customer_triage_agent` (Google ADK Agent). It registers tools using `FunctionTool(...)` so the LLM runtime can call them.
- tools/: modular Python tool implementations. `tools/__init__.py` exports all tools so the agent can import them conveniently.
- tools/utils.py: shared DataLoader (CSV caching), risk/analytics helpers, amortization math.
- data/golden_dataset/: CSV test data (customers, accounts, transactions, credit scores, locations, cards, loans).
- sub_agents/: placeholder sub-agents (`fraud_investigator_agent`, `loan_assessor_agent`). Replace with full implementations to enable delegation.

Agent → FunctionTool → Python tool (in-process) flow (Google ADK):

```
Customer Message -> Agent (LLM) -> FunctionTool(get_account_balance) -> tools.get_account_balance() -> DataLoader -> CSV
```

You can also expose the same tools as HTTP/gRPC endpoints for MCP-style external tool integration and adapt the agent to call them.

## Installation

This project targets Python 3.9+. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip install -r requirements.txt
```

Notes:
- `requirements.txt` includes `google-adk` which provides the Agent and FunctionTool types used by `agent.py`.
- If you don't have access to a remote LLM, set `config.worker_model` to a placeholder (already set to `local-test-model` in `config.py`) and use the tools locally for testing.

## Run Locally (sanity checks)

1. Verify tools and imports (quick test):

```bash
python3 test_tools_refactored.py
```

2. Run the quick agent loader to ensure the agent imports and a basic tool call succeed:

```bash
python3 run_agent.py
```

Expected output: agent name, sub-agents, exported tools list, and a sample `get_account_balance` result.

3. Import the agent in Python to inspect:

```bash
python3 -c "import agent; print(agent.root_agent.name)"
```

## Running a Full Interactive Agent (optional)

This repository provides the building blocks but does not include an interactive LLM loop or a production runtime. To run an interactive agent you can:

1. Implement or point `config.worker_model` at a supported LLM model (cloud or local).
2. Replace the placeholder sub-agents in `sub_agents/__init__.py` with full Agent definitions and assign appropriate `tools` lists.
3. Implement a simple conversational loop that sends user messages to the agent runtime and lets the ADK/LLM call tools.

If you want, I can scaffold a minimal CLI loop that sends prompts to the agent (simulated LLM) and executes tool calls.

## Testing

- Unit test the tools: `python3 test_tools_refactored.py` (fast, deterministic, uses CSV dataset).
- Optionally run the original test `python3 test_tools.py` (keeps older test harness for reference).

## Security & Operational Guidance (for production)

- Use TLS and mutual-TLS or strong JWT auth for any external tool endpoints.
- Add RBAC and role checks for action tools (locking cards, transfers, provisional credits).
- Require explicit human confirmation for irreversible or money-moving actions.
- Add idempotency keys for transfer/credit endpoints.
- Store audit logs immutably and include actor, timestamp, and reason.

## Files of Interest

- `agent.py` — primary agent definition and tool registration
- `tools/` — modular tool implementations
- `tools/utils.py` — DataLoader and helper functions
- `data/golden_dataset/` — CSV test data
- `sub_agents/__init__.py` — placeholder sub-agents
- `config.py` — runtime configuration for local testing
- `run_agent.py` — simple loader + quick tool example
- `test_tools_refactored.py` — test harness for the modular tools

## Next Steps (suggested)

- Implement full `fraud_investigator_agent` and `loan_assessor_agent` sub-agents.
- Add an interactive agent loop or web front-end for manual QA.
- Optionally scaffold a FastAPI-based tool server and an HTTP adapter so tools can be called over the network (MCP-style).
- Replace CSV DataLoader with a production datastore or API.

---

If you want, I can now:

- Scaffold the interactive CLI or minimal loop that accepts user input and routes to the agent.
- Implement full sub-agents with policy-driven checks and tool lists.
- Scaffold a FastAPI tool server and an ADK HTTP adapter for MCP-style integration.

Which should I do next?