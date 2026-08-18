from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_health(): assert client.get("/health").status_code == 200
def test_models(): assert len(client.get("/models").json()["models"]) == 3
def test_route_explains_decision():
    response = client.post("/route", json={"prompt": "Summarize this note", "minimum_quality": .7})
    assert response.status_code == 200 and len(response.json()["reason"]) >= 4
def test_generate():
    response = client.post("/generate", json={"prompt": "Extract names and dates", "minimum_quality": .7})
    assert response.status_code == 200 and response.json()["metrics_kind"].startswith("mock")
def test_metrics(): assert client.get("/metrics").status_code == 200
