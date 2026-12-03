# AGENTS.md — Anatomically Grounded Text Explanations for Canine Emotion Recognition

> Context file for AI agents (coding and research) working on this project.
> Read it fully before touching code or data. Last updated: 2026-11-23.
> Drop it in the repo root as `AGENTS.md` (or rename to `CLAUDE.md` for Claude Code).

---

## 1. The project in one paragraph

Build a system that classifies a dog's emotional state from short face videos, **positive anticipation** vs **frustration**, and explains every decision in plain language using the DogFACS facial actions (AUs) that drove it. The explanations must be:

1. anatomically grounded, independent of head pose (via SHIC-XE dense 3D correspondence),
2. expressed in DogFACS terms,
3. checked for faithfulness to the model, and
4. validated by certified DogFACS experts.

- **Team:** Tomer Einy, Emanuel Clearfield (Technion students)
- **Supervisor:** Dr. Marcelo Feighelstein, SENSE Lab. Co-supervisor: TBD.
- **Source documents:**
  - Supervisor's *Extended Project Definition: Anatomically Grounded Text Explanations for Canine Emotion Recognition* (Nov 10, 2026). **This is the spec.**
  - Boneh-Shitrit, Feighelstein, Bremhorst et al., "Explainable automated recognition of emotional states from canine facial expressions: the case of positive anticipation and frustration", *Scientific Reports* 12:22611 (2022), doi:10.1038/s41598-022-27079-w. It provides the dataset and the baselines.
  - Attia & Shemesh, *Dog Emotions AI Explainability*, student project slides (Winter 26). This is the prior baseline for region agreement.

---

## 2. Non-negotiable rules

1. **Leave-one-dog-out (LODO), 29 folds, everywhere.**
   - No dog may appear in both train and test.
   - Hyperparameters are tuned with nested CV inside the training dogs only.
   - Anything fitted is fitted on that fold's training dogs only. That includes scalers, PCA, thresholds, class weights and calibration.
2. **Terminology.** The classes are `positive_anticipation` and `frustration`, as in the 2022 protocol. Never use "happy" or "sad", whether in code, labels, plots or text. The previous student project did, and that must not be copied.
3. **Report every result per fold**, with mean and spread. Bootstrap CIs resample by dog, never by frame or clip.
4. **Negative results are findings.** Never drop a result because it doesn't help. For example, an AU that region restriction does not improve gets reported.
5. **Eyes Up ablation.** Every RQ2 classification number is reported both with and without the "Eyes Up" variable. It is a suspected protocol artifact: the experimenter delivered food slightly above the dog's eye line.
6. **RQ3 importance** is reported as absolute values, not only normalized ones.
7. **Don't invent facts.** If a data format, path or decision is unknown (see §11), stop and ask. Do not assume.
8. **Checkpoints.** Each work-plan step ends with a supervisor review. Never silently change a frozen artifact after its checkpoint, such as the folds or the data loader.

---

## 3. Dataset

The facts in this section come from the 2022 paper and the spec, **corrected by an audit of the actual files on 2026-12-03**. The full audit is in `docs/knowledge_base/09_dataset.md`.

| Item | Value |
|---|---|
| Subjects | 29 Labrador Retrievers. Dog IDs 1–30, **no ID 12**. 19 F, 10 M; mean age 5.22 y. The files list a range of 1.5–9.5 y; the paper says 2–9.5. |
| Clips | 248 clips listed. **247 usable**: clip 194 has no video, and `389.avi` has no metadata. 1920×1080, FMP4 AVI. **3.00–3.59 s and 76–91 frames per clip. FPS is 25.333 for 160 clips and 25.25 for 88.** |
| Sessions per dog | 9 trial types (`Newcondition`). Positive: P, PreN, NP. Negative: N_1, N_2, NN_1, NN_2, PNN_1, PNN_2. In total 86 P and 162 N clips; some dogs are missing a clip. |
| Balanced set | 164 clips (82 per class), made by random undersampling that keeps class balance within each dog. **Canonical unless told otherwise.** ⚠ **The list is not in our files**, and the 86 → 82 reduction is unexplained. Get the list or rebuild it, then freeze it. |
| Induction | High-value food reward. Positive condition: conditioned food expectation, giving positive anticipation. Negative condition: access to the expected food is prevented, giving frustration. |
| Annotation | Solomon Coder, 0.2 s resolution, certified coder. **16–18 annotation points per clip (0.0 to 3.0, 3.2 or 3.4 s), not 15.** 43 codes in 12 categories. **Only one code per category per timestamp.** |
| Setup | Dogs behind a transparent window, non-social context, controlled environment |

**Data files** live in `data/raw/`. The versioning rules are in README.md under "Data". **The repo must be private**, because the data is restricted.
- **Tracked:** the master table `data/raw/Study 1_Raw data.csv`, the coding-sheet CSVs (excluding the `(1)` duplicates), and the small derived CSVs.
- **Never tracked:** videos, `.arch`, `.xlsx`, `labels.csv`, and large artifacts.
- Local paths go in `configs/paths.yaml`, which is git-ignored. Its template is `configs/paths.example.yaml`.
- `data/raw/Study 1_Raw data.csv` (tracked; a copy of `videos_bundle/Study 1_Raw data.csv`) is the **master metadata and the single source of truth**. It is `;`-separated with `,` decimals and holds clip, dog, condition, `Valence` P/N, and 11 binary per-clip AUs.
- `videos_bundle/Video blinding/*.avi` holds the clips.
- `coding_sheets_csv/*.csv` holds the per-0.2 s DogFACS codes. Ignore the `X(1).csv` duplicates. Some files use `,` as the decimal separator in `Time`.
- `videos_bundle/Coding sheets/*.arch` are the Solomon Coder sources.
- `labels.csv` is **not authoritative**. It has a duplicate, a wrong dog ID and nonexistent IDs.
- **ID join rule:** the master CSV drops leading zeros from 8-digit blinded IDs. Use `zfill(8)` for IDs of 6 or more digits.

- **Frame alignment pitfall.** Use each clip's own FPS: `frame = round(t * fps)`. At 25.25 or 25.333 fps, 0.2 s is about 5.05 frames, not an integer. Align annotations to frames by timestamp (nearest frame), never by "every 5th frame".
- **Clip count discrepancy.** The prior student project reports 231 videos, and its `labels.csv` has 233 unique IDs. Treat the 164-clip balanced set from the spec as canonical.

### Core DogFACS variables

These 11 variables were used by Bremhorst et al. and in the 2022 paper.

| Code | Name | Proposed region (confirm with expert) | Notes |
|---|---|---|---|
| AU101 | Inner brow raiser | Inner brow / forehead | |
| AU145 | Blink | Eyes & lids | Motion AU; needs a temporal window |
| AU12 | Lip corner puller | Lips & lip corners | |
| AU116 | Lower lip depressor | Lips & lip corners | |
| AU25 | Lips part | Lips & lip corners | |
| AU26 | Jaw drop | Jaw / tongue | |
| AD19 | Tongue show | Jaw / tongue | |
| AD137 | Nose lick | Nose/muzzle and tongue | Motion AU. **Very rare: only 32 annotation points in our files (2 P, 30 N)**; the paper's balanced set had 40 samples |
| AD126 | Panting | Jaw / tongue | Motion AU. Coded under "gross behaviour" in the sheets |
| EAD102 | Ears adductor | Ears | |
| EAD103 | Ears flattener | Ears | Most important in the 11-variable set |

**Eyes Up** belongs to the full variable set ("eye direction codes" in the sheets). It was the strongest single predictor in 2022 and is likely a protocol artifact. In our files it covers 31.8% of P annotation points but only 6.7% of N points.

**What prior literature found:**
- Ears adductor is more common in the positive condition.
- Blink, lips part, jaw drop, nose lick and ears flattener are more common in the negative condition.
- A follow-up study added ears downward, lip corner puller, tongue show and upper lip raiser for the negative condition.
- No single variable is a reliable emotion indicator on its own.

---

## 4. Baselines and reference numbers

### 2022 paper, DogFACS-based (manual codes, leave-one-subject-out)

| Features | Model | Accuracy |
|---|---|---|
| 39 variables | Decision tree / XGBoost / Random forest | 0.71 / 0.71 / 0.72 |
| 11 variables | All three converge to one tree | 0.66 |
| Eyes Up only (from the 39 set) | Single-node tree | 0.71 |
| Ears flattener only (from the 11 set) | Single-node tree | 0.66 |

These numbers use **manual, perfect AU codes** with presence features. Treat them as an informal ceiling for AU-only classifiers. A bottleneck on *predicted* AUs is expected to do worse unless the temporal features add signal.

### 2022 paper, automated AU detectors (ResNet50, per frame, balanced)

| Variable | Acc | F1 | Samples |
|---|---|---|---|
| Ears flattener | 0.73 | 0.74 | 5,772 |
| Eyes up | 0.71 | 0.69 | 4,096 |
| Head down | 0.74 | 0.76 | 3,686 |
| Head up | 0.74 | 0.73 | 3,282 |
| Ears forward | 0.61 | 0.74 | 2,860 |
| Head turn right | 0.72 | 0.69 | 2,772 |
| Lips part | 0.61 | 0.60 | 2,176 |
| Ears adductor | 0.51 | 0.34 | 574 |
| Nose lick | 0.58 | 0.56 | 40 |

### 2022 paper, end-to-end deep learning

Setup: a linear probe on a frozen backbone, with majority vote over frames to get the video-level result.

| Backbone | Video-level acc | Frame-level acc |
|---|---|---|
| ResNet50, supervised | 0.81 | 0.75 |
| ViT, supervised | 0.82 | 0.79 |
| ResNet50, DINO | 0.81 | 0.78 |
| **ViT, DINO** | **0.89** | **0.85** |

**DINO-ViT at 0.89 video-level is the RQ2 target baseline.** Explainability in 2022 was EigenCAM heatmaps, inspected by eye only, with no quantification and no link to DogFACS terms.

### Prior student project (Attia & Shemesh, Winter 26)

- **Pipeline:** YOLOv8 detection/segmentation, then eye-landmark affine alignment, then ResNet50 (ImageNet) fine-tuned with LODO, then Grad-CAM++.
- **Classification:** mean accuracy 0.86 and F1 0.80 over 29 folds.
- **Region analysis:** Grad-CAM++ maps scored over 5 landmark-defined regions (ears, forehead, eyes, nose bridge, mouth/nose), normalized, and compared with DogFACS codes in 0.2 s windows.
- **Agreement:** only the ears agreed consistently, and weakly: **Spearman ρ = 0.127**. This is the RQ3 baseline. In the mouth/nose region the pattern reversed between classes.
- **Landmarks are not required in this project.**

---

## 5. Provided resources

The team starts with the following. It does **not** build the correspondence model.

- **Videos and DogFACS codes** (see §3).
- **SHIC-XE dog mapping.** Dense pixel-to-vertex correspondence onto a canonical 3D dog head mesh, for every frame. Includes the mesh. Ready to use.
- **SHIC-XE explanation code.** Projects classifier importance onto the mesh. It comes from the equine SHIC-XE work (IJCV).
- **Baselines.** The 2022 results, plus the code and outputs of the prior student project.
- **Compute.** The lab GPU server. DINOv2 features are computed once and cached.

**Received (2026-12-03):** videos, DogFACS coding sheets and the master metadata, in `data/raw/` (see §3 and `docs/knowledge_base/09_dataset.md`).
**Not yet received:** the SHIC-XE mapping and mesh, the SHIC-XE code, cached DINOv2 features, and the prior project's code and outputs. Their formats, paths and storage locations are **unknown** (see §11).

---

## 6. Pipeline: 5 stages, 2 explanation paths

The two explanation paths are built independently, then merged into one evidence package. That way the text can say where the paths agree.

- **AU path:** Stage 1, then Stage 2, then Stage 3.
- **SHIC-XE path:** Stage 4. It needs the Stage 1 regions to compute region importance.
- **Merge:** Stage 5.

### Stage 1 — Region segmentation from the 3D mapping
- Label the canonical mesh vertices into about 6 DogFACS-aligned regions: ears; inner brow/forehead; eyes & lids; nose/muzzle; lips & lip corners; jaw/tongue. The labelling is reviewed with a DogFACS expert.
- For each frame, map every face pixel to its vertex and then to its region. This gives one mask per region per frame, independent of pose.
- **Quality check:**
  - Overlay the masks on sample frames and inspect them.
  - Flag frames whose correspondence has low confidence.
  - Exclude frames below a threshold and report how many were excluded.
- Start coarse. Split a region further (e.g. lip corner vs. lower lip) only if the mapping resolves it reliably.
- **GO/NO-GO checkpoint.** If the mapping is unreliable on tight face crops, fall back to coarser regions, or to frames with less extreme pose, before continuing.

### Stage 2 — Region-aware DogFACS detectors (RQ1)
- **Features:** extract DinoV2 patch features per frame. Pool them inside each region mask to get one vector per region, and pool once over the whole face.
- **Detectors:** train one per DogFACS variable, fed only by the features of its own region (e.g. ear AUs from ear features).
- **Comparisons:**
  - Baseline: the same detectors fed whole-face features.
  - Control: random regions of equal area.
- **Motion AUs** (blink, nose lick, panting): add a short temporal window. The Dynamic SHIC-XE motion/appearance split may be used per region.
- **Imbalance:** handle it with weighting or resampling. Define a minimum-sample threshold up front, and report rare AUs separately.
- **Pooling detail:** DINOv2 patches (14×14 px at model input resolution) can straddle region boundaries. Use pooling weighted by mask coverage, decide on it once, and document the choice.

### Stage 3 — Concept-bottleneck emotion classifier (RQ2)
- Aggregate frame-level AU probabilities into video-level features: presence, duration, frequency and onset timing.
- Train an interpretable classifier (logistic regression, shallow tree, or a small MLP with a concept bottleneck) to predict positive anticipation vs. frustration.
- Compute per-video AU importance with SHAP, or as model coefficients × activation.
- Compare with the DINO-ViT baseline (0.89 video-level). Run the ablation with and without Eyes Up.

### Stage 4 — SHIC-XE explanation on the canonical mesh (RQ3)
- Train an end-to-end classifier on a DINOv2 backbone, and project its importance onto the mesh with the provided SHIC-XE code.
- Average the maps across frames, dogs and classes to get population-level importance maps per emotion.
- Compute region importance per video, and compare it with the Stage 3 AU importance.

### Stage 5 — Grounded LLM explanations (RQ4)
- **Evidence package**, one JSON per video:
  - prediction and confidence
  - AU timeline (onset, offset, frequency)
  - top-ranked AUs with their importance
  - region importance from SHIC-XE
  - head movement from the mesh fit
- **The LLM writes two outputs:**
  - **(A) Video description:** what the dog's face does over the clip, in DogFACS terms and plain language.
  - **(B) Decision rationale:** which AUs drove the classification, how strongly, and where the two explanation paths agree or disagree.
- **The LLM may only state facts present in the evidence package.** Every claim in the generated text is parsed and checked automatically, against the evidence and against the manual DogFACS codes.
- **Generators compared:** at least two LLMs (at least one open-weight model run locally, at least one API model) and a template-based generator as the baseline.

---

## 7. Research questions, metrics, statistics, success criteria

All results use LODO with 29 folds and are reported per fold, with mean and spread.

| RQ | Question | Metrics and statistics | Success criterion |
|---|---|---|---|
| RQ1 | Does anatomical grounding improve DogFACS detection? | F1, balanced accuracy and AUC per AU. Paired Wilcoxon signed-rank across folds, per AU, with Benjamini–Hochberg correction across AUs. | Region-aware detectors beat whole-face detectors on most core AUs |
| RQ2 | Can AU-based classification match end-to-end accuracy and stay interpretable? | Video- and frame-level accuracy, F1, per-dog accuracy. McNemar's test at video level against the baselines; bootstrap CIs resampled by dog. | Close to the 0.89 baseline, with every decision traceable to AUs |
| RQ3 | Do the two explanations agree? | Spearman correlation between AU importance and region importance, per region and class. BH-corrected; absolute and normalized importance. | Agreement reported per region; disagreements analysed, not hidden |
| RQ4a | Are the LLM explanations faithful? | Claim precision and recall vs. DogFACS codes; hallucination rate; deletion (intervention) test | Hallucination rate near zero; LLM at least as faithful as the template baseline |
| RQ4b | Are they useful? | Expert Likert ratings (correctness, completeness, clarity); Krippendorff's α; mixed model with rater and video as random effects | Experts rate LLM explanations higher than templates on clarity, with no loss in correctness |

### Ablations and controls

| Ablation | Question it answers |
|---|---|
| Region masks vs. whole face vs. random equal-area regions | Is the gain anatomical, or does any masking help? |
| Coarse (~6) vs. fine regions | How much spatial detail does the mapping support? |
| With vs. without a temporal window for motion AUs | Do blink, nose lick and panting need motion? |
| With vs. without Eyes Up | Is accuracy inflated by a protocol artifact? |
| LLM vs. template generator | Does the LLM add clarity without losing faithfulness? |

### Faithfulness protocol (RQ4)
1. **Extract and classify** each claim in the text. Claim types: AU presence, AU timing, AU importance, region importance, prediction.
2. **Check** each claim against the evidence package (consistency) and against the manual DogFACS codes (correctness).
3. **Intervention test:** set a cited AU to absent in the bottleneck. The prediction or confidence must move in the direction the text stated.
4. **Expert study:**
   - Sample: stratified, covering both classes and both correct and incorrect predictions.
   - Raters: 2–3 certified DogFACS coders.
   - Blinding: raters don't know the source of each explanation (LLM, template or ground truth).

---

## 8. Work plan

Each step ends with a supervisor checkpoint. The time estimates assume 10–14 h/week per person, with AI assistance.

The team runs two parallel tracks from week 3:
- **Track A:** the AU path.
- **Track B:** SHIC-XE plus the LLM.

Who owns which track is still TBD.

| Step | Work | Checkpoint / output | Weeks | Track |
|---|---|---|---|---|
| 1 | Onboarding: the 2022 paper, the SHIC-XE paper, the DogFACS manual (core variables), the prior report; literature on concept bottlenecks and LLM explanations | Written summary and agreed terminology | 1–2 | Joint |
| 2 | Data setup: load videos, codes and mapping; align frames to 0.2 s windows; define LODO folds | Data loader and fold definitions **frozen** | 2–3 | Joint |
| 3 | Region labelling and QC | Region masks approved with the DogFACS expert (**GO/NO-GO**) | 3–4 | A |
| 4 | Feature extraction (DINOv2, per region and whole face), plus the oracle bottleneck (team addition, §9) | Cached features for all frames | 3–4 | B |
| 5 | AU detectors, region-aware vs. whole-face, with temporal windows for motion AUs | RQ1 comparison table | 5–7 | A |
| 6 | Concept-bottleneck classifier, AU importance, Eyes Up ablation | RQ2 results vs. 0.89 | 8–9 | A |
| 7 | End-to-end DINOv2 classifier, SHIC-XE projection, per-class population maps | RQ3 agreement analysis | 5–7 | B |
| 8 | Evidence JSON schema, prompts, generation for all test videos, automatic claim checker | RQ4 faithfulness metrics | 8–10 (B), merged 10–11 | B, then joint |
| 9 | Expert evaluation (blinded ratings) | Rating results | 12–14 | Joint |
| 10 | Write-up: final report, presentation, clean code repository | Final deliverables | 12–15, week 16 buffer | Joint |

