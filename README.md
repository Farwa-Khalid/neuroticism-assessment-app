# Neuroticism Assessment App

Web app (React + FastAPI) around the RAG neuroticism assessment engine.
Research prototype only. It is not a diagnosis.

The engine lives in its own repo and is fetched by `backend/sync_rag.py`:
https://github.com/Farwa-Khalid/RAG-Neuroticism-.git

## Setup (Windows PowerShell)

Work only in one folder, for example `C:\dev\neuroticism-assessment-app`.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
Copy-Item .env.example .env      # then add GEMINI_API_KEY and GEMINI_MODEL
python sync_rag.py               # clones the engine, puts the model in place
python check_rag.py              # should end with PASS
python -m uvicorn app.main:app --reload --port 8000
```

Use `python -m pip` and `python -m uvicorn` if Windows blocks `pip.exe` or `uvicorn.exe`.

The embedding model (all-mpnet-base-v2) is too large for GitHub. Put its files in
`model/mpnet_embedder/` at the project root, or let `sync_rag.py` download it.

## Frontend (React + Vite + Tailwind)

```powershell
cd frontend
npm install
npm run dev        # http://localhost:5173 (needs the backend running on port 8000)
```

`package.json` swaps Rollup and esbuild for their WebAssembly versions, because some
Windows policies block the compiled ones. Fonts are installed from npm (no external requests).

## Run with Docker (public link)

Every push to `main` runs GitHub Actions (`.github/workflows/ci.yml`): the
backend tests and the frontend build, then, if both pass, a Docker image is
built and pushed to `ghcr.io/farwa-khalid/neuroticism-assessment-app`. The
image is public and holds nothing private: the ML model is downloaded from
the private Hugging Face repository when the app starts.

Needs Docker Desktop. Three files are not in git and must exist first:

- `backend/.env`: copy `backend/.env.example` and fill in `GEMINI_API_KEY`.
- `secrets/hf_token.txt`: a Hugging Face read token, the value only
  (`hf_...`), given to the running app to download the ML model.
- `secrets/ngrok.env`: one line, `NGROK_AUTHTOKEN=...` (from the ngrok
  dashboard), used only by the ngrok container.

```
docker compose pull              # download the newest image from ghcr.io
docker compose up -d             # start the app and ngrok
docker compose ps                # chatbot should show (healthy)
docker compose logs chatbot      # should include "Retrieval index built: 92 passages"
docker compose logs ngrok        # should show "started tunnel"
docker compose down              # stop everything
```

The public link is https://roast-tightwad-creatable.ngrok-free.dev (ngrok
free plan). It stays the same after restarts, but works only while this PC is
on and Docker is running. Visitors first see an ngrok notice page once and
click **Visit**. The free plan allows 20,000 requests and 1 GB per month.

To update after a push: wait until all three jobs in the Actions tab are
green, then run `docker compose pull` and `docker compose up -d` again. To go
back to an older version, replace `:latest` in `compose.yaml` with that
version's commit id tag (listed on the package page), then pull and start.

- The app is at http://localhost:8000 on this PC only.
- Usage limits (`LIMIT_SESSIONS_PER_HOUR`, `LIMIT_MESSAGES_PER_HOUR`,
  `LIMIT_MESSAGES_PER_DAY`) can be set in `backend/.env`.

## Status

- Phase 1 inspection: done
- Phase 2 backend skeleton and engine connection: done
- Phase 3 chat routes, sessions, scoring: done
- Phase 4 frontend (landing page, agreement dialog, chat, results): done
- Phase 5-6 integration checks, deployment: done
  - Backend tests and frontend build run in GitHub Actions on every push
  - Docker image published to ghcr.io; runs on this PC with Docker Compose
  - Public through ngrok, with per-visitor and daily usage limits
