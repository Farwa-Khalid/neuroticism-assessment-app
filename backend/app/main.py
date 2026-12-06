"""
FastAPI application: the front door of the backend.

Purpose (Phase 2): start the server, allow the React app to call it, and
report whether the RAG engine is connected. Chat routes arrive in Phase 3.

Run from the backend folder:
    uvicorn app.main:app --reload --port 8000
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGIN
from app.rag_bridge import engine_status, load_engine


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "assessment-backend", **engine_status()}
