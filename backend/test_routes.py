"""
Offline test for the chat routes. Uses a FAKE engine: no Gemini, no model,
no internet.

Run from the backend folder:
    python test_routes.py
"""

import logging

import app.routes as routes
from app.rag_bridge import RagNotFoundError
from app.sessions import SessionStore
from fastapi.testclient import TestClient

from app.main import app
from app import limits

# The real limits (5 new sessions per hour) would stop this test, which
# starts many sessions. Give the test its own, larger limits.
limits.new_sessions = limits.RateLimiter(1000, limits.HOUR)
limits.visitor_messages = limits.RateLimiter(1000, limits.HOUR)
limits.all_messages = limits.RateLimiter(1000, limits.DAY)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("assessment").setLevel(logging.CRITICAL)

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
    else:
        failed += 1
        print("FAIL:", name)


def new_state():
    return {
        "constructs": {
            "worry": {"detected": None, "repetition": None, "frequency": None,
                      "controllability": None, "persistence": None},
        },
        "conversation": {}, "evidence_history": [],
        "model_output": {"neurotic_probability": None,
                         "non_neurotic_probability": None, "confidence": None},
    }


def fake_start():
    return new_state(), "How have you been feeling recently?"


def fake_handle(state, text):
    if "BOOM" in text:
        raise RuntimeError("engine crashed")

    conversation = state["conversation"]
    conversation["n"] = conversation.get("n", 0) + 1
    state["constructs"]["worry"]["detected"] = True
    state["constructs"]["worry"]["frequency"] = f"often {conversation['n']}"

    # A safety pause keeps the conversation open; "STOP" then ends it.
    if "SAFETY" in text:
        return {"finished": False, "safety_pause": True, "reason": "safety_pause",
                "message": "Please reach out for support.", "question": None}

    if "STOP" in text:
        return {"finished": True, "safety_pause": False, "reason": "stopped",
                "message": "Take care.", "question": None}

    if conversation["n"] >= 3:
        return {"finished": True, "safety_pause": False, "reason": "completed",
                "message": "Thank you.", "question": None}

    return {"finished": False, "safety_pause": False, "reason": None,
            "message": "Thank you for sharing that.", "question": f"Question {conversation['n']}?"}


routes.load_engine = lambda: {"start_conversation": fake_start, "handle_message": fake_handle}
client = TestClient(app)


def start():
    response = client.post("/api/sessions")
    return response, response.json()


# --- start ------------------------------------------------------------
response, body = start()
check("start 201", response.status_code == 201)
check("start has id and question", bool(body["session_id"]) and body["question"])
sid = body["session_id"]

# --- input validation -------------------------------------------------
check("empty text 422", client.post(f"/api/sessions/{sid}/messages", json={"text": "   "}).status_code == 422)
check("missing text 422", client.post(f"/api/sessions/{sid}/messages", json={}).status_code == 422)
check("too long 422", client.post(f"/api/sessions/{sid}/messages", json={"text": "a" * 2001}).status_code == 422)

# --- unknown session --------------------------------------------------
check("unknown message 404", client.post("/api/sessions/nope/messages", json={"text": "hi"}).status_code == 404)
check("unknown result 404", client.get("/api/sessions/nope/result").status_code == 404)
check("unknown delete 404", client.delete("/api/sessions/nope").status_code == 404)

# --- normal flow ------------------------------------------------------
check("result before finish 409", client.get(f"/api/sessions/{sid}/result").status_code == 409)
reply = client.post(f"/api/sessions/{sid}/messages", json={"text": "I worry a lot."})
data = reply.json()
check("message 200", reply.status_code == 200)
check("reply shape", {"message", "question", "finished", "safety_pause", "reason", "turn", "progress"} <= set(data))
check("turn counted", data["turn"] == 1 and not data["finished"])
check("progress present", data["progress"]["turns"] == 1)

client.post(f"/api/sessions/{sid}/messages", json={"text": "Every day."})
last = client.post(f"/api/sessions/{sid}/messages", json={"text": "Hard to stop."}).json()
check("finished after 3", last["finished"] and last["reason"] == "completed")
check("message after finish 409", client.post(f"/api/sessions/{sid}/messages", json={"text": "more"}).status_code == 409)

