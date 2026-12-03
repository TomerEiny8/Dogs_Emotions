# CLAUDE.md

The main project context is in `AGENTS.md`. Read it in full before you write any code.

@AGENTS.md

## Data

The raw dataset is in `data/raw/`, which is git-ignored. **Never commit it** (restricted data, public repo).
- Before writing any loader, read `docs/knowledge_base/09_dataset.md`.
- The single source of truth is `data/raw/videos_bundle/Study 1_Raw data.csv`.

## Knowledge base

The detailed notes taken from the source documents are in `docs/knowledge_base/`. Start at `docs/knowledge_base/README.md`.

- The facts, numbers and caveats there come from the four source documents. Cite them from there, not from memory.
- If something in the knowledge base contradicts `AGENTS.md`, it is flagged in `docs/knowledge_base/08_discrepancies_and_open_questions.md`. Ask the team rather than picking a side.
