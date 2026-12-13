---
title: Neuroticism Assessment
emoji: 💬
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 8000
pinned: false
---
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

## Status

- Phase 1 inspection: done
- Phase 2 backend skeleton and engine connection: done
- Phase 3 chat routes, sessions, scoring: in progress
- Phase 4 frontend (landing page, agreement dialog, chat, results): done
- Phase 5-6 integration checks, deployment: pending
