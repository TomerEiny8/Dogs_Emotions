# 09 — The Dataset (audit of the files we received, 2026-12-03)

Every number on this page comes from inspecting the actual files on 2026-12-03, not from the paper. Where they disagree with the paper or the spec, the disagreement is logged in [08](08_discrepancies_and_open_questions.md).

> **Restricted data.** The 2022 paper says the dataset is "available upon request". The repo must be **private**. Only the master table, the coding-sheet CSVs and the small derived CSVs are tracked; videos, `.arch`, `.xlsx` and `labels.csv` are not (README "Data").

## 1. Layout in the repo

```
data/raw/   (read-only; only "Study 1_Raw data.csv" + coding_sheets_csv/*.csv are tracked, repo must be private)
├── Study 1_Raw data.csv                    # tracked copy of the master table
├── labels.csv                              # 3 cols: video, dog id, label (P/N). Secondary; has errors, see §5
├── coding_sheets_csv/                      # 258 files = 248 coding sheets + 10 identical "(1)" duplicates
│   ├── 6.csv, 13.csv, ...                  # short-ID videos
│   └── 01045319.csv, ...                   # 8-digit blinded-ID videos
└── videos_bundle/
    ├── Video blinding/   *.avi  (248)      # the clips
    ├── Coding sheets/    *.arch (248)      # Solomon Coder project files (source of the CSVs)
    ├── Study 1_Raw data.csv                # ★ MASTER METADATA: one row per clip (248), ';'-separated, ',' decimal
    ├── Study 1_Raw data.xlsx               # the same CSV wrongly imported into one column (ignore)
    └── Study 1_Raw data(1).xlsx            # identical copy of the .xlsx (ignore)
```

The original download folders were `Videos-20261203T090913Z-1-001`, `Coding_sheets_csv-20261203T090900Z-1-001` and `labels.csv`.

## 2. Master metadata: `Study 1_Raw data.csv`

**Format:** separator `;`, decimal `,` (for example age `3,5`). Read it with `pd.read_csv(path, sep=';', decimal=',')`.

**Columns:** `Name video and annotation file; Dog ID; Dog Name; Newcondition; Sex; Age; Trial; Valence`, followed by **11 binary per-clip AU columns**: Inner brow raiser, Blink, Lip corner puller, Lower lip depressor, Lips part, Jaw drop, Tongue show, Nose lick, Ears adductor, Ears flattener, Panting. A value of 1 means the AU occurs anywhere in the clip.

- **248 clips, 29 dogs.** Dog IDs run from 1 to 30, **with no ID 12**. This matches the prior project's table.
- **19 F and 10 M, ages 1.5–9.5, mean 5.22.**
  - The paper says the age range is 2–9.5. Dog 14, Millie, is listed as 1.5.
- **`Valence`** is `P` or `N`. This is the class label: P → `positive_anticipation`, N → `frustration`.
- **`Dog Name`** is in the file (e.g. Luna, Maisie). Never put dog names in outputs, plots or reports; use `Dog ID`.

### Conditions (`Newcondition`): 9 trial types, each dog gets at most one clip per type

| Newcondition | Valence | # clips | ID scheme | `Trial` column |
|---|---|---|---|---|
| P | P | 28 (dog 7 has none) | short numeric | 4–9 |
| PreN | P | 29 | short numeric | 5–10 |
| NP | P | 29 | 8-digit blinded | empty |
| N_1 | N | 28 (dog 15 has none) | short numeric | 6–10 |
| N_2 | N | 29 | short numeric | 6–10 |
| NN_1 | N | 26 | 8-digit blinded | empty |
| NN_2 | N | 23 | 8-digit blinded | empty |
| PNN_1 | N | 29 | 8-digit blinded | empty |
| PNN_2 | N | 27 | 8-digit blinded | empty |

- **The full data has 86 P clips and 162 N clips.** 28 dogs have 3 P clips; dog 7 has 2.
- Per dog, the N/P counts are: 19 dogs with 6/3, 6 dogs with 5/3, 3 dogs with 4/3, and 1 dog with 6/2.
- **The data falls into two batches:**
  - Short IDs (6, 13, 22, …): conditions P, PreN, N_1 and N_2, 114 clips, with trial numbers.
  - 8-digit blinded IDs (01045319, …): conditions NP, NN_x and PNN_x, 134 clips, with no trial numbers.
  - This probably reflects different phases of the Bremhorst protocol or blinding rounds. **What the condition codes mean is not documented in our files. Do not guess; ask (08).**
