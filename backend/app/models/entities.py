import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="citizen", nullable=False)  # 'citizen', 'officer', 'admin'
    phone = Column(String(50), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    civic_credits = Column(Integer, default=150)  # Community credit / karma score
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaints = relationship("Complaint", foreign_keys="Complaint.citizen_id", back_populates="citizen")
    officer_profile = relationship("Officer", back_populates="user", uselist=False)
    notifications = relationship("Notification", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")
    upvotes = relationship("ComplaintUpvote", back_populates="user")


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    code = Column(String(50), unique=True, nullable=False)  # ROADS, SANITATION, WATER, POWER, TRAFFIC, HORTICULTURE, ANIMAL_WELFARE, DISASTER_MGMT
    description = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    maintenance_budget_credits = Column(Integer, default=10000)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    officers = relationship("Officer", back_populates="department")
    complaints = relationship("Complaint", back_populates="department")


class Officer(Base):
    __tablename__ = "officers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    badge_number = Column(String(100), unique=True, nullable=False)
    designation = Column(String(100), nullable=False)
    assigned_zone = Column(String(100), default="Zone 1 - Central")
    status = Column(String(50), default="available")  # 'available', 'busy', 'on_leave'
    resolved_count = Column(Integer, default=0)
    avg_resolution_time_hrs = Column(Float, default=24.0)
    performance_credits = Column(Integer, default=500)
    sla_compliance_rate = Column(Float, default=92.5)
    penalty_deductions = Column(Integer, default=0)

    # Relationships
    user = relationship("User", back_populates="officer_profile")
    department = relationship("Department", back_populates="officers")
    assigned_complaints = relationship("Complaint", foreign_keys="Complaint.officer_id", back_populates="assigned_officer")


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_number = Column(String(50), unique=True, index=True, nullable=False)
    citizen_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    officer_id = Column(Integer, ForeignKey("officers.id"), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    severity = Column(String(50), default="Medium")  # Low, Medium, High, Critical
    status = Column(String(50), default="submitted")  # submitted, in_review, assigned, in_progress, resolved, rejected
    
    # Community & Anti-Fake Guardrail Metrics
    upvote_count = Column(Integer, default=1)
    is_community_verified = Column(Boolean, default=False)
    is_valid_civic = Column(Boolean, default=True)  # False if non-civic (e.g. cat/pet/selfie)
    guardrail_status = Column(String(50), default="VERIFIED_CIVIC")  # VERIFIED_CIVIC, SUSPICIOUS, REJECTED_NON_CIVIC
    is_live_capture = Column(Boolean, default=False)  # Verified HTML5 camera capture
    is_anonymous = Column(Boolean, default=False)  # Whistleblower identity protection
    
    # Geolocation & Ward Snapping
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(500), nullable=True)
    landmark = Column(String(255), nullable=True)
    nearest_landmark = Column(String(255), nullable=True)
    municipal_ward = Column(String(100), nullable=True)

    # Indian Municipal Citizen Charter SLAs & Penalty Engine
    sla_hours = Column(Integer, default=48)  # 12h, 48h, 72h, 168h
    expected_resolution_at = Column(DateTime, nullable=True)
    is_overdue = Column(Boolean, default=False)
    overdue_hours = Column(Float, default=0.0)
    escalation_level = Column(Integer, default=1)  # 1=Field Officer, 2=Executive Engineer, 3=Zonal Commissioner
    penalty_credits_deducted = Column(Integer, default=0)
    
    # AI & Deduplication
    ai_confidence = Column(Float, default=0.0)
    duplicate_of_id = Column(Integer, ForeignKey("complaints.id"), nullable=True)
    
    # External Sync (Headless browser / 311 integration)
    external_sync_id = Column(String(100), nullable=True)
    last_synced_at = Column(DateTime, nullable=True)
    
    # Resolution & Autonomous CV Audit details
    resolution_remarks = Column(Text, nullable=True)
    completion_photo_url = Column(String(500), nullable=True)
    audit_viz_url = Column(String(500), nullable=True)
    background_match_score = Column(Float, nullable=True)
    defect_cleared_score = Column(Float, nullable=True)
    audit_tier = Column(Integer, nullable=True)
    audit_status = Column(String(50), nullable=True)  # AUTO_APPROVED, COMMUNITY_REVIEW, FRAUD_FLAGGED
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="complaints")
    department = relationship("Department", back_populates="complaints")
    assigned_officer = relationship("Officer", foreign_keys=[officer_id], back_populates="assigned_complaints")
    ai_results = relationship("AIResult", back_populates="complaint", cascade="all, delete-orphan")
    media = relationship("ComplaintMedia", back_populates="complaint", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="complaint", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="complaint", cascade="all, delete-orphan")
    upvotes = relationship("ComplaintUpvote", back_populates="complaint", cascade="all, delete-orphan")


class ComplaintUpvote(Base):
    __tablename__ = "complaint_upvotes"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaint = relationship("Complaint", back_populates="upvotes")
    user = relationship("User", back_populates="upvotes")


class AIResult(Base):
    __tablename__ = "ai_results"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    detected_category = Column(String(100), nullable=False)
    confidence_score = Column(Float, nullable=False)
    detected_objects_json = Column(JSON, nullable=True)
    transcription_text = Column(Text, nullable=True)
    severity_score = Column(Float, default=0.5)
    reasoning = Column(Text, nullable=True)
    recommended_dept_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    
    # Anti-Fake & Quality Audit
    is_valid_civic = Column(Boolean, default=True)
    guardrail_warning = Column(Text, nullable=True)
    detected_non_civic_objects = Column(JSON, nullable=True)
    
    is_duplicate = Column(Boolean, default=False)
    duplicate_similarity_score = Column(Float, default=0.0)
    duplicate_parent_id = Column(Integer, nullable=True)
    raw_metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaint = relationship("Complaint", back_populates="ai_results")


class ComplaintMedia(Base):
    __tablename__ = "complaint_media"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    media_type = Column(String(50), default="image")  # image, video, audio
    file_path = Column(String(500), nullable=False)
    file_url = Column(String(500), nullable=False)
    is_resolution_proof = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaint = relationship("Complaint", back_populates="media")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    notification_type = Column(String(50), default="status_update")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notifications")
    complaint = relationship("Complaint", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    previous_state = Column(String(100), nullable=True)
    new_state = Column(String(100), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaint = relationship("Complaint", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String(80), nullable=False, index=True)  # SENTRY_CV, ZERO_API_PROXY, CLOSURE_AUDIT_CV, SLA_WATCHDOG, TICKET_IMPORT
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=True)
    status = Column(String(40), default="completed")  # running, completed, blocked, failed
    duration_ms = Column(Integer, default=0)
    summary = Column(String(500), nullable=False)
    trace_steps = Column(JSON, nullable=True)
    metrics_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
