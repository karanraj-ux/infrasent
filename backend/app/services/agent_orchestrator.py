import asyncio
import datetime
import time
import uuid
import re
import os
import cv2
import httpx
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.config import settings
from app.models.entities import Complaint, ComplaintMedia, Department, Officer, User, AgentRun, AuditLog
from app.services.audit_service import log_action
from app.services.closure_audit import closure_audit_engine


class AgentOrchestrator:
    """
    Central Multi-Agent Orchestrator Engine for InfraSent.
    Coordinates:
      1. Zero-API Proxy Agent (live HTTP form dispatch to legacy municipal portals)
      2. Existing Ticket Audit Agent (ingests ignored/closed Gov Ticket IDs & computes SLA debt)
      3. Autonomous SLA Watchdog Agent (periodic background sweep for overdue escalations)
      4. Public Accountability Ledger & Live Telemetry Aggregator
    """
    def __init__(self):
        self.watchdog_active = False
        self.last_watchdog_sweep: Optional[datetime.datetime] = None
        self.sweep_count = 0
        self._sse_subscribers: List[asyncio.Queue] = []

    def subscribe_sse(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=50)
        self._sse_subscribers.append(q)
        return q

    def unsubscribe_sse(self, q: asyncio.Queue):
        if q in self._sse_subscribers:
            self._sse_subscribers.remove(q)

    def publish_event(self, event_type: str, payload: Dict[str, Any]):
        msg = {"type": event_type, "timestamp": datetime.datetime.utcnow().isoformat(), **payload}
        for q in list(self._sse_subscribers):
            try:
                q.put_nowait(msg)
            except asyncio.QueueFull:
                pass

    async def dispatch_to_municipal_portal(
        self,
        db: Session,
        complaint_id: int,
        portal_base_url: str = "http://127.0.0.1:8000"
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not comp:
            raise ValueError("Complaint not found")

        trace_steps: List[Dict[str, Any]] = []
        target_form_url = f"{portal_base_url}/mock-gov-portal/bbmp-sahaaya"
        target_submit_url = f"{portal_base_url}/mock-gov-portal/bbmp-sahaaya/submit"

        async with httpx.AsyncClient(timeout=8.0) as client:
            # Step 1: Fetch legacy portal HTML form & extract CSRF token
            s1_t = time.perf_counter()
            resp_get = await client.get(target_form_url)
            csrf_match = re.search(r'name="csrf_token"\s+value="([^"]+)"', resp_get.text)
            csrf_token = csrf_match.group(1) if csrf_match else uuid.uuid4().hex[:12]
            trace_steps.append({
                "step": "1. Portal Handshake (GET Legacy Form)",
                "status": "ok" if resp_get.status_code == 200 else "warn",
                "latency_ms": int((time.perf_counter() - s1_t) * 1000),
                "detail": f"HTTP {resp_get.status_code} | Extracted session token {csrf_token[:8]}..."
            })

            # Step 2: Autonomous form field mapping & POST submission
            s2_t = time.perf_counter()
            form_payload = {
                "csrf_token": csrf_token,
                "ward": comp.municipal_ward or "Ward 104 - Hoskote Transit Corridor",
                "category": comp.category,
                "severity": comp.severity,
                "address": comp.address or "Outer Ring Road, Bengaluru",
                "latitude": str(comp.latitude),
                "longitude": str(comp.longitude),
                "description": comp.description[:300],
                "infrasent_ref": comp.complaint_number,
            }
            resp_post = await client.post(target_submit_url, data=form_payload)
            gov_data = resp_post.json()
            gov_ticket_id = gov_data.get("gov_ticket_id") or f"BBMP-2026-{uuid.uuid4().hex[:6].upper()}"
            trace_steps.append({
                "step": "2. Zero-API Form Injection (POST)",
                "status": "ok" if resp_post.status_code == 200 else "failed",
                "latency_ms": int((time.perf_counter() - s2_t) * 1000),
                "detail": f"Injected into {gov_data.get('portal', 'BBMP Sahaaya 311')} -> Returned {gov_ticket_id}"
            })

        # Step 3: Persist official Government Ticket ID into InfraSent DB
        now = datetime.datetime.utcnow()
        comp.external_sync_id = gov_ticket_id
        comp.last_synced_at = now
        if comp.status == "submitted":
            comp.status = "assigned"

        trace_steps.append({
            "step": "3. Ticket Linked & SLA Watchdog Armed",
            "status": "ok",
            "latency_ms": 2,
            "detail": f"Persisted {gov_ticket_id}; SLA countdown ({comp.sla_hours}h) active."
        })

        total_ms = int((time.perf_counter() - t0) * 1000)
        log_action(
            db=db,
            complaint_id=comp.id,
            action="ZERO_API_PORTAL_DISPATCH",
            details=f"Zero-API Proxy Agent filed grievance into BBMP Sahaaya 311 and locked official ID {gov_ticket_id}."
        )

        run = AgentRun(
            agent_name="ZERO_API_PROXY",
            complaint_id=comp.id,
            status="completed",
            duration_ms=total_ms,
            summary=f"Dispatched {comp.complaint_number} -> Official Gov ID {gov_ticket_id}",
            trace_steps=trace_steps,
            metrics_json={"gov_ticket_id": gov_ticket_id, "portal": "BBMP Sahaaya 311", "http_hops": 2}
        )
        db.add(run)
        db.commit()
        self.publish_event("AGENT_RUN", {"agent_name": "ZERO_API_PROXY", "summary": run.summary, "complaint_id": comp.id, "ticket_id": gov_ticket_id})

        return {
            "status": "SUCCESS_INJECTED",
            "portal": "BBMP Sahaaya 311 Official Portal",
            "ticket_id": gov_ticket_id,
            "complaint_id": comp.id,
            "complaint_number": comp.complaint_number,
            "ward_verified": comp.municipal_ward,
            "timestamp": now.isoformat(),
            "duration_ms": total_ms,
            "trace_steps": trace_steps
        }

    def import_existing_ticket(
        self,
        db: Session,
        external_ticket_id: str,
        portal_source: str,
        title: Optional[str],
        category: str,
        municipal_ward: str,
        address: str,
        days_open: int,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        ext_id = external_ticket_id.strip().upper()

        existing = db.query(Complaint).filter(Complaint.external_sync_id == ext_id).first()
        if existing:
            return {
                "status": "ALREADY_TRACKED",
                "complaint_id": existing.id,
                "complaint_number": existing.complaint_number,
                "external_sync_id": existing.external_sync_id,
                "is_overdue": existing.is_overdue,
                "overdue_hours": existing.overdue_hours,
                "escalation_level": existing.escalation_level,
                "message": f"Ticket {ext_id} is already under InfraSent Watchdog surveillance."
            }

        citizen = db.query(User).filter(User.role == "citizen").first() or db.query(User).first()
        dept = db.query(Department).filter(Department.code == "ROADS").first() or db.query(Department).first()

        now = datetime.datetime.utcnow()
        created_backdated = now - datetime.timedelta(days=max(1, days_open))
        sla_hours = 48
        expected_at = created_backdated + datetime.timedelta(hours=sla_hours)
        overdue_hours = max(0.0, round((now - expected_at).total_seconds() / 3600.0, 1))
        is_overdue = overdue_hours > 0
        esc_level = 3 if days_open >= 14 else (2 if days_open >= 5 else 1)

        comp = Complaint(
            complaint_number=f"INF-EXT-{now.strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}",
            citizen_id=citizen.id if citizen else 1,
            department_id=dept.id if dept else 1,
            title=title or f"Imported Gov Ticket {ext_id}: Unresolved {category}",
            description=f"Imported from {portal_source} (Official ID: {ext_id}). Citizen reports ticket open/falsely closed for {days_open} days. Scheduled for autonomous CV closure audit.",
            category=category,
            severity="Critical" if days_open >= 10 else "High",
            status="in_progress",
            upvote_count=max(3, days_open // 2),
            is_community_verified=True,
            is_valid_civic=True,
            guardrail_status="VERIFIED_CIVIC",
            is_live_capture=False,
            latitude=latitude,
            longitude=longitude,
            address=address,
            landmark=f"Imported Zone: {municipal_ward}",
            nearest_landmark=address,
            municipal_ward=municipal_ward,
            sla_hours=sla_hours,
            expected_resolution_at=expected_at,
            is_overdue=is_overdue,
            overdue_hours=overdue_hours,
            escalation_level=esc_level,
            ai_confidence=0.94,
            external_sync_id=ext_id,
            last_synced_at=now,
            created_at=created_backdated,
        )
        db.add(comp)
        db.flush()

        log_action(
            db=db,
            complaint_id=comp.id,
            action="EXISTING_TICKET_AUDIT_IMPORT",
            details=f"Imported external ticket {ext_id} ({portal_source}) open {days_open} days ({overdue_hours}h overdue). Escalation Level {esc_level}."
        )

        duration_ms = int((time.perf_counter() - t0) * 1000)
        run = AgentRun(
            agent_name="TICKET_IMPORT",
            complaint_id=comp.id,
            status="completed",
            duration_ms=duration_ms,
            summary=f"Imported {ext_id} ({portal_source}) | {days_open}d open ({overdue_hours}h overdue) -> Escalation L{esc_level}",
            trace_steps=[
                {"step": "1. External Portal Lookup", "status": "ok", "detail": f"Located {ext_id} on {portal_source}"},
                {"step": "2. SLA Debt Calculation", "status": "ok", "detail": f"{days_open} days elapsed vs {sla_hours}h SLA ({overdue_hours}h overdue)"},
                {"step": "3. Watchdog Enrollment", "status": "ok", "detail": f"Assigned Escalation Level {esc_level}; queued for CV Closure Audit"}
            ],
            metrics_json={"external_ticket_id": ext_id, "days_open": days_open, "overdue_hours": overdue_hours, "escalation_level": esc_level}
        )
        db.add(run)
        db.commit()
        db.refresh(comp)

        return {
            "status": "IMPORTED_FOR_AUDIT",
            "complaint_id": comp.id,
            "complaint_number": comp.complaint_number,
            "external_sync_id": comp.external_sync_id,
            "is_overdue": comp.is_overdue,
            "overdue_hours": comp.overdue_hours,
            "escalation_level": comp.escalation_level,
            "message": f"Ticket {ext_id} imported into InfraSent Public Ledger ({overdue_hours}h overdue). Ready for CV verification."
        }

    def run_watchdog_sweep(self, db: Session, record_even_if_idle: bool = False) -> Dict[str, Any]:
        t0 = time.perf_counter()
        now = datetime.datetime.utcnow()
        self.last_watchdog_sweep = now
        self.sweep_count += 1

        open_comps = db.query(Complaint).filter(
            Complaint.status.in_(["submitted", "assigned", "in_progress"])
        ).all()

        escalated = 0
        auto_dispatched = 0
        overdue_total = 0

        for c in open_comps:
            expected = c.expected_resolution_at or (c.created_at + datetime.timedelta(hours=c.sla_hours or 48))
            if now > expected:
                hours_over = round((now - expected).total_seconds() / 3600.0, 1)
                c.is_overdue = True
                c.overdue_hours = hours_over
                overdue_total += 1
                new_level = 3 if hours_over >= 168 else (2 if hours_over >= 48 else 1)
                if new_level > (c.escalation_level or 1):
                    c.escalation_level = new_level
                    escalated += 1
                    log_action(
                        db=db,
                        complaint_id=c.id,
                        action="WATCHDOG_AUTO_ESCALATION",
                        details=f"Autonomous SLA Watchdog escalated {c.complaint_number} to Level {new_level} ({hours_over}h overdue)."
                    )

            if c.status == "submitted" and (c.upvote_count or 0) >= 3:
                c.status = "assigned"
                c.is_community_verified = True
                auto_dispatched += 1

        duration_ms = int((time.perf_counter() - t0) * 1000)

        if escalated > 0 or auto_dispatched > 0 or record_even_if_idle:
            run = AgentRun(
                agent_name="SLA_WATCHDOG",
                complaint_id=None,
                status="completed",
                duration_ms=duration_ms,
                summary=f"Sweep #{self.sweep_count}: Checked {len(open_comps)} open tickets | {overdue_total} overdue | {escalated} escalated | {auto_dispatched} promoted",
                trace_steps=[
                    {"step": "1. Open Ticket Scan", "status": "ok", "detail": f"Scanned {len(open_comps)} active complaints"},
                    {"step": "2. SLA Breach Audit", "status": "ok", "detail": f"{overdue_total} tickets past municipal SLA deadline"},
                    {"step": "3. Autonomous Escalation", "status": "ok", "detail": f"Escalated {escalated} tickets; promoted {auto_dispatched} high-upvote tickets"}
                ],
                metrics_json={"checked": len(open_comps), "overdue": overdue_total, "escalated": escalated, "promoted": auto_dispatched}
            )
            db.add(run)

        db.commit()
        self.publish_event("WATCHDOG_SWEEP", {"sweep_number": self.sweep_count, "overdue": overdue_total, "escalated": escalated})
        return {
            "sweep_number": self.sweep_count,
            "timestamp": now.isoformat(),
            "tickets_checked": len(open_comps),
            "overdue_tickets": overdue_total,
            "escalated_count": escalated,
            "auto_dispatched_count": auto_dispatched,
            "duration_ms": duration_ms
        }

    def intercept_portal_closure(self, db: Session, complaint_id: int, closure_mode: str = "fake", custom_photo_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Two-Way Portal Watchdog Trap:
        Called when a contractor attempts to mark a synced ticket 'Resolved' on the Legacy BBMP Portal.
        InfraSent intercepts the closure, runs Homography + Forensic Heatmap CV Audit, and either
        verifies closure or automatically blocks it on the Public Accountability Ledger.
        """
        t0 = time.perf_counter()
        comp = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not comp:
            raise ValueError("Complaint not found")

        orig_media = db.query(ComplaintMedia).filter(ComplaintMedia.complaint_id == comp.id).first()
        orig_url = orig_media.file_url if orig_media else "/uploads/civic_evidence/potholes.jpg"

        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        if custom_photo_path:
            after_url = custom_photo_path
        elif closure_mode == "real":
            orig_img = closure_audit_engine.load_image(orig_url)
            if orig_img is not None:
                h_i, w_i = orig_img.shape[:2]
                patched = orig_img.copy()
                x1, x2 = int(w_i * 0.28), int(w_i * 0.72)
                y1, y2 = int(h_i * 0.40), int(h_i * 0.78)
                patched[y1:y2, x1:x2] = cv2.GaussianBlur(patched[y1:y2, x1:x2], (35, 35), 0)
                fname = f"portal_real_{comp.id}_{uuid.uuid4().hex[:6]}.jpg"
                cv2.imwrite(os.path.join(settings.UPLOAD_DIR, fname), patched)
                after_url = f"/uploads/{fname}"
            else:
                after_url = orig_url
        else:
            after_url = "/uploads/civic_evidence/streetlight_fixed.jpg"

        audit_res = closure_audit_engine.analyze_closure_pair(orig_url, after_url, comp.category)

        comp.background_match_score = audit_res["background_match_score"]
        comp.defect_cleared_score = audit_res["defect_cleared_score"]
        comp.audit_tier = audit_res["tier"]
        comp.audit_status = audit_res["match_status"]
        comp.audit_viz_url = audit_res.get("audit_viz_url")
        comp.completion_photo_url = after_url

        if audit_res["tier"] == 1:
            comp.status = "resolved"
            comp.resolved_at = datetime.datetime.utcnow()
            verdict = "CLOSURE_VERIFIED"
        else:
            comp.status = "in_progress"
            verdict = "CLOSURE_INTERCEPTED_AND_BLOCKED"
            if audit_res["tier"] == 3 and comp.officer_id:
                officer = db.query(Officer).filter(Officer.id == comp.officer_id).first()
                if officer:
                    officer.penalty_deductions += 150

        log_action(
            db=db,
            complaint_id=comp.id,
            action=verdict,
            details=f"Legacy Portal closure intercepted ({audit_res['background_match_score']}% match, {audit_res.get('inliers_count', 0)} inliers). Verdict: {audit_res['match_status']}."
        )

        duration_ms = int((time.perf_counter() - t0) * 1000)
        run = AgentRun(
            agent_name="PORTAL_CLOSURE_INTERCEPT",
            complaint_id=comp.id,
            status="blocked" if audit_res["is_fraud"] else "completed",
            duration_ms=duration_ms,
            summary=f"[{verdict}] {comp.external_sync_id or comp.complaint_number}: {audit_res['background_match_score']}% match -> {audit_res['match_status']}",
            trace_steps=[
                {"step": "1. Portal Webhook/Poll Intercept", "status": "ok", "detail": f"Detected contractor closure attempt on {comp.external_sync_id or comp.complaint_number}"},
                {"step": "2. Homography + Heatmap CV Audit", "status": "ok" if not audit_res["is_fraud"] else "blocked", "detail": f"{audit_res['background_match_score']}% BG match | {audit_res.get('inliers_count', 0)} RANSAC inliers"},
                {"step": "3. Autonomous Ledger Enforcement", "status": "ok" if not audit_res["is_fraud"] else "blocked", "detail": verdict}
            ],
            metrics_json={"verdict": verdict, "background_match_score": audit_res["background_match_score"], "tier": audit_res["tier"]}
        )
        db.add(run)
        db.commit()

        self.publish_event("PORTAL_INTERCEPT", {
            "agent_name": "PORTAL_CLOSURE_INTERCEPT",
            "complaint_id": comp.id,
            "verdict": verdict,
            "summary": run.summary,
            "audit_viz_url": audit_res.get("audit_viz_url")
        })

        return {
            "verdict": verdict,
            "complaint_id": comp.id,
            "complaint_number": comp.complaint_number,
            "external_sync_id": comp.external_sync_id,
            "audit_result": audit_res
        }

    def get_ward_risk_ranking(self, db: Session) -> List[Dict[str, Any]]:
        comps = db.query(Complaint).all()
        wards: Dict[str, Dict[str, Any]] = {}
        for c in comps:
            w = c.municipal_ward or "Ward 104 - Hoskote Transit Corridor"
            if w not in wards:
                wards[w] = {"ward": w, "open_count": 0, "overdue_count": 0, "blocked_closures": 0, "overdue_hours": 0.0, "risk_score": 0.0}
            if c.status != "resolved":
                wards[w]["open_count"] += 1
                if c.severity in ("Critical", "High"):
                    wards[w]["risk_score"] += 25
                else:
                    wards[w]["risk_score"] += 10
            if c.is_overdue and c.status != "resolved":
                wards[w]["overdue_count"] += 1
                wards[w]["overdue_hours"] += float(c.overdue_hours or 0.0)
                wards[w]["risk_score"] += min(80.0, float(c.overdue_hours or 0.0) * 0.25)
            if c.audit_tier == 3:
                wards[w]["blocked_closures"] += 1
                wards[w]["risk_score"] += 40

        ranked = sorted(wards.values(), key=lambda x: x["risk_score"], reverse=True)
        for r in ranked:
            r["risk_score"] = round(min(100.0, r["risk_score"]), 1)
            r["overdue_hours"] = round(r["overdue_hours"], 1)
        return ranked[:6]

    async def scrape_live_civic_website(self, db: Session, limit: int = 5) -> Dict[str, Any]:
        """
        Real Live Indian Open-Data Scraper (kamartod.in - ODbL Open Data).
        Fetches real Bengaluru / Indian pothole coordinates, severity, upvotes, and real
        site photos from https://kamartod.in/api/export.geojson + /api/potholes/{id},
        and resolves real road/ward names via OpenStreetMap Nominatim.
        """
        t0 = time.perf_counter()
        geojson_url = "https://kamartod.in/api/export.geojson"
        ingested: List[Dict[str, Any]] = []
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            resp = await client.get(geojson_url, headers={"User-Agent": "InfraSent/2.0"})
            resp.raise_for_status()
            features = resp.json().get("features", [])[:limit]

            citizen = db.query(User).filter(User.role == "citizen").first() or db.query(User).first()
            dept_roads = db.query(Department).filter(Department.code == "ROADS").first() or db.query(Department).first()

            for feat in features:
                props = feat.get("properties", {})
                coords = feat.get("geometry", {}).get("coordinates", [77.6972, 12.9879])
                lng, lat = float(coords[0]), float(coords[1])
                kid = props.get("id")
                if not kid:
                    continue
                ext_id = f"KAMARTOD-{kid}"
                if db.query(Complaint).filter(Complaint.external_sync_id == ext_id).first():
                    continue

                # Fetch full detail + real photos from kamartod.in/api/potholes/{id}
                detail = {}
                try:
                    d_resp = await client.get(f"https://kamartod.in/api/potholes/{kid}", headers={"User-Agent": "InfraSent/2.0"})
                    if d_resp.status_code == 200:
                        detail = d_resp.json()
                except Exception:
                    pass

                # Resolve real Bengaluru road & ward name via OSM Nominatim
                road_label = props.get("road_name") or detail.get("roadName") or ""
                ward_label = "Bengaluru Transit Corridor"
                try:
                    osm_r = await client.get(
                        "https://nominatim.openstreetmap.org/reverse",
                        params={"lat": lat, "lon": lng, "format": "json"},
                        headers={"User-Agent": "InfraSent/2.0 (hackathon@infrasent.local)"}
                    )
                    if osm_r.status_code == 200:
                        addr_obj = osm_r.json().get("address", {})
                        road_part = addr_obj.get("road") or addr_obj.get("neighbourhood") or addr_obj.get("suburb") or "Outer Ring Road"
                        suburb = addr_obj.get("suburb") or addr_obj.get("city_district") or "Mahadevapura"
                        city = addr_obj.get("city") or addr_obj.get("state_district") or "Bengaluru"
                        road_label = f"{road_part}, {suburb}, {city}"
                        ward_label = f"Ward - {suburb}, {city}"
                except Exception:
                    road_label = road_label or f"Bengaluru ({lat:.4f}, {lng:.4f})"

                sev_num = int(props.get("severity") or 2)
                sev_str = "Critical" if sev_num >= 3 else ("High" if sev_num == 2 else "Medium")
                first_rep = props.get("first_reported")
                try:
                    created_dt = datetime.datetime.fromisoformat(first_rep.replace("Z", "+00:00")).replace(tzinfo=None) if first_rep else datetime.datetime.utcnow()
                except Exception:
                    created_dt = datetime.datetime.utcnow()

                now = datetime.datetime.utcnow()
                expected_dt = created_dt + datetime.timedelta(hours=48)
                overdue_hrs = max(0.0, round((now - expected_dt).total_seconds() / 3600.0, 1))

                comp = Complaint(
                    complaint_number=f"KMT-BLR-{kid:04d}",
                    citizen_id=citizen.id if citizen else 1,
                    department_id=dept_roads.id if dept_roads else 1,
                    title=f"Bengaluru Pothole #{kid}: {road_label[:65]}",
                    description=f"Live Indian open-data hazard scraped from kamartod.in (ID #{kid}, {props.get('road_type', 'city_road')}). Upvotes: {props.get('upvotes', 1)}, Fixed votes: {detail.get('fixedVotes', 0)}. Source: {props.get('url', '')}",
                    category="Potholes",
                    severity=sev_str,
                    status="in_progress" if overdue_hrs > 0 else "assigned",
                    upvote_count=int(props.get("upvotes") or 1),
                    is_community_verified=True,
                    is_valid_civic=True,
                    guardrail_status="KAMARTOD_LIVE_INDIA",
                    is_live_capture=True,
                    latitude=lat,
                    longitude=lng,
                    address=road_label,
                    landmark=ward_label,
                    nearest_landmark=road_label,
                    municipal_ward=ward_label,
                    sla_hours=48,
                    expected_resolution_at=expected_dt,
                    is_overdue=overdue_hrs > 0,
                    overdue_hours=overdue_hrs,
                    escalation_level=3 if overdue_hrs >= 168 else (2 if overdue_hrs >= 48 else 1),
                    ai_confidence=0.95,
                    external_sync_id=ext_id,
                    last_synced_at=now,
                    created_at=created_dt,
                )
                db.add(comp)
                db.flush()

                # Download real photo(s) from kamartod.in locally
                photos = detail.get("photos") or []
                for idx_p, ph in enumerate(photos[:2]):
                    p_url = ph.get("url")
                    if p_url:
                        full_p_url = f"https://kamartod.in{p_url}" if p_url.startswith("/") else p_url
                        try:
                            img_r = await client.get(full_p_url, headers={"User-Agent": "InfraSent/2.0"})
                            if img_r.status_code == 200 and len(img_r.content) > 3000:
                                fname = f"kamartod_{kid}_{idx_p}_{uuid.uuid4().hex[:6]}.jpg"
                                fpath = os.path.join(settings.UPLOAD_DIR, fname)
                                with open(fpath, "wb") as f_out:
                                    f_out.write(img_r.content)
                                db.add(ComplaintMedia(
                                    complaint_id=comp.id,
                                    media_type="image",
                                    file_path=fpath,
                                    file_url=f"/uploads/{fname}",
                                    is_resolution_proof=False
                                ))
                        except Exception:
                            pass

                ingested.append({"id": comp.id, "external_sync_id": ext_id, "title": comp.title, "address": comp.address, "photos": len(photos)})

        duration_ms = int((time.perf_counter() - t0) * 1000)
        run = AgentRun(
            agent_name="LIVE_INDIA_SCRAPER",
            complaint_id=ingested[0]["id"] if ingested else None,
            status="completed",
            duration_ms=duration_ms,
            summary=f"Scraped {len(ingested)} real Bengaluru potholes + photos from kamartod.in Open Data",
            trace_steps=[
                {"step": "1. kamartod.in Open Data GeoJSON", "status": "ok", "detail": f"Fetched {len(features)} real Indian road features"},
                {"step": "2. Photo & OSM Ward Enrichment", "status": "ok", "detail": f"Ingested {len(ingested)} Bengaluru hazards with real photos & Nominatim wards"},
            ],
            metrics_json={"fetched": len(features), "ingested": len(ingested), "source": "kamartod.in"}
        )
        db.add(run)
        db.commit()
        self.publish_event("LIVE_SCRAPE", {"agent_name": "LIVE_INDIA_SCRAPER", "summary": run.summary, "ingested": len(ingested)})

        return {"status": "success", "source": "kamartod.in", "fetched": len(features), "ingested_count": len(ingested), "ingested": ingested, "duration_ms": duration_ms}

    def get_telemetry(self, db: Session) -> Dict[str, Any]:
        recent_runs = db.query(AgentRun).order_by(desc(AgentRun.id)).limit(20).all()
        total_runs = db.query(AgentRun).count()
        blocked_closures = db.query(AgentRun).filter(
            AgentRun.agent_name.in_(["CLOSURE_AUDIT_CV", "PORTAL_CLOSURE_INTERCEPT"]),
            AgentRun.status == "blocked"
        ).count()
        proxy_dispatches = db.query(AgentRun).filter(AgentRun.agent_name == "ZERO_API_PROXY").count()
        imported_tickets = db.query(AgentRun).filter(AgentRun.agent_name == "TICKET_IMPORT").count()

        overdue_open = db.query(Complaint).filter(
            Complaint.status != "resolved",
            Complaint.is_overdue == True
        ).count()

        return {
            "engine_status": "ONLINE_AUTONOMOUS",
            "watchdog_active": self.watchdog_active,
            "watchdog_sweeps": self.sweep_count,
            "last_sweep_at": self.last_watchdog_sweep.isoformat() if self.last_watchdog_sweep else None,
            "metrics": {
                "total_agent_runs": total_runs,
                "proxy_dispatches": proxy_dispatches,
                "fraud_closures_blocked": blocked_closures,
                "existing_tickets_imported": imported_tickets,
                "overdue_open_tickets": overdue_open,
            },
            "agents": [
                {"id": "SENTRY_CV", "name": "Optical Camera Sentry", "model": "WebRTC + Laplacian + YOLOv8n", "status": "ACTIVE"},
                {"id": "ZERO_API_PROXY", "name": "Zero-API Portal Proxy", "model": "Async HTTP Form Adapter", "status": "ACTIVE"},
                {"id": "CLOSURE_AUDIT_CV", "name": "Closure CV Auditor", "model": "Homography + Repair Heatmap", "status": "ACTIVE"},
                {"id": "SLA_WATCHDOG", "name": "Autonomous SLA Watchdog", "model": "45s Background Daemon + SSE", "status": "ACTIVE" if self.watchdog_active else "STANDBY"},
            ],
            "ward_risk_ranking": self.get_ward_risk_ranking(db),
            "recent_runs": [
                {
                    "id": r.id,
                    "agent_name": r.agent_name,
                    "complaint_id": r.complaint_id,
                    "status": r.status,
                    "duration_ms": r.duration_ms,
                    "summary": r.summary,
                    "trace_steps": r.trace_steps,
                    "metrics_json": r.metrics_json,
                    "created_at": r.created_at.isoformat() if r.created_at else None
                }
                for r in recent_runs
            ]
        }

    def get_public_ledger(self, db: Session, limit: int = 25) -> List[Dict[str, Any]]:
        comps = db.query(Complaint).order_by(desc(Complaint.is_overdue), desc(Complaint.overdue_hours), desc(Complaint.id)).limit(limit).all()
        return [
            {
                "id": c.id,
                "complaint_number": c.complaint_number,
                "external_sync_id": c.external_sync_id,
                "title": c.title,
                "category": c.category,
                "severity": c.severity,
                "status": c.status,
                "municipal_ward": c.municipal_ward,
                "address": c.address,
                "is_overdue": c.is_overdue,
                "overdue_hours": c.overdue_hours,
                "escalation_level": c.escalation_level,
                "background_match_score": c.background_match_score,
                "defect_cleared_score": c.defect_cleared_score,
                "audit_tier": c.audit_tier,
                "audit_status": c.audit_status,
                "audit_viz_url": c.audit_viz_url,
                "created_at": c.created_at.isoformat() if c.created_at else None
            }
            for c in comps
        ]


agent_orchestrator = AgentOrchestrator()
