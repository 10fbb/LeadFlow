from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    settings = Settings(
        database_path=tmp_path / "test.db",
        admin_username="tester",
        admin_password="secret",
    )
    return TestClient(create_app(settings))


@pytest.fixture
def auth() -> tuple[str, str]:
    return ("tester", "secret")

