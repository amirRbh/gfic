"""Extrait la table A1 (dates et coûts des crises bancaires systémiques 1970-2025) du document de travail
du FMI « Systemic Banking Crises Database: 1970-2025 » (WP/2026/094) vers research/crises/lv_1970_2025.csv."""
import csv, pathlib, re, sys
import pycountry

ROOT = pathlib.Path(__file__).resolve().parents[1]
txt = (ROOT / "data/raw/manual/lv2026.txt").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(txt) if "Table A1. Banking Crises Dates" in l)
end = next(i for i, l in enumerate(txt) if "Table A2. Banking Crisis Policy Responses" in l)
ROW = re.compile(r"^\s*([A-Za-zÀ-ÿ’'\.\-\(\), ]+?)\s*(\d/)?\s+(\d{4})\s+(\d{4})\s*(\d/)?\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")
FIX = {"Bosnia and Herzegovina": "BIH", "Central African Republic": "CAF", "Congo, Dem. Rep. of": "COD", "Congo, Rep. of": "COG",
       "Republic of the Congo": "COG", "Republic of Congo": "COG", "Democratic Republic of Congo": "COD", "Democratic Republic of the Congo": "COD", "Côte d’Ivoire": "CIV", "Cote d'Ivoire": "CIV",
       "Russia": "RUS", "Korea": "KOR", "Kyrgyz Republic": "KGZ", "Slovak Republic": "SVK", "Lao PDR": "LAO", "Vietnam": "VNM",
       "Macedonia, FYR": "MKD", "North Macedonia": "MKD", "Cape Verde": "CPV", "Swaziland": "SWZ", "Turkey": "TUR", "Türkiye": "TUR",
       "São Tomé and Príncipe": "STP", "Sao Tome and Principe": "STP", "Guinea-Bissau": "GNB", "Guinea Bissau": "GNB", "Bolivia": "BOL",
       "Venezuela": "VEN", "Tanzania": "TZA", "Moldova": "MDA", "Iceland": "ISL", "Czech Republic": "CZE", "United States": "USA",
       "United Kingdom": "GBR", "Gambia, The": "GMB", "Yemen": "YEM", "Taiwan": "TWN", "China, P.R.": "CHN", "China": "CHN"}

def iso3(name):
    n = name.strip().rstrip(",")
    if n in FIX: return FIX[n]
    try: return pycountry.countries.lookup(n).alpha_3
    except LookupError:
        try: return pycountry.countries.search_fuzzy(n)[0].alpha_3
        except LookupError: return None

num = lambda s: None if s.strip(".…") == "" else float(s.replace(",", ""))
rows, prefix, unmatched, skipped = [], "", [], []
for line in txt[start:end]:
    if not line.strip() or "INTERNATIONAL MONETARY FUND" in line or "IMF WORKING PAPERS" in line: continue
    note = bool(re.search(r"\s\d/(?=\s|$)", line))
    line = re.sub(r"\s\d/(?=\s|$)", "", line)   # renvois de bas de tableau (ex. « 5/ » = crise en cours ou cas limite)
    m = ROW.match(line)
    if m:
        name = re.sub(r"^Country\s+Start\s+End\s+", "", (prefix + " " + m[1]).strip()); prefix = ""
        code = iso3(name)
        if not code: unmatched.append(name)
        rows.append({"country_name": name, "country": code, "start_year": int(m[3]), "end_year": int(m[4]),
                     "output_loss_pct_gdp": num(m[6]), "fiscal_cost_pct_gdp": num(m[7]), "peak_liquidity": num(m[8]),
                     "peak_npl": num(m[9]), "footnote": note})
    elif re.search(r"\b(19|20)\d\d\b", line):
        skipped.append(line.strip())
    elif re.match(r"^\s*[A-Za-zÀ-ÿ’'\.\-\(\), ]+\s*$", line) and len(line.strip()) < 40 and line.strip() not in ("Country", "Start End"):
        prefix = line.strip()
# Lignes à colonnes manquantes : relues à la main dans le PDF (alignement des colonnes vérifié visuellement)
MANUAL = [("Lebanon", "LBN", 2019, 2023, 133.5, None, None, 15.0), ("Moldova", "MDA", 2014, 2018, None, 11.7, 24.7, 16.4),
          ("Sri Lanka", "LKA", 2023, None, 5.9, 1.4, 2.4, 11.5), ("Vietnam", "VNM", 2022, None, 0.0, None, None, 5.85)]
for n, c, a, b, ol, fc, pl, npl in MANUAL:
    rows.append({"country_name": n, "country": c, "start_year": a, "end_year": b, "output_loss_pct_gdp": ol, "fiscal_cost_pct_gdp": fc,
                 "peak_liquidity": pl, "peak_npl": npl, "footnote": n in ("Sri Lanka", "Vietnam")})
skipped = [l for l in skipped if not l.startswith(tuple(m[0] for m in MANUAL))]
rows.sort(key=lambda r: (r["country_name"], r["start_year"]))
out = ROOT / "research/crises/lv_1970_2025.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "épisodes ; pays non reconnus :", unmatched)
print("lignes avec année non lues :", *skipped, sep="\n  ")
