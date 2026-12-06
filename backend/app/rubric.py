"""
Rubric: how one recorded answer value is rated as an indicator.

Purpose: the RAG engine stores free-text values such as "almost every day"
or "difficult". This file turns each known value into one of three ratings:

    present     the indicator is there (for example: hard to control)
    absent      the person said it is not there (for example: easy to stop)
    not_rated   the rubric does not recognise the wording

Anything not recognised is "not_rated". It is shown to the user but never
counted, and it is never treated as "absent". The rules are plain lists so a
supervisor can read and change them. The first matching rule wins, so
negations ("not often") are written before the words they contain ("often").

Rating "present" means the indicator is there. It does not say how strong it is.

Used by: scoring.py
"""

import re

PRESENT = "present"
ABSENT = "absent"
NOT_RATED = "not_rated"

# Which kind of rules to use for each attribute name. Any attribute that is
# not listed here (trigger, content, temporal_orientation, ...) only describes
# the situation. It is shown but never scored.
ATTRIBUTE_KIND = {
    "repetition": "boolean",
    "frequency": "frequency",
    "persistence": "duration",
    "controllability": "difficulty",
    "switching_difficulty": "difficulty",
    "perceived_likelihood": "strength",
    "perceived_severity": "strength",
    "perceived_stress": "strength",
    "overwhelmed": "strength",
    "intensity": "strength",
    "sensitivity": "strength",
    "negative_expectation": "strength",
    "perceived_judgment": "strength",
    "criticism_sensitivity": "strength",
    "self_doubt": "strength",
    "self_criticism": "strength",
    "perceived_inadequacy": "strength",
    "perceived_coping": "coping",
    "recovery": "recovery",
    "functional_impact": "impact",
    "avoidance": "avoidance",
}

# Each kind: ordered groups of (rating, phrases). First group that matches wins.
RULES = {
    "frequency": [
        (ABSENT, ["not often", "not very often", "not a lot", "rarely", "rare",
                  "seldom", "hardly", "barely", "once in a while", "never",
                  "infrequent"]),
        (PRESENT, ["a lot", "often", "every day", "everyday", "daily",
                   "almost every", "constant", "all the time", "always",
                   "frequent", "most days", "most of the time", "every night",
                   "several times", "multiple times"]),
    ],
    "duration": [
        (ABSENT, ["minute", "moment", "second", "brief", "short", "quickly",
                  "soon", "right away", "straight away"]),
        (PRESENT, ["hour", "all day", "all night", "whole day", "whole night",
                   "days", "weeks", "long time", "long while", "for ages",
                   "ages", "doesn't go away", "does not go away",
                   "won't go away", "linger", "for a while"]),
    ],
    "difficulty": [
        (PRESENT, ["not able", "unable", "cannot", "can't", "can not",
                   "not easy", "not in control", "no control", "difficult",
                   "hard", "impossible", "uncontrollable", "struggle",
                   "stuck", "trapped"]),
        (ABSENT, ["easy", "easily", "can control", "can stop", "able to",
                  "in control", "manage", "simple"]),
    ],
    "strength": [
        (ABSENT, ["not very", "not that", "not really", "not strong",
                  "not intense", "not severe", "not likely", "unlikely",
                  "not at all", "mild", "slight", "weak", "little", "low",
                  "barely", "hardly", "rarely", "never", "small", "minor"]),
        (PRESENT, ["very", "really", "extremely", "strong", "intense",
                   "overwhelming", "severe", "high", "a lot", "terrible",
                   "awful", "huge", "likely", "certain", "always", "often",
                   "deeply", "completely", "too much"]),
    ],
    "recovery": [
        (PRESENT, ["not quick", "not recover", "don't recover",
                   "doesn't recover", "do not recover", "can't recover",
                   "hard to recover", "slow", "long time", "takes a while",
                   "take a while", "hour", "days", "linger", "struggle"]),
        (ABSENT, ["quick", "fast", "soon", "right away", "straight away",
                  "minute", "bounce back", "recover easily", "settle"]),
    ],
    "impact": [
        (ABSENT, ["no impact", "not affect", "doesn't affect", "does not affect",
                  "don't affect", "no effect", "not interfere",
                  "doesn't interfere", "not at all", "none"]),
        (PRESENT, ["affect", "interfere", "disrupt", "sleep", "stud",
                   "work", "concentrat", "focus", "relationship", "appetite",
                   "energy", "daily life", "performance", "grades"]),
    ],
    "avoidance": [
        (ABSENT, ["do not avoid", "don't avoid", "not avoid", "never avoid"]),
        (PRESENT, ["avoid", "skip", "stay away", "withdraw", "stay home",
                   "cancel", "escape", "hide"]),
    ],
    "coping": [
        (PRESENT, ["cannot cope", "can't cope", "can not cope", "not able",
                   "unable", "not cope", "struggle", "overwhelmed", "poor",
                   "hard to cope", "difficult to cope", "helpless"]),
        (ABSENT, ["cope well", "coping well", "manage", "handle", "able to",
                  "confident", "deal with it"]),
    ],
}


def _normalise(text):
    return str(text).lower().replace("’", "'").strip()


def _contains(text, phrase):
    # The phrase must start at the beginning of a word ("hard" does not match
    # "unhard"), but may continue ("affect" matches "affects").
    return re.search(r"(?<![a-z])" + re.escape(phrase), text) is not None


def kind_of(attribute):
    """The rule kind for an attribute, or None if it is only descriptive."""
    return ATTRIBUTE_KIND.get(attribute)


def rate(attribute, value):
    """Return PRESENT, ABSENT or NOT_RATED for one known value."""

    kind = kind_of(attribute)

    if kind is None or value is None:
        return NOT_RATED

    if isinstance(value, bool):
        return PRESENT if value else ABSENT

    if kind == "boolean":
        return NOT_RATED

    text = _normalise(value)

    for rating, phrases in RULES[kind]:
        if any(_contains(text, phrase) for phrase in phrases):
            return rating

    return NOT_RATED
