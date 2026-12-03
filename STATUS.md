# STATUS (last run: 2026-12-03)

## What ran
- **Task 1, data foundation: PASSED.**
  - `src/data/prepare.py` builds `metadata.csv`, `codes_long.csv`, `presence_by_video.csv` and `video_probe.csv` in `data/derived/`. It reuses the `_prepared/` logic and probes with ffprobe.
  - `src/data/align.py` provides `time_to_frame`.
  - `python -m pytest`: **15/15 pass**. That's 13 data acceptance tests plus 2 repo-hygiene tests (nothing over 20 MB, no forbidden files).
  - Every count matched: 247 usable clips, 29 dogs, 86/161 labels, 29 one-dog folds. Clips 194 and 389 are flagged.
- **Task 2, oracle concept bottleneck: DONE.**
  - Run with `python -m src.bottleneck.oracle`, about 14 min. Sanity checks via `python -m src.bottleneck.oracle_checks`.
  - Outputs: `results/oracle_folds.csv`, `oracle_summary.md/.csv`, `oracle_coefficients.png/.csv`, `oracle_tree_importances.csv`, `oracle_shap.csv` and `oracle_checks.csv`.
  - Supervisor report: `results/oracle_report.md`.
- **Data versioning:** done per your rules (README "Data", `.gitignore`, `configs/paths.example.yaml`, size test).

## Key numbers
LODO over 29 folds, mean ± fold-SD. Balanced = per-dog 86/86, averaged over 10 seeds.

| Set | Model | Full accuracy | Full AUC | Balanced accuracy |
|---|---|---|---|---|
| A: presence, 11 AUs | LR / tree | 0.702 ± 0.167 / 0.695 ± 0.167 | 0.747 / 0.677 | 0.713 / 0.685 |
| B: 4 feats + eyes up | LR / tree | **0.794 ± 0.158** / 0.748 ± 0.138 | **0.867** / 0.771 | 0.774 / 0.728 |
| C: B without eyes up | LR / tree | 0.731 ± 0.174 / 0.657 ± 0.204 | 0.815 / 0.712 | 0.727 / 0.690 |

- **The sanity rule triggered:** set B's AUC went above 0.85.
  - It is **not leakage**: with labels shuffled within each dog, balanced accuracy is 0.495 and AUC 0.548.
  - It **is Eyes Up**: Eyes Up alone reaches 0.755 accuracy, and dropping it costs about 6 points.
- The AU-only ceiling without Eyes Up is about 0.73, compared with 0.89 for end-to-end.

## What failed and what I tried
- **Alignment test failed at first.** In 17 clips (76/81/86 frames, mostly 25.25 fps) the last annotation lands 0.75–1.0 frame past the last frame. A full decode confirmed the frame counts are correct.
  - **Fix:** if the overshoot is under one frame, snap to the last frame; if it's larger, raise an error. **Needs your OK** (Q4).
- The first oracle run hit the 10-minute foreground timeout and finished in the background. No errors.

## Data committed (exactly)
`data/raw/Study 1_Raw data.csv`, `data/raw/coding_sheets_csv/*.csv` (248 files, without the `(1)` duplicates), `data/derived/{metadata,codes_long,presence_by_video,video_probe}.csv`, `data/DATA_REPORT.md`. In total that is **254 files, 0.70 MB** (checked with `git status` and a byte count of the staged files; `du -sh` shows 987K for the folder, which includes the ignored duplicates). This is under the 5 MB limit.

**Pushed** to github.com/TomerEiny8/Dogs_Emotions (public). The "private repo only" rule was removed at the team's request (2026-12-03).

## Open questions (need a human)
1. ~~Repo visibility~~: decided. The repo stays public (team decision, 2026-12-03).
2. **RQ2 target:** the oracle without Eyes Up is about 0.73, not clearly above 0.72. Do we reframe "close to 0.89", or add non-AU context (head movement, ears forward) to the bottleneck?
3. **The exact 2022 164-clip list.** Our balanced set is 86/86 = 172 clips.
4. **Tail alignment rule** (snap a sub-frame overshoot to the last frame). Should the 3.2/3.4 s coded rows be kept?
5. **The "one code per category per time point" coding constraint:** a convention, or lost data?
6. **First-onset sentinel** for absent AUs (clip end + 0.2 s): acceptable?

## Proposed next task
Stage 2 thin slice: build a whole-face DINOv2 **ears flattener** detector under LODO, using the frozen folds and `codes_long` frame labels. Then plug its predictions into the oracle pipeline to measure the loss from manual to predicted codes. This needs the DINOv2 feature location (still an open question) or local extraction.
