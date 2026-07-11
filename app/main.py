from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from app.api.routes import router
from app.api.auth import router as auth_router
from backend.database.db import engine
from backend.database import models
from backend.config.settings import SESSION_SECRET_KEY

# Initialize and create database tables if they do not exist
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="RepoSage API",
    description="Backend API for RepoSage repository search and query engine",
    version="1.0.0"
)

# Register Session Middleware
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET_KEY,
    session_cookie="reposage_session",
    max_age=3600 * 24, # 24 hours
    same_site="lax",
    https_only=False
)

# Add CORS support
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register endpoints under /api prefix
app.include_router(router, prefix="/api")
app.include_router(auth_router, prefix="/api/auth")


@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "RepoSage API Core",
        "docs_url": "/docs"
    }
