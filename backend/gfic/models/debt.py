"""M2 — Soutenabilité de la dette publique.

Identité : d(t) = (1 + r)/(1 + g) · d(t−1) − pb(t) + sfa(t)   (r, g nominaux ; pb, sfa en % du PIB)
Le taux effectif converge vers le taux de marché au rythme du renouvellement de la dette (1/maturité).
La part en devises est revalorisée par la dépréciation.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

MODEL_VERSION = "0.1.0"


@dataclass
class DebtInputs:
    d0: float                       # dette/PIB initiale (%)
    r_eff0: float                   # taux effectif initial (%)
    maturity: float                 # maturité moyenne (années)
    growth: np.ndarray              # croissance réelle (%)
    inflation: np.ndarray           # déflateur (%)
    market_rate: np.ndarray         # taux de marché nominal (%)
    primary_balance: np.ndarray     # % PIB (+ = excédent)
    sfa: np.ndarray | None = None   # ajustements stock-flux (% PIB)
    fx_share: float = 0.0           # part de la dette en devises
    depreciation: np.ndarray | None = None  # dépréciation annuelle (%), + = la monnaie perd de la valeur
    fiscal_reaction: float = 0.0    # réponse du solde primaire à la dette (Bohn)
    status: str = "assumption"


@dataclass
class DebtPath:
    debt: np.ndarray
    r_eff: np.ndarray
    nominal_growth: np.ndarray
    primary_balance: np.ndarray
    interest_gdp: np.ndarray
    gross_financing_need: np.ndarray
    stabilizing_pb: np.ndarray
    meta: dict = field(default_factory=dict)


def project(x: DebtInputs) -> DebtPath:
    n = len(x.growth)
    sfa = np.zeros(n) if x.sfa is None else np.asarray(x.sfa, float)
    dep = np.zeros(n) if x.depreciation is None else np.asarray(x.depreciation, float)
    d, r_eff = np.zeros(n), np.zeros(n)
    g_nom = ((1 + x.growth / 100) * (1 + x.inflation / 100) - 1) * 100
    pb = np.asarray(x.primary_balance, float).copy()
    interest, gfn, pb_star = np.zeros(n), np.zeros(n), np.zeros(n)
    prev_d, prev_r = x.d0, x.r_eff0
    for t in range(n):
        r = prev_r + (x.market_rate[t] - prev_r) / max(x.maturity, 1)
        pb[t] = pb[t] + x.fiscal_reaction * (prev_d - x.d0)
        valuation = prev_d * x.fx_share * dep[t] / 100
        d[t] = (1 + r / 100) / (1 + g_nom[t] / 100) * prev_d - pb[t] + sfa[t] + valuation
        r_eff[t] = r
        interest[t] = prev_d * r / 100 / (1 + g_nom[t] / 100)
        gfn[t] = interest[t] - pb[t] + prev_d / max(x.maturity, 1)   # déficit + amortissements
        pb_star[t] = prev_d * (r - g_nom[t]) / (100 + g_nom[t])
        prev_d, prev_r = d[t], r
    return DebtPath(d, r_eff, g_nom, pb, interest, gfn, pb_star, {"version": MODEL_VERSION, "status": x.status})


STRESS_TESTS = {
    "taux_+200pb": "Taux de marché +200 pb sur tout l'horizon",
    "croissance_-1sigma_2ans": "Croissance réelle −1 écart-type pendant 2 ans",
    "choc_combine": "Taux +200 pb, croissance −1 σ pendant 2 ans et solde primaire −1 pt",
    "depreciation_30pc": "Dépréciation de 30 % la première année",
    "refinancement_+400pb": "Taux +400 pb sur la part renouvelée pendant 3 ans",
    "passifs_conditionnels_10pc": "Prise en charge de passifs conditionnels : +10 % du PIB",
    "vieillissement": "Dépenses liées à l'âge +0,15 pt de PIB par an",
    "choc_energetique": "Croissance −1 pt et inflation +2 pts pendant 2 ans",
    "choc_geopolitique": "Croissance −2 pts, taux +150 pb, dépenses militaires +1 pt de PIB",
}


def stress(x: DebtInputs, growth_sigma: float = 1.5) -> dict[str, DebtPath]:
    """Applique chaque scénario de stress au scénario de base (FMI, cadre MAC SRDSF simplifié)."""
    n = len(x.growth)
    one = np.ones(n)
    first2 = np.r_[np.ones(min(2, n)), np.zeros(max(0, n - 2))]
    first3 = np.r_[np.ones(min(3, n)), np.zeros(max(0, n - 3))]
    out = {"base": project(x)}
    out["taux_+200pb"] = project(replace(x, market_rate=x.market_rate + 2 * one))
    out["croissance_-1sigma_2ans"] = project(replace(x, growth=x.growth - growth_sigma * first2))
    out["choc_combine"] = project(replace(x, market_rate=x.market_rate + 2 * one, growth=x.growth - growth_sigma * first2,
                                          primary_balance=x.primary_balance - one))
    dep = np.zeros(n); dep[0] = 30
    out["depreciation_30pc"] = project(replace(x, depreciation=dep))
    # Refinancement : le surcroît de taux ne touche que la part renouvelée → on l'applique via le taux de marché sur 3 ans
    out["refinancement_+400pb"] = project(replace(x, market_rate=x.market_rate + 4 * first3))
    sfa = np.zeros(n); sfa[0] = 10
    out["passifs_conditionnels_10pc"] = project(replace(x, sfa=sfa))
    out["vieillissement"] = project(replace(x, primary_balance=x.primary_balance - 0.15 * np.arange(1, n + 1)))
    out["choc_energetique"] = project(replace(x, growth=x.growth - first2, inflation=x.inflation + 2 * first2))
    out["choc_geopolitique"] = project(replace(x, growth=x.growth - 2 * first2, market_rate=x.market_rate + 1.5 * one,
                                               primary_balance=x.primary_balance - one))
    return out


def fan_chart(x: DebtInputs, hist_shocks: np.ndarray, n_sims: int = 10_000, block: int = 3,
              seed: int = 0) -> dict[str, np.ndarray]:
    """Éventail stochastique : bootstrap par blocs de chocs historiques conjoints (colonnes : croissance,
    inflation, taux, solde primaire), écarts à leur moyenne, ajoutés au scénario de base.
    Sans historique (hist_shocks vide), la fonction refuse plutôt que d'inventer une volatilité."""
    if hist_shocks is None or len(hist_shocks) < 2 * block:
        raise ValueError("historique insuffisant pour l'éventail stochastique : donnée manquante")
    rng = np.random.default_rng(seed)
    dev = hist_shocks - hist_shocks.mean(axis=0)
    n, T = len(x.growth), len(dev)
    sims = np.empty((n_sims, n))
    for s in range(n_sims):
        idx = np.concatenate([np.arange(st, st + block) for st in rng.integers(0, T - block + 1, n // block + 1)])[:n]
        e = dev[idx]
        sims[s] = project(replace(x, growth=x.growth + e[:, 0], inflation=x.inflation + e[:, 1],
                                  market_rate=x.market_rate + e[:, 2], primary_balance=x.primary_balance + e[:, 3])).debt
    q = np.percentile(sims, [10, 25, 50, 75, 90], axis=0)
    return {"p10": q[0], "p25": q[1], "p50": q[2], "p75": q[3], "p90": q[4]}
