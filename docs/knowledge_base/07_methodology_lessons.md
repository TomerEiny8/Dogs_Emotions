# 07 — Methodology Lessons and Pitfalls (consolidated)

Each item names its origin: **[Spec]**, **[P22]** (paper 2022), **[Prior]** (Attia & Shemesh), **[Horse]** (Horse Part B), or **[AG]** (AGENTS.md).

## Data and splits

1. **Use LODO, 29 folds, everywhere, including in explainability.** [Spec][AG] The horse project found that a fold mismatch meant the *explained* model had seen the test animal. [Horse] Each per-video explanation must come from the model of the fold in which that dog was held out.
2. **Fit everything inside the fold:** scalers, PCA, thresholds, class weights, calibration, and also the low-confidence threshold for frame exclusion, if it is tuned. [AG]
3. **Select checkpoints and early stopping on training dogs only**, never on the test dog. [Horse]
4. **The balanced set is canonical: 164 clips, balanced per dog.** [P22][Spec] Fix the undersampling seed and freeze the clip list in step 2.
5. **Align by timestamp.** At 25.25 fps, 0.2 s = 5.05 frames. [AG] The prior project averaged groups of 5 frames, which drifts. [Prior]
6. **Dog IDs:** the prior project's IDs run from 1 to 30 with no dog 12. [Prior] Verify the mapping against the raw data before freezing the folds.
7. **Watch for dog-level collapse.** In the prior project some dogs scored 0.52–0.62, and one never predicted the minority class. [Prior] Report per-dog accuracy and inspect the outliers.

### Data handling (from the 2026-12-03 audit, [09](09_dataset.md))

7a. **One source of truth:** `Study 1_Raw data.csv` (`sep=';'`, `decimal=','`). Not `labels.csv`, which has a duplicate, a wrong dog ID and nonexistent IDs.
7b. **ID join:** for blinded IDs, `zfill(8)` IDs of 6 or more digits. The master CSV drops leading zeros.
7c. **Per-clip FPS** (25.333 or 25.25). Never hard-code 25.25. Read the real frame count by decoding, and cross-check it against `CAP_PROP_FRAME_COUNT`.
7d. **Coding-sheet parsing:** the `Time` decimal may be `,` or `.`. The trailing `lips part` column may be missing. Skip the `X(1).csv` duplicates. Treat the "not visible" and "unscorable" codes as masks, not negatives.
7e. **Coded span:** sheets run past 3.0 s, to 3.2 or 3.4 s. Decide whether to include those rows (D12), and apply the decision identically to labels and to features.
7f. **One code per category per timestamp.** AUs in the same category (e.g. lower face AU) are mutually exclusive in the labels. Don't treat absence-because-another-code-was-chosen as a confident negative without considering this (D17).
7g. **Exclude the orphans:** clip 194 (no video) and `389.avi` (no metadata), until the question is resolved.
7h. **Privacy:** the repo must be private. Never commit videos, `.arch`, `.xlsx` or `labels.csv` (README "Data"), and never print dog names.
7i. **Condition sub-types** (P/PreN/NP, N/NN/PNN) and the short-ID vs. blinded-ID batches could act as confounds (recording batch, trial order). Check that the classifier isn't learning the batch. For example, report accuracy per condition type.

## Confounds

8. **Eyes Up** is a probable artifact (food above the eyeline). Report every RQ2 number with and without it. [P22][Spec] Head up and Head down may carry similar protocol information; consider them in the same ablation family (suggestion, needs supervisor sign-off).
9. **Framing confound:** classes may differ in how much face is visible or in the pose. Use per-pixel or size-normalised measures for region comparisons. [Horse]
10. **Suspect leakage or artifacts** if AU-only accuracy looks too good (above 0.85). [AG] The best manual-code tree in 2022 reached 0.72. [P22]

## Explanation measurement

11. **Region importance confounded by region size.** In the horse project naïve scores correlated r = 0.996 with region size. [Horse] The spec requires absolute plus normalised importance. Consider adding enrichment E = importance share / pixel share. [Horse]
12. **Use hard assignment (argmax pixel → vertex)**, not a soft spread across vertices. [Horse]
13. **No silent thresholds** on importance maps; a 0.8 cut zeroed small values in horse Part A. [Horse]
14. **Randomisation sanity check (Adebayo):** compare the trained model's maps with a random-weights model and a label-shuffled model. The model's own contribution is real − random. [Horse]
15. **Split-half reliability** of the population maps. [Horse]
16. **Separate correct and incorrect predictions** in the map analysis. [Horse][Spec: the expert sample includes incorrect predictions]
17. **Masking or occlusion (R)** is an independent cross-check of region importance, and is close in spirit to the intervention test. [Horse]
18. **Wording:** say "regions the model relies on", not "where dogs express emotion". [Horse] No single AU is a reliable indicator on its own. [P22 / Bremhorst 2022]

## Detection (RQ1)

19. **DINOv2 patches can straddle region boundaries.** Pool weighted by mask coverage, decide once, and document it. [AG]
20. **Random equal-area region control** answers "does any masking help?". [Spec]
21. **Rare AUs** (nose lick: 40 samples in 2022). Set a minimum-sample threshold *before* the experiments and report rare AUs separately. [Spec][AG]
22. **Motion AUs** (blink < 0.5 s, nose lick, panting) need a temporal window. [P22][Spec] Horse evidence: RAFT flow pictures through DINOv2 worked best as model input, Farnebäck was the most robust *measure*, and 3D vertex differences track appearance rather than motion. Crop around the face box so head translation cancels. [Horse]
23. **The 2022 augmentation rule:** no horizontal flip or rotation for *orientation* variables (head turn, eyes up, …). [P22] This matters for "head turn right" and for any left/right region split.

## Classification (RQ2)

24. **Oracle bottleneck on manual codes.** This is in the spec's ablation list ("predicted vs ground-truth AUs") and in AGENTS §9. If the oracle doesn't beat about 0.72, "close to 0.89" is unlikely, so flag it early.
25. **Majority vote vs. probability averaging** for the video label: decide once, apply to all models, and report both levels. [P22][Horse]
26. **Small-sample statistics:** with 15 horses, gains of 1–3 points couldn't be shown. [Horse] With 29 dogs, expect wide CIs. Bootstrap by dog, and use McNemar at video level. [Spec]

## Process

27. **Pre-register** the metric, model choice and statistical test before looking at test results. [Horse]
28. **Freeze artifacts at checkpoints** (loader, folds, region labels). [Spec][AG]
29. **Fixed seeds, several seeds** (the horse project used 3). Log the config and git commit with every run. [AG][Horse]
30. **Pin GPU-sensitive models** (RAFT output varied across GPUs). [Horse]
31. **Negative results are findings.** [Spec]
32. **Terminology:** `positive_anticipation` / `frustration`. The prior project used "Happy/Sad" and also called DogFACS codes "veterinarian annotations"; avoid both. [Spec][Prior]

## LLM explanations (RQ4)

33. **Evidence-only prompting.** Every claim is typed (presence, timing, AU importance, region importance, prediction) and checked against the evidence *and* the manual codes. [Spec]
34. **The intervention test** checks that the text's stated direction matches the model's behaviour when a cited AU is ablated. [Spec]
35. **Template baseline**, plus an evidence ablation: full vs. AU-only vs. region-only. [Spec]
36. **Videos with no detected AUs** (2022 had nine with no codes at all). The generator must say so rather than invent cues. [P22]
37. **Structured-claims-first generation** (AGENTS §9) is a team proposal that needs supervisor sign-off.
