"""
main.py
TwinNet FastAPI application entry point.
"""

import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from routers import network, incidents
from services.network_engine import load_topology


app = FastAPI(
    title="TwinNet API",
    description="Digital Twin Platform for Telecom Networks",
    version="1.0.0",
)

# CORS — allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load topology on startup
@app.on_event("startup")
async def startup():
    load_topology()
    print("✅ TwinNet API started — topology loaded.")


# Routers
app.include_router(network.router)
app.include_router(incidents.router)


@app.get("/")
def root():
    return {
        "service": "TwinNet API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}