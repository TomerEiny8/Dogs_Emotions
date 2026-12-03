> **Note (2026-12-03):** the logic of `prepare_data.py` now lives in `src/data/prepare.py`. Regenerate with `python -m src.data.prepare`. The full audit is in `docs/knowledge_base/09_dataset.md`.

# Data report (verified 2026-12-03)

Regenerate everything with:
`python prepare_data.py <Videos dir> <Coding_sheets_csv dir> <out dir> video_probe.csv`

## What the folders contain
- **Videos/Video blinding**: 248 `.avi` clips.
  - mpeg4, 1920×1080, 76–91 frames each (3.0–3.6 s).
  - Two frame rates: 25.333 fps (160 clips) and 25.25 fps (88 clips).
- **Videos/Coding sheets**: 248 Solomon Coder `.arch` files. The CSVs below were exported from these.
- **Coding_sheets_csv**: 248 per-frame CSVs, plus 10 byte-identical `(1)` duplicates (ignored).
  - One row per 0.2 s: 16–18 rows per clip, with t from 0.0 to 3.0, 3.2 or 3.4 s.
  - 236 files use comma decimals (`"0,20"`); 12 use dots.
- **Videos/Study 1_Raw data.csv**: the master table, 248 rows. For each video it gives the dog, condition, valence and video-level presence of the 11 core variables.
  - **This table is the source of truth for labels and dog IDs.**

## Fixes applied by prepare_data.py
- **Leading zeros:** 10 IDs lost theirs in the raw table (e.g. `1045319` should be `01045319`). They are restored.
- **Duplicates:** the `(1)` CSV duplicates are ignored.
- **Labels:** P maps to `positive_anticipation`, N to `frustration`.
  - Conditions with valence P: P, PreN, NP.
  - Conditions with valence N: N_1, N_2, NN_1, NN_2, PNN_1, PNN_2.

## Counts
- **247 usable videos** (each has a video, a coding sheet and a raw-table row).
- **29 dogs**: 86 positive_anticipation and 161 frustration clips. Each dog has 2–3 positive and 4–6 frustration clips.
- **LODO folds:** 29, one per dog (column `fold` in `metadata.csv`). The fold-leakage assert passes.

## Problems found
1. **Video 194 vs 389.** The raw table and the coding sheets have 194 (dog 28, N_1). The video folder has `389.avi` instead, and no `194.avi`. Both are marked not usable until confirmed. They are probably the same clip under a different name.
2. **`labels.csv` disagrees with the raw table. Do not use it.** It has 234 rows and is not part of these folders.
   - `201` should be `210` (dog 19).
   - `1435760` should be `71435760`.
   - The second `52518760` (dog 5, N) should be `52544513`.
   - `72468719` is listed under dog 19; the raw table says dog 8. A wrong dog ID silently breaks LODO for that clip.
   - 16 raw-table videos are missing from it, including all 10 leading-zero IDs.
3. **Raw table vs. coding sheets.** Video-level presence of the 11 variables matches except in 7 cells: Blink 2, Jaw drop 1, Ears adductor 2, Ears flattener 2. Treat the per-frame sheets as ground truth.
4. **Balanced set.** The 2022 paper used 164 clips (82/82). Per-dog undersampling of this data gives up to 172 (86/86). To compare with the 89% baseline we need the exact 164-clip list.

## Frame alignment
- Assumption: sheet time 0.0 is the clip start (the `start` marker sits at 0.00).
- Clip duration exceeds the last annotated time by 0.0–0.43 s (median 0.08 s).
- Map annotation time t to frame `round(t × fps)` using each clip's **own** fps. Never use a fixed 5-frame step: fps differs between clips.

## Codes worth knowing
- **Eyes up** appears in 644 annotated frames ("eye direction codes"). It is likely a protocol artifact: always run the ablation.
- **"not visible"** codes appear 177 times (entire face, lower face, eyes, frontal region). Exclude or mask those frames for detectors.
- **Head direction** codes (up, down, turn, tilt) are dense: 2,788 entries. They are useful for pose stratification in the mask QC.

## Files
| File | Content |
|---|---|
| `metadata.csv` | One row per video: IDs, dog, condition, label, sex, age, trial, raw 11-variable presence, sheet rows, fps, frames, duration, availability flags, `usable`, `fold` |
| `codes_long.csv` | Per-frame codes in long format (`video_id, time_s, category, code`), usable videos only, markers removed |
| `presence_by_video.csv` | Video × code matrix: 1 if the code appears anywhere in the clip (all codes, not only the 11) |
| `video_probe.csv` | ffprobe output per clip |
| `prepare_data.py` | Rebuilds all of the above |
