import pytest
from fastapi.testclient import TestClient

from gfic.api.main import app

client = TestClient(app)


def test_health_and_catalogue():
    assert client.get("/health").json()["status"] == "ok"
    cat = client.get("/catalogue").json()
    assert len(cat) >= 100 and len({c["family"] for c in cat}) == 10


def test_crises_filters_and_compare():
    all_ = client.get("/crises").json()
    assert len(all_) >= 50
    sys_ = client.get("/crises", params={"classification": "systemic_crisis"}).json()
    assert 0 < len(sys_) < len(all_)
    cmp_ = client.get("/crises/compare", params={"ids": "thailand_1997,korea_1997"}).json()
    assert len(cmp_["crises"]) == 2


def test_missing_series_is_explicit():
    r = client.get("/series/gov_debt_gdp/ZZZ").json()
    assert r["status"] == "missing" and r["points"] == []


def test_debt_stress_endpoint():
    r = client.post("/debt/stress", json={"d0": 110, "r_eff0": 3, "market_rate": 5, "years": 5}).json()
    assert r["choc_combine"]["debt"][-1] > r["base"]["debt"][-1]


def test_investment_has_no_signal():
    assert all(t["signal"] is None for t in client.get("/investment").json())
