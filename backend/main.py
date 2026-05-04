"""FastAPI application entry point for the Code Similarity Detection System."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.models import CompareRequest, CompareResponse
from backend.core.aggregator import aggregate

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)

# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Code Similarity Detection API",
    description="Compares two Python code snippets across 5 similarity factors.",
    version="1.0.0",
)

# CORS — allow the frontend origin (served from file or local server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.post("/compare", response_model=CompareResponse)
async def compare_code(request: CompareRequest) -> CompareResponse:
    """Accept two Python code snippets and return similarity scores."""
    return aggregate(request.code1, request.code2)


@app.get("/health")
async def health():
    """Simple health-check endpoint."""
    return {"status": "ok"}

# Mount the frontend directory as static files so it can be served by the backend
frontend_path = Path(__file__).parent.parent / "frontend"
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
