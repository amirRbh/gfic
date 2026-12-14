"""Opportunités : quels marchés actions ont historiquement offert de meilleurs rendements réels sur 3 ans ? (M8 v0.1)

Données (cache dans data/raw/, hors dépôt) :
  * cours des actions : indices OECD MEI via FRED (SPASTT01{pays}M661N, mensuels, indice de prix sans dividendes) ;
  * prix à la consommation : BIS WS_LONG_CPI (mensuels) ;
  * écart de crédit : BIS (data/raw/bis/credit_gap.csv) ; débuts de crise : Laeven & Valencia (2026).
Signaux en fin d'année T (aucune information postérieure) :
  * valo  : écart du prix réel à sa moyenne des 10 années précédentes (%) — négatif = marché décoté ;
  * repli : baisse du prix réel depuis son plus haut des 5 dernières années (%) ;
  * credit_gap : écart de crédit de la BIS (T2 de T) ;
  * apres_crise : une crise bancaire a commencé en T-2, T-1 ou T.
Résultat mesuré : rendement réel annualisé de l'indice de prix sur les 3 années suivantes (T → T+3).
Tests : corrélation de rang par année (IC), comparaison des quintiles, stabilité 1975-1999 contre 2000-2023, et
modèle combiné en walk-forward retenu seulement s'il bat le signal de valorisation seul.
Les rendements excluent les dividendes (2 à 4 % par an selon les pays) : niveaux sous-estimés, comparaisons inchangées.
"""
from __future__ import annotations

import json
import pathlib
import urllib.request
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings("ignore", message="An input array is constant")
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "outputs"
H = 3
PAYS = ["US", "GB", "DE", "FR", "IT", "ES", "NL", "BE", "AT", "CH", "SE", "NO", "DK", "FI", "IE", "PT", "GR", "JP", "KR", "AU", "NZ",
        "CA", "MX", "BR", "CL", "ZA", "IN", "ID", "CN", "RU", "TR", "PL", "CZ", "HU", "IL"]
ISO = {"AR": "ARG", "AT": "AUT", "AU": "AUS", "BE": "BEL", "BR": "BRA", "CA": "CAN", "CH": "CHE", "CL": "CHL", "CN": "CHN", "CZ": "CZE",
       "DE": "DEU", "DK": "DNK", "ES": "ESP", "FI": "FIN", "FR": "FRA", "GB": "GBR", "GR": "GRC", "HU": "HUN", "ID": "IDN", "IE": "IRL",
       "IL": "ISR", "IN": "IND", "IT": "ITA", "JP": "JPN", "KR": "KOR", "MX": "MEX", "NL": "NLD", "NO": "NOR", "NZ": "NZL", "PL": "POL",
       "PT": "PRT", "RU": "RUS", "SE": "SWE", "TR": "TUR", "US": "USA", "ZA": "ZAF"}
NOMS = {"USA": "États-Unis", "GBR": "Royaume-Uni", "DEU": "Allemagne", "FRA": "France", "ITA": "Italie", "ESP": "Espagne", "NLD": "Pays-Bas",
        "BEL": "Belgique", "AUT": "Autriche", "CHE": "Suisse", "SWE": "Suède", "NOR": "Norvège", "DNK": "Danemark", "FIN": "Finlande",
        "IRL": "Irlande", "PRT": "Portugal", "GRC": "Grèce", "JPN": "Japon", "KOR": "Corée du Sud", "AUS": "Australie", "NZL": "Nouvelle-Zélande",
        "CAN": "Canada", "MEX": "Mexique", "BRA": "Brésil", "CHL": "Chili", "ZAF": "Afrique du Sud", "IND": "Inde", "IDN": "Indonésie",
        "CHN": "Chine", "RUS": "Russie", "TUR": "Turquie", "POL": "Pologne", "CZE": "Tchéquie", "HUN": "Hongrie", "ISR": "Israël"}
BUCKETS = [(-np.inf, -30, "très décoté (< −30 %)"), (-30, -10, "décoté (−30 à −10 %)"), (-10, 10, "proche de sa moyenne (±10 %)"),
           (10, 30, "cher (+10 à +30 %)"), (30, np.inf, "très cher (> +30 %)")]


