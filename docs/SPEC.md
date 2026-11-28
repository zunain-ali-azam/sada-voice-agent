# Requirements

The functional spec Sada is built against. It restates the patient-registration challenge this project grew out of; `core/models.py` and `db/schema.sql` are built from the data model below, so this file is the source of truth.

## What the system does

A caller dials a real U.S. phone number. The agent greets them, collects the patient's demographics in a natural conversation (not an IVR menu), reads everything back for confirmation, saves the record, confirms briefly ("You're all set, [first name].") and ends the call. A REST API lets anyone list, view, create, update and soft-delete the stored records. A patient registered on one call must still exist on the next.

## Data model

| Field | Type | Validation | Required |
|---|---|---|---|
| `patient_id` | UUID | Auto-generated | Auto |
| `first_name` | string | 1–50 chars; letters, hyphens, apostrophes | Yes |
| `last_name` | string | 1–50 chars; letters, hyphens, apostrophes | Yes |
| `date_of_birth` | date | Valid date, not in the future; spoken/entered as MM/DD/YYYY | Yes |
| `sex` | enum | `Male`, `Female`, `Other`, `Decline to Answer` | Yes |
| `phone_number` | string | Valid U.S. 10-digit number | Yes |
| `email` | string | Valid email format | No |
| `address_line_1` | string | Street address | Yes |
| `address_line_2` | string | Apt / suite / unit | No |
| `city` | string | 1–100 chars | Yes |
| `state` | string | Valid 2-letter U.S. state abbreviation | Yes |
| `zip_code` | string | 5-digit or ZIP+4 | Yes |
| `insurance_provider` | string | Insurance company name | No |
| `insurance_member_id` | string | Alphanumeric | No |
| `preferred_language` | string | Defaults to `English` | No |
| `emergency_contact_name` | string | Full name | No |
| `emergency_contact_phone` | string | Valid U.S. 10-digit number | No |
| `created_at` | timestamp (UTC) | Set on create | Auto |
| `updated_at` | timestamp (UTC) | Set on every update | Auto |
| `deleted_at` | timestamp (UTC) | Set on soft delete; null otherwise | Auto |

**Optional fields are opt-in.** Collect the required fields first, then offer once: "I can also take your insurance details, an emergency contact and your preferred language. Would you like to add any of those?"

## Voice agent

- Understands varied phrasing, asks clarifying questions and handles corrections ("it's D-A-V-I-S, not D-A-V-I-E-S").
- Handles out-of-order answers and interruptions.
- Invalid input (a 3-digit phone number, a future date of birth) gets a re-prompt for **that field only**.
- Reads back every collected field before saving and lets the caller confirm or correct any of them.
- Saves through the same service layer as the API, then tells the caller the real outcome: a success confirmation, or a clear message if the write failed (never silence).
- Supports starting over mid-call.
- Returning callers: if the phone number matches an existing patient, say "It looks like we already have a record for [first] [last]. Would you like to update your information instead?"

## Database

- Relational (SQLite locally, PostgreSQL deployed). Data survives restarts.
- Schema enforces the data model with proper column types and constraints.
- Optional: 1–2 seed patients for demos (fake data only).

## REST API

| Method | Path | Behaviour |
|---|---|---|
| GET | `/patients` | List patients. Optional filters: `?last_name=`, `?date_of_birth=`, `?phone_number=` |
| GET | `/patients/{id}` | One patient by `patient_id` |
| POST | `/patients` | Create; returns the record with its `patient_id` |
| PUT | `/patients/{id}` | Update; partial updates allowed |
| DELETE | `/patients/{id}` | Soft delete: set `deleted_at`, never hard-delete |

- Status codes: 200, 201, 400, 404, 422, 500.
- Validate everything server-side; never rely on the agent alone.
- Every response uses the envelope `{ "data": ..., "error": null }`.
- Soft-deleted patients are excluded from list and get.

## Non-functional

- **Deployment:** the number and the API are live and callable for review.
- **Secrets:** API keys only in environment variables; basic input sanitization on the API.
- **Observability:** log each conversation's final collected payload (in this project: structured logs with DOB, phone and member ID masked).
- **README:** setup, architecture, stack justification, env vars, known limitations and trade-offs, and next steps.

## Edge cases to handle

- Invalid date of birth
- Call drops mid-conversation
- Database write fails
- Caller wants to start over

## Optional extras

Duplicate detection (above), booking a first appointment (mock data is fine), switching language on request, storing a transcript or summary per call, a simple patient dashboard, and automated API tests.

## How Sada goes beyond the spec

- Builds the voice pipeline on LiveKit Agents instead of a hosted voice platform.
- Measures per-turn latency (p50/p95) and reports it.
- Runs an eval suite of simulated callers, not just API tests.
- Masks personal data in logs instead of printing it in full.
- Replaces the Spanish example with Urdu-English code-switching.
