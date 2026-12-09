from __future__ import annotations


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_list_and_update_lead(client, auth):
    created = client.post(
        "/api/leads",
        json={
            "name": "Тестовый клиент",
            "phone": "+7 900 000-00-00",
            "service": "Telegram-бот",
            "comment": "Нужна консультация",
            "source": "test",
        },
    )
    assert created.status_code == 201
    lead_id = created.json()["id"]
    assert created.json()["status"] == "new"

    listed = client.get("/api/leads", auth=auth)
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    updated = client.patch(
        f"/api/leads/{lead_id}", json={"status": "won"}, auth=auth
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "won"


def test_admin_requires_authentication(client):
    response = client.get("/admin")
    assert response.status_code == 401


def test_invalid_status_is_rejected(client, auth):
    created = client.post(
        "/api/leads",
        json={"name": "Client", "phone": "12345", "service": "API"},
    )
    response = client.patch(
        f"/api/leads/{created.json()['id']}",
        json={"status": "unknown"},
        auth=auth,
    )
    assert response.status_code == 422

