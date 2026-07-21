#!/usr/bin/env python3
"""
Smoke tests for tabular-ml/scripts/predict.py
Uses synthetic contracting lead data to verify classify, regress, CV, and --explain modes.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
SCRIPT = Path(__file__).parent / "predict.py"


def make_lead_data(n=300):
    df = pd.DataFrame({
        "roof_age_years": RNG.integers(1, 30, n),
        "hail_events_3yr": RNG.integers(0, 5, n),
        "home_value": RNG.integers(80_000, 600_000, n),
        "equity_pct": RNG.uniform(0, 1, n).round(2),
        "storm_damage_score": RNG.uniform(0, 10, n).round(1),
        "days_since_last_contact": RNG.integers(0, 365, n),
        "neighborhood": RNG.choice(["A", "B", "C", "D"], n),
        "roof_material": RNG.choice(["asphalt", "metal", "tile", "wood"], n),
    })
    score = df["storm_damage_score"] / 10 + df["roof_age_years"] / 30 + df["equity_pct"]
    df["converted"] = (score > 1.5).astype(int)
    df["eals_score"] = (score * 33).round(1)
    return df


def run(args, timeout=120):
    cmd = [sys.executable, str(SCRIPT)] + args
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        print("STDOUT:", result.stdout[-500:])
        print("STDERR:", result.stderr[-500:])
        sys.exit(f"FAILED: {' '.join(cmd)}")
    return result.stdout


def main():
    df = make_lead_data(300)

    with tempfile.TemporaryDirectory() as tmpdir:
        d = Path(tmpdir)
        train = df.iloc[:240]
        test_cls = df.iloc[240:].drop(columns=["converted", "eals_score"])
        test_reg = df.iloc[240:].drop(columns=["converted"])

        train.to_csv(d / "train.csv", index=False)
        test_cls.to_csv(d / "test_cls.csv", index=False)
        test_reg.to_csv(d / "test_reg.csv", index=False)

        # Test 1: Classification
        print("Test 1: Classification (converted)")
        out1 = d / "cls_out"
        run(["--task", "classify", "--train", str(d / "train.csv"),
             "--test", str(d / "test_cls.csv"), "--target", "converted",
             "--output", str(out1)])
        preds = pd.read_csv(out1 / "predictions.csv")
        assert "predicted_label" in preds.columns
        assert "confidence" in preds.columns
        assert len(preds) == 60
        fi = pd.read_csv(out1 / "feature_importance.csv")
        assert "shap_importance" in fi.columns
        summary = json.loads((out1 / "summary.json").read_text())
        assert summary["task"] == "classification"
        print(f"  PASS — {len(preds)} predictions, top feature: {summary.get('top_features', ['?'])[0]}")

        # Test 2: Regression
        print("Test 2: Regression (eals_score)")
        out2 = d / "reg_out"
        run(["--task", "regress", "--train", str(d / "train.csv"),
             "--test", str(d / "test_reg.csv"), "--target", "eals_score",
             "--output", str(out2)])
        preds2 = pd.read_csv(out2 / "predictions.csv")
        assert "predicted_value" in preds2.columns
        assert len(preds2) == 60
        summary2 = json.loads((out2 / "summary.json").read_text())
        assert summary2["task"] == "regression"
        print(f"  PASS — {len(preds2)} predictions, R²={summary2.get('test_r2', 'N/A')}")

        # Test 3: CV mode
        print("Test 3: CV mode (--cv 3, no test file)")
        out3 = d / "cv_out"
        run(["--task", "classify", "--train", str(d / "train.csv"),
             "--target", "converted", "--cv", "3", "--output", str(out3)])
        summary3 = json.loads((out3 / "summary.json").read_text())
        assert "cv_auc_mean" in summary3
        print(f"  PASS — CV AUC={summary3['cv_auc_mean']:.4f} ± {summary3['cv_auc_std']:.4f}")

        # Test 4: --explain flag (SHAP plot)
        print("Test 4: --explain flag (SHAP beeswarm plot)")
        out4 = d / "explain_out"
        run(["--task", "classify", "--train", str(d / "train.csv"),
             "--test", str(d / "test_cls.csv"), "--target", "converted",
             "--explain", "--output", str(out4)])
        assert (out4 / "shap_summary.png").exists(), "Missing shap_summary.png"
        print(f"  PASS — SHAP plot generated")

    print("\nAll tests passed.")


if __name__ == "__main__":
    main()
