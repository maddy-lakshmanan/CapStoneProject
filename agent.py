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