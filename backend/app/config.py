"""
Settings for the integration backend.

Purpose: read the backend's own .env file once, so every other file asks
this one for settings. Nothing here knows about the RAG engine's logic.

The RAG engine comes from GitHub. sync_rag.py clones it into
backend/vendor/rag-engine, and every other file uses that folder.

Used by: rag_bridge.py, sync_rag.py and main.py
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent

# Do not use the optional "hub kernels" speed add-on of transformers. Some
# Windows policies block its compiled file, and the RAG engine does not need it.
os.environ["USE_HUB_KERNELS"] = "NO"

# backend/.env (not committed). Real environment variables win over the file.
load_dotenv(BACKEND_DIR / ".env")

RAG_REPO_URL = os.getenv(
    "RAG_REPO_URL",
    "https://github.com/Farwa-Khalid/RAG-Neuroticism-.git",
).strip()
RAG_REPO_BRANCH = os.getenv("RAG_REPO_BRANCH", "main").strip()

# Where the clone lives. Not committed (see .gitignore).
RAG_LOCAL_DIR = Path(
    os.getenv("RAG_LOCAL_DIR", "").strip()
    or BACKEND_DIR / "vendor" / "rag-engine"
)

# The embedding model is too big for GitHub, so it is copied in separately.
MODEL_SUBPATH = Path("neuroticism_module") / "mpnet_embedder" / "mpnet_embedder"

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").strip()

# Separate machine learning model (not part of the behavioural score).
# Lives in <project>/model/ next to the embedding model. Not committed.
NEUROTIC_MODEL_PATH = Path(
    os.getenv("NEUROTIC_MODEL_PATH", "").strip()
    or BACKEND_DIR.parent / "model" / "neurotic_model.pkl"
)

# If the model file is missing (for example in the Docker container), it is
# downloaded from this PRIVATE Hugging Face repository on first use. The token
# is never part of the image: it is read at run time, from HF_TOKEN or from
# the file Docker Compose mounts as a secret.
MODEL_REPO = os.getenv("MODEL_REPO", "fk-12/neuroticism-classifier").strip()
HF_TOKEN_FILE = Path(os.getenv("HF_TOKEN_FILE", "/run/secrets/HF_TOKEN").strip())
