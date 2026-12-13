"""Connecteurs des sources institutionnelles.

Chaque connecteur ne fait que deux choses : construire l'URL officielle et parser le format
de réponse documenté. Le transport, la provenance et la conservation des réponses brutes
sont gérés par `Connector.fetch`.
"""
from __future__ import annotations

import csv
import io
import json

from gfic.config import settings
from gfic.ingestion.base import Connector, ConnectorError, Observation, period_end, to_float

ISO3_TO_ISO2 = {
    "USA": "US", "CHN": "CN", "JPN": "JP", "DEU": "DE", "FRA": "FR", "GBR": "GB", "ITA": "IT", "ESP": "ES",
    "CAN": "CA", "AUS": "AU", "KOR": "KR", "IND": "IN", "BRA": "BR", "MEX": "MX", "RUS": "RU", "TUR": "TR",
    "SAU": "SA", "ARE": "AE", "ZAF": "ZA", "ARG": "AR", "IDN": "ID", "NLD": "NL", "CHE": "CH", "SWE": "SE",
    "NOR": "NO", "FIN": "FI", "DNK": "DK", "IRL": "IE", "PRT": "PT", "GRC": "GR", "BEL": "BE", "AUT": "AT",
    "POL": "PL", "THA": "TH", "MYS": "MY", "SGP": "SG", "HKG": "HK", "CHL": "CL", "COL": "CO", "ISR": "IL",
    "NZL": "NZ", "CZE": "CZ", "HUN": "HU", "EGY": "EG", "NGA": "NG", "PHL": "PH", "VNM": "VN", "PAK": "PK",
}
ISO2_TO_ISO3 = {v: k for k, v in ISO3_TO_ISO2.items()} | {"XM": "EA", "U2": "EA", "5R": "EME"}


def _csv_rows(payload: bytes) -> list[dict]:
    text = payload.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


class WorldBank(Connector):
    """API v2 Banque mondiale : https://api.worldbank.org/v2/country/{iso}/indicator/{code}?format=json"""
    source_id, version = "worldbank", "0.1.0"

    def build_url(self, code, country, **kw):
        iso = country or "all"
        return (f"https://api.worldbank.org/v2/country/{iso}/indicator/{code}",
                {"format": "json", "per_page": 20000, "date": kw.get("date", "1960:2026")})

    def parse(self, payload, indicator_id, country, **kw):
        data = json.loads(payload)
        if not isinstance(data, list) or len(data) < 2:
            msg = data[0].get("message") if isinstance(data, list) and data and isinstance(data[0], dict) else data
            raise ConnectorError(f"réponse inattendue : {str(msg)[:200]}")
        out = []
        for r in data[1] or []:
            iso3 = r.get("countryiso3code") or (r.get("country") or {}).get("id")
            if not iso3:
                continue
            per, end = period_end(str(r["date"]))
            out.append(Observation(indicator_id, iso3, per, end, to_float(r.get("value"))))
        return out


class IMFDataMapper(Connector):
    """FMI DataMapper : https://www.imf.org/external/datamapper/api/v1/{indicateur}/{pays}"""
    source_id, version = "imf_datamapper", "0.1.0"

    def build_url(self, code, country, **kw):
        return f"https://www.imf.org/external/datamapper/api/v1/{code}" + (f"/{country}" if country else ""), {}

    def parse(self, payload, indicator_id, country, **kw):
        data = json.loads(payload)
        vals = (data.get("values") or {})
        if not vals:
            raise ConnectorError("clé 'values' absente")
        series = next(iter(vals.values()))
        last_actual = kw.get("last_actual_year")  # au-delà : projection FMI
        out = []
        for iso3, years in series.items():
            for y, v in years.items():
                per, end = period_end(str(y))
                status = "official_projection" if last_actual and int(y) > last_actual else "observed"
                out.append(Observation(indicator_id, iso3, per, end, to_float(v), status))
        return out


