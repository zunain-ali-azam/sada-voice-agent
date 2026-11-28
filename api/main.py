"""FastAPI app.

TODO (README step 1):
- POST /patients, GET /patients (filters: last_name, date_of_birth, phone_number), GET /patients/{id},
  PUT /patients/{id} (partial updates allowed), DELETE /patients/{id} (soft delete)
- Status codes: 200, 201, 400, 404, 422, 500 (see docs/SPEC.md)
- Every response: {"data": ..., "error": null} or {"data": null, "error": {"code", "message", "field"}}
- Exception handlers that turn core/errors.py into that envelope with the right status code
- GET /health
"""
