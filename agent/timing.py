"""Per-turn latency logging.

TODO (README step 5):
- Timestamps per turn: caller end of speech, STT final, LLM first token, TTS first audio
- Write one JSON line per turn to logs/timings.jsonl
- A small script to print p50 and p95 voice-to-voice latency across calls
"""
