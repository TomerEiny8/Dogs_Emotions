"""Acceptance tests for the data foundation (Task 1). Run: python -m pytest

Requires data/derived/ built by `python -m src.data.prepare`.
"""
import re
from pathlib import Path

import pandas as pd
import pytest

from src.config import REPO_ROOT, load_paths
from src.data.align import clip_n_frames, time_to_frame

DERIVED = load_paths()["derived_dir"]


@pytest.fixture(scope="module")
def md():
    path = DERIVED / "metadata.csv"
    if not path.exists():
        pytest.skip("data/derived/metadata.csv missing: run `python -m src.data.prepare`")
    return pd.read_csv(path, dtype={"video_id": str})


@pytest.fixture(scope="module")
def usable(md):
    return md[md["usable"]]


@pytest.fixture(scope="module")
def codes():
    return pd.read_csv(DERIVED / "codes_long.csv", dtype={"video_id": str})


def test_counts(usable):
    assert len(usable) == 247
    assert usable["dog_id"].nunique() == 29
    assert usable["label"].value_counts().to_dict() == {"frustration": 161, "positive_anticipation": 86}


def test_per_dog_label_ranges(usable):
    ct = pd.crosstab(usable["dog_id"], usable["label"])
    assert ct["positive_anticipation"].between(2, 3).all()
    assert ct["frustration"].between(4, 6).all()


def test_only_known_labels(md):
    assert set(md["label"].dropna()) == {"positive_anticipation", "frustration"}


def test_lodo_folds(usable):
    assert usable["fold"].notna().all()
    assert (usable.groupby("dog_id")["fold"].nunique() == 1).all(), "dog in more than one fold"
    assert (usable.groupby("fold")["dog_id"].nunique() == 1).all(), "fold with more than one dog"
    assert usable["fold"].nunique() == 29
    assert sorted(usable["fold"].unique()) == list(range(29))


def test_ids_padded(md):
    for vid in md["video_id"]:
        assert len(vid) <= 3 or len(vid) == 8, f"ID {vid} is not short (<=3) nor padded to 8 digits"
    for vid in ["01045319", "01617578", "03618519", "04652256", "06474509",
                "07668156", "07920244", "07922642", "08683825", "09124085"]:
        assert vid in set(md["video_id"]), f"padded ID {vid} missing"


def test_known_bad_clips_flagged(md):
    by_id = md.set_index("video_id")
    assert not by_id.at["194", "usable"] and not by_id.at["194", "has_video"]
    assert not by_id.at["389", "usable"] and not by_id.at["389", "has_codes"]
    assert by_id.at["194", "exclusion_reason"] and by_id.at["389", "exclusion_reason"]


def test_correct_dog_for_72468719(md):
    assert int(md.set_index("video_id").at["72468719", "dog_id"]) == 8


def test_fps_and_frames(usable):
    assert set(usable["fps"].round(3)) == {25.333, 25.25}
    assert usable["n_frames"].between(76, 91).all()
    assert usable["sheet_rows"].between(16, 18).all()


def test_markers_dropped(codes):
    assert "marker" not in set(codes["category"])


def test_last_annotation_inside_clip(codes, usable):
    last = codes.groupby("video_id")["time_s"].max()
    # also check the sheet's own last time (rows may be empty of codes)
    for vid, row in usable.set_index("video_id").iterrows():
        t_last = max(row["sheet_t_max"], last.get(vid, 0.0))
        f = time_to_frame(vid, t_last)
        assert 0 <= f < clip_n_frames(vid), f"{vid}: t={t_last} -> frame {f} >= n_frames {clip_n_frames(vid)}"


def test_tail_rule_only_snaps_sub_frame_overshoot():
    from src.data.align import frame_index
    assert frame_index(3.2, 25.25, 81) == 80          # 0.8 frame past the end -> last frame
    assert frame_index(1.0, 25.333) == 25             # normal case: round(t * fps)
    with pytest.raises(ValueError):
        frame_index(3.4, 25.25, 80)                   # 1.85 frames past the end -> error


def test_frame_idx_matches_align(codes):
    sample = codes.drop_duplicates(["video_id", "time_s"]).sample(200, random_state=0)
    for _, r in sample.iterrows():
        assert r["frame_idx"] == time_to_frame(r["video_id"], r["time_s"])


def test_labels_csv_not_read_in_src():
    offenders = [str(p) for p in (REPO_ROOT / "src").rglob("*.py")
                 if re.search(r"labels\.csv", p.read_text(encoding="utf-8"))]
    assert not offenders, f"labels.csv referenced in: {offenders}"
