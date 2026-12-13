"""M3 — Distribution de la richesse : W(i,t+1) = W(i,t)·(1 + r(i,t)) + S(i,t) + T(i,t).

Grandeurs exprimées en multiples du revenu national (Y = 1), en termes réels et relatifs à la croissance :
on divise par (1 + g) à chaque période pour garder des ratios stationnaires.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

MODEL_VERSION = "0.1.0"
GROUPS = ("bottom50", "middle40", "next9", "top1")


@dataclass
class WealthParams:
    population_share: np.ndarray
    labor_income_share: np.ndarray
    savings_rate_labor: np.ndarray
    return_premium: np.ndarray          # points de % par rapport au rendement moyen
    wealth_income_ratio: float = 6.0

    @classmethod
    def from_registry(cls, reg: dict) -> "WealthParams":
        f = lambda k: np.asarray(reg[k], float)
        return cls(f("population_share"), f("labor_income_share"), f("savings_rate_labor"), f("return_premium"),
                   float(reg["wealth_income_ratio"]))


def initial_wealth(shares_pct: dict[str, float], beta: float) -> np.ndarray:
    """shares_pct : parts observées (top1, top10, middle40, bottom50) en %. next9 = top10 − top1."""
    s = np.array([shares_pct["bottom50"], shares_pct["middle40"], shares_pct["top10"] - shares_pct["top1"],
                  shares_pct["top1"]], float)
    s = s / s.sum()
    return s * beta


def step(W: np.ndarray, p: WealthParams, *, r_mean: float, g: float, labor_share: float,
         ai_rent: float = 0.0, rent_to_top1: float = 0.0, wealth_tax_top1: float = 0.0) -> np.ndarray:
    """Une année. r_mean, g en % ; labor_share en fraction du revenu ; ai_rent = surcroît de rendement (points)
    capté par les détenteurs de capital grâce à l'IA, réparti selon rent_to_top1 (le reste au prorata du patrimoine)."""
    r = (r_mean + p.return_premium) / 100
    if ai_rent:
        extra = np.zeros(4)
        extra[3] = ai_rent * rent_to_top1 / max(W[3] / W.sum(), 1e-9)
        extra += ai_rent * (1 - rent_to_top1)
        r = r + extra / 100
    S = p.savings_rate_labor * p.labor_income_share * labor_share     # épargne sur revenus du travail (Y = 1)
    T = np.zeros(4)
    if wealth_tax_top1:
        tax = W[3] * wealth_tax_top1 / 100
        T[3] -= tax
        T[0] += tax * 0.6
        T[1] += tax * 0.4
    W_next = W * (1 + r) + S + T
    return np.maximum(W_next, 1e-6) / (1 + g / 100)


def shares(W: np.ndarray) -> dict[str, float]:
    s = 100 * W / W.sum()
    return {"bottom50": s[0], "middle40": s[1], "next9": s[2], "top1": s[3], "top10": s[2] + s[3]}
