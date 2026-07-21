#!/usr/bin/env python3
"""
tabular-ml/scripts/predict.py
Zero-shot tabular ML predictions using LightGBM + SHAP explainability.

Inspired by TabPFN's zero-config philosophy: no hyperparameter tuning required.
Uses sensible defaults that work well on small-to-medium tabular datasets (100–100k rows).

Usage:
    python3 predict.py --task classify --train leads_train.csv --test leads_test.csv --target converted
    python3 predict.py --task regress  --train data.csv --test holdout.csv --target price
    python3 predict.py --task classify --train data.csv --target label --cv 5
    python3 predict.py --task classify --train data.csv --target label --explain

Outputs (written to --output directory):
    predictions.csv        : test rows + predicted label/value + confidence/prob columns
    feature_importance.csv : SHAP-based feature importance (sorted descending)
    shap_summary.png       : SHAP beeswarm plot (if --explain flag set)
    summary.json           : accuracy/AUC/RMSE + metadata

TabPFN upgrade path:
    When you have a PriorLabs account (https://priorlabs.ai), swap the LightGBM
    classifier/regressor for TabPFNClassifier/TabPFNRegressor from tabpfn-client.
    The preprocessing pipeline and output format are identical.
"""

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import OrdinalEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import roc_auc_score, accuracy_score, mean_squared_error, r2_score

warnings.filterwarnings("ignore")


# ─── LightGBM defaults (zero-config, good for 100–100k rows) ─────────────────
LGBM_CLF_PARAMS = dict(
    n_estimators=500,
    learning_rate=0.05,
    num_leaves=31,
    max_depth=-1,
    min_child_samples=20,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.1,
    reg_lambda=0.1,
    random_state=42,
    n_jobs=-1,
    verbose=-1,
)
LGBM_REG_PARAMS = {**LGBM_CLF_PARAMS}


def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"  Loaded {path}: {df.shape[0]} rows × {df.shape[1]} cols")
    return df


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """Numeric imputation + ordinal encoding for categoricals."""
    num_cols = X.select_dtypes(include=["number"]).columns.tolist()
    cat_cols = X.select_dtypes(exclude=["number"]).columns.tolist()
    transformers = []
    if num_cols:
        transformers.append(("num", SimpleImputer(strategy="median"), num_cols))
    if cat_cols:
        transformers.append((
            "cat",
            Pipeline([
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("encode", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)),
            ]),
            cat_cols,
        ))
    return ColumnTransformer(transformers, remainder="drop")


def align_and_preprocess(X_train: pd.DataFrame, X_test: pd.DataFrame):
    """Align columns, fit preprocessor on train, transform both."""
    shared_cols = [c for c in X_train.columns if c in X_test.columns]
    X_train = X_train[shared_cols]
    X_test = X_test[shared_cols]
    prep = build_preprocessor(X_train)
    X_train_t = pd.DataFrame(prep.fit_transform(X_train), columns=range(X_train.shape[1]))
    X_test_t = pd.DataFrame(prep.transform(X_test), columns=range(X_train.shape[1]))
    return X_train_t, X_test_t, prep, shared_cols


def run_classification(train_df, test_df, target_col, cv_folds, explain, output_dir):
    import lightgbm as lgb

    X_train = train_df.drop(columns=[target_col])
    y_train = train_df[target_col]
    X_test = test_df.drop(columns=[target_col], errors="ignore")

    X_train_t, X_test_t, prep, feature_names = align_and_preprocess(X_train, X_test)

    is_binary = y_train.nunique() == 2
    objective = "binary" if is_binary else "multiclass"
    params = {**LGBM_CLF_PARAMS, "objective": objective}
    if not is_binary:
        params["num_class"] = y_train.nunique()

    clf = lgb.LGBMClassifier(**params)

    summary = {
        "task": "classification",
        "target": target_col,
        "train_rows": len(X_train_t),
        "features": X_train_t.shape[1],
        "classes": sorted(y_train.unique().tolist()),
        "binary": is_binary,
    }

    # Cross-validation
    if cv_folds and cv_folds > 1:
        print(f"  Running {cv_folds}-fold cross-validation...")
        scoring = "roc_auc" if is_binary else "roc_auc_ovr_weighted"
        scores = cross_val_score(clf, X_train_t, y_train, cv=cv_folds, scoring=scoring)
        summary["cv_auc_mean"] = round(float(scores.mean()), 4)
        summary["cv_auc_std"] = round(float(scores.std()), 4)
        print(f"  CV AUC: {summary['cv_auc_mean']:.4f} ± {summary['cv_auc_std']:.4f}")

    # Fit + predict
    clf.fit(X_train_t, y_train)
    preds = clf.predict(X_test_t)
    proba = clf.predict_proba(X_test_t)

    result_df = test_df.copy()
    result_df["predicted_label"] = preds
    classes = clf.classes_
    for i, cls in enumerate(classes):
        result_df[f"prob_{cls}"] = proba[:, i].round(4)
    result_df["confidence"] = proba.max(axis=1).round(4)

    # If test has ground truth, compute metrics
    if target_col in test_df.columns:
        y_test = test_df[target_col]
        summary["test_accuracy"] = round(float(accuracy_score(y_test, preds)), 4)
        if is_binary:
            summary["test_auc"] = round(float(roc_auc_score(y_test, proba[:, 1])), 4)

    pred_path = output_dir / "predictions.csv"
    result_df.to_csv(pred_path, index=False)
    print(f"  Predictions → {pred_path}")

    # Feature importance (SHAP)
    try:
        import shap
        explainer = shap.TreeExplainer(clf)
        shap_values = explainer.shap_values(X_test_t)
        if isinstance(shap_values, list):
            shap_vals = np.abs(shap_values[1]).mean(axis=0)
        else:
            shap_vals = np.abs(shap_values).mean(axis=0)
        fi_df = pd.DataFrame({
            "feature": feature_names,
            "shap_importance": shap_vals,
        }).sort_values("shap_importance", ascending=False)
        fi_path = output_dir / "feature_importance.csv"
        fi_df.to_csv(fi_path, index=False)
        print(f"  Feature importance → {fi_path}")
        summary["top_features"] = fi_df.head(5)["feature"].tolist()

        if explain:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            plt.figure(figsize=(10, 6))
            shap.summary_plot(
                shap_values[1] if isinstance(shap_values, list) else shap_values,
                X_test_t,
                feature_names=feature_names,
                show=False,
            )
            plot_path = output_dir / "shap_summary.png"
            plt.savefig(plot_path, bbox_inches="tight", dpi=150)
            plt.close()
            print(f"  SHAP summary plot → {plot_path}")
    except Exception as e:
        print(f"  Warning: SHAP failed ({e}), skipping feature importance")

    summary["test_rows"] = len(result_df)
    return summary


