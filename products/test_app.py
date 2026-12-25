import app as m
def test_health(): assert m.app.test_client().get("/health").status_code == 200
def test_list(monkeypatch):
    monkeypatch.setattr(m, "query", lambda *a: [(1, "Mouse", 1200)])
    assert m.app.test_client().get("/products").json[0]["name"] == "Mouse"
def test_missing(monkeypatch):
    monkeypatch.setattr(m, "query", lambda *a: [])
    assert m.app.test_client().get("/products/9").status_code == 404