class BIS(Connector):
    """BIS SDMX (API v1, indépendante de la version du flux) : https://stats.bis.org/api/v1/data/{flux}/{clé}?format=csv"""
    source_id, version = "bis", "0.1.0"
    COUNTRY_DIM = {"WS_TC": "BORROWERS_CTY", "WS_CREDIT_GAP": "BORROWERS_CTY", "WS_DSR": "BORROWERS_CTY"}

    def build_url(self, code, country, **kw):
        flow, key = code.split("/", 1)
        if "{CC}" in key:
            if not country:
                raise ConnectorError("clé BIS paramétrée par pays sans pays")
            key = key.replace("{CC}", ISO3_TO_ISO2.get(country, country))
        return f"https://stats.bis.org/api/v1/data/{flow}/{key}", {"format": "csv"}

    def parse(self, payload, indicator_id, country, code="", **kw):
        flow = code.split("/", 1)[0] if code else ""
        dim = self.COUNTRY_DIM.get(flow, "REF_AREA")
        out = []
        for r in _csv_rows(payload):
            c2 = r.get(dim) or r.get("REF_AREA") or ""
            iso3 = country or ISO2_TO_ISO3.get(c2, c2)
            per, end = period_end(r["TIME_PERIOD"])
            out.append(Observation(indicator_id, iso3, per, end, to_float(r.get("OBS_VALUE"))))
        return out



class FRED(Connector):
    """FRED : https://api.stlouisfed.org/fred/series/observations (clé gratuite requise)."""
    source_id, version = "fred", "0.1.0"

    def build_url(self, code, country, **kw):
        if not settings.fred_api_key:
            if kw.get("realtime_start"):
                raise ConnectorError("millésimes ALFRED : FRED_API_KEY requise")
            return "https://fred.stlouisfed.org/graph/fredgraph.csv", {"id": code}
        params = {"series_id": code, "api_key": settings.fred_api_key, "file_type": "json"}
        if kw.get("realtime_start"):  # ALFRED : millésime à une date donnée (anti-biais rétrospectif)
            params |= {"realtime_start": kw["realtime_start"], "realtime_end": kw["realtime_start"]}
        return "https://api.stlouisfed.org/fred/series/observations", params

    def fetch(self, indicator_id, code, country=None, **kw):
        """Code « A / B » : ratio de deux séries FRED (×100), aligné sur les périodes communes."""
        if " / " not in code:
            return super().fetch(indicator_id, code, country, **kw)
        num_code, den_code = (c.strip() for c in code.split(" / ", 1))
        num = super().fetch(indicator_id, num_code, country, **kw)
        den = super().fetch(indicator_id, den_code, country, **kw)
        prov = num.provenance
        prov.url = f"{num.provenance.url} ÷ {den.provenance.url}"
        if den.provenance.status != "ok":
            prov.status, prov.message = den.provenance.status, f"dénominateur {den_code} : {den.provenance.message}"
        if prov.status != "ok":
            return type(num)([], prov)
        by_period = {o.period: o.value for o in den.observations}
        out = []
        for o in num.observations:
            d = by_period.get(o.period)
            v = None if o.value is None or not d else 100.0 * o.value / d
            out.append(Observation(indicator_id, o.country, o.period, o.period_end, v, status="derived"))
        if not out:
            prov.status, prov.message = "empty", "aucune période commune"
        return type(num)(out, prov)

    def parse(self, payload, indicator_id, country, **kw):
        if payload[:1] != b"{":  # CSV public : observation_date,<CODE>
            out = []
            for r in _csv_rows(payload):
                date = r.get("observation_date") or r.get("DATE")
                val = next(v for k, v in r.items() if k not in ("observation_date", "DATE"))
                per, end = period_end(date)
                out.append(Observation(indicator_id, country or "USA", per, end, to_float(val)))
            return out
        data = json.loads(payload)
        if "observations" not in data:
            raise ConnectorError(data.get("error_message", "réponse FRED inattendue"))
        out = []
        for r in data["observations"]:
            per, end = period_end(r["date"])
            out.append(Observation(indicator_id, country or "USA", per, end, to_float(r["value"])))
        return out



class SDMXCsv(Connector):
    """OCDE et BCE : réponses SDMX-CSV avec REF_AREA, TIME_PERIOD, OBS_VALUE."""
    base = ""

    def build_url(self, code, country, **kw):
        flow, key = code.split("/", 1)
        if "{CC}" in key:
            key = key.replace("{CC}", country or "")
        return f"{self.base}/{flow}/{key}", self.params()

    def params(self):
        return {}

    def parse(self, payload, indicator_id, country, **kw):
        out = []
        for r in _csv_rows(payload):
            area = r.get("REF_AREA") or country or ""
            per, end = period_end(r["TIME_PERIOD"])
            out.append(Observation(indicator_id, ISO2_TO_ISO3.get(area, area), per, end, to_float(r.get("OBS_VALUE"))))
        return out


class OECD(SDMXCsv):
    source_id, version = "oecd", "0.1.0"
    base = "https://sdmx.oecd.org/public/rest/data"

    def params(self):
        return {"format": "csvfile"}


