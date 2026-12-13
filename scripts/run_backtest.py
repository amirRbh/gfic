"""Backtest walk-forward de l'alerte précoce (M1) sur données réelles.

Prérequis (refus explicite sinon, jamais de données de remplacement) :
  * observations ingérées pour les variables de ew.FEATURES (BIS, FMI, Banque mondiale, FRED) ;
  * data/raw/manual/laeven_valencia_2018.xlsx (base FMI, feuille « Crisis Years ») pour la cible.
"""
import json
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.models import early_warning as ew  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

lv = settings.data_dir / "raw" / "manual" / "laeven_valencia_2018.xlsx"
store = Store()
panel = store.panel(ew.FEATURES)
missing = [f for f in ew.FEATURES if f not in set(panel["indicator_id"])]
problems = []
if not lv.exists():
    problems.append(f"Base Laeven & Valencia absente : déposer le fichier FMI dans {lv}")
if len(missing) > len(ew.FEATURES) // 2:
    problems.append(f"Variables non ingérées ({len(missing)}/{len(ew.FEATURES)}) : {', '.join(missing)}")
if problems:
    report = {"status": "missing_data", "problems": problems,
              "message": "Backtest non exécuté : aucune performance n'est publiée sans données réelles."}
    (settings.outputs_dir / "backtest.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    sys.exit(0)

raw = pd.read_excel(lv, sheet_name="Crisis Years")
starts = raw.melt(id_vars=raw.columns[0], var_name="type", value_name="years").dropna()
starts = starts[starts["type"].str.contains("Banking", case=False)]
starts = (starts.assign(year=starts["years"].astype(str).str.split(",")).explode("year")
          .assign(year=lambda d: pd.to_numeric(d["year"].str.strip(), errors="coerce")).dropna(subset=["year"]))
starts = starts.rename(columns={raw.columns[0]: "country"})[["country", "year"]]
feat = (panel.assign(year=pd.to_datetime(panel["period_end"]).dt.year)
        .groupby(["country", "year", "indicator_id"])["value"].last().unstack().reset_index())
feat = ew.lag_features(feat)
results = {}
for h in (1, 2, 3):
    tgt = ew.build_target(starts, sorted(feat["country"].unique()), range(int(feat["year"].min()), int(feat["year"].max()) + 1), h)
    pnl = feat.merge(tgt, on=["country", "year"])
    use = [f for f in ew.FEATURES if f in pnl and pnl[f].notna().mean() > 0.5]
    preds = ew.walk_forward(pnl, use, h)
    results[f"{12 * h}_mois"] = ew.deployment_decision(preds, list(ew.make_models())) if not preds.empty else {"status": "échantillon insuffisant"}
(settings.outputs_dir / "backtest.json").write_text(json.dumps(results, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print(json.dumps(results, ensure_ascii=False, indent=1, default=float))
