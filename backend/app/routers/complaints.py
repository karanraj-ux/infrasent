import os
import shutil
import uuid
import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Body, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.config import settings
from app.core.database import get_db
from app.models.entities import (
    Complaint,
    ComplaintUpvote,
    ComplaintMedia,
    AIResult,
    Department,
    Officer,
    User,
    AuditLog
)
from app.schemas.schemas import (
    ComplaintResponse,
    ComplaintUpdateStatus,
    ComplaintAssignOfficer,
    ComplaintResolution,
    AuditLogResponse
)
from app.services.ai_engine import ai_engine, CATEGORY_TO_DEPT_CODE
from app.services.audit_service import log_action
from app.services.notification_service import send_notification
from app.routers.auth import get_current_user

router = APIRouter(prefix="/complaints", tags=["Complaints"])

@router.get("", response_model=List[ComplaintResponse])
def get_complaints(
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    department_id: Optional[int] = Query(None),
    officer_id: Optional[int] = Query(None),
    citizen_id: Optional[int] = Query(None),
    severity: Optional[str] = Query(None),
    is_duplicate: Optional[bool] = Query(None),
    is_community_verified: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Complaint)

    if status:
        query = query.filter(Complaint.status == status)
    if category:
        query = query.filter(Complaint.category == category)
    if department_id:
        query = query.filter(Complaint.department_id == department_id)
    if officer_id:
        query = query.filter(Complaint.officer_id == officer_id)
    if citizen_id:
        query = query.filter(Complaint.citizen_id == citizen_id)
    if severity:
        query = query.filter(Complaint.severity == severity)
    if is_community_verified is not None:
        query = query.filter(Complaint.is_community_verified == is_community_verified)
    if is_duplicate is not None:
        if is_duplicate:
            query = query.filter(Complaint.duplicate_of_id.isnot(None))
        else:
            query = query.filter(Complaint.duplicate_of_id.is_(None))
    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (Complaint.title.ilike(search_fmt)) |
            (Complaint.description.ilike(search_fmt)) |
            (Complaint.complaint_number.ilike(search_fmt)) |
            (Complaint.address.ilike(search_fmt))
        )

    results = query.order_by(Complaint.created_at.desc()).all()
    now = datetime.datetime.utcnow()
    dirty = False
    for c in results:
        if c.status != "resolved" and c.expected_resolution_at:
            if now > c.expected_resolution_at:
                c.is_overdue = True
                delta = now - c.expected_resolution_at
                c.overdue_hours = round(delta.total_seconds() / 3600.0, 1)
                # Indian administrative escalation tiers:
                if c.overdue_hours > 72:
                    c.escalation_level = 3  # Zonal Municipal Commissioner
                elif c.overdue_hours > 24:
                    c.escalation_level = 2  # Executive Engineer
                else:
                    c.escalation_level = 1  # Field Junior Engineer
                
                # Penalty Credit Decay (-15 Credits / Day overdue)
                days_overdue = int(c.overdue_hours // 24) + 1
                calculated_penalty = days_overdue * 15
                if c.officer_id and calculated_penalty > (c.penalty_credits_deducted or 0):
                    diff = calculated_penalty - (c.penalty_credits_deducted or 0)
                    c.penalty_credits_deducted = calculated_penalty
                    off = db.query(Officer).filter(Officer.id == c.officer_id).first()
                    if off:
                        off.performance_credits = max(0, off.performance_credits - diff)
                        off.penalty_deductions = (off.penalty_deductions or 0) + diff
                    dirty = True
            else:
                c.is_overdue = False
                c.overdue_hours = 0.0

        # Anonymize whistleblower citizen identity to protect from local retaliation
        if c.is_anonymous and c.citizen:
            c.citizen.full_name = f"Whistleblower Citizen #{c.id * 17 % 899 + 101}"
            c.citizen.email = "identity.protected@civicai.gov"
            c.citizen.phone = "+91-Confidential"

    if dirty:
        db.commit()

    return results

@router.post("", response_model=ComplaintResponse)
async def create_complaint(
    title: str = Form(...),
    description: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    address: Optional[str] = Form(None),
    landmark: Optional[str] = Form(None),
    nearest_landmark: Optional[str] = Form(None),
    municipal_ward: Optional[str] = Form(None),
    is_live_capture: Optional[bool] = Form(False),
    is_anonymous: Optional[bool] = Form(False),
    manual_category: Optional[str] = Form(None),
    manual_severity: Optional[str] = Form(None),
    media_file: Optional[UploadFile] = File(None),
    audio_file: Optional[UploadFile] = File(None),
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits a new civic complaint with Anti-Fake Guardrail verification,
    Vision analysis, Speech-to-text, Deduplication, and Civic Karma credits.
    """
    user_id = current_user.id if current_user else 1
    user = db.query(User).filter(User.id == user_id).first()

    # 1. Process Audio if uploaded
    transcription_text = ""
    audio_url = None
    if audio_file:
        a_ext = os.path.splitext(audio_file.filename)[1] or ".wav"
        a_name = f"voice_{uuid.uuid4().hex}{a_ext}"
        a_path = os.path.join(settings.UPLOAD_DIR, a_name)
        with open(a_path, "wb") as buf:
            shutil.copyfileobj(audio_file.file, buf)
        audio_url = f"/uploads/{a_name}"
        transcription_text = ai_engine.transcribe_audio(a_path)
        if transcription_text and not description:
            description = transcription_text

    # 2. Process Image with Strict Anti-Fake Guardrails
    image_url = None
    vision_category = None
    vision_detected_objects = []
    vision_confidence = 0.85
    raw_vision_meta = {}
    is_valid_civic = True
    guardrail_status = "VERIFIED_CIVIC"
    guardrail_warning = None

    if media_file:
        m_ext = os.path.splitext(media_file.filename)[1] or ".jpg"
        m_name = f"issue_{uuid.uuid4().hex}{m_ext}"
        m_path = os.path.join(settings.UPLOAD_DIR, m_name)
        with open(m_path, "wb") as buf:
            shutil.copyfileobj(media_file.file, buf)
        image_url = f"/uploads/{m_name}"

        vision_analysis = ai_engine.analyze_image(m_path, original_filename=media_file.filename)
        is_valid_civic = vision_analysis.get("is_valid_civic", True)
        guardrail_status = vision_analysis.get("guardrail_status", "VERIFIED_CIVIC")
        guardrail_warning = vision_analysis.get("guardrail_warning")
        vision_category = vision_analysis.get("detected_category")
        vision_detected_objects = vision_analysis.get("detected_objects", [])
        vision_confidence = vision_analysis.get("confidence", 0.5)
        raw_vision_meta = vision_analysis

    # 3. Categorize and Assess Severity
    full_text = f"{title} {description} {transcription_text}".strip()
    ai_category, ai_cat_conf, ai_summary = ai_engine.categorize_and_summarize(full_text, vision_category)
    
    # Priority: manual if valid, otherwise AI category
    final_category = manual_category if manual_category else (vision_category if is_valid_civic and vision_category else ai_category)
    
    calc_severity, severity_score, severity_reason = ai_engine.assess_severity(final_category, full_text)
    final_severity = manual_severity if manual_severity else calc_severity

    ai_confidence = round(vision_confidence, 2) if media_file else round(ai_cat_conf, 2)

    # 4. Department auto-routing
    dept_code = CATEGORY_TO_DEPT_CODE.get(final_category, "ROADS")
    department = db.query(Department).filter(Department.code == dept_code).first()
    department_id = department.id if department else None

    # 5. Duplicate Detection
    existing_all = db.query(Complaint).all()
    comp_dicts = [
        {"id": c.id, "title": c.title, "description": c.description, "category": c.category, "latitude": c.latitude, "longitude": c.longitude, "status": c.status}
        for c in existing_all
    ]
    is_duplicate, duplicate_parent_id, duplicate_similarity = ai_engine.check_duplicate(
        new_lat=latitude,
        new_lng=longitude,
        new_title=title,
        new_desc=description,
        new_category=final_category,
        existing_complaints=comp_dicts
    )

    # Unique Complaint Number
    today_str = datetime.datetime.utcnow().strftime("%Y%m%d")
    random_suffix = f"{uuid.uuid4().hex[:4]}".upper()
    complaint_number = f"CIV-{today_str}-{random_suffix}"

    # Auto assign available officer if valid
    assigned_officer_id = None
    if department_id and is_valid_civic:
        officer = db.query(Officer).filter(
            Officer.department_id == department_id,
            Officer.status == "available"
        ).first()
        if officer:
            assigned_officer_id = officer.id

    initial_status = "assigned" if assigned_officer_id else "submitted"

    # Indian Municipal Citizen Charter SLAs
    if final_severity == "Critical":
        sla_hours = 24  # 24 Hours emergency response
    elif final_severity == "High":
        sla_hours = 48  # 48 Hours (2 Days standard for arterial road craters/water bursts)
    elif final_severity == "Medium":
        sla_hours = 72  # 72 Hours (3 Days for streetlights/garbage)
    else:
        sla_hours = 168  # 7 Days (1 Week for general maintenance)

    now = datetime.datetime.utcnow()
    expected_resolution_at = now + datetime.timedelta(hours=sla_hours)

    # Create Complaint record
    complaint = Complaint(
        complaint_number=complaint_number,
        citizen_id=user_id,
        department_id=department_id,
        officer_id=assigned_officer_id,
        title=title,
        description=description,
        category=final_category,
        severity=final_severity,
        status=initial_status,
        upvote_count=1,
        is_community_verified=False,
        is_valid_civic=is_valid_civic,
        guardrail_status=guardrail_status,
        is_live_capture=is_live_capture or False,
        is_anonymous=is_anonymous or False,
        latitude=latitude,
        longitude=longitude,
        address=address or "Detected via GPS",
        landmark=landmark,
        nearest_landmark=nearest_landmark,
        municipal_ward=municipal_ward,
        sla_hours=sla_hours,
        expected_resolution_at=expected_resolution_at,
        is_overdue=False,
        overdue_hours=0.0,
        escalation_level=1,
        ai_confidence=ai_confidence,
        duplicate_of_id=duplicate_parent_id if is_duplicate else None
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)

    # Store Media entries
    if image_url:
        media_entry = ComplaintMedia(
            complaint_id=complaint.id,
            media_type="image",
            file_path=m_path,
            file_url=image_url
        )
        db.add(media_entry)

    if audio_url:
        audio_entry = ComplaintMedia(
            complaint_id=complaint.id,
            media_type="audio",
            file_path=a_path,
            file_url=audio_url
        )
        db.add(audio_entry)

    # Store AI Results record
    ai_result = AIResult(
        complaint_id=complaint.id,
        detected_category=final_category,
        confidence_score=ai_confidence,
        detected_objects_json=vision_detected_objects,
        transcription_text=transcription_text if transcription_text else None,
        severity_score=severity_score,
        reasoning=f"Summary: {ai_summary} | Guardrail: {guardrail_status}",
        recommended_dept_id=department_id,
        is_valid_civic=is_valid_civic,
        guardrail_warning=guardrail_warning,
        is_duplicate=is_duplicate,
        duplicate_similarity_score=duplicate_similarity,
        duplicate_parent_id=duplicate_parent_id,
        raw_metadata_json=raw_vision_meta
    )
    db.add(ai_result)
    db.commit()

    # Create Audit Log
    log_action(
        db=db,
        complaint_id=complaint.id,
        action="CREATED",
        user_id=user_id,
        new_state=initial_status,
        details=f"Complaint created. Classified as {final_category} ({final_severity} severity). Guardrail: {guardrail_status}."
    )

    # Notifications
    send_notification(
        db=db,
        user_id=user_id,
        complaint_id=complaint.id,
        title=f"Complaint #{complaint_number} Submitted",
        message=f"Your grievance '{title}' has been registered and routed to {department.name if department else 'the municipal team'}.",
        notification_type="submitted"
    )

    db.refresh(complaint)
    return complaint

@router.post("/{complaint_id}/upvote")
def upvote_complaint(
    complaint_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Community Verification Upvote.
    Citizens upvote an existing hazard to confirm validity.
    Increases upvote_count and grants +10 Civic Credits to the citizen.
    """
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    user_id = current_user.id if current_user else 2
    user = db.query(User).filter(User.id == user_id).first()

    # Check if already upvoted
    existing_vote = db.query(ComplaintUpvote).filter(
        ComplaintUpvote.complaint_id == comp.id,
        ComplaintUpvote.user_id == user_id
    ).first()

    if existing_vote:
        return {
            "status": "already_voted",
            "message": "You have already upvoted/verified this grievance.",
            "upvote_count": comp.upvote_count,
            "is_community_verified": comp.is_community_verified
        }

    # Record vote
    new_vote = ComplaintUpvote(complaint_id=comp.id, user_id=user_id)
    db.add(new_vote)

    comp.upvote_count += 1
    if comp.upvote_count >= 3:
        comp.is_community_verified = True
        # Boost severity if still low
        if comp.severity == "Low":
            comp.severity = "Medium"

    # Reward user with Civic Credits
    if user:
        user.civic_credits += 10

    db.commit()
    db.refresh(comp)

    log_action(
        db=db,
        complaint_id=comp.id,
        action="COMMUNITY_UPVOTE",
        user_id=user_id,
        details=f"Citizen verified hazard. Upvote total: {comp.upvote_count}. Community Verified: {comp.is_community_verified}. (+10 Civic Credits awarded)."
    )

    return {
        "status": "success",
        "message": "Thank you for verifying this civic issue! +10 Civic Credits added to your profile.",
        "upvote_count": comp.upvote_count,
        "is_community_verified": comp.is_community_verified
    }

@router.get("/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return comp

@router.patch("/{complaint_id}/status", response_model=ComplaintResponse)
def update_complaint_status(
    complaint_id: int,
    status_update: ComplaintUpdateStatus,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    old_status = comp.status
    comp.status = status_update.status
    
    if status_update.status == "resolved" and not comp.resolved_at:
        comp.resolved_at = datetime.datetime.utcnow()

    db.commit()
    db.refresh(comp)

    user_id = current_user.id if current_user else None
    log_action(
        db=db,
        complaint_id=comp.id,
        action="STATUS_CHANGED",
        user_id=user_id,
        previous_state=old_status,
        new_state=status_update.status,
        details=status_update.remarks or f"Status transitioned from {old_status} to {status_update.status}"
    )

    send_notification(
        db=db,
        user_id=comp.citizen_id,
        complaint_id=comp.id,
        title=f"Complaint #{comp.complaint_number} Status Updated",
        message=f"Status moved to '{status_update.status.upper()}'. Remarks: {status_update.remarks or 'Inspection underway'}.",
        notification_type="status_update"
    )

    return comp

@router.post("/{complaint_id}/resolve", response_model=ComplaintResponse)
async def resolve_complaint(
    complaint_id: int,
    resolution_remarks: str = Form(...),
    proof_photo: Optional[UploadFile] = File(None),
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits completion proof photo and remarks to close out grievance.
    Awards +50 Civic Credits to citizen and +100 Performance Credits to officer!
    """
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    proof_url = None
    if proof_photo:
        p_ext = os.path.splitext(proof_photo.filename)[1] or ".jpg"
        p_name = f"proof_{uuid.uuid4().hex}{p_ext}"
        p_path = os.path.join(settings.UPLOAD_DIR, p_name)
        with open(p_path, "wb") as buf:
            shutil.copyfileobj(proof_photo.file, buf)
        proof_url = f"/uploads/{p_name}"

        media_proof = ComplaintMedia(
            complaint_id=comp.id,
            media_type="image",
            file_path=p_path,
            file_url=proof_url,
            is_resolution_proof=True
        )
        db.add(media_proof)

    comp.status = "resolved"
    comp.resolution_remarks = resolution_remarks
    if proof_url:
        comp.completion_photo_url = proof_url
    comp.resolved_at = datetime.datetime.utcnow()

    # Reward Citizen with +50 Civic Credits
    citizen = db.query(User).filter(User.id == comp.citizen_id).first()
    if citizen:
        citizen.civic_credits += 50

    # Reward Officer with +100 Performance Credits
    if comp.officer_id:
        officer = db.query(Officer).filter(Officer.id == comp.officer_id).first()
        if officer:
            officer.resolved_count += 1
            officer.performance_credits += 100

    db.commit()
    db.refresh(comp)

    user_id = current_user.id if current_user else None
    log_action(
        db=db,
        complaint_id=comp.id,
        action="RESOLVED",
        user_id=user_id,
        previous_state="in_progress",
        new_state="resolved",
        details=f"Resolution remarks: {resolution_remarks}. (+50 Civic Credits awarded to citizen, +100 to officer)."
    )

    send_notification(
        db=db,
        user_id=comp.citizen_id,
        complaint_id=comp.id,
        title=f"Grievance #{comp.complaint_number} Resolved! (+50 Credits)",
        message=f"Your issue has been resolved by field crew: '{resolution_remarks}'. +50 Civic Credits added to your account!",
        notification_type="resolved"
    )

    return comp

@router.get("/{complaint_id}/timeline", response_model=List[AuditLogResponse])
def get_complaint_timeline(complaint_id: int, db: Session = Depends(get_db)):
    logs = db.query(AuditLog).filter(AuditLog.complaint_id == complaint_id).order_by(AuditLog.created_at.asc()).all()
    return logs

@router.post("/{complaint_id}/audit-closure")
def audit_complaint_closure(
    complaint_id: int,
    test_mode: Optional[str] = Form("real"), # "real", "fake", "ambiguous", or "custom"
    proof_photo: Optional[UploadFile] = File(None),
    before_photo: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Performs Computer Vision Structural Keypoint Matching (ORB + RANSAC Homography)
    on masked static background landmarks, comparing original complaint photo vs completion photo.
    Supports uploading both custom before/after photos when a scraped gov ticket has no photo.
    """
    import cv2
    from app.core.config import settings
    from app.models.entities import AgentRun
    from app.services.closure_audit import closure_audit_engine

    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    orig_media = db.query(ComplaintMedia).filter(ComplaintMedia.complaint_id == comp.id).first()
    orig_url = orig_media.file_url if orig_media else None

    if before_photo:
        ext_b = os.path.splitext(before_photo.filename or ".jpg")[1] or ".jpg"
        fname_b = f"before_{uuid.uuid4().hex[:8]}{ext_b}"
        fpath_b = os.path.join(settings.UPLOAD_DIR, fname_b)
        with open(fpath_b, "wb") as buf:
            shutil.copyfileobj(before_photo.file, buf)
        orig_url = f"/uploads/{fname_b}"
        db.add(ComplaintMedia(complaint_id=comp.id, media_type="image", file_path=fpath_b, file_url=orig_url, is_resolution_proof=False))

    if not orig_url:
        # Map category to real local civic evidence baseline if ticket came from text-only gov feed
        cat_file_map = {
            "Potholes": "/uploads/civic_evidence/potholes.jpg",
            "Broken streetlights": "/uploads/civic_evidence/broken_streetlights.jpg",
            "Garbage": "/uploads/civic_evidence/garbage.jpg",
            "Drainage blockage": "/uploads/civic_evidence/drainage_blockage.jpg",
            "Water leakage": "/uploads/civic_evidence/water_leakage.jpg",
            "Fallen trees": "/uploads/civic_evidence/fallen_trees.jpg",
        }
        orig_url = cat_file_map.get(comp.category, "/uploads/civic_evidence/potholes.jpg")

    proof_url = comp.completion_photo_url
    if proof_photo:
        ext = os.path.splitext(proof_photo.filename or ".jpg")[1] or ".jpg"
        filename = f"proof_{uuid.uuid4().hex[:8]}{ext}"
        filepath = os.path.join(settings.UPLOAD_DIR, filename)
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(proof_photo.file, buffer)
        proof_url = f"/uploads/{filename}"
        test_mode = "custom"
    elif test_mode == "fake":
        # Distinct real photo from a different site/category to test cross-site mismatch detection
        diff_map = {
            "Potholes": "/uploads/civic_evidence/streetlight_fixed.jpg",
            "Broken streetlights": "/uploads/civic_evidence/potholes_fixed.jpg",
            "Garbage": "/uploads/civic_evidence/drainage_fixed.jpg",
        }
        proof_url = diff_map.get(comp.category, "/uploads/civic_evidence/streetlight_fixed.jpg")
    elif test_mode == "ambiguous":
        orig_img = closure_audit_engine.load_image(orig_url)
        if orig_img is not None:
            h_i, w_i = orig_img.shape[:2]
            M_rot = cv2.getRotationMatrix2D((w_i / 2, h_i / 2), 9, 0.92)
            warped = cv2.convertScaleAbs(cv2.warpAffine(orig_img, M_rot, (w_i, h_i)), alpha=0.72, beta=-18)
            fname = f"ambig_{comp.id}_{uuid.uuid4().hex[:6]}.jpg"
            cv2.imwrite(os.path.join(settings.UPLOAD_DIR, fname), warped)
            proof_url = f"/uploads/{fname}"
    else:
        # Real distinct repaired-infrastructure photo from verified civic evidence
        fixed_map = {
            "Potholes": "/uploads/civic_evidence/potholes_fixed.jpg",
            "Broken streetlights": "/uploads/civic_evidence/streetlight_fixed.jpg",
            "Garbage": "/uploads/civic_evidence/garbage_fixed.jpg",
            "Drainage blockage": "/uploads/civic_evidence/drainage_fixed.jpg",
        }
        proof_url = fixed_map.get(comp.category, "/uploads/civic_evidence/potholes_fixed.jpg")

    audit_result = closure_audit_engine.analyze_closure_pair(
        before_img_input=orig_url,
        after_img_input=proof_url,
        category=comp.category
    )

    # Persist real CV audit telemetry on Complaint
    comp.background_match_score = audit_result["background_match_score"]
    comp.defect_cleared_score = audit_result["defect_cleared_score"]
    comp.audit_tier = audit_result["tier"]
    comp.audit_status = audit_result["match_status"]
    comp.audit_viz_url = audit_result.get("audit_viz_url")
    comp.completion_photo_url = proof_url

    if audit_result["tier"] == 1:
        comp.status = "resolved"
        comp.resolved_at = datetime.datetime.utcnow()
    elif audit_result["tier"] == 3:
        # Keep ticket open & log integrity block
        if comp.status == "resolved":
            comp.status = "in_progress"
        if comp.officer_id:
            officer = db.query(Officer).filter(Officer.id == comp.officer_id).first()
            if officer:
                officer.penalty_deductions += 150

    agent_run = AgentRun(
        agent_name="CLOSURE_AUDIT_CV",
        complaint_id=comp.id,
        status="blocked" if audit_result["is_fraud"] else "completed",
        duration_ms=audit_result.get("processing_ms", 0),
        summary=f"[{audit_result['match_status']}] {comp.complaint_number}: {audit_result['background_match_score']}% landmark match ({audit_result.get('inliers_count', 0)} RANSAC inliers)",
        trace_steps=[
            {"step": "Defect ROI Masking", "status": "ok", "detail": "Masked central 25%-75% X / 35%-82% Y hazard zone"},
            {"step": f"Keypoint Extraction ({audit_result.get('detector_used', 'ORB')})", "status": "ok", "detail": f"Before: {audit_result.get('keypoints_before', 0)} kp | After: {audit_result.get('keypoints_after', 0)} kp"},
            {"step": "RANSAC Homography Alignment", "status": "ok" if not audit_result["is_fraud"] else "blocked", "detail": f"{audit_result.get('inliers_count', 0)} geometric inliers ({audit_result['background_match_score']}% match)"},
            {"step": "3-Tier Decision Gate", "status": "ok" if not audit_result["is_fraud"] else "blocked", "detail": audit_result["tier_name"]},
        ],
        metrics_json={
            "background_match_score": audit_result["background_match_score"],
            "defect_cleared_score": audit_result["defect_cleared_score"],
            "inliers_count": audit_result.get("inliers_count", 0),
            "tier": audit_result["tier"],
            "mode": test_mode
        }
    )
    db.add(agent_run)
    db.commit()

    from app.services.agent_orchestrator import agent_orchestrator
    agent_orchestrator.publish_event("AUDIT_COMPLETE", {
        "agent_name": "CLOSURE_AUDIT_CV",
        "complaint_id": comp.id,
        "summary": agent_run.summary,
        "tier": audit_result["tier"]
    })

    return {
        "complaint_id": comp.id,
        "complaint_number": comp.complaint_number,
        "before_photo_url": orig_url,
        "after_photo_url": proof_url,
        "audit_result": audit_result
    }

@router.post("/{complaint_id}/community-vote")
def cast_community_verification_vote(
    complaint_id: int,
    vote: str = Body(..., embed=True), # "APPROVE" or "REJECT"
    db: Session = Depends(get_db)
):
    """
    Tier 2 Human Safety Gate: Ward citizens vote to confirm or reject an ambiguous repair photo.
    """
    comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if vote == "APPROVE":
        comp.status = "resolved"
        comp.resolved_at = datetime.datetime.utcnow()
        log_action(
            db=db,
            complaint_id=comp.id,
            action="COMMUNITY_CONFIRMED",
            details="Ward Citizen Committee approved ambiguous repair proof photo. Ticket marked Resolved."
        )
    else:
        comp.status = "in_progress"
        log_action(
            db=db,
            complaint_id=comp.id,
            action="COMMUNITY_REJECTED",
            details="Ward Citizen Committee rejected repair proof photo. Ticket reverted to in-progress for re-dispatch."
        )

    db.commit()
    db.refresh(comp)
    return {"status": "success", "new_complaint_status": comp.status, "vote": vote}

