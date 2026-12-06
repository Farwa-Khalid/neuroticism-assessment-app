"""
Phase 3 step 1: run a short scripted conversation and save what the RAG
engine really returns, so the scoring is designed on real data.

Run from the backend folder (this calls Gemini, about 3 calls per reply):
    python dump_state.py

Writes: state_dump.json (not committed)
"""

import json

from app.rag_bridge import load_engine

REPLIES = [
    "I worry a lot about my exams and what will happen if I fail.",
    "Almost every day, and I keep thinking about it at night.",
    "It is hard to stop. Once I start I cannot switch off.",
    "Yes, when someone criticises me I feel upset for hours.",
    "It affects my sleep and my studies a bit.",
]

engine = load_engine()
state, question = engine["start_conversation"]()
log = [{"role": "bot", "text": question}]

print("BOT:", question)

for reply in REPLIES:
    print("USER:", reply)
    result = engine["handle_message"](state, reply)
    log.append({"role": "user", "text": reply})
    log.append({"role": "result", "value": result})
    print("RESULT:", json.dumps(result, default=str)[:300])

    if isinstance(result, dict) and (result.get("finished") or result.get("safety_pause")):
        break

with open("state_dump.json", "w", encoding="utf-8") as file:
    json.dump({"log": log, "state": state}, file, indent=2, default=str)

print("\nSaved state_dump.json")
