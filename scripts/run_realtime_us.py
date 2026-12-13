"""Écart de crédit américain en temps réel (millésimes ALFRED) contre version révisée.

Question : le signal d'écart de crédit que le backtest juge le meilleur aurait-il été visible
avec les données réellement publiées à l'époque, ou n'apparaît-il qu'après révisions ?

Données : dette des ménages (FRED CMDEBT, comptes financiers Z.1, millésimes depuis 1999)
et PIB nominal (FRED GDP, millésimes depuis 1991). La dette des entreprises n'a de millésimes
qu'à partir de 2010 (BCNSDODNS) : le ratio est donc « ménages / PIB », pas le crédit privé total de la BIS.
Méthode : à chaque fin de trimestre t, on prend le millésime en vigueur à t, on calcule le ratio,
puis l'écart à la tendance HP unilatérale (λ = 400 000) au dernier trimestre publié.
La version révisée applique le même filtre unilatéral au millésime actuel, au même trimestre.

Usage : python scripts/run_realtime_us.py   (FRED_API_KEY requise, dans .env ou l'environnement)
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.indicators import one_sided_hp_gap  # noqa: E402
from gfic.ingestion.connectors import FRED  # noqa: E402

LAMBDA = 400_000
DEBT, GDP = "CMDEBT", "GDP"
CRISIS_START = "2007-07-01"  # Laeven & Valencia (2026) : crise bancaire systémique américaine, 2007
OUT = ROOT / "data" / "outputs" / "realtime_us.json"


SCALE = {"Billions of Dollars": 1.0, "Billions of U.S. Dollars": 1.0, "Millions of Dollars": 1e-3,
         "Millions of U.S. Dollars": 1e-3, "Thousands of Dollars": 1e-6}


def to_billions(code: str, vintage: str | None) -> float:
    """Les unités changent d'un millésime à l'autre (CMDEBT passe des milliards aux millions) : on lit celles du millésime."""
    import httpx
    params = {"series_id": code, "api_key": settings.fred_api_key, "file_type": "json"}
    if vintage:
        params |= {"realtime_start": vintage, "realtime_end": vintage}
    for attempt in range(4):
        r = httpx.get("https://api.stlouisfed.org/fred/series", params=params, timeout=30)
        if r.status_code == 200:
            units = r.json()["seriess"][-1]["units"]
            if units not in SCALE:
                raise RuntimeError(f"unité inconnue pour {code} @ {vintage} : {units}")
            return SCALE[units]
        time.sleep(2 + 3 * attempt)
    raise RuntimeError(f"métadonnées {code} @ {vintage} : HTTP {r.status_code}")


def series(fred: FRED, code: str, vintage: str | None) -> pd.Series:
    kw = {"realtime_start": vintage} if vintage else {}
    for attempt in range(4):
        res = fred.fetch(code, code, "USA", **kw)
        if res.provenance.status == "ok":
            break
        time.sleep(2 + 3 * attempt)  # limite FRED : 120 requêtes par minute
    else:
        raise RuntimeError(f"{code} @ {vintage} : {res.provenance.status} {res.provenance.message}")
    s = pd.Series({pd.Timestamp(o.period): o.value for o in res.observations}, dtype=float).dropna()
    return s.sort_index() * to_billions(code, vintage)


def ratio(debt: pd.Series, gdp: pd.Series) -> pd.Series:
    debt_q = debt.resample("QS").last()
    gdp_q = gdp.resample("QS").last()
    return (100 * debt_q / gdp_q).dropna()


def last_gap(r: pd.Series) -> float:
    """Écart unilatéral au dernier point : un seul filtre HP sur l'historique complet du millésime."""
    from statsmodels.tsa.filters.hp_filter import hpfilter
    cycle, _ = hpfilter(r.values, lamb=LAMBDA)
    return float(cycle[-1])


def main() -> None:
    if not settings.fred_api_key:
        sys.exit("FRED_API_KEY absente : millésimes ALFRED indisponibles.")
    fred = FRED()

    revised = ratio(series(fred, DEBT, None), series(fred, GDP, None))
    rev_gap = one_sided_hp_gap(revised, LAMBDA, min_obs=40)

    dates = pd.date_range("1999-09-30", dt.date.today(), freq="QE")
    rows = []
    for t in dates:
        v = t.strftime("%Y-%m-%d")
        rt = ratio(series(fred, DEBT, v), series(fred, GDP, v))
        last = rt.index[-1]
        rows.append({
            "date_decision": v,
            "dernier_trimestre_publie": last.strftime("%Y-%m-%d"),
            "ratio_temps_reel": round(float(rt.iloc[-1]), 2),
            "ratio_revise": round(float(revised.get(last, np.nan)), 2),
            "ecart_temps_reel": round(last_gap(rt), 2),
            "ecart_revise": round(float(rev_gap.get(last, np.nan)), 2),
        })
        time.sleep(0.6)
        print(rows[-1], flush=True)

    df = pd.DataFrame(rows)
    df["revision"] = (df["ecart_revise"] - df["ecart_temps_reel"]).round(2)
    pre = df[df["dernier_trimestre_publie"] < CRISIS_START]

    def first_above(col: str, thr: float) -> str | None:
        hit = pre[pre[col] > thr]
        return None if hit.empty else hit.iloc[0]["date_decision"]

    summary = {
        "trimestres": int(len(df)),
        "correlation_ecarts": round(float(df["ecart_temps_reel"].corr(df["ecart_revise"])), 3),
        "revision_moyenne_absolue_pts": round(float(df["revision"].abs().mean()), 2),
        "revision_max_absolue_pts": round(float(df["revision"].abs().max()), 2),
        "accord_de_zone_bis": round(float(((df["ecart_temps_reel"] > 2) == (df["ecart_revise"] > 2)).mean()), 3),
        "avant_crise_premier_depassement_2_temps_reel": first_above("ecart_temps_reel", 2),
        "avant_crise_premier_depassement_2_revise": first_above("ecart_revise", 2),
        "avant_crise_premier_depassement_10_temps_reel": first_above("ecart_temps_reel", 10),
        "avant_crise_premier_depassement_10_revise": first_above("ecart_revise", 10),
        "ecart_temps_reel_mi_2007": float(pre.iloc[-1]["ecart_temps_reel"]),
        "ecart_revise_mi_2007": float(pre.iloc[-1]["ecart_revise"]),
        "series": {"dette": f"FRED {DEBT}", "pib": f"FRED {GDP}"},
        "unites": "converties en milliards de dollars selon les métadonnées de chaque millésime",
        "lambda": LAMBDA,
        "limite": "Ménages seulement (pas de millésimes de dette des entreprises avant 2010) ; un seul pays, une seule crise : étude de cas, pas un test statistique.",
    }
    OUT.write_text(json.dumps({"rows": df.to_dict("records"), "summary": summary}, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
