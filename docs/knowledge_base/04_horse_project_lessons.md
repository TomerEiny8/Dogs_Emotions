# 04 — Horse Emotions Part B: Explainability and Motion (sister SENSE Lab project)

**Source:** *Explainable Recognition of Horse Emotional States — What the models look at, and what motion adds*. Special Project, Part B. Student: Omer; supervisors Hovav Gazit & Marcelo Feighelstein. The full slide text and speaker notes are in `sources/horse_part_b_slides.txt`.

**Why it matters to us:** it is the closest existing worked example of a **SHIC-based region mapping and region-level explainability analysis** from the same lab. It is effectively the prototype of our Stage 1 and Stage 4, and of the "Dynamic SHIC-XE" motion idea for motion AUs. Many of its hard-won lessons transfer directly.

## Setup

- **15 horses, 59 videos, 38,326 frames**, 4 treatments arranged on a valence × arousal circumplex:

  | Treatment | Valence | Arousal |
  |---|---|---|
  | T1 scratch | positive | low |
  | T2 food | positive | high |
  | T3 pinch | negative | low |
  | T4 spray | negative | high |

- **Leave-one-horse-out:** train on 13 horses, pick the checkpoint on 1, test on the 15th. The test horse never takes part in training *or* checkpoint selection.
- The video is cut into 30-frame sequences; the video label is the majority vote over sequences.
- **GrayST input:** grey frames t−5, t and t+5 stacked into the RGB channels, so the image model gets a hint of motion. Backgrounds are removed.
- **Part A detector:** two experts, each an LSTM over DINOv2-B embeddings of 30-frame sequences, combined by late fusion.
  - The valence expert reads GrayST frames; the arousal expert reads single frames.
  - Valence video accuracy 0.85; arousal 0.64; 4-state accuracy / macro-F1 0.56 / 0.55.
  - A single 4-class network was worse (video F1 0.36–0.39).

## Region mapping (template for our Stage 1)

1. **SHIC:** each pixel's feature is compared with all **5,004 mesh points**, and the pixel takes the **single best match (argmax)**.
2. **Atlas:** each mesh point belongs to one region. There are **15 coarse regions**, and 40 fine ones (mostly left/right splits) used for figures only.
3. Each pixel then has a region, which can be painted back onto the frame.

How the atlas was built (a useful recipe for labelling the dog mesh):
- The **8 head regions** (ears, eyes, above the eyes, mouth, nostrils, nasal, cheek, masseter) are **the supervisor's own parcellation**, imported point by point from his **PLY file**. A dog-head parcellation may already exist too, so ask (see 08).
- The body regions were grown from anatomical seed points, with growth slowed at concave creases. Left and right were mirrored.
- Clean-up: the head was made symmetric, small islands were absorbed into their neighbours, and borders were regrown.
- Left/right names were checked against side-view videos.
- **Stability check on video:** on the highest-motion videos only about 6% of pixels change coarse region between consecutive frames (9% at the fine level), so the regions are stable enough to aggregate.
- **Region pixel counts:** the mouth is thin on the mesh but has a median of 275 px per frame. Some regions (the tail) are often hidden. We should report pixels per region per frame for the dog regions too, especially for the inner brow and lip corners.
- Tools: Python with NumPy and **trimesh** (mesh and PLY), **MeshLab** for inspection, and the SHIC model.

## Problems found in Part A's explanation pipeline. **Avoid all three.**

1. **Region scores tracked region size (r = 0.996)**, so every map looked alike. Raw region sums or means of importance mostly measure area.
2. **A fold-mapping mismatch** meant the explained model had *seen the horse in training*. This is leakage in the explainability stage itself.
3. **A threshold at 0.8** silently zeroed small values.

Part A also used a *soft* pixel→mesh assignment, spreading each pixel over all 5,004 points weighted by similarity. Part B replaced it with a hard argmax.

## Enrichment metric E (a candidate region-importance measure for RQ3)

```
E = (importance in region / pixels in region) / (importance on animal / pixels on animal)
  = share of importance / share of pixels
```

- E = 1 means exactly what the region's size predicts; above 1 means more evidence per pixel than average; below 1 means less.
- Aggregation: compute per frame, take the mean per horse, then the median over horses. Report a 95% bootstrap interval over horses and a horse-level test with FDR across regions. Charts colour regions red, blue or grey for "reliably above 1", "reliably below 1" and "indistinguishable".
- Example: nostrils hold 3.8% of the pixels and ≈6.2% of the importance, so E = 1.63. The trunk holds 18% of each, so E ≈ 0.97.
- **Note for us:** the spec asks for RQ3 importance in **absolute and normalised** forms. E is a size-normalised measure. Proposing it as an *additional* normalisation needs supervisor agreement.
- Masking alternative (R): for models where LIME doesn't fit, **black out a region, re-run the model, and measure the drop in confidence**, then normalise per pixel the same way. Drops and pixels are summed per animal before dividing, because per-frame ratios were unstable. R is useful as a cross-check on SHIC-XE region importance, and it is close to our intervention-test logic.

