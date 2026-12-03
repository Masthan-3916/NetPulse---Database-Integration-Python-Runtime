import asyncio

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


def device_payload(device_id: str = "RTR-101") -> dict[str, str]:
    return {
        "device_id": device_id,
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }


def test_crud_summary_and_status_alert_rule(client):
    first = client.post("/devices", json=device_payload())
    second = client.post("/devices", json=device_payload("SW-102"))
    assert first.status_code == second.status_code == 201
    assert client.get("/devices/RTR-101").json()["name"] == "Branch Router"

    summary = client.get("/devices/summary").json()
    assert summary == {
        "total_devices": 2,
        "online_count": 2,
        "offline_count": 0,
        "device_types": ["router"],
    }

    assert client.patch(
        "/devices/RTR-101/status", json={"status": "offline"}
    ).status_code == 200
    assert client.patch(
        "/devices/RTR-101/status", json={"status": "offline"}
    ).status_code == 200
    alerts = client.get("/alerts").json()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"


def test_duplicate_missing_validation_health_and_probe(client, session_factory):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.post("/devices", json=device_payload()).status_code == 201
    assert client.post("/devices", json=device_payload()).status_code == 409
    assert client.get("/devices/missing").status_code == 404
    assert client.post("/devices", json={"device_id": "invalid"}).status_code == 422

    response = client.get("/devices/RTR-101/probe")
    assert response.status_code == 200
    result = response.json()
    assert result["simulated"] is True
    assert result["reachable"] is True
    with session_factory() as session:
        probe_result = asyncio.run(
            DeviceService(SQLAlchemyDeviceRepository(session)).probe("RTR-101")
        )
    assert probe_result.simulated is True
    assert client.get("/devices/RTR-101").json()["status"] == "online"
    assert client.get("/alerts").json() == []


def test_records_survive_separate_sessions(client, session_factory):
    assert client.post("/devices", json=device_payload()).status_code == 201
    with session_factory() as first_session:
        assert first_session.get(DeviceRow, "RTR-101") is not None
    with session_factory() as second_session:
        assert second_session.get(DeviceRow, "RTR-101") is not None


def test_dependency_rolls_back_status_and_alert_together(session_factory, monkeypatch):
    from datetime import datetime

    from app.db import database

    factory = session_factory
    monkeypatch.setattr(database, "SessionLocal", factory)
    with factory() as setup_session:
        setup_session.add(
            DeviceRow(
                device_id="RTR-101",
                name="Branch Router",
                device_type="router",
                ip_address="192.168.10.1",
                status="online",
            )
        )
        setup_session.commit()

    dependency = database.get_session()
    session = next(dependency)
    row = session.get(DeviceRow, "RTR-101")
    row.status = "offline"
    session.add(
        AlertRow(
            device_id="RTR-101",
            message="Device RTR-101 went offline",
            timestamp=datetime.now(),
        )
    )
    try:
        dependency.throw(RuntimeError("simulated failure before commit"))
    except RuntimeError:
        pass

    with factory() as verification_session:
        assert verification_session.get(DeviceRow, "RTR-101").status == "online"
        assert verification_session.scalars(select(AlertRow)).all() == []