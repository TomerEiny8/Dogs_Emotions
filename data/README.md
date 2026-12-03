# data/

Everything under `data/raw/` and `data/derived/` is **git-ignored**.

- The dataset is restricted: the 2022 paper says it is "available upon request".
- This GitHub repo is public.
- **Never commit videos, coding sheets or metadata**, and never print dog names.

## Expected layout (place the received files like this)

```
data/raw/
├── labels.csv                      # secondary, has errors; do not use as truth
├── coding_sheets_csv/*.csv         # per-0.2 s DogFACS coding, one file per clip
└── videos_bundle/
    ├── Video blinding/*.avi        # 248 clips
    ├── Coding sheets/*.arch        # Solomon Coder sources
    └── Study 1_Raw data.csv        # MASTER metadata (sep=';', decimal=',')
data/derived/                       # region masks, cached features, aligned annotations (generated)
```

The format, the known issues and the join rules are all in `docs/knowledge_base/09_dataset.md`.
