from __future__ import annotations

from datetime import UTC, datetime

from .database import Database
from .models import Lead
from .schemas import LeadCreate


class LeadRepository:
    def __init__(self, database: Database) -> None:
        self.database = database

    def create(self, data: LeadCreate) -> Lead:
        now = datetime.now(UTC).isoformat()
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO leads (
                    name, phone, service, comment, source,
                    telegram_user_id, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'new', ?, ?)
                """,
                (
                    data.name,
                    data.phone,
                    data.service,
                    data.comment.strip(),
                    data.source,
                    data.telegram_user_id,
                    now,
                    now,
                ),
            )
            lead_id = int(cursor.lastrowid)
        lead = self.get(lead_id)
        if lead is None:
            raise RuntimeError("created lead not found")
        return lead

    def get(self, lead_id: int) -> Lead | None:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM leads WHERE id = ?", (lead_id,)
            ).fetchone()
        return _to_lead(row) if row else None

    def list(self, status: str | None = None, limit: int = 100) -> list[Lead]:
        query = "SELECT * FROM leads"
        params: list[object] = []
        if status:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self.database.connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [_to_lead(row) for row in rows]

    def update_status(self, lead_id: int, status: str) -> Lead | None:
        now = datetime.now(UTC).isoformat()
        with self.database.connect() as connection:
            result = connection.execute(
                "UPDATE leads SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, lead_id),
            )
            if result.rowcount == 0:
                return None
        return self.get(lead_id)

    def statistics(self) -> dict[str, int]:
        with self.database.connect() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS count FROM leads GROUP BY status"
            ).fetchall()
        stats = {"new": 0, "in_progress": 0, "won": 0, "lost": 0}
        for row in rows:
            stats[str(row["status"])] = int(row["count"])
        stats["total"] = sum(stats.values())
        return stats


def _to_lead(row) -> Lead:
    return Lead(
        id=int(row["id"]),
        name=str(row["name"]),
        phone=str(row["phone"]),
        service=str(row["service"]),
        comment=str(row["comment"]),
        source=str(row["source"]),
        telegram_user_id=row["telegram_user_id"],
        status=str(row["status"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )

