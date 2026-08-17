"""
Job & Course Skill Analyzer — FastAPI backend entry point.

Run it from the backend folder with:
    uvicorn app.main:app --reload

Interactive API docs: http://localhost:8000/docs
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load backend/.env so OPENROUTER_API_KEY and SECRET_KEY are available.
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BACKEND_DIR, ".env"))

from .database import Base, engine
from .routes import analysis_routes, auth_routes, subscription_routes, users_routes

# Create the SQLite tables (users, analyses) on first startup.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job & Course Skill Analyzer API",
    description=(
        "AI-powered skill analysis for jobs and courses using OpenRouter. "
        "JWT authentication, a 3-free-analysis limit, and analysis history."
    ),
    version="1.0.0",
)

# Allow the Vite dev server to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/auth", tags=["auth"])
app.include_router(users_routes.router, prefix="/users", tags=["users"])
app.include_router(analysis_routes.router, prefix="/analysis", tags=["analysis"])
app.include_router(subscription_routes.router, prefix="/subscription", tags=["subscription"])


@app.get("/", tags=["health"])
def root():
    return {
        "message": "Job & Course Skill Analyzer API is running.",
        "docs": "/docs",
    }
