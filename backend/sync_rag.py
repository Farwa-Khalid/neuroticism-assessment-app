"""
Fetch (or update) the RAG engine from GitHub.

Run from the backend folder:

    python sync_rag.py

First run: clones the engine from GitHub, then downloads the embedding model
(sentence-transformers/all-mpnet-base-v2, about 438 MB, from Hugging Face)
into the clone. The model is too large for GitHub. Later runs only update
the engine. Nothing is read from any other folder on this computer.

    python sync_rag.py --no-model      skip the model download
"""

import argparse
import shutil
import subprocess
import sys

from app.config import (
    MODEL_SUBPATH,
    RAG_LOCAL_DIR,
    RAG_REPO_BRANCH,
    RAG_REPO_URL,
)


MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"


def run(command):
    print(">", " ".join(str(part) for part in command))
    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        sys.exit(f"Command failed with code {result.returncode}.")

    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--no-model",
        action="store_true",
        help="Do not download the embedding model.",
    )
    args = parser.parse_args()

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

    model_dir = RAG_LOCAL_DIR / MODEL_SUBPATH

    if model_dir.exists() and any(model_dir.iterdir()):
        print("Embedding model: found")
        return

    if args.no_model:
        print("Embedding model: MISSING (skipped by --no-model).")
        return

    download_model(model_dir)
    print("Embedding model: downloaded")


def download_model(model_dir):
    """Download the public base model once and save it where the engine looks."""

    print(f"Downloading {MODEL_NAME} (about 438 MB). This can take a few minutes...")

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME)
    model_dir.mkdir(parents=True, exist_ok=True)
    model.save(str(model_dir))


if __name__ == "__main__":
    main()
