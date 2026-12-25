from unittest.mock import Mock
import app as m
def test_create(monkeypatch):
    res = Mock(status_code=200, json=lambda: {"name": "Mouse", "price": 1200})
    monkeypatch.setattr(m.requests, "get", lambda *a, **k: res)
    monkeypatch.setattr(m, "query", lambda *a: [(7,)])
    assert m.app.test_client().post("/orders", json={"product_id": 1}).json == {"id": 7}
def test_unknown(monkeypatch):
    monkeypatch.setattr(m.requests, "get", lambda *a, **k: Mock(status_code=404))
    assert m.app.test_client().post("/orders", json={"product_id": 9}).status_code == 404
