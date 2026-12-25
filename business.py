from __future__ import annotations
from dataclasses import dataclass, field

class BusinessError(Exception):
    def __init__(self, status: int, code: str) -> None:
        super().__init__(code)
        self.status = status
        self.code = code

@dataclass
class ReservationService:
    stock: dict[str, int]
    used_ids: set[str] = field(default_factory=set)
    active: dict[str, tuple[str, int]] = field(default_factory=dict)

    def __init__(self, config: dict) -> None:
        self.stock = dict(config.get("stock", {}))
        self.used_ids = set()
        self.active = {}

    def reserve(self, reservation_id: str, sku: str, quantity: int) -> dict:
        if reservation_id in self.used_ids:
            raise BusinessError(409, "duplicate_id")
        if sku not in self.stock:
            raise BusinessError(404, "unknown_sku")
        if quantity < 1:
            raise BusinessError(422, "invalid_quantity")
        if self.stock[sku] < quantity:
            raise BusinessError(409, "unsufficient_stock")

        self.stock[sku] -= quantity
        self.used_ids.add(reservation_id)
        self.active[reservation_id] = (sku, quantity)
        return {"id": reservation_id}

def cancel(self, reservation_id: str) -> None:
    if reservation_id not in self.active:
        raise BusinessError(404, "not_active")
    sku, quantity = self.active.pop(reservation_id)
    self.stock[sku] += quantity

def state(self) -> dict:
    return {
        "available": dict(self.stock),
        "active_ids": sorted(self.active),
    }