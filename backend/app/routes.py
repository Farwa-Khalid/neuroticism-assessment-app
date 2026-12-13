"""
Chat routes.

Purpose: the web app talks to the RAG engine only through these routes. No
assessment logic is written here. The engine decides the questions and keeps
the evidence. This file only manages sessions, checks input and shapes the
output. The score comes from scoring.py.

    POST   /api/sessions                      start a conversation
    GET    /api/sessions/{id}                 messages so far (to restore a page)
    POST   /api/sessions/{id}/messages        send one answer
    GET    /api/sessions/{id}/result          final result (only when finished)

A safety pause keeps the session open (finished stays False) so the person
can continue later. Stopping during a pause finishes it without a score.
    DELETE /api/sessions/{id}                 end and clear the session

Messages from users are never written to the log, only session ids and counts.
"""

import logging
import re

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, field_validator

from app import ml_model
from app import limits
from app.rag_bridge import load_engine
from app.scoring import score_state
from app.sessions import SessionNotFound, TooManySessions, store

logger = logging.getLogger("assessment")

router = APIRouter(prefix="/api")

MAX_TEXT_LENGTH = 2000


class MessageIn(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def check_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Please type an answer.")

        # Punctuation or symbols alone (";", "...", "?!") are not an answer.
        # Letters of any script and numbers count, so Urdu is accepted.
        if not re.search(r"[^\W_]", value):
            raise ValueError("Please answer in a few words.")

        if len(value) > MAX_TEXT_LENGTH:
            raise ValueError(f"Please keep your answer under {MAX_TEXT_LENGTH} characters.")

        return value


def _short(session_id):
    return session_id[:6]


def _engine():
    try:
        return load_engine()
    except Exception as error:
        logger.error("Engine unavailable: %s", error)
        raise HTTPException(
            status_code=503,
            detail="The assessment service is not available right now.",
        )


def _session(session_id):
    try:
        return store.get(session_id)
    except SessionNotFound:
        raise HTTPException(
            status_code=404,
            detail="This conversation was not found or has expired. Please start again.",
        )


@router.post("/sessions", status_code=201)
def start_session(request: Request):
    if not limits.new_sessions.allow(limits.visitor_id(request)):
        raise HTTPException(
            status_code=429,
            detail="You have started several conversations recently. Please try again in an hour.",
        )

    engine = _engine()

    try:
        state, question = engine["start_conversation"]()
        session = store.create(state, question)
    except TooManySessions as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception:
        logger.exception("Could not start a conversation")
        raise HTTPException(status_code=500, detail="Could not start the conversation.")

    logger.info("session %s started", _short(session.session_id))

    return {
        "session_id": session.session_id,
        "question": question,
        "finished": False,
    }


@router.get("/sessions/{session_id}")
def get_session(session_id: str):
    session = _session(session_id)

    return {
        "session_id": session.session_id,
        "transcript": session.transcript,
        "finished": session.finished,
        "safety_pause": session.safety_pause,
        "reason": session.reason,
        "turns": session.turns,
        "progress": {
            "turns": session.turns,
            "constructs_with_evidence": session.constructs_with_evidence,
        },
    }


@router.post("/sessions/{session_id}/messages")
def send_message(session_id: str, body: MessageIn, request: Request):
    session = _session(session_id)

    if not limits.visitor_messages.allow(limits.visitor_id(request)):
        raise HTTPException(
            status_code=429,
            detail="You have sent many messages in the last hour. Please take a short break and try again later.",
        )

    if not limits.all_messages.allow("all"):
        raise HTTPException(
            status_code=429,
            detail="The chatbot has reached its daily limit. Please come back tomorrow.",
        )

    engine = _engine()

    if not session.lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Your previous answer is still being processed.",
        )

    try:
        if session.finished:
            raise HTTPException(status_code=409, detail="This conversation has ended.")

        try:
            result = engine["handle_message"](session.state, body.text)
        except Exception:
            logger.exception("session %s: the engine failed", _short(session_id))
            raise HTTPException(
                status_code=502,
                detail="Something went wrong while analysing your answer. Please send it again.",
            )

        result = result or {}
        session.transcript.append({"role": "user", "text": body.text})

        for key in ("message", "question"):
            if result.get(key):
                session.transcript.append({"role": "bot", "text": result[key]})

        # A safety pause does not end the session: the engine keeps it open,
        # shows support, and later asks whether to continue or stop.
        was_paused = session.safety_pause
        session.safety_pause = bool(result.get("safety_pause"))
        session.finished = bool(result.get("finished"))
        session.ended_in_pause = session.finished and was_paused
        session.reason = result.get("reason") or ("safety_pause" if session.safety_pause else None)

        overall = score_state(session.state)["overall"]
        session.constructs_with_evidence = overall["constructs_with_evidence"]

        # Counted last: a page that lost its connection mid-turn treats a
        # higher turn count as "this turn is done and fully saved".
        session.turns += 1

        logger.info(
            "session %s: turn %s finished=%s reason=%s",
            _short(session_id), session.turns, session.finished, session.reason,
        )

        return {
            "message": result.get("message"),
            "question": result.get("question"),
            "finished": session.finished,
            "safety_pause": session.safety_pause,
            "reason": session.reason,
            "turn": session.turns,
            "progress": {
                "turns": session.turns,
                "constructs_with_evidence": overall["constructs_with_evidence"],
            },
        }
    finally:
        session.lock.release()


@router.get("/sessions/{session_id}/result")
def get_result(session_id: str):
    session = _session(session_id)

    if not session.finished:
        raise HTTPException(status_code=409, detail="The conversation is not finished yet.")

    if session.ended_in_pause:
        # No score is produced when the person stopped during a safety pause.
        return {
            "safety_pause": True,
            "reason": session.reason,
            "result": None,
        }

    result = score_state(session.state)

    # Separate model. Kept out of the behavioural score on purpose.
    user_texts = [m["text"] for m in session.transcript if m.get("role") == "user"]
    result["ml_prediction"] = ml_model.build_reading(
        ml_model.predict(user_texts),
        result["overall"]["constructs_with_evidence"],
    )

    return {
        "safety_pause": False,
        "reason": session.reason,
        "result": result,
    }


@router.delete("/sessions/{session_id}", status_code=204)
def end_session(session_id: str):
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="This conversation was not found.")

    logger.info("session %s deleted", _short(session_id))
    return Response(status_code=204)
