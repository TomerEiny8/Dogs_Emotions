# 01 — Project Spec (Supervisor's Extended Project Definition)

Source: *Extended Project Definition (Supervisor): Anatomically Grounded Text Explanations for Canine Emotion Recognition*, Nov 10, 2026, Dr. Marcelo Feighelstein. The full text is in `sources/spec_extended_project_definition.txt`.

> **This is the authoritative document.** When anything else disagrees with it, the spec wins unless the supervisor says otherwise.

## Overview

The system classifies a dog's emotional state (**positive anticipation vs. frustration**) from video and explains each decision in plain language, using the DogFACS facial actions that drove it.

Three core ideas:
1. **Anatomical grounding.** SHIC-XE dense correspondence maps every face pixel to a vertex of a canonical 3D dog head. Every vertex carries a facial-region label, so each frame gets a **pose-invariant region segmentation**.
2. **Region-aware DogFACS detection.** Each detector sees only the features of its own region. This is expected to beat whole-face detectors.
3. **Grounded text explanations.** An LLM receives a structured evidence package (AU timeline, AU importance, region importance, prediction). It writes a video description and a decision rationale, stating only what the evidence supports.

## Motivation and the gap

- The 2022 study showed that emotions can be recognised, but its explanations were **too coarse** (decision trees over manual codes) or **too visual** (EigenCAM inspected by eye).
- The prior student project (Shemesh & Attia, 2026) found that only the ears matched DogFACS, and only weakly (ρ = 0.127). Its landmark regions also depend on pose and on landmark accuracy.
- **The gap:** no existing work gives explanations that are (1) anchored to anatomy independently of pose, (2) expressed in DogFACS terms, (3) checked for faithfulness to the model, and (4) used to improve the model itself.
- **Terminology:** use "positive anticipation" and "frustration". **Never "happy/sad".**

## Positioning against related work

| Work | Species | Role of anatomy / explanation | What this project adds |
|---|---|---|---|
| SHIC-XE (IJCV) | Horses, pain | Post-hoc importance projected onto the canonical mesh | The same projection, reused as the region-importance path |
| Dynamic SHIC-XE | Horses, valence and arousal | Motion vs. appearance split of importance | Per-region motion features for blink, nose lick and panting |
| SHIC-XE cattle paper | Cattle | First transfer to a second species | Dogs as the third species, with DogFACS codes every 0.2 s as ground truth for the AU path |
| Boneh-Shitrit et al. 2022 | Dogs | DogFACS trees, plus EigenCAM inspected by eye | Same data and labels. Baseline 89% (DINO-ViT), AU detectors at 51–74% |
| Shemesh & Attia 2026 | Dogs | Landmark regions + Grad-CAM++, compared with DogFACS | Baseline for region agreement (ears only, ρ = 0.127) |

**The key novelty is a change of role.** SHIC-XE correspondence becomes an *input to the model* and the *grounding for language*, rather than only a post-hoc map.

## Research questions

| RQ | Question | Objective |
|---|---|---|
| RQ1 | Does anatomical grounding improve DogFACS detection? | Compare region-restricted with whole-face AU detectors, using the same data and validation |
| RQ2 | Can AU-based classification match end-to-end accuracy and stay interpretable? | Concept bottleneck (AUs → emotion) vs. DINO-ViT at 89% video-level |
| RQ3 | Do the two explanations agree? | AU importance (bottleneck) vs. region importance (SHIC-XE), per class and per region |
| RQ4 | Are the LLM explanations faithful and useful? | Claim accuracy vs. manual codes, hallucination rate, expert ratings |

## Provided resources (students do **not** build the correspondence model)

| Resource | Content | Notes |
|---|---|---|
| Videos | 29 Labradors, 248 clips × 3 s, 25.25 fps, 1920×1080 | 164 clips after balancing (82/class) |
| DogFACS annotations | 39 variables every 0.2 s, certified coder | 11 core variables (Bremhorst); rare ones such as nose lick have few samples |
| SHIC-XE dog mapping | Dense pixel → vertex correspondence onto a canonical 3D dog head, per frame | Ready to use, mesh included |
| SHIC-XE explanation code | Projects classifier importance onto the mesh | From the equine IJCV work |
| Baselines | 2022 results; code and outputs of the previous student project | Comparison only; **landmarks not required** |
| Compute | Lab GPU server | "Foundation-model features (DINOv2) are precomputed once and cached" |

