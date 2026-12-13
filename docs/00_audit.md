# Phase 0 — Audit de l'environnement (13 décembre 2026)

## Objectif
Établir ce qui est disponible avant de construire, pour ne rien promettre qui n'ait pas été testé.

## Constat

| Élément | État | Conséquence |
|---|---|---|
| Dépôt existant | Aucun dépôt GFIC. Seul existant : un cockpit Claude (artifact « Cockpit des crises financières 1980–2056 ») alimenté par des données compilées à la main et un Monte Carlo simple | Le GFIC part de zéro. Le cockpit existant sera remplacé par une version alimentée par les sorties validées du GFIC |
| Python | 3.13 ; pandas, polars, numpy, scipy, statsmodels, scikit-learn, xgboost, lifelines, networkx, duckdb, pyarrow, fastapi, httpx installés | Stack backend conforme au cahier des charges |
| Node | 22 / npm 10 | Frontend Next.js possible |
| Docker, psql | binaires présents, pas de démon PostgreSQL lancé | DuckDB + Parquet en local ; PostgreSQL/TimescaleDB prévu en production via docker-compose |
| GitHub | `gh` présent mais jeton invalide ; aucun dépôt `gfic` sur le compte | Push impossible tant qu'un dépôt vide n'est pas créé et attaché à la session |
| Réseau | **Bloqué** : api.worldbank.org, imf.org, stats.bis.org, fred.stlouisfed.org, sdmx.oecd.org, data-api.ecb.europa.eu, wid.world, ourworldindata.org (HTTP 403 du proxy). **Ouvert** : GitHub, PyPI, npm | Aucune donnée institutionnelle ne peut être téléchargée depuis cet environnement aujourd'hui |

## Décisions

1. **Aucun chiffre inventé.** Les connecteurs sont implémentés et testés sur des réponses enregistrées (fixtures au format exact des API). Tant que l'ingestion réelle n'a pas tourné, chaque écran affiche un état « donnée manquante » explicite.
2. **Graines observées et sourcées.** Une poignée d'observations 2025-2026 tirées de publications officielles (FMI WEO octobre 2026, IIF Global Debt Monitor, World Inequality Report 2026, FOMC) sont stockées dans `research/seeds/observations_2026.yaml`, avec URL, date de publication et date d'observation. Elles servent de conditions initiales aux scénarios et sont marquées `observed`.
3. **Domaines à autoriser** pour lancer l'ingestion réelle (claude.ai → Paramètres → Capacités) :
   `api.worldbank.org`, `www.imf.org`, `dataservices.imf.org`, `api.imf.org`, `stats.bis.org`, `data.bis.org`, `fred.stlouisfed.org`, `api.stlouisfed.org`, `sdmx.oecd.org`, `data-api.ecb.europa.eu`, `ec.europa.eu`, `wid.world`, `rshiny.ilo.org`, `www.ilo.org`, `population.un.org`, `www.macrohistory.net`, `www.newyorkfed.org`, `www.matteoiacoviello.com`.
   Une clé API FRED gratuite est aussi nécessaire (`FRED_API_KEY`).
4. **Priorité v1** (choix utilisateur) : atlas des crises + backtest, dette et stress tests, richesse et IA, scénarios 2056 et investissement.

## Limites ouvertes
- Le backtest d'alerte précoce exige les données BIS (crédit, DSR, prix immobiliers) et la base Laeven & Valencia : il est codé et testé, mais **aucune performance n'est revendiquée** tant qu'il n'a pas tourné sur données réelles.
- Les variables payantes (CDS, notations, EMBI, Preqin, IFR) sont cataloguées avec leur limite de licence et exclues des calculs critiques.