- **The balanced 164-clip set (82/82) is not in the files.** With 86 P clips and per-dog balancing, it is unclear which 4 P clips were dropped (see 08).

### Per-clip AU prevalence (share of clips with the AU present, from the master CSV, all 248 clips)

| AU | N (frustration) | P (positive) | Direction |
|---|---|---|---|
| Inner brow raiser | 0.809 | 0.826 | ≈ |
| Blink | 0.370 | 0.209 | N↑ |
| Lip corner puller | 0.191 | 0.140 | N↑ |
| Lower lip depressor | 0.080 | 0.128 | P↑ |
| Lips part | 0.407 | 0.256 | N↑ |
| Jaw drop | 0.395 | 0.221 | N↑ |
| Tongue show | 0.241 | 0.198 | N↑ |
| Nose lick | 0.173 | 0.023 | N↑↑ |
| Ears adductor | 0.031 | 0.151 | P↑↑ |
| **Ears flattener** | **0.710** | **0.360** | N↑↑ |
| Panting | 0.191 | 0.163 | ≈ |

These match Bremhorst 2019. **10 clips have none of the 11 AUs** (8 P, 2 N). The paper reported 9 clips "with no variables" on the balanced set.

## 3. Coding sheets (`coding_sheets_csv/*.csv`, exported from Solomon Coder `.arch`)

- **One file per clip**, named by the clip ID. The leading zeros of 8-digit IDs are kept (e.g. `01045319.csv`).
- **Time resolution 0.2 s** (`TimeResolution 0.2000` in `.arch`).
- **Decimal separator varies:** 236 of the 248 files write times as `"0,20"` and 12 write `0.20`. Parse with `.str.replace(',', '.')`.
- **Rows per clip: 16, 17 or 18** (times 0.0 → 3.0, 3.2 or 3.4). That is **not the 15 points** the docs assume.
  - The `marker` column has `start` at 0.0 in every file, and `stop` at 3.0 (103 files), 3.2 (89) or 3.4 (56).
  - The stop time tracks the clip's real duration (§4). For example, clips with stop = 3.4 last 3.41–3.59 s.
- **Two header variants.** One includes the trailing `lips part` column; the other doesn't have the column at all.

### Columns = Solomon categories. ⚠ Only one code per category per timestamp

`Time | not visible | unscorable | upper face AU | lower face AU | action descriptors | ear action descriptors | gross behaviour | selfmade | marker | head direction codes | eye direction codes | lips part`

- Every cell holds **at most one code**. Within a category, codes are effectively mutually exclusive at each 0.2 s point.
  - For example, **jaw drop and lip corner puller can't both be recorded at the same time**, because both are "lower face AU".
  - Lips part has its own column, so it *can* co-occur with jaw drop.
- **This is a property of the annotation scheme.** Detector targets and co-occurrence statistics must respect it. Ask the coder or supervisor whether simultaneous same-category actions were possible but unrecorded.

### Codebook (45 buttons in the `.arch`; occurrence counts are annotation points across the 248 clips)

| Category | Codes (count) |
|---|---|
| not visible | lower face not vis (72), entire face not vis (61), frontal region not vis (27), eyes not vis (17) |
| unscorable | unscorable (6) |
| upper face AU | inner brow raiser (454), blink (105), *eye closure (0)* |
| lower face AU | jaw drop (137), nose wrinkler & upper lip raiser (123), lip corner puller (56), lower lip depressor (27), upper lip raiser (24), lip pucker (15), mouth stretch (2) |
| lips part | lips part (834) |
| action descriptors | tongue show (82), nose lick (32), suck (4), lip wipe (3), *blow (0)* |
| ear action descriptors | ears flattener (1,577), ears forward (443), ears adductor (89), ears downward (56), *ears rotator (0)* |
| gross behaviour | sniff (373), panting (52), vocalisation (10), chewing (9), lick (7), body shake (2) |
| head direction codes | head up (813), head down (748), head turn left (585), head turn right (560), head tilt left (65), head tilt right (17) |
| eye direction codes | **eyes up (644)**, eyes turn right (351), eyes turn left (271), eyes down (43) |
| selfmade | squint (10) |
| marker | start, stop |

- **43 behaviour codes in total, besides start and stop.** The papers' "39 variables" is some subset; which one is not documented (08).
- Note that **panting is in "gross behaviour"**, not "action descriptors".
- **"Not visible" and "unscorable" codes mark frames to exclude or mask** in detector training. 177 points are not visible and 6 are unscorable.

