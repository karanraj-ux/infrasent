import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.main import app


def test_agent_orchestrator_end_to_end():
    with TestClient(app) as client:
        # 1. Health & Watchdog active
        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        h_data = r_health.json()
        assert h_data["status"] == "healthy"
        assert h_data["version"] == "2.0.0"

        # 2. Import Existing Gov Ticket (Existing Ticket Audit Mode)
        r_import = client.post(
            "/api/agents/import-ticket",
            json={
                "external_ticket_id": "BBMP-TEST-2026-901",
                "portal_source": "BBMP Sahaaya 311",
                "municipal_ward": "Ward 104 - Hoskote Transit Corridor",
                "days_open": 16,
                "category": "Potholes",
                "address": "Outer Ring Road - Hoskote Junction, Bengaluru",
            },
        )
        assert r_import.status_code == 200
        imp = r_import.json()
        assert imp["status"] in ("IMPORTED_FOR_AUDIT", "ALREADY_TRACKED")
        comp_id = imp["complaint_id"]
        assert imp["is_overdue"] is True
        assert imp["overdue_hours"] > 0

        # 3. Trigger Watchdog Sweep
        r_sweep = client.post("/api/agents/watchdog/sweep")
        assert r_sweep.status_code == 200
        sw = r_sweep.json()
        assert sw["tickets_checked"] >= 1

        # 4. Run Real OpenCV Closure Audit (real, ambiguous, fake)
        for mode, expected_tier in [("real", 1), ("fake", 3)]:
            r_aud = client.post(
                f"/api/complaints/{comp_id}/audit-closure",
                data={"test_mode": mode},
            )
            assert r_aud.status_code == 200
            aud = r_aud.json()["audit_result"]
            assert aud["tier"] == expected_tier, f"Mode {mode} got tier {aud['tier']} ({aud['background_match_score']}%)"
            assert aud["audit_viz_url"] is not None
            assert aud["audit_viz_url"].startswith("/uploads/audit_viz_")
            if mode == "real":
                assert aud["homography_aligned"] is True

        # 5. Two-Way Legacy Portal Contractor Fraud Trap
        r_trap = client.post(
            "/mock-gov-portal/bbmp-sahaaya/contractor-close",
            data={"complaint_id": comp_id, "closure_mode": "fake"},
        )
        assert r_trap.status_code == 200
        assert r_trap.json()["verdict"] == "CLOSURE_INTERCEPTED_AND_BLOCKED"

        # 6. Telemetry, Ward Risk Ranking & Public Accountability Ledger
        r_tel = client.get("/api/agents/telemetry")
        assert r_tel.status_code == 200
        tel = r_tel.json()
        assert tel["engine_status"] == "ONLINE_AUTONOMOUS"
        assert tel["metrics"]["total_agent_runs"] >= 2
        assert len(tel["ward_risk_ranking"]) >= 1

        r_risk = client.get("/api/agents/ward-risk")
        assert r_risk.status_code == 200
        assert len(r_risk.json()) >= 1

        r_led = client.get("/api/agents/ledger")
        assert r_led.status_code == 200
        ledger = r_led.json()
        assert len(ledger) >= 1
