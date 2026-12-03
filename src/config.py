"""Load data paths from configs/paths.yaml. No path is hard-coded elsewhere."""
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

LABEL_MAP = {"P": "positive_anticipation", "N": "frustration"}
POSITIVE_LABEL = "positive_anticipation"


def _resolve(p: str) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO_ROOT / p


LOCAL_CONFIG = REPO_ROOT / "configs" / "paths.yaml"            # git-ignored, per machine
EXAMPLE_CONFIG = REPO_ROOT / "configs" / "paths.example.yaml"  # tracked template


def load_paths(config_file: str | Path | None = None) -> dict:
    """Local configs/paths.yaml if present, else the tracked example (tracked data paths work;
    videos_dir is a placeholder and only matters for re-probing videos)."""
    if config_file is None:
        config_file = LOCAL_CONFIG if LOCAL_CONFIG.exists() else EXAMPLE_CONFIG
    with open(config_file, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    return {
        "videos_dir": _resolve(cfg["raw"]["videos_dir"]),
        "raw_table": _resolve(cfg["raw"]["raw_table"]),
        "coding_sheets_dir": _resolve(cfg["raw"]["coding_sheets_dir"]),
        "derived_dir": _resolve(cfg["derived_dir"]),
        "results_dir": _resolve(cfg["results_dir"]),
    }
