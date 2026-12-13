from pydantic import BaseModel


class HealthCheckResponse(BaseModel):
    """Response payload for the service health-check endpoint."""

    status: str
    app_name: str
    version: str
    environment: str
    database: str