## Explainability sanity checks (adopt them)

- **Randomisation test (Adebayo et al.):** re-initialise the model and explain it again. If the map doesn't change, it explains the *input*, not the model.
  - For the horse LIME maps, per-frame maps passed (ρ 0.26–0.38 with a random model, against 0.94 between repeat runs).
  - **Averaged per horse, a random model also ranked the muzzle high (ρ 0.87–0.89).** The model-specific effect is therefore **real − random**.
- Untrained and label-shuffled copies of the motion model gave almost the same region ranking (ρ ≈ 0.83). Training mainly added a stronger response, with confidence drops about 6× larger.
- **Split-half reliability** of the maps: 0.94 for valence, 0.55–0.79 for arousal.
- Check maps on **correct vs. wrong** frames separately. A wrong model looked at the same places, but the evidence pointed the other way.
- **Framing confound:** positive videos showed more of the head. Class comparisons should use per-pixel measures.
- **Robustness:** leave-one-animal-out on the medians, and minimum visible-pixel thresholds of 50/100/200 px. No verdict flipped.
- **Wording discipline:** "the regions the model relies on", **not** "where the animal expresses emotion". Part of the signal reflects how the treatment was delivered. The same applies to our Eyes Up issue.

## Findings (for context)

- **Valence model:** positive class on the muzzle (nasal 1.70, nostrils 1.63, cheek 1.45); negative class on the hind legs and trunk.
- **Arousal image model:** near chance. Its maps copy the positive-valence map (ρ = 0.89), so it has no arousal anatomy of its own.
- **Motion** (Farnebäck pixels moved per 5 frames): T1 3.4 < T2 5.6 < T3 6.6 < T4 9.7. Significant in all 15 regions, and it survives normalising by horse size.
  - Motion separates arousal **only within a valence branch**: low-arousal T3 moves more than high-arousal T2.
- **Motion-weighted enrichment ME** = (Σ I·m / Σ I) / mean m. For the valence model it was 0.96–1.05, so the evidence is not placed on the moving parts.
- **Valence detector:** image only 0.847, motion only 0.814, joined 0.797, averaged 0.836. Motion adds nothing measurable on top of the image.
- **Final 4-state detector:** image valence, then a valence-routed RAFT-flow-picture → DINOv2 → LSTM arousal model. Video F1 went from 0.548 to **0.661** (+20.6%) and T4 recall from 0.67 to 0.78. Pre-registered, with 13 of 15 horses better at the sequence level.
- With 15 animals, differences of 1–3 points between variants cannot be shown statistically. Expect the same with 29 dogs.

## Motion measurement (relevant to motion AUs and the "Dynamic SHIC-XE" option)

- Three methods were benchmarked on frames t−5, t, t+5, each **cropped around the animal's own box** so that whole-body translation cancels:

  | Method | Keypoint ρ ↑ | Synthetic ρ ↑ | Brightness ↓ | Leakage ↓ | Jitter ↓ | Role |
  |---|---|---|---|---|---|---|
  | Farnebäck | 0.54 | 0.75 | 0.02 | 0.10 | 0.50 | main measure |
  | RAFT | 0.59 | 0.90 | 0.02 | 0.34 | 0.76 | comparator; better as model input |
  | 3D vertex diff. | 0.28 | — | 0.86 | 0.07 | 0.22 | not used: measures appearance change, not motion |

- The benchmark protocol was **committed before computing any metric**. The reference was pose keypoints (DeepLabCut SuperAnimal-Quadruped), plus synthetic warps, brightness-only changes, background leakage and jitter.
- **The flow picture:** RAFT flow is rendered as an HSV colour image (direction → hue, speed → brightness, on a fixed scale) and fed to the *same* frozen DINOv2. Motion then gets the same rich features as appearance. Rendering Farnebäck flow this way was the *worst* option.
- RAFT output changes slightly across GPU models, so it was pinned to one GPU model for reproducibility.
- **Use for us:** for blink, nose lick and panting, per-region flow statistics or flow pictures inside the SHIC region masks are a ready-made design. Our clips are 3 s at 25.25 fps (about 76 frames), much shorter than the horse videos, so the temporal windows must be short.

## Process practices worth copying

- **Pre-registration:** lock the final model or metric choice and the statistical test *before* looking at the test results.
- Every reported number is strictly held out, including checkpoint selection.
- Use means over **3 seeds**.
- Upper bounds (e.g. routing by *true* valence, which gave 0.785) are labelled clearly as not reachable by the deployed model. This is the same idea as our oracle bottleneck.
- Speaker notes define every metric (ρ, E, R) in plain words, which is a good model for our report.
