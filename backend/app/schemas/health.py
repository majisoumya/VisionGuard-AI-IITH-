from datetime import datetime, timezone
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for health status response."""
    status: str = Field(default="ok", description="Current service health status")
    app_name: str = Field(description="Name of the application")
    version: str = Field(description="Current version of the application")
    environment: str = Field(description="Running environment (development, staging, production)")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp of the health check"
    )
