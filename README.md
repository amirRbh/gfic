# GFIC — Global Financial Intelligence Cockpit

Plateforme d'analyse et de prévision du système financier mondial : crises 1980-2026, vulnérabilités systémiques, dette, richesse, technologie, scénarios 2027-2056 et implications d'investissement. Chaque chiffre porte son statut (observé, projection officielle, hypothèse, sortie de modèle, manquant) et sa provenance.

## État au 13 décembre 2026 (v0.1)

| Composant | État | Vérifié par |
|---|---|---|
| Fondation de recherche (méthodologie, 158 indicateurs en 10 familles, sources, schéma, specs, validation, roadmap) | livré | `docs/`, `research/indicators.yaml` |
| Atlas des crises : 60 épisodes 1980-2026, fiches A-L, sévérité calculée (borne basse + couverture) | livré | `research/crises/crises.yaml` |
| Ingestion : 8 connecteurs (FMI, BIS, Banque mondiale, FRED, OCDE, BCE, WID, OWID), provenance SHA-256, millésimes anti-biais rétrospectif, score qualité, journal d'erreurs, instantanés Parquet | livré, testé | 14 tests ; ingestion réelle OWID : 48 306 observations |
| Ingestion des sources institutionnelles | **bloquée** : hôtes non autorisés dans l'environnement | `docs/00_audit.md` (liste des domaines) |
| M2 dette (identité, 9 stress tests, éventail stochastique) | livré, testé | identité exacte à 1e-9 |
| M3 richesse W(i,t), M4 technologie (3 trajectoires), M5 contagion (Eisenberg-Noe, ventes forcées, DebtRank) | livré, testé | `tests/test_models.py` |
| M7 scénarios (Markov 3 régimes, crises endogènes, résolution de dette, 6 queues de risque, sensibilités) | livré | validé contre le FMI (dette 2029 : 99,5 vs 100) |
| M1 alerte précoce (logit, RF, XGBoost, Cox, walk-forward, règle de déploiement) | codé et testé sur panel synthétique ; **aucune performance publiée** tant que les données réelles manquent | `scripts/run_backtest.py` |
| Radar systémique | codé, en attente de données | `models/radar.py` |
| API FastAPI (17 routes) + frontend Next.js 12 sections | livré, build OK | `tests/test_api.py`, `next build` |

## Premiers résultats (conditionnels au registre d'hypothèses v0.1.0)

| Scénario | Dette publique mondiale 2056 (médiane, P10-P90) | Croissance 2056 | Top 1 % de la richesse 2056 | P(≥ 1 crise systémique d'ici 2056) |
|---|---|---|---|---|
| A — Optimiste | 71 % (62-86) | 3,6 % | 34 % | 49 % |
| B — Central | 146 % (128-175) | 2,3 % | 45 % | 79 % |
| C — Pessimiste | 233 % (159-352) | 0,6 % | 48 % | 97 % |
| Ensemble (transitions) | 139 % (95-193) | 2,5 % | 43 % | 79 % |

Départ : dette publique 95,1 % du PIB (IIF, T3 2026), top 1 % = 37 % de la richesse (World Inequality Report 2026). Contrôles publiés : croissance 2027 du scénario central inférieure de 0,4 point à celle du FMI.

## Démarrage

```bash
make install         # dépendances Python et Node
make all             # catalogue, crises, ingestion, dérivés, modèles, backtest, export
make api             # http://localhost:8000/docs
make web             # http://localhost:3000
make test            # 37 tests
```

Variables : `FRED_API_KEY` (gratuite), `GFIC_DATA_DIR`, `GFIC_QUALITY_THRESHOLD` (60 par défaut).
Fichiers manuels attendus dans `data/raw/manual/` : `laeven_valencia_2018.xlsx` (FMI), `JSTdatasetR6.xlsx`, `pwt100.xlsx`, `ie_data.xls` (Shiller).

## Structure

```
docs/            fondation de recherche (00 audit → 08 roadmap)
research/        catalogue d'indicateurs, atlas des crises, graines observées, registre d'hypothèses, thèses
backend/gfic/    ingestion · validation · storage · indicators · models (M1-M7, radar, investissement) · api
scripts/         ingest · run_models · run_backtest · export_cockpit
frontend/        Next.js 15 + TypeScript + Tailwind + Recharts (12 sections)
cockpit/         page du cockpit en ligne (artifact Claude) alimentée par data/outputs/cockpit
```

## Règles non négociables
Aucune donnée inventée ; statut et provenance sur chaque valeur ; projections publiées avec intervalles ; un score composite n'est jamais une probabilité ; un modèle qui ne bat pas un benchmark simple n'est pas déployé ; aucun signal d'achat ou de vente.
