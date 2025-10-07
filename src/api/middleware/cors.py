"""CORS middleware configuration."""
from fastapi.middleware.cors import CORSMiddleware


def add_cors_middleware(app) -> None:
    """Add CORS middleware to the app.
    
    Args:
        app: FastAPI application instance
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify allowed origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
