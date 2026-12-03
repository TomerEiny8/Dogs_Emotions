"""Load data paths from configs/paths.yaml. No path is hard-coded elsewhere."""
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

LABEL_MAP = {"P": "positive_anticipation", "N": "frustration"}
POSITIVE_LABEL = "positive_anticipation"


def _resolve(p: str) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO_ROOT / p


def load_paths(config_file: str | Path = REPO_ROOT / "configs" / "paths.yaml") -> dict:
    with open(config_file, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    return {
        "videos_dir": _resolve(cfg["raw"]["videos_dir"]),
        "raw_table": _resolve(cfg["raw"]["raw_table"]),
        "coding_sheets_dir": _resolve(cfg["raw"]["coding_sheets_dir"]),
        "derived_dir": _resolve(cfg["derived_dir"]),
        "results_dir": _resolve(cfg["results_dir"]),
    }
