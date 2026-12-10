"""Paths: read from config.local.json (gitignored), like the rest of the repositories.

- sources_dir   shared raw data catalog (read; new downloads are saved here under t0/)
- outputs_dir  this project's outputs (tables, spatial files, figures)
"""
import json
import sys
from pathlib import Path

# UTF-8 output on any system (Windows consoles and redirected output default to cp1252)
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure") and (_stream.encoding or "").lower().replace("-", "") != "utf8":
        _stream.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]

# Project area: AULINOR (Aglomeração Urbana do Litoral Norte) = 20 municipalities.
# The paper focuses on these three.
FOCUS = ["Osório", "Tramandaí", "Imbé"]
YEARS = [1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2023]

# National mode: every municipality facing the sea (IBGE list), plus the AULINOR ones that do not
# (for the comparison with the paper). Same period as the paper. The national analysis reads the
# most recent MapBiomas collection in Earth Engine (10); the paper used Collection 9, which is kept
# as the record that reproduces the paper (see national.validate_aulinor).
NATIONAL_START, NATIONAL_END = 1985, 2023
NATIONAL_COLLECTION = 10
PAPER_COLLECTION = 9


def load():
    """Return (sources_dir, outputs_dir) as Paths; create outputs_dir subfolders."""
    cfg_path = ROOT / "config" / "config.local.json"
    if not cfg_path.exists():
        raise SystemExit(f"Missing {cfg_path.name}: copy config/config.local.json.example and set sources_dir and outputs_dir.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    sources_dir, outputs_dir = Path(cfg["sources_dir"]), Path(cfg["outputs_dir"])
    if not sources_dir.exists():
        raise SystemExit(f"sources_dir not found: {sources_dir}")
    for sub in ("tables", "spatial", "figures"):
        (outputs_dir / sub).mkdir(parents=True, exist_ok=True)
    return sources_dir, outputs_dir


def gee_project():
    """Google Earth Engine cloud project (optional key `gee_project` in config.local.json)."""
    cfg = json.loads((ROOT / "config" / "config.local.json").read_text(encoding="utf-8"))
    return cfg.get("gee_project")


def aulinor_dir(sources_dir):
    """Folder with the AULINOR MapBiomas polygons (moved once during the sources_dir reorganization)."""
    for rel in ("_projetos/aulinor", "_archive/projetos/aulinor"):
        p = sources_dir / rel
        if (p / "mapbiomas").exists():
            return p
    raise SystemExit("aulinor folder not found under sources_dir (_projetos/aulinor or _archive/projetos/aulinor)")
