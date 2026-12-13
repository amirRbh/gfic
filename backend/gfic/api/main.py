"""API du GFIC (FastAPI). Chaque réponse porte son statut (observed, model_output, missing…)
et sa provenance : le frontend n'affiche jamais un chiffre sans savoir d'où il vient."""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import yaml
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from gfic.config import settings
from gfic.models import debt as debt_model
from gfic.models import investment, scenarios
from gfic.storage.store import Store

app = FastAPI(title="GFIC — Global Financial Intelligence Cockpit", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@lru_cache
def _yaml(name: str):
    return yaml.safe_load((settings.research_dir / name).read_text(encoding="utf-8"))


def _store() -> Store:
    return Store(settings.db_path)


def _output(name: str) -> dict:
    p = settings.outputs_dir / f"{name}.json"
    if not p.exists():
        return {"status": "missing", "message": f"Sortie {name} absente : lancer scripts/run_models.py", "rows": []}
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}


# ---------------------------------------------------------------- recherche
@app.get("/catalogue")
def catalogue(family: int | None = None):
    rows = _yaml("indicators.yaml")
    return [r for r in rows if family is None or r["family"] == family]


@app.get("/catalogue/{indicator_id}")
def catalogue_item(indicator_id: str):
    for r in _yaml("indicators.yaml"):
        if r["id"] == indicator_id:
            return r
    raise HTTPException(404, "indicateur inconnu")


@app.get("/seeds")
def seeds():
    return _yaml("seeds/observations_2026.yaml")


@app.get("/assumptions")
def assumptions():
    return _yaml("assumptions.yaml")


# ---------------------------------------------------------------- crises
@app.get("/crises")
def crises(region: str | None = None, type: str | None = None, classification: str | None = None,
           country: str | None = None, trigger: str | None = None, sector: str | None = None,
           transmission: str | None = None, min_severity: float | None = None):
    out = []
    for c in _yaml("crises/crises.yaml"):
        if region and c["region"] != region: continue
        if type and type not in c["types"]: continue
        if classification and c["classification"] != classification: continue
        if country and country not in c["countries"]: continue
        if trigger and not any(trigger.lower() in t.lower() for t in c["triggers"]): continue
        if sector and not any(sector.lower() in s.lower() for s in c["sectors"]): continue
        if transmission and not any(transmission.lower() in t.lower() for t in c["transmission"]): continue
        if min_severity is not None and (c["severity"] or 0) < min_severity: continue
        out.append(c)
    return out


@app.get("/crises/compare")
def crises_compare(ids: str = Query(..., description="identifiants séparés par des virgules")):
    want = ids.split(",")
    rows = [c for c in _yaml("crises/crises.yaml") if c["id"] in want]
    common = set.intersection(*(set(c["transmission"]) for c in rows)) if rows else set()
    return {"crises": rows, "transmission_commune": sorted(common),
            "note": "Les motifs communs sont descriptifs : des mécanismes partagés n'impliquent pas des causes identiques."}


@app.get("/crises/{crisis_id}")
def crisis(crisis_id: str):
    for c in _yaml("crises/crises.yaml"):
        if c["id"] == crisis_id:
            return c
    raise HTTPException(404, "crise inconnue")


# ---------------------------------------------------------------- données
@app.get("/series/{indicator_id}/{country}")
def series(indicator_id: str, country: str, as_of: str | None = None):
    st = _store()
    s = st.series(indicator_id, country, as_of=as_of)
    q = st.con.execute("SELECT * FROM quality WHERE indicator_id=? AND country=? ORDER BY computed_at DESC LIMIT 1",
                       [indicator_id, country]).df()
    if s.dropna().empty:
        return {"status": "missing", "indicator_id": indicator_id, "country": country, "points": [],
                "message": "Aucune observation ingérée pour cette série (source inaccessible ou non encore ingérée)."}
    return {"status": "ok", "indicator_id": indicator_id, "country": country,
            "points": [{"date": d.date().isoformat(), "value": None if np.isnan(v) else v} for d, v in s.items()],
            "quality": q.to_dict("records")[0] if len(q) else None}


@app.get("/data-status")
def data_status():
    st = _store()
    prov = st.con.execute("""SELECT source_id, status, count(*) AS calls, max(retrieved_at) AS last
                             FROM provenance GROUP BY 1, 2 ORDER BY 1, 2""").df()
    qual = st.con.execute("""SELECT count(*) AS series, sum(CASE WHEN usable_critical THEN 1 ELSE 0 END) AS usable,
                             avg(score) AS mean_score FROM quality""").df()
    return {"provenance": prov.to_dict("records"), "quality": qual.to_dict("records")[0]}


# ---------------------------------------------------------------- modèles
@app.get("/outputs/{name}")
def outputs(name: str):
    return _output(name)


@app.get("/backtest")
def backtest():
    return _output("backtest")


class DebtRequest(BaseModel):
    d0: float = Field(..., description="dette/PIB initiale (%)")
    r_eff0: float
    maturity: float = 7.0
    growth: float = 2.0
    inflation: float = 2.0
    market_rate: float = 4.0
    primary_balance: float = 0.0
    fx_share: float = 0.0
    years: int = Field(10, ge=1, le=40)


@app.post("/debt/stress")
def debt_stress(req: DebtRequest):
    n = req.years
    x = debt_model.DebtInputs(req.d0, req.r_eff0, req.maturity, np.full(n, req.growth), np.full(n, req.inflation),
                              np.full(n, req.market_rate), np.full(n, req.primary_balance), fx_share=req.fx_share,
                              status="user_assumption")
    return {k: {"label": debt_model.STRESS_TESTS.get(k, "Base"), "debt": p.debt.round(2).tolist(),
                "interest_gdp": p.interest_gdp.round(2).tolist(), "gfn": p.gross_financing_need.round(2).tolist()}
            for k, p in debt_model.stress(x).items()}


class ScenarioRequest(BaseModel):
    regime: str = Field("B", pattern="^[ABC]$")
    overrides: dict[str, float] = {}
    n_sims: int = Field(1000, ge=100, le=5000)


@app.post("/scenarios/run")
def scenario_run(req: ScenarioRequest):
    r = scenarios.simulate("pure", req.regime, n_sims=req.n_sims,
                           overrides={f"{req.regime}.{k}": v for k, v in req.overrides.items()})
    return {"years": r.years.tolist(), "quantiles": r.quantiles(), "status": "model_output",
            "overrides": req.overrides}


@app.get("/investment")
def investment_views(a: float = 0.2, b: float = 0.5, c: float = 0.3):
    s = a + b + c
    return investment.views({"A": a / s, "B": b / s, "C": c / s})
