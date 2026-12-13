"""Intelligence d'investissement : thèses conditionnelles, jamais de signal d'achat ou de vente.

La « pertinence conditionnelle » d'une thèse = Σ_régime P(régime) × dépendance(régime), sur [-2, 2].
Elle dit dans quel monde la thèse fonctionne, pas s'il faut acheter : la valorisation est affichée à part.
"""
from __future__ import annotations

import yaml

from gfic.config import settings

MODEL_VERSION = "0.1.0"
REQUIRED = {"mechanism", "supporting_indicators", "scenario_dependency", "valuation", "risks", "counterarguments", "confidence"}


def load_theses() -> list[dict]:
    th = yaml.safe_load((settings.research_dir / "theses.yaml").read_text(encoding="utf-8"))
    for t in th:
        missing = REQUIRED - set(t)
        if missing:
            raise ValueError(f"thèse {t.get('id')} incomplète : {missing}")
    return th


def conditional_relevance(thesis: dict, regime_probs: dict[str, float]) -> float:
    dep = thesis["scenario_dependency"]
    return round(sum(regime_probs[r] * dep[r] for r in ("A", "B", "C")), 2)


def views(regime_probs: dict[str, float]) -> list[dict]:
    out = []
    for t in load_theses():
        out.append({**t, "conditional_relevance": conditional_relevance(t, regime_probs),
                    "regime_probs_used": regime_probs, "signal": None})
    return sorted(out, key=lambda x: -x["conditional_relevance"])
