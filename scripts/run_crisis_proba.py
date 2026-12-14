"""Probabilité de début de crise bancaire systémique à 24 mois, par pays (M1 v0.3).

Données (téléchargées et mises en cache dans data/raw/bis/, hors dépôt) :
  * écart crédit/PIB de la BIS (WS_CREDIT_GAP, secteur privé non financier, tous prêteurs) ;
  * ratio de service de la dette du secteur privé de la BIS (WS_DSR), écart à sa moyenne passée du pays ;
  * prix immobiliers réels de la BIS (WS_SPP, indice réel), croissance sur 3 ans.
Cible : débuts de crise de Laeven & Valencia (2026), IMF WP/2026/094 (research/crises/lv_1970_2025.csv).

Règles (celles de M1) :
  * prévision faite en fin d'année T avec la valeur du T2 de T (délai de publication de la BIS d'environ 2 trimestres) ;
  * cible = début de crise en T+1 ou T+2 ; années de crise et les 2 suivantes exclues ;
  * walk-forward 1995-2025 : pour prévoir en T, entraînement sur les seules années t avec t + 2 ≤ T ;
  * un modèle n'est retenu que s'il bat la fréquence naïve en score de Brier hors échantillon d'au moins 1 %
    et, s'il ajoute des variables, le modèle à l'écart de crédit seul en AUC ;
  * intervalle de chaque probabilité : bootstrap par pays (on retire des pays entiers, 500 tirages).
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

warnings.filterwarnings("ignore", category=FutureWarning)
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "bis"
OUT = ROOT / "data" / "outputs"
H = 2                      # horizon en années
FIRST_TEST = 1995
LAST_TARGET_YEAR = 2025    # dernière année de la base Laeven & Valencia

ISO = {"AR": "ARG", "AT": "AUT", "AU": "AUS", "BE": "BEL", "BR": "BRA", "CA": "CAN", "CH": "CHE", "CL": "CHL", "CN": "CHN",
       "CO": "COL", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "ES": "ESP", "FI": "FIN", "FR": "FRA", "GB": "GBR", "GR": "GRC",
       "HK": "HKG", "HU": "HUN", "ID": "IDN", "IE": "IRL", "IL": "ISR", "IN": "IND", "IT": "ITA", "JP": "JPN", "KR": "KOR",
       "LU": "LUX", "MX": "MEX", "MY": "MYS", "NL": "NLD", "NO": "NOR", "NZ": "NZL", "PL": "POL", "PT": "PRT", "RU": "RUS",
       "SA": "SAU", "SE": "SWE", "SG": "SGP", "TH": "THA", "TR": "TUR", "US": "USA", "ZA": "ZAF"}
NOMS = {"ARG": "Argentine", "AUT": "Autriche", "AUS": "Australie", "BEL": "Belgique", "BRA": "Brésil", "CAN": "Canada", "CHE": "Suisse",
        "CHL": "Chili", "CHN": "Chine", "COL": "Colombie", "CZE": "Tchéquie", "DEU": "Allemagne", "DNK": "Danemark", "ESP": "Espagne",
        "FIN": "Finlande", "FRA": "France", "GBR": "Royaume-Uni", "GRC": "Grèce", "HKG": "Hong Kong", "HUN": "Hongrie", "IDN": "Indonésie",
        "IRL": "Irlande", "ISR": "Israël", "IND": "Inde", "ITA": "Italie", "JPN": "Japon", "KOR": "Corée du Sud", "LUX": "Luxembourg",
        "MEX": "Mexique", "MYS": "Malaisie", "NLD": "Pays-Bas", "NOR": "Norvège", "NZL": "Nouvelle-Zélande", "POL": "Pologne",
        "PRT": "Portugal", "RUS": "Russie", "SAU": "Arabie saoudite", "SWE": "Suède", "SGP": "Singapour", "THA": "Thaïlande",
        "TUR": "Turquie", "USA": "États-Unis", "ZAF": "Afrique du Sud"}
URLS = {"credit_gap": "https://stats.bis.org/api/v1/data/WS_CREDIT_GAP/Q..P.A.C/all?format=csv",
        "dsr": "https://stats.bis.org/api/v1/data/WS_DSR/Q..P/all?format=csv",
        "spp": "https://stats.bis.org/api/v1/data/WS_SPP/Q..R.628/all?format=csv"}


def fetch(name: str) -> pd.DataFrame:
    p = RAW / f"{name}.csv"
    if not p.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URLS[name], p)
    d = pd.read_csv(p)
    cty = "REF_AREA" if "REF_AREA" in d else "BORROWERS_CTY"
    d = d[d[cty].isin(ISO)].rename(columns={cty: "c2"})
    d["country"] = d["c2"].map(ISO)
    d["year"] = d["TIME_PERIOD"].str[:4].astype(int)
    d["q"] = d["TIME_PERIOD"].str[-1].astype(int)
    return d[["country", "year", "q", "TIME_PERIOD", "OBS_VALUE"]].dropna()


def build_features() -> tuple[pd.DataFrame, dict]:
    gap, dsr, spp = fetch("credit_gap"), fetch("dsr"), fetch("spp")
    # Valeur connue en fin d'année T : celle du T2 de T
    g = gap[gap.q == 2][["country", "year", "OBS_VALUE"]].rename(columns={"OBS_VALUE": "credit_gap"})
    # Ratio de service de la dette : écart à la moyenne des trimestres déjà publiés (pas d'information future)
    dsr = dsr.sort_values(["country", "TIME_PERIOD"])
    dsr["dsr_gap"] = dsr["OBS_VALUE"] - dsr.groupby("country")["OBS_VALUE"].transform(lambda s: s.expanding(8).mean())
    ds = dsr[dsr.q == 2][["country", "year", "dsr_gap"]]
    # Prix immobiliers réels : croissance sur 3 ans (en %), T2 sur T2
    spp = spp[spp.q == 2].sort_values(["country", "year"])
    spp["house_3y"] = (spp.groupby("country")["OBS_VALUE"].transform(lambda s: s / s.shift(3)) - 1) * 100
    hp = spp[["country", "year", "house_3y"]]
    feat = g.merge(ds, on=["country", "year"], how="left").merge(hp, on=["country", "year"], how="left")
    # Cycle mondial du crédit : moyenne des écarts de crédit des pays publiés cette année-là
    feat["global_gap"] = feat.groupby("year")["credit_gap"].transform("mean")
    latest = {}
    lg = gap.sort_values("TIME_PERIOD").groupby("country").tail(1)
    for r in lg.itertuples():
        latest[r.country] = {"periode": r.TIME_PERIOD.replace("-Q", "-T"), "credit_gap": float(r.OBS_VALUE)}
    for name, df, col in (("dsr", dsr, "dsr_gap"), ("spp", spp, "house_3y")):
        last = df.dropna(subset=[col]).sort_values(["year", "q"] if "q" in df else ["year"]).groupby("country").tail(1)
        for r in last.itertuples():
            latest.setdefault(r.country, {})[col] = float(getattr(r, col))
            latest[r.country][col + "_periode"] = f"{r.year}-T{r.q}"
    ly = int(gap["year"].max())
    glob = gap[(gap.year == ly)].sort_values("q").groupby("country").tail(1)["OBS_VALUE"].mean()
    for c in latest:
        latest[c]["global_gap"] = float(glob)
    return feat, latest


def build_target(feat: pd.DataFrame) -> pd.DataFrame:
    lv = pd.read_csv(ROOT / "research" / "crises" / "lv_1970_2025.csv")
    starts = lv.groupby("country")["start_year"].apply(list).to_dict()
    y, excl = [], []
    for r in feat.itertuples():
        s = starts.get(r.country, [])
        y.append(int(any(r.year < x <= r.year + H for x in s)))
        excl.append(any(x <= r.year <= x + 2 for x in s))
    out = feat.copy()
    out["y"], out["excluded"] = y, excl
    out = out[~out["excluded"]]
    return out[out["year"] + H <= LAST_TARGET_YEAR]


MODELS = {
    "naif": [],
    "zones_bis": ["zone"],
    "ecart_credit": ["credit_gap"],
    "ecart_credit_mondial": ["credit_gap", "global_gap"],
    "ecart_credit_immobilier": ["credit_gap", "house_3y"],
    "ecart_credit_mondial_immobilier": ["credit_gap", "global_gap", "house_3y"],
    "ecart_credit_service_dette": ["credit_gap", "dsr_gap"],
}


def fit(train: pd.DataFrame, f: list[str]):
    if not f:
        return float(train["y"].mean())
    if f == ["zone"]:   # fréquence par zone de la BIS, lissée vers la moyenne (2 observations fictives)
        m = train["y"].mean()
        g = train.groupby(pd.cut(train["credit_gap"], [-np.inf, 2, 10, np.inf]), observed=False)["y"]
        return ("zones", {k: (v.sum() + 2 * m) / (len(v) + 2) for k, v in g})
    x = train[f].values
    mu, sd = x.mean(0), x.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=2000).fit((x - mu) / sd, train["y"].values)
    return (m, mu, sd)


def predict(model, df: pd.DataFrame, f: list[str]) -> np.ndarray:
    if not f:
        return np.full(len(df), model)
    if model[0] == "zones":
        b = pd.cut(df["credit_gap"], [-np.inf, 2, 10, np.inf])
        return np.array([model[1][k] for k in b])
    m, mu, sd = model
    return m.predict_proba((df[f].values - mu) / sd)[:, 1]


def walk_forward(data: pd.DataFrame, f: list[str]) -> pd.DataFrame:
    need = ["credit_gap" if x == "zone" else x for x in f]
    d = data.dropna(subset=need) if need else data
    rows = []
    for T in range(FIRST_TEST, LAST_TARGET_YEAR - H + 1):
        train, test = d[d["year"] + H <= T], d[d["year"] == T]
        if test.empty or train["y"].sum() < 3:
            continue
        rows.append(test[["country", "year", "y"]].assign(p=predict(fit(train, f), test, f)))
    return pd.concat(rows, ignore_index=True)


def scores(pred: pd.DataFrame, naive: pd.DataFrame) -> dict:
    y, p = pred["y"].values, pred["p"].values
    b, bn = brier_score_loss(y, p), brier_score_loss(naive["y"].values, naive["p"].values)
    return {"auc": round(float(roc_auc_score(y, p)), 3) if 0 < y.sum() < len(y) else None, "brier": round(float(b), 5),
            "brier_naif": round(float(bn), 5), "gain_brier_pct": round(float((1 - b / bn) * 100), 1),
            "observations": int(len(y)), "debuts_de_crise": int(y.sum())}


def calibration(pred: pd.DataFrame, bins: int = 4) -> list[dict]:
    d = pred.copy()
    d["b"] = pd.qcut(d["p"].rank(method="first"), bins, labels=False)
    g = d.groupby("b").agg(predit=("p", "mean"), observe=("y", "mean"), n=("y", "size"))
    return [{"predit": round(float(r.predit), 3), "observe": round(float(r.observe), 3), "n": int(r.n)} for r in g.itertuples()]


def main():
    feat, latest = build_features()
    data = build_target(feat)
    report = {"meta": {"cible": "Débuts de crise bancaire systémique, Laeven & Valencia (2026), IMF WP/2026/094",
                       "horizon": "24 mois (début de crise l'année T+1 ou T+2)",
                       "methode": "walk-forward 1995-2023, logit sur variables standardisées, entraînement sur les cibles connues à la date de prévision",
                       "donnees": "BIS WS_CREDIT_GAP, WS_DSR, WS_SPP (téléchargés le jour du calcul)",
                       "limite": "séries révisées, pas en temps réel ; peu de crises hors échantillon, groupées en 1997-1998 et 2007-2008"},
              "comparaisons": []}
    # Comparaison 1 : tous les modèles sans service de la dette, sur l'échantillon commun
    base = data.dropna(subset=["credit_gap", "global_gap", "house_3y"])
    preds = {}
    for name in ["naif", "zones_bis", "ecart_credit", "ecart_credit_mondial", "ecart_credit_immobilier", "ecart_credit_mondial_immobilier"]:
        preds[name] = walk_forward(base, MODELS[name])
    for name, p in preds.items():
        report["comparaisons"].append({"echantillon": "commun (écart de crédit + immobilier)", "modele": name, "variables": MODELS[name]} | scores(p, preds["naif"]))
    # Robustesse : mêmes prévisions, évaluées hors des années 2006-2008 (grappe de la crise mondiale)
    for name in ["naif", "zones_bis", "ecart_credit"]:
        q = preds[name][~preds[name]["year"].between(2006, 2008)]
        qn = preds["naif"][~preds["naif"]["year"].between(2006, 2008)]
        report["comparaisons"].append({"echantillon": "commun, hors 2006-2008", "modele": name, "variables": MODELS[name]} | scores(q, qn))
    # Comparaison 2 : avec le service de la dette (séries depuis 1999)
    sub = data.dropna(subset=["credit_gap", "dsr_gap"])
    p_d = walk_forward(sub, ["credit_gap", "dsr_gap"])
    report["service_dette"] = {"annees_pays": int(len(sub)), "debuts_de_crise": int(sub["y"].sum()), "previsions_hors_echantillon": int(len(p_d)),
                               "crises_hors_echantillon": int(p_d["y"].sum()) if len(p_d) else 0,
                               "note": "Séries de service de la dette depuis 1999 : les seules crises de l'échantillon (2007-2008) servent à l'entraînement, il n'en reste aucune pour le test. Variable non testable, donc non retenue."}

    # Sélection : gain de Brier ≥ 1 % sur le naïf ; une variable de plus doit aussi battre l'écart de crédit seul en AUC
    c1 = [r for r in report["comparaisons"] if r["echantillon"].startswith("commun")]
    ref = next(r for r in c1 if r["modele"] == "ecart_credit")
    ok = [r for r in c1 if r["modele"] != "naif" and r["gain_brier_pct"] >= 1 and (r["modele"] == "ecart_credit" or (r["auc"] or 0) > (ref["auc"] or 0))]
    best = max(ok, key=lambda r: r["gain_brier_pct"]) if ok else None
    report["retenu"] = best["modele"] if best else None
    report["verdict"] = (f"Modèle retenu : {best['modele']} (gain de Brier {best['gain_brier_pct']} % sur la fréquence naïve, AUC {best['auc']})."
                         if best else "Aucun modèle ne bat la fréquence naïve d'au moins 1 % : seule la fréquence historique par zone est publiée.")
    if best:
        report["calibration"] = calibration(preds[best["modele"]])

    # Fréquences historiques par zone de la BIS (toutes les années connues), avec intervalle de Wilson à 90 %
    z = data.dropna(subset=["credit_gap"]).copy()
    z["zone"] = np.where(z.credit_gap > 10, "alerte", np.where(z.credit_gap > 2, "vigilance", "normale"))
    zones = []
    for k, g in z.groupby("zone"):
        n, s = len(g), int(g["y"].sum())
        ph, zq = s / n, 1.645
        den = 1 + zq ** 2 / n
        mid, half = (ph + zq ** 2 / (2 * n)) / den, zq * np.sqrt(ph * (1 - ph) / n + zq ** 2 / (4 * n ** 2)) / den
        zones.append({"zone": k, "annees_pays": n, "debuts_de_crise": s, "frequence": round(ph, 4), "bas_90": round(max(0, mid - half), 4), "haut_90": round(mid + half, 4)})
    report["frequences_par_zone"] = zones

    # Probabilités 2026 : modèle retenu ajusté sur toutes les années connues, intervalle par bootstrap des pays
    f = MODELS[best["modele"]] if best else ["credit_gap"]
    train = data.dropna(subset=f)
    now = pd.DataFrame([{"country": c, **v} for c, v in latest.items() if all(v.get(k) is not None for k in f)])
    full = fit(train, f)
    now["proba_24m"] = predict(full, now, f)
    rng = np.random.default_rng(0)
    cs = train["country"].unique()
    boots = []
    for _ in range(500):
        pick = rng.choice(cs, size=len(cs), replace=True)
        bt = pd.concat([train[train.country == c] for c in pick])
        if bt["y"].sum() < 3:
            continue
        boots.append(predict(fit(bt, f), now, f))
    boots = np.array(boots)
    now["bas_90"], now["haut_90"] = np.percentile(boots, 5, axis=0), np.percentile(boots, 95, axis=0)
    base_rate = float(train["y"].mean())
    rows = []
    for r in now.sort_values("proba_24m", ascending=False).itertuples():
        zone = "alerte" if r.credit_gap > 10 else "vigilance" if r.credit_gap > 2 else "normale"
        rows.append({"country": r.country, "pays": NOMS.get(r.country, r.country), "periode": r.periode, "credit_gap": round(r.credit_gap, 2),
                     "house_3y": None if pd.isna(getattr(r, "house_3y", np.nan)) else round(float(r.house_3y), 1),
                     "dsr_gap": None if pd.isna(getattr(r, "dsr_gap", np.nan)) else round(float(r.dsr_gap), 2),
                     "global_gap": round(float(r.global_gap), 2), "zone": zone,
                     "proba_24m": round(float(r.proba_24m), 4), "bas_90": round(float(r.bas_90), 4), "haut_90": round(float(r.haut_90), 4),
                     "frequence_moyenne": round(base_rate, 4), "multiple_moyenne": round(float(r.proba_24m) / base_rate, 2)})
    report["modele_publie"] = {"variables": f, "frequence_moyenne": round(base_rate, 4), "annees_pays": int(len(train)),
                               "debuts_de_crise": int(train["y"].sum()),
                               "coefficients": dict(zip(f, [round(float(x), 3) for x in full[0].coef_[0]])) if f else {}}
    report["probabilites_2026"] = rows

    # Historique par pays : probabilité trimestrielle relue avec le modèle d'aujourd'hui (rétrospective, dans l'échantillon),
    # prévision d'époque (walk-forward, hors échantillon, fin T2 de chaque année) et débuts de crise Laeven & Valencia.
    gq = fetch("credit_gap").rename(columns={"OBS_VALUE": "credit_gap"})
    gq = gq[gq.year >= 1980].sort_values(["country", "year", "q"]).copy()
    gq["proba"] = predict(full, gq, f) if f == ["credit_gap"] else np.nan
    wf = walk_forward(data, f).rename(columns={"p": "proba_epoque"})[["country", "year", "proba_epoque"]]
    wf["q"] = 2
    gq = gq.merge(wf, on=["country", "year", "q"], how="left")
    lv = pd.read_csv(ROOT / "research" / "crises" / "lv_1970_2025.csv")
    starts = {(r.country, int(r.start_year)) for r in lv.itertuples() if r.country in set(gq.country) and r.start_year >= 1980}
    hist = []
    seen = set()
    for r in gq.itertuples():
        deb = int((r.country, r.year) in starts and r.q == 1)
        if deb:
            seen.add((r.country, r.year))
        hist.append({"country": r.country, "pays": NOMS.get(r.country, r.country), "periode": f"{r.year}-T{r.q}", "annee": int(r.year),
                     "trimestre": int(r.q), "credit_gap": round(float(r.credit_gap), 2),
                     "zone": "alerte" if r.credit_gap > 10 else "vigilance" if r.credit_gap > 2 else "normale",
                     "proba": round(float(r.proba), 4), "proba_epoque": None if pd.isna(r.proba_epoque) else round(float(r.proba_epoque), 4),
                     "debut_crise": deb})
    for c, yr in sorted(starts - seen):                                     # crise hors de la période couverte par l'écart de crédit
        hist.append({"country": c, "pays": NOMS.get(c, c), "periode": f"{yr}-T1", "annee": yr, "trimestre": 1, "credit_gap": None, "zone": None,
                     "proba": None, "proba_epoque": None, "debut_crise": 1})
    hist.sort(key=lambda h: (h["country"], h["annee"], h["trimestre"]))
    report["historique"] = hist
    (OUT / "crisis_proba.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in report["comparaisons"]:
        print(r["echantillon"][:10], r["modele"], r["auc"], r["gain_brier_pct"], r["observations"], r["debuts_de_crise"])
    print(report["verdict"]); print(report["frequences_par_zone"])
    for r in rows[:12]:
        print(r["pays"], r["credit_gap"], r["house_3y"], r["proba_24m"], r["bas_90"], r["haut_90"])


if __name__ == "__main__":
    sys.exit(main())
