from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


LEAD_STATUSES = ("new", "in_progress", "won", "lost")


@dataclass(slots=True)
class Lead:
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

