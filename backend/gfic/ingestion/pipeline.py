"""Ingestion pilotée par le catalogue : appelle chaque connecteur autorisé, stocke, note la qualité, journalise."""
from __future__ import annotations

import datetime as dt
from collections import Counter

import httpx
import pandas as pd
import yaml

from gfic.config import settings
from gfic.ingestion.connectors import REGISTRY
from gfic.storage.store import Store
from gfic.validation.quality import UNIT_BOUNDS, validate_series

# Économies couvertes par défaut (G20 + principaux pays BIS)
CORE = ["USA", "CHN", "JPN", "DEU", "FRA", "GBR", "ITA", "ESP", "CAN", "AUS", "KOR", "IND", "BRA", "MEX", "RUS", "TUR",
        "SAU", "ZAF", "ARG", "IDN", "NLD", "CHE", "SWE", "NOR", "IRL", "PRT", "GRC", "POL", "THA", "MYS", "CHL", "ARE"]


LAST_ACTUAL_WEO = 2025   # WEO d'octobre 2026 : 2025 = dernière année observée, au-delà = projections du FMI


def load_catalogue() -> list[dict]:
    return yaml.safe_load((settings.research_dir / "indicators.yaml").read_text(encoding="utf-8"))


def plan(catalogue: list[dict], sources: set[str] | None, countries: list[str]) -> list[tuple[dict, str | None]]:
    calls = []
    for ind in catalogue:
        conn, code = ind["retrieval"]["connector"], ind["retrieval"]["code"]
        if conn not in REGISTRY or (sources and conn not in sources) or "à confirmer" in code:
            continue
        if "{CC}" in code:
            calls += [(ind, c) for c in countries]
        else:
            calls.append((ind, None))
    return calls


def run(sources: set[str] | None = None, countries: list[str] | None = None, store: Store | None = None,
        client: httpx.Client | None = None, today: dt.date | None = None) -> dict:
    store = store or Store()
    countries = countries or CORE
    cat = load_catalogue()
    connectors = {k: cls(client=client) for k, cls in REGISTRY.items()}
    from gfic.ingestion.connectors import ISO3_TO_ISO2, WID
    WID.COUNTRIES = {ISO3_TO_ISO2[c] for c in countries if c in ISO3_TO_ISO2} | {"WO-MER", "WO-PPP"}
    stats, n_obs = Counter(), 0
    touched: set[tuple[str, str]] = set()
    for ind, country in plan(cat, sources, countries):
        kw = {"last_actual_year": LAST_ACTUAL_WEO} if ind["retrieval"]["connector"] == "imf_datamapper" else {}
        res = connectors[ind["retrieval"]["connector"]].fetch(ind["id"], ind["retrieval"]["code"], country, **kw)
        stats[res.provenance.status] += 1
        n_obs += store.save_fetch(res)
        if not res.ok:
            store.log_error(f"ingestion.{res.provenance.source_id}", res.provenance.message or res.provenance.status,
                            indicator=ind["id"], country=country, url=res.provenance.url)
        touched |= {(o.indicator_id, o.country) for o in res.observations}
    # Qualité par série touchée
    by_id = {c["id"]: c for c in cat}
    usable = 0
    for ind_id, ctry in touched:
        meta = by_id[ind_id]
        rep = validate_series(store.series(ind_id, ctry), frequency=meta["frequency"],
                              source_id=meta["retrieval"]["connector"],
                              comparability_score=meta["scores"]["comparability"],
                              bounds=UNIT_BOUNDS.get(meta["unit"]), today=today)
        store.save_quality(ind_id, ctry, rep, settings.quality_threshold)
        usable += rep.usable(settings.quality_threshold)
    return {"calls": dict(stats), "observations": n_obs, "series": len(touched), "series_usable": usable}
