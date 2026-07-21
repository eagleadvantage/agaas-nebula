---
name: tabular-ml
description: >-
  Zero-shot tabular ML: train classifiers and regressors on structured data
  without feature engineering, produce SHAP explanations, and score new rows.
  Use for lead scoring, EALS model training, churn prediction, and any task
  where you have a CSV with a target column and need predictions fast.
  Powered by LightGBM + SHAP. TabPFN cloud upgrade path documented.
version: 1.0.0
author: ASA
trigger-phrases:
  - "train a model on this CSV"
  - "score these leads"
  - "predict from tabular data"
  - "EALS model"
  - "lead scoring model"
  - "which features matter most"
  - "SHAP explanation"
  - "tabular ML"
  - "LightGBM"
---
# Tabular ML

LightGBM + SHAP for zero-shot tabular ML. No feature engineering required.
Handles classification and regression on CSVs up to ~100k rows in under 30 seconds.

## Core Tool

```bash
python3 skills/tabular-ml/scripts/predict.py <command> [options]
```

### Commands

| Command | What it does |
|---|---|
| `classify` | Train a binary/multi-class classifier and evaluate on a test split |
| `regress` | Train a regression model and evaluate RMSE/R² |
| `score` | Apply a saved model to new rows (no labels required) |
| `explain` | Generate SHAP feature importance for a saved model |

### Classify (train + evaluate)
```bash
python3 skills/tabular-ml/scripts/predict.py classify \
  --train leads_train.csv \
  --target converted \
  --output model_dir/
```
Outputs: `model_dir/model.pkl`, `model_dir/metrics.json`, `model_dir/shap_importance.json`

### Score new rows
```bash
python3 skills/tabular-ml/scripts/predict.py score \
  --model model_dir/model.pkl \
  --input new_leads.csv \
  --output scored.csv
```
Adds a `prediction` column (and `probability` for classifiers) to the output CSV.

### Explain feature importance
```bash
python3 skills/tabular-ml/scripts/predict.py explain \
  --model model_dir/model.pkl \
  --input sample.csv \
  --output shap_plot.png
```

## Eagle Advantage: EALS Model Training

```bash
# Export leads from Supabase to CSV first, then:
python3 skills/tabular-ml/scripts/predict.py classify \
  --train leads_export.csv \
  --target converted \
  --output models/eals_v1/

# Score the full property pipeline
python3 skills/tabular-ml/scripts/predict.py score \
  --model models/eals_v1/model.pkl \
  --input properties_export.csv \
  --output properties_scored.csv
```

## Key Parameters

| Flag | Default | Notes |
|---|---|---|
| `--target` | required | Column name to predict |
| `--test-size` | 0.2 | Fraction held out for evaluation |
| `--n-estimators` | 200 | LightGBM trees (increase for better accuracy) |
| `--categorical` | auto-detect | Comma-separated categorical column names |
| `--drop` | none | Columns to drop before training (e.g. IDs) |

## TabPFN Upgrade Path

TabPFN (PriorLabs) outperforms LightGBM on datasets under 10k rows with many
categorical features. To use it:
1. Register at [priorlabs.ai](https://priorlabs.ai) and accept the license
2. `pip install tabpfn` (v2.6+)
3. Replace `LGBMClassifier` in `predict.py` with `TabPFNClassifier(device="cpu")`

The script's interface is unchanged; only the model backend swaps.

## Testing

```bash
python3 skills/tabular-ml/scripts/test_predict.py
# Expected: 4/4 tests pass
```
