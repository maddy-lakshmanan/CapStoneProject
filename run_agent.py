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
