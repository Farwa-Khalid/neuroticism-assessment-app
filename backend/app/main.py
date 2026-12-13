"""
FastAPI application: the front door of the backend.

Purpose: start the server, allow the React app to call it, report whether
the RAG engine is connected, and mount the chat routes from routes.py.

Run from the backend folder:
    uvicorn app.main:app --reload --port 8000
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGIN
from app.rag_bridge import engine_status, load_engine
from app.routes import router


@asynccontextmanager
async def lifespan(app):
    # Load the RAG engine once at startup so the first user is not kept waiting.
    # A problem is reported by /api/health, and does not stop the server.
    try:
        load_engine()
    except Exception as error:
        print(f"RAG engine could not be loaded: {error}")
    yield


app = FastAPI(title="Neuroticism Assessment API", lifespan=lifespan)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "assessment-backend", **engine_status()}


# Production: also serve the built React app from this server, so one
# container holds the whole application. Only active when FRONTEND_DIST
# is set (the Dockerfile sets it); in development Vite serves the frontend.
import os
from pathlib import Path

from fastapi.staticfiles import StaticFiles

FRONTEND_DIST = os.getenv("FRONTEND_DIST")

if FRONTEND_DIST and Path(FRONTEND_DIST).is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")