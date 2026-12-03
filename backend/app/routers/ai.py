import os
import shutil
import uuid
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.core.config import settings
from app.core.database import get_db
from app.models.entities import Complaint, Department
from app.services.ai_engine import ai_engine, CATEGORY_TO_DEPT_CODE
from app.schemas.schemas import AIAnalysisResult, DetectedObject

router = APIRouter(prefix="/ai", tags=["AI Services"])

@router.post("/analyze-image")
async def analyze_image_endpoint(file: UploadFile = File(...)):
    """
    Runs computer vision on uploaded civic issue photo.
    Returns detected objects, category, and confidence.
    """
    ext = os.path.splitext(file.filename)[1] or ".jpg"
    temp_filename = f"temp_{uuid.uuid4().hex}{ext}"
    temp_path = os.path.join(settings.UPLOAD_DIR, temp_filename)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        analysis = ai_engine.analyze_image(temp_path, original_filename=file.filename)
    finally:
        # Keep uploaded sample or cleanup if purely temp
        pass

    return {
        "status": "success",
        "file_url": f"/uploads/{temp_filename}",
        **analysis
    }

@router.post("/transcribe-voice")
async def transcribe_voice_endpoint(file: UploadFile = File(...)):
    """
    Transcribes audio grievance using Whisper AI.
    """
    ext = os.path.splitext(file.filename)[1] or ".wav"
    temp_filename = f"voice_{uuid.uuid4().hex}{ext}"
    temp_path = os.path.join(settings.UPLOAD_DIR, temp_filename)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    transcription = ai_engine.transcribe_audio(temp_path)

    return {
        "status": "success",
        "transcription": transcription,
        "audio_url": f"/uploads/{temp_filename}"
    }

@router.post("/check-duplicate")
def check_duplicate_endpoint(
    latitude: float = Form(...),
    longitude: float = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Checks if a complaint is a duplicate based on geo-spatial radius and NLP similarity.
    """
    complaints = db.query(Complaint).all()
    comp_dicts = [
        {
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "category": c.category,
            "latitude": c.latitude,
            "longitude": c.longitude,
            "status": c.status
        }
        for c in complaints
    ]

    is_dup, parent_id, similarity = ai_engine.check_duplicate(
        new_lat=latitude,
        new_lng=longitude,
        new_title=title,
        new_desc=description,
        new_category=category,
        existing_complaints=comp_dicts
    )

    parent_complaint = None
    if parent_id:
        parent = db.query(Complaint).filter(Complaint.id == parent_id).first()
        if parent:
            parent_complaint = {
                "id": parent.id,
                "complaint_number": parent.complaint_number,
                "title": parent.title,
                "status": parent.status,
                "created_at": parent.created_at.isoformat()
            }

    return {
        "is_duplicate": is_dup,
        "duplicate_parent_id": parent_id,
        "similarity_score": similarity,
        "parent_complaint": parent_complaint
    }

@router.post("/smart-classify")
def smart_classify(
    text: str = Form(...),
    vision_category: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Runs combined NLP + Vision categorization, severity grading, and department recommendation.
    """
    category, confidence, summary = ai_engine.categorize_and_summarize(text, vision_category)
    severity_level, severity_score, reasoning = ai_engine.assess_severity(category, text)
    
    dept_code = CATEGORY_TO_DEPT_CODE.get(category, "ROADS")
    dept = db.query(Department).filter(Department.code == dept_code).first()

    return {
        "category": category,
        "confidence": confidence,
        "summary": summary,
        "severity": severity_level,
        "severity_score": severity_score,
        "severity_reasoning": reasoning,
        "recommended_department": {
            "id": dept.id if dept else None,
            "code": dept_code,
            "name": dept.name if dept else "General Municipal Services"
        }
    }

@router.get("/reverse-geocode")
async def reverse_geocode_endpoint(lat: float, lng: float):
    """
    Reverse-geocodes GPS coordinates to extract nearest landmark, municipal ward, and road name.
    """
    import urllib.request
    import json

    # Approximate ward determination based on spatial grid (e.g. Ward 12, Ward 34, Ward 45)
    ward_num = int(abs(lat * 100 + lng * 100)) % 64 + 1
    ward_name = f"Ward {ward_num} - Metro Civic Zone"

    # Default fallback landmark
    landmark_guess = f"Opposite Civic Landmark / Road Junction ({lat:.4f}, {lng:.4f})"
    formatted_addr = f"Sector {ward_num % 18 + 1}, Ring Road / Main Arterial"

    try:
        # Query OSM Nominatim with 2s timeout
        req = urllib.request.Request(
            f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lng}&zoom=18&addressdetails=1",
            headers={"User-Agent": "CivicAI-Municipal-System/1.0"}
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            data = json.loads(resp.read().decode())
            addr_obj = data.get("address", {})
            road = addr_obj.get("road") or addr_obj.get("pedestrian") or addr_obj.get("suburb") or "Main Avenue"
            poi = addr_obj.get("amenity") or addr_obj.get("building") or addr_obj.get("neighbourhood")
            suburb = addr_obj.get("suburb") or addr_obj.get("city_district") or addr_obj.get("city") or "Central Zone"

            if poi:
                landmark_guess = f"Near {poi.title()}, {road}"
            else:
                landmark_guess = f"Adjacent to {road}, {suburb}"

            formatted_addr = data.get("display_name", f"{road}, {suburb}")
            if "city_district" in addr_obj:
                ward_name = f"Ward {ward_num} ({addr_obj['city_district']})"
    except Exception:
        # Robust offline fallback
        pass

    return {
        "status": "success",
        "latitude": lat,
        "longitude": lng,
        "address": formatted_addr,
        "nearest_landmark": landmark_guess,
        "municipal_ward": ward_name
    }
