import pytest
from app.services.ai_engine import ai_engine

def test_haversine_distance():
    # Distance between two nearby coordinates (within ~150 meters)
    lat1, lon1 = 28.6139, 77.2090
    lat2, lon2 = 28.6145, 77.2095
    dist = ai_engine.haversine_distance(lat1, lon1, lat2, lon2)
    assert 50 < dist < 200

def test_nlp_categorization():
    text = "A massive pothole in the asphalt near the intersection has caused multiple accidents."
    category, confidence, summary = ai_engine.categorize_and_summarize(text)
    assert category == "Potholes"
    assert confidence >= 0.70
    assert "Potholes" in summary

def test_severity_assessment_critical():
    text = "Emergency: Major water pipe burst leading to flash flooding and submerged underpass with blocked highway."
    level, score, reason = ai_engine.assess_severity("Flooding", text)
    assert level in ["Critical", "High"]
    assert score >= 0.70

def test_severity_assessment_low():
    text = "Small plastic wrapper and dry leaf litter on the pavement corner."
    level, score, reason = ai_engine.assess_severity("Garbage", text)
    assert level in ["Low", "Medium"]

def test_duplicate_detection():
    existing = [
        {
            "id": 101,
            "title": "Huge pothole on 4th cross road",
            "description": "2 foot deep hole damaging vehicle tires",
            "category": "Potholes",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "status": "in_progress"
        }
    ]

    is_dup, parent_id, sim = ai_engine.check_duplicate(
        new_lat=28.6141,
        new_lng=77.2092,
        new_title="Deep road crater and pothole 4th cross",
        new_desc="Big hole damaging bikes and tires",
        new_category="Potholes",
        existing_complaints=existing,
        max_distance_meters=250.0
    )

    assert is_dup is True
    assert parent_id == 101
    assert sim >= 0.65
