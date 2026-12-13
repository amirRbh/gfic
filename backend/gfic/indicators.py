"""Calcul des indicateurs dérivés (statut `derived`) à partir des observations ingérées.

Chaque fonction ne lit que des séries observées et n'écrit que si toutes ses entrées existent :
une entrée manquante produit une série manquante, jamais une valeur par défaut.
"""
from __future__ import annotations

import datetime as dt
import uuid

import numpy as np
import pandas as pd
from statsmodels.tsa.filters.hp_filter import hpfilter

from gfic.ingestion.base import FetchResult, Observation, Provenance
from gfic.storage.store import Store

VERSION = "0.1.0"


def one_sided_hp_gap(s: pd.Series, lamb: float, min_obs: int = 12) -> pd.Series:
    """Écart à la tendance HP unilatérale : à chaque date, filtre sur l'historique disponible seulement (pas de fuite)."""
    s = s.dropna()
    out = pd.Series(np.nan, index=s.index)
    for i in range(min_obs, len(s) + 1):
        cycle, _ = hpfilter(s.iloc[:i].values, lamb=lamb)
        out.iloc[i - 1] = cycle[-1]
    return out


DERIVED = {
    # id: (entrées, fonction(dict de séries) -> série)
    "real_policy_rate": (["policy_rate", "cpi_inflation"], lambda x: x["policy_rate"].resample("YE").mean() - x["cpi_inflation"].resample("YE").last()),
    "credit_growth_real": (["private_credit_gdp", "real_gdp_growth"],
                           lambda x: x["private_credit_gdp"].resample("YE").last().pct_change(3) * 100),
    "house_price_gap": (["house_price_real"], lambda x: 100 * one_sided_hp_gap(np.log(x["house_price_real"]), 400_000)),
    "capital_income_share": (["labor_share"], lambda x: 100 - x["labor_share"]),
    "effective_interest_rate": (["interest_exp_gdp", "gov_debt_gdp"],
                                lambda x: 100 * x["interest_exp_gdp"] / x["gov_debt_gdp"].shift(1)),
}


def compute_all(store: Store, countries: list[str]) -> dict:
    stats = {"written": 0, "skipped_missing_inputs": 0}
    for ind_id, (inputs, fn) in DERIVED.items():
        for c in countries:
            series = {i: store.series(i, c) for i in inputs}
            if any(s.dropna().empty for s in series.values()):
                stats["skipped_missing_inputs"] += 1
                continue
            res = fn(series).dropna()
            prov = Provenance(str(uuid.uuid4()), "derived", f"derived:{ind_id}<-{','.join(inputs)}",
                              dt.datetime.now(dt.timezone.utc), "-", VERSION, "ok")
            obs = [Observation(ind_id, c, str(d.year) if d.month == 12 and d.day == 31 else d.date().isoformat(), d.date(),
                               float(v), "derived") for d, v in res.items()]
            stats["written"] += store.save_fetch(FetchResult(obs, prov))
    return stats