**LODO must be kept throughout:** no dog may appear in both train and test.

## Methodology: 5 stages, 2 explanation paths

The AU path (stages 1→2→3) and the SHIC-XE path (stage 4) are built independently and merged in stage 5, so the text can say where they agree.

**Stage 1 — Region segmentation.** Label mesh vertices into ~6 DogFACS-aligned regions (ears, inner brow/forehead, eyes & lids, nose/muzzle, lips & lip corners, jaw/tongue), with DogFACS expert review. Map each pixel to its vertex and then its region, giving one mask per region per frame. QC: overlay masks on sample frames and flag low-confidence frames. Start coarse and split only where the mapping resolves the split reliably.

**Stage 2 — Region-aware detectors.** Extract DINOv2 patch features per frame and pool them per region mask (plus once over the whole face). Train one detector per DogFACS variable on its own region's features. Baseline: the same detectors on whole-face features. Motion AUs (blink, nose lick, panting) get a short temporal window, optionally with the Dynamic SHIC-XE motion/appearance split. Handle imbalance by weighting or resampling, and report rare AUs separately.

**Stage 3 — Concept bottleneck.** Aggregate frame-level AU probabilities into video-level features (presence, duration, frequency, onset timing). Train an interpretable classifier (logistic regression, shallow tree, or a small MLP with a concept bottleneck). Compute per-video AU importance (SHAP, or coefficients × activation). Compare with 89%, with and without "Eyes up".

**Stage 4 — SHIC-XE on the mesh.** Train an end-to-end classifier on a DINOv2 backbone and project its importance onto the mesh. Average across frames, dogs and classes to get population maps per emotion. Compute region importance per video and compare it with the Stage 3 AU importance.

**Stage 5 — Grounded LLM.** One evidence JSON per video, containing: prediction and confidence; AU timeline (onset, offset, frequency); top AUs with importance; SHIC-XE region importance; head movement from the mesh fit. Two outputs: **(A) a video description** and **(B) a decision rationale** that says where the paths agree or disagree. Only facts from the evidence are allowed, and every claim is parsed and checked automatically. Compare **≥2 LLMs plus a template baseline**. The supervisor notes ask for at least one open-weight local model and one API model.

## Work plan (each step ends with a supervisor checkpoint)

1. Onboarding and literature (2022 paper, SHIC-XE paper, DogFACS manual, prior report; concept bottlenecks and LLM explanations). Output: written summary and agreed terminology.
2. Data setup: load videos, codes and mapping; align frames to 0.2 s windows; define LODO folds. Output: **loader and folds frozen**.
3. Region labelling and QC. Output: masks approved with the DogFACS expert (**GO/NO-GO**).
4. DINOv2 feature extraction and caching, pooled per region and whole face.
5. AU detectors, region-aware vs. whole-face, with temporal windows for motion AUs. Output: RQ1 table.
6. Bottleneck classifier, AU importance, Eyes-up ablation. Output: RQ2 vs. 89%.
7. End-to-end DINOv2, SHIC-XE projection, per-class population maps. Output: RQ3 agreement.
8. Evidence schema, prompts, generation for all test videos, claim checker. Output: RQ4 faithfulness.
9. Expert evaluation, blind to the source (LLM / template / ground truth).
10. Write-up: final report, presentation, clean repo, **and a draft manuscript** (see 08 for the scope question).

## Evaluation (all LODO, reported per fold with mean and spread)

| RQ | Metrics | Statistics | Success criterion |
|---|---|---|---|
| RQ1 | F1, balanced accuracy, AUC per AU | Paired Wilcoxon signed-rank across folds per AU; Benjamini–Hochberg across AUs | Region-aware beats whole-face on most core AUs |
| RQ2 | Video- and frame-level accuracy, F1, per-dog accuracy | McNemar at video level vs. baselines; bootstrap CIs resampled by dog | Close to 89%, with every decision traceable to AUs |
| RQ3 | Rank correlation AU importance vs. region importance | Spearman per region × class, BH-corrected; absolute *and* normalised importance | Agreement reported per region; disagreements analysed |
| RQ4a | Claim precision/recall vs. DogFACS codes; hallucination rate; deletion test | — | Hallucination ≈ 0; LLM ≥ template on faithfulness |
| RQ4b | Expert Likert ratings (correctness, completeness, clarity) | Krippendorff's α; mixed model with rater and video as random effects | LLM > template on clarity, no loss in correctness |

