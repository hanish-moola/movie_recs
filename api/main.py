"""FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.config import CORS_ORIGINS
from api.routers import movies, auth, favorites, users, ratings, watchlist, comments

app = FastAPI(
    title="Movie Recommender API",
    description="REST API for the Movie Recommender application",
    version="1.0.0",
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
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
