"""Pydantic models for a patient record.

Single source of validation: the REST API and the agent's tools both use these.

TODO (README step 1):
- One field per row in docs/SPEC.md, with every validation rule.
- PatientCreate (all required fields), PatientUpdate (all optional), Patient (with id and timestamps).
- Normalise as you validate: trim whitespace, phone to E.164, email lowercase.
"""
