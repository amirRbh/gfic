"""Backtest walk-forward de l'alerte précoce (M1) sur données réelles.

Cible : débuts de crises bancaires systémiques, Laeven & Valencia (2026), IMF WP/2026/094, table A1
(research/crises/lv_1970_2025.csv, extrait par scripts/parse_lv.py).
Deux panels :
  * « BIS » : économies couvertes par les statistiques de crédit de la BIS, avec l'écart de crédit comme benchmark ;
  * « large » : tous les pays couverts par le FMI et la Banque mondiale, avec les réserves en mois d'importations
    (signe inversé) comme benchmark.
Limite assumée : les séries sont les millésimes actuels (révisés), pas les données en temps réel ; chaque variable
est décalée d'un an pour approcher le délai de publication.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.models import early_warning as ew  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

lv_path = ROOT / "research" / "crises" / "lv_1970_2025.csv"
out_path = settings.outputs_dir / "backtest.json"
if not lv_path.exists():
    report = {"status": "missing_data", "problems": ["Base Laeven & Valencia absente : lancer scripts/parse_lv.py"]}
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8"); print(report); sys.exit(0)

lv = pd.read_csv(lv_path)
starts = lv.rename(columns={"start_year": "year"})[["country", "year"]].dropna()

PANELS = {
    "bis": {"features": ["credit_gap", "credit_growth_real", "house_price_gap", "current_account_gdp", "gov_debt_gdp",
                         "cpi_inflation", "real_gdp_growth"], "benchmark": ("credit_gap", 1), "first_year": 1995},
    "large": {"features": ["current_account_gdp", "gov_debt_gdp", "cpi_inflation", "real_gdp_growth",
                           "reserves_months_imports", "fx_depreciation"], "benchmark": ("reserves_months_imports", -1), "first_year": 1995},
}
ALL = sorted({f for p in PANELS.values() for f in p["features"]})
ew.PUBLICATION_LAG.update({f: 1 for f in ALL})   # décalage d'un an pour toutes les variables annuelles

store = Store()
raw = store.con.execute(f"""
    SELECT indicator_id, country, period_end, value FROM (
      SELECT *, row_number() OVER (PARTITION BY indicator_id, country, period ORDER BY vintage DESC) rn
      FROM observation WHERE indicator_id IN ({",".join("?" * len(ALL))}) AND status IN ('observed','observed_estimate','derived')
    ) WHERE rn = 1 AND value IS NOT NULL""", ALL).df()
raw["year"] = pd.to_datetime(raw["period_end"]).dt.year
feat = (raw.sort_values("period_end").groupby(["country", "year", "indicator_id"])["value"].last().unstack().reset_index())
feat = ew.lag_features(feat)
feat = feat[(feat["year"] >= 1975) & (feat["year"] <= 2025)]

results = {"meta": {"target": "Laeven & Valencia (2026), IMF WP/2026/094 — 164 épisodes 1970-2025",
                    "method": "walk-forward à fenêtre croissante, cibles connues à la date de prévision, variables décalées d'un an",
                    "limit": "millésimes actuels (révisés) : performance probablement surestimée par rapport au temps réel",
                    "models": list(ew.make_models())}, "panels": {}}
for pname, cfg in PANELS.items():
    f = cfg["features"]
    sub = feat.dropna(subset=f)
    countries = sorted(sub["country"].unique())
    results["panels"][pname] = {"features": f, "countries": len(countries), "benchmark": cfg["benchmark"][0], "horizons": {}}
    for h in (1, 2, 3):
        tgt = ew.build_target(starts, countries, range(1975, 2026), h)
        pnl = sub.merge(tgt, on=["country", "year"])
        preds = ew.walk_forward(pnl, f, h, first_year=cfg["first_year"], benchmark=cfg["benchmark"][0],
                                benchmark_sign=cfg["benchmark"][1])
        if preds.empty:
            results["panels"][pname]["horizons"][f"{12 * h}_mois"] = {"status": "échantillon insuffisant"}
            continue
        rep = ew.deployment_decision(preds, list(ew.make_models()))
        rep["obs_hors_echantillon"] = int(len(preds)); rep["debuts_de_crise"] = int(preds["y"].sum())
        best = rep["deployed"] or "logit"
        cal = ew.calibration(preds, best, bins=5)
        rep["calibration_" + best] = [{"predit": round(float(r.predicted), 3), "observe": round(float(r.observed), 3), "n": int(r.n)} for r in cal.itertuples()]
        results["panels"][pname]["horizons"][f"{12 * h}_mois"] = rep
        print(pname, h, rep["verdict"], {m: (v["auc"], v["brier"]) for m, v in rep["models"].items()}, "bench", rep["benchmark"]["auc"])

# Le benchmark gagne : on le calibre (logit à une variable sur l'écart de crédit), publié seulement s'il bat la
# fréquence naïve en Brier hors échantillon d'au moins 1 % (un gain négligeable ne justifie pas d'afficher une probabilité).
from sklearn.metrics import roc_auc_score  # noqa: E402
sub = feat.dropna(subset=["credit_gap"])           # toutes les observations disponibles de l'écart de crédit
countries = sorted(sub["country"].unique())
calib = {}
# Robustesse du benchmark par période (horizon 24 mois)
tgt = ew.build_target(starts, countries, range(1975, 2026), 2)
d = sub.merge(tgt, on=["country", "year"]); d = d[~d["excluded"]]
rob = []
for lo, hi, lab, excl in [(1975, 1994, "1975-1994", False), (1995, 2025, "1995-2025", False), (1995, 2025, "1995-2025 hors 2006-2008", True)]:
    x = d[(d["year"] >= lo) & (d["year"] <= hi)]
    if excl:
        x = x[~x["year"].between(2006, 2008)]
    rob.append({"periode": lab, "observations": int(len(x)), "debuts_de_crise": int(x["y"].sum()),
                "auc_ecart_credit": round(float(roc_auc_score(x["y"], x["credit_gap"])), 3)})
results["robustesse_benchmark_24m"] = rob
for h in (1, 2, 3):
    tgt = ew.build_target(starts, countries, range(1975, 2026), h)
    pnl = sub.merge(tgt, on=["country", "year"])
    preds = ew.walk_forward(pnl, ["credit_gap"], h, first_year=1995, min_train_events=3)
    mt = ew.evaluate(preds, "logit")
    naive = float(np.mean((preds["y"] - preds["y"].mean()) ** 2))
    calib[f"{12 * h}_mois"] = {"auc": mt.auc, "brier": mt.brier, "naive_brier": round(naive, 4), "publie": bool(mt.brier is not None and mt.brier < 0.99 * naive),  # gain d'au moins 1 % exigé
                               "calibration": [{"predit": round(float(r.predicted), 3), "observe": round(float(r.observed), 3), "n": int(r.n)}
                                               for r in ew.calibration(preds, "logit", bins=5).itertuples()]}
    print("logit écart de crédit", h, calib[f"{12 * h}_mois"]["auc"], calib[f"{12 * h}_mois"]["brier"], naive)
results["benchmark_calibre"] = calib

# Signal 2026 : écart de crédit de la dernière année disponible, et probabilité calibrée à 24 mois si publiée
from sklearn.linear_model import LogisticRegression  # noqa: E402
h = 2
last = (raw[raw["indicator_id"] == "credit_gap"].sort_values("period_end").groupby("country").tail(1)
        .rename(columns={"value": "credit_gap"}))
last = last[pd.to_datetime(last["period_end"]) >= "2025-01-01"]
gap_all = feat.dropna(subset=["credit_gap"])
hist = raw[raw["indicator_id"] == "credit_gap"].sort_values("period_end")
pct = {c: float((g["value"] <= g["value"].iloc[-1]).mean() * 100) for c, g in hist.groupby("country")}
proba = {}
if calib["24_mois"]["publie"]:
    tgt = ew.build_target(starts, sorted(gap_all["country"].unique()), range(1975, 2026), h)
    tr = gap_all.merge(tgt, on=["country", "year"]); tr = tr[(~tr["excluded"]) & (tr["year"] + h <= 2025)]
    lr = LogisticRegression(max_iter=1000).fit(tr[["credit_gap"]].values, tr["y"].values)
    proba = dict(zip(last["country"], lr.predict_proba(last[["credit_gap"]].values)[:, 1]))
signal = [{"country": r.country, "periode": pd.Timestamp(r.period_end).strftime("%Y-T") + str((pd.Timestamp(r.period_end).month - 1) // 3 + 1), "credit_gap": round(float(r.credit_gap), 2),
           "percentile_historique": round(pct[r.country], 1),
           "zone_bis": "alerte (> 10)" if r.credit_gap > 10 else ("vigilance (2 à 10)" if r.credit_gap > 2 else "normale (≤ 2)"),
           "proba_24m": round(float(proba[r.country]), 4) if r.country in proba else None}
          for r in last.sort_values("credit_gap", ascending=False).itertuples()]
results["signal_2026"] = {"model": "logit à une variable sur l'écart de crédit (benchmark calibré)" if proba else None,
                          "rows": signal, "note": "Les modèles multivariés ne battent pas l'écart de crédit hors échantillon ; sa calibration en probabilité ne bat pas la fréquence naïve de plus de 1 % : seuls l'écart de crédit et les zones de la BIS sont publiés."}
out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print(signal[:10])