def run_regression(train_df, test_df, target_col, cv_folds, explain, output_dir):
    import lightgbm as lgb

    X_train = train_df.drop(columns=[target_col])
    y_train = train_df[target_col].astype(float)
    X_test = test_df.drop(columns=[target_col], errors="ignore")

    X_train_t, X_test_t, prep, feature_names = align_and_preprocess(X_train, X_test)

    params = {**LGBM_REG_PARAMS, "objective": "regression"}
    reg = lgb.LGBMRegressor(**params)

    summary = {
        "task": "regression",
        "target": target_col,
        "train_rows": len(X_train_t),
        "features": X_train_t.shape[1],
    }

    if cv_folds and cv_folds > 1:
        print(f"  Running {cv_folds}-fold cross-validation...")
        scores = cross_val_score(reg, X_train_t, y_train, cv=cv_folds, scoring="r2")
        summary["cv_r2_mean"] = round(float(scores.mean()), 4)
        summary["cv_r2_std"] = round(float(scores.std()), 4)
        print(f"  CV R²: {summary['cv_r2_mean']:.4f} ± {summary['cv_r2_std']:.4f}")

    reg.fit(X_train_t, y_train)
    preds = reg.predict(X_test_t)

    result_df = test_df.copy()
    result_df["predicted_value"] = preds.round(4)

    if target_col in test_df.columns:
        y_test = test_df[target_col].astype(float)
        summary["test_rmse"] = round(float(np.sqrt(mean_squared_error(y_test, preds))), 4)
        summary["test_r2"] = round(float(r2_score(y_test, preds)), 4)

    pred_path = output_dir / "predictions.csv"
    result_df.to_csv(pred_path, index=False)
    print(f"  Predictions → {pred_path}")

    try:
        import shap
        explainer = shap.TreeExplainer(reg)
        shap_values = explainer.shap_values(X_test_t)
        fi_df = pd.DataFrame({
            "feature": feature_names,
            "shap_importance": np.abs(shap_values).mean(axis=0),
        }).sort_values("shap_importance", ascending=False)
        fi_path = output_dir / "feature_importance.csv"
        fi_df.to_csv(fi_path, index=False)
        print(f"  Feature importance → {fi_path}")
        summary["top_features"] = fi_df.head(5)["feature"].tolist()

        if explain:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            plt.figure(figsize=(10, 6))
            shap.summary_plot(shap_values, X_test_t, feature_names=feature_names, show=False)
            plot_path = output_dir / "shap_summary.png"
            plt.savefig(plot_path, bbox_inches="tight", dpi=150)
            plt.close()
            print(f"  SHAP summary plot → {plot_path}")
    except Exception as e:
        print(f"  Warning: SHAP failed ({e}), skipping feature importance")

    summary["test_rows"] = len(result_df)
    return summary


def main():
    parser = argparse.ArgumentParser(description="Tabular ML: LightGBM + SHAP (TabPFN-compatible interface)")
    parser.add_argument("--task", choices=["classify", "regress"], required=True)
    parser.add_argument("--train", required=True)
    parser.add_argument("--test", help="Test CSV (optional; uses 20% holdout if omitted)")
    parser.add_argument("--target", required=True)
    parser.add_argument("--cv", type=int, default=0, help="Cross-validation folds (0 = skip)")
    parser.add_argument("--explain", action="store_true", help="Generate SHAP beeswarm plot")
    parser.add_argument("--output", default=".", help="Output directory")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nTabular ML — {args.task.upper()}")
    print(f"  Target: {args.target}")

    train_df = load_csv(args.train)

    if args.test:
        test_df = load_csv(args.test)
    else:
        print("  No test file — using 20% holdout split")
        train_df, test_df = train_test_split(train_df, test_size=0.2, random_state=42)
        train_df = train_df.reset_index(drop=True)
        test_df = test_df.reset_index(drop=True)

    if args.task == "classify":
        summary = run_classification(train_df, test_df, args.target, args.cv, args.explain, output_dir)
    else:
        summary = run_regression(train_df, test_df, args.target, args.cv, args.explain, output_dir)

    summary_path = output_dir / "summary.json"
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"  Summary → {summary_path}")
    print("\nDone.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
