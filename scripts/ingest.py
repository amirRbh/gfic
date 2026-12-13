"""Lance l'ingestion pilotée par le catalogue.

Usage : python scripts/ingest.py [--sources bis,worldbank] [--countries USA,FRA]
"""
import argparse
import json
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "backend"))
from gfic.ingestion import pipeline  # noqa: E402
from gfic.storage.store import Store  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sources", default="")
ap.add_argument("--countries", default="")
a = ap.parse_args()
store = Store()
summary = pipeline.run(sources=set(filter(None, a.sources.split(","))) or None,
                       countries=list(filter(None, a.countries.split(","))) or None, store=store)
print(json.dumps(summary, ensure_ascii=False, indent=2))
blocked = store.con.execute("""SELECT source_id, status, count(*) n, any_value(message) exemple
                               FROM provenance GROUP BY 1,2 ORDER BY 1,2""").df()
print(blocked.to_string(index=False))
print("instantané :", store.snapshot())
