"""Exporte les probabilités de crise par pays (M1 v0.3 et M1-L), le krach boursier (M10), les opportunités (M8) et le risque politique (M9) au format du
cockpit : {rows, meta}.

Le meta embarque les scripts qui ont produit les chiffres, pour qu'ils restent traçables et rejouables.
Lancer d'abord scripts/run_crisis_proba.py, run_crisis_long.py, run_crash.py, run_opportunities.py puis run_political.py.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTS = ROOT / "data" / "outputs"
OUT = OUTS / "cockpit"
OUT.mkdir(parents=True, exist_ok=True)


def code(name):
    return {"label": name, "value": (ROOT / "scripts" / name).read_text(encoding="utf-8"), "type": "code", "lang": "python"}


def dump(name, rows, meta):
    (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta}, ensure_ascii=False), encoding="utf-8")
    print(name, len(rows))


cp = json.loads((OUTS / "crisis_proba.json").read_text(encoding="utf-8"))
op = json.loads((OUTS / "opportunities.json").read_text(encoding="utf-8"))
m_cp = [code("run_crisis_proba.py"), code("export_cockpit_signaux.py"),
        {"label": "Cible", "value": cp["meta"]["cible"]}, {"label": "Méthode", "value": cp["meta"]["methode"]},
        {"label": "Limite", "value": cp["meta"]["limite"]}, {"label": "Verdict", "value": cp["verdict"]}]
m_op = [code("run_opportunities.py"), code("export_cockpit_signaux.py"),
        {"label": "Résultat mesuré", "value": op["meta"]["resultat"]}, {"label": "Données", "value": op["meta"]["donnees"]},
        {"label": "Limite", "value": op["meta"]["limite"]},
        {"label": "Couverture", "value": f"rendement total : {op['meta']['pays_rendement_total']} pays, {op['meta']['annees_rendement_total']}, "
                                         f"{op['meta']['observations_rendement_total']} observations ; prix seul : {op['meta']['pays_prix']} pays"},
        {"label": "Raccord des dividendes", "value": json.dumps(op["meta"]["raccord_dividendes"], ensure_ascii=False)},
        {"label": "Dividende actuel", "value": f"{op['meta']['dividende_actuel_source']} — fiches au {op['meta']['dividende_actuel_date']}, "
                                               f"{op['meta']['dividende_actuel_marches']} marchés"},
        {"label": "Comparaison MSCI / Siblis", "value": json.dumps(op["meta"]["comparaison_msci_siblis"], ensure_ascii=False)}]

dump("proba_crise_historique", cp["historique"], m_cp + [{"label": "Lecture", "value": "proba : probabilité relue avec le modèle d'aujourd'hui (rétrospective) ; proba_epoque : prévision faite à l'époque avec les seules crises déjà connues (fin T2, 1995-2023)"}])
dump("proba_crise", cp["probabilites_2026"], m_cp + [{"label": "Modèle publié", "value": json.dumps(cp["modele_publie"], ensure_ascii=False)}])
val = [{"id": f"{i}", **{k: (", ".join(v) if isinstance(v, list) else v) for k, v in r.items()}} for i, r in enumerate(cp["comparaisons"])]
for r in val:   # l'AUC d'une fréquence constante n'a pas de sens
    if r["modele"] == "naif":
        r["auc"] = None
dump("proba_crise_tests", val, m_cp + [{"label": "Service de la dette", "value": cp["service_dette"]["note"]}])
cal = [{"quartile": i + 1, **r} for i, r in enumerate(cp.get("calibration", []))]
dump("proba_crise_calibration", cal, m_cp)
dump("frequence_zones", cp["frequences_par_zone"], m_cp)
dump("opportunites", op["situation"], m_op + [{"label": "Modèle publié", "value": json.dumps(op["modele_publie"], ensure_ascii=False)}])
dump("opportunites_signaux", op["signaux"], m_op)
dump("opportunites_tranches", op["tranches_valorisation"], m_op)
dump("opportunites_tranches_dividende", op["tranches_dividende"], m_op)
dump("opportunites_historique", op["historique"], m_op)
mods = [{"modele": k, **{kk: (", ".join(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()}, "retenu": "oui" if k == op["retenu"] else "non"}
        for k, v in op["modeles"].items()]
dump("opportunites_modeles", mods, m_op)

po = json.loads((OUTS / "political.json").read_text(encoding="utf-8"))
m_po = [code("run_political.py"), code("export_cockpit_signaux.py"),
        {"label": "Modèle", "value": po["meta"]["modele"]}, {"label": "Données", "value": po["meta"]["donnees"]},
        {"label": "Rang", "value": po["meta"]["rang"]}, {"label": "Grille", "value": po["meta"]["grille"]},
        {"label": "Limite", "value": po["meta"]["limite"]}, {"label": "Date du calcul", "value": po["meta"]["date_calcul"]}]
dump("politique", po["pays"], m_po)
dump("politique_echeances", po["echeances"], m_po)
dump("politique_historique", po["historique"], m_po)
tests = [{"test": k, **v} for k, v in po["meta"]["tests"].items() if isinstance(v, dict)]
dump("politique_tests", tests, m_po + [{"label": "Période", "value": po["meta"]["tests"]["periode"]}])

cl = json.loads((OUTS / "crisis_long.json").read_text(encoding="utf-8"))
m_cl = [code("run_crisis_long.py"), code("export_cockpit_signaux.py"),
        {"label": "Modèle", "value": cl["meta"]["modele"]}, {"label": "Variables", "value": cl["meta"]["variables"]},
        {"label": "Données", "value": cl["meta"]["donnees"]},
        {"label": "Coefficients par point", "value": json.dumps(cl["meta"]["coefficients_par_point"], ensure_ascii=False)},
        {"label": "Limite", "value": cl["meta"]["limite"]}]
dump("proba_crise_longue", cl["probabilites"], m_cl)
dump("proba_crise_longue_tests", [{"id": f"{i}", **r} for i, r in enumerate(cl["tests"])], m_cl)

kr = json.loads((OUTS / "crash.json").read_text(encoding="utf-8"))
m_kr = [code("run_crash.py"), code("export_cockpit_signaux.py"),
        {"label": "Modèle", "value": kr["meta"]["modele"]}, {"label": "Définition", "value": kr["meta"]["definition"]},
        {"label": "Données", "value": kr["meta"]["donnees"]}, {"label": "Méthode", "value": kr["meta"]["methode"]},
        {"label": "Coefficients par point", "value": json.dumps(kr["meta"]["coefficients_par_point"], ensure_ascii=False)},
        {"label": "Limite", "value": kr["meta"]["limite"]}]
dump("krach", kr["probabilites"], m_kr)
kt = [dict(r) for r in kr["tests"]]
for r in kt:   # l'AUC d'une fréquence passée n'a pas de sens
    if r["modele"] == "naif":
        for k in ("auc", "auc_hors_2007_2008", "auc_1985_1999", "auc_depuis_2000"):
            r[k] = None
dump("krach_tests", kt, m_kr)
dump("krach_calibration", kr["calibration"], m_kr)
dump("krach_historique", kr["historique"], m_kr)
dump("krach_annees", kr["annees"], m_kr)
