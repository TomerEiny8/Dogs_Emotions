# 08 — Discrepancies Between Sources, and Open Questions

Don't resolve any of these by assumption. Raise them with the supervisor, ideally at the step 1 checkpoint.

## A. Discrepancies found while building this knowledge base

| # | Issue | Details | Suggested action |
|---|---|---|---|
| D1 | **Is the 0.89 baseline a LODO number?** | Paper 2022 states leave-one-subject-out as the validation method, but the deep-route methods say models were "trained ... on the whole dataset" and tested on frames of the same balanced set. It also calls the setup a "linear probe on a fixed backbone" while giving backbone learning rates. | Ask Marcelo (a co-author) how the 0.89 was validated. If it wasn't strict LODO, re-run a DINO-ViT / DINOv2 baseline under our frozen folds (Stage 4 trains an end-to-end DINOv2 model anyway). |
| D2 | **Oracle bottleneck: a "team addition" or part of the spec?** | AGENTS §8 and §9 call it a team addition. The spec's ablation table already lists "Bottleneck on predicted vs. ground-truth AUs (upper bound)". | It is already in the spec. Treat it as required. Fix the wording in AGENTS.md. |
| D3 | **Ablations missing from AGENTS.md** | The spec also lists "LLM with full evidence vs. AU-only vs. region-only". | Add it to AGENTS §7. |
| D4 | **Clip count: 231 vs 248 vs 164** | The prior project reports 231 videos; the paper has 248 raw and 164 balanced. | Use 164 (spec). Ask why 231 exists (corrupt clips? missing mapping?). |
| D5 | **Prior project's 0.86 is frame-level and unbalanced** | Their per-dog table totals 17,025 frames with about a 38/62 class split. AGENTS §4 lists "mean accuracy 0.86, F1 0.80" without saying it is frame-level. | Always label it "frame-level, unbalanced, mean over folds". Don't place it next to 0.89 as if comparable. |
| D6 | **Prior project explainability: Grad-CAM++ alone, or Grad-CAM++ plus LIME?** | The slides justify Grad-CAM++ over LIME, but the pipeline figure says "Grad-CAM++ + LIME". | Check their code when we receive it. |
| D7 | **Are the DINOv2 features precomputed?** | The spec's resource table says "precomputed once and cached"; step 4 says "extract and cache". AGENTS §11 lists it as open. | Ask: are they provided, and which model size, layer and resolution? Were they computed on face crops or full frames? |
| D8 | **Draft manuscript as a deliverable** | The spec lists it under step 10 and in the deliverables, but the supervisor notes say the manuscript is paper-level work after the project. | Ask. |
| D9 | **Is Eyes up available to the bottleneck?** | The spec's Stage 2 trains detectors "per DogFACS variable" over regions, and Eyes up is among the 39. Whether the bottleneck uses the 11 core variables, all 39, or "enough samples" is not specified. | Decide the AU set at the step 5/6 checkpoint (for example, the 11 core plus Eyes up and the head variables, with and without them). |
| D10 | **The prior project slides' file name** | The file is named "video anonymization final presentation" but holds the dog-emotions slides. | No action; just be aware of it. |

## B. Open questions (from the spec's supervisor notes and AGENTS §11, consolidated)

**Data and resources**
1. What exactly is the SHIC-XE mapping format? Per-pixel vertex IDs or feature similarities? Is there a per-pixel or per-frame confidence? Which coordinate frame: full 1920×1080 frame or face crop? Is there a mesh-fit pose (for "head movement")?
2. Is there already a **region parcellation of the dog mesh**? In the horse project, the 8 head regions came from the supervisor's own PLY parcellation. Or do we label it ourselves with expert review?
3. Where do the videos, codes, mapping, mesh, cached features and prior-project outputs live? In what format? Can they be accessed from our machines, or only on the lab GPU server?
4. Is there a list of all 39 DogFACS variables with their codes, and the dataset's clip and dog ID scheme?
5. Was the 2022 balancing list (the exact 164 clips) kept, or do we re-sample?
6. Which face crops: the 2022 Mask-RCNN crops, the prior YOLOv8 crops, or crops derived from the SHIC mask?

**People and timeline**
7. Who is the co-supervisor? (Hovav Gazit co-supervised both related projects. Just a note, not an assumption.)
8. Who is the DogFACS expert for the Stage 1 review, and when are they available? This is on the critical path.
9. Who are the 2–3 expert raters for step 9, and when? Annika Bremhorst is the suggested first contact.
10. What are the project deadlines? Is this one semester or two?
11. Who owns Track A (AU path) and who owns Track B (SHIC-XE + LLM)?

**Methods**
12. Which LLMs (one open-weight local, one API)? What is the API budget?
13. Is structured-claims-first generation acceptable in place of parsing free text?
14. May we use enrichment E (size-normalised region importance, from the horse project) as an extra normalisation for RQ3?
15. Is there a second dataset for external validation (the Bremhorst food/toy follow-up, the Pedretti audience study)? It is out of student scope unless provided.
16. What is the authorship plan for the paper?
