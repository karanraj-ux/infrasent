from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- User & Auth Schemas ---
class UserBase(BaseModel):
    email: str
    full_name: str
    phone: Optional[str] = None
    role: str = "citizen"  # citizen, officer, admin

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(UserBase):
    id: int
    avatar_url: Optional[str] = None
    civic_credits: int = 150
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None
    exp: Optional[int] = None

# --- Department Schemas ---
class DepartmentBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    maintenance_budget_credits: int = 10000

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentResponse(DepartmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Officer Schemas ---
class OfficerBase(BaseModel):
    badge_number: str
    designation: str
    assigned_zone: str = "Zone 1 - Central"
    status: str = "available"
    performance_credits: int = 500

class OfficerCreate(OfficerBase):
    user_id: int
    department_id: int

class OfficerResponse(OfficerBase):
    id: int
    user_id: int
    department_id: int
    resolved_count: int
    avg_resolution_time_hrs: float
    user: Optional[UserResponse] = None
    department: Optional[DepartmentResponse] = None

    class Config:
        from_attributes = True

# --- Media Schemas ---
class ComplaintMediaResponse(BaseModel):
    id: int
    complaint_id: int
    media_type: str
    file_url: str
    is_resolution_proof: bool
    created_at: datetime

    class Config:
        from_attributes = True

# --- AI Schemas ---
class DetectedObject(BaseModel):
    label: str
    confidence: float
    box: Optional[List[float]] = None

class AIResultResponse(BaseModel):
    id: int
    complaint_id: int
    detected_category: str
    confidence_score: float
    detected_objects_json: Optional[List[Dict[str, Any]]] = None
    transcription_text: Optional[str] = None
    severity_score: float
    reasoning: Optional[str] = None
    recommended_dept_id: Optional[int] = None
    is_valid_civic: bool = True
    guardrail_warning: Optional[str] = None
    is_duplicate: bool
    duplicate_similarity_score: float
    duplicate_parent_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class AIAnalysisRequest(BaseModel):
    description: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class AIAnalysisResult(BaseModel):
    is_valid_civic: bool = True
    guardrail_status: str = "VERIFIED_CIVIC"
    guardrail_warning: Optional[str] = None
    category: str
    confidence: float
    severity: str
    severity_score: float
    summary: str
    recommended_department: str
    detected_objects: List[DetectedObject] = []
    transcription: Optional[str] = None
    is_duplicate: bool = False
    duplicate_complaint_id: Optional[int] = None
    duplicate_similarity: float = 0.0

# --- Audit & Notification Schemas ---
class AuditLogResponse(BaseModel):
    id: int
    complaint_id: int
    user_id: Optional[int] = None
    action: str
    previous_state: Optional[str] = None
    new_state: Optional[str] = None
    details: Optional[str] = None
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    complaint_id: Optional[int] = None
    title: str
    message: str
    is_read: bool
    notification_type: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Complaint Schemas ---
class ComplaintCreate(BaseModel):
    title: str
    description: str
    category: Optional[str] = None
    severity: Optional[str] = "Medium"
    latitude: float
    longitude: float
    address: Optional[str] = None
    landmark: Optional[str] = None
    audio_transcription: Optional[str] = None
    is_anonymous: bool = False

class ComplaintUpdateStatus(BaseModel):
    status: str
    remarks: Optional[str] = None

class ComplaintAssignOfficer(BaseModel):
    officer_id: int
    remarks: Optional[str] = None

class ComplaintResolution(BaseModel):
    resolution_remarks: str

class ComplaintResponse(BaseModel):
    id: int
    complaint_number: str
    citizen_id: int
    department_id: Optional[int] = None
    officer_id: Optional[int] = None
    title: str
    description: str
    category: str
    severity: str
    status: str
    upvote_count: int = 1
    is_community_verified: bool = False
    is_valid_civic: bool = True
    guardrail_status: str = "VERIFIED_CIVIC"
    latitude: float
    longitude: float
    address: Optional[str] = None
    landmark: Optional[str] = None
    nearest_landmark: Optional[str] = None
    municipal_ward: Optional[str] = None
    is_live_capture: bool = False
    is_anonymous: bool = False
    sla_hours: int = 48
    expected_resolution_at: Optional[datetime] = None
    is_overdue: bool = False
    overdue_hours: float = 0.0
    escalation_level: int = 1
    penalty_credits_deducted: int = 0
    ai_confidence: float
    duplicate_of_id: Optional[int] = None
    external_sync_id: Optional[str] = None
    last_synced_at: Optional[datetime] = None
    resolution_remarks: Optional[str] = None
    completion_photo_url: Optional[str] = None
    audit_viz_url: Optional[str] = None
    background_match_score: Optional[float] = None
    defect_cleared_score: Optional[float] = None
    audit_tier: Optional[int] = None
    audit_status: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    citizen: Optional[UserResponse] = None
    department: Optional[DepartmentResponse] = None
    assigned_officer: Optional[OfficerResponse] = None
    media: List[ComplaintMediaResponse] = []
    ai_results: List[AIResultResponse] = []

    class Config:
        from_attributes = True

# --- Analytics Schemas ---
class DashboardOverview(BaseModel):
    total_complaints: int
    active_complaints: int
    in_progress_complaints: int
    resolved_complaints: int
    resolution_rate_percent: float
    avg_resolution_time_hrs: float
    duplicate_prevented_count: int
    avg_ai_confidence: float
    total_community_upvotes: int = 42
    total_civic_credits_awarded: int = 1850

class AgentRunResponse(BaseModel):
    id: int
    agent_name: str
    complaint_id: Optional[int] = None
    status: str
    duration_ms: int
    summary: str
    trace_steps: Optional[List[Dict[str, Any]]] = None
    metrics_json: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ImportTicketRequest(BaseModel):
    external_ticket_id: str
    portal_source: str = "BBMP Sahaaya 311"
    title: Optional[str] = None
    category: str = "Potholes"
    municipal_ward: str = "Ward 104 - Hoskote Transit Corridor"
    address: str = "Outer Ring Road - Hoskote Junction, Bengaluru"
    days_open: int = 18
    latitude: float = 13.0715
    longitude: float = 77.7982

class CategoryBreakdownItem(BaseModel):
    category: str
    count: int
    percentage: float
    avg_severity: str

class DepartmentMetricItem(BaseModel):
    department_id: int
    department_name: str
    total_assigned: int
    resolved: int
    pending: int
    resolution_rate: float
    avg_turnaround_hrs: float
    credits_allocated: int = 10000

class OfficerMetricItem(BaseModel):
    officer_id: int
    name: str
    badge_number: str
    department: str
    assigned: int
    resolved: int
    efficiency_score: float
    performance_credits: int = 500

class HeatmapPoint(BaseModel):
    id: int
    complaint_number: str
    latitude: float
    longitude: float
    category: str
    severity: str
    status: str
    title: str
    weight: float

class MonthlyTrendItem(BaseModel):
    month: str
    reported: int
    resolved: int
