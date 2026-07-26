from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Session(str, Enum):
    morning = "morning"
    evening = "evening"


class Leg(str, Enum):
    """The four legs. Each is photographed once per session."""

    front_left = "front_left"
    front_right = "front_right"
    hind_left = "hind_left"
    hind_right = "hind_right"


class LegImageBase(BaseModel):
    horse_id: str
    captured_date: str = Field(description="Capture day, ISO date e.g. 2026-07-26")
    session: Session
    leg: Leg
    image_url: str = ""
    captured_by: str = ""
    reviewed: bool = False
    review_notes: str = ""


class LegImageCreate(LegImageBase):
    pass


class LegImageUpdate(BaseModel):
    image_url: str | None = None
    captured_by: str | None = None
    reviewed: bool | None = None
    review_notes: str | None = None
    session: Session | None = None
    leg: Leg | None = None
    captured_date: str | None = None


class LegImagePublic(LegImageBase):
    id: str
    horse_name: str = ""
    created_at: datetime | None = None
