"""Opportunités : quels marchés actions ont historiquement offert de meilleurs rendements réels sur 3 ans ? (M8 v0.2)

Données (cache dans data/raw/, hors dépôt) :
  * cours des actions : indices OECD MEI via FRED (SPASTT01{pays}M661N, mensuels, indice de prix sans dividendes) ;
  * dividendes : Jordà-Schularick-Taylor Macrohistory R6 (eq_div_rtn et eq_dp, 16 pays, jusqu'à 2020), prolongés par les
    rendements du dividende de fin d'année de Siblis Research (10 marchés, 2016-2025) ; pour la situation actuelle, rendement du
    dividende des indices pays MSCI (fiches mensuelles, 34 marchés ; la Russie, retirée des indices en 2022, n'en a plus),
    Siblis (juin 2026) en secours ;
  * prix à la consommation : BIS WS_LONG_CPI (mensuels) ;
  * écart de crédit : BIS (data/raw/bis/credit_gap.csv) ; débuts de crise : Laeven & Valencia (2026).
Signaux en fin d'année T (aucune information postérieure) :
  * valo  : écart du prix réel à sa moyenne des 10 années précédentes (%) — négatif = marché décoté ;
  * repli : baisse du prix réel depuis son plus haut des 5 dernières années (%) ;
  * credit_gap : écart de crédit de la BIS (T2 de T) ;
  * apres_crise : une crise bancaire a commencé en T-2, T-1 ou T.
  * dp : rendement du dividende en fin d'année T (%), là où il est connu.
Résultat mesuré : rendement réel total annualisé sur les 3 années suivantes (T → T+3) = variation du prix réel + dividendes
réinvestis. Le rendement total n'est calculé que lorsque les dividendes des 3 années sont connus ; le rendement de prix seul
(35 pays) reste publié pour comparaison.
Tests : corrélation de rang par année (IC), quintiles, stabilité par sous-période, et comparaison hors échantillon
(walk-forward, mêmes pays-années) de cinq modèles de rendement total ; on retient la plus petite erreur absolue médiane parmi
ceux qui ne classent pas moins bien les marchés que le modèle v0.1 (décote → prix, sans dividende).
Raccord des sources : de 2016 à 2020 les deux sources se recouvrent ; Macrohistory est gardé (écart moyen avec Siblis
publié dans meta.raccord_dividendes). Pour les années Siblis, le dividende de l'année vaut rendement de fin d'année × prix de
fin d'année / prix de l'année précédente.
"""
from __future__ import annotations

import json
import pathlib
import urllib.request
import io
import re
import subprocess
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


SIBLIS = {"United States": "USA", "Japan": "JPN", "United Kingdom": "GBR", "Germany": "DEU", "France": "FRA", "Canada": "CAN",
          "Australia": "AUS", "China": "CHN", "India": "IND", "Italy": "ITA", "Spain": "ESP", "Netherlands": "NLD", "Sweden": "SWE",
          "South Korea": "KOR", "South Africa": "ZAF", "Indonesia": "IDN"}


