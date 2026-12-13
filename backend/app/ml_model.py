"""
Separate machine learning prediction.

Purpose: run model/neurotic_model.pkl (a scikit-learn LogisticRegression that
takes a 768-number mpnet sentence embedding) on what the person typed, and
return a probability for class 1.

Rules:
  - It is shown as its own card. It is never used in the behavioural score.
  - If anything is missing or fails, it returns None and the app carries on.
  - The model and the embedder load once, on first use, not at start-up.
  - Matches the platform's neuroticism_model.py (joblib classifier on an mpnet
    embedding, probability of class 1). Unlike the platform, which scores one
    reply at a time, all of the person's messages are joined into one text,
    because the model was trained on longer texts.

Used by: routes.py (result route)
"""

import logging
import os
import threading
import warnings

from app.config import (
    HF_TOKEN_FILE,
    MODEL_REPO,
    MODEL_SUBPATH,
    NEUROTIC_MODEL_PATH,
    RAG_LOCAL_DIR,
)

logger = logging.getLogger("assessment")

# The model was trained on essays of 33 to 2500 words, so very short text is
# not scored at all.
MIN_WORDS_FOR_ML = 50

# Reading bands, taken from the validation notebook (FYP_Model):
#   - neutral sentences such as "I'm fine" scored up to 0.65
#   - clearly positive sentences scored 0.28 to 0.31
# So only values at the ends mean anything, and the middle means "no signal".
LOW_CUTOFF = 0.35
HIGH_CUTOFF = 0.65

_lock = threading.Lock()
_loaded = False
_classifier = None
_embedder = None


def _hf_token():
    """The Hugging Face token: the HF_TOKEN variable, or the secret file."""

    token = os.getenv("HF_TOKEN", "").strip()

    if not token and HF_TOKEN_FILE.is_file():
        token = HF_TOKEN_FILE.read_text(encoding="utf-8").strip()

    return token or None


def _download_model():
    """
    Fetch the model from the private Hugging Face repository. Used when the
    file is missing, as in the Docker image, which must not contain it.
    """

    token = _hf_token()

    if not token:
        logger.warning("ML model file not found and no Hugging Face token; prediction is off")
        return False

    from huggingface_hub import hf_hub_download

    hf_hub_download(
        MODEL_REPO,
        NEUROTIC_MODEL_PATH.name,
        local_dir=NEUROTIC_MODEL_PATH.parent,
        token=token,
    )
    logger.info("ML model downloaded")
    return True


def _load():
    global _loaded, _classifier, _embedder

    with _lock:
        if _loaded:
            return

        _loaded = True  # try once; a failure is remembered, not retried

        try:
            if not NEUROTIC_MODEL_PATH.exists() and not _download_model():
                return

            import joblib
            from sentence_transformers import SentenceTransformer

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # scikit-learn version notice
                classifier = joblib.load(NEUROTIC_MODEL_PATH)

            if getattr(classifier, "n_features_in_", None) != 768:
                logger.warning("ML model does not take 768 features; prediction is off")
                return

            embedder = SentenceTransformer(str(RAG_LOCAL_DIR / MODEL_SUBPATH), device="cpu")

            _classifier, _embedder = classifier, embedder
            logger.info("ML model loaded")
        except Exception:
            logger.exception("ML model could not be loaded; prediction is off")


def predict(user_texts):
    """Return {"neurotic_probability": float, "words": int} or None."""

    text = " ".join(t.strip() for t in user_texts if t and t.strip())

    if len(text.split()) < MIN_WORDS_FOR_ML:
        return None

    _load()

    if _classifier is None or _embedder is None:
        return None

    try:
        vector = _embedder.encode([text])
        probability = float(_classifier.predict_proba(vector)[0][1])
        return {"neurotic_probability": probability, "words": len(text.split())}
    except Exception:
        logger.exception("ML prediction failed")
        return None


def build_reading(prediction, topics_with_evidence):
    """
    Turn the raw prediction into something safe to show.

    Shown only when the conversation found real evidence for at least one
    topic. The result is a band, never a "neurotic / non-neurotic" label.
    The raw probability stays in the data but the page does not print it.
    """

    if not prediction or topics_with_evidence < 1:
        return None

    probability = prediction["neurotic_probability"]

    if probability <= LOW_CUTOFF:
        band = "away"
    elif probability >= HIGH_CUTOFF:
        band = "slight"
    else:
        band = "none"

    return {
        "band": band,
        "words": prediction["words"],
        "neurotic_probability": probability,
    }