**Estimated effort:** about 290–435 person-hours in total, or about 145–220 h per person. The critical path runs through step 3 (mapping quality, expert availability) and step 9 (calendar time spent waiting for raters).

---

## 9. Team engineering conventions

These are recommended conventions, not part of the spec.

- **Thin vertical slice first.** Before scaling, push one AU through all 5 stages. Use Ears flattener: it is the most frequent (5,772 samples in 2022) and the most important in the 11-variable set. Interface problems between stages then show up early.
- **Oracle run.** Train the Stage 3 bottleneck on the manual DogFACS codes before any detector exists. This gives two things:
  - **A real ceiling for RQ2.** For reference, the 2022 manual-code trees reached 0.71–0.72. If the oracle doesn't clearly beat ~0.72, flag to the supervisor that "close to 0.89" is unlikely with predicted AUs.
  - **Real evidence for Stage 5**, so the LLM work can start before the detectors are ready.
- **Structured claims.** The LLM first emits a JSON list of claims (type, AU, value, time window), and the prose is then rendered from that list. Claim checking becomes deterministic. This changes the "parse every claim" protocol, so it **needs supervisor sign-off before adoption**.
- **One experiment runner.** Each experiment is a config (features, region set, AU, fold, seed) that writes one row to a central results table (CSV or parquet). 29 folds × ~11 AUs × 3 conditions is about 1,000 small fits, which run in minutes on cached features.
- **Leakage test.** An automated test asserts that no test-dog frames, clips or fitted statistics reach training in any fold. Run it in CI or before every experiment batch.
- **Reproducibility.** Use fixed seeds. Log the config and git commit with every run. Report only results that came from logged runs.
- **Expert study prep.** Have the sampling protocol and rating form ready by week 8, so raters receive material in week 12.

### Suggested repo layout (a proposal; adapt as needed)
```
configs/            # experiment configs
data/raw/           # read-only: videos, DogFACS codes, SHIC-XE mapping, mesh
data/derived/       # region masks, cached features, aligned annotations
src/data/           # loaders, frame-annotation alignment, LODO folds
src/regions/        # mesh vertex labels, per-frame masks, QC
src/features/       # DINOv2 extraction and region pooling
src/detectors/      # per-AU detectors (region / whole-face / random)
src/bottleneck/     # video-level aggregation, classifier, SHAP
src/shicxe/         # end-to-end classifier and mesh projection (wraps provided code)
src/evidence/       # evidence-package builder and JSON schema
src/llm/            # prompts, generators (LLMs + template), claim checker
src/eval/           # metrics, statistics, intervention test
tests/              # leakage test, alignment tests
results/            # central results table and figures
reports/            # report, presentation
```

---

## 10. Deliverables

1. Region labels for the canonical dog head mesh, with per-frame region masks for the whole dataset.
2. Trained region-aware and whole-face DogFACS detectors, with the comparison results.
3. A concept-bottleneck emotion classifier with per-video AU importance.
4. SHIC-XE importance maps per video and per class on the canonical mesh.
5. The evidence-package schema, prompts, generated explanations for all test videos, and the automatic claim checker.
6. The expert evaluation protocol and its results.
7. A documented code repository that reproduces end to end, a final report, and a presentation.

**Scope.** The student project ends when RQ1–RQ4 are answered on the 2022 dataset. External validation, the full statistical write-up and the manuscript are paper-level work that continues after the project, with the students as co-authors. The spec's deliverables list also mentions a draft manuscript; whether that is required is an open question (§11).

**Out of scope:**
- building the correspondence model
- landmark-based regions
- external datasets, unless the supervisor provides one

---

## 11. Open questions — do NOT assume answers

