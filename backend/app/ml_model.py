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
import threading
import warnings

from app.config import MODEL_SUBPATH, NEUROTIC_MODEL_PATH, RAG_LOCAL_DIR

logger = logging.getLogger("assessment")

# Same minimum as the platform: very short text such as "yes" is not scored.
MIN_WORDS_FOR_ML = 4

_lock = threading.Lock()
_loaded = False
_classifier = None
_embedder = None


def _load():
    global _loaded, _classifier, _embedder

    with _lock:
        if _loaded:
            return

        _loaded = True  # try once; a failure is remembered, not retried

        try:
            if not NEUROTIC_MODEL_PATH.exists():
                logger.warning("ML model file not found; prediction is off")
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
