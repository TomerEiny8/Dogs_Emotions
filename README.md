# Dogs Emotions: Anatomically Grounded Text Explanations for Canine Emotion Recognition

This project classifies short dog face videos as `positive_anticipation` or `frustration`, and explains each decision in DogFACS terms.

- **Team:** Tomer Einy, Emanuel Clearfield (Technion).
- **Supervisor:** Dr. Marcelo Feighelstein (SENSE Lab).

| Where | What |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Project spec and binding rules |
| [`docs/knowledge_base/`](docs/knowledge_base/README.md) | Background notes |
| [`STATUS.md`](STATUS.md) | Status of the latest run |

## Setup

```bash
pip install -r requirements.txt
cp configs/paths.example.yaml configs/paths.yaml   # then edit videos_dir
python -m src.data.prepare      # regenerate data/derived (needs the videos for fps/frame counts)
python -m pytest                # acceptance + repo-hygiene tests
python -m src.bottleneck.oracle # oracle concept bottleneck (Task 2)
```

## Data

> The dataset comes from the 2022 authors (shared on request). Only small analysis files are tracked; videos stay on Google Drive.

**In git (small, needed for analysis):**
- `data/raw/Study 1_Raw data.csv` is the master table: video → dog, condition, valence. It is the **source of truth**.
- `data/raw/coding_sheets_csv/` holds the 248 per-0.2 s DogFACS coding sheets. The byte-identical `(1)` duplicates are left out.
- `data/derived/` holds the deterministic outputs of `src/data/prepare.py`: `metadata.csv`, `codes_long.csv`, `presence_by_video.csv` and `video_probe.csv`.
- [`data/DATA_REPORT.md`](data/DATA_REPORT.md) is the first-pass data report. The full audit is in `docs/knowledge_base/09_dataset.md`.

**Not in git:**
- **Videos.** There are 248 `.avi` clips, about 1.3 GB. They live in the team's **shared Google Drive folder; ask Tomer for access**.
  1. Download the `Video blinding` folder to any local folder.
  2. Set `raw.videos_dir` in your `configs/paths.yaml` to that folder.
- **Other excluded files:**
  - Solomon Coder `.arch` files (the CSVs hold the same content).
  - The `.xlsx` copies of the master table.
  - `labels.csv`, which has known errors and **must not be used**.
  - Large derived artifacts: features, masks, checkpoints.
  - Secrets.

**Regenerating `data/derived/`:** run `python -m src.data.prepare`. It reads the master table and coding sheets from git, and probes each video in `videos_dir` with ffprobe (or cv2) for fps and frame count.
- The probe result is cached in `data/derived/video_probe.csv`. With that file present, the other derived files rebuild without the videos.
- Pass `--reprobe` to re-read the videos.

**Known data facts:**
- There are 247 usable clips from 29 dogs: 86 `positive_anticipation` and 161 `frustration`.
- Clip 194 has no video, and `389.avi` has no codes; both are excluded.
- Clips are 25.333 or 25.25 fps. Frames are aligned per clip by `round(t * fps)`.
