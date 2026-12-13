# ============ Stage 1: build the React frontend ============
# A temporary image with Node.js. Thrown away after the build.
FROM node:24-slim AS frontend
WORKDIR /frontend

# Packages first (cached), then the code. Same idea as Phase 1.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build
# ============ Stage 2: the final image (Python backend) ============
FROM python:3.12-slim
WORKDIR /app

# git is needed to download the RAG engine during the build.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r backend/requirements.txt

# Embedding model (public, 438 MB) from Hugging Face, saved to /opt/mpnet.
# Its own layer: downloaded once, then cached. The download cache is deleted
# in the SAME step, otherwise it would stay inside the layer.
# chmod: the files are saved by root as "only root may read", but the app
# runs as a normal user, so everyone must be allowed to read them.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-mpnet-base-v2').save('/opt/mpnet')" \
 && rm -rf /root/.cache/huggingface \
 && chmod -R a+rX /opt/mpnet

# RAG engine from its public GitHub repository.
ARG RAG_REPO_URL=https://github.com/Farwa-Khalid/RAG-Neuroticism-.git
ARG RAG_REPO_BRANCH=feature/neuroticism-app-integration

# This small file changes whenever the branch gets a new commit, which makes
# Docker redo the clone below instead of reusing an old cached copy.
ADD https://api.github.com/repos/Farwa-Khalid/RAG-Neuroticism-/git/refs/heads/${RAG_REPO_BRANCH} /tmp/rag-version.json

# Download the engine, then link the model to where the engine expects it.
RUN git clone --depth 1 --branch "$RAG_REPO_BRANCH" "$RAG_REPO_URL" backend/vendor/rag-engine \
 && mkdir -p backend/vendor/rag-engine/neuroticism_module/mpnet_embedder \
 && ln -s /opt/mpnet backend/vendor/rag-engine/neuroticism_module/mpnet_embedder/mpnet_embedder

# Your backend code (vendor is excluded by .dockerignore).
COPY backend/ backend/

# The ML model is PRIVATE, so it is NOT in this image: the image only holds
# public things and can safely be public. The app downloads the model into
# /app/model when it starts, with a token given at run time (compose.yaml).

COPY --from=frontend /frontend/dist /app/frontend/dist
ENV FRONTEND_DIST=/app/frontend/dist

WORKDIR /app/backend

# Run as a normal user (ID 1000), not root. Hugging Face requires this,
# and it is a good security habit anywhere.
RUN useradd -m -u 1000 user \
 && mkdir -p /app/model \
 && chown user /app/model          # the app saves the downloaded model here
USER user
ENV HOME=/home/user

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]