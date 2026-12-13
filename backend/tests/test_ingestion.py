"""Tests des connecteurs sur des réponses au format exact des API (fixtures de test, pas des données réelles)."""
import datetime as dt
import io
import json
import zipfile

import httpx
import pandas as pd
import pytest

from gfic.ingestion.base import period_end, to_float
from gfic.ingestion.connectors import BIS, ECB, FRED, OECD, WID, IMFDataMapper, OWIDGithub, WorldBank
from gfic.storage.store import Store
from gfic.validation.quality import validate_series


def client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_period_parsing():
    assert period_end("2024") == ("2024", dt.date(2024, 12, 31))
    assert period_end("2024-Q1") == ("2024-Q1", dt.date(2024, 3, 31))
    assert period_end("2023Q4") == ("2023-Q4", dt.date(2023, 12, 31))
    assert period_end("2024-02") == ("2024-02", dt.date(2024, 2, 29))
    assert period_end("2024-11-29")[1] == dt.date(2024, 11, 29)
    with pytest.raises(ValueError):
        period_end("T3 2024")


def test_missing_markers_never_become_zero():
    for m in [None, "", ".", "NA", "..", "NaN"]:
        assert to_float(m) is None
    assert to_float("1,234.5") == 1234.5 and to_float(0) == 0.0


def test_worldbank(tmp_path):
    body = [{"page": 1, "pages": 1, "total": 2},
            [{"indicator": {"id": "GC.DOD.TOTL.GD.ZS"}, "country": {"id": "FR"}, "countryiso3code": "FRA", "date": "2023", "value": 111.1},
             {"indicator": {"id": "GC.DOD.TOTL.GD.ZS"}, "country": {"id": "FR"}, "countryiso3code": "FRA", "date": "2022", "value": None}]]
    seen = {}
    def h(req):
        seen["url"] = str(req.url); return httpx.Response(200, json=body)
    res = WorldBank(client(h), raw_dir=tmp_path).fetch("x", "GC.DOD.TOTL.GD.ZS", "FRA")
    assert res.ok and "api.worldbank.org/v2/country/FRA/indicator/GC.DOD.TOTL.GD.ZS" in seen["url"]
    assert [o.value for o in res.observations] == [111.1, None]
    assert res.provenance.sha256 and list((tmp_path / "worldbank").iterdir())


def test_worldbank_error_message(tmp_path):
    h = lambda req: httpx.Response(200, json=[{"message": [{"id": "120", "value": "Invalid value"}]}])
    res = WorldBank(client(h), raw_dir=tmp_path).fetch("x", "BAD", "FRA")
    assert res.provenance.status == "parse_error" and not res.observations


def test_imf_datamapper_projection_flag(tmp_path):
    body = {"values": {"GGXWDG_NGDP": {"USA": {"2025": 122.0, "2027": 125.5}}}, "api": {"version": "1"}}
    res = IMFDataMapper(client(lambda r: httpx.Response(200, json=body)), raw_dir=tmp_path).fetch(
        "gov_debt_gdp", "GGXWDG_NGDP", last_actual_year=2025)
    st = {o.period: o.status for o in res.observations}
    assert st == {"2025": "observed", "2027": "official_projection"}


def test_bis_csv_and_country_key(tmp_path):
    csv_body = "FREQ,BORROWERS_CTY,TC_BORROWERS,TIME_PERIOD,OBS_VALUE\nQ,US,P,2024-Q1,150.2\nQ,US,P,2024-Q2,\n"
    seen = {}
    def h(req):
        seen["url"] = str(req.url); return httpx.Response(200, text=csv_body)
    res = BIS(client(h), raw_dir=tmp_path).fetch("private_credit_gdp", "WS_TC/Q.{CC}.P.A.M.770.A", "USA")
    assert "api/v1/data/WS_TC/Q.US.P.A.M.770.A" in seen["url"]
    assert [(o.country, o.period, o.value) for o in res.observations] == [("USA", "2024-Q1", 150.2), ("USA", "2024-Q2", None)]


def test_bis_http_error_is_logged_not_raised(tmp_path):
    res = BIS(client(lambda r: httpx.Response(404, text="not found")), raw_dir=tmp_path).fetch("x", "WS_TC/Q.{CC}.P", "USA")
    assert res.provenance.status == "http_error" and res.observations == []


def test_network_block_is_reported(tmp_path):
    def h(req):
        raise httpx.ConnectError("403 proxy")
    res = BIS(client(h), raw_dir=tmp_path).fetch("x", "WS_TC/Q.{CC}.P", "USA")
    assert res.provenance.status == "blocked"


def test_fred_public_csv_without_key_and_hides_key(tmp_path, monkeypatch):
    from gfic.config import settings
    monkeypatch.setattr(settings, "fred_api_key", None)
    csv_body = "observation_date,DGS10\n2024-01-02,3.95\n2024-01-03,\n"
    seen = {}
    def h(req):
        seen["url"] = str(req.url); return httpx.Response(200, text=csv_body)
    res = FRED(client(h), raw_dir=tmp_path).fetch("x", "DGS10")
    assert "fredgraph.csv?id=DGS10" in seen["url"] and [o.value for o in res.observations] == [3.95, None]
    assert FRED(raw_dir=tmp_path).fetch("x", "DGS10", realtime_start="2010-01-01").provenance.status == "config_error"
    monkeypatch.setattr(settings, "fred_api_key", "SECRET")
    body = {"observations": [{"date": "2024-01-02", "value": "3.95"}, {"date": "2024-01-03", "value": "."}]}
    res = FRED(client(lambda r: httpx.Response(200, json=body)), raw_dir=tmp_path).fetch("x", "DGS10")
    assert [o.value for o in res.observations] == [3.95, None] and "SECRET" not in res.provenance.url


