from pydantic import BaseModel, Field
from typing import Dict, Optional

class DependencyStatus(BaseModel):
    status: str = Field(..., description="healthy|unhealthy")
    response_time_ms: Optional[float] = Field(None, description="Round-trip latency")

class HealthResponse(BaseModel):
    service: str
    status: str
    dependencies: Dict[str, DependencyStatus] = Field(default_factory=dict)
