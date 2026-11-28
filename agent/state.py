"""Conversation state: the record being collected during one call.

The LLM never holds the record in its memory. It reads and changes this object only through tools.

TODO (README step 2):
- fields: dict of field -> value, plus which are confirmed
- missing_required() -> list of fields still needed
- caller_phone (from SIP caller ID), existing_patient_id (if lookup_by_phone matched)
- summary() for the read-back
"""
