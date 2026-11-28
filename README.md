# Sada: Voice Intake Agent

*Sada (صدا) means "voice" or "call" in Urdu.*

A phone agent that registers new patients for a clinic. You call a real number, the agent collects your details in a natural conversation, reads them back, and saves a validated record. A REST API exposes the same records.

What makes it more than a Vapi demo:

- **Own pipeline:** LiveKit Agents with chosen speech-to-text, LLM and text-to-speech, not a no-code platform.
- **Records live in code, not in the model's memory.** The LLM can only change the record through tool calls, and every tool validates with the same Pydantic models as the API.
- **Guardrails:** the agent never says "you're registered" unless the save actually succeeded.
- **Measured:** per-turn latency (p50/p95), an eval suite of simulated callers, field accuracy and cost per call.
- **Urdu-English code-switching:** callers can mix languages mid-sentence without losing a field.

> **Status:** in progress (weekend build, 29–30 Nov 2026). Every unchecked box below is still to do.

---

## Architecture

```
Caller's phone
   │  PSTN
   ▼
Twilio number ──SIP trunk──▶ LiveKit Cloud (room per call)
                                  │
                                  ▼
                     agent/  LiveKit Agents worker
                     ├─ VAD + turn detector (barge-in)
                     ├─ STT: Deepgram (streaming, multilingual)
                     ├─ LLM: small fast model with tool calling
                     ├─ TTS: Cartesia or ElevenLabs
                     └─ tools ──┐
                                ▼
                     core/  service layer + Pydantic models  ◀── api/  FastAPI REST
                                │
                                ▼
                     db/   PostgreSQL (SQLite in local dev)

evals/  simulated callers drive the same agent logic in text mode (no phone)
```

**The one rule:** the LLM never writes to the database. Every field goes through a tool that calls `core/service.py`, the same code the REST API uses. Validation is written once.

---

## Stack

| Layer | Choice | Why |
|---|---|---|
| Agent framework | LiveKit Agents (Python) | Turn detection and barge-in built in |
| Telephony | Twilio number, SIP trunk into LiveKit | Real phone calls; learn SIP routing |
| Speech-to-text | Deepgram, streaming | Fast partials, multilingual models |
| LLM | Small, fast model with tool calling (OpenAI, Anthropic or Groq) | Speed matters more than intelligence; swap and compare |
| Text-to-speech | Cartesia or ElevenLabs | Low time to first audio |
| API | FastAPI + Pydantic | Same models validate API input and tool calls |
| Database | PostgreSQL (SQLite locally) | CHECK constraints, UUIDs, `deleted_at` soft delete |
| Hosting | LiveKit Cloud (agent), Railway or Fly.io (API + DB) | Callable when someone tests it |
| Tests and evals | pytest + simulated-caller script | Runs without a phone |

Check current free tiers and per-minute prices for Twilio, Deepgram, the LLM and TTS before starting. A weekend of testing should fit in free credits on most of them.

---

## Repo layout

```
core/      models.py (Pydantic), service.py (create/update/lookup/soft delete), errors.py
db/        schema.sql, seed data
api/       main.py (FastAPI routes, {data, error} envelope, error handlers)
agent/     worker.py (LiveKit entrypoint), state.py, tools.py, prompt.md, timing.py
evals/     personas/*.yaml, run.py (LLM plays the caller), scoring
tests/     API and service tests
docs/      SPEC.md (original challenge requirements), DECISIONS.md (trade-offs)
```

---

## What to build

Build from the inside out: data layer, then a text agent, then voice, then the phone. Each layer works on its own before the next goes on top, so a broken phone line never blocks you.

### 0. Setup (Friday, 1 hour)

- [ ] Create accounts and API keys: LiveKit Cloud, Twilio, Deepgram, LLM provider, TTS provider
- [ ] Buy a Twilio number
- [ ] Copy `.env.example` to `.env` and fill it in
- [ ] Paste the original challenge's field list and validation rules into `docs/SPEC.md`
- [ ] `python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"`

### 1. Data layer (Saturday 9:00 to 11:00)

- [ ] `core/models.py`: Pydantic models for every field in `docs/SPEC.md`, with all validation rules (DOB in the past, valid phone and email formats, required vs optional)
- [ ] `db/schema.sql`: patients table with UUID ids, CHECK constraints that mirror the Pydantic rules, `created_at`, `updated_at`, `deleted_at`
- [ ] `core/service.py`: `create_patient`, `update_patient`, `get_patient`, `find_by_phone`, `list_patients(search, filters)`, `soft_delete_patient`
- [ ] `api/main.py`: REST CRUD + search params + soft delete, every response wrapped as `{"data": ..., "error": null}` or `{"data": null, "error": {...}}`
- [ ] `tests/`: pytest for validation, CRUD, soft delete and the envelope

### 2. Text-mode agent (Saturday 11:00 to 13:00)

- [ ] `agent/state.py`: the in-progress record as a Python object (which fields are filled, confirmed or missing)
- [ ] `agent/tools.py`, each validating through `core/models.py`:
  - [ ] `set_field(name, value)`: validates one field, returns a clear error the LLM can read back to the caller
  - [ ] `lookup_by_phone(phone)`: finds an existing patient so a returning caller is offered an update, not a duplicate
  - [ ] `save_patient()`: only succeeds when every required field is valid; returns the saved id
  - [ ] `start_over()`: clears the state
- [ ] `agent/prompt.md`: system prompt (one question at a time, read back before saving, spell back names and emails letter by letter, no medical advice)
- [ ] A terminal loop to chat with the agent by typing. Get corrections ("D-A-V-I-S, not D-A-V-I-E-S"), out-of-order answers and "start over" working here, where each test takes seconds

### 3. Voice (Saturday 14:00 to 16:00)

- [ ] `agent/worker.py`: wrap the same agent in a LiveKit worker with STT, LLM and TTS
- [ ] Talk to it in the LiveKit Agents playground in the browser
- [ ] Add VAD, the turn detector and barge-in (the caller can interrupt the agent)

### 4. Phone (Saturday 16:00 to 18:00)

- [ ] Route the Twilio number into LiveKit over a SIP trunk, with a dispatch rule that starts the agent
- [ ] Call it from your own phone
- [ ] Duplicate detection: the caller's number triggers `lookup_by_phone` at the start of the call

### 5. Latency baseline (Saturday evening)

- [ ] `agent/timing.py`: log per turn: end of caller speech, STT final, LLM first token, TTS first audio
- [ ] Make 5 calls and record p50 voice-to-voice latency as the baseline

### 6. Conversation quality (Sunday 9:00 to 11:00)

- [ ] Letter-by-letter spell-back for names and email
- [ ] A read-back the caller can interrupt to fix a single field
- [ ] Shorter replies, and filler phrases while tools run
- [ ] Cut latency against Saturday's baseline (model choice, prompt length, streaming)

### 7. Evals (Sunday 11:00 to 13:00)

- [ ] `evals/personas/*.yaml`: 15 to 20 caller personas, each with an expected final record. At least: the corrector, the out-of-order talker, invalid DOB, "start over", duplicate phone, mid-call hang-up, and 3 Urdu-English speakers
- [ ] `evals/run.py`: an LLM plays each persona against the agent in text mode
- [ ] Score each saved record field by field; print a pass/fail table
- [ ] `pytest` runs the API tests and the eval suite

### 8. Resilience (Sunday 14:00 to 15:30)

- [ ] Save a draft after each confirmed field, keyed by caller phone
- [ ] Break the database on purpose: the caller must hear a clear message, never silence and never "you're registered"
- [ ] Handle a hang-up cleanly (no half-written record marked complete)

### 9. Code-switching (Sunday 15:30 to 17:00)

- [ ] Multilingual STT setting for Urdu-English
- [ ] Prompt rule: reply in the caller's language, store values in English
- [ ] Add the 3 Urdu-English personas to the eval run

### 10. Ship (Sunday 17:00 to 19:00)

- [ ] Deploy the API and database (Railway or Fly.io) and the agent (LiveKit Cloud)
- [ ] Fill in the results table below with real numbers
- [ ] Write `docs/DECISIONS.md`: model choices, trade-offs, what you would do next
- [ ] Record a 60-second demo call that includes one interruption and one correction

---

## Guardrails (must hold in every call)

- Never says "registered" unless `save_patient` returned success
- Never invents a value the caller didn't say
- Logs mask DOB, phone number and member ID (the original spec's "log to stdout" is replaced by masked structured logs)
- No medical advice; offers to have clinic staff call back instead

---

## Results

Fill these in from real measurements. Leave a row as "not measured" rather than guessing.

| Metric | Target | Result | How it's measured |
|---|---|---|---|
| Voice-to-voice latency, p50 | under 1,000 ms | not measured | end of caller speech to first agent audio, per-turn logs |
| Voice-to-voice latency, p95 | under 1,800 ms | not measured | same logs, 20+ real calls |
| Eval pass rate | 85%+ of scenarios | not measured | saved record matches expected on every required field |
| Field accuracy, real calls | 95%+ of fields | not measured | 10 real calls compared with what was said |
| Cost per registration | measured | not measured | STT + LLM + TTS + phone usage for one typical call |

---

## If time runs short

Never cut the evals or the latency numbers. Cut in this order:

1. Arabic-English (keep Urdu-English)
2. FAQ lookup
3. Resuming a dropped call (keep clean hang-up handling)
4. Code-switching entirely (next weekend)
5. Run the agent from your laptop during demos; deploy only the API

## Later

- Book an appointment into a real calendar after registration
- Swap in an open-weight LLM and compare latency, accuracy and cost per call
- Build the same agent in Vapi in an hour and write up what you gained and lost
- A small dashboard of patients and call transcripts

---

## Running locally

```bash
cp .env.example .env            # fill in keys
pip install -e ".[dev]"
uvicorn api.main:app --reload   # REST API on :8000
python -m agent.worker dev      # LiveKit agent (talk to it in the playground)
pytest                          # API tests + evals
```
