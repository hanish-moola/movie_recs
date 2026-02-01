"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import CORS_ORIGINS
from api.db.connection import init_db, close_db
from api.routers import movies, auth, favorites, users, ratings, watchlist, comments


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for database initialization and cleanup."""
    # Startup: Initialize database connection pool
    await init_db()
    yield
    # Shutdown: Close database connection pool
    await close_db()


app = FastAPI(
    title="Movie Recommender API",
    description="REST API for the Movie Recommender application",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(movies.router)
app.include_router(auth.router)
app.include_router(favorites.router)
app.include_router(users.router)
app.include_router(ratings.router)
app.include_router(watchlist.router)
app.include_router(comments.router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
