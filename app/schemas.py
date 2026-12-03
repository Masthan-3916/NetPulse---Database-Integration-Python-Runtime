from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, IPvAnyAddress


class DeviceCreate(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: IPvAnyAddress
    status: Literal["online", "offline"]


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: Literal["online", "offline"]


class StatusUpdate(BaseModel):
    status: Literal["online", "offline"]


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: str
    message: str
    timestamp: datetime


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]


class ProbeResponse(BaseModel):
    device_id: str
    simulated: bool
    reachable: bool