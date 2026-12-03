from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.repositories.device_repository import DeviceRepository
from app.schemas import AlertResponse, DeviceCreate, DeviceResponse


class SQLAlchemyDeviceRepository(DeviceRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        row = DeviceRow(
            device_id=device.device_id,
            name=device.name,
            device_type=device.device_type,
            ip_address=str(device.ip_address),
            status=device.status,
        )
        self.session.add(row)
        self.session.flush()
        return DeviceResponse.model_validate(row)

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self.session.scalar(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        )
        return DeviceResponse.model_validate(row) if row is not None else None

    def list_devices(self) -> list[DeviceResponse]:
        rows = self.session.scalars(
            select(DeviceRow).order_by(DeviceRow.device_id)
        ).all()
        return [DeviceResponse.model_validate(row) for row in rows]

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        row = self.session.get(DeviceRow, device_id)
        if row is None:
            raise LookupError(f"Device {device_id} not found")
        row.status = status
        self.session.flush()
        return DeviceResponse.model_validate(row)

    def add_alert(self, device_id: str, message: str, timestamp: datetime) -> None:
        self.session.add(
            AlertRow(device_id=device_id, message=message, timestamp=timestamp)
        )

    def list_alerts(self) -> list[AlertResponse]:
        rows = self.session.scalars(
            select(AlertRow).order_by(AlertRow.id)
        ).all()
        return [AlertResponse.model_validate(row) for row in rows]