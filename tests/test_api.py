"""
Unit tests for FastAPI REST API endpoints
"""

from fastapi.testclient import TestClient
from server import app

client = TestClient(app)


def test_health_check_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "platform" in data


def test_research_endpoint_empty_query():
    response = client.post("/api/research", json={"query": "   ", "thread_id": "test"})
    assert response.status_code == 400
