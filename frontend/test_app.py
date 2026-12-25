from unittest.mock import Mock
import app as m
def test_home(monkeypatch):
    def get(url, **k):
        data = [{"id": 1, "name": "Mouse", "price": 1200}] if "products" in url else []
        return Mock(json=lambda: data)
    monkeypatch.setattr(m.requests, "get", get)
    assert b"Mouse" in m.app.test_client().get("/").data
