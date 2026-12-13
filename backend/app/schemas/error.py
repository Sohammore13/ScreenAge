from typing import Any, Optional

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Consistent error response payload returned across the API."""

    error: str
    message: str
    details: Optional[Any] = None
