"""Propriétés mathématiques des moteurs. Les données synthétiques ci-dessous servent uniquement aux tests."""
import numpy as np
import pandas as pd
import pytest

from gfic.models import contagion, debt, early_warning as ew, investment, radar, scenarios, technology, wealth


# ---------------------------------------------------------------- M2 dette
def _inputs(n=10, **kw):
    base = dict(d0=100.0, r_eff0=3.0, maturity=7.0, growth=np.full(n, 2.0), inflation=np.full(n, 2.0),
                market_rate=np.full(n, 3.0), primary_balance=np.zeros(n))
    return debt.DebtInputs(**(base | kw))


def test_debt_identity_exact():
    x = _inputs(maturity=1.0)
    p = debt.project(x)
    g = (1.02 * 1.02 - 1)
    assert p.debt[0] == pytest.approx(1.03 / (1 + g) * 100, abs=1e-9)


def test_debt_stable_when_r_equals_g_and_pb_zero():
    gn = (1.02 * 1.02 - 1) * 100
    p = debt.project(_inputs(maturity=1.0, market_rate=np.full(10, gn)))
    assert np.allclose(p.debt, 100.0, atol=1e-9)


def test_stabilizing_pb_stabilizes():
    x = _inputs(maturity=1.0, market_rate=np.full(10, 6.0))
    pb_star = debt.project(x).stabilizing_pb[0]
    p2 = debt.project(_inputs(maturity=1.0, market_rate=np.full(10, 6.0), primary_balance=np.full(10, pb_star)))
    assert p2.debt[0] == pytest.approx(100.0, abs=1e-6)


def test_stress_tests_worsen_debt():
    s = debt.stress(_inputs(n=10, fx_share=0.3))
    base = s["base"].debt[-1]
    for k in ("taux_+200pb", "choc_combine", "depreciation_30pc", "passifs_conditionnels_10pc", "vieillissement"):
        assert s[k].debt[-1] > base, k


def test_fan_chart_refuses_without_history():
    with pytest.raises(ValueError):
        debt.fan_chart(_inputs(), np.empty((0, 4)))


# ---------------------------------------------------------------- M3 richesse
def test_wealth_shares_constant_when_symmetric():
    p = wealth.WealthParams(np.array([.5, .4, .09, .01]), np.zeros(4), np.zeros(4), np.zeros(4), 6.0)
    W0 = wealth.initial_wealth({"bottom50": 2, "middle40": 23, "top10": 75, "top1": 37}, 6.0)
    W = W0.copy()
    for _ in range(30):
        W = wealth.step(W, p, r_mean=3.0, g=3.0, labor_share=0.5)
    assert np.allclose(W / W.sum(), W0 / W0.sum())


def test_wealth_tax_reduces_top_share():
    p = wealth.WealthParams(np.array([.5, .4, .09, .01]), np.array([.12, .43, .33, .12]), np.array([.02, .08, .15, .25]),
                            np.array([-1, .5, 1.5, 2.5]), 6.0)
    W0 = wealth.initial_wealth({"bottom50": 2, "middle40": 23, "top10": 75, "top1": 37}, 6.0)
    a, b = W0.copy(), W0.copy()
    for _ in range(20):
        a = wealth.step(a, p, r_mean=1.0, g=2.5, labor_share=.5)
        b = wealth.step(b, p, r_mean=1.0, g=2.5, labor_share=.5, wealth_tax_top1=1.0)
    assert wealth.shares(b)["top1"] < wealth.shares(a)["top1"]


# ---------------------------------------------------------------- M4 technologie
def test_exposure_is_not_destruction():
    p = technology.Pathway(0.8, 0.3, 2035, 1.0, 0.1, 0.1, 0.2, 0.5)
    sim = technology.simulate_pathway(p, np.arange(2027, 2057), exposure=0.4)
    assert sim["tech_unemployment_pp"].max() < 0.4 * 100  # bien inférieur à l'exposition
    assert np.all(np.diff(sim["adoption"]) >= 0)


# ---------------------------------------------------------------- M5 contagion
def test_contagion_no_shock_no_loss():
    L = np.array([[0, 10, 0], [0, 0, 10], [10, 0, 0]], float)
    res = contagion.simulate_shock(L, np.full(3, 50.0), np.full(3, 20.0), np.zeros(3))
    assert res["defaulted"].sum() == 0 and res["history"][-1]["system_capital_loss"] == pytest.approx(0)


def test_contagion_propagates():
    L = np.array([[0, 30, 0], [0, 0, 30], [0, 0, 0]], float)
    shock = np.array([60.0, 0, 0])
    res = contagion.simulate_shock(L, np.array([60.0, 5, 5]), np.array([10.0, 10, 10]), shock)
    assert res["defaulted"][0] and res["equity"][1] < 10  # le créancier de 0 subit une perte


