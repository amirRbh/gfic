"""Stockage DuckDB : observations millésimées, provenance, qualité, journal d'erreurs, instantanés Parquet."""
from __future__ import annotations

import datetime as dt
import json
import pathlib

import duckdb
import pandas as pd

from gfic.config import settings
from gfic.ingestion.base import FetchResult

SCHEMA = pathlib.Path(__file__).with_name("schema.sql")


class Store:
    def __init__(self, path: pathlib.Path | str | None = None):
        self.path = str(path or settings.db_path)
        if self.path != ":memory:":
            pathlib.Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.con = duckdb.connect(self.path)
        self.con.execute(SCHEMA.read_text(encoding="utf-8"))

    def save_fetch(self, res: FetchResult, vintage: dt.date | None = None) -> int:
        p = res.provenance
        self.con.execute(
            "INSERT OR REPLACE INTO provenance VALUES (?,?,?,?,?,?,?,?,?)",
            [p.fetch_id, p.source_id, p.url, p.retrieved_at.replace(tzinfo=None), p.published_at, p.sha256 or "-",
             p.connector_ver, p.status, p.message])
        if not res.observations:
            return 0
        vintage = vintage or p.retrieved_at.date()
        df = pd.DataFrame([{
            "indicator_id": o.indicator_id, "country": o.country, "period": o.period, "period_end": o.period_end,
            "value": o.value, "status": o.status if o.value is not None else "missing",
            "vintage": vintage, "fetch_id": p.fetch_id} for o in res.observations])
        self.con.register("tmp_obs", df)
        self.con.execute("INSERT OR REPLACE INTO observation SELECT * FROM tmp_obs")
        self.con.unregister("tmp_obs")
        return len(df)

    def series(self, indicator_id: str, country: str, as_of: dt.date | None = None) -> pd.Series:
        """Dernier millésime connu à la date `as_of` (anti-biais rétrospectif)."""
        q = """SELECT period_end, value FROM (
                 SELECT *, row_number() OVER (PARTITION BY period ORDER BY vintage DESC) rn
                 FROM observation WHERE indicator_id=? AND country=? AND (? IS NULL OR vintage <= ?)
               ) WHERE rn = 1 ORDER BY period_end"""
        df = self.con.execute(q, [indicator_id, country, as_of, as_of]).df()
        return pd.Series(df["value"].values, index=pd.to_datetime(df["period_end"]), name=indicator_id, dtype=float)

    def panel(self, indicator_ids: list[str]) -> pd.DataFrame:
        q = f"""SELECT indicator_id, country, period_end, value FROM (
                  SELECT *, row_number() OVER (PARTITION BY indicator_id, country, period ORDER BY vintage DESC) rn
                  FROM observation WHERE indicator_id IN ({",".join("?" * len(indicator_ids))})) WHERE rn=1"""
        return self.con.execute(q, indicator_ids).df()

    def log_error(self, component: str, message: str, level: str = "error", **context) -> None:
        self.con.execute("INSERT INTO error_log VALUES (?,?,?,?,?)",
                         [dt.datetime.utcnow(), component, level, message, json.dumps(context, default=str)])

    def save_quality(self, indicator_id, country, rep, threshold) -> None:
        self.con.execute("INSERT OR REPLACE INTO quality VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         [indicator_id, country, dt.datetime.utcnow(), rep.completeness, rep.reliability, rep.timeliness,
                          rep.comparability, rep.consistency, rep.score, rep.usable(threshold), ";".join(rep.issues)])

    def snapshot(self, out_dir: pathlib.Path | None = None) -> pathlib.Path:
        d = out_dir or settings.data_dir / "snapshots" / dt.date.today().isoformat()
        d.mkdir(parents=True, exist_ok=True)
        for t in ("observation", "provenance", "quality"):
            self.con.execute(f"COPY {t} TO '{d / (t + '.parquet')}' (FORMAT PARQUET)")
        return d
