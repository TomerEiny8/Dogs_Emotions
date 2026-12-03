"""Oracle concept bottleneck (Task 2): manual DogFACS codes -> positive_anticipation vs frustration.

LODO over the 29 frozen folds (one dog per fold). Hyperparameters are tuned with an inner GroupKFold
over the training dogs only; scaling is fitted inside each fold (Pipeline). Two protocols:
  full      all 247 usable clips (86 P / 161 N)
  balanced  per-dog undersampling of frustration to the dog's P count (86/86), 10 seeds

Usage:  python -m src.bottleneck.oracle
Outputs: results/oracle_folds.csv, oracle_summary.md, oracle_coefficients.png,
         oracle_coefficients.csv, oracle_tree_importances.csv, oracle_shap.csv (if shap available)
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.bottleneck.features import FEATURES, build_features, select_columns
from src.config import POSITIVE_LABEL, REPO_ROOT, load_paths

warnings.filterwarnings("ignore", category=UserWarning)

try:
    import shap  # noqa: F401
    HAVE_SHAP = True
except Exception:  # pragma: no cover
    HAVE_SHAP = False


def load_cfg():
    with open(REPO_ROOT / "configs" / "oracle.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def feature_sets(cfg, all_cols):
    core, extra = cfg["core_variables"], cfg["extra_variables"]
    sets = {}
    for name, spec in cfg["feature_sets"].items():
        variables = core + extra if spec["variables"] == "core+extra" else core
        sets[name] = select_columns(all_cols, variables, spec["features"])
    return sets


def make_model(kind, cfg, seed):
    if kind == "logreg":
        est = Pipeline([("scale", StandardScaler()),
                        ("clf", LogisticRegression(class_weight="balanced", max_iter=10000))])
        grid = {"clf__C": cfg["models"]["logreg"]["C"]}
    else:
        est = DecisionTreeClassifier(class_weight="balanced", random_state=seed)
        grid = {"max_depth": cfg["models"]["tree"]["max_depth"],
                "min_samples_leaf": cfg["models"]["tree"]["min_samples_leaf"]}
    return est, grid


def run_lodo(X, y, dogs, folds, kind, cfg, seed=0, explain=False):
    """Returns per-fold metric rows, pooled predictions, and per-fold explanations."""
    rows, preds, coefs, imps, shaps = [], [], [], [], []
    for f in sorted(np.unique(folds)):
        te = folds == f
        tr = ~te
        assert set(dogs[te]).isdisjoint(set(dogs[tr])), "LEAKAGE: test dog in training set"
        assert len(set(dogs[te])) == 1
        est, grid = make_model(kind, cfg, seed)
        inner = GroupKFold(n_splits=cfg["inner_cv"]["n_splits"])
        gs = GridSearchCV(est, grid, cv=inner, scoring=cfg["inner_cv"]["scoring"], refit=True)
        gs.fit(X[tr], y[tr], groups=dogs[tr])
        p = gs.predict_proba(X[te])[:, 1]
        yhat = (p >= 0.5).astype(int)
        yt = y[te]
        rows.append({
            "fold": int(f), "dog_id": int(dogs[te][0]), "n_test": int(te.sum()), "n_pos": int(yt.sum()),
            "accuracy": accuracy_score(yt, yhat),
            "balanced_accuracy": balanced_accuracy_score(yt, yhat),
            "f1": f1_score(yt, yhat, zero_division=0),
            "auc": roc_auc_score(yt, p) if len(np.unique(yt)) == 2 else np.nan,
            "best_params": str(gs.best_params_),
        })
        preds.append(pd.DataFrame({"fold": f, "y": yt, "p": p, "yhat": yhat}))
        if explain:
            best = gs.best_estimator_
            if kind == "logreg":
                coefs.append(best.named_steps["clf"].coef_[0])
                if HAVE_SHAP:
                    import shap
                    Xs_tr = best.named_steps["scale"].transform(X[tr])
                    Xs_te = best.named_steps["scale"].transform(X[te])
                    ex = shap.LinearExplainer(best.named_steps["clf"], Xs_tr)
                    shaps.append(np.asarray(ex.shap_values(Xs_te)))
            else:
                imps.append(best.feature_importances_)
                if HAVE_SHAP:
                    import shap
                    sv = shap.TreeExplainer(best).shap_values(X[te])
                    sv = np.asarray(sv)
                    if sv.ndim == 3:  # (n, features, classes) or (classes, n, features)
                        sv = sv[..., 1] if sv.shape[-1] == 2 else sv[1]
                    shaps.append(sv)
    return rows, pd.concat(preds), coefs, imps, shaps


def pooled(pr):
    return {"pooled_accuracy": accuracy_score(pr.y, pr.yhat),
            "pooled_balanced_accuracy": balanced_accuracy_score(pr.y, pr.yhat),
            "pooled_auc": roc_auc_score(pr.y, pr.p)}


def balanced_subsample(meta, seed):
    rng = np.random.default_rng(seed)
    keep = []
    for _, g in meta.groupby("dog_id"):
        pos = g[g["y"] == 1]
        neg = g[g["y"] == 0]
        k = min(len(pos), len(neg))
        keep += list(rng.choice(pos.index, k, replace=False)) + list(rng.choice(neg.index, k, replace=False))
    return meta.loc[sorted(keep)]


def main():
    cfg = load_cfg()
    P = load_paths()
    out = P["results_dir"]
    out.mkdir(exist_ok=True)
    md = pd.read_csv(P["derived_dir"] / "metadata.csv", dtype={"video_id": str})
    meta = md[md["usable"]].copy().reset_index(drop=True)
    codes = pd.read_csv(P["derived_dir"] / "codes_long.csv", dtype={"video_id": str})
    variables = cfg["core_variables"] + cfg["extra_variables"]
    feats = build_features(codes, meta, variables)
    meta["y"] = (meta["label"] == POSITIVE_LABEL).astype(int)
    meta = meta.set_index("video_id")
    feats = feats.loc[meta.index]
    sets = feature_sets(cfg, list(feats.columns))
    feats.to_csv(P["derived_dir"] / "oracle_features.csv")

    fold_rows, summ, coef_rows, imp_rows, shap_rows = [], [], [], [], []
    for fs, cols in sets.items():
        for kind in ["logreg", "tree"]:
            # full set
            X = feats[cols].to_numpy(float)
            r, pr, coefs, imps, shaps = run_lodo(X, meta["y"].to_numpy(), meta["dog_id"].to_numpy(),
                                                 meta["fold"].to_numpy(), kind, cfg, cfg["random_state"],
                                                 explain=True)
            for x in r:
                fold_rows.append({"protocol": "full", "seed": "", "feature_set": fs, "model": kind, **x})
            fr = pd.DataFrame(r)
            summ.append({"protocol": "full", "feature_set": fs, "model": kind, "n_clips": len(meta),
                         **{f"{m}_mean": fr[m].mean() for m in ["accuracy", "balanced_accuracy", "f1", "auc"]},
                         **{f"{m}_sd": fr[m].std(ddof=1) for m in ["accuracy", "balanced_accuracy", "f1", "auc"]},
                         **pooled(pr)})
            if coefs:
                C = np.vstack(coefs)
                for j, c in enumerate(cols):
                    coef_rows.append({"feature_set": fs, "feature": c, "coef_mean": C[:, j].mean(),
                                      "coef_sd": C[:, j].std(ddof=1), "abs_coef_mean": np.abs(C[:, j]).mean()})
            if imps:
                I = np.vstack(imps)
                for j, c in enumerate(cols):
                    imp_rows.append({"feature_set": fs, "feature": c, "importance_mean": I[:, j].mean(),
                                     "importance_sd": I[:, j].std(ddof=1)})
            if shaps:
                S = np.vstack(shaps)
                for j, c in enumerate(cols):
                    shap_rows.append({"feature_set": fs, "model": kind, "feature": c,
                                      "mean_abs_shap": np.abs(S[:, j]).mean(), "mean_shap": S[:, j].mean()})
            # balanced protocol, 10 seeds
            seed_means, seed_sds, seed_pooled = [], [], []
            for seed in cfg["balanced_subsample"]["seeds"]:
                sub = balanced_subsample(meta, seed)
                Xs = feats.loc[sub.index, cols].to_numpy(float)
                r, pr, *_ = run_lodo(Xs, sub["y"].to_numpy(), sub["dog_id"].to_numpy(), sub["fold"].to_numpy(),
                                     kind, cfg, seed)
                for x in r:
                    fold_rows.append({"protocol": "balanced", "seed": seed, "feature_set": fs, "model": kind, **x})
                fr = pd.DataFrame(r)
                seed_means.append(fr[["accuracy", "balanced_accuracy", "f1", "auc"]].mean())
                seed_sds.append(fr[["accuracy", "balanced_accuracy", "f1", "auc"]].std(ddof=1))
                seed_pooled.append(pooled(pr))
            SM, SD, SP = pd.DataFrame(seed_means), pd.DataFrame(seed_sds), pd.DataFrame(seed_pooled)
            summ.append({"protocol": "balanced", "feature_set": fs, "model": kind, "n_clips": len(sub),
                         **{f"{m}_mean": SM[m].mean() for m in SM},
                         **{f"{m}_sd": SD[m].mean() for m in SD},           # mean over seeds of fold-SD
                         **{f"{m}_seed_sd": SM[m].std(ddof=1) for m in SM},  # SD over seeds of fold-mean
                         **SP.mean().to_dict()})
            print(f"done {fs} {kind}")

    folds_df = pd.DataFrame(fold_rows)
    folds_df.to_csv(out / "oracle_folds.csv", index=False)
    summary = pd.DataFrame(summ)
    summary.to_csv(out / "oracle_summary.csv", index=False)
    pd.DataFrame(coef_rows).to_csv(out / "oracle_coefficients.csv", index=False)
    pd.DataFrame(imp_rows).to_csv(out / "oracle_tree_importances.csv", index=False)
    if shap_rows:
        pd.DataFrame(shap_rows).to_csv(out / "oracle_shap.csv", index=False)
    plot_coefficients(pd.DataFrame(coef_rows), pd.DataFrame(imp_rows), out / "oracle_coefficients.png")
    print(summary.round(3).to_string())
    print("shap:", HAVE_SHAP)


def plot_coefficients(coef, imp, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    panels = [("B", "LR coefficients, set B (with eyes up)"), ("C", "LR coefficients, set C (no eyes up)")]
    fig, axes = plt.subplots(1, 3, figsize=(17, 9), gridspec_kw={"width_ratios": [1, 1, 1]})
    for ax, (fs, title) in zip(axes[:2], panels):
        d = coef[coef.feature_set == fs].sort_values("coef_mean")
        colors = ["#2a7ab9" if v > 0 else "#c8553d" for v in d.coef_mean]
        ax.barh(d.feature, d.coef_mean, xerr=d.coef_sd, color=colors, ecolor="#555", capsize=2)
        ax.axvline(0, color="#333", lw=0.8)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("standardized coefficient (mean ± SD over 29 folds)\n"
                      "> 0 favours positive_anticipation, < 0 favours frustration", fontsize=9)
        ax.tick_params(axis="y", labelsize=7)
    d = imp[imp.feature_set == "B"].sort_values("importance_mean").tail(12)
    axes[2].barh(d.feature, d.importance_mean, xerr=d.importance_sd, color="#7a6fb0", ecolor="#555", capsize=2)
    axes[2].set_title("Tree (depth ≤ 3) importances, set B, top 12", fontsize=11)
    axes[2].set_xlabel("Gini importance (mean ± SD over 29 folds)", fontsize=9)
    axes[2].tick_params(axis="y", labelsize=7)
    fig.suptitle("Oracle concept bottleneck on manual DogFACS codes (LODO, full set, 247 clips)", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
