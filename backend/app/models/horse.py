from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class HorseStatus(str, Enum):
    active = "active"
    injured = "injured"
    resting = "resting"
    retired = "retired"


class HorseBase(BaseModel):
    name: str = Field(min_length=1)
    breed: str = ""
    sex: str = ""  # mare, stallion, gelding
    birth_year: int | None = None
    owner: str = ""  # owning trainer / stable contact
    barn: str = ""
    discipline: str = ""  # dressage, showjumping, racing, ...
    status: HorseStatus = HorseStatus.active
    tags: list[str] = Field(default_factory=list)
    notes: str = ""


class HorseCreate(HorseBase):
    pass


class HorseUpdate(BaseModel):
    name: str | None = None
    breed: str | None = None
    sex: str | None = None
    birth_year: int | None = None
    owner: str | None = None
    barn: str | None = None
    discipline: str | None = None
    status: HorseStatus | None = None
    tags: list[str] | None = None
    notes: str | None = None


class HorsePublic(HorseBase):
    id: str
    image_count: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None
