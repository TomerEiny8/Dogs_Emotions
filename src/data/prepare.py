"""Build the frozen data foundation (Task 1).

Outputs (data/derived/, git-ignored):
  metadata.csv           one row per video (usable or not), with fps, n_frames, flags, LODO fold
  codes_long.csv         video_id, time_s, frame_idx, category, code   (usable videos, markers dropped)
  presence_by_video.csv  video x code, 1 if the code occurs anywhere in the clip (usable videos)
  video_probe.csv        cached per-clip probe (fps, n_frames, duration)

Source of truth for video -> dog / condition / valence: 'Study 1_Raw data.csv' (sep=';', decimal=',').
The secondary label file shipped with the data is deliberately never read (wrong IDs, one wrong dog ID);
tests/test_data.py enforces this with a grep test.
Logic follows the first-pass _prepared/prepare_data.py and DATA_REPORT.md (2026-12-03).

Usage:  python -m src.data.prepare [--reprobe]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import pandas as pd

from src.config import LABEL_MAP, load_paths

RAW_RENAME = {
    "Name video and annotation file": "video_id",
    "Dog ID": "dog_id",
    "Newcondition": "condition",
    "Sex": "sex",
    "Age": "age",
    "Trial": "trial",
    "Valence": "valence",
}
DROP_CATEGORIES = {"marker"}
PADDED_LEN = 8


def normalize_video_id(raw_id) -> str:
    """Restore leading zeros lost in the raw table: blinded IDs are 8 digits (1045319 -> 01045319).
    Short IDs (1-3 digits) are left unchanged."""
    s = str(raw_id).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return s.zfill(PADDED_LEN) if len(s) >= 4 else s


def load_raw_table(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(path, sep=";", decimal=",", dtype=str)
    raw.columns = [c.strip() for c in raw.columns]
    raw = raw.rename(columns=RAW_RENAME)
    raw = raw.drop(columns=[c for c in raw.columns if c.lower().startswith("dog name")])  # privacy
    raw["video_id"] = raw["video_id"].map(normalize_video_id)
    raw["dog_id"] = raw["dog_id"].astype(int)
    raw["valence"] = raw["valence"].str.strip()
    raw["label"] = raw["valence"].map(LABEL_MAP)
    if raw["label"].isna().any():
        raise ValueError(f"Unknown valence values: {raw.loc[raw['label'].isna(), 'valence'].unique()}")
    au_cols = [c for c in raw.columns if c not in set(RAW_RENAME.values()) | {"label"}]
    raw = raw.rename(columns={c: "raw_" + c.lower().replace(" ", "_") for c in au_cols})
    return raw


def read_coding_sheet(path: Path) -> tuple[list[tuple], list[float]]:
    """Return (rows, times). rows = (time_s, category, code). Handles ',' or '.' decimals."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    records = list(csv.reader(io.StringIO(text)))
    header = [h.strip() for h in records[0]]
    rows, times = [], []
    for rec in records[1:]:
        if not rec or not rec[0].strip():
            continue
        t = round(float(rec[0].strip().replace(",", ".")), 2)
        times.append(t)
        for cat, val in zip(header[1:], rec[1:]):
            val = val.strip()
            if val and cat not in DROP_CATEGORIES:
                rows.append((t, cat, val.lower()))
    return rows, times


def probe_video(path: Path) -> dict:
    """fps (exact r_frame_rate), packet-counted n_frames, duration. ffprobe if available, else cv2."""
    if shutil.which("ffprobe"):
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=r_frame_rate,nb_read_packets,width,height", "-of", "json", str(path)],
            capture_output=True, text=True, check=True)
        st = json.loads(out.stdout)["streams"][0]
        fps = float(Fraction(st["r_frame_rate"]))
        n = int(st["nb_read_packets"])
        w, h, src = int(st["width"]), int(st["height"]), "ffprobe"
    else:
        import cv2
        cap = cv2.VideoCapture(str(path))
        fps, n = cap.get(cv2.CAP_PROP_FPS), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        w, h, src = int(cap.get(3)), int(cap.get(4)), "cv2"
        cap.release()
    return {"fps": fps, "n_frames": n, "duration_s": n / fps, "width": w, "height": h, "probe": src}


