PY=python3
.PHONY: install catalogue crises ingest derived models backtest signaux export api web test all
install: ; pip install -e "backend[dev]" && cd frontend && npm install
catalogue: ; $(PY) research/build_catalogue.py
crises: ; $(PY) research/crises/build_crises.py
ingest: ; $(PY) scripts/ingest.py
derived: ; $(PY) -c "import sys; sys.path.insert(0,'backend'); from gfic.storage.store import Store; from gfic import indicators; from gfic.ingestion.pipeline import CORE; print(indicators.compute_all(Store(), CORE))"
models: ; $(PY) scripts/run_models.py 5000
backtest: ; $(PY) scripts/run_backtest.py
signaux: ; $(PY) scripts/run_crisis_proba.py && $(PY) scripts/run_opportunities.py && $(PY) scripts/export_cockpit_signaux.py
export: ; $(PY) scripts/export_cockpit.py
api: ; cd backend && uvicorn gfic.api.main:app --reload --port 8000
web: ; cd frontend && NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
test: ; cd backend && $(PY) -m pytest -q
all: catalogue crises ingest derived models backtest signaux export
