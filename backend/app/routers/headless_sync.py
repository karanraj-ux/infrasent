from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.core.database import get_db
from app.services.headless_sync import headless_sync_service

router = APIRouter(prefix="/headless-sync", tags=["Headless External Portal Sync"])

@router.post("/trigger")
def trigger_external_sync(db: Session = Depends(get_db)):
    """
    Triggers automated headless browser/API verification across all active civic tickets.
    """
    result = headless_sync_service.run_external_state_sync(db)
    return result

@router.get("/status")
def get_headless_sync_status(db: Session = Depends(get_db)):
    """
    Returns the real-time operational status of headless sync workers.
    """
    return {
        "is_active": headless_sync_service.is_active,
        "last_sync_timestamp": headless_sync_service.last_sync_time.isoformat() if headless_sync_service.last_sync_time else None,
        "total_tickets_synced": headless_sync_service.synced_count,
        "mode": "Automated Headless Web Worker",
        "external_connected_endpoints": ["Municipal 311 Feed", "Urban Sensor GIS", "City Traffic IoT"]
    }

@router.post("/ingest")
def ingest_external_data(payload: Dict[str, Any] = Body(...), db: Session = Depends(get_db)):
    """
    Submits civic issue data from headless browser ingestion scripts.
    """
    comp = headless_sync_service.ingest_external_311_ticket(db, payload)
    return {
        "status": "success",
        "message": f"Successfully ingested external complaint #{comp.complaint_number}",
        "complaint_id": comp.id,
        "complaint_number": comp.complaint_number
    }
