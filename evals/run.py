"""Eval harness: an LLM plays each caller persona against the agent in text mode.

TODO (README step 7):
- Load evals/personas/*.yaml
- For each persona: run the conversation without a phone, capture the saved record
- Compare field by field with the persona's expected record
- Print a pass/fail table and the overall pass rate; expose as a pytest test
"""
