# GFIC — Global Financial Intelligence Cockpit

Plateforme d'analyse et de prévision du système financier mondial : crises 1980-2026, vulnérabilités systémiques, dette, richesse, technologie, scénarios 2027-2056 et implications d'investissement. Chaque chiffre porte son statut (observé, projection officielle, hypothèse, sortie de modèle, manquant) et sa provenance.

## État au 13 décembre 2026 (v0.2 — données réelles)

| Composant | État | Vérifié par |
|---|---|---|
| Fondation de recherche (méthodologie, 158 indicateurs en 10 familles, sources, schéma, specs, validation, roadmap) | livré | `docs/`, `research/indicators.yaml` |
| Atlas des crises : 60 épisodes 1980-2026, fiches A-L, sévérité calculée (borne basse + couverture) | livré | `research/crises/crises.yaml` |
| Ingestion : 8 connecteurs (FMI, BIS, Banque mondiale, FRED, OCDE, BCE, WID, OWID), provenance SHA-256, millésimes anti-biais rétrospectif, score qualité, journal d'erreurs, instantanés Parquet | livré, testé | 14 tests ; ingestion réelle OWID : 48 306 observations |
| Ingestion réelle | **faite** : FMI, BIS (API v1), Banque mondiale, FRED (CSV public), BCE, WID (archive complète), OWID — ≈ 1 million d'observations, 83 indicateurs sur 158, 11 500 séries notées | `scripts/ingest.py`, `data/snapshots/` |
| Base des crises du FMI | Laeven & Valencia (2026), WP/2026/094 : 164 crises 1970-2025 extraites ; 39 chiffres de l'atlas corrigés | `scripts/parse_lv.py`, `research/crises/verification_lv.yaml` |
| M2 dette (identité, 9 stress tests, éventail stochastique) | livré, testé | identité exacte à 1e-9 |
| M3 richesse W(i,t), M4 technologie (3 trajectoires), M5 contagion (Eisenberg-Noe, ventes forcées, DebtRank) | livré, testé | `tests/test_models.py` |
| M7 scénarios (Markov 3 régimes, crises endogènes, résolution de dette, 6 queues de risque, sensibilités) | livré | validé contre le FMI (dette 2029 : 99,5 vs 100) |
| M1 alerte précoce | **backtest réel** : aucun modèle multivarié ne bat l'écart de crédit BIS (AUC 0,72 contre < 0,55) → non déployés ; écart de crédit robuste hors 2008 (AUC 0,62) | `data/outputs/backtest.json` |
| Test en temps réel (ALFRED) | écart de crédit des ménages américains recalculé avec les données publiées à chaque trimestre 1999-2026 : corrélation 0,99 avec la version révisée, seuil de 2 points franchi au T4 2001 dans les deux cas | `scripts/run_realtime_us.py`, `data/outputs/realtime_us.json` |
| Probabilité de crise par pays (M1 v0.3) | logit sur l'écart de crédit BIS (43 pays), gain de Brier de 5,4 % sur la fréquence naïve en walk-forward 1995-2023, mais négatif hors 2006-2008 ; cycle mondial, immobilier, croissance du crédit testés et écartés ; intervalle par bootstrap des pays | `scripts/run_crisis_proba.py`, `data/outputs/crisis_proba.json` |
| Opportunités (M8 v0.2) | Rendements réels totaux à 3 ans, dividendes compris (Macrohistory JST + Siblis Research, 19 marchés 1950-2022 ; prix seul sur 35 marchés) : le rendement du dividende classe le mieux les marchés (corrélation de rang 0,16) devant la décote (0,09), mais aucun des deux depuis 2000 ; rendement total attendu = prix attendu + dividende actuel | `scripts/run_opportunities.py`, `data/outputs/opportunities.json` |
| Dette par pays (28 économies) | projections FMI 2026-2031 + stress + éventail historique ; 4 pays exclus avec motif | `scripts/run_country_models.py` |
| Radar systémique | 32 économies, 9 dimensions sur 10 renseignées | `data/outputs/radar.json` |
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

Variables : `FRED_API_KEY`, à mettre dans un fichier `.env` à la racine (modèle : `.env.example` ; `.env` est exclu du dépôt). Sans clé, le CSV public de la FRED est utilisé, sans millésimes ALFRED, `GFIC_DATA_DIR`, `GFIC_QUALITY_THRESHOLD` (60 par défaut).
Fichiers manuels attendus dans `data/raw/manual/` : `laeven_valencia_2018.xlsx` (FMI), `JSTdatasetR6.xlsx`, `pwt100.xlsx`, `ie_data.xls` (Shiller).

## Structure

```
docs/            fondation de recherche (00 audit → 08 roadmap)
research/        catalogue d'indicateurs, atlas des crises, graines observées, registre d'hypothèses, thèses
backend/gfic/    ingestion · validation · storage · indicators · models (M1-M7, radar, investissement) · api
scripts/         ingest · run_models · run_backtest · export_cockpit
frontend/        Next.js 15 + TypeScript + Tailwind + Recharts (12 sections)
cockpit/         page du cockpit en ligne (v0.1 ; la version en ligne, 12 onglets v0.2, est servie depuis l'artifact Claude)
```

## Règles non négociables
Aucune donnée inventée ; statut et provenance sur chaque valeur ; projections publiées avec intervalles ; un score composite n'est jamais une probabilité ; un modèle qui ne bat pas un benchmark simple n'est pas déployé ; aucun signal d'achat ou de vente.
