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
