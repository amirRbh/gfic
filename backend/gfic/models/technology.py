"""M4 — Productivité technologique : trois trajectoires d'adoption de l'IA.

Exposition ≠ destruction : l'emploi supprimé = exposition × adoption × taux de déplacement,
puis partiellement réabsorbé chaque année (création de nouvelles tâches, Acemoglu & Restrepo 2019).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

MODEL_VERSION = "0.1.0"


@dataclass(frozen=True)
class Pathway:
    ceiling: float
    k: float
    t0: float
    tfp_gain_full: float           # points de PGF par an à adoption complète
    labor_share_elasticity: float  # baisse de la part du travail (points de fraction) par unité d'adoption
    displacement: float            # part de l'emploi exposé supprimée à adoption complète
    reabsorption: float            # part du chômage technologique réabsorbée chaque année
    rent_to_top1: float            # part des rentes de l'IA captée par le top 1 %
    label: str = ""

    def adoption(self, year) -> np.ndarray:
        return self.ceiling / (1 + np.exp(-self.k * (np.asarray(year, float) - self.t0)))


def simulate_pathway(p: Pathway, years: np.ndarray, exposure: float = 0.40, labor_share0: float = 0.53,
                     base_tfp: float = 0.6) -> dict[str, np.ndarray]:
    """Trajectoires déterministes d'une voie technologique (utile pour la comparaison A/B/C).
    exposure : part de l'emploi exposée (≈ 40 % au niveau mondial, Cazzaniga et al. FMI 2024).
    labor_share0 : part du travail initiale (OIT ≈ 0,52-0,53, à remplacer par la série ingérée)."""
    a = p.adoption(years)
    tfp = base_tfp + p.tfp_gain_full * a
    labor_share = labor_share0 - p.labor_share_elasticity * a
    tech_unemp = np.zeros_like(a)
    for i in range(len(a)):
        new = exposure * p.displacement * max(0.0, a[i] - (a[i - 1] if i else 0.0)) * 100
        prev = tech_unemp[i - 1] if i else 0.0
        tech_unemp[i] = prev * (1 - p.reabsorption) + new
    profit_share = 1 - labor_share
    # Recettes fiscales : les impôts sur le travail (≈ 2/3 des recettes dans l'OCDE) suivent la part du travail
    fiscal_revenue_index = 100 * (2 / 3 * labor_share / labor_share0 + 1 / 3 * profit_share / (1 - labor_share0))
    return dict(adoption=a, tfp_growth=tfp, labor_share=labor_share, tech_unemployment_pp=tech_unemp,
                profit_share=profit_share, fiscal_revenue_index=fiscal_revenue_index)
