# 🏛️ CivicAI – AI Smart Public Grievance & Civic Issue Management

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4+-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An enterprise-grade, full-stack municipal grievance redressal platform powered by Computer Vision, Speech-to-Text, and NLP. CivicAI autonomously classifies citizen grievances, filters duplicate reports via geo-spatial radius clustering, calculates risk severity, and auto-dispatches tasks directly to the responsible field departments and officers.

---

## 📑 Table of Contents
1. [Core Features](#-core-features)
2. [Supported Issue Categories](#-supported-issue-categories)
3. [System Architecture](#-system-architecture)
4. [Database Entity-Relationship Schema](#-database-entity-relationship-schema)
5. [End-to-End Lifecycle Workflow](#-end-to-end-lifecycle-workflow)
6. [Folder Structure](#-folder-structure)
7. [API Endpoints Reference](#-api-endpoints-reference)
8. [Quick Start Guide](#-quick-start-guide)
9. [Pre-configured Demo Personas](#-pre-configured-demo-personas)
10. [Automated Test Suite](#-automated-test-suite)

---

## 🌟 Core Features

### 👤 1. Citizen Portal
- **Image & Video Analysis**: Upload media with instant YOLOv8 object detection and bounding box previews.
- **Voice Grievance (Speech-to-Text)**: Speak complaints in natural language; transcribed via Whisper AI.
- **Auto-GPS Geolocation**: HTML5 GPS location auto-detection + interactive Leaflet map pin-drop.
- **Duplicate Prevention Warning**: Detects existing complaints within a 250m radius to prevent duplicate spam.
- **Status Lifecycle Stepper**: Track progress across `Submitted` ➔ `In Review` ➔ `Assigned` ➔ `In Progress` ➔ `Resolved`.
- **Before & After Visual Proof**: Compare reported issue with the duty officer's verified completion photo.

### 👮 2. Government Officer Field Desk
- **Assigned Incident Map**: Interactive Leaflet view of active sector complaints with severity heat radiuses.
- **AI Diagnostics Inspector**: View model confidence scores, detected objects, and risk score reasoning.
- **Status Transition Console**: Move issues from `Assigned` to `In Progress` and `Resolved`.
- **Resolution Verification Upload**: Duty officers must upload resolution proof photos and remarks before closing.
- **Field Scorecard**: Real-time resolution rate %, average turnaround time, and SLA compliance metrics.

### 📊 3. Administrator Command Center
- **Executive Analytics**: Total incidents, resolution rate %, SLA performance, and AI auto-dispatch confidence.
- **City-wide Geospatial Heatmap**: High-density cluster tracking and category filtering.
- **Department Turnaround Metrics**: Workload balance across municipal departments.
- **Duplicate Savings Telemetry**: Quantifies avoided duplicate dispatches.
- **Monthly Influx Trends**: Comparative monthly charts for reported vs. resolved grievances.

---

## 🎯 Supported Issue Categories

| Category | AI Target Labels | Assigned Department | Default Base Severity |
| :--- | :--- | :--- | :--- |
| **Potholes** | `deep_pothole`, `asphalt_fracture` | Roads & Infrastructure | High |
| **Garbage** | `overflowing_waste_pile`, `plastic_debris` | Waste & Sanitation | Medium |
| **Water leakage** | `burst_pipeline_leak`, `potable_water_loss` | Water Supply & Sewerage | Critical |
| **Broken streetlights** | `damaged_luminaire`, `defective_pole_fixture` | Electricity & Lighting | Medium |
| **Drainage blockage** | `clogged_manhole_drain`, `sewage_backflow` | Water Supply & Sewerage | High |
| **Illegal dumping** | `unauthorized_construction_debris` | Waste & Sanitation | High |
| **Fallen trees** | `uprooted_tree_trunk`, `road_blocking_branch` | Urban Forestry & Horticulture | Critical |
| **Traffic signal malfunction**| `unresponsive_signal_head`, `phase_conflict` | Traffic & Transit | Critical |
| **Stray animals** | `stray_animal_pack`, `pedestrian_hazard` | Animal Welfare & Public Health | Medium |
| **Flooding** | `severe_waterlogging`, `submerged_roadway` | Disaster & Flood Response | Critical |

---

## 📐 System Architecture

```mermaid
flowchart TD
    subgraph Client["Frontend Client (React 18 + Vite + Tailwind)"]
        CP["Citizen Portal (Report / Voice / Map)"]
        OP["Officer Field Desk (Resolution / Proof)"]
        AP["Admin Command Center (Heatmap / KPIs)"]
    end

    subgraph Gateway["Reverse Proxy & Gateway"]
        NGINX["Nginx Web Server (:80)"]
    end

    subgraph Backend["FastAPI Backend Application (:8000)"]
        AUTH["JWT Security & Auth Module"]
        API["REST API Routers (/complaints, /analytics)"]
        AUDIT["Audit & Notification Engine"]
    end

    subgraph AIService["CivicAI Intelligence Core"]
        VISION["Computer Vision (YOLOv8 Engine)"]
        VOICE["Whisper Speech-to-Text"]
        NLP["NLP Classifier & Summarizer"]
        DEDUP["Haversine + Cosine Deduplication Engine"]
        ROUTER["Severity Matrix & Dept Auto-Router"]
    end

    subgraph DataStore["Data Layer"]
        PG[("PostgreSQL / SQLite Database")]
        FS["Media Storage (/uploads)"]
    end

    Client --> NGINX
    NGINX --> Backend
    Backend --> AIService
    Backend --> DataStore
    AIService --> DataStore
```

---

## 🗄️ Database Entity-Relationship Schema

```mermaid
erDiagram
    USERS ||--o{ COMPLAINTS : "files"
    USERS ||--o| OFFICERS : "profile"
    USERS ||--o{ NOTIFICATIONS : "receives"
    USERS ||--o{ AUDIT_LOGS : "triggers"
    DEPARTMENTS ||--o{ OFFICERS : "employs"
    DEPARTMENTS ||--o{ COMPLAINTS : "handles"
    OFFICERS ||--o{ COMPLAINTS : "assigned_to"
    COMPLAINTS ||--o{ AI_RESULTS : "analyzed_by"
    COMPLAINTS ||--o{ COMPLAINT_MEDIA : "contains"
    COMPLAINTS ||--o{ AUDIT_LOGS : "history"
    COMPLAINTS ||--o{ NOTIFICATIONS : "generates"
    COMPLAINTS ||--o| COMPLAINTS : "duplicate_of"

    USERS {
        int id PK
        string email
        string hashed_password
        string full_name
        string role
        string phone
        datetime created_at
    }

    DEPARTMENTS {
        int id PK
        string name
        string code
        string contact_email
        string contact_phone
    }

    OFFICERS {
        int id PK
        int user_id FK
        int department_id FK
        string badge_number
        string designation
        string assigned_zone
        string status
        int resolved_count
        float avg_resolution_time_hrs
    }

    COMPLAINTS {
        int id PK
        string complaint_number
        int citizen_id FK
        int department_id FK
        int officer_id FK
        string title
        text description
        string category
        string severity
        string status
        float latitude
        float longitude
        string address
        float ai_confidence
        int duplicate_of_id FK
        text resolution_remarks
        string completion_photo_url
        datetime created_at
        datetime resolved_at
    }

    AI_RESULTS {
        int id PK
        int complaint_id FK
        string detected_category
        float confidence_score
        json detected_objects_json
        text transcription_text
        float severity_score
        text reasoning
        int recommended_dept_id
        boolean is_duplicate
        float duplicate_similarity_score
    }
```

---

## 🔄 End-to-End Lifecycle Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Citizen
    participant UI as React Frontend
    participant API as FastAPI Backend
    participant AI as CivicAI Core
    participant DB as Database
    actor Officer

    Citizen->>UI: Uploads Photo / Speaks Voice Grievance & Sets GPS Pin
    UI->>AI: Instant Vision & Whisper Audio Processing
    AI-->>UI: Real-time Bounding Boxes & Transcribed Text
    Citizen->>UI: Clicks "Submit Grievance"
    UI->>API: POST /api/complaints (Multipart payload)
    API->>AI: Run Deduplication (Haversine < 250m + Cosine Similarity)
    API->>AI: Run Severity Assessment & Dept Matching
    API->>DB: Persist Complaint, AIResult, Media & AuditLog
    API->>Officer: Dispatch Notification & Task Assignment
    Officer->>UI: Inspects Task on Map & AI Diagnostics
    Officer->>UI: Executes Field Repair & Uploads Verified Proof Photo
    UI->>API: POST /api/complaints/{id}/resolve
    API->>DB: Update Status to "resolved", Record Resolved Timestamp
    API->>Citizen: Push Notification: "Grievance Resolved with Proof"
```

---

## 📁 Folder Structure

```
civicai/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py         # App settings, secrets, paths
│   │   │   ├── database.py       # SQLAlchemy engine & session factory
│   │   │   └── security.py       # Direct bcrypt hashing & JWT tokens
│   │   ├── models/
│   │   │   └── entities.py       # SQLAlchemy ORM models (8 tables)
│   │   ├── schemas/
│   │   │   └── schemas.py        # Pydantic v2 validation models
│   │   ├── services/
│   │   │   ├── ai_engine.py      # Vision, Whisper STT, NLP, Deduplication
│   │   │   ├── audit_service.py  # Action tracking
│   │   │   └── notification_service.py # In-app notification engine
│   │   ├── routers/
│   │   │   ├── auth.py           # Registration, login, personas
│   │   │   ├── complaints.py     # Complaint CRUD & resolution
│   │   │   ├── ai.py             # Direct AI inference endpoints
│   │   │   ├── departments.py    # Department management
│   │   │   ├── officers.py       # Officer profiles & assignments
│   │   │   ├── analytics.py      # City metrics, heatmap points, trends
│   │   │   └── notifications.py  # Notification retrieval & read status
│   │   ├── seed_data.py          # Rich database seeder script
│   │   └── main.py               # FastAPI entrypoint & middleware
│   ├── tests/
│   │   ├── test_ai_service.py    # AI unit tests (Haversine, NLP, Dedup)
│   │   ├── test_auth.py          # Security & JWT test suite
│   │   └── test_complaints.py    # API integration tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx        # Navigation, dark mode, role switcher
│   │   │   ├── LeafletMap.jsx    # Interactive map, pin-drop, heat radiuses
│   │   │   ├── AIAnalysisModal.jsx # Visual bounding boxes & telemetry
│   │   │   ├── VoiceRecorder.jsx # Audio recording & Whisper STT
│   │   │   ├── StatusBadge.jsx   # Status indicator badge
│   │   │   └── SeverityBadge.jsx # Color-coded severity badge
│   │   ├── context/
│   │   │   ├── AuthContext.jsx   # Role state & instant persona switcher
│   │   │   └── ThemeContext.jsx  # Dark & light theme management
│   │   ├── pages/
│   │   │   ├── CitizenDashboard.jsx    # Grievance reporting & tracking
│   │   │   ├── OfficerDashboard.jsx    # Assigned map & resolution workflow
│   │   │   ├── AdminDashboard.jsx      # Command heatmap & city analytics
│   │   │   ├── ComplaintDetailPage.jsx # Before/after proofs & audit log
│   │   │   └── NotificationsPage.jsx   # In-app alerts feed
│   │   ├── services/
│   │   │   └── api.js            # Axios client with JWT interceptor
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
├── nginx/
│   └── nginx.conf                # Reverse proxy config
├── .github/workflows/
│   └── ci.yml                    # Automated GitHub Actions CI pipeline
├── docker-compose.yml
└── README.md
```

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/login` | Authenticate user and receive JWT bearer token |
| `POST` | `/api/auth/register` | Register new citizen account |
| `GET` | `/api/auth/me` | Fetch authenticated user profile |
| `GET` | `/api/complaints` | Filter complaints by category, status, officer, search |
| `POST` | `/api/complaints` | Submit grievance with multipart image/audio & AI classification |
| `GET` | `/api/complaints/{id}` | Retrieve complaint dossier with media and AI results |
| `PATCH`| `/api/complaints/{id}/status` | Update operational status (`in_progress`, etc.) |
| `POST` | `/api/complaints/{id}/resolve`| Upload completion proof photo and remarks |
| `GET` | `/api/complaints/{id}/timeline`| Chronological audit log trail for compliance |
| `POST` | `/api/ai/analyze-image` | Run computer vision object detection on image |
| `POST` | `/api/ai/transcribe-voice`| Transcribe voice grievance using Whisper STT |
| `POST` | `/api/ai/check-duplicate` | Calculate geospatial + NLP duplicate similarity |
| `POST` | `/api/ai/smart-classify` | Combined NLP categorization and severity score |
| `GET` | `/api/analytics/overview` | High-level municipal KPIs (totals, resolution rate, duplicates) |
| `GET` | `/api/analytics/heatmap` | Weighted coordinates for Leaflet city heatmaps |
| `GET` | `/api/analytics/categories`| Category breakdown counts and percentages |
| `GET` | `/api/analytics/departments`| Department workload, pending cases, turnaround times |
| `GET` | `/api/departments` | List all municipal departments |
| `GET` | `/api/officers` | List all duty officers and performance |
| `GET` | `/api/notifications` | List user notification alerts |

---

## 🚀 Quick Start Guide

### Option 1: Running Locally

#### 1. Backend Setup
```bash
cd backend

# Create virtual environment (optional)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
pip install email-validator

# Seed database with sample municipal data & demo accounts
python -m app.seed_data

# Start FastAPI server with live reload
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be live at: **http://localhost:8000/docs**

#### 2. Frontend Setup
```bash
cd frontend

# Install npm packages
npm install

# Start Vite dev server
npm run dev
```
CivicAI Portal will be live at: **http://localhost:5173**

---

### Option 2: Docker Compose (One-Click)

```bash
docker-compose up --build
```
This boots:
- **PostgreSQL Database** on port `5432`
- **FastAPI Backend** on port `8000`
- **React Frontend with Nginx** on port `80`

---

## 👥 Pre-configured Demo Personas

CivicAI comes with built-in instant role switching in the navigation header:

| Role | Name | Email | Password | Key Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| **Citizen** | Alex Rivera | `citizen.alex@civicai.org` | `citizen123` | File complaints, live AI preview, voice recording, tracking |
| **Officer** | Insp. David Chen | `officer.roads@civicai.gov` | `officer123` | Assigned task map, status updates, completion photo proof |
| **Administrator** | Sarah Sterling | `admin@civicai.gov` | `admin123` | Metropolitan heatmaps, department workloads, SLA analytics |

---

## 🧪 Automated Test Suite

CivicAI includes automated unit and integration tests covering security, AI engines, duplicate detection, and REST APIs:

```bash
cd backend
python -m pytest -v
```

Output:
```
tests/test_ai_service.py::test_haversine_distance PASSED
tests/test_ai_service.py::test_nlp_categorization PASSED
tests/test_ai_service.py::test_severity_assessment_critical PASSED
tests/test_ai_service.py::test_severity_assessment_low PASSED
tests/test_ai_service.py::test_duplicate_detection PASSED
tests/test_auth.py::test_password_hashing PASSED
tests/test_auth.py::test_jwt_token_flow PASSED
tests/test_complaints.py::test_health_check PASSED
tests/test_complaints.py::test_get_departments PASSED
tests/test_complaints.py::test_get_complaints_list PASSED
tests/test_complaints.py::test_analytics_overview PASSED
tests/test_complaints.py::test_ai_smart_classify PASSED
======================= 12 passed in 1.58s =======================
```

---

## 📄 License
This project is open-source and licensed under the [MIT License](LICENSE).
