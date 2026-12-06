"""
Offline test for rubric.py and scoring.py. Does not call Gemini.

Run from the backend folder:
    python test_scoring.py
"""

import copy

from app.rubric import ABSENT, NOT_RATED, PRESENT, rate
from app.scoring import CONSTRUCTS, score_state

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
    else:
        failed += 1
        print("FAIL:", name)


def empty_state():
    attrs = {
        "worry": ["temporal_orientation", "negative_outcome", "content", "repetition",
                  "frequency", "persistence", "controllability", "switching_difficulty",
                  "perceived_likelihood", "perceived_severity", "perceived_coping",
                  "functional_impact"],
        "emotional_reactivity": ["trigger", "sensitivity", "intensity", "persistence",
                                 "controllability", "recovery", "functional_impact"],
    }
    constructs = {name: {"detected": None} for name, _ in CONSTRUCTS}
    for name, names in attrs.items():
        for attribute in names:
            constructs[name][attribute] = None
    return {"constructs": constructs, "conversation": {}, "evidence_history": [],
            "model_output": {"neurotic_probability": None,
                             "non_neurotic_probability": None, "confidence": None}}


# --- single values -------------------------------------------------------
check("repetition True", rate("repetition", True) == PRESENT)
check("repetition False", rate("repetition", False) == ABSENT)
check("almost every day", rate("frequency", "almost every day") == PRESENT)
check("a lot", rate("frequency", "a lot") == PRESENT)
check("not often", rate("frequency", "not often") == ABSENT)
check("rarely", rate("frequency", "rarely") == ABSENT)
check("hours", rate("persistence", "hours") == PRESENT)
check("a few minutes", rate("persistence", "a few minutes") == ABSENT)
check("difficult", rate("controllability", "difficult") == PRESENT)
check("not able to stop", rate("controllability", "I am not able to stop") == PRESENT)
check("can easily stop", rate("controllability", "I can easily stop") == ABSENT)
check("affects sleep", rate("functional_impact", "affects my sleep and my studies a bit") == PRESENT)
check("does not affect", rate("functional_impact", "it doesn't affect my sleep") == ABSENT)
check("not very strong", rate("intensity", "not very strong") == ABSENT)
check("very strong", rate("intensity", "very strong") == PRESENT)
check("slow recovery", rate("recovery", "it takes a while") == PRESENT)
check("quick recovery", rate("recovery", "I recover quickly") == ABSENT)
check("unknown wording", rate("frequency", "banana") == NOT_RATED)
check("descriptive attribute", rate("trigger", "someone criticises me") == NOT_RATED)
check("None value", rate("frequency", None) == NOT_RATED)

# --- real sample from the first live run --------------------------------
state = empty_state()
state["constructs"]["worry"].update({
    "detected": True, "temporal_orientation": "future",
    "negative_outcome": "fail my exams", "content": "exams", "repetition": True,
    "frequency": "almost every day", "controllability": "difficult",
    "switching_difficulty": "difficult",
})
state["constructs"]["emotional_reactivity"].update({
    "detected": True, "persistence": "hours", "trigger": "someone criticises me",
    "functional_impact": "affects my sleep and my studies a bit",
})
state["evidence_history"] = [
    {"construct": "worry", "attribute": "repetition", "value": True,
     "state": "known", "source_turn": 2, "confidence": None},
]
before = copy.deepcopy(state)
result = score_state(state)
by_name = {item["construct"]: item for item in result["constructs"]}

check("state not changed", state == before)
check("worry scored", by_name["worry"]["status"] == "scored")
check("worry level 1.0", by_name["worry"]["level"] == 1.0)
check("worry turn recorded",
      [i["turn"] for i in by_name["worry"]["indicators"] if i["attribute"] == "repetition"] == [2])
check("reactivity insufficient", by_name["emotional_reactivity"]["status"] == "insufficient_evidence")
check("details kept", any(d["attribute"] == "content" for d in by_name["worry"]["details"]))
check("unknown listed", "persistence" in by_name["worry"]["unknown_attributes"])
check("other constructs not assessed", by_name["rumination"]["status"] == "not_assessed")
check("one scored construct gives no overall", result["overall"]["score"] is None)
check("coverage counts", result["overall"]["constructs_scored"] == 1
      and result["overall"]["constructs_total"] == 7)
check("ml passthrough only", result["ml_prediction"]["neurotic_probability"] is None)

# --- nothing known: never a low score ----------------------------------
result = score_state(empty_state())
check("empty: no overall", result["overall"]["score"] is None)
check("empty: nothing scored", all(i["level"] is None for i in result["constructs"]))
check("empty: all not assessed", all(i["status"] == "not_assessed" for i in result["constructs"]))
check("missing state is safe", score_state({})["overall"]["score"] is None)
check("None state is safe", score_state(None)["overall"]["score"] is None)

# --- denial is not low neuroticism --------------------------------------
state = empty_state()
state["constructs"]["worry"]["detected"] = False
result = score_state(state)
by_name = {item["construct"]: item for item in result["constructs"]}
check("denial status", by_name["worry"]["status"] == "no_concern_reported")
check("denial has no level", by_name["worry"]["level"] is None)
check("denial not in overall", result["overall"]["constructs_scored"] == 0)

# --- two scored constructs give an overall ------------------------------
state = empty_state()
state["constructs"]["worry"].update({
    "detected": True, "repetition": True, "frequency": "often",
    "controllability": "difficult", "persistence": "hours"})
state["constructs"]["emotional_reactivity"].update({
    "detected": True, "intensity": "mild", "persistence": "a few minutes",
    "recovery": "quickly", "functional_impact": "affects my sleep"})
result = score_state(state)
by_name = {item["construct"]: item for item in result["constructs"]}
check("worry level 1.0 (mixed)", by_name["worry"]["level"] == 1.0)
check("reactivity level 0.25", by_name["emotional_reactivity"]["level"] == 0.25)
check("overall is the mean (62.5 -> 62 or 63)", result["overall"]["score"] in (62, 63))
check("overall note names coverage", "2 of 7" in result["overall"]["note"])

# --- unrecognised wording is not scored as absent -----------------------
state = empty_state()
state["constructs"]["worry"].update({
    "detected": True, "repetition": True, "frequency": "banana",
    "controllability": "difficult", "persistence": "hours"})
by_name = {i["construct"]: i for i in score_state(state)["constructs"]}
check("not_rated counted separately", by_name["worry"]["indicators_not_rated"] == 1)
check("not_rated not in level", by_name["worry"]["level"] == 1.0)

print(f"\n{passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
