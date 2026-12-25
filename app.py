import json
import os

from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from business import BusinessError, ReservationService

DEFAULT_CONFIG = Path(__file__).parent / "examples" / "config.json"

def load_config() -> dict:
    path = Path(os.environ.get("APP_CONFIG", DEFAULT_CONFIG))
    with path.open(encoding="utf-8") as f:
        return json.load(f)


app = FastAPI(title="Последняя коробка")
service = ReservationService(load_config())


class ReservationIn(BaseModel):
    id: str = Field(..., min_length=1, pattern=r"^[A-Za-z0-9_-]+$")
    sku: str
    quantity: int


@app.exception_handler(BusinessError)
async def business_error_handler(_: Request, exc: BusinessError) -> JSONResponse:
    return JSONResponse(status_code=exc.status, content={"detail": exc.code})


@app.post("/reservations", status_code=201)
def create_reservation(payload: ReservationIn) -> dict:
    return service.reserve(payload.id, payload.sku, payload.quantity)


@app.delete("/reservations/{reservation_id}", status_code=204)
def delete_reservation(reservation_id: str) -> None:
    service.cancel(reservation_id)


@app.get("/state")
def get_state() -> dict:
    return service.state()