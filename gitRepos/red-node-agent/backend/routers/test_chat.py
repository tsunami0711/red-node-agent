import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_chat_endpoint_exists():
    response = client.post("/api/chat", json={"message": "你好"})
    assert response.status_code == 200

def test_chat_returns_plan():
    response = client.post("/api/chat", json={"message": "分析 AI Agent 趋势"})
    data = response.json()
    assert data["type"] == "plan"
    assert "steps" in data["plan"]