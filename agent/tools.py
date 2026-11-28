"""Tools the LLM can call. Each validates through core/models.py and calls core/service.py.

TODO (README step 2):
- set_field(name, value): validate one field; on failure return a short reason the agent can say aloud
- lookup_by_phone(phone): offer update instead of creating a duplicate
- save_patient(): only when every required field is valid; return the saved id
- start_over(): clear the state

Guardrail: the agent may only say "you're registered" after save_patient returns success.
"""