- Who labels the mesh vertices into regions: the students with expert review, or does it come with the mapping?
- What is the exact SHIC-XE mapping format? Per-pixel vertex IDs? Per-pixel or per-frame confidence? Which coordinate frame (full frame or face crop)?
- Are the DINOv2 features already computed? Which model size, layer and input resolution? Where are they stored?
- Which LLMs (one open-weight local, one API)? What is the API budget?
- Who is the DogFACS expert for the Stage 1 review, and when are they available? This is on the critical path.
- Who are the expert raters for step 9, and when? Annika Bremhorst is the suggested first contact.
- Is a draft manuscript a project deliverable?
- **Data questions raised by the 2026-12-03 audit** (details in `docs/knowledge_base/08_discrepancies_and_open_questions.md`, section C):
  - Where is the exact 164-clip balanced list?
  - What do the conditions P, PreN, NP, N_x, NN_x and PNN_x mean?
  - Is `389.avi` actually clip 194?
  - Which subset of the 43 codes is "the 39 variables"?
  - Were simultaneous codes within a category impossible, or just not recorded?
  - Should coding after 3.0 s (the 3.2/3.4 rows) be used?
- What are the project deadlines? Is this one semester or two?
- Who is the co-supervisor?

---

## 12. Publication context (for framing only)

- **Target:** a Q1 journal paper, with the students as co-authors.
- **Working title:** *From pixels to words: anatomically grounded, language-based explanations of canine emotion recognition.*
- **Claimed contributions:**
  1. The second cross-species transfer of SHIC-XE, after cattle (dogs are the third species, after horses).
  2. Anatomical correspondence used as model input, to improve DogFACS detection.
  3. Natural-language explanations grounded in AUs, with measured faithfulness and expert validation.
- **Why the controls exist** (anticipated reviewer objections):
  - *"This is just SHIC-XE on another species."* The AU detection gain and the language grounding exist in neither the horse nor the cattle paper.
  - *"LLM explanations are post-hoc storytelling."* Faithfulness is measured claim by claim and compared against a template baseline.
  - *"29 Labradors is too small and too narrow."* Answered with LODO, per-dog results, the Eyes Up ablation, and an external dataset if one can be obtained.
  - *"Any masking would help."* Answered with the random equal-area region control.

---

## 13. Glossary

| Term | Meaning |
|---|---|
| DogFACS | Dog Facial Action Coding System. Standardized codes for facial movements. |
| AU / AD / EAD | Action Unit / Action Descriptor / Ear Action Descriptor (DogFACS variable types). This doc uses "AU" loosely for all DogFACS variables. |
| SHIC-XE | The SENSE Lab's dense pixel-to-3D-mesh correspondence method, plus explanation projection onto the mesh (from the equine pain IJCV paper) |
| Canonical mesh | Template 3D dog head. Every vertex carries a region label. |
| Concept bottleneck | A classifier whose only input is human-interpretable concepts, here AU probabilities |
| LODO | Leave-one-dog-out cross-validation |
| Evidence package | Per-video JSON of facts the LLM is allowed to state |
| Claim checker | Automatic verifier of each generated claim against the evidence and the manual codes |
| Intervention test | Set a cited AU to absent and check that the prediction moves as the text claims |
| Oracle | The bottleneck trained on manual (ground-truth) DogFACS codes instead of predicted ones |
| Eyes Up | DogFACS variable, likely an artifact of food being delivered above eye level in the 2022 protocol |

---

## 14. Working agreements for agents

- Read §2 before writing any code that touches data splits, preprocessing or evaluation.
- Use the exact class names (`positive_anticipation`, `frustration`) and the DogFACS codes from §3.
- Keep modules small and testable. Every experiment must be reproducible from its config.
- Never put a number in a report, table or figure unless a logged run produced it. When citing prior work, use §4 and give its source.
- If AU-only results look too good (say, above 0.85), suspect leakage or Eyes Up first.
- When something in §11 blocks the work, ask the team. Don't guess.
- Report negative and null results the same way as positive ones.
