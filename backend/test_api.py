from fastapi.testclient import TestClient
from backend.app.main import app
import pytest

client = TestClient(app)

def test_read_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_transaction():
    response = client.post("/transactions", json={
        "item_id": 1,
        "operation_type": "IN",
        "quantity": 2.0
    })
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 2.0
    assert data["operation_type"] == "IN"

    # Verify inventory is updated by fetching the item again
    response = client.get("/items")
    items = response.json()
    item1 = next(i for i in items if i["id"] == 1)
    assert item1["inventory"]["quantity"] > 0
