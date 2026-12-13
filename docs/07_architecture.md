# Architecture technique

```
            ┌──────────────┐   ┌──────────────┐   ┌────────────────┐
 Sources ──▶│  ingestion/  │──▶│ validation/  │──▶│  storage/      │
 (API, fic.)│  connecteurs │   │ règles+score │   │ DuckDB+Parquet │
            └──────────────┘   └──────────────┘   │ (Postgres prod)│
                                                  └───────┬────────┘
                                   ┌──────────────────────┼─────────────────────┐
                                   ▼                      ▼                     ▼
                           indicators/ (dérivés)   models/ (M1-M7, radar)   crises (YAML)
                                   └──────────────┬───────┴─────────────────────┘
                                                  ▼
                                       api/ (FastAPI, typé pydantic)
                                                  ▼
                                   frontend/ (Next.js, TypeScript, Recharts)
```

Séparation stricte : ingestion → validation → calcul d'indicateurs → entraînement → inférence → simulation de scénarios → API → frontend. Chaque étape lit et écrit des artefacts versionnés (`data/snapshots/`, `data/outputs/`).

| Couche | Choix | Raison |
|---|---|---|
| Ingestion | `httpx`, un module par source, réponses brutes conservées avec SHA-256 | Traçabilité et rejouabilité |
| Stockage | DuckDB + Parquet (local) ; PostgreSQL/TimescaleDB (docker-compose) | Analytique rapide sans serveur, migration simple |
| Calcul | pandas / numpy / scipy / statsmodels / scikit-learn / xgboost / lifelines / networkx | Bibliothèques demandées |
| API | FastAPI | Typage et documentation OpenAPI automatiques |
| Frontend | Next.js 15, TypeScript, Tailwind, Recharts | Demandé |
| Ops | Docker, GitHub Actions (tests + lint), tâche planifiée d'ingestion | Reproductibilité |

## Commandes
```
make ingest      # ingestion de toutes les sources autorisées
make quality     # score qualité
make backtest    # M1 walk-forward
make scenarios   # M7 + M2 + M3 + M4
make api         # uvicorn gfic.api.main:app
make web         # frontend Next.js
```
