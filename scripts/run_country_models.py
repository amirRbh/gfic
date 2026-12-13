"""Analyses pays sur données réelles : soutenabilité de la dette publique (M2) et radar systémique.

Dette (horizon 2026-2036, pratique du FMI) :
  * départ : dette 2025 observée (FMI WEO) ; taux effectif = intérêts / dette de l'année précédente (FMI FPP + WEO) ;
  * 2026-2031 : croissance, inflation et solde primaire projetés par le FMI (WEO oct. 2026 / Fiscal Monitor) ;
  * 2032-2036 : valeurs de 2031 maintenues (hypothèse) ;
  * taux de marché = taux effectif + 1 point (hypothèse : la dette renouvelée coûte plus cher que le stock hérité
    de l'ère des taux bas) ; maturité moyenne 7 ans (hypothèse, pas de série harmonisée ingérée) ;
  * éventail : bootstrap par blocs des chocs conjoints historiques du pays (croissance, inflation, taux, solde primaire), 1995-2024.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.ingestion.pipeline import CORE  # noqa: E402
from gfic.models import debt, radar  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

store = Store()
IND = ["gov_debt_gdp", "real_gdp_growth", "cpi_inflation", "primary_balance_gdp", "interest_exp_gdp", "effective_interest_rate"]
q = f"""SELECT indicator_id, country, year(period_end) AS year, value, status FROM (
          SELECT *, row_number() OVER (PARTITION BY indicator_id, country, period ORDER BY vintage DESC) rn
          FROM observation WHERE indicator_id IN ({",".join("?" * len(IND))}) AND value IS NOT NULL) WHERE rn = 1"""
df = store.con.execute(q, IND).df()
wide = df.pivot_table(index=["country", "year"], columns="indicator_id", values="value").reset_index()
NAMES = {"USA": "États-Unis", "CHN": "Chine", "JPN": "Japon", "DEU": "Allemagne", "FRA": "France", "GBR": "Royaume-Uni", "ITA": "Italie",
         "ESP": "Espagne", "CAN": "Canada", "AUS": "Australie", "KOR": "Corée du Sud", "IND": "Inde", "BRA": "Brésil", "MEX": "Mexique",
         "RUS": "Russie", "TUR": "Turquie", "SAU": "Arabie saoudite", "ZAF": "Afrique du Sud", "ARG": "Argentine", "IDN": "Indonésie",
         "NLD": "Pays-Bas", "CHE": "Suisse", "SWE": "Suède", "NOR": "Norvège", "IRL": "Irlande", "PRT": "Portugal", "GRC": "Grèce",
         "POL": "Pologne", "THA": "Thaïlande", "MYS": "Malaisie", "CHL": "Chili", "ARE": "Émirats arabes unis"}
YEARS = np.arange(2026, 2037)
summary, paths, skipped = [], [], []
for c in CORE:
    w = wide[wide["country"] == c].set_index("year")
    need = ["gov_debt_gdp", "real_gdp_growth", "cpi_inflation", "primary_balance_gdp"]
    if 2025 not in w.index or w.loc[2025, need].isna().any() or not set(range(2026, 2032)) <= set(w.index):
        skipped.append({"country": c, "raison": "dette, croissance, inflation ou solde primaire 2025-2031 manquant"}); continue
    r_hist = w["effective_interest_rate"].dropna() if "effective_interest_rate" in w else pd.Series(dtype=float)
    if r_hist.empty:
        skipped.append({"country": c, "raison": "taux effectif non calculable (intérêts FMI FPP manquants)"}); continue
    r0 = float(r_hist.iloc[-1])
    proj = w.reindex(range(2026, 2032))
    ext = lambda col: np.r_[proj[col].values, np.repeat(proj[col].values[-1], len(YEARS) - 6)]
    x = debt.DebtInputs(d0=float(w.loc[2025, "gov_debt_gdp"]), r_eff0=r0, maturity=7.0, growth=ext("real_gdp_growth"),
                        inflation=ext("cpi_inflation"), market_rate=np.full(len(YEARS), r0 + 1.0),
                        primary_balance=ext("primary_balance_gdp"), status="FMI WEO 2026-2031 + hypothèses GFIC")
    if float(np.mean(proj["cpi_inflation"])) > 15:
        skipped.append({"country": c, "raison": "inflation projetée > 15 % et dette largement en devises : l'identité en monnaie locale "
                        "sans part en devises sous-estimerait fortement la dette (part en devises non ingérée)"}); continue
    tests = debt.stress(x)
    if tests["base"].debt.min() < 0:
        skipped.append({"country": c, "raison": "excédents primaires d'un producteur d'hydrocarbures : la dette brute deviendrait négative, "
                        "l'indicateur pertinent est la position nette (fonds souverain), non ingérée"}); continue
    hist = w.loc[1995:2024, ["real_gdp_growth", "cpi_inflation", "effective_interest_rate", "primary_balance_gdp"]].dropna()
    fan = None
    if len(hist) >= 8:
        fan = debt.fan_chart(x, hist.values, n_sims=3000, seed=1)
        sims_above = None
    base, comb = tests["base"], tests["choc_combine"]
    g_nom = base.nominal_growth[0]
    r_minus_g = r0 + 1.0 - g_nom
    gfn = float(base.gross_financing_need[0])
    flags = []
    if base.debt[-1] > x.d0 + 5: flags.append("dette en hausse dans le scénario de base")
    if r_minus_g > 0: flags.append("r − g positif")
    if gfn > 15: flags.append("besoin de financement brut > 15 % du PIB")
    if comb.debt[-1] - base.debt[-1] > 20: flags.append("forte sensibilité au choc combiné")
    niveau = "élevé" if len(flags) >= 3 else ("modéré" if len(flags) >= 1 else "faible")
    summary.append({"country": c, "pays": NAMES.get(c, c), "dette_2025": round(x.d0, 1), "taux_effectif": round(r0, 2),
                    "r_moins_g_2026": round(r_minus_g, 2), "solde_primaire_2026": round(float(x.primary_balance[0]), 2),
                    "solde_stabilisant_2026": round(float(base.stabilizing_pb[0]), 2),
                    "besoin_financement_2026": round(gfn, 1), "dette_2031_base": round(float(base.debt[5]), 1),
                    "dette_2036_base": round(float(base.debt[-1]), 1), "dette_2036_choc_combine": round(float(comb.debt[-1]), 1),
                    "dette_2036_p10": round(float(fan["p10"][-1]), 1) if fan else None,
                    "dette_2036_p90": round(float(fan["p90"][-1]), 1) if fan else None,
                    "historique_annees": int(len(hist)), "risque": niveau, "signaux": " ; ".join(flags) or "aucun"})
    for name, p in tests.items():
        for i, y in enumerate(YEARS):
            paths.append({"country": c, "test": name, "annee": int(y), "dette_pib": round(float(p.debt[i]), 2)})
    if fan:
        for i, y in enumerate(YEARS):
            paths.append({"country": c, "test": "fan", "annee": int(y), "p10": round(float(fan["p10"][i]), 2),
                          "p50": round(float(fan["p50"][i]), 2), "p90": round(float(fan["p90"][i]), 2)})

meta = {"method": __doc__.strip(), "skipped": skipped, "status": "model_output sur données FMI"}
settings.outputs_dir.mkdir(parents=True, exist_ok=True)
(settings.outputs_dir / "country_debt.json").write_text(json.dumps({"rows": summary, "meta": meta}, ensure_ascii=False), encoding="utf-8")
(settings.outputs_dir / "country_debt_paths.json").write_text(json.dumps({"rows": paths, "meta": meta}, ensure_ascii=False), encoding="utf-8")
print(pd.DataFrame(summary)[["country", "dette_2025", "taux_effectif", "r_moins_g_2026", "dette_2036_base", "dette_2036_choc_combine", "dette_2036_p90", "risque"]].to_string())
print("ignorés :", skipped)

# ---------------------------------------------------------------- radar
ids = sorted({i for v in radar.DIMENSIONS.values() for i, _ in v})
pnl = store.con.execute(f"""SELECT indicator_id, country, period_end, value FROM (
          SELECT *, row_number() OVER (PARTITION BY indicator_id, country, period ORDER BY vintage DESC) rn
          FROM observation WHERE indicator_id IN ({",".join("?" * len(ids))})
          AND status IN ('observed', 'observed_estimate', 'derived') AND period_end <= DATE '2026-12-31') WHERE rn = 1""", ids).df()
pnl = pnl[pnl["country"].isin(CORE)]
# fréquence annuelle commune : dernière valeur de chaque année
pnl["period_end"] = pd.to_datetime(pnl["period_end"])
pnl = (pnl.assign(y=pnl["period_end"].dt.year).sort_values("period_end").groupby(["indicator_id", "country", "y"]).tail(1))
rd = radar.radar(pnl.drop(columns="y"))
rd["pays"] = rd["country"].map(NAMES)
dims = list(radar.DIMENSIONS)
rows = []
for r in rd.to_dict("records"):
    rows.append({"country": r["country"], "pays": r["pays"], "composite": None if pd.isna(r["composite"]) else round(r["composite"], 1),
                 **{d: (None if pd.isna(r[d]) else round(r[d], 1)) for d in dims},
                 **{f"{d}_couverture": r[f"{d}_coverage"] for d in dims},
                 **{f"{d}_acceleration": (None if pd.isna(r[f"{d}_acceleration"]) else round(r[f"{d}_acceleration"], 1)) for d in dims}})
rows.sort(key=lambda r: -(r["composite"] or 0))
(settings.outputs_dir / "radar.json").write_text(json.dumps({"rows": rows, "meta": {"dimensions": radar.DIMENSIONS,
    "note": "Percentiles de l'historique propre au pays (0-100, haut = vulnérable). Score composite ≠ probabilité de crise."}},
    ensure_ascii=False), encoding="utf-8")
print(pd.DataFrame(rows)[["country", "composite"] + dims].head(12).to_string())
