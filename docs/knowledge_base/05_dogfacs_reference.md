# 05 — DogFACS Reference

Sources: Paper 2022, Table 1 (definitions) and Table 4 (sample counts); AGENTS.md §3 (proposed regions); Bremhorst 2019/2022 and Pedretti 2022 as summarised in the 2022 paper.
⚠ The region assignments are **proposals** and must be confirmed with a DogFACS expert in Stage 1. The full list of all 39 variables is **not** in our documents; get it from the dataset or the DogFACS manual (Waller et al. 2013).

## The 11 core variables (Bremhorst 2019; Paper 2022, Table 1)

They were selected for prevalence ≥10% in either condition and at least substantial intercoder agreement.

| Code | Name | Official definition (Table 1) | Proposed region | Temporal? | Literature direction |
|---|---|---|---|---|---|
| AU101 | Inner brow raiser | Protuberance above the eye moves dorsally and obliquely towards the midline | Inner brow / forehead | — | — |
| AU145 | Blink | Both eyelids move towards and touch each other, covering the eye for **less than 0.5 s** | Eyes & lids | **Yes**. Under 0.5 s means at most about 2 annotation points at 0.2 s | ↑ frustration |
| AU12 | Lip corner puller | Lip corners move caudally | Lips & lip corners | — | ↑ frustration (2022 follow-up) |
| AU116 | Lower lip depressor | Lower lip moves ventrally | Lips & lip corners | — | — |
| AU25 | Lips part | Any lip separation | Lips & lip corners | — | ↑ frustration |
| AU26 | Jaw drop | Lower jaw moves ventrally in a relaxed manner and teeth are separated | Jaw / tongue | — | ↑ frustration |
| AD19 | Tongue show | Tongue is protruded at least until the inner lower lip | Jaw / tongue | — | ↑ frustration (2022 follow-up) |
| AD137 | Nose lick | Tongue moves out of the mouth towards the nose and wipes it | Nose/muzzle + tongue | **Yes** | ↑ frustration |
| AD126 | Panting | Mouth is open, tongue is protruded, and dog breathes shortly and quickly | Jaw / tongue | **Yes** | — |
| EAD102 | Ears adductor | Ears move dorsally towards the midline of the head; bases of both ears come closer together | Ears | — | ↑ **positive** |
| EAD103 | Ears flattener | Ears move caudally | Ears | — | ↑ frustration; the single most important of the 11 (tree acc 0.66) |

## Other variables named in our sources (members of the 39 set or close to it)

| Variable | Where it appears | Notes |
|---|---|---|
| **Eyes up** | Paper 2022 (top predictor in the 39 set, acc 0.71 alone; detector 0.71 acc on 4,096 samples) | **Suspected protocol artifact** (food delivered above the eyeline). Mandatory ablation. Region: eyes & lids, but it is a gaze/direction variable |
| Head up / Head down / Head turn right | Paper 2022, detectors (0.72–0.74 acc) | Head-movement variables. They overlap with the "head movement from mesh fit" in the evidence package. Possible confounds, like Eyes up |
| Ears forward | Paper 2022, detector (acc 0.61, F1 0.74); Pedretti 2022 | More frequent in the positive condition; audience- and attention-related |
| Ears downward | Bremhorst 2022 | ↑ frustration |
| Upper lip raiser | Bremhorst 2022 | ↑ frustration, but reward-type dependent |

## In our coding sheets (audit 2026-12-03; full codebook in [09_dataset.md](09_dataset.md) §3)

- The sheets use **names, not numeric codes**: for example `ears flattener`, not `EAD103`. Map names to codes in one constants module.
- **Categories:**
  - *upper face AU*: inner brow raiser, blink, eye closure
  - *lower face AU*: jaw drop, nose wrinkler & upper lip raiser, lip corner puller, lower lip depressor, upper lip raiser, lip pucker, mouth stretch
  - *lips part*: its own column
  - *action descriptors*: tongue show, nose lick, suck, lip wipe, blow
  - *ear action descriptors*: ears flattener, forward, adductor, downward, rotator
  - *gross behaviour*: includes **panting**, plus sniff, vocalisation, chewing, lick, body shake
  - *head direction codes*
  - *eye direction codes*: includes **eyes up**
  - *not visible* / *unscorable*: exclusion flags
  - *selfmade*: squint
- **Only one code per category per 0.2 s point**, so two ear codes or two lower-face AUs never co-occur in the data.
- **Annotation-point counts for the 11 core AUs:** ears flattener 1,577 · lips part 834 · inner brow raiser 454 · jaw drop 137 · blink 105 · ears adductor 89 · tongue show 82 · lip corner puller 56 · panting 52 · nose lick 32 · lower lip depressor 27.
- **Context codes:** eyes up 644 · ears forward 443 · head up 813 · head down 748.
- **Nose lick has only 32 points (2 of them positive).** Lower lip depressor has 27 and panting 52. Below any sensible detector threshold, these will probably go in the "rare AUs reported separately" bucket.

## Sample counts in the paper (Paper 2022, Table 4; balanced frame sets)

Ears flattener 5,772 · Eyes up 4,096 · Head down 3,686 · Head up 3,282 · Ears forward 2,860 · Head turn right 2,772 · Lips part 2,176 · Ears adductor 574 · **Nose lick 40**.

These counts come from the 2022 balancing rule, and they are frame images rather than annotation points. Our counts will differ; recompute them from the raw codes in step 2.

## Key facts from the literature for writing explanations

- **No single DogFACS variable is a reliable emotion indicator on its own** (Bremhorst 2022). Ears flattener has high sensitivity and low specificity. Generated text must not imply that one AU "proves" an emotion.
- DogFACS variables can work as *cues* (accompanying a state) or as *signals* (communicative, audience-dependent; Pedretti 2022). In our non-social setup the audience effect is minimised by design.
- In 2022, nine videos had **no coded variable** at all (8 positive, 1 negative). The evidence package and the LLM must handle a video with no detected AUs gracefully.

## Annotation timing facts

- The paper's figure is one coded frame every 200 ms, or 15 points per 3 s clip. **The actual sheets have 16–18 points per clip (0.0 to 3.0/3.2/3.4 s)**, because clips run 3.00–3.59 s.
- Clip FPS is 25.333 or 25.25, with 76–91 frames per clip. **Align by timestamp using each clip's own FPS**, never by stepping every 5th frame.
- Blink lasts less than 0.5 s, so it can fall between annotation points. Expect label noise for short events.
