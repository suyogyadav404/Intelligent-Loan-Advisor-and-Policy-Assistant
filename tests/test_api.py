from fastapi.testclient import TestClient

from backend.api import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


def test_stats_endpoint():
    with TestClient(app) as client:
        response = client.get("/stats")
        assert response.status_code == 200
        assert "total_chunks" in response.json()


def test_products_endpoint():
    with TestClient(app) as client:
        response = client.get("/products")
        assert response.status_code == 200
        assert isinstance(response.json().get("products"), list)
