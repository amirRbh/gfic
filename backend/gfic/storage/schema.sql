-- Schéma GFIC (DuckDB en local ; compatible PostgreSQL/TimescaleDB en production)

CREATE TABLE IF NOT EXISTS source (
    source_id       TEXT PRIMARY KEY,          -- ex. 'bis', 'imf_datamapper'
    institution     TEXT NOT NULL,
    base_url        TEXT,
    license         TEXT,
    reliability     DOUBLE                     -- 0-1, utilisé par le score qualité
);

CREATE TABLE IF NOT EXISTS indicator (
    indicator_id    TEXT PRIMARY KEY,          -- = research/indicators.yaml:id
    family          INTEGER NOT NULL,
    name            TEXT NOT NULL,
    unit            TEXT NOT NULL,
    frequency       TEXT NOT NULL,
    source_id       TEXT,
    series_code     TEXT,
    priority        DOUBLE
);

CREATE TABLE IF NOT EXISTS provenance (
    fetch_id        TEXT PRIMARY KEY,          -- uuid
    source_id       TEXT NOT NULL,
    url             TEXT NOT NULL,
    retrieved_at    TIMESTAMP NOT NULL,
    published_at    DATE,                      -- date de publication déclarée par la source si connue
    sha256          TEXT NOT NULL,             -- empreinte de la réponse brute (data/raw/)
    connector_ver   TEXT NOT NULL,
    status          TEXT NOT NULL,             -- ok | http_error | parse_error | empty
    message         TEXT
);

-- Observations : une ligne par (indicateur, pays, période, millésime)
CREATE TABLE IF NOT EXISTS observation (
    indicator_id    TEXT NOT NULL,
    country         TEXT NOT NULL,             -- ISO3, ou agrégat ('WLD', 'EA20'…)
    period          TEXT NOT NULL,             -- '2024', '2024-Q3', '2024-11', '2024-11-29'
    period_end      DATE NOT NULL,             -- fin de période, pour les jointures temporelles
    value           DOUBLE,                    -- NULL = manquant (jamais imputé ici)
    status          TEXT NOT NULL,             -- observed | observed_estimate | official_projection | derived | missing
    vintage         DATE NOT NULL,             -- date de récupération (ou édition WEO)
    fetch_id        TEXT NOT NULL,             -- -> provenance
    PRIMARY KEY (indicator_id, country, period, vintage)
);

CREATE TABLE IF NOT EXISTS quality (
    indicator_id    TEXT NOT NULL,
    country         TEXT NOT NULL,
    computed_at     TIMESTAMP NOT NULL,
    completeness    DOUBLE, reliability DOUBLE, timeliness DOUBLE,
    comparability   DOUBLE, consistency DOUBLE,
    score           DOUBLE NOT NULL,           -- 0-100
    usable_critical BOOLEAN NOT NULL,          -- score >= seuil
    issues          TEXT,
    PRIMARY KEY (indicator_id, country, computed_at)
);

CREATE TABLE IF NOT EXISTS crisis (
    crisis_id       TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    start_year      INTEGER NOT NULL,
    end_year        INTEGER,
    countries       TEXT NOT NULL,             -- ISO3 séparés par des virgules
    region          TEXT NOT NULL,
    types           TEXT NOT NULL,             -- banking, currency, sovereign, asset, ...
    systemic        BOOLEAN NOT NULL,
    severity        DOUBLE,                    -- score calculé (models/crisis_severity.py)
    record_json     TEXT NOT NULL              -- fiche complète A-L
);

CREATE TABLE IF NOT EXISTS assumption (
    assumption_id   TEXT PRIMARY KEY,
    scenario        TEXT NOT NULL,             -- A | B | C | all
    parameter       TEXT NOT NULL,
    value           TEXT NOT NULL,
    unit            TEXT,
    justification   TEXT NOT NULL,
    source          TEXT,
    version         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_run (
    run_id          TEXT PRIMARY KEY,
    model           TEXT NOT NULL,             -- early_warning | debt | wealth | scenario | contagion
    model_version   TEXT NOT NULL,
    data_snapshot   TEXT NOT NULL,             -- répertoire data/snapshots/...
    params_json     TEXT NOT NULL,
    started_at      TIMESTAMP NOT NULL,
    metrics_json    TEXT,
    deployed        BOOLEAN NOT NULL DEFAULT FALSE,
    notes           TEXT
);

CREATE TABLE IF NOT EXISTS error_log (
    logged_at       TIMESTAMP NOT NULL,
    component       TEXT NOT NULL,
    level           TEXT NOT NULL,
    message         TEXT NOT NULL,
    context_json    TEXT
);
