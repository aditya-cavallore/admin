from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Intensity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TrainingBase(BaseModel):
    horse_id: str
    date: str = Field(description="Session day, ISO date e.g. 2026-07-26")
    activity: str = ""  # flatwork, jumping, gallop, hack, rest, ...
    duration_min: int = 0
    intensity: Intensity = Intensity.medium
    trainer: str = ""
    notes: str = ""


class TrainingCreate(TrainingBase):
    pass


class TrainingUpdate(BaseModel):
    date: str | None = None
    activity: str | None = None
    duration_min: int | None = None
    intensity: Intensity | None = None
    trainer: str | None = None
    notes: str | None = None


class TrainingPublic(TrainingBase):
    id: str
    horse_name: str = ""
    created_at: datetime | None = None
