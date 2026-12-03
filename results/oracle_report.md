# How well can DogFACS codes alone predict the emotional state? (Oracle concept bottleneck)

**For:** Dr. Marcelo Feighelstein · **From:** Tomer Einy, Emanuel Clearfield · **Date:** 2026-12-03 · **Work-plan link:** RQ2 ceiling (spec ablation "bottleneck on ground-truth vs predicted AUs")

## Goal

Before building any detector, we wanted the **upper bound** for an interpretable classifier that only sees DogFACS variables. We fed the **manual** codes (perfect, coder-made) into simple models that predict `positive_anticipation` vs `frustration`. Whatever accuracy this "oracle" reaches is the most an AU-based concept bottleneck can hope for once real detectors replace the manual codes.

## Data

| | |
|---|---|
| Clips used | 247 of 248. Clip 194 has no video file; `389.avi` has no codes or metadata. |
| Dogs | 29 Labrador Retrievers (IDs 1–30, no ID 12) |
| Labels (full set) | 86 positive_anticipation, 161 frustration. Each dog has 2–3 positive and 4–6 frustration clips. |
| Labels (balanced set) | Per-dog undersampling of frustration clips to match each dog's positives: 86 / 86 = 172 clips, 10 random seeds |
| Annotation | Manual DogFACS coding every 0.2 s, 16–18 time points per clip |
| Source of truth | The master table `Study 1_Raw data.csv`. The separate `labels.csv` was not used: it has known ID errors. |

## Method

**Features per clip.** For each of the 11 core DogFACS variables (inner brow raiser, blink, lip corner puller, lower lip depressor, lips part, jaw drop, tongue show, nose lick, ears adductor, ears flattener, panting) plus **Eyes Up**:
- *presence*: does it occur at all?
- *proportion*: the share of time points where it is coded
- *number of onsets*: how many separate times it starts
- *first-onset time*: when it first appears; if it never appears, the end of the clip plus 0.2 s

