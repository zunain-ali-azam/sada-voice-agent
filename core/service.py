"""Service layer: the only code that touches the database.

Called by api/main.py and agent/tools.py alike.

TODO (README step 1):
- create_patient(data) -> Patient
- update_patient(id, data) -> Patient
- get_patient(id) -> Patient
- find_by_phone(phone) -> Patient | None
- list_patients(search, filters) -> list[Patient]
- soft_delete_patient(id) -> None   (sets deleted_at; deleted rows are hidden everywhere)
"""
