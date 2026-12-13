"""Configuration (variables d'environnement GFIC_*)."""
from __future__ import annotations

import os
import pathlib
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parents[2]


def _load_dotenv(path: pathlib.Path) -> None:
    """Charge un fichier .env local (hors dépôt) sans écraser l'environnement existant."""
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv(ROOT / ".env")


@dataclass
class Settings:
    root: pathlib.Path = ROOT
    data_dir: pathlib.Path = field(default_factory=lambda: pathlib.Path(os.getenv("GFIC_DATA_DIR", ROOT / "data")))
    fred_api_key: str | None = field(default_factory=lambda: os.getenv("FRED_API_KEY"))
    quality_threshold: float = float(os.getenv("GFIC_QUALITY_THRESHOLD", 60))

    @property
    def raw_dir(self) -> pathlib.Path:
        return self.data_dir / "raw"

    @property
    def db_path(self) -> pathlib.Path:
        return self.data_dir / "gfic.duckdb"

    @property
    def research_dir(self) -> pathlib.Path:
        return self.root / "research"

    @property
    def outputs_dir(self) -> pathlib.Path:
        return self.data_dir / "outputs"


settings = Settings()
