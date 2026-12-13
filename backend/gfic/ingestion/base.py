"""Socle commun des connecteurs : observations typées, provenance, conservation des réponses brutes."""
from __future__ import annotations

import calendar
import datetime as dt
import hashlib
import pathlib
import re
import uuid
from dataclasses import dataclass, field

import httpx

from gfic.config import settings


@dataclass(frozen=True)
class Observation:
    indicator_id: str
    country: str
    period: str
    period_end: dt.date
    value: float | None
    status: str = "observed"


@dataclass
class Provenance:
    fetch_id: str
    source_id: str
    url: str
    retrieved_at: dt.datetime
    sha256: str
    connector_ver: str
    status: str  # ok | http_error | parse_error | empty | blocked | config_error
    published_at: dt.date | None = None
    message: str | None = None


@dataclass
class FetchResult:
    observations: list[Observation] = field(default_factory=list)
    provenance: Provenance | None = None

    @property
    def ok(self) -> bool:
        return self.provenance is not None and self.provenance.status == "ok"


class ConnectorError(RuntimeError):
    pass


_Q = re.compile(r"^(\d{4})-?Q([1-4])$")
_M = re.compile(r"^(\d{4})-(\d{2})$")
_D = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_Y = re.compile(r"^(\d{4})$")


def period_end(period: str) -> tuple[str, dt.date]:
    """Normalise une période ('2024', '2024-Q3', '2024Q3', '2024-11', '2024-11-29') et renvoie sa date de fin."""
    p = period.strip()
    if m := _Y.match(p):
        y = int(m[1]); return f"{y}", dt.date(y, 12, 31)
    if m := _Q.match(p):
        y, q = int(m[1]), int(m[2]); mo = q * 3
        return f"{y}-Q{q}", dt.date(y, mo, calendar.monthrange(y, mo)[1])
    if m := _M.match(p):
        y, mo = int(m[1]), int(m[2])
        return f"{y}-{mo:02d}", dt.date(y, mo, calendar.monthrange(y, mo)[1])
    if m := _D.match(p):
        d = dt.date(int(m[1]), int(m[2]), int(m[3])); return d.isoformat(), d
    raise ValueError(f"période non reconnue : {period!r}")


def to_float(v) -> float | None:
    """Convertit une valeur de source en float ; les marqueurs de manquant deviennent None (jamais 0)."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s in {"", ".", "NA", "NaN", "nan", "..", "-", "n.a.", "null", "None"}:
        return None
    try:
        return float(s.replace(",", "")) if s.count(".") <= 1 else None
    except ValueError:
        return None


class Connector:
    source_id: str = "base"
    version: str = "0.1.0"

    def __init__(self, client: httpx.Client | None = None, raw_dir: pathlib.Path | None = None):
        self.client = client or httpx.Client(timeout=60, follow_redirects=True,
                                             headers={"User-Agent": "GFIC/0.1 (research)"})
        self.raw_dir = raw_dir or settings.raw_dir

    # --- à implémenter -------------------------------------------------
    def build_url(self, code: str, country: str | None, **kw) -> tuple[str, dict]:
        raise NotImplementedError

    def parse(self, payload: bytes, indicator_id: str, country: str | None, **kw) -> list[Observation]:
        raise NotImplementedError

    # --- commun ----------------------------------------------------------
    def fetch(self, indicator_id: str, code: str, country: str | None = None, **kw) -> FetchResult:
        now = dt.datetime.now(dt.timezone.utc)
        try:
            url, params = self.build_url(code, country, **kw)
        except ConnectorError as e:
            return FetchResult([], Provenance(str(uuid.uuid4()), self.source_id, f"{self.source_id}:{code}", now, "",
                                              self.version, "config_error", message=str(e)))
        full = str(httpx.URL(url, params=params)) if params else url
        shown = re.sub(r"(api_key=)[^&]+", r"\1***", full)
        prov = Provenance(str(uuid.uuid4()), self.source_id, shown, now, "", self.version, "ok")
        try:
            r = self.client.get(url, params=params)
        except httpx.HTTPError as e:
            prov.status, prov.message = "blocked", re.sub(r"(api_key=)[^&\s]+", r"\1***", f"{type(e).__name__}: {e}")
            return FetchResult([], prov)
        payload = r.content
        prov.sha256 = hashlib.sha256(payload).hexdigest()
        self._keep_raw(payload, prov.sha256)
        if r.status_code >= 400:
            prov.status, prov.message = "http_error", f"HTTP {r.status_code}"
            return FetchResult([], prov)
        try:
            obs = self.parse(payload, indicator_id, country, code=code, **kw)
        except Exception as e:  # noqa: BLE001 — on journalise, on ne masque pas
            prov.status, prov.message = "parse_error", f"{type(e).__name__}: {e}"
            return FetchResult([], prov)
        if not obs:
            prov.status, prov.message = "empty", "réponse sans observation"
        return FetchResult(obs, prov)

    def _keep_raw(self, payload: bytes, sha: str) -> None:
        d = self.raw_dir / self.source_id
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"{sha}.bin"
        if not p.exists():
            p.write_bytes(payload)