def build(reprobe: bool = False) -> dict:
    P = load_paths()
    out = P["derived_dir"]
    out.mkdir(parents=True, exist_ok=True)

    raw = load_raw_table(P["raw_table"])
    avi = {p.stem for p in P["videos_dir"].glob("*.avi")}
    sheets = {p.stem for p in P["coding_sheets_dir"].glob("*.csv") if "(1)" not in p.name}

    # coding sheets
    code_rows, sheet_meta = [], []
    for v in sorted(sheets):
        rows, times = read_coding_sheet(P["coding_sheets_dir"] / f"{v}.csv")
        code_rows += [(v, *r) for r in rows]
        sheet_meta.append((v, len(times), max(times)))
    codes = pd.DataFrame(code_rows, columns=["video_id", "time_s", "category", "code"])
    sm = pd.DataFrame(sheet_meta, columns=["video_id", "sheet_rows", "sheet_t_max"])

    # video probe (cached)
    probe_file = out / "video_probe.csv"
    if probe_file.exists() and not reprobe:
        probe = pd.read_csv(probe_file, dtype={"video_id": str})
    else:
        probe = pd.DataFrame([{"video_id": v, **probe_video(P["videos_dir"] / f"{v}.avi")} for v in sorted(avi)])
        probe.to_csv(probe_file, index=False)

    md = raw.merge(sm, on="video_id", how="outer").merge(probe, on="video_id", how="outer")
    md["has_video"] = md["video_id"].isin(avi)
    md["has_codes"] = md["video_id"].isin(sheets)
    md["in_raw_table"] = md["label"].notna()
    md["usable"] = md["has_video"] & md["has_codes"] & md["in_raw_table"]

    def reason(r):
        if r["usable"]:
            return ""
        missing = [n for n, ok in [("video", r["has_video"]), ("codes", r["has_codes"]),
                                   ("raw_table_row", r["in_raw_table"])] if not ok]
        return "missing " + "+".join(missing)
    md["exclusion_reason"] = md.apply(reason, axis=1)

    usable_dogs = sorted(md.loc[md["usable"], "dog_id"].dropna().astype(int).unique())
    fold_of = {d: i for i, d in enumerate(usable_dogs)}
    md["fold"] = md.apply(lambda r: fold_of.get(int(r["dog_id"])) if r["usable"] else None, axis=1).astype("Int64")
    md["dog_id"] = md["dog_id"].astype("Int64")
    md = md.sort_values(["usable", "dog_id", "video_id"], ascending=[False, True, True], na_position="last")

    first = ["video_id", "dog_id", "condition", "valence", "label", "fps", "n_frames", "duration_s",
             "sheet_rows", "sheet_t_max", "has_video", "has_codes", "in_raw_table", "usable",
             "exclusion_reason", "fold"]
    md = md[first + [c for c in md.columns if c not in first]]
    md.to_csv(out / "metadata.csv", index=False)

    # long codes with per-clip frame index (usable only)
    usable = md[md["usable"]].set_index("video_id")
    codes = codes[codes["video_id"].isin(usable.index)].copy()
    from src.data.align import frame_index
    codes["frame_idx"] = [frame_index(t, usable.at[v, "fps"], int(usable.at[v, "n_frames"]))
                          for v, t in zip(codes["video_id"], codes["time_s"])]
    codes = codes[["video_id", "time_s", "frame_idx", "category", "code"]].sort_values(["video_id", "time_s", "category"])
    codes.to_csv(out / "codes_long.csv", index=False)

    pres = (codes.groupby(["video_id", "code"]).size().unstack(fill_value=0) > 0).astype(int)
    pres = pres.reindex(usable.index, fill_value=0)
    pres.index.name = "video_id"
    pres.to_csv(out / "presence_by_video.csv")

    u = md[md["usable"]]
    assert u.groupby("dog_id")["fold"].nunique().max() == 1, "a dog is in more than one fold"
    assert u.groupby("fold")["dog_id"].nunique().max() == 1, "a fold contains more than one dog"
    summary = {
        "usable": int(len(u)), "dogs": int(u["dog_id"].nunique()), "folds": int(u["fold"].nunique()),
        "labels": u["label"].value_counts().to_dict(),
        "not_usable": md.loc[~md["usable"], ["video_id", "exclusion_reason"]].values.tolist(),
        "fps_counts": u["fps"].round(3).value_counts().to_dict(),
        "n_frames_range": [int(u["n_frames"].min()), int(u["n_frames"].max())],
        "sheet_rows_range": [int(u["sheet_rows"].min()), int(u["sheet_rows"].max())],
    }
    print(json.dumps(summary, indent=1, default=str))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reprobe", action="store_true", help="re-run ffprobe on all videos")
    build(ap.parse_args().reprobe)