def load_siblis() -> tuple[pd.DataFrame, dict, str]:
    """Rendements du dividende par marché (Siblis Research) : historique de fin d'année et dernier point publié."""
    p = RAW / "siblis" / "global_dividend_yields.html"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request("https://siblisresearch.com/data/global-dividend-yields/", headers={"User-Agent": "Mozilla/5.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    tabs = pd.read_html(io.StringIO(p.read_text(encoding="utf-8")))
    cur = next(t for t in tabs if "Market" in t.columns)
    hist = next(t for t in tabs if "Period" in t.columns)
    col = cur.columns[1]                                                  # ex. « Jun 2026 »
    pct = lambda v: float(str(v).rstrip("%")) if pd.notna(v) else np.nan
    now = {SIBLIS[m]: pct(v) for m, v in zip(cur["Market"], cur[col]) if m in SIBLIS}
    rows = []
    for _, r in hist.iterrows():
        per = str(r["Period"])
        if not per.endswith("Dec"):
            continue
        for m, iso in SIBLIS.items():
            if m in hist.columns:
                rows.append({"country": iso, "year": int(per[:4]), "dp": pct(r[m])})
    return pd.DataFrame(rows).dropna(), now, col


MSCI = {"USA": "usa-index-usd-price", "GBR": "united-kingdom-index-net", "DEU": "germany-index-net", "FRA": "france-index-usd-net",
        "ITA": "italy-index-usd-net", "ESP": "spain-index-usd-net", "NLD": "netherlands-index-usd-net", "BEL": "belgium-index-usd-price",
        "AUT": "austria-index-usd-net", "CHE": "switzerland-index-net", "SWE": "sweden-index-net", "NOR": "norway-index-usd-net",
        "DNK": "denmark-index-usd-net", "FIN": "finland-index-usd-price", "IRL": "ireland-index-usd-price", "PRT": "portugal-index-usd-net",
        "GRC": "greece-index-usd-net", "JPN": "japan-index-usd-price", "KOR": "korea-index-net", "AUS": "australia-index-net",
        "NZL": "new-zealand-index-usd-net", "CAN": "canada-index-usd-price", "MEX": "mexico-index-usd-net", "BRA": "brazil-index-usd-price",
        "CHL": "chile-index-net", "ZAF": "south-africa-index-zar-price", "IND": "india-index-net", "IDN": "indonesia-index-net",
        "CHN": "china-index-usd-price", "RUS": "russia-index-usd-price", "TUR": "turkey-index-usd-net", "POL": "poland-index-usd-price",
        "CZE": "czech-republic-index-usd-net", "HUN": "hungary-index-net", "ISR": "israel-index-usd-price"}
MSCI_URL = "https://www.msci.com/documents/10199/255599/msci-{}.pdf"
MOIS = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6, "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12}


def load_msci() -> tuple[dict, dict]:
    """Rendement du dividende actuel des indices pays MSCI, lu dans le tableau « Fundamentals » de chaque fiche
    (colonnes Div Yld (%), P/E, P/E Fwd, P/BV : le rendement est la 4e valeur avant la fin de la ligne du pays)."""
    out, dates = {}, {}
    for iso, slug in MSCI.items():
        p = RAW / "msci" / f"{iso}.pdf"
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            req = urllib.request.Request(MSCI_URL.format(slug), headers={"User-Agent": "Mozilla/5.0"})
            p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        txt = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout
        m = re.search(r"FUNDAMENTALS \(([A-Z]{3}) (\d{1,2}), (\d{4})\)", txt)
        if not m:
            continue                                                      # fiche sans tableau (indice arrêté)
        lines = txt[m.end():].splitlines()[:10]
        nom = re.search(r"^MSCI (.+?) Index", txt.lstrip(), re.M).group(1)
        row = next((l for l in lines if re.match(rf"\s*(MSCI )?{re.escape(nom)}\s+-?\d", l)), None)
        if row is None:
            continue
        nums = re.findall(r"-?\d+\.\d+", row)
        out[iso] = float(nums[-4])
        dates[iso] = f"{m.group(3)}-{MOIS[m.group(1)]:02d}-{int(m.group(2)):02d}"
    return out, dates


def current_dividends() -> tuple[dict, dict, str, dict]:
    """Dividende actuel par marché : MSCI d'abord, Siblis en secours ; renvoie aussi la source et l'écart entre les deux."""
    msci, dates = load_msci()
    _, sib, sib_col = load_siblis()
    now, src = {}, {}
    for iso in set(msci) | set(sib):
        if iso in msci:
            now[iso], src[iso] = msci[iso], f"MSCI {dates[iso]}"
        elif not np.isnan(sib[iso]):
            now[iso], src[iso] = sib[iso], f"Siblis {sib_col}"
    both = [iso for iso in msci if iso in sib and not np.isnan(sib[iso])]
    cmp = {"marches_communs": len(both),
           "ecart_moyen_msci_moins_siblis": round(float(np.mean([msci[i] - sib[i] for i in both])), 2) if both else None,
           "ecart_absolu_median": round(float(np.median([abs(msci[i] - sib[i]) for i in both])), 2) if both else None}
    d = sorted(set(dates.values()))
    return now, src, (d[-1] if d else sib_col), cmp


def load_dividends(dec: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Panel pays × année : dp (rendement du dividende en fin d'année, %) et div (dividende versé dans l'année / prix de début, %)."""
    jst = pd.read_stata(RAW / "jst" / "JSTdatasetR6.dta")[["iso", "year", "eq_dp", "eq_div_rtn"]]
    jst = jst.rename(columns={"iso": "country"}).assign(dp=lambda d: d.eq_dp * 100, div=lambda d: d.eq_div_rtn * 100)
    jst = jst.dropna(subset=["div"])[["country", "year", "dp", "div"]]
    jst["year"] = jst.year.astype(int)
    sib, _, _ = load_siblis()
    # dividende de l'année t ≈ rendement de fin d'année × P_t / P_{t-1} (prix nominaux de décembre)
    nom = dec[["country", "year", "px"]].sort_values(["country", "year"])
    nom["ratio"] = nom.groupby("country")["px"].transform(lambda x: x / x.shift(1))
    sib = sib.merge(nom[["country", "year", "ratio"]], on=["country", "year"], how="left")
    sib["div"] = sib.dp * sib.ratio
    over = jst.merge(sib, on=["country", "year"], suffixes=("_jst", "_sib")).dropna()
    raccord = {"annees_communes": int(len(over)), "ecart_moyen_dp_points": round(float((over.dp_sib - over.dp_jst).mean()), 2),
               "ecart_absolu_moyen_points": round(float((over.dp_sib - over.dp_jst).abs().mean()), 2)}
    new = sib.merge(jst[["country", "year"]], on=["country", "year"], how="left", indicator=True)
    new = new[new._merge == "left_only"][["country", "year", "dp", "div"]]
    return pd.concat([jst, new], ignore_index=True), raccord


def yearly(px: pd.DataFrame) -> pd.DataFrame:
    dec = px[px.date.dt.month == 12].copy()
    dec["year"] = dec.date.dt.year
    dec = dec.sort_values(["country", "year"])
    prev = dec[["country", "year", "lr"]].rename(columns={"lr": "lr_p"}).assign(year=lambda d: d.year + 1)
    dec = dec.merge(prev, on=["country", "year"], how="left")
    dec["mom12"] = (np.exp(dec["lr"] - dec["lr_p"]) - 1) * 100          # hausse du prix réel sur 12 mois, %
    fut = dec[["country", "year", "lr"]].rename(columns={"lr": "lr_f"})
    fut["year"] -= H
    y = dec.merge(fut, on=["country", "year"], how="left")
    y["fwd3"] = (np.exp((y["lr_f"] - y["lr"]) / H) - 1) * 100          # rendement réel annualisé du prix sur 3 ans, %
    dv, raccord = load_dividends(dec)
    yearly.raccord = raccord
    y = y.merge(dv[["country", "year", "dp"]], on=["country", "year"], how="left")
    ld = dv.assign(ld=np.log1p(dv["div"] / 100))[["country", "year", "ld"]]
    acc = y[["country", "year"]].copy()
    acc["div3"] = 0.0
    for k in range(1, H + 1):                                            # dividendes des années T+1, T+2, T+3 (tous requis)
        acc = acc.merge(ld.assign(year=ld.year - k).rename(columns={"ld": f"ld{k}"}), on=["country", "year"], how="left")
        acc["div3"] = acc["div3"] + acc[f"ld{k}"]
    y = y.merge(acc[["country", "year", "div3"]], on=["country", "year"], how="left")
    y["tr3"] = (np.exp((y["lr_f"] - y["lr"] + y["div3"]) / H) - 1) * 100  # rendement réel total annualisé, %
    gap = pd.read_csv(RAW / "bis" / "credit_gap.csv")
    gap = gap[gap.TIME_PERIOD.str.endswith("Q2")]
    gap = pd.DataFrame({"country": gap.BORROWERS_CTY.map(ISO), "year": gap.TIME_PERIOD.str[:4].astype(int), "credit_gap": gap.OBS_VALUE}).dropna()
    y = y.merge(gap, on=["country", "year"], how="left")
    lv = pd.read_csv(ROOT / "research" / "crises" / "lv_1970_2025.csv")
    st = lv.groupby("country")["start_year"].apply(list).to_dict()
    y["apres_crise"] = [int(any(t - 2 <= s <= t for s in st.get(c, []))) for c, t in zip(y.country, y.year)]
    return y[["country", "year", "valo", "repli", "mom12", "credit_gap", "apres_crise", "dp", "fwd3", "tr3"]]


def ic_by_year(d: pd.DataFrame, sig: str, sign: int = 1, out: str = "tr3") -> dict:
    ics = []
    for t, g in d.dropna(subset=[sig, out]).groupby("year"):
        if len(g) >= 8:
            ics.append((t, spearmanr(sign * g[sig], g[out]).statistic))
    a = np.array([x[1] for x in ics])
    nonover = a[::H]                                       # années non chevauchantes pour la statistique t
    tstat = nonover.mean() / (nonover.std(ddof=1) / np.sqrt(len(nonover))) if len(nonover) > 2 else np.nan
    return {"ic_moyen": round(float(a.mean()), 3), "annees": len(a), "part_annees_positives": round(float((a > 0).mean()), 3),
            "t_stat_non_chevauchant": round(float(tstat), 2)}


def quintiles(d: pd.DataFrame, sig: str, sign: int = 1, out: str = "tr3") -> dict:
    x = d.dropna(subset=[sig, out]).copy()
    x["q"] = x.groupby("year")[sig].transform(lambda s: pd.qcut((sign * s).rank(method="first"), 5, labels=False) if len(s) >= 10 else np.nan)
    g = x.dropna(subset=["q"]).groupby("q")[out]
    return {"q_meilleur": round(float(g.mean().iloc[-1]), 2), "q_pire": round(float(g.mean().iloc[0]), 2),
            "ecart_points_par_an": round(float(g.mean().iloc[-1] - g.mean().iloc[0]), 2)}


def walk_forward(d: pd.DataFrame, feats: list[str], first: int = 1995, out: str = "tr3") -> pd.DataFrame:
    x = d.dropna(subset=feats + [out])
    rows = []
    for T in range(first, int(x.year.max()) + 1):
        tr, te = x[x.year + H <= T], x[x.year == T]
        if te.empty or len(tr) < 100:
            continue
        X = np.c_[np.ones(len(tr)), tr[feats].values]
        beta = np.linalg.lstsq(X, tr[out].values, rcond=None)[0]
        rows.append(te[["country", "year"]].assign(obs=te[out].values, pred=np.c_[np.ones(len(te)), te[feats].values] @ beta))
    return pd.concat(rows, ignore_index=True)


def main():
    px = load_prices()
    y = yearly(px)
    hist = y.dropna(subset=["fwd3"])                       # rendement de prix : 35 pays
    tot = y.dropna(subset=["tr3"])                         # rendement total : pays et années dont les dividendes sont connus
    dp_now, dp_src, dp_date, dp_cmp = current_dividends()
    rep = {"meta": {"resultat": "rendement réel total annualisé des actions sur 3 ans (prix + dividendes réinvestis)",
                    "donnees": "FRED / OECD MEI SPASTT01 (cours), BIS WS_LONG_CPI (prix), JST Macrohistory R6 et Siblis Research (dividendes historiques), "
                               "fiches des indices pays MSCI (dividende actuel), "
                               "BIS WS_CREDIT_GAP, Laeven & Valencia (2026)",
                    "pays_rendement_total": int(tot.country.nunique()), "annees_rendement_total": f"{int(tot.year.min())}-{int(tot.year.max())}",
                    "observations_rendement_total": int(len(tot)), "pays_prix": int(hist.country.nunique()),
                    "annees_prix": f"{int(hist.year.min())}-{int(hist.year.max())}", "observations_prix": int(len(hist)),
                    "dividende_median_points_par_an": round(float((tot.tr3 - tot.fwd3).median()), 2),
                    "raccord_dividendes": yearly.raccord, "dividende_actuel_date": dp_date,
                    "dividende_actuel_source": "MSCI (rendement du dividende de l'indice pays, fiche mensuelle) ; Siblis Research en secours",
                    "dividende_actuel_marches": len(dp_now), "comparaison_msci_siblis": dp_cmp,
                    "limite": "dividendes connus pour 19 marchés surtout développés (aucun émergent avant 2015) ; dividendes après 2020 "
                              "seulement pour 6 de ces marchés ; 3 ans chevauchants : années dépendantes ; dividende actuel : rendement de l'indice MSCI, "
                              "absent pour la Russie (indice arrêté en 2022)"},
           "signaux": []}
    defs = [("valo", -1, "Décote du prix réel par rapport à sa moyenne 10 ans"), ("dp", 1, "Rendement du dividende élevé"),
            ("repli", -1, "Repli depuis le plus haut de 5 ans"),
            ("mom12", 1, "Hausse du prix réel sur 12 mois (tendance)"), ("credit_gap", -1, "Écart de crédit bas (désendettement)"),
            ("apres_crise", 1, "Crise bancaire commencée dans les 3 dernières années")]
    for sig, sign, lab in defs:
        r = {"signal": sig, "libelle": lab} | ic_by_year(tot, sig, sign)
        r["ic_prix_35_pays"] = ic_by_year(hist, sig, sign, "fwd3")["ic_moyen"] if sig != "dp" else None
        if sig != "apres_crise":
            r |= quintiles(tot, sig, sign)
            r["ic_avant_1975"] = ic_by_year(tot[tot.year < 1975], sig, sign)["ic_moyen"]
            r["ic_1975_1999"] = ic_by_year(tot[(tot.year >= 1975) & (tot.year < 2000)], sig, sign)["ic_moyen"]
            r["ic_depuis_2000"] = ic_by_year(tot[tot.year >= 2000], sig, sign)["ic_moyen"]
        else:
            g = tot.groupby("apres_crise")["tr3"]
            r["rendement_apres_crise"] = round(float(g.median()[1]), 2); r["rendement_autres"] = round(float(g.median()[0]), 2)
            r["n_apres_crise"] = int(g.size()[1])
        rep["signaux"].append(r)

    # Tableaux de lecture : rendements réels totaux observés selon la décote, puis selon le rendement du dividende de départ
    def bucket(d, mask, extra):
        g = d[mask]["tr3"]
        return {"observations": int(len(g)), "mediane": round(float(g.median()), 2), "p10": round(float(g.quantile(.1)), 2),
                "p90": round(float(g.quantile(.9)), 2), "part_positive": round(float((g > 0).mean()), 3),
                "mediane_avant_2000": round(float(d[mask & (d.year < 2000)]["tr3"].median()), 2),
                "mediane_depuis_2000": round(float(d[mask & (d.year >= 2000)]["tr3"].median()), 2)} | per(d, mask) | extra

    def per(d, mask):                                      # détail par période : effectif, P10, médiane, P90, part positive
        out = {}
        for k, m in (("avant_2000", d.year < 2000), ("depuis_2000", d.year >= 2000)):
            g = d[mask & m]["tr3"]
            out |= {f"n_{k}": int(len(g)), f"p10_{k}": round(float(g.quantile(.1)), 2) if len(g) else None,
                    f"p90_{k}": round(float(g.quantile(.9)), 2) if len(g) else None,
                    f"part_positive_{k}": round(float((g > 0).mean()), 3) if len(g) else None}
        return out
    tab = []
    for lo, hi, lab in BUCKETS:
        mp = (hist.valo > lo) & (hist.valo <= hi)
        tab.append({"tranche": lab} | bucket(tot, (tot.valo > lo) & (tot.valo <= hi), {"mediane_prix_35_pays": round(float(hist[mp]["fwd3"].median()), 2)}))
    rep["tranches_valorisation"] = tab
    rep["tranches_dividende"] = [{"tranche": lab} | bucket(tot, (tot.dp > lo) & (tot.dp <= hi), {})
                                 for lo, hi, lab in [(0, 2, "moins de 2 %"), (2, 3, "2 à 3 %"), (3, 4, "3 à 4 %"), (4, 5, "4 à 5 %"), (5, 99, "plus de 5 %")]]

    # Modèles de rendement total attendu, comparés hors échantillon (walk-forward 1975+) sur le même échantillon.
    # « prix_valo » est le modèle de la v0.1 (prix seul, 35 pays) ; « bloc » lui ajoute le rendement du dividende de départ.
    pp = walk_forward(hist, ["valo"], first=1975, out="fwd3").rename(columns={"pred": "p_prix"})[["country", "year", "p_prix"]]
    base = tot.dropna(subset=["valo", "dp"]).merge(pp, on=["country", "year"])
    preds = {"prix_valo": base.assign(pred=base.p_prix),
             "prix_valo_plus_dividende": base.assign(pred=((1 + base.p_prix / 100) * (1 + base.dp / 100) - 1) * 100)}
    labels = {"prix_valo": "décote → prix (sans dividende, v0.1)", "prix_valo_plus_dividende": "décote → prix, + dividende actuel",
              "dividende": "rendement du dividende", "valo_total": "décote → rendement total", "valo_dividende": "décote + rendement du dividende"}
    for k, f in {"dividende": ["dp"], "valo_total": ["valo"], "valo_dividende": ["valo", "dp"]}.items():
        w = walk_forward(base, f, first=1975)[["country", "year", "pred"]]
        preds[k] = base.merge(w, on=["country", "year"])
    keys = None                                            # comparaison sur les mêmes pays-années pour tous les modèles
    for p in preds.values():
        k_ = set(zip(p.country, p.year)); keys = k_ if keys is None else keys & k_
    wf, errs = {}, {}
    for k, p in preds.items():
        p = p[[(c, t) in keys for c, t in zip(p.country, p.year)]].assign(obs=lambda d: d.tr3)
        ics = [spearmanr(g.pred, g.obs).statistic for _, g in p.groupby("year") if len(g) >= 8]
        late = [spearmanr(g.pred, g.obs).statistic for t, g in p.groupby("year") if len(g) >= 8 and t >= 2000]
        e = p.obs - p.pred
        errs[k] = e
        wf[k] = {"variables": labels[k], "ic_moyen": round(float(np.mean(ics)), 3), "part_annees_positives": round(float(np.mean(np.array(ics) > 0)), 3),
                 "ic_depuis_2000": round(float(np.mean(late)), 3), "erreur_absolue_mediane": round(float(e.abs().median()), 2),
                 "biais_median": round(float(-e.median()), 2), "observations": int(len(p)),
                 "periode": f"{int(p.year.min())}-{int(p.year.max())}"}
    rep["modeles"] = wf
    # Règle : modèle de niveau → plus petite erreur absolue médiane hors échantillon parmi ceux qui ne classent pas moins bien
    # les marchés que le modèle v0.1 (corrélation de rang au moins égale).
    ok = [k for k in wf if wf[k]["ic_moyen"] >= wf["prix_valo"]["ic_moyen"]]
    best = min(ok, key=lambda k: wf[k]["erreur_absolue_mediane"])
    rep["retenu"] = best
    fit = hist.dropna(subset=["valo"])
    X = np.c_[np.ones(len(fit)), fit["valo"].values]
    beta = np.linalg.lstsq(X, fit["fwd3"].values, rcond=None)[0]
    rep["modele_publie"] = {"principe": labels[best], "rendement_prix": {"constante": round(float(beta[0]), 4), "valo": round(float(beta[1]), 4),
                            "observations": int(len(fit))},
                            "ajout": "rendement total = (1 + rendement de prix attendu) × (1 + rendement du dividende actuel) − 1"
                                     if best == "prix_valo_plus_dividende" else None,
                            "residu_p10": round(float(errs[best].quantile(.1)), 2), "residu_p90": round(float(errs[best].quantile(.9)), 2),
                            "residus": "erreurs hors échantillon du modèle retenu (rendement observé − attendu)"}
    if best not in ("prix_valo", "prix_valo_plus_dividende"):
        raise SystemExit(f"modèle retenu {best} : publication à adapter")

    # Situation actuelle : dernier mois publié
    last = px.sort_values("date").groupby("country").tail(1)
    gap = pd.read_csv(RAW / "bis" / "credit_gap.csv").sort_values("TIME_PERIOD").groupby("BORROWERS_CTY").tail(1)
    gmap = {ISO.get(r.BORROWERS_CTY): float(r.OBS_VALUE) for r in gap.itertuples() if r.BORROWERS_CTY in ISO}
    cp = OUT / "crisis_proba.json"
    pmap = {r["country"]: r for r in json.loads(cp.read_text())["probabilites_2026"]} if cp.exists() else {}
    lo, hi = rep["modele_publie"]["residu_p10"], rep["modele_publie"]["residu_p90"]
    rows = []
    for r in last.itertuples():
        if pd.isna(r.valo):
            continue
        cg = gmap.get(r.country)
        e_px = float(beta[0] + beta[1] * r.valo)
        dv = dp_now.get(r.country)
        e_tot = ((1 + e_px / 100) * (1 + dv / 100) - 1) * 100 if dv is not None and best == "prix_valo_plus_dividende" else None
        tr = next(t for (a_, b_, lab), t in zip(BUCKETS, tab) if a_ < r.valo <= b_)
        pr = pmap.get(r.country, {})
        rows.append({"country": r.country, "pays": NOMS.get(r.country, r.country), "mois": r.date.strftime("%Y-%m"),
                     "valo": round(float(r.valo), 1), "repli": round(float(r.repli), 1), "credit_gap": None if cg is None else round(cg, 2),
                     "dividende": dv, "dividende_connu": "oui" if dv is not None else "non",
                     "source_dividende": dp_src.get(r.country),
                     "tranche": tr["tranche"], "mediane_historique": tr["mediane"], "part_positive_historique": tr["part_positive"],
                     "rendement_attendu_prix": round(e_px, 1),
                     "rendement_attendu": None if e_tot is None else round(e_tot, 1),
                     "attendu_bas": None if e_tot is None else round(e_tot + lo, 1),
                     "attendu_haut": None if e_tot is None else round(e_tot + hi, 1),
                     "proba_crise_24m": pr.get("proba_24m")})
    rows.sort(key=lambda r: (r["rendement_attendu"] is None, -(r["rendement_attendu"] if r["rendement_attendu"] is not None else r["rendement_attendu_prix"])))
    rep["situation"] = rows

    # Historique annuel par marché (décembre de chaque année) : point de départ et ce qui a suivi
    hh = y.dropna(subset=["valo"]).sort_values(["country", "year"])
    rep["historique"] = [{"country": r.country, "pays": NOMS.get(r.country, r.country), "annee": int(r.year), "valo": round(float(r.valo), 1),
                          "repli": None if pd.isna(r.repli) else round(float(r.repli), 1), "dividende": None if pd.isna(r.dp) else round(float(r.dp), 2),
                          "rendement_prix_3a": None if pd.isna(r.fwd3) else round(float(r.fwd3), 2),
                          "rendement_total_3a": None if pd.isna(r.tr3) else round(float(r.tr3), 2),
                          "tranche": next(lab for lo, hi, lab in BUCKETS if lo < r.valo <= hi)} for r in hh.itertuples()]
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v) for v in o]
        return None if isinstance(o, float) and not np.isfinite(o) else o
    rep = clean(rep)
    (OUT / "opportunities.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("meta", "signaux", "tranches_valorisation", "tranches_dividende", "modeles", "retenu", "modele_publie")},
                     ensure_ascii=False, indent=0)[:9000])
    for r in rows:
        print(r["pays"], r["mois"], r["valo"], r["dividende"], r["rendement_attendu_prix"], r["rendement_attendu"], r["attendu_bas"], r["attendu_haut"])


if __name__ == "__main__":
    main()
