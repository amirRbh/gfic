"""Exporte les sorties validées du GFIC au format du cockpit en ligne : un fichier JSON {rows, meta} par jeu.
Le meta embarque ce script et la référence du moteur, pour que chaque chiffre reste traçable et rejouable."""
import hashlib
import json
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from gfic.config import settings  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

OUT = settings.outputs_dir / "cockpit"
OUT.mkdir(parents=True, exist_ok=True)
code = pathlib.Path(__file__).read_text(encoding="utf-8")
sha = hashlib.sha256((ROOT / "research" / "assumptions.yaml").read_bytes()).hexdigest()[:12]
base_meta = [{"label": "export_cockpit.py", "value": code, "type": "code", "lang": "python"},
             {"label": "Moteur", "value": "GFIC backend/gfic/models (v0.1.0), sorties de scripts/run_models.py"},
             {"label": "Registre d'hypothèses", "value": f"research/assumptions.yaml v0.1.0, sha {sha}"}]


def dump(name, rows, extra=()):
    (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": base_meta + list(extra)}, ensure_ascii=False, default=float),
                                      encoding="utf-8")
    print(name, len(rows))


def out(name):
    return json.loads((settings.outputs_dir / f"{name}.json").read_text(encoding="utf-8"))["rows"]


crises = yaml.safe_load((ROOT / "research" / "crises" / "crises.yaml").read_text(encoding="utf-8"))
CLS = {"systemic_crisis": "Crise systémique", "non_systemic_crisis": "Crise non systémique", "market_stress": "Stress de marché"}
dump("crises", [{
    "id": c["id"], "nom": c["name"], "debut": c["start_year"], "fin": c["end_year"], "region": c["region"],
    "pays": ", ".join(c["countries"]), "types": ", ".join(c["types"]), "classification": CLS[c["classification"]],
    "severite": c["severity"], "couverture": c["severity_coverage"], "perte_pib": c["metrics"]["output_loss_pct_gdp"],
    "cout_budgetaire": c["metrics"]["fiscal_cost_pct_gdp"], "krach_actions": c["metrics"]["equity_drawdown_pct"],
    "statut_chiffres": c["metrics"]["status"], "declencheur": c["F_declencheur"], "transmission": c["G_mecanismes_transmission"],
    "contagion": c["H_contagion_internationale"], "reponse": c["I_reponses_publiques"], "repartition": c["K_repartition_pertes_gains"],
    "lecons": c["L_lecons_surveillance"], "sources": " ; ".join(c["sources"])} for c in crises],
    [{"label": "Source", "value": "research/crises/crises.yaml (atlas GFIC, 60 épisodes)"}])

seeds = yaml.safe_load((ROOT / "research" / "seeds" / "observations_2026.yaml").read_text(encoding="utf-8"))
dump("observations", [{k: s.get(k) for k in ("id", "value", "unit", "status", "observation_period", "published", "source", "url")} for s in seeds])

traj = out("scenario_trajectories")
keep = ["scenario", "annee"] + [k for k in traj[0] if k.endswith(("_p10", "_p50", "_p90", "_mean"))]
dump("trajectoires", [{k: r[k] for k in keep} for r in traj])
dump("transitions", out("regime_occupancy"))
dump("evenements", out("tail_events"))
dump("sensibilite_dette", out("sensitivity_public_debt"))
dump("sensibilite_richesse", out("sensitivity_wealth_top1"))
dump("technologie", out("tech_pathways"))
dump("stress_dette", out("debt_stress_tests"))
dump("validation", out("validation"))
dump("theses", [{"id": t["id"], "classe": t["asset_class"], "mecanisme": t["mechanism"], "indicateurs": ", ".join(t["supporting_indicators"]),
                 "dep_A": t["scenario_dependency"]["A"], "dep_B": t["scenario_dependency"]["B"], "dep_C": t["scenario_dependency"]["C"],
                 "pertinence": t["conditional_relevance"], "valorisation": t["valuation"], "risques": " ; ".join(t["risks"]),
                 "contre_arguments": " ; ".join(t["counterarguments"]), "confiance": t["confidence"]} for t in out("investment_theses")])
cat = yaml.safe_load((ROOT / "research" / "indicators.yaml").read_text(encoding="utf-8"))
st = Store()
ingested = set(st.con.execute("SELECT DISTINCT indicator_id FROM observation WHERE value IS NOT NULL").df()["indicator_id"])
dump("catalogue", [{"id": c["id"], "famille": c["family"], "nom_famille": c["family_name"], "indicateur": c["name"], "unite": c["unit"],
                    "frequence": c["frequency"], "source": c["primary_source"], "acces": c["retrieval"]["connector"], "code": c["retrieval"]["code"],
                    "priorite": c["priority"], "ingere": "oui" if c["id"] in ingested else "non"} for c in cat])
