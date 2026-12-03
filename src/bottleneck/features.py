"""Video-level features from per-0.2 s DogFACS codes (manual codes -> oracle bottleneck inputs).

Per variable v and clip, on the clip's annotation grid t = 0.0, 0.2, ..., sheet_t_max:
  presence     1 if v is coded at any grid point
  proportion   (# grid points with v) / sheet_rows
  n_onsets     number of runs of consecutive grid points with v
  first_onset  time (s) of the first grid point with v; if v never occurs, sheet_t_max + 0.2
               (a "did not occur within the coded span" sentinel; documented choice)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STEP = 0.2
FEATURES = ["presence", "proportion", "n_onsets", "first_onset"]


def feature_name(var: str, feat: str) -> str:
    return f"{var.replace(' ', '_')}__{feat}"


def build_features(codes: pd.DataFrame, meta: pd.DataFrame, variables: list[str]) -> pd.DataFrame:
    """codes: codes_long rows; meta: usable metadata rows (video_id, sheet_rows, sheet_t_max)."""
    out = []
    by_vid = {v: g for v, g in codes.groupby("video_id")}
    for _, m in meta.iterrows():
        vid, n_rows, t_max = m["video_id"], int(m["sheet_rows"]), float(m["sheet_t_max"])
        g = by_vid.get(vid, codes.iloc[0:0])
        row = {"video_id": vid}
        for var in variables:
            idx = sorted({int(round(t / STEP)) for t in g.loc[g["code"] == var, "time_s"]})
            present = len(idx) > 0
            n_onsets = 0 if not present else 1 + int(np.sum(np.diff(idx) > 1))
            row[feature_name(var, "presence")] = int(present)
            row[feature_name(var, "proportion")] = len(idx) / n_rows
            row[feature_name(var, "n_onsets")] = n_onsets
            row[feature_name(var, "first_onset")] = idx[0] * STEP if present else t_max + STEP
        out.append(row)
    return pd.DataFrame(out).set_index("video_id")


def select_columns(all_cols: list[str], variables: list[str], feats: list[str]) -> list[str]:
    cols = [feature_name(v, f) for v in variables for f in feats]
    missing = set(cols) - set(all_cols)
    if missing:
        raise KeyError(f"missing feature columns: {missing}")
    return cols
