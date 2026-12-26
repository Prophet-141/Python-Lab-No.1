import importlib
import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"stock": {"A": 5}}), encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(cfg))
    if "app" in sys.modules:
        del sys.modules["app"]
    app_module = importlib.import_module("app")
    return TestClient(app_module.app)


def test_initial_state(client):
    r = client.get("/state")
    assert r.status_code == 200
    assert r.json() == {"available": {"A": 5}, "active_ids": []}


def test_create_and_state(client):
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5})
    assert r.status_code == 201
    assert r.json() == {"id": "r1"}
    state = client.get("/state").json()
    assert state == {"available": {"A": 0}, "active_ids": ["r1"]}


def test_cancel_returns_stock(client):
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5})
    r = client.delete("/reservations/r1")
    assert r.status_code == 204
    assert r.content == b""
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}


def test_duplicate_id(client):
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}


def test_duplicate_id_after_cancel(client):
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    client.delete("/reservations/r1")
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}


def test_unknown_sku(client):
    r = client.post("/reservations", json={"id": "r1", "sku": "Z", "quantity": 1})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_sku"}
    r2 = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    assert r2.status_code == 201


def test_invalid_quantity(client):
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 0})
    assert r.status_code == 422
    assert r.json() == {"detail": "invalid_quantity"}


def test_insufficient_stock(client):
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 6})
    assert r.status_code == 409
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}


def test_cancel_not_active(client):
    r = client.delete("/reservations/nope")
    assert r.status_code == 404
    assert r.json() == {"detail": "not_active"}


def test_missing_field_returns_422(client):
    r = client.post("/reservations", json={"id": "r1", "sku": "A"})
    assert r.status_code == 422
    assert "detail" in r.json()


def test_invalid_json_returns_422(client):
    r = client.post(
        "/reservations",
        content="{not json",
        headers={"content-type": "application/json"},
    )
    assert r.status_code == 422


def test_check_order_duplicate_before_unknown_sku(client):
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    r = client.post("/reservations", json={"id": "r1", "sku": "Z", "quantity": 0})
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}


def test_control_scenario(client):
    # 1. Зарезервировать все 5 единиц под r1
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5})
    assert r.status_code == 201

    # 2. Попытка зарезервировать ещё 1 под r2 -> 409 insufficient_stock
    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json() == {"detail": "insufficient_stock"}
    # состояние сохранилось
    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}

    # 3. Отменить r1 и повторить r2
    assert client.delete("/reservations/r1").status_code == 204
    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 201

    # 4. Итоговое состояние
    assert client.get("/state").json() == {
        "available": {"A": 4},
        "active_ids": ["r2"],
    }
