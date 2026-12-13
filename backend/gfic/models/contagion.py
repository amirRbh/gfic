"""M5 — Contagion financière en réseau.

Nœuds = institutions ou systèmes bancaires nationaux ; arêtes = expositions (créances BIS en production).
Mécanismes : apurement d'Eisenberg-Noe (2001), ventes forcées sur un actif commun (Cifuentes, Ferrucci & Shin
2005), retrait de financement sous un seuil de capital, et DebtRank (Battiston et al. 2012).
"""
from __future__ import annotations

import networkx as nx
import numpy as np

MODEL_VERSION = "0.1.0"


def eisenberg_noe(L: np.ndarray, external_assets: np.ndarray, tol: float = 1e-10, max_iter: int = 10_000) -> np.ndarray:
    """L[i, j] = montant dû par i à j. Renvoie le vecteur de paiements d'apurement p (≤ passif total)."""
    p_bar = L.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        Pi = np.where(p_bar[:, None] > 0, L / p_bar[:, None], 0.0)
    p = p_bar.copy()
    for _ in range(max_iter):
        new = np.minimum(p_bar, np.maximum(0, external_assets + Pi.T @ p))
        if np.max(np.abs(new - p)) < tol:
            return new
        p = new
    return p


def simulate_shock(L: np.ndarray, external_assets: np.ndarray, capital: np.ndarray, shock: np.ndarray,
                   common_asset_holdings: np.ndarray | None = None, price_impact: float = 0.0,
                   funding_run_threshold: float = 0.0, funding_run_share: float = 0.0, rounds: int = 10) -> dict:
    """Choc sur les actifs externes, puis tours de contagion (crédit, ventes forcées, retraits de financement)."""
    n = len(capital)
    ext = np.maximum(external_assets - shock, 0)
    price = 1.0
    hold = np.zeros(n) if common_asset_holdings is None else common_asset_holdings.astype(float).copy()
    history = []
    for k in range(rounds):
        p = eisenberg_noe(L, ext + hold * price)
        received = (L / np.where(L.sum(1, keepdims=True) > 0, L.sum(1, keepdims=True), 1)).T @ p
        due_in = L.sum(axis=0)
        credit_loss = due_in - received
        asset_loss = external_assets - ext + common_asset_holdings_loss(common_asset_holdings, price)
        equity = capital - credit_loss - asset_loss
        defaulted = equity <= 0
        stressed = equity < funding_run_threshold * capital
        history.append({"round": k, "defaults": int(defaulted.sum()), "price": round(price, 4),
                        "system_capital_loss": float((capital - np.maximum(equity, 0)).sum())})
        # ventes forcées : les nœuds en stress vendent leur actif commun
        sold = hold * stressed
        if price_impact and sold.sum() > 0:
            price = max(0.0, price * np.exp(-price_impact * sold.sum()))
            hold = hold - sold
        if funding_run_share and stressed.any():
            ext = ext - funding_run_share * ext * stressed
        if k and history[-1]["defaults"] == history[-2]["defaults"] and abs(history[-1]["price"] - history[-2]["price"]) < 1e-9:
            break
    return {"equity": equity, "defaulted": defaulted, "history": history, "payments": p}


def common_asset_holdings_loss(holdings, price):
    return 0.0 if holdings is None else holdings * (1 - price)


def debt_rank(exposures: np.ndarray, capital: np.ndarray, initial_distress: np.ndarray, max_iter: int = 100) -> dict:
    """exposures[i, j] = exposition de i sur j. Renvoie la détresse finale par nœud et le DebtRank du choc."""
    W = np.minimum(1, exposures / capital[:, None]).T  # impact de la détresse de j sur i
    h = initial_distress.astype(float).copy()
    state = np.where(h > 0, 1, 0)  # 0 indemne, 1 en détresse active, 2 inactif
    for _ in range(max_iter):
        active = state == 1
        if not active.any():
            break
        h_new = np.minimum(1, h + (W[:, active] @ h[active]))
        state = np.where(active, 2, np.where((h_new > 0) & (state == 0), 1, state))
        h = h_new
    v = capital / capital.sum()
    return {"distress": h, "debt_rank": float(v @ h - v @ initial_distress)}


def to_graph(L: np.ndarray, labels: list[str]) -> nx.DiGraph:
    G = nx.DiGraph()
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            if L[i, j] > 0:
                G.add_edge(a, b, weight=float(L[i, j]))
    return G
