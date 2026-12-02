from billing import calculate_invoice


def test_basic_invoice():
    r = calculate_invoice({"region": "UK"}, [{"unit_price": 10, "qty": 2}])
    assert r["total"] == "24.00"
