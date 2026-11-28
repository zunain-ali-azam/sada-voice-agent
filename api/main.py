"""FastAPI app.

TODO (README step 1):
- POST /patients, GET /patients (search + filters), GET /patients/{id},
  PATCH /patients/{id}, DELETE /patients/{id} (soft delete)
- Every response: {"data": ..., "error": null} or {"data": null, "error": {"code", "message", "field"}}
- Exception handlers that turn core/errors.py into that envelope with the right status code
- GET /health
"""