def test_fred_ratio_code_and_error_redaction(tmp_path, monkeypatch):
    from gfic.config import settings
    monkeypatch.setattr(settings, "fred_api_key", "SECRET")
    data = {"CP": [("2024-01-01", "300"), ("2024-04-01", "330")], "GDP": [("2024-01-01", "2000"), ("2024-07-01", "2100")]}
    def h(req):
        obs = [{"date": d, "value": v} for d, v in data[req.url.params["series_id"]]]
        return httpx.Response(200, json={"observations": obs})
    res = FRED(client(h), raw_dir=tmp_path).fetch("corporate_profits_gdp", "CP / GDP")
    assert res.provenance.status == "ok" and "SECRET" not in res.provenance.url
    assert [(o.value, o.status) for o in res.observations] == [(15.0, "derived"), (None, "derived")]
    def boom(req):
        raise httpx.ConnectError(f"échec vers {req.url}")
    res = FRED(client(boom), raw_dir=tmp_path).fetch("x", "DGS10")
    assert res.provenance.status == "blocked" and "SECRET" not in res.provenance.message


def test_oecd_and_ecb_sdmx(tmp_path):
    body = "DATAFLOW,REF_AREA,TIME_PERIOD,OBS_VALUE\nX,FRA,2024-Q2,104.3\n"
    for C in (OECD, ECB):
        res = C(client(lambda r: httpx.Response(200, text=body)), raw_dir=tmp_path).fetch("x", "FLOW/KEY")
        assert res.observations[0].country == "FRA" and res.observations[0].value == 104.3


def test_wid_bulk_zip(tmp_path, monkeypatch):
    monkeypatch.setattr(WID, "LOCAL", tmp_path / "absent.zip")
    monkeypatch.setattr(WID, "COUNTRIES", None)
    monkeypatch.setattr(WID, "_cache", {})
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("WID_data_FR.csv", "country;variable;percentile;year;value;age;pop\n"
                   "FR;shweal992j;p99p100;2022;0.27;992;j\nFR;shweal992j;p90p100;2022;0.59;992;j\n")
    res = WID(client(lambda r: httpx.Response(200, content=buf.getvalue())), raw_dir=tmp_path).fetch(
        "wealth_share_top1", "shweal_p99p100_992_j")
    assert [(o.country, o.value, o.status) for o in res.observations] == [("FRA", 27.0, "observed_estimate")]  # parts WID converties en %


def test_owid_github(tmp_path):
    body = "country,year,iso_code,co2_per_gdp\nFrance,2022,FRA,0.11\nWorld,2022,OWID_WRL,0.3\nNowhere,2022,,1\n"
    seen = {}
    def h(req):
        seen["url"] = str(req.url); return httpx.Response(200, text=body)
    res = OWIDGithub(client(h), raw_dir=tmp_path).fetch("co2_per_gdp", "owid/co2-data : co2_per_gdp")
    assert seen["url"].endswith("owid/co2-data/master/owid-co2-data.csv")
    assert [(o.country, o.value) for o in res.observations] == [("FRA", 0.11)]


def test_store_vintages_prevent_lookahead(tmp_path):
    from gfic.ingestion.base import FetchResult, Observation, Provenance
    st = Store(tmp_path / "t.duckdb")
    def put(v, vint):
        p = Provenance(f"f{vint}", "imf_datamapper", "u", dt.datetime(2026, 1, 1), "h", "0", "ok")
        st.save_fetch(FetchResult([Observation("d", "FRA", "2020", dt.date(2020, 12, 31), v)], p), vintage=vint)
    put(100.0, dt.date(2021, 4, 1)); put(115.0, dt.date(2023, 4, 1))   # révision
    assert st.series("d", "FRA", as_of=dt.date(2022, 1, 1)).iloc[0] == 100.0
    assert st.series("d", "FRA").iloc[0] == 115.0


def test_quality_score_flags_problems():
    idx = pd.to_datetime([f"{y}-12-31" for y in range(2000, 2025)])
    good = pd.Series(range(25), index=idx, dtype=float)
    rep = validate_series(good, frequency="Annuelle", source_id="imf_datamapper", comparability_score=4, today=dt.date(2025, 6, 1))
    assert rep.score > 85 and rep.usable()
    bad = good.copy(); bad.iloc[::2] = float("nan"); bad.iloc[-1] = 1e6
    rep2 = validate_series(bad, frequency="Annuelle", source_id="file", comparability_score=2,
                           bounds=(-500, 2000), today=dt.date(2025, 6, 1))
    assert not rep2.usable() and "valeurs_hors_bornes" in rep2.issues
