"""
FastAPI Ticketing System - Main Application Entry Point
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import employees, tickets, assignments


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan events"""
    logger.info("🚀 Starting Ticketing System API")
    yield
    logger.info("🛑 Shutting down Ticketing System API")


# Create FastAPI app
app = FastAPI(
    title="Ticketing System API",
    description="A REST API for managing employee ticket assignments",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(employees.router, prefix="/api/v1", tags=["employees"])
app.include_router(tickets.router, prefix="/api/v1", tags=["tickets"])
app.include_router(assignments.router, prefix="/api/v1", tags=["assignments"])


@app.get("/", tags=["health"])
async def health_check() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "healthy", "message": "Ticketing System API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )