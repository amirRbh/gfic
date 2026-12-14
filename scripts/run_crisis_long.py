"""Probabilité de crise bancaire à 24 mois selon l'histoire longue (M1-L v0.1) : croissance du crédit sur 5 ans + pente des taux.

Pourquoi un second modèle : le modèle publié (M1, écart de crédit de la BIS) n'est testé que sur 1995-2023, où presque toutes les
crises datent de 2007-2008. La base Macrohistory (Jordà-Schularick-Taylor R6, 18 pays avancés, 1870-2020) contient 88 débuts de
crise, dont 25 après 1950 : de quoi tester bien plus de situations.

Données (cache dans data/raw/, hors dépôt) :
  * JST Macrohistory R6 : crédit bancaire au secteur privé / PIB (tloans/gdp), taux long et taux court, crises (crisisJST) ;
  * pour aujourd'hui : crédit au secteur privé non financier / PIB de la BIS (WS_TC, data/raw/bis/credit_ratio.csv), taux longs
    (IRLTLT01) et taux à 3 mois (IR3TIB01) de l'OCDE via FRED ;
  * débuts de crise de Laeven & Valencia (2026) pour le test sur les pays modernes.
Variables, connues en fin d'année T :
  * credit_g5 : variation du crédit / PIB sur 5 ans, en points (BIS : T2 de T moins T2 de T-5) ;
  * pente : taux long moins taux court, en points (moyenne des 12 mois de juillet T-1 à juin T pour la BIS).
Cible : début de crise en T+1 ou T+2 ; années de crise et les 2 suivantes exclues ; années de guerre exclues (1914-1918, 1939-1949).
Tests :
  1. walk-forward 1950-2018 sur JST (entraînement sur les années t avec t + 2 ≤ T), cinq modèles dont l'écart de crédit calculé à
     la manière de la BIS (filtre HP à sens unique, lambda annuel 1 562,5) ;
  2. test externe 1995-2023 sur les pays de la BIS : modèle appris sur JST seul, comparé au modèle publié (M1).
Niveau : les coefficients viennent de JST ; la constante est décalée une fois pour que la probabilité moyenne sur le panel BIS
1980-2023 égale la fréquence des débuts de crise de Laeven & Valencia (choix du niveau fait sur toute la période : à signaler).
Pays sans taux de l'OCDE : modèle au crédit seul, appris et recalé de la même façon.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_crisis_proba as M  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "outputs"
INV = {v: k for k, v in M.ISO.items()}
F2, F1 = ["credit_g5", "pente"], ["credit_g5"]


def hp_cycle(y: np.ndarray, lamb: float) -> np.ndarray:
    n = len(y)
    k = np.zeros((n - 2, n))
    for i in range(n - 2):
        k[i, i:i + 3] = [1, -2, 1]
    return y - np.linalg.solve(np.eye(n) + lamb * k.T @ k, y)


def load_jst() -> pd.DataFrame:
    d = pd.read_stata(RAW / "jst" / "JSTdatasetR6.dta").sort_values(["iso", "year"])
    g = d.groupby("iso")
    d["credit"] = d.tloans / d.gdp * 100
    d["credit_g5"] = d.credit - g.credit.shift(5)
    d["pente"] = d.ltrate - d.stir
    gaps = []
    for c, s in d.groupby("iso"):
        v = s.set_index("year").credit.dropna()
        gaps += [{"iso": c, "year": yr, "credit_gap": float(hp_cycle(v.iloc[:i + 1].values, 1562.5)[-1])}
                 for i, yr in enumerate(v.index) if i >= 10]
    d = d.merge(pd.DataFrame(gaps), on=["iso", "year"], how="left")
    st = {(r.iso, r.year) for r in d[d.crisisJST == 1].itertuples()}
    d["y"] = [int((c, t + 1) in st or (c, t + 2) in st) for c, t in zip(d.iso, d.year)]
    d["excl"] = [any((c, t - k) in st for k in (0, 1, 2)) for c, t in zip(d.iso, d.year)]
    war = d.year.between(1914, 1918) | d.year.between(1939, 1949)
    d = d[~war & ~d.excl & (d.year <= 2018)].drop(columns=["country"]).rename(columns={"iso": "country"})
    return d[["country", "year", "credit_g5", "pente", "credit_gap", "y"]]


def fred(series: str) -> pd.DataFrame | None:
    p = RAW / "fred" / f"{series}.csv"
    if not p.exists():
        try:
            urllib.request.urlretrieve(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}", p)
        except Exception:
            return None
    if not p.read_text(errors="ignore").startswith("observation_date"):
        p.unlink()
        return None
    s = pd.read_csv(p)
    s.columns = ["date", "v"]
    s["date"] = pd.to_datetime(s.date)
    s["v"] = pd.to_numeric(s.v, errors="coerce")
    return s.dropna()


def load_modern() -> tuple[pd.DataFrame, dict]:
    cr = pd.read_csv(RAW / "bis" / "credit_ratio.csv")
    cr = cr[cr.BORROWERS_CTY.isin(M.ISO)]
    cr = pd.DataFrame({"country": cr.BORROWERS_CTY.map(M.ISO), "per": cr.TIME_PERIOD, "credit": cr.OBS_VALUE})
    cr["year"], cr["q"] = cr.per.str[:4].astype(int), cr.per.str[-1].astype(int)
    q2 = cr[cr.q == 2].sort_values(["country", "year"])
    q2["credit_g5"] = q2.credit - q2.groupby("country").credit.shift(5)
    rows, now = [], {}
    for iso, c in INV.items():
        last = cr[cr.country == iso].sort_values("per").tail(21)
        if len(last) == 21:                                  # aujourd'hui : dernier trimestre publié moins 5 ans plus tôt
            now.setdefault(iso, {}).update({"credit_g5": float(last.credit.iloc[-1] - last.credit.iloc[0]),
                                            "periode_credit": last.per.iloc[-1].replace("-Q", "-T"), "credit_pib": float(last.credit.iloc[-1])})
        lt, st = fred(f"IRLTLT01{c}M156N"), fred(f"IR3TIB01{c}M156N")
        if lt is None or st is None:
            continue
        m = lt.merge(st, on="date", suffixes=("_l", "_s"))
        m["sl"] = m.v_l - m.v_s
        m["yr"] = np.where(m.date.dt.month >= 7, m.date.dt.year + 1, m.date.dt.year)
        a = m.groupby("yr").agg(pente=("sl", "mean"), n=("sl", "size")).reset_index()
        rows += [{"country": iso, "year": int(r.yr), "pente": float(r.pente)} for r in a[a.n >= 9].itertuples()]
        tail = m.sort_values("date").tail(12)
        if len(tail) >= 9 and (m.date.max() - tail.date.min()).days < 500:
            now.setdefault(iso, {}).update({"pente": float(tail.sl.mean()), "taux_long": float(tail.v_l.iloc[-1]),
                                            "taux_court": float(tail.v_s.iloc[-1]), "mois_taux": tail.date.max().strftime("%Y-%m")})
    feat, _ = M.build_features()
    bis = feat.merge(q2[["country", "year", "credit_g5"]], on=["country", "year"], how="left") \
              .merge(pd.DataFrame(rows), on=["country", "year"], how="left")
    return M.build_target(bis), now


class Logit:
    def __init__(self, tr: pd.DataFrame, f: list[str]):
        x = tr[f].values
        self.f, self.mu, self.sd = f, x.mean(0), x.std(0) + 1e-9
        self.m = LogisticRegression(C=1.0, max_iter=2000).fit((x - self.mu) / self.sd, tr.y.values)
        self.shift = 0.0

    def z(self, d: pd.DataFrame) -> np.ndarray:
        return self.m.decision_function((d[self.f].values - self.mu) / self.sd) + self.shift

    def p(self, d: pd.DataFrame) -> np.ndarray:
        return 1 / (1 + np.exp(-self.z(d)))

    def recale(self, cal: pd.DataFrame) -> "Logit":
        z0 = self.z(cal)
        self.shift += brentq(lambda a: (1 / (1 + np.exp(-(z0 + a)))).mean() - cal.y.mean(), -20, 20)
        return self


def wf_jst(j: pd.DataFrame, f: list[str]) -> pd.DataFrame:
    out = []
    for t in range(1950, 2019):
        tr, te = j[j.year + 2 <= t], j[j.year == t]
        if te.empty:
            continue
        p = np.full(len(te), tr.y.mean()) if not f else Logit(tr, f).p(te)
        out.append(te[["country", "year", "y"]].assign(p=p))
    return pd.concat(out)


def score(p: pd.DataFrame, naive: pd.DataFrame) -> dict:
    q = p.merge(naive[["country", "year", "p"]], on=["country", "year"], suffixes=("", "_n"))
    ex = ~q.year.between(2006, 2008)
    return {"auc": round(float(roc_auc_score(q.y, q.p)), 3),
            "gain_brier_pct": round(float((1 - brier_score_loss(q.y, q.p) / brier_score_loss(q.y, q.p_n)) * 100), 1),
            "auc_hors_2006_2008": round(float(roc_auc_score(q.y[ex], q.p[ex])), 3) if q.y[ex].sum() > 0 else None,
            "auc_avant_2000": round(float(roc_auc_score(q.y[q.year < 2000], q.p[q.year < 2000])), 3) if q.y[q.year < 2000].sum() > 0 else None,
            "observations": int(len(q)), "annees_avant_crise": int(q.y.sum())}


def main():
    jst = load_jst()
    bis, now = load_modern()
    tests = []
    # 1. Histoire longue : cinq modèles sur le même échantillon
    j = jst.dropna(subset=["credit_g5", "pente", "credit_gap"])
    nv = wf_jst(j, [])
    lab = {"ecart_credit": "écart de crédit (comme le modèle publié)", "credit_g5": "croissance du crédit sur 5 ans",
           "credit_g5_pente": "croissance du crédit sur 5 ans + pente des taux", "ecart_pente": "écart de crédit + pente des taux",
           "pente": "pente des taux seule"}
    for k, f in {"ecart_credit": ["credit_gap"], "credit_g5": ["credit_g5"], "credit_g5_pente": F2,
                 "ecart_pente": ["credit_gap", "pente"], "pente": ["pente"]}.items():
        tests.append({"test": "histoire_longue", "echantillon": "JST, 18 pays avancés, prévisions 1950-2018", "modele": k,
                      "libelle": lab[k], "retenu": "oui" if k == "credit_g5_pente" else "non"} | score(wf_jst(j, f), nv))
    # 2. Test externe sur les pays de la BIS, 1995-2023 : modèle JST (appris sur t + 2 ≤ T) contre le modèle publié (BIS)
    te_all = bis.dropna(subset=["credit_gap"] + F2)
    res = {"publie": [], "histoire_longue": [], "naif": []}
    for t in range(1995, 2024):
        te = te_all[te_all.year == t]
        if te.empty:
            continue
        trb = bis.dropna(subset=["credit_gap"])[lambda q: q.year + 2 <= t]
        res["naif"].append(te[["country", "year", "y"]].assign(p=trb.y.mean()))
        res["publie"].append(te[["country", "year", "y"]].assign(p=Logit(trb, ["credit_gap"]).p(te)))
        res["histoire_longue"].append(te[["country", "year", "y"]].assign(p=Logit(jst.dropna(subset=F2)[lambda q: q.year + 2 <= t], F2).p(te)))
    res = {k: pd.concat(v) for k, v in res.items()}
    full = Logit(jst.dropna(subset=F2), F2)
    cal = bis.dropna(subset=F2)
    shift = full.recale(cal).shift
    hl = res["histoire_longue"].copy()
    z = np.log(hl.p / (1 - hl.p)) + shift
    hl_cal = hl.assign(p=1 / (1 + np.exp(-z)))
    for k, p, note in (("publie", res["publie"], "modèle publié (écart de crédit), appris sur les pays de la BIS"),
                       ("histoire_longue", res["histoire_longue"], "histoire longue, niveau de JST (non recalé)"),
                       ("histoire_longue_recale", hl_cal, "histoire longue, niveau recalé sur la fréquence moderne (choix fait sur toute la période)")):
        tests.append({"test": "pays_modernes", "echantillon": "BIS, pays avec taux de l'OCDE, prévisions 1995-2023", "modele": k,
                      "libelle": note, "retenu": "oui" if k == "histoire_longue_recale" else "non"} | score(p, res["naif"]))
    # Modèle au crédit seul, pour les pays sans taux
    full1 = Logit(jst.dropna(subset=F1), F1).recale(bis.dropna(subset=F1))
    # Probabilités d'aujourd'hui et intervalle par bootstrap des pays de JST (500 tirages), niveau recalé à chaque tirage
    rows = []
    rng = np.random.default_rng(0)
    cs = jst.country.unique()
    jf, j1 = jst.dropna(subset=F2), jst.dropna(subset=F1)
    boots2, boots1 = [], []
    for _ in range(500):
        pick = rng.choice(cs, size=len(cs), replace=True)
        b2 = pd.concat([jf[jf.country == c] for c in pick]); b1 = pd.concat([j1[j1.country == c] for c in pick])
        if b2.y.sum() >= 5:
            boots2.append(Logit(b2, F2).recale(cal))
        if b1.y.sum() >= 5:
            boots1.append(Logit(b1, F1).recale(bis.dropna(subset=F1)))
    base = float(bis.dropna(subset=["credit_gap"]).y.mean())
    for c, v in sorted(now.items()):
        if v.get("credit_g5") is None:
            continue
        x = pd.DataFrame([v])
        use2 = v.get("pente") is not None
        mdl, bs = (full, boots2) if use2 else (full1, boots1)
        p = float(mdl.p(x)[0])
        bp = np.array([b.p(x)[0] for b in bs])
        rows.append({"country": c, "pays": M.NOMS.get(c, c), "credit_g5": round(v["credit_g5"], 1), "periode_credit": v.get("periode_credit"),
                     "credit_pib": round(v["credit_pib"], 1), "pente": None if not use2 else round(v["pente"], 2),
                     "taux_long": None if not use2 else round(v["taux_long"], 2), "taux_court": None if not use2 else round(v["taux_court"], 2),
                     "mois_taux": v.get("mois_taux") if use2 else None,
                     "variables": "crédit 5 ans + pente des taux" if use2 else "crédit 5 ans seul (pas de taux de l'OCDE)",
                     "proba_longue": round(p, 4), "bas_90": round(float(np.percentile(bp, 5)), 4), "haut_90": round(float(np.percentile(bp, 95)), 4),
                     "frequence_moyenne": round(base, 4), "multiple_moyenne": round(p / base, 2),
                     "pays_avance_jst": "oui" if c in set(jst.country) else "non"})
    rows.sort(key=lambda r: -r["proba_longue"])
    coefs = dict(zip(F2, [round(float(x), 3) for x in full.m.coef_[0] / full.sd]))
    rep = {"meta": {"modele": "M1-L v0.1 — crise bancaire à 24 mois selon l'histoire longue",
                    "variables": "croissance du crédit au secteur privé / PIB sur 5 ans (points) et pente des taux (taux long − taux court, points)",
                    "donnees": "Jordà-Schularick-Taylor Macrohistory R6 (1870-2020, 18 pays) ; BIS WS_TC (crédit / PIB) ; OCDE via FRED "
                               "(IRLTLT01, IR3TIB01) ; Laeven & Valencia (2026)",
                    "coefficients_par_point": coefs, "decalage_niveau": round(float(shift), 3),
                    "frequence_moderne": round(float(cal.y.mean()), 4),
                    "lecture_coefficients": "par point de crédit en plus sur 5 ans, et par point de pente en moins, la cote de crise augmente",
                    "limite": "appris sur 18 pays avancés : appliqué aux pays émergents, c'est une extrapolation ; le niveau est recalé sur "
                              "toute la période moderne ; test moderne dominé par 2007-2008 ; 12 pays sans taux de l'OCDE : crédit seul"},
           "tests": tests, "probabilites": rows}
    (OUT / "crisis_long.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    for t in tests:
        print(t["test"], t["modele"], t["auc"], t["gain_brier_pct"], t["auc_hors_2006_2008"], t["auc_avant_2000"], t["observations"], t["annees_avant_crise"])
    print(coefs, shift)
    for r in rows:
        print(r["country"], r["credit_g5"], r["pente"], r["proba_longue"], r["bas_90"], r["haut_90"], r["variables"][:12])


if __name__ == "__main__":
    main()
