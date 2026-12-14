"""Probabilité d'un krach boursier dans les 24 mois, par marché (M10 v0.1).

Krach : à un moment des 24 mois qui suivent, le prix réel de l'indice actions est au moins 25 % sous son niveau de départ.
Bien plus fréquent qu'une crise bancaire (environ un pays-année sur cinq) : le modèle se teste sur des centaines d'événements.

Données (cache dans data/raw/, hors dépôt) : indices de prix OCDE via FRED (SPASTT01, mensuels, 35 marchés), prix à la
consommation de la BIS, écart de crédit de la BIS ; mêmes séries que le modèle d'opportunités (M8).
Signaux, en fin d'année T (aucune information postérieure) :
  * valo : écart du prix réel à sa moyenne des 10 années précédentes (%) ;
  * valo_mondiale : médiane de valo sur tous les marchés publiés cette année-là (cherté du monde) ;
  * tendance : variation du prix réel sur 12 mois (%) ; volatilité : écart-type annualisé des rendements mensuels sur 12 mois ;
  * repli : distance au plus haut de 5 ans (%) ; credit_gap : écart de crédit de la BIS (T2).
Test : walk-forward 1985-2023 (pour prévoir en T, entraînement sur les années t avec t + 2 ≤ T), logit sur variables
standardisées, comparé à la fréquence passée (naïf) ; on retient le plus grand gain de score de Brier parmi les modèles dont l'AUC
hors 2007-2008 reste au-dessus de 0,6, à nombre de variables le plus petit en cas d'égalité à 1 point près.
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_opportunities as O  # noqa: E402

OUT = ROOT / "data" / "outputs"
SEUIL, MOIS = -25, 24
LAB = {"naif": "fréquence passée", "valo": "cherté du marché", "valo_mondiale": "cherté du marché + cherté mondiale",
       "valo_mondiale_credit": "cherté du marché + cherté mondiale + écart de crédit", "valo_tendance": "cherté + tendance 12 mois",
       "valo_volatilite": "cherté + volatilité", "tendance": "tendance 12 mois seule", "volatilite": "volatilité seule", "repli": "repli depuis le plus haut"}
MODELS = {"naif": [], "valo": ["valo"], "valo_mondiale": ["valo", "valo_mondiale"], "valo_mondiale_credit": ["valo", "valo_mondiale", "credit_gap"],
          "valo_tendance": ["valo", "tendance"], "valo_volatilite": ["valo", "volatilite"], "tendance": ["tendance"], "volatilite": ["volatilite"],
          "repli": ["repli"]}


def monthly() -> pd.DataFrame:
    px = O.load_prices().sort_values(["country", "date"])
    g = px.groupby("country")
    px["ret"] = g.lr.diff()
    px["tendance"] = (np.exp(px.lr - g.lr.shift(12)) - 1) * 100
    px["volatilite"] = g.ret.transform(lambda s: s.rolling(12, min_periods=10).std()) * np.sqrt(12) * 100

    def fwdmin(s: pd.Series) -> pd.Series:
        a, out = s.values, np.full(len(s), np.nan)
        for i in range(len(a) - MOIS):
            out[i] = a[i + 1:i + MOIS + 1].min()
        return pd.Series(out, index=s.index)
    px["min24"] = g.lr.transform(fwdmin)
    px["baisse_max_24m"] = (np.exp(px.min24 - px.lr) - 1) * 100
    return px


def yearly(px: pd.DataFrame) -> pd.DataFrame:
    d = px[px.date.dt.month == 12].copy()
    d["year"] = d.date.dt.year
    d["y"] = np.where(d.baisse_max_24m.isna(), np.nan, (d.baisse_max_24m <= SEUIL).astype(float))
    d["valo_mondiale"] = d.groupby("year").valo.transform("median")
    gap = pd.read_csv(O.RAW / "bis" / "credit_gap.csv")
    gap = gap[gap.TIME_PERIOD.str.endswith("Q2") & gap.BORROWERS_CTY.isin(O.ISO)]
    gap = pd.DataFrame({"country": gap.BORROWERS_CTY.map(O.ISO), "year": gap.TIME_PERIOD.str[:4].astype(int), "credit_gap": gap.OBS_VALUE})
    return d.merge(gap, on=["country", "year"], how="left")


class Logit:
    def __init__(self, tr, f):
        x = tr[f].values
        self.f, self.mu, self.sd = f, x.mean(0), x.std(0) + 1e-9
        self.m = LogisticRegression(C=1.0, max_iter=2000).fit((x - self.mu) / self.sd, tr.y.values)

    def p(self, d):
        return self.m.predict_proba((d[self.f].values - self.mu) / self.sd)[:, 1]


def walk(d: pd.DataFrame, f: list[str], first: int = 1985) -> pd.DataFrame:
    out = []
    for t in range(first, int(d.year.max()) + 1):
        tr, te = d[d.year + 2 <= t], d[d.year == t]
        if te.empty:
            continue
        out.append(te[["country", "year", "y"]].assign(p=np.full(len(te), tr.y.mean()) if not f else Logit(tr, f).p(te)))
    return pd.concat(out)


def score(p: pd.DataFrame, nv: pd.DataFrame) -> dict:
    q = p.merge(nv[["country", "year", "p"]], on=["country", "year"], suffixes=("", "_n"))
    ex = ~q.year.between(2007, 2008)
    auc = lambda m: round(float(roc_auc_score(q.y[m], q.p[m])), 3) if q.p[m].nunique() > 1 and 0 < q.y[m].sum() < m.sum() else None
    allm = pd.Series(True, index=q.index)
    return {"auc": auc(allm), "auc_hors_2007_2008": auc(ex), "auc_1985_1999": auc(q.year < 2000), "auc_depuis_2000": auc(q.year >= 2000),
            "gain_brier_pct": round(float((1 - brier_score_loss(q.y, q.p) / brier_score_loss(q.y, q.p_n)) * 100), 1),
            "observations": int(len(q)), "krachs": int(q.y.sum())}


def main():
    px = monthly()
    d = yearly(px)
    hist = d.dropna(subset=["y"])
    common = hist.dropna(subset=["valo", "valo_mondiale", "tendance", "volatilite", "repli", "credit_gap"])
    common = common[np.isfinite(common[["valo", "tendance", "volatilite", "repli"]]).all(1)]
    nv = walk(common, [])
    tests = []
    for k, f in MODELS.items():
        tests.append({"modele": k, "libelle": LAB[k], "variables": ", ".join(f)} | score(walk(common, f), nv))
    ok = [t for t in tests if t["modele"] != "naif" and (t["auc_hors_2007_2008"] or 0) > 0.6 and t["gain_brier_pct"] > 1]
    top = max(t["gain_brier_pct"] for t in ok)
    best = min([t for t in ok if t["gain_brier_pct"] >= top - 1], key=lambda t: len(MODELS[t["modele"]]))
    for t in tests:
        t["retenu"] = "oui" if t["modele"] == best["modele"] else "non"
    f = MODELS[best["modele"]]
    # Calibration hors échantillon du modèle retenu, sur tout l'historique disponible pour ses variables
    full_s = hist.dropna(subset=f)
    pw = walk(full_s, f)
    pw["b"] = pd.qcut(pw.p.rank(method="first"), 5, labels=False)
    calib = [{"quintile": int(k) + 1, "predit": round(float(g.p.mean()), 3), "observe": round(float(g.y.mean()), 3), "n": int(len(g))}
             for k, g in pw.groupby("b")]
    # Aujourd'hui : dernier mois publié de chaque marché
    last = px.sort_values("date").groupby("country").tail(1).copy()
    last["valo_mondiale"] = float(last.valo.median())
    gap = d.sort_values("year").dropna(subset=["credit_gap"]).groupby("country").tail(1)[["country", "credit_gap"]]
    last = last.drop(columns=[c for c in ["credit_gap"] if c in last]).merge(gap, on="country", how="left")
    model = Logit(full_s, f)
    base = float(full_s.y.mean())
    rng = np.random.default_rng(0)
    cs = full_s.country.unique()
    boots = []
    for _ in range(300):
        pick = rng.choice(cs, size=len(cs), replace=True)
        boots.append(Logit(pd.concat([full_s[full_s.country == c] for c in pick]), f))
    rows = []
    for r in last.dropna(subset=f).itertuples():
        x = pd.DataFrame([{k: getattr(r, k) for k in f}])
        p = float(model.p(x)[0]); bp = np.array([b.p(x)[0] for b in boots])
        rows.append({"country": r.country, "pays": O.NOMS.get(r.country, r.country), "mois": r.date.strftime("%Y-%m"),
                     "valo": round(float(r.valo), 1), "valo_mondiale": round(float(r.valo_mondiale), 1),
                     "tendance": None if pd.isna(r.tendance) else round(float(r.tendance), 1),
                     "volatilite": None if pd.isna(r.volatilite) else round(float(r.volatilite), 1),
                     "proba_krach_24m": round(p, 3), "bas_90": round(float(np.percentile(bp, 5)), 3), "haut_90": round(float(np.percentile(bp, 95)), 3),
                     "frequence_moyenne": round(base, 3), "multiple_moyenne": round(p / base, 2)})
    rows.sort(key=lambda r: -r["proba_krach_24m"])
    # Historique : prévision faite à l'époque (walk-forward) et ce qui a suivi, par marché et par année
    hst = pw.merge(hist[["country", "year", "valo", "baisse_max_24m"]], on=["country", "year"])
    histo = [{"country": r.country, "pays": O.NOMS.get(r.country, r.country), "annee": int(r.year), "proba_epoque": round(float(r.p), 3),
              "krach": "oui" if r.y == 1 else "non", "baisse_max_24m": round(float(r.baisse_max_24m), 1), "valo": round(float(r.valo), 1)}
             for r in hst.sort_values(["country", "year"]).itertuples()]
    freq_y = hist.groupby("year").agg(frequence=("y", "mean"), marches=("y", "size")).reset_index()
    annees = [{"annee": int(r.year), "part_marches_en_krach": round(float(r.frequence), 3), "marches": int(r.marches),
               "proba_moyenne_epoque": round(float(pw[pw.year == r.year].p.mean()), 3) if (pw.year == r.year).any() else None}
              for r in freq_y.itertuples() if r.marches >= 5]
    coefs = dict(zip(f, [round(float(x), 4) for x in model.m.coef_[0] / model.sd]))
    rep = {"meta": {"modele": "M10 v0.1 — krach boursier à 24 mois",
                    "definition": f"prix réel de l'indice au moins {abs(SEUIL)} % sous son niveau de départ à un moment des {MOIS} mois suivants",
                    "donnees": "FRED / OECD MEI SPASTT01 (cours), BIS WS_LONG_CPI (prix), BIS WS_CREDIT_GAP",
                    "methode": "walk-forward 1985-2023, logit sur variables standardisées, comparaison sur le même échantillon",
                    "retenu": best["modele"], "variables_retenues": f, "coefficients_par_point": coefs, "frequence_moyenne": round(base, 3),
                    "observations_modele": int(len(full_s)), "marches": int(full_s.country.nunique()),
                    "periode": f"{int(full_s.year.min())}-{int(full_s.year.max())}",
                    "limite": "les krachs arrivent en vagues mondiales : les années ne sont pas indépendantes, l'échantillon utile est plus petit "
                              "qu'il n'y paraît ; prix sans dividendes ; indices nationaux en monnaie locale"},
           "tests": tests, "calibration": calib, "probabilites": rows, "historique": histo, "annees": annees}
    (OUT / "crash.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    for t in tests:
        print(t)
    print(calib, coefs, base)
    for r in rows:
        print(r["country"], r["valo"], r["proba_krach_24m"], r["bas_90"], r["haut_90"])


if __name__ == "__main__":
    main()
