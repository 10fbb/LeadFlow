from __future__ import annotations

from .config import get_settings
from .database import Database
from .repository import LeadRepository
from .schemas import LeadCreate


DEMO_LEADS = [
    LeadCreate(name="Анна", phone="+7 900 000-01-01", service="Telegram-бот", comment="Нужен бот для заявок", source="telegram"),
    LeadCreate(name="Максим", phone="+7 900 000-02-02", service="API-интеграция", comment="Связать сайт и CRM", source="website"),
    LeadCreate(name="Ольга", phone="+7 900 000-03-03", service="Автоматизация", comment="Отчёт каждое утро", source="website"),
]


def main() -> None:
    settings = get_settings()
    database = Database(settings.database_path)
    database.initialize()
    repository = LeadRepository(database)
    if repository.statistics()["total"]:
        print("Demo data skipped: database is not empty")
        return
    for item in DEMO_LEADS:
        repository.create(item)
    print("Demo leads created")


if __name__ == "__main__":
    main()

