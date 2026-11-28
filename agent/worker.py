"""LiveKit Agents entrypoint.

TODO (README steps 3 and 4):
- Session with Deepgram STT, the LLM with tools from agent/tools.py, and TTS
- Silero VAD + turn detector; allow interruptions (barge-in)
- On a SIP call: read the caller's number and call lookup_by_phone first
- Hook agent/timing.py into the session's events
- Run: python -m agent.worker dev
"""
