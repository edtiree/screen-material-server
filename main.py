"""YouTube Video Screen Material Generator - FastAPI Server."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routes import router

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Ensure DATA_DIR exists before StaticFiles is mounted
os.makedirs(DATA_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ensure required directories exist on startup."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(os.path.join(DATA_DIR, "temp"), exist_ok=True)
    yield


app = FastAPI(
    title="YouTube Video Screen Material Generator API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated files statically
app.mount("/files", StaticFiles(directory=DATA_DIR), name="files")

# API routes
app.include_router(router, prefix="/api")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "youtube-video-generator"}
