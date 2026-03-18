"""Pydantic models for API request/response schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SensorReading(BaseModel):
    """Single sensor reading."""
    sensor_id: str
    timestamp: datetime
    status: int = Field(ge=0, le=1, description="0=off/bypassed, 1=active")
    location: str
    production_active: bool
    encrypted: bool = False


class BypassDetection(BaseModel):
    """Bypass detection result."""
    bypass_detected: bool
    confidence_score: float = Field(ge=0, le=1)
    affected_sensors: List[str]
    detection_timestamp: datetime
    alert_type: str  # "critical", "warning", "info"


class IncidentCreate(BaseModel):
    """Create a new incident."""
    sensor_ids: List[str]
    confidence_score: float
    alert_type: str
    line_stopped: bool


class IncidentResponse(BaseModel):
    """Incident response model."""
    id: int
    timestamp: datetime
    sensor_ids: List[str]
    confidence_score: float
    alert_type: str
    line_stopped: bool
    acknowledged: bool
    acknowledged_by: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class SystemStatus(BaseModel):
    """Overall system status."""
    status: str  # "running", "stopped", "alert"
    active_sensors: int
    total_sensors: int
    line_running: bool
    active_alerts: int
    last_update: datetime


class TriggerBypassRequest(BaseModel):
    """Request to manually trigger a bypass for demo."""
    sensor_id: str
    duration: int = Field(default=10, description="Duration in seconds")


class AcknowledgeIncidentRequest(BaseModel):
    """Acknowledge an incident."""
    acknowledged_by: str
    notes: Optional[str] = None