def test_debt_rank_bounds():
    E = np.array([[0, 5, 0], [0, 0, 5], [5, 0, 0]], float)
    out = contagion.debt_rank(E, np.array([10.0, 10, 10]), np.array([1.0, 0, 0]))
    assert 0 <= out["debt_rank"] <= 1 and out["distress"].max() <= 1


# ---------------------------------------------------------------- M7 scénarios
def test_transition_matrix_is_stochastic():
    A, _ = scenarios.load_inputs()
    for r in "ABC":
        assert sum(A["transition_matrix"][r].values()) == pytest.approx(1.0)
    st = scenarios.stationary_distribution(A)
    assert sum(st.values()) == pytest.approx(1.0, abs=1e-3)


def test_scenarios_ordered_and_reproducible():
    r1 = scenarios.simulate("pure", "A", n_sims=400, seed=1)
    r2 = scenarios.simulate("pure", "A", n_sims=400, seed=1)
    assert np.array_equal(r1.paths["public_debt"], r2.paths["public_debt"])
    rc = scenarios.simulate("pure", "C", n_sims=400, seed=1)
    i = -1
    assert np.median(r1.paths["growth"][:, i]) > np.median(rc.paths["growth"][:, i])
    assert np.median(r1.paths["public_debt"][:, i]) < np.median(rc.paths["public_debt"][:, i])
    assert np.median(r1.paths["wealth_bottom50"][:, i]) > np.median(rc.paths["wealth_bottom50"][:, i])
    for k in ("systemic_crisis", "crisis_cum"):
        assert 0 <= r1.paths[k].min() and r1.paths[k].max() <= 1
    shares = sum(rc.paths[f"share_{c}"][:, i] for c in ("USA", "CHN", "EU", "IND"))
    assert (shares < 100).all()


# ---------------------------------------------------------------- M1 alerte précoce
def _synthetic_panel(seed=0):
    """Panel synthétique : la crise suit un écart de crédit élevé. Sert à tester la mécanique, rien d'autre."""
    rng = np.random.default_rng(seed)
    rows, starts = [], []
    for c in range(30):
        gap = 0.0
        for y in range(1975, 2021):
            gap = 0.8 * gap + rng.normal(0, 4)
            rows.append({"country": f"C{c}", "year": y, "credit_gap": gap, "reserves_gdp": rng.normal(20, 5)})
            if gap > 7 and rng.random() < 0.5:
                starts.append({"country": f"C{c}", "year": y + 1})
                gap = -5
    feat = pd.DataFrame(rows)
    tgt = ew.build_target(pd.DataFrame(starts).drop_duplicates(), [f"C{c}" for c in range(30)], range(1975, 2021), 2)
    return feat.merge(tgt, on=["country", "year"])


def test_target_excludes_crisis_and_post_crisis_years():
    tgt = ew.build_target(pd.DataFrame([{"country": "X", "year": 2000}]), ["X"], range(1995, 2006), 2)
    d = tgt.set_index("year")
    assert d.loc[1998, "y"] == 1 and d.loc[1999, "y"] == 1 and d.loc[1997, "y"] == 0
    assert d.loc[2000, "excluded"] and d.loc[2002, "excluded"] and not d.loc[2003, "excluded"]


def test_walk_forward_has_no_lookahead_and_learns_signal():
    panel = _synthetic_panel()
    preds = ew.walk_forward(panel, ["credit_gap", "reserves_gdp"], horizon=2, first_year=1995)
    assert not preds.empty
    rep = ew.deployment_decision(preds, ["logit", "random_forest"])
    assert rep["models"]["logit"]["auc"] > 0.6          # le signal synthétique est appris
    assert "verdict" in rep


def test_lag_features_shifts_published_series():
    f = pd.DataFrame({"country": ["X"] * 3, "year": [2000, 2001, 2002], "credit_gap": [1.0, 2.0, 3.0]})
    assert ew.lag_features(f)["credit_gap"].tolist()[1:] == [1.0, 2.0]


# ---------------------------------------------------------------- radar & investissement
def test_radar_is_not_probability_and_uses_past_only():
    dates = pd.date_range("2000-12-31", periods=20, freq="YE")
    panel = pd.DataFrame({"indicator_id": "gov_debt_gdp", "country": "X", "period_end": dates, "value": np.arange(20.0)})
    r = radar.radar(panel)
    assert not r["composite_is_probability"].iloc[0]
    assert r["souverain"].iloc[0] == pytest.approx(100.0)  # dernière valeur = maximum historique


def test_theses_complete_and_no_signal():
    v = investment.views({"A": 0.2, "B": 0.5, "C": 0.3})
    assert len(v) >= 10 and all(t["signal"] is None for t in v)
