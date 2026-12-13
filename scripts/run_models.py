"""Exécute les moteurs (scénarios, technologie, dette, richesse, investissement), enregistre les sorties
dans data/outputs/*.json et l'exécution dans le registre model_run."""
import datetime as dt
import hashlib
import json
import pathlib
import sys
import uuid

import numpy as np
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.models import debt, investment, scenarios, technology  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
out_dir = settings.outputs_dir
out_dir.mkdir(parents=True, exist_ok=True)
A, S = scenarios.load_inputs()
years = list(range(A["start_year"], A["end_year"] + 1))
run_id = str(uuid.uuid4())
started = dt.datetime.utcnow()

# 1. Scénarios purs et ensemble markovien
res = {}
for key, mode, start in [("A", "pure", "A"), ("B", "pure", "B"), ("C", "pure", "C"), ("ensemble", "markov", None)]:
    r = scenarios.simulate(mode, start, n_sims=N, assumptions=A, seeds=S)
    res[key] = r
rows = []
for key, r in res.items():
    q = r.quantiles()
    for i, y in enumerate(years):
        row = {"scenario": key, "annee": y}
        for v, d in q.items():
            for stat, arr in d.items():
                row[f"{v}_{stat}"] = arr[i]
        rows.append(row)
checkpoints = [{k: v for k, v in row.items() if k == "scenario" or k == "annee" or k.endswith("_p50") or k.endswith("_mean")}
               for row in rows if row["annee"] in scenarios.CHECKPOINTS]

ens = res["ensemble"]
occupancy = [{"annee": y, "A": round(float((ens.regime[:, i] == 0).mean()), 4), "B": round(float((ens.regime[:, i] == 1).mean()), 4),
              "C": round(float((ens.regime[:, i] == 2).mean()), 4)} for i, y in enumerate(years)]
events = []
for key, r in res.items():
    for ev, arr in r.events.items():
        events.append({"scenario": key, "evenement": ev, "proba_30a": round(float(arr.any(axis=1).mean()), 4),
                       "frequence_moyenne": round(float(arr.sum(axis=1).mean()), 3)})