result = client.get(f"/api/sessions/{sid}/result")
rbody = result.json()
check("result 200", result.status_code == 200)
check("result has breakdown", len(rbody["result"]["constructs"]) == 7)
check("result has limitations", len(rbody["result"]["limitations"]) > 0)
check("result is labelled experimental", "Experimental" in rbody["result"]["title"])
check("result does not leak raw state", "evidence_history" not in rbody["result"] and "conversation" not in rbody["result"])
check("not safety", rbody["safety_pause"] is False)

transcript = client.get(f"/api/sessions/{sid}").json()
check("transcript restores", transcript["transcript"][0]["role"] == "bot" and transcript["turns"] == 3)
check("transcript has user text", any(t["role"] == "user" and t["text"] == "I worry a lot." for t in transcript["transcript"]))

# --- isolation --------------------------------------------------------
_, a = start()
_, b = start()
client.post(f"/api/sessions/{a['session_id']}/messages", json={"text": "one"})
client.post(f"/api/sessions/{a['session_id']}/messages", json={"text": "two"})
client.post(f"/api/sessions/{b['session_id']}/messages", json={"text": "only one"})
turns_a = client.get(f"/api/sessions/{a['session_id']}").json()["turns"]
turns_b = client.get(f"/api/sessions/{b['session_id']}").json()["turns"]
check("sessions are isolated", turns_a == 2 and turns_b == 1)
check("different ids", a["session_id"] != b["session_id"])

# --- safety pause -----------------------------------------------------
_, s = start()
safety = client.post(f"/api/sessions/{s['session_id']}/messages", json={"text": "SAFETY"}).json()
check("safety pauses but stays open", safety["safety_pause"] and not safety["finished"])
check("no result during pause 409", client.get(f"/api/sessions/{s['session_id']}/result").status_code == 409)
stopped = client.post(f"/api/sessions/{s['session_id']}/messages", json={"text": "STOP"}).json()
check("stopping during pause ends it", stopped["finished"])
safety_result = client.get(f"/api/sessions/{s['session_id']}/result").json()
check("safety: no result", safety_result["result"] is None and safety_result["safety_pause"] is True)

# --- engine failure keeps the session usable -------------------------
_, e = start()
boom = client.post(f"/api/sessions/{e['session_id']}/messages", json={"text": "BOOM"})
check("engine error 502", boom.status_code == 502)
check("error text is friendly", "Traceback" not in boom.text and "crashed" not in boom.text)
again = client.post(f"/api/sessions/{e['session_id']}/messages", json={"text": "fine now"})
check("session usable after error", again.status_code == 200 and again.json()["turn"] == 1)

# --- engine not connected --------------------------------------------
real = routes.load_engine


def broken():
    raise RagNotFoundError("not fetched")


routes.load_engine = broken
check("engine down 503", client.post("/api/sessions").status_code == 503)
routes.load_engine = real

# --- delete -----------------------------------------------------------
_, d = start()
check("delete 204", client.delete(f"/api/sessions/{d['session_id']}").status_code == 204)
check("deleted then 404", client.get(f"/api/sessions/{d['session_id']}").status_code == 404)

# --- expiry and capacity ---------------------------------------------
small = SessionStore(ttl_seconds=10, max_sessions=2)
clock = [0.0]
small._clock = lambda: clock[0]
routes.store = small
_, x = start()
_, y = start()
check("capacity 503", client.post("/api/sessions").status_code == 503)
clock[0] = 11.0
check("expired session 404", client.get(f"/api/sessions/{x['session_id']}").status_code == 404)
check("room again after expiry", client.post("/api/sessions").status_code == 201)

# Usage limits: 2 allowed, the 3rd refused, other visitors counted separately.
limiter = limits.RateLimiter(2, limits.HOUR)
check("limit allows 1st", limiter.allow("a"))
check("limit allows 2nd", limiter.allow("a"))
check("limit refuses 3rd", not limiter.allow("a"))
check("other visitor still allowed", limiter.allow("b"))

print(f"\n{passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
