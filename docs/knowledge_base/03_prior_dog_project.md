# 03 — Prior Student Project: "Dog Emotions AI Explainability" (Attia & Shemesh)

**Source:** final presentation slides, Winter 26, dated 25/08/26. Students: Maya Attia, Netta Shemesh. Supervisors: Marcelo Feighelstein, Hovav Gazit. Context: "Project B / A".
The file we were given is named `מצגת סיום - אנונימיזציה בוידאו - העתקה (3).pptx` ("final presentation – video anonymization – copy"), but the content is this dog-emotions project. Several slides (3, 4, 20, 21, 23, 25, 27, 28, 30) are images or charts whose underlying numbers weren't extractable. Full text: `sources/attia_shemesh_dog_emotions_slides.txt`.

**Role in our project:** it is the **RQ3 baseline** (region agreement, ears ρ = 0.127) and a list of things to do better.

## Goal (as they stated it)

"Develop an explainable AI system for classifying emotions in dogs, providing insight into the facial regions driving the model's predictions, and evaluating whether the model's attention aligns with the facial cues identified by veterinarians."

## Data (as they describe it)

- 29 dogs and **231 labelled videos**, labelled as **"Happy" or "Sad"**. ⚠ The terminology is wrong, and we must not copy it (AGENTS §2). The 231 count also differs from the 248 raw / 164 balanced in the 2022 paper, for reasons unknown.
- The `labels.csv` we received (2026-12-03) is very likely their label file: 233 unique videos, 29 dogs, 153 N / 81 P. It contains errors: a duplicated video with conflicting dog and label, a wrong dog ID, and 2 nonexistent IDs (see [09](09_dataset.md) §5). **Their results may be affected by these label errors.** For example, video 52518760 is labelled both P and N.
- Pre-annotated **facial landmarks** for every frame (we don't need them).
- "Veterinary" FACS annotations every 0.2 s. These are actually DogFACS codes from a certified coder; the slides call them "veterinarian" annotations.
- Dog IDs in their per-dog table run from **1 to 30 with no dog 12** (29 dogs). Our ID mapping must be checked against the raw data.

## Pipeline

1. **Data preparation:** video → frames. **YOLOv8** detection and segmentation for background removal. A **face aligner** uses the eye landmarks and an affine transform to centre the eyes.
2. **ResNet50**, ImageNet-pretrained and fine-tuned for the 2 classes, under **leave-one-dog-out CV** (29 models).
3. **Explainability maps:** **Grad-CAM++**, chosen as "faster than LIME" and because it exploits differentiability. The pipeline figure says "Grad-CAM++ + LIME". Per-frame maps are averaged into a per-video explanation (both image and heatmap averaged over the video's frames). Their conclusion: "the model is consistent throughout the video".
4. **Region analysis:**
   - The face is split into **5 landmark-defined regions**: ears, forehead, eyes, nose bridge, mouth/nose.
   - Mean activation is taken per region and then **normalised across the regions**, giving a relative attention distribution that sums to 1.
   - Frames are averaged in groups of 5 to match the 0.2 s DogFACS windows.
   - Per region, they compare attention when the "vet" code is 0 vs 1: Spearman ρ with FDR, plus F1, mean and median.

## Classification results

- The headline numbers are a mean accuracy of **0.86** and a mean F1 of **0.80** across the 29 folds.
- **These are frame-level metrics.** The per-dog table counts TP/TN/FP/FN in the hundreds per dog: 362–740 frames per dog, **17,025 frames in total**.
- The total matches roughly 231 clips × ~75 frames, i.e. the **unbalanced** set: 6,422 frames of the "TP+FN" class vs 10,603 of the other, about 38/62. A majority-class predictor would therefore score about 0.62 frame accuracy.
- The numbers are **not comparable** to the 2022 video-level 0.89, which was measured on the balanced set.
- Which class counts as "positive" (TP) is not stated.

Computed from their per-dog table:

| Statistic | Value |
|---|---|
| Mean accuracy over dogs | 0.865 (median 0.923, SD 0.138) |
| Mean F1 over dogs | 0.805 |
| Pooled frame accuracy | 0.862 |
| Dogs below 0.75 accuracy | 7, 11, 14, 16, 18, 23, 24 |
| Worst dogs | **18: 0.52** (353 FP, i.e. predicted everything as one class); **23: 0.57, F1 = 0** (never predicted the TP class); 24: 0.62 |

**Lesson:** the per-dog spread is large. Some dogs collapse completely to one class. Report per-dog results, and look for dog-specific failure modes (pose, lighting, the dog's baseline expression).

## Region agreement results (the RQ3 baseline)

| Region | Mean attention, vet = 0 | Mean attention, vet = 1 | Relative change | Spearman ρ | FDR q |
|---|---|---|---|---|---|
| **Ears** | 0.171 | 0.189 | +10.5% | **0.127** | 3.5e-13 |
| Forehead | 0.184 | 0.187 | +1.5% | 0.009 | 0.757 |
| Eyes | 0.215 | 0.218 | +1.5% | 0.004 | 0.800 |
| Nose bridge | 0.228 | 0.219 | −3.8% | −0.038 | 0.067 |
| Mouth / Nose | 0.194 | 0.201 | +3.7% | 0.035 | 0.068 |

- Only the ears show a significant but **weak** association. The other regions show none.
- Their own note: "veterinary annotations were not always accompanied by increased model attention to the same region."
- They suggest the cause "may reflect fewer veterinary annotations in some regions".
- **Mood-dependent:** the ears pattern is relatively consistent across classes, while in mouth/nose **the pattern reversed between classes**.
- **Attention patterns by class (in their terms):** "Happy" (positive) got more attention to the forehead and eyes, the upper face. "Sad" (frustration) got more attention to the ears, nose bridge and mouth/nose, the lower face.

## Weaknesses we are designed to fix

| Prior project | Why it's a problem | Our approach |
|---|---|---|
| Landmark-defined 2D regions | Depend on pose and on landmark accuracy | SHIC-XE pose-invariant 3D regions |
| Attention normalised to sum to 1 across regions | Relative only; region **size** isn't controlled (see horse project: region scores tracked size at r = 0.996) | Report absolute **and** normalised importance (spec); consider a size-normalised enrichment E (see 04) |
| Grad-CAM++ on a fine-tuned ResNet, used post hoc | Visual only, with no link to DogFACS concepts | Concept bottleneck over AUs, plus SHIC-XE on DINOv2 |
| Heatmap averaged over the whole video | Can blur short AU events (blink, nose lick) | Per-frame or 0.2 s-window alignment by timestamp |
| "Average 5 frames" for 0.2 s windows | 25.25 fps means 0.2 s is 5.05 frames, so the windows drift | Align by timestamp to the nearest frame |
| Frame-level accuracy on unbalanced data, reported as headline | Inflated relative to chance and not comparable to 0.89 | Video- and frame-level metrics on the balanced set, per fold, bootstrap by dog |
| "Happy/Sad" labels | Wrong construct | `positive_anticipation` / `frustration` |
| No sanity check of the explanation method | Can't tell model evidence from input structure | Random-weights checks (as in the horse project) |

## Their own "challenges" slide

Analysing complex data and preparing it; turning Grad-CAM++ output into quantitative measures; bridging AI and veterinary interpretation.

## Resources we may inherit (per spec: "code and outputs of the previous student project")

YOLOv8 crops, aligned frames, landmark files, per-fold ResNet models, Grad-CAM++ maps. Their location and format are unknown (open question).
