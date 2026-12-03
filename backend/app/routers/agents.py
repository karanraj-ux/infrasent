import asyncio
import json
import os
import shutil
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional
from app.core.config import settings
from app.core.database import get_db
from app.models.entities import Complaint
from app.schemas.schemas import ImportTicketRequest
from app.services.agent_orchestrator import agent_orchestrator

router = APIRouter(prefix="/agents", tags=["Autonomous Agent Orchestrator"])
portal_router = APIRouter(prefix="/mock-gov-portal", tags=["Legacy Municipal Portal Adapter"])


@router.get("/telemetry")
def get_agent_telemetry(db: Session = Depends(get_db)):
    """Returns real-time autonomous agent heartbeats, metrics, ward risk ranking, and execution traces."""
    return agent_orchestrator.get_telemetry(db)


@router.get("/ward-risk")
def get_ward_risk(db: Session = Depends(get_db)):
    """Returns Ward Mobility Risk Index ranking."""
    return agent_orchestrator.get_ward_risk_ranking(db)


@router.get("/ledger")
def get_public_accountability_ledger(limit: int = 25, db: Session = Depends(get_db)):
    """Returns the ward-by-ward Public Accountability Ledger with SLA debt & CV audit verdicts."""
    return agent_orchestrator.get_public_ledger(db, limit=limit)


