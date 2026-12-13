"""
The ONLY file that touches the RAG repository.

Purpose: find the RAG engine (cloned from GitHub), make its `rag` package
importable, and hand the rest of the backend two plain functions:
start_conversation() and handle_message(state, text).

No assessment logic is written here. If the RAG repository changes, only
this file may need to change.

Used by: sessions.py and main.py (later phases)
"""

import sys
from pathlib import Path

from dotenv import load_dotenv

from app.config import MODEL_SUBPATH, RAG_LOCAL_DIR, RAG_REPO_URL

_engine = None  # filled in the first time load_engine() runs


class RagNotFoundError(RuntimeError):
    """The RAG repository folder is missing or wrong."""


def _find_rag_root():
    root = RAG_LOCAL_DIR.resolve()
    marker = root / "rag" / "assessment" / "chat_service.py"

    if not marker.exists():
        raise RagNotFoundError(
            "The RAG engine has not been fetched yet. Run: python sync_rag.py "
            f"(it clones {RAG_REPO_URL})."
        )

    model_dir = root / MODEL_SUBPATH

    if not model_dir.exists() or not any(model_dir.iterdir()):
        raise RagNotFoundError(
            "The embedding model is missing (it is too large for GitHub). "
            "Run: python sync_rag.py (it downloads the model)."
        )

    return root


def load_engine():
    """Import the RAG engine once and return its two entry functions."""

    global _engine

    if _engine is not None:
        return _engine

    root = _find_rag_root()

    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    # The clone from GitHub has no .env, so the key comes from backend/.env
    # (already loaded by config.py). A .env inside the clone is used if present.
    load_dotenv(root / ".env")

    from rag.assessment.chat_service import (  # noqa: E402
        handle_message,
        start_conversation,
    )

    # The engine loads its embedding model and indexes the knowledge base
    # on first use. Do it now (main.py calls this at startup), so the
    # first person to chat does not wait. Never raises: if retrieval is
    # unavailable the chatbot still works without passages.
    try:
        from rag.retrieval.semantic_retriever import warm_up  # noqa: E402
        warm_up()
    except ImportError:
        pass

    _engine = {
        "root": root,
        "start_conversation": start_conversation,
        "handle_message": handle_message,
    }

    return _engine


def engine_status():
    """Small dictionary for the health check. Never raises."""

    try:
        engine = load_engine()
        return {"rag_connected": True, "rag_root": str(engine["root"])}

    except Exception as error:  # report the problem instead of crashing
        return {"rag_connected": False, "error": str(error)}