### Per-annotation-point prevalence (1,448 P points, 2,723 N points)

| Code | P | N | Notes |
|---|---|---|---|
| ears flattener | 260 (18.0%) | 1,317 (48.4%) | Most frequent AU. Thin-slice candidate |
| **eyes up** | **461 (31.8%)** | 183 (6.7%) | The strongest P marker: a protocol artifact (food above the eyeline) |
| ears forward | 192 (13.3%) | 251 (9.2%) | |
| ears adductor | 65 (4.5%) | 24 (0.9%) | Rare |
| inner brow raiser | 190 (13.1%) | 264 (9.7%) | Present in about 82% of clips but only ~11% of points |
| lips part | 240 (16.6%) | 594 (21.8%) | |
| jaw drop | 29 (2.0%) | 108 (4.0%) | |
| tongue show | 29 | 53 | |
| blink | 25 (1.7%) | 80 (2.9%) | Brief, under 0.5 s; 105 points in total |
| **nose lick** | **2** | **30** | **Only 32 points in the whole dataset.** Probably too rare for a detector |
| panting | 18 | 34 | |
| lip corner puller | 15 | 41 | |
| head up / head down | 340 / 212 | 473 / 536 | |

**Implication for RQ1.** At 0.2 s resolution, AU positives are scarce: about 4,170 annotation points in total. Detectors will need frame-level labels interpolated to video frames, using either nearest-annotation or window labels. This choice must be documented.

### Consistency between the coding sheets and the master per-clip AU columns

- **Counting all rows (including after 3.0 s):** the two agree on everything except **7 cells in 5 clips**: 32 (jaw drop, ears flattener), 301 (blink, ears adductor), 497 (blink, ears adductor), 46134411 (ears flattener).
- **Truncating at 3.0 s:** 28 mismatches. So the per-clip summary was computed on the **whole** coding sheet, including the 3.2/3.4 rows.

## 4. Videos (`Video blinding/*.avi`)

| Property | Value |
|---|---|
| Count | 248 AVI files (FMP4, i.e. MPEG-4 Part 2), about 1.3 GB total |
| Resolution | 1920×1080, all clips |
| **FPS** | **25.333 (160 clips)** or **25.25 (88 clips)**. Not uniform, and not always 25.25 as the paper states |
| Frames | 76–91, median 83 (OpenCV frame count; full decode of `6.avi` gives 82, matching) |
| Duration | 3.00–3.59 s |

**Alignment rule.** Use each clip's own FPS: annotation time t corresponds to frame `round(t * fps)`. Never assume 25.25, and never step every 5th frame.

## 5. File correspondence problems

| Issue | Details |
|---|---|
| **Leading zeros lost in the master CSV** | 10 blinded IDs appear as 7 digits (e.g. `1045319`), while the files are `01045319.*`. Join with `str(id).zfill(8)` when the ID has 6 or more digits |
| **Clip 194 has no video** | It is in the master CSV (dog 28, Maisie2, N_1) and has `.arch` and `.csv` files, but there is **no `194.avi`** |
| **`389.avi` has no metadata** | 82 frames at 25.333 fps. Not in the master CSV, no coding sheet. It may be 194 misnamed, **but that is unverified; don't assume** |
| Duplicate coding CSVs | 10 files named `X(1).csv` are byte-identical to `X.csv`. Ignore them |
| **`labels.csv` (234 rows)** | **Not authoritative.** It looks like the prior project's label file (≈231 videos). It has 233 unique videos, 153 N / 81 P, 29 dogs. Problems: |
| | • video `52518760` appears **twice** (dog 16 P, which is correct, and dog 5 N, which is wrong) |
| | • video `72468719` is listed as dog 19; the master CSV says **dog 8 (Buddy)** |
| | • video `201` doesn't exist in the master CSV |
| | • video `1435760` matches nothing (probably `71435760`, dog 25, with a typo) |
| | • it leaves out 17 clips that are in the master CSV |

**Use `Study 1_Raw data.csv` as the single source of truth** for clip ID → dog → condition → valence.

## 6. Usable clips at a glance

- Clips that have video, metadata and coding: **247** (248 minus clip 194). `389.avi` is an orphan.
- The canonical 164-clip balanced list still has to be obtained or rebuilt (08). Freeze it in step 2.