def load_prices() -> pd.DataFrame:
    cpi = pd.read_csv(RAW / "bis" / "cpi.csv")
    cpi = cpi.rename(columns={"REF_AREA": "c2", "OBS_VALUE": "cpi"})
    cpi["date"] = pd.to_datetime(cpi["TIME_PERIOD"])
    out = []
    for c in PAYS:
        p = RAW / "fred" / f"SPASTT01{c}M661N.csv"
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=SPASTT01{c}M661N", p)
        s = pd.read_csv(p)
        if s.shape[1] != 2 or not str(s.columns[0]).startswith("observation_date"):
            continue
        s.columns = ["date", "px"]
        s["date"] = pd.to_datetime(s["date"]); s["px"] = pd.to_numeric(s["px"], errors="coerce")
        m = s.merge(cpi[cpi.c2 == c][["date", "cpi"]], on="date").dropna()
        m = m[m.px > 0].sort_values("date")
        if len(m) < 180:
            continue
        m["country"] = ISO[c]
        m["lr"] = np.log(m.px / m.cpi)                       # log du prix réel
        m["moy10"] = m["lr"].rolling(120, min_periods=120).mean().shift(1)
        m["max5"] = m["lr"].rolling(60, min_periods=60).max()
        m["valo"] = (np.exp(m["lr"] - m["moy10"]) - 1) * 100
        m["repli"] = (np.exp(m["lr"] - m["max5"]) - 1) * 100
        out.append(m)
    return pd.concat(out, ignore_index=True)


def yearly(px: pd.DataFrame) -> pd.DataFrame:
    dec = px[px.date.dt.month == 12].copy()
    dec["year"] = dec.date.dt.year
    dec = dec.sort_values(["country", "year"])
    fut = dec[["country", "year", "lr"]].rename(columns={"lr": "lr_f"})
    fut["year"] -= H
    y = dec.merge(fut, on=["country", "year"], how="left")
    y["fwd3"] = (np.exp((y["lr_f"] - y["lr"]) / H) - 1) * 100          # rendement réel annualisé sur 3 ans, %
    gap = pd.read_csv(RAW / "bis" / "credit_gap.csv")
    gap = gap[gap.TIME_PERIOD.str.endswith("Q2")]
    gap = pd.DataFrame({"country": gap.BORROWERS_CTY.map(ISO), "year": gap.TIME_PERIOD.str[:4].astype(int), "credit_gap": gap.OBS_VALUE}).dropna()
    y = y.merge(gap, on=["country", "year"], how="left")
    lv = pd.read_csv(ROOT / "research" / "crises" / "lv_1970_2025.csv")
    st = lv.groupby("country")["start_year"].apply(list).to_dict()
    y["apres_crise"] = [int(any(t - 2 <= s <= t for s in st.get(c, []))) for c, t in zip(y.country, y.year)]
    return y[["country", "year", "valo", "repli", "credit_gap", "apres_crise", "fwd3"]]


def ic_by_year(d: pd.DataFrame, sig: str, sign: int = 1) -> dict:
    ics = []
    for t, g in d.dropna(subset=[sig, "fwd3"]).groupby("year"):
        if len(g) >= 8:
            ics.append((t, spearmanr(sign * g[sig], g["fwd3"]).statistic))
    a = np.array([x[1] for x in ics])
    nonover = a[::H]                                       # années non chevauchantes pour la statistique t
    tstat = nonover.mean() / (nonover.std(ddof=1) / np.sqrt(len(nonover))) if len(nonover) > 2 else np.nan
    return {"ic_moyen": round(float(a.mean()), 3), "annees": len(a), "part_annees_positives": round(float((a > 0).mean()), 3),
            "t_stat_non_chevauchant": round(float(tstat), 2)}


def quintiles(d: pd.DataFrame, sig: str, sign: int = 1) -> dict:
    x = d.dropna(subset=[sig, "fwd3"]).copy()
    x["q"] = x.groupby("year")[sig].transform(lambda s: pd.qcut((sign * s).rank(method="first"), 5, labels=False) if len(s) >= 10 else np.nan)
    g = x.dropna(subset=["q"]).groupby("q")["fwd3"]
    return {"q_meilleur": round(float(g.mean().iloc[-1]), 2), "q_pire": round(float(g.mean().iloc[0]), 2),
            "ecart_points_par_an": round(float(g.mean().iloc[-1] - g.mean().iloc[0]), 2)}