# 2. Sensibilités (tornado) — scénario central
tornado_debt = scenarios.sensitivity("B", "public_debt", 2056, n_sims=max(500, N // 5))
tornado_wealth = scenarios.sensitivity("B", "wealth_top1", 2056, n_sims=max(500, N // 5),
                                       deltas={"real_rate": 1.0, "wealth_tax_top1": 1.0, "tfp_base": 0.3, "capital_contrib": 0.3})

# 3. Trajectoires technologiques (comparaison des voies A/B/C, déterministe)
yrs = np.array(years)
tech = []
for k, p in A["tech_pathways"].items():
    if k not in ("A", "B", "C"):
        continue
    sim = technology.simulate_pathway(technology.Pathway(**p), yrs)
    for i, y in enumerate(years):
        tech.append({"voie": k, "libelle": p["label"], "annee": y, **{m: round(float(v[i]), 4) for m, v in sim.items()}})

# 4. Stress tests de la dette publique mondiale autour de la médiane du scénario central
qB = res["B"].quantiles()
base = debt.DebtInputs(d0=float(S["global_gov_debt_gdp"]["value"]),
                       r_eff0=float(A["initial_conditions"]["effective_interest_rate_public"]["value"]), maturity=7.0,
                       growth=np.array(qB["growth"]["p50"]),
                       inflation=np.array(qB["inflation"]["p50"]) - A["initial_conditions"]["debt_weighted_inflation_gap"]["value"],
                       market_rate=np.array(qB["real_rate"]["p50"]) + np.array(qB["inflation"]["p50"])
                       - A["initial_conditions"]["debt_weighted_inflation_gap"]["value"],
                       primary_balance=np.full(len(years), A["regimes"]["B"]["primary_balance"]),
                       fx_share=0.1, fiscal_reaction=A["regimes"]["B"]["fiscal_reaction"])
stress_rows = []
for name, path in debt.stress(base).items():
    for i, y in enumerate(years):
        stress_rows.append({"test": name, "libelle": debt.STRESS_TESTS.get(name, "Scénario de base (médiane du scénario central)"),
                            "annee": y, "dette_pib": round(float(path.debt[i]), 2),
                            "interets_pib": round(float(path.interest_gdp[i]), 2),
                            "besoin_financement_brut": round(float(path.gross_financing_need[i]), 2),
                            "solde_primaire_stabilisant": round(float(path.stabilizing_pb[i]), 2)})

# 5. Investissement : probabilités de régime moyennes sur l'horizon (ensemble markovien)
avg = {r: round(float(np.mean([o[r] for o in occupancy])), 4) for r in ("A", "B", "C")}
theses = investment.views(avg)

# 6. Validation contre les projections officielles (écarts publiés, pas masqués)
i29 = years.index(2029)
validation = [
    {"controle": "Dette publique mondiale 2029, scénario central (médiane) vs FMI Fiscal Monitor avril 2026",
     "modele": qB["public_debt"]["p50"][i29], "reference": S["imf_public_debt_100_by_2029"]["value"],
     "source": S["imf_public_debt_100_by_2029"]["url"]},
    {"controle": "Croissance mondiale 2027, scénario central (médiane) vs FMI WEO octobre 2026",
     "modele": qB["growth"]["p50"][0], "reference": S["world_gdp_growth_2027"]["value"], "source": S["world_gdp_growth_2027"]["url"]},
    {"controle": "Inflation mondiale 2027, scénario central (médiane) vs FMI WEO octobre 2026",
     "modele": qB["inflation"]["p50"][0], "reference": S["world_inflation_2027"]["value"], "source": S["world_inflation_2027"]["url"]},
]
for v in validation:
    v["ecart"] = round(v["modele"] - v["reference"], 2)

assumptions_hash = hashlib.sha256((ROOT / "research" / "assumptions.yaml").read_bytes()).hexdigest()[:12]
meta = {"run_id": run_id, "model_version": scenarios.MODEL_VERSION, "assumptions_version": A["version"],
        "assumptions_sha": assumptions_hash, "n_sims": N, "seed": 2026, "generated_at": started.isoformat() + "Z",
        "variables": {k: {"label": v[0], "unit": v[1]} for k, v in scenarios.VARIABLES.items()},
        "scenario_weights": {k: A["scenario_weights"][k] for k in ("A", "B", "C")},
        "stationary_distribution": scenarios.stationary_distribution(A),
        "status": "model_output", "note": "Projections conditionnelles aux hypothèses de research/assumptions.yaml, pas des prévisions ponctuelles."}
files = {"scenario_trajectories": rows, "scenario_checkpoints": checkpoints, "regime_occupancy": occupancy,
         "tail_events": events, "sensitivity_public_debt": tornado_debt, "sensitivity_wealth_top1": tornado_wealth,
         "tech_pathways": tech, "debt_stress_tests": stress_rows, "investment_theses": theses, "validation": validation}
for name, data in files.items():
    (out_dir / f"{name}.json").write_text(json.dumps({"rows": data, "meta": meta}, ensure_ascii=False, default=float), encoding="utf-8")

store = Store()
store.con.execute("INSERT OR REPLACE INTO model_run VALUES (?,?,?,?,?,?,?,?,?)",
                  [run_id, "scenario_engine", scenarios.MODEL_VERSION, "seeds:observations_2026.yaml",
                   json.dumps({"n_sims": N, "assumptions_sha": assumptions_hash}), started,
                   json.dumps({"validation": validation}), True, "Ensemble + scénarios purs + stress + sensibilités"])
print(json.dumps({"run_id": run_id, "files": list(files), "validation": validation,
                  "regime_avg": avg, "stationary": meta["stationary_distribution"]}, ensure_ascii=False, indent=1))
