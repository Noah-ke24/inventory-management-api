import pytest
from types import SimpleNamespace
import cli


class FakeResponse:
    def __init__(self, status_code=200, data=None):
        self.status_code = status_code
        self._data = data or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception(f"HTTP {self.status_code}")

    def json(self):
        return self._data


def test_list_inventory(monkeypatch, capsys):
    def fake_get(url):
        return FakeResponse(data={"items": [{"id": 1, "product_name": "Sample", "brand": "Test", "quantity": 5, "price": 1.99}]})

    monkeypatch.setattr(cli.requests, "get", fake_get)
    cli.list_inventory()
    captured = capsys.readouterr()
    assert "Sample" in captured.out


def test_show_item(monkeypatch, capsys):
    def fake_get(url):
        return FakeResponse(data={"item": {"id": 1, "product_name": "Sample", "brand": "Test", "barcode": "123", "quantity": 5, "price": 1.99, "categories": "Test", "ingredients_text": "Test"}})

    monkeypatch.setattr(cli.requests, "get", fake_get)
    cli.show_item(1)
    captured = capsys.readouterr()
    assert "ID: 1" in captured.out
    assert "Sample" in captured.out


def test_add_item(monkeypatch, capsys):
    def fake_post(url, json):
        return FakeResponse(data={"item": {"id": 3, "product_name": "New"}})

    monkeypatch.setattr(cli.requests, "post", fake_post)
    cli.add_item("New", "000", brand="Brand", quantity=2, price=4.5)
    captured = capsys.readouterr()
    assert "Added item" in captured.out


def test_update_item(monkeypatch, capsys):
    def fake_patch(url, json):
        return FakeResponse(data={"item": {"id": 1, "quantity": 10, "price": 2.5}})

    monkeypatch.setattr(cli.requests, "patch", fake_patch)
    cli.update_item(1, quantity=10, price=2.5)
    captured = capsys.readouterr()
    assert "Updated item 1" in captured.out


def test_delete_item(monkeypatch, capsys):
    def fake_delete(url):
        return FakeResponse(data={"deleted_id": 1})

    monkeypatch.setattr(cli.requests, "delete", fake_delete)
    cli.delete_item(1)
    captured = capsys.readouterr()
    assert "Deleted item 1" in captured.out


def test_fetch_product(monkeypatch, capsys):
    def fake_get(url, params):
        return FakeResponse(data={"product": {"product_name": "Search Item", "brands": "Search Brand", "categories": "Category", "ingredients_text": "Ingredients"}})

    monkeypatch.setattr(cli.requests, "get", fake_get)
    cli.fetch_product(barcode="123456789012")
    captured = capsys.readouterr()
    assert "Search Item" in captured.out