Hyperparameters are tuned with nested CV inside the training dogs only. **Negative results count as findings.**

## Ablations and controls (the full list in the spec)

| Ablation | Question |
|---|---|
| Region masks vs. whole face vs. **random equal-area regions** | Is the gain anatomical, or does any masking help? |
| Coarse (~6) vs. fine regions | How much spatial detail does the mapping support? |
| With vs. without a temporal window for motion AUs | Do blink, nose lick and panting need motion? |
| With vs. without "Eyes up" | Is accuracy inflated by the protocol artifact? |
| **Bottleneck on predicted vs. ground-truth AUs** | Upper bound: how much is lost to detector errors? |
| **LLM with full evidence vs. AU-only vs. region-only** | Which evidence makes the text better? |
| LLM vs. template generator | Does the LLM add clarity without losing faithfulness? |

The two bolded rows are in the spec but missing from the ablation table in AGENTS.md (see 08).

## Faithfulness protocol (RQ4)

1. Extract each claim and classify it: AU presence, AU timing, AU importance, region importance, prediction.
2. Check it against the evidence (consistency) and against the manual DogFACS codes (correctness).
3. **Intervention test:** set a cited AU to absent in the bottleneck. The prediction or confidence must move in the stated direction.
4. **Expert study:** a stratified sample (both classes, correct and incorrect predictions), 2–3 certified DogFACS coders, blinded to the source.

## Deliverables

Region labels for the mesh plus per-frame masks; region-aware and whole-face detectors with their comparison; the bottleneck classifier with per-video AU importance; SHIC-XE maps per video and per class; the evidence schema, prompts, generated explanations and claim checker; the expert evaluation protocol and results; a reproducible repo; the final report, a presentation and a draft manuscript.

## Risks and mitigations

| Risk | Effect | Mitigation |
|---|---|---|
| Correspondence too coarse for small regions (lip corner vs. lower lip) | Fine AUs share a region | Start with ~6 regions; split only where quality allows |
| Low-confidence mapping on some frames (extreme pose, blur) | Noisy region features | Flag and exclude below a threshold; report how many |
| Rare AUs (nose lick) | Weak detectors | Report separately; restrict the bottleneck to AUs with enough samples |
| Small single-breed dataset | Limited generalisation | Strict LODO; seek a second dataset |
| "Eyes up" artifact | Inflated accuracy | Ablation with and without it |
| LLM hallucination | Unfaithful explanations | Evidence-only prompting, automatic claim checking, template baseline |
| Overlap with the IJCV SHIC-XE paper | Reviewers question novelty | Position as correspondence used as *model input* and *text grounding* |

## Publication context

- Q1 journal, with the students as co-authors. Working title: *From pixels to words: anatomically grounded, language-based explanations of canine emotion recognition.*
- Contributions: (1) the second cross-species transfer of SHIC-XE (after cattle); (2) correspondence as model input to improve DogFACS detection; (3) AU-grounded natural-language explanations with measured faithfulness and expert validation.
- Candidate venues: *Scientific Reports* or *Applied Animal Behaviour Science* if the story is the detection and explanation gains; *Engineering Applications of AI* or *Expert Systems with Applications* if the story is the method. Check quartiles at submission.
- Anticipated reviewer objections and planned answers:
  - "This is just SHIC-XE on another species." The AU detection gain and the language grounding are new.
  - "LLM explanations are post-hoc storytelling." Claim-level faithfulness against a template baseline.
  - "29 Labradors is too narrow." LODO, per-dog results, the Eyes-up ablation, an external dataset.
  - "Any masking helps." The random equal-area control.

## Supervisor notes (decisions to settle before kickoff)

- **GO/NO-GO at step 3:** region masks on close-up head frames are the critical test. If the mapping is unreliable on tight face crops, fall back to coarser regions or less extreme poses.
- **Student scope vs. paper scope:** the student project ends at the final report, with RQ1–RQ4 answered on the 2022 dataset. External validation, the full statistical write-up and the manuscript are paper-level work that may continue afterwards.
- Still to confirm: who labels the mesh vertices; the LLM choice (one open local model, one API model); a co-supervisor; 2–3 certified DogFACS raters (Annika Bremhorst as first contact); a second dataset (e.g. the Bremhorst follow-up food/toy study or the Pedretti audience study); the authorship plan.
- The spec states that students normally get a *shorter* summary that leaves out positioning, reviewer strategy and these notes. We have the full version.