def walk_forward(d: pd.DataFrame, feats: list[str], first: int = 1995) -> pd.DataFrame:
    x = d.dropna(subset=feats + ["fwd3"]) if feats else d.dropna(subset=["fwd3"])
    rows = []
    for T in range(first, int(x.year.max()) + 1):
        tr, te = x[x.year + H <= T], x[x.year == T]
        if te.empty or len(tr) < 100:
            continue
        X = np.c_[np.ones(len(tr)), tr[feats].values]
        beta = np.linalg.lstsq(X, tr["fwd3"].values, rcond=None)[0]
        rows.append(te[["country", "year", "fwd3"]].assign(pred=np.c_[np.ones(len(te)), te[feats].values] @ beta))
    return pd.concat(rows, ignore_index=True)


def main():
    px = load_prices()
    y = yearly(px)
    hist = y.dropna(subset=["fwd3"])
    rep = {"meta": {"resultat": "rendement réel annualisé de l'indice de prix des actions sur 3 ans (sans dividendes)",
                    "donnees": "FRED / OECD MEI SPASTT01 (cours), BIS WS_LONG_CPI (prix), BIS WS_CREDIT_GAP, Laeven & Valencia (2026)",
                    "pays": int(hist.country.nunique()), "annees": f"{int(hist.year.min())}-{int(hist.year.max())}", "observations": int(len(hist)),
                    "limite": "rendements de prix sans dividendes ; marchés émergents avec historique court ; 3 ans chevauchants : années dépendantes"},
           "signaux": []}
    defs = [("valo", -1, "Décote du prix réel par rapport à sa moyenne 10 ans"), ("repli", -1, "Repli depuis le plus haut de 5 ans"),
            ("credit_gap", -1, "Écart de crédit bas (désendettement)"), ("apres_crise", 1, "Crise bancaire commencée dans les 3 dernières années")]
    for sig, sign, lab in defs:
        r = {"signal": sig, "libelle": lab} | ic_by_year(hist, sig, sign)
        if sig != "apres_crise":
            r |= quintiles(hist, sig, sign)
            early, late = hist[hist.year < 2000], hist[hist.year >= 2000]
            r["ic_1975_1999"] = ic_by_year(early, sig, sign)["ic_moyen"]
            r["ic_2000_2023"] = ic_by_year(late, sig, sign)["ic_moyen"]
        else:
            g = hist.groupby("apres_crise")["fwd3"]
            r["rendement_apres_crise"] = round(float(g.median()[1]), 2); r["rendement_autres"] = round(float(g.median()[0]), 2)
            r["n_apres_crise"] = int(g.size()[1])
        rep["signaux"].append(r)

    # Tableau de lecture : rendements réels observés selon la décote de départ
    tab = []
    for lo, hi, lab in BUCKETS:
        g = hist[(hist.valo > lo) & (hist.valo <= hi)]["fwd3"].dropna()
        tab.append({"tranche": lab, "observations": int(len(g)), "mediane": round(float(g.median()), 2), "p10": round(float(g.quantile(.1)), 2),
                    "p90": round(float(g.quantile(.9)), 2), "part_positive": round(float((g > 0).mean()), 3),
                    "mediane_avant_2000": round(float(hist[(hist.valo > lo) & (hist.valo <= hi) & (hist.year < 2000)]["fwd3"].median()), 2),
                    "mediane_depuis_2000": round(float(hist[(hist.valo > lo) & (hist.valo <= hi) & (hist.year >= 2000)]["fwd3"].median()), 2)})
    rep["tranches_valorisation"] = tab

    # Modèle de rendement attendu : régression simple en walk-forward ; combinaison retenue seulement si elle bat la valorisation seule
    cands = {"valo": ["valo"], "valo_credit": ["valo", "credit_gap"], "valo_repli": ["valo", "repli"], "valo_credit_repli": ["valo", "credit_gap", "repli"]}
    common = hist.dropna(subset=["valo", "credit_gap", "repli"])
    wf = {}
    for k, f in cands.items():
        p = walk_forward(common, f)
        ics = [spearmanr(g.pred, g.fwd3).statistic for _, g in p.groupby("year") if len(g) >= 8]
        err = p.pred - p.fwd3
        wf[k] = {"variables": f, "ic_moyen": round(float(np.mean(ics)), 3), "part_annees_positives": round(float(np.mean(np.array(ics) > 0)), 3),
                 "erreur_absolue_mediane": round(float(err.abs().median()), 2), "observations": int(len(p))}
    rep["modeles"] = wf
    best = max([k for k in wf if k == "valo" or wf[k]["ic_moyen"] > wf["valo"]["ic_moyen"] + 0.02], key=lambda k: wf[k]["ic_moyen"])
    rep["retenu"] = best
    f = cands[best]
    fit = hist.dropna(subset=f)
    X = np.c_[np.ones(len(fit)), fit[f].values]
    beta = np.linalg.lstsq(X, fit["fwd3"].values, rcond=None)[0]
    resid = fit["fwd3"].values - X @ beta
    rep["modele_publie"] = {"variables": f, "coefficients": dict(zip(["constante"] + f, [round(float(b), 4) for b in beta])),
                            "residu_p10": round(float(np.quantile(resid, .1)), 2), "residu_p90": round(float(np.quantile(resid, .9)), 2),
                            "observations": int(len(fit))}

    # Situation actuelle : dernier mois publié
    last = px.sort_values("date").groupby("country").tail(1)
    gap = pd.read_csv(RAW / "bis" / "credit_gap.csv").sort_values("TIME_PERIOD").groupby("BORROWERS_CTY").tail(1)
    gmap = {ISO.get(r.BORROWERS_CTY): float(r.OBS_VALUE) for r in gap.itertuples() if r.BORROWERS_CTY in ISO}
    cp = OUT / "crisis_proba.json"
    pmap = {r["country"]: r for r in json.loads(cp.read_text())["probabilites_2026"]} if cp.exists() else {}
    rows = []
    for r in last.itertuples():
        if pd.isna(r.valo):
            continue
        cg = gmap.get(r.country)
        feats = {"valo": r.valo, "repli": r.repli, "credit_gap": cg}
        if any(feats[k] is None or pd.isna(feats[k]) for k in f):
            exp = None
        else:
            exp = float(beta[0] + sum(b * feats[k] for b, k in zip(beta[1:], f)))
        tr = next(t for (lo, hi, lab), t in zip(BUCKETS, tab) if lo < r.valo <= hi)
        pr = pmap.get(r.country, {})
        rows.append({"country": r.country, "pays": NOMS.get(r.country, r.country), "mois": r.date.strftime("%Y-%m"),
                     "valo": round(float(r.valo), 1), "repli": round(float(r.repli), 1), "credit_gap": None if cg is None else round(cg, 2),
                     "tranche": tr["tranche"], "mediane_historique": tr["mediane"], "part_positive_historique": tr["part_positive"],
                     "rendement_attendu": None if exp is None else round(exp, 1),
                     "attendu_bas": None if exp is None else round(exp + rep["modele_publie"]["residu_p10"], 1),
                     "attendu_haut": None if exp is None else round(exp + rep["modele_publie"]["residu_p90"], 1),
                     "proba_crise_24m": pr.get("proba_24m")})
    rows.sort(key=lambda r: -(r["rendement_attendu"] if r["rendement_attendu"] is not None else -99))
    rep["situation"] = rows
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v) for v in o]
        return None if isinstance(o, float) and not np.isfinite(o) else o
    rep = clean(rep)
    (OUT / "opportunities.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("meta", "signaux", "tranches_valorisation", "modeles", "retenu", "modele_publie")}, ensure_ascii=False, indent=0)[:5000])
    for r in rows:
        print(r["pays"], r["mois"], r["valo"], r["repli"], r["credit_gap"], r["rendement_attendu"], r["attendu_bas"], r["attendu_haut"], r["proba_crise_24m"])


if __name__ == "__main__":
    main()
