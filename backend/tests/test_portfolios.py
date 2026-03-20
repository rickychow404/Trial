def test_create_portfolio(client):
    resp = client.post("/api/portfolios", json={"name": "Growth", "description": "Growth stocks"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Growth"
    assert data["description"] == "Growth stocks"
    assert "id" in data


def test_list_portfolios(client):
    client.post("/api/portfolios", json={"name": "A"})
    client.post("/api/portfolios", json={"name": "B"})
    resp = client.get("/api/portfolios")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_portfolio(client):
    create_resp = client.post("/api/portfolios", json={"name": "Test"})
    pid = create_resp.json()["id"]
    resp = client.get(f"/api/portfolios/{pid}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Test"
    assert "holdings" in resp.json()


def test_get_portfolio_not_found(client):
    resp = client.get("/api/portfolios/999")
    assert resp.status_code == 404


def test_update_portfolio(client):
    create_resp = client.post("/api/portfolios", json={"name": "Old Name"})
    pid = create_resp.json()["id"]
    resp = client.put(f"/api/portfolios/{pid}", json={"name": "New Name"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "New Name"


def test_delete_portfolio(client):
    create_resp = client.post("/api/portfolios", json={"name": "ToDelete"})
    pid = create_resp.json()["id"]
    resp = client.delete(f"/api/portfolios/{pid}")
    assert resp.status_code == 204
    resp = client.get(f"/api/portfolios/{pid}")
    assert resp.status_code == 404


def test_delete_portfolio_not_found(client):
    resp = client.delete("/api/portfolios/999")
    assert resp.status_code == 404
