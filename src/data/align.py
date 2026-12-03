"""Annotation time -> video frame alignment.

Rule (AGENTS.md §3): frame = round(t * fps_of_that_clip). fps differs between clips (25.333 or 25.25);
never use a fixed 5-frame step. Sheet time 0.0 is the clip start (the 'start' marker is at 0.00).
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

from src.config import load_paths


MAX_TAIL_OVERSHOOT_FRAMES = 1.0


def frame_index(t: float, fps: float, n_frames: int | None = None) -> int:
    """round(t * fps) with half-up rounding (Python's round() is banker's rounding).

    Tail rule (decision 2026-12-03, flagged in STATUS.md): in 17 clips the last 0.2 s annotation lies
    0.75-1.0 frame beyond the last decoded frame, so round() gives n_frames. If n_frames is given and
    the overshoot past the last frame is < 1 frame, the nearest existing frame (n_frames - 1) is
    returned; a larger overshoot raises, since it would mean a real misalignment.
    """
    x = float(t) * float(fps)
    f = int(x + 0.5)
    if n_frames is not None and f >= n_frames:
        overshoot = x - (n_frames - 1)
        if overshoot >= MAX_TAIL_OVERSHOOT_FRAMES:
            raise ValueError(f"t={t}s at {fps} fps is {overshoot:.2f} frames past the last frame")
        f = n_frames - 1
    return f


@lru_cache(maxsize=1)
def _metadata() -> pd.DataFrame:
    md = pd.read_csv(load_paths()["derived_dir"] / "metadata.csv", dtype={"video_id": str})
    return md.set_index("video_id")


def clip_fps(video_id: str) -> float:
    return float(_metadata().at[str(video_id), "fps"])


def clip_n_frames(video_id: str) -> int:
    return int(_metadata().at[str(video_id), "n_frames"])


def time_to_frame(video_id: str, t: float) -> int:
    """Frame index (0-based) of annotation time t (seconds) in clip video_id."""
    return frame_index(t, clip_fps(video_id), clip_n_frames(video_id))
