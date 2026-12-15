from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_ready():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"

def test_list_items():
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2

def test_create_and_fetch_item():
    new_item = {
        "id": 99,
        "name": "10GbE Network Switch",
        "sku": "NET-SW-10G",
        "quantity": 8,
        "price": 1250.00,
    }
    create_resp = client.post("/api/v1/items", json=new_item)
    assert create_resp.status_code == 201
    assert create_resp.json()["sku"] == "NET-SW-10G"

    fetch_resp = client.get("/api/v1/items/99")
    assert fetch_resp.status_code == 200
    assert fetch_resp.json()["name"] == "10GbE Network Switch"

def test_item_not_found():
    response = client.get("/api/v1/items/99999")
    assert response.status_code == 404

def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