prov = st.con.execute("""SELECT source_id AS source, status AS statut, count(*) AS appels FROM (
    SELECT *, row_number() OVER (PARTITION BY url ORDER BY retrieved_at DESC) rn FROM provenance) WHERE rn = 1
    GROUP BY 1, 2 ORDER BY 1, 2""").df()   # état actuel : dernier appel de chaque URL
dump("etat_donnees", prov.to_dict("records"))
bt = json.loads((settings.outputs_dir / "backtest.json").read_text(encoding="utf-8"))
mrows = []
for pname, pv in bt.get("panels", {}).items():
    for h, rep in pv["horizons"].items():
        if "models" not in rep: continue
        mrows.append({"id": f"{pname}|{h}|benchmark", "panel": pname, "horizon": h, "modele": f"benchmark ({pv['benchmark']})",
                      "auc": rep["benchmark"]["auc"], "brier": None, "precision": rep["benchmark"]["precision"], "rappel": rep["benchmark"]["recall"],
                      "bruit_signal": rep["benchmark"]["noise_to_signal"], "evenements": rep["debuts_de_crise"], "observations": rep["obs_hors_echantillon"],
                      "deploye": "référence"})
        for m, v in rep["models"].items():
            mrows.append({"id": f"{pname}|{h}|{m}", "panel": pname, "horizon": h, "modele": m, "auc": v["auc"], "brier": v["brier"],
                          "precision": v["precision"], "rappel": v["recall"], "bruit_signal": v["noise_to_signal"],
                          "evenements": rep["debuts_de_crise"], "observations": rep["obs_hors_echantillon"], "deploye": "oui" if v["beats_benchmark"] else "non"})
src_lv = [{"label": "Cible", "value": bt["meta"]["target"]}, {"label": "Limite", "value": bt["meta"]["limit"]}]
dump("backtest", mrows, src_lv)
dump("robustesse", bt.get("robustesse_benchmark_24m", []), src_lv)
dump("signal_credit", bt.get("signal_2026", {}).get("rows", []), src_lv + [{"label": "Règle", "value": bt.get("signal_2026", {}).get("note", "")}])
cd = json.loads((settings.outputs_dir / "country_debt.json").read_text(encoding="utf-8"))
dump("dette_pays", cd["rows"], [{"label": "Méthode", "value": cd["meta"]["method"]},
                                {"label": "Pays exclus", "value": json.dumps(cd["meta"]["skipped"], ensure_ascii=False)}])
cdp = json.loads((settings.outputs_dir / "country_debt_paths.json").read_text(encoding="utf-8"))["rows"]
dump("dette_pays_trajectoires", [r for r in cdp if r["test"] in ("base", "choc_combine", "taux_+200pb", "fan")])
rd = json.loads((settings.outputs_dir / "radar.json").read_text(encoding="utf-8"))
dump("radar", rd["rows"], [{"label": "Note", "value": rd["meta"]["note"]}])
wid = st.con.execute("""SELECT indicator_id, country, year(period_end) AS annee, value FROM observation
    WHERE indicator_id IN ('wealth_share_top1','wealth_share_top10','wealth_share_bottom50','wealth_share_top01')
    AND country IN ('WLD_PPP','USA','CHN','FRA','IND','BRA','DEU','GBR','RUS','ZAF') AND year(period_end) >= 1980 AND value IS NOT NULL""").df()
wide = wid.pivot_table(index=["country", "annee"], columns="indicator_id", values="value").reset_index()
dump("richesse_historique", [{k: (None if (isinstance(v, float) and v != v) else (round(v, 2) if isinstance(v, float) else v))
                              for k, v in r.items()} for r in wide.to_dict("records")],
     [{"label": "Source", "value": "World Inequality Database, archive complète (wid.world/bulk_download), parts converties en %"}])

# Écart de crédit américain : millésimes ALFRED (temps réel) contre données révisées
rt_path = settings.outputs_dir / "realtime_us.json"
if rt_path.exists():
    rt = json.loads(rt_path.read_text())
    sm = rt["summary"]
    dump("temps_reel_us", rt["rows"], [
        {"label": "Source", "value": "FRED / ALFRED : CMDEBT (dette des ménages, Z.1) et GDP, millésime en vigueur à chaque date"},
        {"label": "Méthode", "value": "Ratio dette des ménages / PIB, écart à la tendance HP unilatérale (λ = 400 000)"},
        {"label": "Résumé", "value": f"corrélation {sm['correlation_ecarts']}, révision moyenne {sm['revision_moyenne_absolue_pts']} pt, accord de zone BIS {sm['accord_de_zone_bis']}"},
        {"label": "Limite", "value": sm["limite"]}])
