"""
Live test of the whole backend with the REAL engine and Gemini.

1. Start the server in one window:   python -m uvicorn app.main:app --port 8000
2. In a second window, from backend: python smoke_api.py

It plays a short conversation through the HTTP routes and prints the result.
"""

import json

import httpx

BASE = "http://localhost:8000/api"
REPLIES = [
    "I worry a lot about my exams and what will happen if I fail.",
    "Almost every day, and I keep thinking about it at night.",
    "It is hard to stop. Once I start I cannot switch off.",
    "Yes, when someone criticises me I feel upset for hours.",
    "It affects my sleep and my studies a bit.",
]

with httpx.Client(timeout=120) as client:
    started = client.post(f"{BASE}/sessions")
    started.raise_for_status()
    session_id = started.json()["session_id"]
    print("BOT:", started.json()["question"])

    for text in REPLIES:
        print("USER:", text)
        reply = client.post(f"{BASE}/sessions/{session_id}/messages", json={"text": text})

        if reply.status_code != 200:
            print("ERROR", reply.status_code, reply.text)
            break

        data = reply.json()
        print("BOT:", data["question"] or data["message"])
        print("   progress:", data["progress"])

        if data["finished"]:
            break

    if not data["finished"]:
        print("USER: exit")
        stop = client.post(f"{BASE}/sessions/{session_id}/messages", json={"text": "exit"})
        print("BOT:", stop.json().get("message"), "| finished:", stop.json().get("finished"),
              "| reason:", stop.json().get("reason"))

    result = client.get(f"{BASE}/sessions/{session_id}/result")
    print("\nRESULT status:", result.status_code)

    if result.status_code == 200:
        body = result.json()["result"]
        print(json.dumps(body["overall"], indent=2))
        for item in body["constructs"]:
            print(f"- {item['label']}: {item['status']}, level={item['level']}, "
                  f"present={item['indicators_present']}, absent={item['indicators_absent']}, "
                  f"not_rated={item['indicators_not_rated']}")
            for indicator in item["indicators"]:
                print(f"     {indicator['attribute']} = {indicator['value']!r} -> {indicator['rating']}")
    else:
        print(result.text)

    client.delete(f"{BASE}/sessions/{session_id}")
    print("\nSession deleted.")
