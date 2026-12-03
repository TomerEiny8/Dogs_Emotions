# data/

See the "Data" section of the root [`README.md`](../README.md) for what is tracked and how to regenerate the derived files.

```
data/
├── DATA_REPORT.md                  # first-pass data report (tracked)
├── raw/
│   ├── Study 1_Raw data.csv        # MASTER table, source of truth (tracked; sep=';', decimal=',')
│   ├── coding_sheets_csv/*.csv     # 248 per-0.2 s coding sheets (tracked; "(1)" duplicates ignored)
│   ├── labels.csv                  # NOT tracked, NOT used (known errors)
│   └── videos_bundle/              # local copy of the Drive folder: *.avi, *.arch, *.xlsx (NOT tracked)
└── derived/                        # small deterministic outputs of src/data/prepare.py (tracked)
```

Full audit: `docs/knowledge_base/09_dataset.md`. Large artifacts (features, masks, checkpoints) go in `data/features/`, `data/masks/`, `data/cache/` and `checkpoints/`, all of which are git-ignored.
