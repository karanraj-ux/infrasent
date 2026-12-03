import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["ai_engine"] == "ready"

def test_get_departments():
    response = client.get("/api/departments")
    assert response.status_code == 200
    departments = response.json()
    assert len(departments) >= 8
    dept_names = [d["name"] for d in departments]
    assert "Roads & Infrastructure" in dept_names

def test_get_complaints_list():
    response = client.get("/api/complaints")
    assert response.status_code == 200
    complaints = response.json()
    assert len(complaints) >= 10
    first = complaints[0]
    assert "complaint_number" in first
    assert "category" in first
    assert "severity" in first
    assert "status" in first

def test_analytics_overview():
    response = client.get("/api/analytics/overview")
    assert response.status_code == 200
    overview = response.json()
    assert overview["total_complaints"] >= 10
    assert overview["resolution_rate_percent"] >= 0
    assert overview["duplicate_prevented_count"] >= 1

def test_ai_smart_classify():
    response = client.post(
        "/api/ai/smart-classify",
        data={"text": "Water pipeline burst near the apartment complex, clean water flooding the street."}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "Water leakage"
    assert data["recommended_department"]["code"] == "WATER"
