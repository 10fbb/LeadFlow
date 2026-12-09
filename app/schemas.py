from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .models import LEAD_STATUSES


class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(min_length=5, max_length=32)
    service: str = Field(min_length=2, max_length=120)
    comment: str = Field(default="", max_length=1000)
    source: str = Field(default="web", max_length=32)
    telegram_user_id: int | None = None

    @field_validator("name", "phone", "service")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("field cannot be empty")
        return value


class LeadStatusUpdate(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        if value not in LEAD_STATUSES:
            raise ValueError(f"status must be one of: {', '.join(LEAD_STATUSES)}")
        return value


class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str
    service: str
    comment: str
    source: str
    telegram_user_id: int | None
    status: str
    created_at: datetime
    updated_at: datetime

