import pytest

from authsdk import issue_token
from orders.app import create_app

SECRET = "test-secret"


@pytest.fixture
def client():
    return create_app(SECRET).test_client()


def bearer(sub="svc-shop", scopes="orders:read orders:write", **kwargs):
    return {"Authorization": "Bearer " + issue_token(SECRET, sub, scopes=scopes, **kwargs)}


def test_health_needs_no_token(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_missing_token_is_401(client):
    assert client.get("/orders").status_code == 401


def test_wrong_secret_is_401(client):
    headers = {"Authorization": "Bearer " + issue_token("other", "svc-shop", scopes="orders:read")}
    assert client.get("/orders", headers=headers).status_code == 401


def test_expired_token_is_401(client):
    response = client.get("/orders", headers=bearer(ttl=-1))
    assert response.status_code == 401
    assert response.get_json() == {"error": "token expired"}


def test_missing_scope_is_403(client):
    response = client.post("/orders", json={"sku": "A1"}, headers=bearer(scopes="orders:read"))
    assert response.status_code == 403


def test_create_and_list_orders_per_owner(client):
    created = client.post("/orders", json={"sku": "A1", "quantity": 2}, headers=bearer())
    assert created.status_code == 201
    assert created.get_json() == {"id": 1, "sku": "A1", "quantity": 2, "owner": "svc-shop"}
    assert len(client.get("/orders", headers=bearer()).get_json()["orders"]) == 1
    assert client.get("/orders", headers=bearer(sub="svc-other")).get_json() == {"orders": []}


def test_sku_is_required(client):
    assert client.post("/orders", json={}, headers=bearer()).status_code == 400
