"""Règles de validation et score de qualité des séries.

Score (0-100) = 35 % complétude + 25 % fiabilité de la source + 20 % fraîcheur
              + 10 % comparabilité (note du catalogue) + 10 % cohérence historique.
Sous le seuil (60 par défaut), la série est exclue des calculs critiques.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

SOURCE_RELIABILITY = {
    "imf_datamapper": 0.95, "imf_sdmx": 0.95, "bis": 0.95, "worldbank": 0.9, "fred": 0.95, "oecd": 0.95,
    "ecb": 0.95, "wid": 0.8, "ilo": 0.85, "un_wpp": 0.9, "github_owid": 0.8, "file": 0.75, "derived": 0.85,
}
# Délai normal entre la fin de période et la disponibilité, par fréquence (jours)
EXPECTED_LAG = {"Quotidienne": 7, "Hebdomadaire": 14, "Mensuelle": 75, "Trimestrielle": 200, "Annuelle": 730}
STEP = {"Quotidienne": "D", "Mensuelle": "M", "Trimestrielle": "Q", "Annuelle": "Y"}


@dataclass
class QualityReport:
    completeness: float
    reliability: float
    timeliness: float
    comparability: float
    consistency: float
    issues: list[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        return round(100 * (0.35 * self.completeness + 0.25 * self.reliability + 0.20 * self.timeliness
                            + 0.10 * self.comparability + 0.10 * self.consistency), 1)

    def usable(self, threshold: float = 60) -> bool:
        return self.score >= threshold and "valeurs_hors_bornes" not in self.issues


def validate_series(s: pd.Series, *, frequency: str, source_id: str, comparability_score: int,
                    bounds: tuple[float, float] | None = None, today: dt.date | None = None,
                    start: str | None = None) -> QualityReport:
    """`s` : valeurs indexées par date de fin de période (DatetimeIndex), NaN = manquant."""
    today = today or dt.date.today()
    issues: list[str] = []
    s = s.sort_index()
    if s.index.has_duplicates:
        issues.append("doublons_de_periode")
        s = s[~s.index.duplicated(keep="last")]
    future = s.index > pd.Timestamp(today + dt.timedelta(days=1))
    if future.any():
        issues.append("periodes_futures_observees")

    # Complétude : part de périodes non manquantes entre la première observation (ou `start`) et la dernière
    valid = s.dropna()
    if valid.empty:
        return QualityReport(0, SOURCE_RELIABILITY.get(source_id, 0.5), 0, comparability_score / 5, 0, ["serie_vide"])
    first = pd.Timestamp(start) if start else valid.index.min()
    step = STEP.get(frequency)
    if step:
        expected = len(pd.period_range(first, valid.index.max(), freq=step))
        completeness = min(1.0, len(valid[valid.index >= first]) / max(expected, 1))
    else:
        completeness = 1 - s.isna().mean()
    if completeness < 0.8:
        issues.append(f"completude_{completeness:.0%}")

    # Fraîcheur : décroissance linéaire après le délai normal de publication
    lag = (pd.Timestamp(today) - valid.index.max()).days
    normal = EXPECTED_LAG.get(frequency, 365)
    timeliness = float(np.clip(1 - max(0, lag - normal) / (2 * normal), 0, 1))
    if timeliness < 0.5:
        issues.append(f"serie_ancienne_{lag}j")

    # Cohérence : sauts extrêmes sur la différence première (z robuste > 6), bornes plausibles
    consistency = 1.0
    d = valid.diff().dropna()
    if len(d) >= 8:
        mad = (d - d.median()).abs().median() or 1e-9
        z = (d - d.median()).abs() / (1.4826 * mad)
        n_jumps = int((z > 6).sum())
        if n_jumps:
            issues.append(f"sauts_extremes_{n_jumps}")
            consistency = max(0.0, 1 - n_jumps / len(d) * 5)
    if bounds is not None:
        lo, hi = bounds
        if ((valid < lo) | (valid > hi)).any():
            issues.append("valeurs_hors_bornes")
            consistency = 0.0
    return QualityReport(round(completeness, 3), SOURCE_RELIABILITY.get(source_id, 0.5), round(timeliness, 3),
                         comparability_score / 5, round(consistency, 3), issues)


# Bornes plausibles par unité (filet de sécurité contre les erreurs d'échelle)
UNIT_BOUNDS = {"% PIB": (-500, 2000), "%": (-100, 1000), "% a/a": (-100, 100000), "0-100": (0, 100), "0/1": (0, 1)}
