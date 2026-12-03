from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, status

from app.db.database import create_tables
from app.dependencies import get_device_service
from app.errors import DeviceNotFoundError, DuplicateDeviceError
from app.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    ProbeResponse,
    StatusUpdate,
)
from app.services.device_service import DeviceService


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_tables()
    yield


app = FastAPI(title="NetPulse", version="1.0.0", lifespan=lifespan)
ServiceDep = Annotated[DeviceService, Depends(get_device_service)]


@app.exception_handler(DuplicateDeviceError)
async def duplicate_device_handler(_, exc: DuplicateDeviceError):
    from fastapi.responses import JSONResponse

    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(_, exc: DeviceNotFoundError):
    from fastapi.responses import JSONResponse

    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device: DeviceCreate, service: ServiceDep) -> DeviceResponse:
    return service.create_device(device)


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: ServiceDep) -> list[DeviceResponse]:
    return service.list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary(service: ServiceDep) -> DeviceSummary:
    return service.summary()


@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: ServiceDep) -> DeviceResponse:
    return service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(
    device_id: str, update: StatusUpdate, service: ServiceDep
) -> DeviceResponse:
    return service.update_status(device_id, update.status)


@app.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: ServiceDep) -> list[AlertResponse]:
    return service.list_alerts()


@app.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str, service: ServiceDep) -> ProbeResponse:
    return await service.probe(device_id)