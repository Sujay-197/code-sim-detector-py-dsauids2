"""Pydantic schemas for the /compare API request and response."""

from pydantic import BaseModel, Field
from typing import Dict, Optional


class CompareRequest(BaseModel):
    """Request body for the /compare endpoint."""
    code1: str = Field(..., min_length=1, description="First Python code snippet")
    code2: str = Field(..., min_length=1, description="Second Python code snippet")


class CompareResponse(BaseModel):
    """Response body for the /compare endpoint."""
    status: str = Field(
        default="success",
        description="Overall request status: 'success' or 'error'"
    )
    scores: Dict[str, float] = Field(
        default_factory=dict,
        description="Per-factor similarity scores, each in [0.0, 1.0]"
    )
    final_score: float = Field(
        default=0.0,
        description="Weighted sum of all factor scores"
    )
    errors: Dict[str, str] = Field(
        default_factory=dict,
        description="Map of factor name to error message for any degraded modules"
    )
