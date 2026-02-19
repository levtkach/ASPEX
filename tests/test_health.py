from fastapi.testclient import TestClient


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_response_type(client):
    response = client.get("/health")
    data = response.json()
    assert "status" in data
    assert data["status"] == "ok"
