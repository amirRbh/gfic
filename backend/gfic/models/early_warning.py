"""M1 — Système d'alerte précoce : probabilité de début de crise à 12, 24 ou 36 mois.

Règles anti-biais :
  * chaque variable est décalée de son délai de publication (PUBLICATION_LAG, en années) ;
  * l'entraînement pour prévoir l'année T n'utilise que des cibles connues en T (y(t) observable si t + h ≤ T) ;
  * les années de crise et les 2 années suivantes sont exclues (biais post-crise, Bussière & Fratzscher 2006) ;
  * un modèle n'est déployé que s'il bat le benchmark (écart de crédit) en AUC ET en Brier hors échantillon.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODEL_VERSION = "0.1.0"
FEATURES = ["credit_gap", "credit_growth_real", "dsr_private", "house_price_gap", "current_account_gdp", "reserves_gdp",
            "st_debt_reserves", "reer_gap", "gov_debt_gdp", "cpi_inflation", "real_gdp_growth", "real_policy_rate",
            "term_spread_us", "usd_broad_index"]
PUBLICATION_LAG = {"credit_gap": 1, "credit_growth_real": 1, "dsr_private": 1, "house_price_gap": 1, "gov_debt_gdp": 1,
                   "current_account_gdp": 1, "st_debt_reserves": 1, "reserves_gdp": 1}  # défaut : 0 (marché, mensuel)


def build_target(crisis_starts: pd.DataFrame, countries: list[str], years: range, horizon: int) -> pd.DataFrame:
    """crisis_starts : colonnes country, year (début de crise). Cible = 1 si une crise commence dans (t, t+h]."""
    rows = []
    starts = crisis_starts.groupby("country")["year"].apply(list).to_dict()
    for c in countries:
        s = starts.get(c, [])
        for t in years:
            in_or_post = any(t >= y and t <= y + 2 for y in s)
            rows.append({"country": c, "year": t, "y": int(any(t < y <= t + horizon for y in s)), "excluded": in_or_post})
    return pd.DataFrame(rows)


def lag_features(feat: pd.DataFrame) -> pd.DataFrame:
    """feat : country, year, <features>. Décale chaque variable de son délai de publication."""
    out = feat.sort_values(["country", "year"]).copy()
    for f, lag in PUBLICATION_LAG.items():
        if f in out and lag:
            out[f] = out.groupby("country")[f].shift(lag)
    return out


def make_models(seed: int = 0) -> dict:
    out = {
        # Pas de pondération des classes : les probabilités doivent rester calibrées (score de Brier)
        "logit": make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=2000)),
        "random_forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=10, random_state=seed, n_jobs=1),
    }
    try:
        from xgboost import XGBClassifier
        out["xgboost"] = XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05, subsample=0.8,
                                       eval_metric="logloss", random_state=seed, n_jobs=1)
    except ImportError:  # pragma: no cover
        pass
    return out


def walk_forward(panel: pd.DataFrame, features: list[str], horizon: int, first_year: int = 1995,
                 min_train_events: int = 5, benchmark: str = "credit_gap", benchmark_sign: int = 1) -> pd.DataFrame:
    """panel : country, year, y, excluded, <features>. Renvoie les prévisions hors échantillon par modèle."""
    data = panel[~panel["excluded"]].dropna(subset=features)
    preds = []
    for T in range(first_year, int(data["year"].max()) + 1):
        train = data[data["year"] + horizon <= T]          # cibles entièrement observées à la date T
        test = data[data["year"] == T]
        if test.empty or train["y"].sum() < min_train_events or train["y"].nunique() < 2:
            continue
        row = test[["country", "year", "y"]].copy()
        row["benchmark"] = benchmark_sign * test[benchmark].values if benchmark in test else np.nan
        for name, m in make_models().items():
            m.fit(train[features].values, train["y"].values)
            row[name] = m.predict_proba(test[features].values)[:, 1]
        preds.append(row)
    return pd.concat(preds, ignore_index=True) if preds else pd.DataFrame()


def _alessi_detken(y, s, mu=0.5):
    """Seuil minimisant la perte de politique L = μ·(manqués/crises) + (1−μ)·(fausses alertes/calmes)."""
    best = (np.inf, None)
    for th in np.unique(s):
        pred = s >= th
        fn = ((~pred) & (y == 1)).sum() / max((y == 1).sum(), 1)
        fp = (pred & (y == 0)).sum() / max((y == 0).sum(), 1)
        loss = mu * fn + (1 - mu) * fp
        if loss < best[0]:
            best = (loss, th)
    return best[1]


@dataclass
class Metrics:
    auc: float
    brier: float | None
    precision: float
    recall: float
    noise_to_signal: float
    threshold: float
    n: int
    events: int


def evaluate(preds: pd.DataFrame, col: str) -> Metrics:
    d = preds.dropna(subset=[col])
    y, s = d["y"].values, d[col].values
    th = _alessi_detken(y, s)
    pred = s >= th
    tp, fp = (pred & (y == 1)).sum(), (pred & (y == 0)).sum()
    fn, tn = ((~pred) & (y == 1)).sum(), ((~pred) & (y == 0)).sum()
    brier = brier_score_loss(y, s) if col != "benchmark" and s.min() >= 0 and s.max() <= 1 else None
    nts = (fp / max(fp + tn, 1)) / max(tp / max(tp + fn, 1), 1e-9)
    return Metrics(round(roc_auc_score(y, s), 3) if len(np.unique(y)) > 1 else float("nan"),
                   None if brier is None else round(brier, 4), round(tp / max(tp + fp, 1), 3), round(tp / max(tp + fn, 1), 3),
                   round(nts, 3), float(th), len(d), int(y.sum()))


def calibration(preds: pd.DataFrame, col: str, bins: int = 10) -> pd.DataFrame:
    d = preds.dropna(subset=[col]).copy()
    d["bin"] = pd.qcut(d[col], q=min(bins, d[col].nunique()), duplicates="drop")
    return d.groupby("bin", observed=True).agg(predicted=(col, "mean"), observed=("y", "mean"), n=("y", "size")).reset_index()


def deployment_decision(preds: pd.DataFrame, models: list[str]) -> dict:
    """Déploie le meilleur modèle seulement s'il bat le benchmark en AUC et la fréquence naïve en Brier."""
    bench = evaluate(preds, "benchmark")
    base_rate = preds["y"].mean()
    naive_brier = float(np.mean((preds["y"] - base_rate) ** 2))
    report = {"benchmark": bench.__dict__, "naive_brier": round(naive_brier, 4), "models": {}}
    winner = None
    for m in models:
        mt = evaluate(preds, m)
        ok = (mt.auc > bench.auc) and (mt.brier is not None and mt.brier < 0.99 * naive_brier)
        report["models"][m] = mt.__dict__ | {"beats_benchmark": bool(ok)}
        if ok and (winner is None or mt.auc > report["models"][winner]["auc"]):
            winner = m
    report["deployed"] = winner
    report["verdict"] = (f"Modèle déployé : {winner}" if winner else
                         "Aucun modèle ne bat le benchmark : l'interface affiche le benchmark seul.")
    return report


def survival_model(panel: pd.DataFrame, features: list[str]):
    """Modèle de Cox (lifelines) : durée jusqu'au prochain début de crise. Renvoie le modèle ajusté."""
    from lifelines import CoxPHFitter
    d = panel[~panel["excluded"]].dropna(subset=features).copy().sort_values(["country", "year"])
    d["spell"] = d.groupby("country")["y"].transform(lambda s: s.shift(fill_value=0).cumsum())
    d["duration"] = d.groupby(["country", "spell"]).cumcount() + 1
    cph = CoxPHFitter(penalizer=0.1)
    cph.fit(d[features + ["duration", "y"]], duration_col="duration", event_col="y")
    return cph
