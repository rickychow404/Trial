def _create_portfolio(client, name="Test"):
    return client.post("/api/portfolios", json={"name": name}).json()["id"]


def test_add_buy_transaction(client):
    pid = _create_portfolio(client)
    resp = client.post(
        f"/api/portfolios/{pid}/transactions",
        json={
            "ticker": "aapl",
            "transaction_type": "BUY",
            "shares": 10,
            "price_per_share": 150.0,
            "transaction_date": "2024-01-15",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["ticker"] == "AAPL"
    assert data["shares"] == 10
    assert data["transaction_type"] == "BUY"


def test_sell_within_holdings(client):
    pid = _create_portfolio(client)
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 150, "transaction_date": "2024-01-15"},
    )
    resp = client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "SELL", "shares": 5, "price_per_share": 170, "transaction_date": "2024-02-15"},
    )
    assert resp.status_code == 201


def test_sell_exceeds_holdings(client):
    pid = _create_portfolio(client)
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 5, "price_per_share": 150, "transaction_date": "2024-01-15"},
    )
    resp = client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "SELL", "shares": 10, "price_per_share": 170, "transaction_date": "2024-02-15"},
    )
    assert resp.status_code == 422


def test_holdings_cost_basis(client):
    pid = _create_portfolio(client)
    # Buy 10 @ $100
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 100, "transaction_date": "2024-01-01"},
    )
    # Buy 10 @ $200
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 200, "transaction_date": "2024-02-01"},
    )
    resp = client.get(f"/api/portfolios/{pid}/holdings")
    assert resp.status_code == 200
    holdings = resp.json()
    assert len(holdings) == 1
    h = holdings[0]
    assert h["ticker"] == "AAPL"
    assert h["total_shares"] == 20
    assert h["avg_cost_basis"] == 150.0  # (10*100 + 10*200) / 20
    assert h["total_invested"] == 3000.0


def test_holdings_after_sell(client):
    pid = _create_portfolio(client)
    # Buy 10 @ $100
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 100, "transaction_date": "2024-01-01"},
    )
    # Sell 5 @ $150 (avg cost $100, so realized gain = 5 * $50 = $250)
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "SELL", "shares": 5, "price_per_share": 150, "transaction_date": "2024-02-01"},
    )
    resp = client.get(f"/api/portfolios/{pid}/holdings")
    holdings = resp.json()
    assert len(holdings) == 1
    h = holdings[0]
    assert h["total_shares"] == 5
    assert h["avg_cost_basis"] == 100.0
    assert h["realized_gain"] == 250.0


def test_list_transactions(client):
    pid = _create_portfolio(client)
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 100, "transaction_date": "2024-01-01"},
    )
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "GOOG", "transaction_type": "BUY", "shares": 5, "price_per_share": 200, "transaction_date": "2024-01-02"},
    )
    resp = client.get(f"/api/portfolios/{pid}/transactions")
    assert resp.status_code == 200
    assert len(resp.json()) == 2

    # Filter by ticker
    resp = client.get(f"/api/portfolios/{pid}/transactions?ticker=AAPL")
    assert len(resp.json()) == 1


def test_delete_transaction(client):
    pid = _create_portfolio(client)
    create_resp = client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 100, "transaction_date": "2024-01-01"},
    )
    txn_id = create_resp.json()["id"]
    resp = client.delete(f"/api/transactions/{txn_id}")
    assert resp.status_code == 204

    resp = client.get(f"/api/portfolios/{pid}/transactions")
    assert len(resp.json()) == 0
