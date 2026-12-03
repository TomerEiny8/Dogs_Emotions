# Knowledge Base: Canine Emotion Recognition with Anatomically Grounded Text Explanations

**Team:** Tomer Einy and Emanuel Clearfield (Technion)
**Supervisor:** Dr. Marcelo Feighelstein, SENSE Lab
**Created:** 2026-11-23, from the four source documents listed below.

The operating rules for agents are in [`/AGENTS.md`](../../AGENTS.md). This knowledge base holds the deeper background behind them. Each fact links back to its source document, and caveats and contradictions are kept.

## Index

| File | What's in it |
|---|---|
| [01_project_spec.md](01_project_spec.md) | The supervisor's extended project definition, condensed. This is **the spec**. It covers RQs, stages, ablations, risks, deliverables and the supervisor's notes. |
| [02_paper_2022.md](02_paper_2022.md) | Boneh-Shitrit et al., *Sci. Rep.* 2022, the source of the dataset and baselines. Covers the dataset, both approaches, all tables, method details and caveats. |
| [03_prior_dog_project.md](03_prior_dog_project.md) | Attia & Shemesh, "Dog Emotions AI Explainability" (Winter 26), the prior student project. Covers its pipeline, per-dog results, region agreement and what *not* to copy. |
| [04_horse_project_lessons.md](04_horse_project_lessons.md) | Horse Emotions Part B, the SENSE Lab's sister project using SHIC. Covers its region mapping, the enrichment metric, sanity checks, motion methods and lessons we can transfer. |
| [05_dogfacs_reference.md](05_dogfacs_reference.md) | DogFACS variables: definitions, proposed regions, findings from the literature, sample counts. |
| [06_reference_numbers.md](06_reference_numbers.md) | Every baseline number in one place, with its source and how comparable it is. |
| [07_methodology_lessons.md](07_methodology_lessons.md) | A consolidated list of pitfalls and good practices drawn from all sources. |
| [08_discrepancies_and_open_questions.md](08_discrepancies_and_open_questions.md) | Contradictions between the sources, plus the open questions to raise with the supervisor. |
| [09_dataset.md](09_dataset.md) | **Audit of the actual data files (2026-12-03):** layout, master metadata, conditions, coding-sheet format and codebook, video properties, ID problems, prevalences. **Read this before writing any data code.** |
| [sources/](sources/) | Raw text extracted from each source document (PDF and PPTX), for grepping. |

## Source documents

| Short name | Original file | Role |
|---|---|---|
| **Spec** | `Extended Project Definition Anatomically Grounded Text Explanations.pdf` (Nov 10, 2026, Marcelo; 13 pp.) | Authoritative project definition |
| **Paper 2022** | `s41598-022-27079-w.pdf`. Boneh-Shitrit, Feighelstein, Bremhorst et al., *Scientific Reports* 12:22611 (2022) | Dataset, DogFACS baselines, DINO-ViT 0.89 baseline |
| **Prior dog project** | `מצגת סיום - אנונימיזציה בוידאו - העתקה (3).pptx`. Despite the file name ("final presentation – video anonymization"), it contains the slides of *Dog Emotions AI Explainability* by Maya Attia & Netta Shemesh, Winter 26, dated 25/08/26, supervisors Marcelo Feighelstein & Hovav Gazit | RQ3 baseline (ρ = 0.127, ears) |
| **Horse Part B** | `Horse Emotions Part B Explainability and Motion.pptx`. Student "Omer", supervisors Hovav Gazit & Marcelo Feighelstein | Methodological template: SHIC region mapping, explainability metrics, motion |
| **AGENTS.md** | `AGENT instructions.md`, copied to the repo root | Agent working rules (a synthesis of the above) |
| **Dataset** | `Videos-…/Videos` (248 AVI + `.arch` + `Study 1_Raw data.csv`), `Coding_sheets_csv-…`, `labels.csv`. Received 2026-12-03 and stored in `data/raw/` (**git-ignored**; restricted data in a public repo) | The data itself. See 09 |

## The project in three lines

1. **Classify** 3 s dog face videos as `positive_anticipation` vs `frustration` (29 Labradors, LODO), using a **concept bottleneck** over **region-aware DogFACS detectors**. The regions come from **SHIC-XE**'s dense correspondence onto a canonical 3D dog head.
2. **Explain** each decision through two independent paths, AU importance (bottleneck) and region importance (SHIC-XE on the mesh), and measure how far they agree.
3. **Verbalize** the explanation with an LLM that is only allowed to state facts from a per-video evidence JSON. Check every claim automatically, compare against a template baseline, and have blinded DogFACS experts rate the output.
