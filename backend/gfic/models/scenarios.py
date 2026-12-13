"""M7 — Moteur de scénarios 2027-2056 : régimes de Markov + dynamiques macro + crises + queues de risque.

Chaque trajectoire simulée suit une chaîne de Markov annuelle sur trois régimes (A, B, C). Dans chaque
régime, les paramètres du registre d'hypothèses (research/assumptions.yaml) pilotent :
  - la croissance potentielle  = population active + capital + PGF (hors IA + IA) + rattrapage ;
  - l'inflation (AR(1) vers la cible du régime), le taux réel (AR(1) + prime de dette) ;
  - la dette publique par l'identité de la dette (models/debt.py, forme vectorisée) ;
  - le crédit privé (cycle vers la cible du régime), les crises systémiques (probabilité endogène) ;
  - l'adoption technologique et la part du travail (models/technology.py) ;
  - la distribution de la richesse (models/wealth.py) ; les parts régionales du PIB.
Modes : `pure` (régime fixé, sans transition) pour lire chaque scénario, `markov` (départ selon les poids,
transitions autorisées) pour la distribution d'ensemble.
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass

import numpy as np
import yaml

from gfic.config import settings
from gfic.models import wealth as wm
from gfic.models.technology import Pathway

MODEL_VERSION = "0.1.0"
REG = ("A", "B", "C")
REGIONS = ("USA", "CHN", "EU", "IND", "RDM")
CHECKPOINTS = (2030, 2035, 2040, 2045, 2050, 2056)
VARIABLES = {
    "growth": ("Croissance du PIB mondial réel", "% a/a"),
    "gdp_index": ("PIB mondial réel", "indice 2026 = 100"),
    "gdp_pc_index": ("PIB mondial réel par habitant", "indice 2026 = 100"),
    "inflation": ("Inflation mondiale", "% a/a"),
    "real_rate": ("Taux d'intérêt réel de long terme", "%"),
    "public_debt": ("Dette publique mondiale", "% PIB"),
    "private_debt": ("Dette privée non financière mondiale", "% PIB"),
    "tfp": ("Croissance de la PGF", "% a/a"),
    "ai_adoption": ("Adoption de l'IA", "fraction 0-1"),
    "labor_share": ("Part du travail dans le revenu", "fraction"),
    "tech_unemployment": ("Chômage technologique additionnel", "points de %"),
    "energy_price": ("Prix réel du pétrole", "USD 2026/baril"),
    "wealth_top1": ("Part de la richesse du top 1 %", "%"),
    "wealth_top10": ("Part de la richesse du top 10 %", "%"),
    "wealth_bottom50": ("Part de la richesse des 50 % du bas", "%"),
    "systemic_crisis": ("Crise systémique mondiale dans l'année", "probabilité"),
    "crisis_cum": ("Au moins une crise systémique depuis 2027", "probabilité"),
    "share_USA": ("Part des États-Unis dans le PIB mondial (PPA)", "%"),
    "share_CHN": ("Part de la Chine dans le PIB mondial (PPA)", "%"),
    "share_EU": ("Part de l'UE dans le PIB mondial (PPA)", "%"),
    "share_IND": ("Part de l'Inde dans le PIB mondial (PPA)", "%"),
}


def load_inputs(research_dir: pathlib.Path | None = None) -> tuple[dict, dict]:
    rd = research_dir or settings.research_dir
    assumptions = yaml.safe_load((rd / "assumptions.yaml").read_text(encoding="utf-8"))
    seeds = {s["id"]: s for s in yaml.safe_load((rd / "seeds" / "observations_2026.yaml").read_text(encoding="utf-8"))}
    return assumptions, seeds


def _seed(seeds, key):
    return float(seeds[key]["value"])


@dataclass
class Result:
    years: np.ndarray
    paths: dict[str, np.ndarray]           # variable -> (n_sims, T)
    regime: np.ndarray                     # (n_sims, T) codes 0/1/2
    events: dict[str, np.ndarray]          # id -> (n_sims, T) booléens

    def quantiles(self, q=(10, 50, 90)) -> dict[str, dict[str, list[float]]]:
        out = {}
        for k, v in self.paths.items():
            if k in ("systemic_crisis", "crisis_cum"):
                out[k] = {"mean": v.mean(axis=0).round(4).tolist()}
            else:
                qs = np.percentile(v, q, axis=0)
                out[k] = {f"p{qq}": qs[i].round(3).tolist() for i, qq in enumerate(q)}
        return out


def simulate(mode: str = "markov", start_regime: str | None = None, n_sims: int = 5000, seed: int = 2026,
             assumptions: dict | None = None, seeds: dict | None = None, overrides: dict | None = None) -> Result:
    A, S = (assumptions, seeds) if assumptions else load_inputs()
    if overrides:  # analyse de sensibilité : {"B.real_rate": 2.0, ...}
        A = json.loads(json.dumps(A))
        for path, val in overrides.items():
            node = A["regimes"] if path.split(".")[0] in REG else A
            keys = path.split(".")
            for k in keys[:-1]:
                node = node[k]
            node[keys[-1]] = val
    rng = np.random.default_rng(seed)
    y0, y1 = A["start_year"], A["end_year"]
    years = np.arange(y0, y1 + 1)
    T, N = len(years), n_sims
    R = {r: A["regimes"][r] for r in REG}
    P = {k: Pathway(**{kk: vv for kk, vv in v.items()}) for k, v in A["tech_pathways"].items() if k in REG}
    wp = wm.WealthParams.from_registry(A["wealth_model"])
    crisis = A["crisis_model"]

    # --- conditions initiales (observées) -------------------------------------------------------------
    d_pub = np.full(N, _seed(S, "global_gov_debt_gdp"))
    d_priv = np.full(N, _seed(S, "imf_global_private_debt_gdp_2024"))
    infl = np.full(N, _seed(S, "world_inflation_2026"))
    energy = np.full(N, _seed(S, "oil_price_2026_avg"))
    r_eff = np.full(N, float(A["initial_conditions"]["effective_interest_rate_public"]["value"]))
    real_rate = np.full(N, 1.5)
    ws = {"top1": _seed(S, "global_wealth_share_top1"), "top10": _seed(S, "global_wealth_share_top10"),
          "middle40": _seed(S, "global_wealth_share_middle40"), "bottom50": _seed(S, "global_wealth_share_bottom50")}
    W = np.tile(wm.initial_wealth(ws, wp.wealth_income_ratio), (N, 1))
    known = np.array([_seed(S, f"gdp_share_ppp_{c.lower()}") for c in ("usa", "chn", "eu", "ind")])
    shares = np.tile(np.r_[known, 100 - known.sum()], (N, 1))
    labor_share0 = 0.53
    gdp_idx = np.full(N, 100.0)
    pop_idx = np.full(N, 100.0)
    adoption_prev = np.zeros(N)
    tech_unemp = np.zeros(N)
    had_crisis = np.zeros(N, bool)

    # --- régime initial --------------------------------------------------------------------------------
    w0 = np.array([A["scenario_weights"][r] for r in REG])
    if mode == "pure":
        reg = np.full(N, REG.index(start_regime))
    elif start_regime:
        reg = np.full(N, REG.index(start_regime))
    else:
        reg = rng.choice(3, size=N, p=w0 / w0.sum())
    TM = np.array([[A["transition_matrix"][a][b] for b in REG] for a in REG])

    out = {k: np.zeros((N, T)) for k in VARIABLES}
    regimes = np.zeros((N, T), int)
    events = {t["id"]: np.zeros((N, T), bool) for t in A["tail_risks"]} | {"systemic_crisis": np.zeros((N, T), bool),
                                                                    "debt_resolution": np.zeros((N, T), bool)}

    def par(name):  # paramètre du régime courant de chaque trajectoire
        return np.array([R[REG[i]][name] for i in range(3)], float)[reg]

    def interp(name, frac):
        lo = np.array([R[REG[i]][name][0] for i in range(3)])[reg]
        hi = np.array([R[REG[i]][name][1] for i in range(3)])[reg]
        return lo + (hi - lo) * frac

    for t, year in enumerate(years):
        if t > 0 and mode == "markov":
            u = rng.random(N)
            cum = TM[reg].cumsum(axis=1)
            reg = (u[:, None] > cum).sum(axis=1)
        regimes[:, t] = reg
        frac = t / max(T - 1, 1)

        # Technologie : l'adoption ne recule pas quand le régime change
        ceil = np.array([P[r].ceiling for r in REG])[reg]
        k = np.array([P[r].k for r in REG])[reg]
        t0 = np.array([P[r].t0 for r in REG])[reg]
        adoption = np.maximum(adoption_prev, ceil / (1 + np.exp(-k * (year - t0))))
        d_adopt = adoption - adoption_prev
        tfp_gain = np.array([P[r].tfp_gain_full for r in REG])[reg]
        tfp = par("tfp_base") + tfp_gain * adoption
        lse = np.array([P[r].labor_share_elasticity for r in REG])[reg]
        labor_share = labor_share0 - lse * adoption
        disp = np.array([P[r].displacement for r in REG])[reg]
        reab = np.array([P[r].reabsorption for r in REG])[reg]
        tu_prev = tech_unemp
        tech_unemp = tech_unemp * (1 - reab) + 0.40 * disp * d_adopt * 100   # 0,40 = exposition (Cazzaniga et al. 2024)

        # Croissance
        lab = interp("labor_growth", frac)
        conv = interp("convergence_bonus", frac)
        potential = lab + par("capital_contrib") + tfp + conv - 0.5 * (tech_unemp - tu_prev)   # loi d'Okun : effet sur la variation
        if t == 0:  # point d'ancrage commun : projection FMI 2027
            anchor = _seed(S, "world_gdp_growth_2027")
            potential = 0.5 * potential + 0.5 * anchor
        growth = potential + rng.normal(0, 1, N) * par("growth_sigma")

        # Crise systémique endogène
        p_c = crisis["base_systemic_prob"] * par("crisis_multiplier")
        p_c = p_c * (1 + crisis["debt_sensitivity"] * np.clip(d_pub - 100, 0, crisis["debt_effect_cap"]))
        p_c = p_c * (1 + crisis["credit_sensitivity"] * np.maximum(0, d_priv - par("private_credit_target")))
        p_c = np.clip(p_c, 0, 0.5)
        sys_c = rng.random(N) < p_c
        events["systemic_crisis"][:, t] = sys_c
        growth = growth + sys_c * rng.uniform(*crisis["growth_hit"], N)
        sfa = sys_c * rng.uniform(*crisis["public_debt_jump"], N)
        d_priv = d_priv - sys_c * rng.uniform(*crisis["private_deleveraging"], N)

        # Queues de risque
        infl_shock, energy_shock, rate_shock = np.zeros(N), np.zeros(N), np.zeros(N)
        for tr in A["tail_risks"]:
            if year < tr.get("start_year", 0):
                continue
            pr = np.array([tr["prob"][r] for r in REG])[reg]
            pr = pr * (1 + tr.get("growth_of_prob", 0)) ** t
            hit = rng.random(N) < pr
            events[tr["id"]][:, t] = hit
            e = tr["effects"]
            growth = growth + hit * e.get("growth", 0)
            sfa = sfa + hit * e.get("public_debt", 0)
            infl_shock += hit * e.get("inflation", 0)
            energy_shock += hit * e.get("energy", 0)
            rate_shock += hit * e.get("real_rate", 0)

        # Résolution de dette (restructuration / inflation) au-delà du seuil
        dr = crisis["debt_resolution"]
        resolve = (d_pub > dr["threshold"]) & (rng.random(N) < dr["annual_prob"])
        events["debt_resolution"][:, t] = resolve
        sfa = sfa - resolve * rng.uniform(*dr["haircut"], N)
        growth = growth + resolve * dr["growth_hit"]
        infl_shock += resolve * dr["inflation_shock"]

        # Prix, taux
        infl = infl + 0.35 * (par("inflation_target") - infl) + rng.normal(0, 0.5, N) + infl_shock
        if t == 0:
            infl = 0.5 * infl + 0.5 * _seed(S, "world_inflation_2027")
        premium = np.minimum(crisis["sovereign_premium_per_point"] * np.maximum(0, d_pub - 100),
                             crisis["sovereign_premium_cap"])
        real_rate = real_rate + 0.3 * (par("real_rate") + premium - real_rate) + rng.normal(0, 0.3, N) + rate_shock
        energy = np.maximum(20, energy + 0.25 * (par("energy_price") - energy) + rng.normal(0, 8, N) + energy_shock)

        # Dette publique (identité, forme vectorisée de models/debt.project)
        # La dette est concentrée dans les économies avancées : on utilise une inflation pondérée par la dette
        infl_debt = infl - A["initial_conditions"]["debt_weighted_inflation_gap"]["value"]
        g_nom = ((1 + growth / 100) * (1 + infl_debt / 100) - 1) * 100
        mkt = real_rate + infl_debt
        r_eff = r_eff + (mkt - r_eff) / 7.0
        pb = par("primary_balance") + par("fiscal_reaction") * (d_pub - _seed(S, "global_gov_debt_gdp"))
        d_pub = (1 + r_eff / 100) / (1 + g_nom / 100) * d_pub - pb + sfa
        # Crédit privé : cycle vers la cible, accélère avec la croissance
        d_priv = d_priv + 0.15 * (par("private_credit_target") - d_priv) + 0.4 * (growth - potential) + rng.normal(0, 1.0, N)

        # Richesse
        rent_t1 = np.array([P[r].rent_to_top1 for r in REG])[reg]
        ai_rent = 4.0 * lse * adoption  # surcroît de rendement du capital lié à la hausse de la part des profits
        tax = par("wealth_tax_top1")
        for i in range(N):  # boucle courte (4 groupes) ; vectoriser si N > 20 000
            W[i] = wm.step(W[i], wp, r_mean=real_rate[i], g=growth[i], labor_share=labor_share[i],
                           ai_rent=ai_rent[i], rent_to_top1=rent_t1[i], wealth_tax_top1=tax[i])
        tot = W.sum(axis=1)

        # Régions : différentiel de croissance par rapport au monde
        diff = np.stack([np.array([R[REG[i]]["regional_growth_diff"].get(c, 0) for i in range(3)])[reg]
                         for c in REGIONS[:4]], axis=1)
        known_g = growth[:, None] + diff
        shares[:, :4] = shares[:, :4] * (1 + known_g / 100) / (1 + growth[:, None] / 100)
        shares[:, 4] = 100 - shares[:, :4].sum(axis=1)

        gdp_idx = gdp_idx * (1 + growth / 100)
        pop_idx = pop_idx * (1 + (0.8 - 0.6 * frac) / 100)  # ONU WPP 2024, variante moyenne (ordre de grandeur)
        had_crisis |= sys_c
        adoption_prev = adoption

        for name, val in {"growth": growth, "gdp_index": gdp_idx, "gdp_pc_index": 100 * gdp_idx / pop_idx,
                          "inflation": infl, "real_rate": real_rate, "public_debt": d_pub, "private_debt": d_priv,
                          "tfp": tfp, "ai_adoption": adoption, "labor_share": labor_share,
                          "tech_unemployment": tech_unemp, "energy_price": energy,
                          "wealth_top1": 100 * W[:, 3] / tot, "wealth_top10": 100 * (W[:, 2] + W[:, 3]) / tot,
                          "wealth_bottom50": 100 * W[:, 0] / tot, "systemic_crisis": sys_c.astype(float),
                          "crisis_cum": had_crisis.astype(float), "share_USA": shares[:, 0], "share_CHN": shares[:, 1],
                          "share_EU": shares[:, 2], "share_IND": shares[:, 3]}.items():
            out[name][:, t] = val
    return Result(years, out, regimes, events)


def sensitivity(base_regime: str = "B", target: str = "public_debt", year: int = 2056, n_sims: int = 1500,
                deltas: dict | None = None) -> list[dict]:
    """Tornado : effet sur la médiane de `target` en `year` d'une variation de chaque hypothèse."""
    deltas = deltas or {"real_rate": 1.0, "primary_balance": 1.0, "tfp_base": 0.3, "inflation_target": 1.0,
                        "crisis_multiplier": 0.5, "capital_contrib": 0.3}
    A, S = load_inputs()
    base = simulate("pure", base_regime, n_sims, assumptions=A, seeds=S)
    ti = int(np.where(base.years == year)[0][0])
    b = float(np.median(base.paths[target][:, ti]))
    rows = []
    for p, dlt in deltas.items():
        v0 = A["regimes"][base_regime][p]
        lo = simulate("pure", base_regime, n_sims, assumptions=A, seeds=S, overrides={f"{base_regime}.{p}": v0 - dlt})
        hi = simulate("pure", base_regime, n_sims, assumptions=A, seeds=S, overrides={f"{base_regime}.{p}": v0 + dlt})
        rows.append({"parameter": p, "base_value": v0, "delta": dlt, "base": round(b, 2),
                     "low": round(float(np.median(lo.paths[target][:, ti])), 2),
                     "high": round(float(np.median(hi.paths[target][:, ti])), 2)})
    return sorted(rows, key=lambda r: -abs(r["high"] - r["low"]))


def stationary_distribution(assumptions: dict | None = None) -> dict[str, float]:
    A = assumptions or load_inputs()[0]
    TM = np.array([[A["transition_matrix"][a][b] for b in REG] for a in REG])
    vals, vecs = np.linalg.eig(TM.T)
    v = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    v = v / v.sum()
    return {r: round(float(x), 4) for r, x in zip(REG, v)}
