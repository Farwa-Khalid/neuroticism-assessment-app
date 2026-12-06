"""
Experimental behavioural score, built only from the evidence the RAG engine
collected in this conversation.

Purpose: turn the final conversation state into a result the web app can show.
It is a research prototype and NOT a clinical or diagnostic result.

Rules (see rubric.py for how single values are rated):
  - A construct is scored only if at least MIN_RATED of its attributes could
    be rated. Its level is: indicators present / indicators rated.
  - Missing information is unknown. It is never counted as low.
  - A plain denial ("nothing bothers me") is shown as "no concern reported"
    and is kept out of the overall number.
  - The overall score is the average of the scored constructs, and only
    appears when at least MIN_CONSTRUCTS constructs were scored.
  - The ML prediction (if any) is passed through separately and is never used
    in this score.

Used by: the result route in Phase 3
"""

from app.rubric import ABSENT, NOT_RATED, PRESENT, kind_of, rate

MIN_RATED = 3
MIN_CONSTRUCTS = 2

CONSTRUCTS = [
    ("worry", "Worry"),
    ("rumination", "Rumination"),
    ("emotional_reactivity", "Emotional reactivity"),
    ("social_evaluation", "Sensitivity to social evaluation"),
    ("stress_vulnerability", "Stress vulnerability"),
    ("negative_self_evaluation", "Negative self-evaluation"),
    ("repetitive_negative_thinking", "Repetitive negative thinking"),
]

TITLE = "Experimental behavioural score (research only, not a diagnosis)"

LIMITATIONS = [
    "This is a research prototype. It is not a clinical or diagnostic result.",
    "Questions follow the topics the person raises, so the score describes "
    "what was discussed, not everything about the person.",
    "Each indicator is rated as present or absent, not by how strong it is. "
    "Follow-up questions mostly cover things the person already raised, so "
    "'many indicators' does not mean a high level.",
    "Missing or unclear answers are unknown. They are never counted as low.",
    "A short conversation gives limited evidence.",
]


def _latest_turns(history):
    """Map (construct, attribute) to the turn of its latest known evidence."""

    turns = {}

    for item in history or []:
        if item.get("state") == "known":
            turns[(item.get("construct"), item.get("attribute"))] = item.get("source_turn")

    return turns


def _score_construct(name, label, data, turns):
    data = data or {}
    indicators = []
    details = []
    unknown = []

    for attribute, value in data.items():
        if attribute == "detected":
            continue

        if kind_of(attribute) is None:
            if value is not None:
                details.append({"attribute": attribute, "value": value})
            continue

        if value is None:
            unknown.append(attribute)
            continue

        indicators.append({
            "attribute": attribute,
            "value": value,
            "rating": rate(attribute, value),
            "turn": turns.get((name, attribute)),
        })

    present = sum(1 for item in indicators if item["rating"] == PRESENT)
    absent = sum(1 for item in indicators if item["rating"] == ABSENT)
    not_rated = sum(1 for item in indicators if item["rating"] == NOT_RATED)
    rated = present + absent

    result = {
        "construct": name,
        "label": label,
        "status": None,
        "level": None,
        "indicators_present": present,
        "indicators_absent": absent,
        "indicators_not_rated": not_rated,
        "indicators": indicators,
        "details": details,
        "unknown_attributes": unknown,
        "note": None,
    }

    if data.get("detected") is False:
        result["status"] = "no_concern_reported"
        result["note"] = (
            "The person reported no concern here. This is one self-report "
            "and is not counted as evidence of low neuroticism."
        )
    elif data.get("detected") is None and not indicators and not details:
        result["status"] = "not_assessed"
        result["note"] = "Not assessed in this conversation. This is not a low score."
    elif rated >= MIN_RATED:
        result["status"] = "scored"
        result["level"] = round(present / rated, 2)
        result["note"] = f"{present} of {rated} rated indicators were present."
    else:
        result["status"] = "insufficient_evidence"
        result["note"] = (
            f"Only {rated} indicator(s) could be rated; at least {MIN_RATED} "
            "are needed to score this construct."
        )

    return result


def band_label(mean):
    """Words for the average share of present indicators. Not an intensity."""

    if mean < 0.34:
        return "few"
    if mean < 0.67:
        return "some"
    return "many"


def confidence_label(constructs_scored, rated_total):
    """How much evidence stands behind the overall result."""

    if constructs_scored >= 5 and rated_total >= 20:
        return "fair"
    if constructs_scored >= 3 and rated_total >= 10:
        return "moderate"
    return "limited"


def score_state(state):
    """Build the full result from a conversation state. Does not change it."""

    state = state or {}
    constructs_data = state.get("constructs") or {}
    turns = _latest_turns(state.get("evidence_history"))

    constructs = [
        _score_construct(name, label, constructs_data.get(name), turns)
        for name, label in CONSTRUCTS
    ]

    scored = [item for item in constructs if item["status"] == "scored"]
    assessed = [
        item for item in constructs
        if item["status"] in ("scored", "insufficient_evidence")
    ]

    rated_total = sum(
        item["indicators_present"] + item["indicators_absent"] for item in constructs
    )

    overall = {
        "score": None,
        "band": None,
        "confidence": confidence_label(len(scored), rated_total),
        "rated_indicators": rated_total,
        "scale": "share of rated indicators that were present (not a measure of intensity)",
        "constructs_scored": len(scored),
        "constructs_with_evidence": len(assessed),
        "constructs_total": len(CONSTRUCTS),
        "note": None,
    }

    if len(scored) >= MIN_CONSTRUCTS:
        mean = sum(item["level"] for item in scored) / len(scored)
        overall["score"] = round(mean * 100)
        overall["band"] = band_label(mean)
        overall["note"] = (
            f"Based on {len(scored)} of {len(CONSTRUCTS)} constructs. "
            "The other constructs were not scored."
        )
    else:
        overall["note"] = (
            f"Not enough evidence for an overall score. At least {MIN_CONSTRUCTS} "
            f"constructs need enough rated evidence; {len(scored)} did."
        )

    return {
        "title": TITLE,
        "overall": overall,
        "constructs": constructs,
        # Passed through untouched. Never used in the score above.
        "ml_prediction": state.get("model_output"),
        "limitations": LIMITATIONS,
    }
