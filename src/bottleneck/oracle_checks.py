"""Sanity checks for the oracle bottleneck (AGENTS.md: if AU-only results look too good, suspect leakage or
Eyes Up first). Full set, LODO, logistic regression, same inner-CV tuning as oracle.py.

  eyes_up_presence      Eyes Up presence only (cf. 2022 single-variable tree, 0.71)
  eyes_up_4feat         Eyes Up presence/proportion/onsets/first-onset only
  B_shuffled_within_dog set B with labels permuted within each dog (leakage control; expect ~0.5)

Usage: python -m src.bottleneck.oracle_checks   (after src.bottleneck.oracle)
Output: results/oracle_checks.csv
"""
import numpy as np
import pandas as pd

from src.bottleneck.features import FEATURES, select_columns
from src.bottleneck.oracle import load_cfg, run_lodo
from src.config import POSITIVE_LABEL, load_paths


def main():
    cfg, P = load_cfg(), load_paths()
    md = pd.read_csv(P["derived_dir"] / "metadata.csv", dtype={"video_id": str})
    m = md[md["usable"]].set_index("video_id")
    F = pd.read_csv(P["derived_dir"] / "oracle_features.csv", dtype={"video_id": str}).set_index("video_id").loc[m.index]
    y = (m["label"] == POSITIVE_LABEL).astype(int).to_numpy()
    dogs, folds = m["dog_id"].to_numpy(), m["fold"].to_numpy()
    B = select_columns(list(F.columns), cfg["core_variables"] + cfg["extra_variables"], FEATURES)

    ys = y.copy()
    rng = np.random.default_rng(cfg["random_state"])
    for d in np.unique(dogs):
        idx = np.where(dogs == d)[0]
        ys[idx] = rng.permutation(ys[idx])

    checks = {
        "eyes_up_presence": (["eyes_up__presence"], y),
        "eyes_up_4feat": (select_columns(list(F.columns), ["eyes up"], FEATURES), y),
        "B_shuffled_within_dog": (B, ys),
    }
    rows = []
    for name, (cols, target) in checks.items():
        r, *_ = run_lodo(F[cols].to_numpy(float), target, dogs, folds, "logreg", cfg, cfg["random_state"])
        r = pd.DataFrame(r)
        rows.append({"check": name, "n_features": len(cols),
                     **{f"{k}_mean": r[k].mean() for k in ["accuracy", "balanced_accuracy", "auc"]},
                     **{f"{k}_sd": r[k].std(ddof=1) for k in ["accuracy", "balanced_accuracy", "auc"]}})
    out = pd.DataFrame(rows)
    out.to_csv(P["results_dir"] / "oracle_checks.csv", index=False)
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
