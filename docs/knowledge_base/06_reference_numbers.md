# 06 — Reference Numbers (all baselines, with comparability notes)

Rule (AGENTS §14): **cite prior numbers only from this table, with their source.** None of these numbers are our results.

## RQ2 targets: emotion classification (dogs)

| Number | What | Level | Validation | Data | Source | Comparable to our RQ2? |
|---|---|---|---|---|---|---|
| **0.89** | DINO-ViT (ViT-S/8) + linear head, majority vote | Video | Stated LOSO for the study; deep-route wording ambiguous | Balanced 164 | Paper 2022, Table 5 | **Primary target.** Confirm its validation protocol (08) |
| 0.85 | DINO-ViT | Frame | same | same | Paper 2022, Table 6 | Frame-level target |
| 0.81 / 0.82 / 0.81 | ResNet50 supervised / ViT supervised / ResNet50 DINO | Video | same | same | Paper 2022, Table 5 | Secondary |
| 0.75 / 0.79 / 0.78 | same three | Frame | same | same | Paper 2022, Table 6 | Secondary |
| 0.72 | Random forest on 39 **manual** variables | Video | LOSO | Balanced 164 | Paper 2022, Table 2 | Informal ceiling for AU-only (manual, presence) |
| 0.71 | DT / XGB on 39 manual variables | Video | LOSO | same | Paper 2022, Table 2 | same |
| 0.71 | **Eyes up** alone (manual) | Video | LOSO | same | Paper 2022, Table 3 | Shows how much one artifact-prone variable carries |
| 0.66 | 11 manual variables (one tree) | Video | LOSO | same | Paper 2022, Table 2 | Ceiling for the 11-AU bottleneck with presence features |
| 0.66 | **Ears flattener** alone (manual) | Video | LOSO | same | Paper 2022, Table 3 | Single-AU floor to beat |
| 0.652 | Tree over AU pairs (precision 0.651, recall 0.902) | Video | — | — | Paper 2022, Fig. 5 | Minor |
| 0.86 / F1 0.80 | ResNet50 fine-tuned (Attia & Shemesh) | **Frame**, mean over 29 folds | LODO | **Unbalanced** ~231 clips (17,025 frames; ~38/62 class split) | Prior project slide 11–12 | **Not comparable** to 0.89 (different level, balance and data count) |

## RQ1 references: DogFACS detection (dogs)

ResNet50 per frame on balanced per-variable sets, from Paper 2022, Table 4. Precision, recall and F1 refer to the "present" class.

| Variable | Acc | P | R | F1 | n |
|---|---|---|---|---|---|
| Ears flattener | 0.73 | 0.72 | 0.77 | 0.74 | 5,772 |
| Eyes up | 0.71 | 0.67 | 0.71 | 0.69 | 4,096 |
| Head down | 0.74 | 0.76 | 0.76 | 0.76 | 3,686 |
| Head up | 0.74 | 0.78 | 0.69 | 0.73 | 3,282 |
| Ears forward | 0.61 | 0.73 | 0.75 | 0.74 | 2,860 |
| Head turn right | 0.72 | 0.76 | 0.64 | 0.69 | 2,772 |
| Lips part | 0.61 | 0.59 | 0.62 | 0.60 | 2,176 |
| Ears adductor | 0.51 | 0.32 | 0.37 | 0.34 | 574 |
| Nose lick | 0.58 | 0.46 | 0.70 | 0.56 | 40 |

These are only loosely comparable: balanced subsets, a special negative-sampling rule, and an unspecified split. RQ1's real comparison is **internal** (region vs. whole-face vs. random, the same folds, paired tests).

## RQ3 reference: explanation–annotation agreement (dogs)

Grad-CAM++ on ResNet50, 5 landmark regions, attention normalised across regions, 0.2 s windows (prior project, slide 24):

| Region | ρ | FDR q |
|---|---|---|
| Ears | **0.127** | 3.5e-13 |
| Forehead | 0.009 | 0.76 |
| Eyes | 0.004 | 0.80 |
| Nose bridge | −0.038 | 0.067 |
| Mouth/Nose | 0.035 | 0.068 |

Note that this ρ relates *attention* to *manual codes*. Our RQ3 relates *SHIC-XE region importance* to *bottleneck AU importance*, which is a different pairing. Report the attention-vs-codes comparison too, so the comparison is like for like.

## Methodology references (horses; same lab)

| Number | What | Source |
|---|---|---|
| r = 0.996 | Region importance vs. region size in naïve region scoring (the failure case) | Horse Part B |
| ~6% (9% fine) | Pixels changing region between consecutive frames, on the highest-motion videos | Horse Part B |
| ρ 0.87–0.89 | Random-weights model's per-horse region ranking vs. the trained model's (the input-structure effect) | Horse Part B |
| 0.94 | Split-half reliability of the valence region maps | Horse Part B |
| 0.847 | Valence video accuracy, image-only model | Horse Part B |
| 0.548 → 0.661 | 4-state video macro-F1, Part A → final motion-routed model | Horse Part B |
