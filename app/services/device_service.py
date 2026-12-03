from datetime import datetime, timezone

from app.errors import DeviceNotFoundError, DuplicateDeviceError
from app.repositories.device_repository import DeviceRepository
from app.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    ProbeResponse,
)


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def create_device(self, device: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(device.device_id) is not None:
            raise DuplicateDeviceError(f"Device {device.device_id} already exists")
        return self.repository.add_device(device)

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")
        return device

    def list_devices(self) -> list[DeviceResponse]:
        return self.repository.list_devices()

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        device = self.get_device(device_id)
        was_online = device.status == "online"
        updated = self.repository.update_status(device_id, status)
        if was_online and status == "offline":
            self.repository.add_alert(
                device_id,
                f"Device {device_id} went offline",
                datetime.now(timezone.utc),
            )
        return updated

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()

    def summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        online_count = sum(device.status == "online" for device in devices)
        return DeviceSummary(
            total_devices=len(devices),
            online_count=online_count,
            offline_count=len(devices) - online_count,
            device_types=sorted({device.device_type for device in devices}),
        )

    async def probe(self, device_id: str) -> ProbeResponse:
        self.get_device(device_id)
        return ProbeResponse(device_id=device_id, simulated=True, reachable=True)