import json
import pytest
from app import app, inventory, fetch_product_info


@pytest.fixture(autouse=True)
def reset_inventory(monkeypatch):
    original = [item.copy() for item in inventory]
    yield
    inventory.clear()
    inventory.extend(original)


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_get_all_inventory(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == 1
    assert isinstance(data["items"], list)


def test_get_single_item(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    item = response.get_json()["item"]
    assert item["id"] == 1
    assert item["product_name"] == "Organic Almond Milk"


def test_create_inventory_item(client, monkeypatch):
    def fake_fetch_product_info(barcode=None, name=None):
        return {
            "product_name": "Test Product",
            "brands": "Test Brand",
            "categories": "Test Category",
            "ingredients_text": "Test ingredients",
        }

    monkeypatch.setattr("app.fetch_product_info", fake_fetch_product_info)
    response = client.post(
        "/inventory",
        data=json.dumps({"product_name": "New Item", "barcode": "000000000000", "quantity": 10, "price": 5.0}),
        content_type="application/json",
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["item"]["id"] > 0
    assert data["item"]["product_name"] == "Test Product"


def test_update_inventory_item(client):
    response = client.patch(
        "/inventory/1",
        data=json.dumps({"quantity": 15, "price": 4.49}),
        content_type="application/json",
    )
    assert response.status_code == 200
    item = response.get_json()["item"]
    assert item["quantity"] == 15
    assert item["price"] == 4.49


def test_delete_inventory_item(client):
    response = client.delete("/inventory/1")
    assert response.status_code == 200
    assert response.get_json()["deleted_id"] == 1
    assert all(item["id"] != 1 for item in inventory)


def test_fetch_product_info_by_name(monkeypatch):
    class FakeResponse:
        def __init__(self, json_data):
            self._json = json_data
            self.status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return self._json

    def fake_get(url, params=None, timeout=None):
        return FakeResponse({"products": [{"product_name": "Search Item", "brands": "Search Brand", "categories": "Search Category", "ingredients_text": "Search ingredients"}]})

    monkeypatch.setattr("app.requests.get", fake_get)
    product = fetch_product_info(name="Search")
    assert product["product_name"] == "Search Item"


def test_fetch_product_info_by_barcode(monkeypatch):
    class FakeResponse:
        def __init__(self, json_data):
            self._json = json_data
            self.status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return self._json

    def fake_get(url, timeout=None):
        return FakeResponse({"status": 1, "product": {"product_name": "Barcode Item", "brands": "Barcode Brand"}})

    monkeypatch.setattr("app.requests.get", fake_get)
    product = fetch_product_info(barcode="123456789012")
    assert product["product_name"] == "Barcode Item"
