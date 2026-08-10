"""
FastAPI Server Entrypoint for Nexus AI REST API
Run with: python server.py (or uvicorn server:app --reload)
Access Swagger Docs at: http://localhost:8000/docs
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router

# Initialize FastAPI App
app = FastAPI(
    title="🤖 Nexus AI Research Platform REST API",
    description="Enterprise REST API for Autonomous Multi-Agent Workflows, 2-Stage FlashRank RAG, and Stateful Memory.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS Middleware (Enables future React / Next.js / Streamlit UIs to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router)


if __name__ == "__main__":
    print("\n🚀 Starting Nexus AI FastAPI Server...")
    print("📖 Swagger UI Docs: http://localhost:8000/docs")
    print("📖 ReDoc Docs:      http://localhost:8000/redoc\n")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
