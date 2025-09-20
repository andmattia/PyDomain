import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from database import engine

# Add PyDomain framework to Python path
sys.path.insert(0, '/Users/andmattia/repos/PyDomain')

from api.books import router as books_router
from api.members import router as members_router
from api.circulation import router as circulation_router
from api.auth import router as auth_router
from api.statistics import router as statistics_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    yield
    # Cleanup
    await engine.dispose()


# Create FastAPI application
app = FastAPI(
    title="Biblios Library Management System",
    description="A complete library management system built with PyDomain Framework",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(books_router, prefix="/api/books", tags=["Books"])
app.include_router(members_router, prefix="/api/members", tags=["Members"])
app.include_router(circulation_router, prefix="/api/circulation", tags=["Circulation"])
app.include_router(statistics_router, prefix="/api/statistics", tags=["Statistics"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Biblios Library Management System",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)