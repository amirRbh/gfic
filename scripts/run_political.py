"""Risque politique et échéances électorales par pays (M9 v0.1).

Données (cache dans data/raw/, hors dépôt) :
  * Worldwide Governance Indicators de la Banque mondiale (édition 2026, données 1996-2025), API source 3 : six dimensions
    (estimation de -2,5 à +2,5), converties en rang centile mondial (0 = pire pays, 100 = meilleur) parmi tous les pays notés ;
  * prochaines élections nationales : Wikipedia, « List of next general elections » (législatives et présidentielles :
    dernière, prochaine, durée du mandat, parti au pouvoir), page enregistrée à la date du calcul ;
  * débuts de crise bancaire : Laeven & Valencia (2026) ; rendements des marchés : sortie du modèle M8 (opportunities.json).
Ce que le script publie :
  * par pays : rangs WGI actuels, variation sur 5 ans de la stabilité politique, prochaine échéance, points de risque et verdict ;
  * par échéance : une ligne par élection législative ou présidentielle à venir ;
  * deux tests sur le passé : la stabilité politique a-t-elle annoncé les crises bancaires (AUC à 2 ans) et les rendements des
    actions à 3 ans (corrélation de rang par année) ? Le verdict n'est pas pondéré par ces tests : il reste une grille lisible.
Grille de points (verdict) :
  * stabilité politique sous le 33e centile mondial : 2 points ; du 33e au 50e : 1 point ;
  * baisse de la stabilité d'au moins 10 rangs centiles en 5 ans : 1 point ;
  * qualité des institutions (moyenne efficacité de l'État, qualité de la réglementation, état de droit, contrôle de la
    corruption) sous le 50e centile : 1 point ;
  * élection nationale décisive dans les 12 mois : 1 point (législatives, ou présidentielle là où le président
    gouverne ; pas les présidences protocolaires ni les scrutins non concurrentiels) ;
  * 3 points ou plus : élevé ; 2 points : modéré ; 0 ou 1 : faible.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import pathlib
import re
import urllib.request

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "outputs"
PAYS = {"ARE": "Émirats arabes unis", "ARG": "Argentine", "AUS": "Australie", "AUT": "Autriche", "BEL": "Belgique", "BRA": "Brésil",
        "CAN": "Canada", "CHE": "Suisse", "CHL": "Chili", "CHN": "Chine", "COL": "Colombie", "CZE": "Tchéquie", "DEU": "Allemagne",
        "DNK": "Danemark", "ESP": "Espagne", "FIN": "Finlande", "FRA": "France", "GBR": "Royaume-Uni", "GRC": "Grèce",
        "HKG": "Hong Kong", "HUN": "Hongrie", "IDN": "Indonésie", "IND": "Inde", "IRL": "Irlande", "ISR": "Israël", "ITA": "Italie",
        "JPN": "Japon", "KOR": "Corée du Sud", "LUX": "Luxembourg", "MEX": "Mexique", "MYS": "Malaisie", "NLD": "Pays-Bas",
        "NOR": "Norvège", "NZL": "Nouvelle-Zélande", "POL": "Pologne", "PRT": "Portugal", "RUS": "Russie", "SAU": "Arabie saoudite",
        "SGP": "Singapour", "SWE": "Suède", "THA": "Thaïlande", "TUR": "Turquie", "USA": "États-Unis", "ZAF": "Afrique du Sud"}
WIKI = {"United Arab Emirates": "ARE", "Argentina": "ARG", "Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Brazil": "BRA",
        "Canada": "CAN", "Switzerland": "CHE", "Chile": "CHL", "China": "CHN", "Colombia": "COL", "Czech Republic": "CZE",
        "Czechia": "CZE", "Germany": "DEU", "Denmark": "DNK", "Spain": "ESP", "Finland": "FIN", "France": "FRA",
        "United Kingdom": "GBR", "Greece": "GRC", "Hong Kong": "HKG", "Hungary": "HUN", "Indonesia": "IDN", "India": "IND",
        "Ireland": "IRL", "Israel": "ISR", "Italy": "ITA", "Japan": "JPN", "South Korea": "KOR", "Luxembourg": "LUX",
        "Mexico": "MEX", "Malaysia": "MYS", "Netherlands": "NLD", "Norway": "NOR", "New Zealand": "NZL", "Poland": "POL",
        "Portugal": "PRT", "Russia": "RUS", "Saudi Arabia": "SAU", "Singapore": "SGP", "Sweden": "SWE", "Thailand": "THA",
        "Turkey": "TUR", "Türkiye": "TUR", "United States": "USA", "South Africa": "ZAF"}
DIMS = {"PV": "stabilité politique et absence de violence", "VA": "voix et responsabilité", "GE": "efficacité de l'État",
        "RQ": "qualité de la réglementation", "RL": "état de droit", "CC": "contrôle de la corruption"}
INSTIT = ["GE", "RQ", "RL", "CC"]
MOIS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
EQUITE = [("Dominant-party system", "système à parti dominant"), ("Alleged fraud", "fraudes alléguées"),
          ("One-party state", "parti unique"), ("Absolute monarchy", "monarchie absolue"),
          ("does not hold elections", "pas d'élections nationales"), ("sham elections", "élections de façade"),
          ("political suppression", "répression politique"), ("drug war", "guerre contre les cartels"), ("war", "guerre"),
          ("violence", "violences"), ("protests", "manifestations"), ("Authoritarian", "autoritaire"),
          ("Independent organs interference", "ingérence d'organes indépendants"),
          ("indirectly elected legislature", "assemblée élue indirectement"),
          ("indirect election to advisory", "élection indirecte d'un conseil consultatif")]
PRES_EXEC = {"USA", "FRA", "BRA", "MEX", "ARG", "CHL", "COL", "IDN", "KOR", "TUR", "POL"}   # président élu qui gouverne ou a un veto
NON_CONC = {"CHN", "ARE", "RUS", "SAU"}                                                     # scrutins non concurrentiels


def portee(iso: str, kind: str) -> str:
    if iso in NON_CONC:
        return "scrutin non concurrentiel"
    if kind == "présidentielle" and iso not in PRES_EXEC:
        return "chef d'État aux pouvoirs limités"
    return "décisive"


def get(url: str, path: pathlib.Path, ua: str = "Mozilla/5.0") -> bytes:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": ua})
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path.read_bytes()


def load_wgi() -> pd.DataFrame:
    """Estimations WGI de tous les pays notés, converties en rang centile mondial par dimension et par année."""
    rows = []
    for d in DIMS:
        url = f"https://api.worldbank.org/v2/country/all/indicator/GOV_WGI_{d}.EST?source=3&format=json&per_page=20000&date=1996:2030"
        js = json.loads(get(url, RAW / "worldbank" / f"wgi_{d}.json"))
        rows += [{"country": x["countryiso3code"], "year": int(x["date"]), "dim": d, "est": float(x["value"])}
                 for x in js[1] if x["value"] is not None and x["countryiso3code"]]
    w = pd.DataFrame(rows)
    w["rang"] = w.groupby(["dim", "year"])["est"].rank(pct=True, method="average") * 100
    return w


def parse_date(s: str) -> tuple[dt.date | None, str]:
    s = re.sub(r"\[[^\]]*\]", "", str(s)).strip()
    m = re.search(r"(\d{1,2}) ([A-Z][a-z]{2})[a-z]* (\d{4})", s)
    if m:
        return dt.date(int(m.group(3)), MOIS[m.group(2)], int(m.group(1))), "jour"
    m = re.search(r"([A-Z][a-z]{2})[a-z]* (\d{4})", s)
    if m and m.group(1) in MOIS:
        return dt.date(int(m.group(2)), MOIS[m.group(1)], 1), "mois"
    m = re.search(r"(\d{4})", s)
    if m:
        return dt.date(int(m.group(1)), 7, 1), "année"
    return None, "aucune"


def load_elections() -> tuple[pd.DataFrame, str]:
    p = RAW / "wikipedia" / "list_of_next_general_elections.html"
    html = get("https://en.wikipedia.org/wiki/List_of_next_general_elections", p).decode("utf-8")
    saved = dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
    rows = []
    for t in pd.read_html(io.StringIO(html)):
        if not isinstance(t.columns, pd.MultiIndex) or ("Country", "Country") not in t.columns:
            continue
        for _, r in t.iterrows():
            nom = re.sub(r"\[[^\]]*\]", "", str(r[("Country", "Country")])).strip()
            iso = WIKI.get(nom)
            if iso is None:
                continue
            for kind, lab in (("Legislative election", "législatives"), ("Presidential election", "présidentielle")):
                nxt, prec = parse_date(r[(kind, "Next")])
                last, _ = parse_date(r[(kind, "Last")])
                term = re.sub(r"\[[^\]]*\]", "", str(r[(kind, "Term")])).strip()
                rows.append({"country": iso, "type": lab, "prochaine": nxt, "precision": prec, "derniere": last,
                             "mandat_ans": int(term) if term.isdigit() else None,
                             "texte_prochaine": re.sub(r"\[[^\]]*\]", "", str(r[(kind, "Next")])).strip(),
                             "equite": None if pd.isna(r[("Fairness", "Fairness")]) else str(r[("Fairness", "Fairness")]),
                             "au_pouvoir": None if pd.isna(r[("In power now", "In power now")]) else str(r[("In power now", "In power now")])})
    return pd.DataFrame(rows).drop_duplicates(subset=["country", "type"]), saved


def fr_equite(s: str | None) -> str | None:
    if not s:
        return None
    parts = [p.strip().rstrip(".") for p in s.split(",")]
    return ", ".join(next((v for k, v in EQUITE if k.lower() in p.lower()), p) for p in parts)


def rows_type(dec: pd.DataFrame, nxt) -> str:
    """Types des élections décisives tenues le même jour que la prochaine (ex. présidentielle et législatives)."""
    return " et ".join(sorted(set(dec.loc[dec.prochaine == nxt.prochaine, "type"]), reverse=True))


def tests(w: pd.DataFrame) -> dict:
    """Ce que la stabilité politique a annoncé par le passé (pays du cockpit, années WGI)."""
    pv = w[(w.dim == "PV") & w.country.isin(PAYS)].pivot(index="country", columns="year", values="rang")
    years = sorted(pv.columns)
    long = pv.stack().rename("rang").reset_index()
    long["var5"] = [pv.loc[c, y] - pv.loc[c, y - 5] if (y - 5) in pv.columns and not pd.isna(pv.loc[c, y - 5]) else np.nan
                    for c, y in zip(long.country, long.year)]
    out = {}
    lv = pd.read_csv(ROOT / "research" / "crises" / "lv_1970_2025.csv")
    starts = {(r.country, int(r.start_year)) for r in lv.itertuples()}
    cr = long[long.year <= 2023].copy()
    cr["crise_2a"] = [int(any((c, y + k) in starts for k in (1, 2))) for c, y in zip(cr.country, cr.year)]
    cr["debut"] = [next((y + k for k in (1, 2) if (c, y + k) in starts), None) for c, y in zip(cr.country, cr.year)]
    for col, lab in (("rang", "niveau de stabilité"), ("var5", "variation sur 5 ans")):
        s = cr.dropna(subset=[col])
        hors = s[~s.debut.isin([2007, 2008])]
        if s.crise_2a.sum() >= 3:
            out[f"auc_crise_{col}"] = {"signal": lab, "auc": round(float(roc_auc_score(s.crise_2a, -s[col])), 3),
                                       "auc_hors_2007_2008": round(float(roc_auc_score(hors.crise_2a, -hors[col])), 3)
                                       if hors.crise_2a.sum() >= 3 else None,
                                       "crises": int(s[s.crise_2a == 1].drop_duplicates(["country", "debut"]).shape[0]),
                                       "crises_hors_2007_2008": int(hors[hors.crise_2a == 1].drop_duplicates(["country", "debut"]).shape[0]),
                                       "annees_avant_crise": int(s.crise_2a.sum()), "observations": int(len(s)),
                                       "lecture": "AUC > 0,5 : une stabilité plus faible (ou en baisse) a précédé plus souvent une crise bancaire dans les 2 ans"}
    opp = OUT / "opportunities.json"
    if opp.exists():
        h = pd.DataFrame(json.loads(opp.read_text())["historique"])[["country", "annee", "rendement_prix_3a", "rendement_total_3a"]]
        m = long.merge(h.rename(columns={"annee": "year"}), on=["country", "year"]).dropna(subset=["rendement_prix_3a"])
        for col, lab in (("rang", "niveau de stabilité"), ("var5", "variation sur 5 ans")):
            ics = []
            for y, g in m.dropna(subset=[col]).groupby("year"):
                if len(g) >= 8:
                    ics.append(spearmanr(g[col], g.rendement_prix_3a).statistic)
            if ics:
                out[f"ic_rendement_{col}"] = {"signal": lab, "ic_moyen": round(float(np.nanmean(ics)), 3),
                                              "annees_positives": round(float(np.mean(np.array(ics) > 0)), 2), "annees": len(ics),
                                              "observations": int(len(m.dropna(subset=[col]))),
                                              "lecture": "corrélation de rang, chaque année, entre la stabilité et le rendement de prix réel des 3 années suivantes"}
    out["periode"] = f"{years[0]}-{years[-1]}"
    return out


def main():
    today = dt.date.today()
    w = load_wgi()
    last = int(w.year.max())
    el, saved = load_elections()
    radar = {}
    rp = OUT / "cockpit" / "radar.json"
    if rp.exists():
        radar = {r["country"]: r.get("geopolitique") for r in json.loads(rp.read_text())["rows"]}
    rows, ech = [], []
    for iso, nom in PAYS.items():
        cur = w[(w.country == iso) & (w.year == last)].set_index("dim")
        old = w[(w.country == iso) & (w.year == last - 5)].set_index("dim")
        if "PV" not in cur.index:
            continue
        rg = {d: round(float(cur.loc[d, "rang"]), 1) if d in cur.index else None for d in DIMS}
        est = {d: round(float(cur.loc[d, "est"]), 2) if d in cur.index else None for d in DIMS}
        var = {d: round(float(cur.loc[d, "rang"] - old.loc[d, "rang"]), 1) if d in cur.index and d in old.index else None for d in DIMS}
        inst = [rg[d] for d in INSTIT if rg[d] is not None]
        inst_m = round(float(np.mean(inst)), 1) if inst else None
        e = el[el.country == iso]
        e = e.assign(portee=[portee(iso, k) for k in e.type])
        fut = e[e.prochaine.notna() & (e.prochaine >= today)].sort_values("prochaine")
        dec = fut[fut.portee == "décisive"]
        nxt = dec.iloc[0] if len(dec) else (fut.iloc[0] if len(fut) else None)
        mois = None if nxt is None else round((nxt.prochaine - today).days / 30.44, 1)
        pts, why = 0, []
        if rg["PV"] < 33:
            pts += 2; why.append("stabilité politique dans le tiers le plus bas du monde")
        elif rg["PV"] < 50:
            pts += 1; why.append("stabilité politique sous la médiane mondiale")
        if var["PV"] is not None and var["PV"] <= -10:
            pts += 1; why.append(f"stabilité en baisse de {abs(var['PV']):.0f} rangs centiles en 5 ans")
        if inst_m is not None and inst_m < 50:
            pts += 1; why.append("institutions sous la médiane mondiale")
        if mois is not None and mois <= 12 and nxt.portee == "décisive":
            pts += 1; why.append(f"{rows_type(dec, nxt)} dans {mois:.0f} mois")
        verdict = "élevé" if pts >= 3 else "modéré" if pts == 2 else "faible"
        eq = None if e.empty else fr_equite(e.equite.dropna().iloc[0] if e.equite.notna().any() else None)
        pouvoir = None if e.empty or not e.au_pouvoir.notna().any() else e.au_pouvoir.dropna().iloc[0]
        rows.append({"country": iso, "pays": nom, "annee_wgi": last,
                     **{f"rang_{d.lower()}": rg[d] for d in DIMS}, **{f"est_{d.lower()}": est[d] for d in DIMS},
                     **{f"var5_{d.lower()}": var[d] for d in DIMS},
                     "rang_institutions": inst_m, "geopolitique_radar": radar.get(iso),
                     "prochaine_election": None if nxt is None else nxt.prochaine.isoformat(),
                     "prochaine_election_type": None if nxt is None else " et ".join(sorted(
                         set((dec if nxt.portee == "décisive" else fut).loc[lambda q: q.prochaine == nxt.prochaine, "type"]), reverse=True)),
                     "prochaine_election_texte": None if nxt is None else nxt.texte_prochaine,
                     "prochaine_election_precision": None if nxt is None else nxt.precision,
                     "prochaine_election_portee": None if nxt is None else nxt.portee,
                     "mois_avant_election": mois,
                     "elections_12m": int(((dec.prochaine - today).apply(lambda x: x.days) <= 365).sum()) if len(dec) else 0,
                     "elections_nationales": "non" if e.empty or e.prochaine.isna().all() and e.derniere.isna().all() else "oui",
                     "equite_scrutin": eq, "au_pouvoir": pouvoir,
                     "points_risque": pts, "raisons": " ; ".join(why) if why else "aucun point de la grille",
                     "risque_politique": verdict})
        for r in e.itertuples():
            if r.prochaine is None or pd.isna(r.prochaine):
                continue
            m_ = round((r.prochaine - today).days / 30.44, 1)
            ech.append({"id": f"{iso}_{r.type}_{r.prochaine.isoformat()}", "country": iso, "pays": nom, "type": r.type,
                        "date": r.prochaine.isoformat(), "precision": r.precision, "texte": r.texte_prochaine,
                        "derniere": None if r.derniere is None or pd.isna(r.derniere) else r.derniere.isoformat(),
                        "mandat_ans": r.mandat_ans, "mois_restants": m_, "annee": r.prochaine.year, "portee": r.portee,
                        "horizon": "passée, date à confirmer" if m_ < 0 else "< 6 mois" if m_ <= 6 else "6-12 mois" if m_ <= 12
                        else "12-24 mois" if m_ <= 24 else "> 24 mois"})
    rows.sort(key=lambda r: (-r["points_risque"], r["rang_pv"]))
    for i, r in enumerate(rows, 1):
        r["rang_risque"] = i
    ech.sort(key=lambda r: r["date"])
    hist = w[w.country.isin(PAYS) & (w.dim == "PV")].sort_values(["country", "year"])
    histo = [{"country": r.country, "pays": PAYS[r.country], "annee": int(r.year), "rang_pv": round(float(r.rang), 1),
              "est_pv": round(float(r.est), 2)} for r in hist.itertuples()]
    rep = {"meta": {"modele": "M9 v0.1 — risque politique et échéances électorales",
                    "donnees": f"Banque mondiale, Worldwide Governance Indicators (édition 2026, {int(w.year.min())}-{last}, "
                               f"{w[w.year == last].country.nunique()} pays notés) ; Wikipedia, List of next general elections "
                               f"(page enregistrée le {saved}) ; Laeven & Valencia (2026)",
                    "date_calcul": today.isoformat(), "annee_wgi": last,
                    "rang": "rang centile mondial de l'estimation WGI (0 = pire pays noté, 100 = meilleur)",
                    "grille": "stabilité < 33e centile : 2 pts ; 33e-50e : 1 pt ; baisse ≥ 10 rangs en 5 ans : 1 pt ; institutions "
                              "< 50e centile : 1 pt ; élection nationale décisive dans les 12 mois : 1 pt ; ≥ 3 : élevé, 2 : modéré, 0-1 : faible",
                    "limite": "WGI : indicateurs agrégés d'enquêtes et d'experts, publiés une fois par an avec un an de retard, marges "
                              "d'erreur larges ; calendrier : dates prévues, souvent au mois près, élections anticipées possibles ; "
                              "scrutins non concurrentiels (Chine, Émirats, Russie, Arabie saoudite sans élections) et présidences "
                              "protocolaires : affichés, sans point électoral ; liste des présidences qui gouvernent fixée à la main",
                    "tests": tests(w)},
           "pays": rows, "echeances": ech, "historique": histo}
    (OUT / "political.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(rep["meta"]["tests"], ensure_ascii=False, indent=1))
    for r in rows:
        print(r["country"], r["risque_politique"], r["points_risque"], r["rang_pv"], r["var5_pv"], r["rang_institutions"],
              r["prochaine_election"], r["prochaine_election_type"], r["mois_avant_election"], r["raisons"])
    print(len(ech), "échéances")


if __name__ == "__main__":
    main()