class ECB(SDMXCsv):
    source_id, version = "ecb", "0.1.0"
    base = "https://data-api.ecb.europa.eu/service/data"

    def params(self):
        return {"format": "csvdata"}


class WID(Connector):
    """World Inequality Database, fichiers pays du téléchargement groupé (WID_data_{ISO2}.csv, séparateur ';')."""
    source_id, version = "wid", "0.1.0"

    LOCAL = settings.raw_dir / "manual" / "wid_all_data.zip"
    COUNTRIES = None  # ISO2 à lire (None = tous)

    def build_url(self, code, country, **kw):
        return "https://wid.world/bulk_download/wid_all_data.zip", {}

    def fetch(self, indicator_id, code, country=None, **kw):
        """Lit l'archive locale si elle existe (téléchargée une fois), sinon télécharge."""
        if self.LOCAL.exists():
            import hashlib, uuid, datetime as dt
            from gfic.ingestion.base import FetchResult, Provenance
            prov = Provenance(str(uuid.uuid4()), self.source_id, "https://wid.world/bulk_download/wid_all_data.zip (copie locale)",
                              dt.datetime.now(dt.timezone.utc), f"local:{self.LOCAL.stat().st_size}", self.version, "ok")
            try:
                obs = self.parse(None, indicator_id, country, code=code, zip_path=self.LOCAL)
            except Exception as e:  # noqa: BLE001
                prov.status, prov.message = "parse_error", str(e)
                return FetchResult([], prov)
            if not obs:
                prov.status, prov.message = "empty", "aucune observation"
            return FetchResult(obs, prov)
        return super().fetch(indicator_id, code, country, **kw)

    _cache: dict = {}

    def parse(self, payload, indicator_id, country, code="", zip_path=None, **kw):
        """Lit chaque fichier pays une seule fois et garde toutes les variables du catalogue (cache par archive)."""
        import zipfile
        key = str(zip_path or id(payload))
        if key not in self._cache:
            wanted = self._wanted_codes() | {code}
            rows: dict[str, list] = {c: [] for c in wanted}
            with zipfile.ZipFile(zip_path or io.BytesIO(payload)) as z:
                names = [n for n in z.namelist() if n.startswith("WID_data_") and n.endswith(".csv")
                         and (self.COUNTRIES is None or n[9:-4] in self.COUNTRIES)]
                for n in names:
                    text = z.read(n).decode("utf-8")
                    for r in csv.DictReader(io.StringIO(text), delimiter=";"):
                        v = r["variable"]  # ex. 'shweal992j' -> 'shweal_p99p100_992_j'
                        full = f"{v[:6]}_{r['percentile']}_{v[6:9]}_{v[9:]}"
                        if full in rows:
                            rows[full].append((r["country"], r["year"], r["value"]))
            self._cache[key] = rows
        out = []
        for c2, year, value in self._cache[key].get(code, []):
            iso = {"WO-MER": "WLD", "WO-PPP": "WLD_PPP", "WO": "WLD"}.get(c2, ISO2_TO_ISO3.get(c2, c2))
            per, end = period_end(year)
            val = to_float(value)
            if val is not None and code[:2] in ("sh", "sp"):  # parts publiées en fraction 0-1, stockées en %
                val *= 100
            out.append(Observation(indicator_id, iso, per, end, val, "observed_estimate"))
        return out

    @staticmethod
    def _wanted_codes() -> set[str]:
        import yaml
        cat = yaml.safe_load((settings.research_dir / "indicators.yaml").read_text(encoding="utf-8"))
        return {c["retrieval"]["code"] for c in cat if c["retrieval"]["connector"] == "wid"}


class OWIDGithub(Connector):
    """Our World in Data, dépôt GitHub officiel (owid/co2-data)."""
    source_id, version = "github_owid", "0.1.0"

    def build_url(self, code, country, **kw):
        repo = code.split(" : ")[0]                      # 'owid/co2-data'
        name = repo.split("/")[1]
        return f"https://raw.githubusercontent.com/{repo}/master/owid-{name}.csv", {}

    def parse(self, payload, indicator_id, country, code="", **kw):
        col = code.split(" : ")[1]
        out = []
        for r in _csv_rows(payload):
            iso = r.get("iso_code") or ""
            if not iso or iso.startswith("OWID") or (country and iso != country):
                continue
            per, end = period_end(r["year"])
            out.append(Observation(indicator_id, iso, per, end, to_float(r.get(col))))
        return out



REGISTRY: dict[str, type[Connector]] = {
    c.source_id: c for c in (WorldBank, IMFDataMapper, BIS, FRED, OECD, ECB, WID, OWIDGithub)
}