@router.get("/stream")
async def stream_agent_events(request: Request):
    """Real-time Server-Sent Events (SSE) stream of autonomous agent executions."""
    queue = agent_orchestrator.subscribe_sse()

    async def event_generator():
        try:
            yield f"data: {json.dumps({'type': 'CONNECTED', 'status': 'ONLINE_AUTONOMOUS'})}\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"data: {json.dumps(event)}\n\n"
                except asyncio.TimeoutError:
                    yield f"data: {json.dumps({'type': 'HEARTBEAT', 'watchdog_active': agent_orchestrator.watchdog_active})}\n\n"
        finally:
            agent_orchestrator.unsubscribe_sse(queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/dispatch/{complaint_id}")
async def dispatch_complaint_zero_api(complaint_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Runs the Zero-API Proxy Agent to perform a real HTTP form handshake & submission
    against the legacy municipal portal, returning the official Government Ticket ID and trace.
    """
    base_url = str(request.base_url).rstrip("/")
    try:
        return await agent_orchestrator.dispatch_to_municipal_portal(db, complaint_id, portal_base_url=base_url)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Zero-API Proxy dispatch error: {e}")


@router.post("/import-ticket")
def import_existing_gov_ticket(payload: ImportTicketRequest, db: Session = Depends(get_db)):
    """
    Existing Ticket Audit Mode: citizens enter an ignored or falsely closed Gov Ticket ID.
    InfraSent ingests it, calculates SLA debt, and schedules an autonomous CV audit.
    """
    return agent_orchestrator.import_existing_ticket(
        db=db,
        external_ticket_id=payload.external_ticket_id,
        portal_source=payload.portal_source,
        title=payload.title,
        category=payload.category,
        municipal_ward=payload.municipal_ward,
        address=payload.address,
        days_open=payload.days_open,
        latitude=payload.latitude,
        longitude=payload.longitude
    )


@router.post("/watchdog/sweep")
def trigger_watchdog_sweep(db: Session = Depends(get_db)):
    """Manually triggers an immediate SLA Watchdog sweep across all open tickets."""
    return agent_orchestrator.run_watchdog_sweep(db, record_even_if_idle=True)


@router.post("/scrape-live")
async def scrape_live_public_portal(limit: int = 3, db: Session = Depends(get_db)):
    """Scrapes real live civic grievances from public Open311 API (zero hardcoded mock data)."""
    try:
        return await agent_orchestrator.scrape_live_civic_website(db, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Live public portal scrape failed: {e}")


# ==================== INTERACTIVE LEGACY MUNICIPAL PORTAL (TWO-WAY WATCHDOG TRAP) ====================
@portal_router.get("/bbmp-sahaaya", response_class=HTMLResponse)
def legacy_bbmp_portal_form(db: Session = Depends(get_db)):
    token = uuid.uuid4().hex[:16]
    tickets = db.query(Complaint).order_by(desc(Complaint.id)).limit(10).all()
    rows_html = ""
    for t in tickets:
        gov_id = t.external_sync_id or f"PENDING-SYNC-#{t.id}"
        rows_html += f"""
        <tr>
          <td><b>{gov_id}</b><br><small>{t.complaint_number}</small></td>
          <td>{t.title[:48]}</td>
          <td>{t.municipal_ward or 'Ward 104'}</td>
          <td><span class="badge">{t.status.upper()}</span></td>
          <td>
            <button onclick="closeTicket({t.id}, 'real')" class="btn btn-green">Mark Resolved (Genuine)</button>
            <button onclick="closeTicket({t.id}, 'fake')" class="btn btn-red">Mark Resolved (Fake Photo)</button>
          </td>
        </tr>
        """

    return f"""
    <!DOCTYPE html>
    <html>
      <head>
        <title>BBMP Sahaaya 311 — Legacy Municipal Portal</title>
        <style>
          body {{ font-family: Arial, sans-serif; background: #f1f5f9; color: #0f172a; margin: 0; padding: 24px; }}
          .wrap {{ max-width: 1080px; margin: 0 auto; background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 24px; }}
          .hdr {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 12px; margin-bottom: 18px; }}
          h1 {{ margin: 0; font-size: 20px; color: #0c4a6e; }}
          .sub {{ font-size: 12px; color: #475569; }}
          table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
          th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #e2e8f0; }}
          th {{ background: #f8fafc; font-size: 11px; text-transform: uppercase; color: #475569; }}
          .badge {{ background: #e0f2fe; color: #0369a1; padding: 3px 8px; border-radius: 99px; font-size: 11px; font-weight: bold; }}
          .btn {{ border: none; padding: 6px 10px; border-radius: 6px; font-size: 11px; font-weight: bold; cursor: pointer; color: #fff; margin-right: 4px; }}
          .btn-green {{ background: #059669; }}
          .btn-red {{ background: #dc2626; }}
          #result {{ margin-top: 16px; padding: 14px; border-radius: 8px; display: none; font-size: 13px; }}
        </style>
      </head>
      <body>
        <div class="wrap">
          <div class="hdr">
            <div>
              <h1>BBMP Sahaaya 311 — Municipal Contractor Portal</h1>
              <div class="sub">Legacy Grievance Desk (Monitored in Real Time by InfraSent Autonomous Watchdog)</div>
            </div>
            <span class="badge">LIVE TWO-WAY ADAPTER</span>
          </div>

          <table>
            <thead>
              <tr><th>Gov Ticket ID</th><th>Issue</th><th>Ward</th><th>Status</th><th>Contractor Action</th></tr>
            </thead>
            <tbody>{rows_html}</tbody>
          </table>

          <div id="result"></div>

          <form method="post" action="/mock-gov-portal/bbmp-sahaaya/submit" style="display:none;">
            <input type="hidden" name="csrf_token" value="{token}" />
          </form>
        </div>

        <script>
          async function closeTicket(id, mode) {{
            const box = document.getElementById('result');
            box.style.display = 'block';
            box.style.background = '#fef3c7';
            box.innerHTML = 'Submitting contractor closure to BBMP Portal... InfraSent Watchdog intercepting...';
            const fd = new FormData();
            fd.append('complaint_id', id);
            fd.append('closure_mode', mode);
            const res = await fetch('/mock-gov-portal/bbmp-sahaaya/contractor-close', {{ method: 'POST', body: fd }});
            const data = await res.json();
            const isBlocked = data.verdict !== 'CLOSURE_VERIFIED';
            box.style.background = isBlocked ? '#fee2e2' : '#d1fae5';
            box.style.color = isBlocked ? '#991b1b' : '#065f46';
            box.innerHTML = `<b>${{data.verdict}}</b> | Match Score: ${{data.audit_result.background_match_score}}% (${{data.audit_result.inliers_count}} RANSAC inliers)<br>${{data.audit_result.explanation}}`;
          }}
        </script>
      </body>
    </html>
    """


@portal_router.post("/bbmp-sahaaya/submit")
def legacy_bbmp_portal_submit(
    csrf_token: str = Form(...),
    ward: str = Form(...),
    category: str = Form(...),
    severity: str = Form("High"),
    address: str = Form(...),
    latitude: str = Form("13.0715"),
    longitude: str = Form("77.7982"),
    description: str = Form(""),
    infrasent_ref: str = Form("")
):
    ticket_num = f"BBMP-2026-{str(uuid.uuid4().int)[:6]}"
    return {
        "portal": "BBMP Sahaaya 311 Official Portal",
        "accepted": True,
        "gov_ticket_id": ticket_num,
        "ward": ward,
        "category": category,
        "infrasent_ref": infrasent_ref,
        "csrf_verified": bool(csrf_token)
    }


@portal_router.post("/bbmp-sahaaya/contractor-close")
def legacy_bbmp_contractor_close(
    complaint_id: int = Form(...),
    closure_mode: str = Form("fake"),
    proof_photo: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    custom_url = None
    if proof_photo:
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        ext = os.path.splitext(proof_photo.filename or ".jpg")[1] or ".jpg"
        fname = f"portal_upload_{uuid.uuid4().hex[:8]}{ext}"
        fpath = os.path.join(settings.UPLOAD_DIR, fname)
        with open(fpath, "wb") as buf:
            shutil.copyfileobj(proof_photo.file, buf)
        custom_url = f"/uploads/{fname}"

    try:
        return agent_orchestrator.intercept_portal_closure(
            db=db,
            complaint_id=complaint_id,
            closure_mode=closure_mode,
            custom_photo_path=custom_url
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
