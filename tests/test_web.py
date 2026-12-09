from __future__ import annotations


def test_landing_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "LeadFlow" in response.text


def test_web_form_creates_lead(client, auth):
    response = client.post(
        "/request",
        data={
            "name": "Анна",
            "phone": "+7 900 000-00-00",
            "service_name": "Автоматизация",
            "comment": "Тестовая заявка",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    leads = client.get("/api/leads", auth=auth).json()
    assert leads[0]["source"] == "website"

