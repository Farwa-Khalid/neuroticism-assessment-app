"""
Fetch (or update) the RAG engine from GitHub, then put the embedding model
in place.

Run from the backend folder:

    python sync_rag.py

1. Clones the engine from GitHub into backend/vendor/rag-engine
   (later runs just update it).
2. Copies the embedding model from the project's own model/mpnet_embedder
   folder into the clone. If that folder is missing, it downloads the public
   model (sentence-transformers/all-mpnet-base-v2) from Hugging Face.
"""

import shutil
import subprocess
import sys

from app.config import (
    BACKEND_DIR,
    MODEL_SUBPATH,
    RAG_LOCAL_DIR,
    RAG_REPO_BRANCH,
    RAG_REPO_URL,
)

MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"

# model/ sits at the project root, next to backend/ and frontend/
LOCAL_MODEL_DIR = BACKEND_DIR.parent / "model" / "mpnet_embedder"


def run(command):
    print(">", " ".join(str(part) for part in command))
    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        sys.exit(f"Command failed with code {result.returncode}.")

    return result.stdout.strip()


def find_model_files(folder):
    """Return the folder that holds config.json (it may be nested one level)."""

    if (folder / "config.json").exists():
        return folder

    for child in folder.iterdir():
        if child.is_dir() and (child / "config.json").exists():
            return child

    return None


def download_model(target):
    print(f"Downloading {MODEL_NAME} (about 438 MB)...")

    from sentence_transformers import SentenceTransformer

    SentenceTransformer(MODEL_NAME).save(str(target))


def main():
    if shutil.which("git") is None:
        sys.exit("Git is not installed or not on PATH.")

    if (RAG_LOCAL_DIR / ".git").exists():
        run(["git", "-C", RAG_LOCAL_DIR, "pull", "--ff-only"])
    else:
        RAG_LOCAL_DIR.parent.mkdir(parents=True, exist_ok=True)
        run([
            "git", "clone", "--branch", RAG_REPO_BRANCH,
            RAG_REPO_URL, RAG_LOCAL_DIR,
        ])

    print("Engine version:", run(["git", "-C", RAG_LOCAL_DIR, "log", "-1", "--oneline"]))

    target = RAG_LOCAL_DIR / MODEL_SUBPATH

    if target.exists() and any(target.iterdir()):
        print("Embedding model: found")
        return

    target.mkdir(parents=True, exist_ok=True)
    source = find_model_files(LOCAL_MODEL_DIR) if LOCAL_MODEL_DIR.exists() else None

    if source is not None:
        print("Copying model from", source)
        shutil.copytree(source, target, dirs_exist_ok=True)
    else:
        download_model(target)

    print("Embedding model: ready")


if __name__ == "__main__":
    main()