"""Radar systémique : 10 dimensions de vulnérabilité par pays, en percentiles historiques.

Un score composite n'est jamais une probabilité : la conversion passe par M1 (alerte précoce) s'il est déployé.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MODEL_VERSION = "0.1.0"

# dimension -> [(indicateur, sens)] ; sens +1 : valeur haute = plus vulnérable
DIMENSIONS: dict[str, list[tuple[str, int]]] = {
    "souverain": [("gov_debt_gdp", 1), ("interest_revenue", 1), ("primary_balance_gdp", -1), ("gov_debt_fx_share", 1)],
    "bancaire": [("bank_capital_assets", -1), ("npl_ratio", 1), ("bank_credit_deposits", 1), ("bank_zscore", -1)],
    "credit_prive": [("credit_gap", 1), ("dsr_private", 1), ("credit_growth_real", 1), ("household_debt_gdp", 1)],
    "change": [("reer_gap", 1), ("current_account_gdp", -1), ("st_debt_reserves", 1), ("reserves_gdp", -1)],
    "valorisation": [("house_price_gap", 1), ("price_to_income", 1), ("mcap_gdp", 1)],
    "liquidite": [("real_policy_rate", 1), ("vix", 1), ("hy_spread_us", 1)],
    "concentration_richesse": [("wealth_share_top1", 1), ("wealth_share_bottom50", -1), ("labor_share", -1)],
    "disruption_technologique": [("genai_exposure", 1), ("labor_productivity_growth", -1)],
    "geopolitique": [("gpr_index", 1), ("military_spending_gdp", 1), ("trade_openness", 1)],
    "energie": [("energy_import_dependency", 1), ("energy_intensity", 1), ("oil_rents_gdp", 1)],
}
DEFAULT_WEIGHTS = {d: 1.0 for d in DIMENSIONS}


def percentile_scores(panel: pd.DataFrame, min_history: int = 8) -> pd.DataFrame:
    """panel : indicator_id, country, period_end, value. Percentile (0-100) de chaque valeur dans l'historique
    du pays jusqu'à cette date (expanding : pas d'information future)."""
    out = []
    for (ind, c), g in panel.dropna(subset=["value"]).sort_values("period_end").groupby(["indicator_id", "country"]):
        v = g["value"].to_numpy()
        pct = [np.nan if i + 1 < min_history else 100 * (v[: i + 1] <= v[i]).mean() for i in range(len(v))]
        out.append(g.assign(pct=pct))
    return pd.concat(out) if out else panel.assign(pct=np.nan)


def radar(panel: pd.DataFrame, weights: dict[str, float] | None = None, min_history: int = 8) -> pd.DataFrame:
    """Score par pays et dimension à la dernière date disponible, composite pondéré, accélération sur 4 périodes."""
    weights = weights or DEFAULT_WEIGHTS
    p = percentile_scores(panel, min_history)
    rows = []
    for c, g in p.groupby("country"):
        row = {"country": c}
        comp, wsum = 0.0, 0.0
        for dim, inds in DIMENSIONS.items():
            vals, acc = [], []
            for ind, sign in inds:
                s = g[g["indicator_id"] == ind]["pct"].dropna()
                if s.empty:
                    continue
                last = s.iloc[-1] if sign > 0 else 100 - s.iloc[-1]
                vals.append(last)
                if len(s) > 4:
                    acc.append((s.iloc[-1] - s.iloc[-5]) * sign)
            row[dim] = float(np.mean(vals)) if vals else np.nan
            row[f"{dim}_acceleration"] = float(np.mean(acc)) if acc else np.nan
            row[f"{dim}_coverage"] = f"{len(vals)}/{len(inds)}"
            if vals:
                comp += weights.get(dim, 0) * row[dim]
                wsum += weights.get(dim, 0)
        row["composite"] = comp / wsum if wsum else np.nan
        row["composite_is_probability"] = False
        rows.append(row)
    return pd.DataFrame(rows)
