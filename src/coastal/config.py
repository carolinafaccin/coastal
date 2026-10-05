"""Paths: read from config.local.json (gitignored), like the rest of the repositories.

- sources_dir   shared raw data catalog (read; new downloads are saved here under t0/)
- outputs_dir  this project's outputs (tables, spatial files, figures)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Project area: AULINOR (Aglomeração Urbana do Litoral Norte) = 20 municipalities.
# The paper focuses on these three.
FOCUS = ["Osório", "Tramandaí", "Imbé"]
YEARS = [1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2023]


def load():
    """Return (sources_dir, outputs_dir) as Paths; create outputs_dir subfolders."""
    cfg_path = ROOT / "config" / "config.local.json"
    if not cfg_path.exists():
        raise SystemExit(f"Missing {cfg_path.name}: copy config/config.local.json.example and set sources_dir and outputs_dir.")
    cfg = json.loads(cfg_path.read_text())
    sources_dir, outputs_dir = Path(cfg["sources_dir"]), Path(cfg["outputs_dir"])
    if not sources_dir.exists():
        raise SystemExit(f"sources_dir not found: {sources_dir}")
    for sub in ("tables", "spatial", "figures"):
        (outputs_dir / sub).mkdir(parents=True, exist_ok=True)
    return sources_dir, outputs_dir


def aulinor_dir(sources_dir):
    """Folder with the AULINOR MapBiomas polygons (moved once during the sources_dir reorganization)."""
    for rel in ("_projetos/aulinor", "_archive/projetos/aulinor"):
        p = sources_dir / rel
        if (p / "mapbiomas").exists():
            return p
    raise SystemExit("aulinor folder not found under sources_dir (_projetos/aulinor or _archive/projetos/aulinor)")
