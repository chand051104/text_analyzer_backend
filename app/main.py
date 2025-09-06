from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.endpoints import auth, users, submissions, word_analysis

# Create FastAPI app
app = FastAPI(
    title=settings.project_name,
    version=settings.version,
    description="A backend system for text analysis and word frequency computation",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],  # React/Vue dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(submissions.router)
app.include_router(word_analysis.router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Text Analyzer Backend API",
        "version": settings.version,
        "docs_url": "/docs" if settings.debug else "Documentation not available in production",
        "health": "OK"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.version
    }
