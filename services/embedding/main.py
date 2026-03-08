"""Embedding service for generating vector embeddings."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sys
import os

# Add parent directory to path to import shared modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from shared.logging_config import configure_logging, get_logger
from shared.metrics import get_metrics, set_system_info
from shared.sentry_config import configure_sentry

# Configure structured logging
configure_logging(
    log_level=os.getenv("LOG_LEVEL", "INFO"),
    json_output=os.getenv("LOG_FORMAT", "json") == "json",
    service_name="embedding-service"
)
logger = get_logger(__name__)

# Placeholder - will be implemented in later tasks
app = FastAPI(title="Embedding Service")


@app.on_event("startup")
async def startup_event():
    """Initialize monitoring on startup."""
    logger.info("Starting Embedding Service...")
    
    # Configure Sentry
    configure_sentry(
        service_name="embedding-service",
        environment=os.getenv("ENVIRONMENT", "development"),
        release=os.getenv("RELEASE", "1.0.0")
    )
    
    # Set system info for metrics
    set_system_info(
        service_name="embedding-service",
        version="1.0.0",
        environment=os.getenv("ENVIRONMENT", "development")
    )
    
    logger.info("Embedding Service started successfully")


class EmbedRequest(BaseModel):
    """Request model for embedding generation."""
    texts: List[str]


class EmbedResponse(BaseModel):
    """Response model for embedding generation."""
    embeddings: List[List[float]]
    dimension: int


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "embedding"}


@app.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint.
    
    Exposes metrics for monitoring embedding generation performance.
    """
    from fastapi.responses import Response
    metrics_data = get_metrics()
    return Response(content=metrics_data, media_type="text/plain")


@app.post("/embed", response_model=EmbedResponse)
async def embed_texts(request: EmbedRequest):
    """Generate embeddings for texts."""
    # Placeholder - will be implemented in later tasks
    raise HTTPException(status_code=501, detail="Not implemented yet")