**Three feature sets.**
- **A:** presence only, 11 variables. A sanity check against the 2022 paper.
- **B:** all four features, 11 variables plus Eyes Up.
- **C:** B without Eyes Up. This is the mandatory ablation, because Eyes Up is suspected to be an artifact of the protocol (food delivered above the dog's eyeline).

**Two interpretable models.**
- Logistic regression, with standardisation and class weighting.
- A decision tree of depth 3 or less.

**Validation.**
- Leave-one-dog-out over 29 folds: each dog is tested once, by a model that never saw that dog.
- Model settings were tuned inside each fold, using the training dogs only.
- We report the mean and the spread (SD) across the 29 folds.

## Results

Each cell is the mean ± SD across the 29 dogs. On the balanced set, accuracy equals balanced accuracy.

| Feature set | Model | Full set: accuracy | Full set: balanced acc. | Full set: AUC | Balanced set: accuracy | Balanced set: AUC |
|---|---|---|---|---|---|---|
| A: presence, 11 AUs | Logistic reg. | 0.70 ± 0.17 | 0.70 ± 0.18 | 0.75 ± 0.23 | 0.71 ± 0.21 | 0.76 ± 0.24 |
| A: presence, 11 AUs | Tree | 0.70 ± 0.17 | 0.68 ± 0.18 | 0.68 ± 0.18 | 0.69 ± 0.21 | 0.69 ± 0.21 |
| B: + timing + Eyes Up | Logistic reg. | **0.79 ± 0.16** | **0.79 ± 0.20** | **0.87 ± 0.17** | **0.77 ± 0.21** | **0.88 ± 0.18** |
| B: + timing + Eyes Up | Tree | 0.75 ± 0.14 | 0.73 ± 0.17 | 0.77 ± 0.22 | 0.73 ± 0.18 | 0.78 ± 0.20 |
| C: B without Eyes Up | Logistic reg. | 0.73 ± 0.17 | 0.73 ± 0.18 | 0.82 ± 0.18 | 0.73 ± 0.20 | 0.81 ± 0.21 |
| C: B without Eyes Up | Tree | 0.66 ± 0.20 | 0.69 ± 0.19 | 0.71 ± 0.20 | 0.69 ± 0.20 | 0.69 ± 0.21 |

The SDs are large because each dog contributes only 6–9 test clips, so one misclassified clip moves that dog's accuracy by 11–17 points. Full per-dog numbers and F1 are in `oracle_folds.csv` and `oracle_summary.md`.

## What drives the decisions

![Model coefficients and tree importances](oracle_coefficients.png)

- **Pointing to frustration:**
  - how much of the clip shows **ears flattener** (the strongest frustration signal in both B and C);
  - more lips part and nose lick;
  - lower lip depressor appearing late or not at all (it is slightly more common in positive clips).
- **Pointing to positive anticipation (set B):** **Eyes Up**. Its onsets, proportion and early appearance all point the same way.
- **The tree in set B** splits first on the Eyes Up proportion (about half of all importance), then on the ears-flattener proportion.
- **SHAP values agree:** ears-flattener proportion ranks first, followed by Eyes Up onsets and first-onset time.
- This matches the literature: ears flattener and nose lick are more frequent in frustration; ears adductor is more frequent in the positive condition.
- **Caveat:** set C's coefficients are larger in absolute size because its tuning chose weaker regularisation. Compare the *ranking* within a panel, not the bar lengths across panels.

## What the Eyes Up ablation shows

- Eyes Up is coded in 70% of positive clips but only 22% of frustration clips.
- Used alone, it classifies **0.755** of clips correctly.
- **Removing it** from the richer feature set lowers accuracy from 0.79 to 0.73 and AUC from 0.87 to 0.82.
- With logistic regression, the presence-only baseline (A) scores 0.70 and set B scores 0.79. About 6 of those 9 points disappear when Eyes Up is removed. So roughly **two-thirds of the gain** comes from a single variable that may simply reflect where the food was held. The timing features contribute the remaining ~3 points.
- **The high B result is not leakage:** with labels shuffled within each dog, the same pipeline drops to chance (0.50 balanced accuracy).
- **Our recommendation:** treat set C (about 0.73) as the honest AU-only ceiling, and report B alongside it.

## Comparison with the 2022 paper

| | 2022 paper (manual codes) | This oracle (LODO) |
|---|---|---|
| 11 variables, presence | 0.66 | 0.70–0.71 (A) |
| 39 variables (trees / forest) | 0.71–0.72 | — |
| Eyes Up alone | 0.71 | 0.755 |
| Best AU-based result | 0.72 | 0.79 with Eyes Up, 0.73 without |
| End-to-end DINO-ViT (video level) | **0.89** | — |

Our presence-only result reproduces the paper's range, so the data pipeline behaves as expected. Timing features help modestly.

## Limitations

- **This is a ceiling, not a system.** Predicted AUs will be noisier, especially for rare variables: nose lick has only 32 coded time points in the whole dataset.
- **Not the same clip set as 2022.** The exact 164-clip balanced list from 2022 is not in our files; our balanced set has 172 clips. It's also unclear whether the 2022 deep-learning 0.89 was validated leave-one-dog-out.
- **Small test folds:** 6–9 clips per dog give a wide fold-to-fold spread. No significance test against the baselines has been run yet (McNemar, dog-level bootstrap).
- **Coding constraints:** the coding scheme records at most one code per category per time point, and some clips are coded up to 3.4 s. Both were used as given.
- **"Never occurs" encoding:** the first-onset time of an absent action is encoded as "after the clip ended". It is a simple choice that could be refined.

## Proposed next step

1. **Discuss the target with the supervisor.** If the AU-only ceiling without Eyes Up is about 0.73, the RQ2 claim should be reframed: "interpretable and within X points of the oracle", rather than "close to 0.89". The alternative is to add non-AU context variables (head movement, ears forward) to the bottleneck.
2. **Start Stage 2 with a thin vertical slice:** one detector (ears flattener, the most frequent and most informative variable). Once it exists, the oracle provides an immediate measure of how much accuracy is lost to detection errors.
