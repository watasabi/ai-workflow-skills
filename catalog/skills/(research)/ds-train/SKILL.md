---
name: ds-train
description: Train or retrain a model in a ds-template-v2 project, following the author's two house patterns — classic ML (sklearn Pipeline + ColumnTransformer + Optuna + MLflow, optionally a VotingClassifier ensemble) and deep learning (PyTorch + Lightning + torchmetrics + MLflow autolog). Covers seeding, class imbalance handling, hyperparameter search, experiment tracking, artifact/model saving locations, and the ds-change note + CHANGELOG.md entry a training run needs. Use when writing or changing a notebooks/training/ or notebooks/modeling/ notebook, tuning hyperparameters, or comparing/ensembling models. Do NOT use for feature engineering without a model (see ds-template-workflow), or for debugging a broken run (see ds-debug).
---

# ds-train

Training-specific flavor of **ds-change**: same discipline (note, implement, verify, changelog), plus the concrete patterns used for classic ML and deep learning in **ds-template-v2** projects.

## Which pattern

| Situation | Pattern |
|---|---|
| Tabular data, need something solid fast, interpretable-ish | **Classic ML** (below) |
| Tabular data, want to try attention/embeddings, GPU available | **Deep learning** (below) |
| Comparing both | Log both to the same MLflow experiment name, compare by the same metric |

Both live in `notebooks/training/` (fit) or `notebooks/modeling/` (compare/evaluate experiments), read from `data/processed/`, and save the final artifact to `models/`.

## Shared conventions (both patterns)

- `SEED = 42` (or project-standard) set once, used everywhere: `train_test_split`, model `random_state`, `L.seed_everything(SEED)` for Lightning.
- Drop identifier/leak-prone columns explicitly by name near the top (`cols_to_drop = [...]`), not implicitly.
- Encode the target with `LabelEncoder`; keep `le` around to map predictions back to labels in reports.
- Handle class imbalance with `compute_class_weight("balanced", ...)` — pass into `class_weight=` (sklearn) or a `CrossEntropyLoss(weight=...)` tensor (torch), don't silently train on raw imbalance.
- One `ColumnTransformer` for preprocessing: numeric → `SimpleImputer` + `StandardScaler`; categorical → `SimpleImputer(fill_value="UNKNOWN")` + `TargetEncoder` (classic) or `OneHotEncoder(handle_unknown="ignore")` (deep, since target encoding needs the label loop the network doesn't have per-batch). Fit once on train, reuse (`transform.transform(...)`) on val/test — never re-fit on test.
- MLflow: one `mlflow.set_experiment("<project>_<what>")` per notebook; log params, metrics, and the fitted pipeline/model as an artifact — don't just print metrics to stdout.
- Save the final artifact under `models/` (`joblib.dump` for sklearn pipelines, `state_dict` or a full checkpoint for torch) and figures under `reports/figures/training/`.
- A notebook that only runs with leftover kernel state is broken — restart and run top to bottom before calling it done (see **ds-debug**).
- Optional header cell for reproducibility context (`%watermark`, `nvidia-smi`) is fine in `notebooks/training/` but must never block execution when there's no GPU — guard it or keep it informational only.

## Classic ML pattern (sklearn + Optuna + MLflow)

1. Load `data/processed/train_*.parquet` and `test_*.parquet`; split `X`/`y`, drop leak columns, `LabelEncoder` the target.
2. Build the `ColumnTransformer` (numeric/categorical as above) — do this once, reuse in every pipeline.
3. Optuna objective: `trial.suggest_categorical("model_name", [...])` to search **across model families** in one study (e.g. `LGBMClassifier`, `LogisticRegression`, `RandomForestClassifier`), each with its own `trial.suggest_*` hyperparameters; wrap `Pipeline([("transform", transform), ("model", model)])`; fit on train, score on a held-out set (or CV); log to a **nested** MLflow run; return the metric Optuna should maximize (e.g. macro F1).
4. After `study.optimize(...)`, pull best params **per model family** from `study.trials_dataframe()` (filter by `params_model_name`, sort by `value`), not just the single global best — this is what lets you build an ensemble next.
5. Optionally combine the best of 2-3 families into a `VotingClassifier(voting="soft")`, wrapped in the same `Pipeline`, fit on full train, evaluated on test inside its own top-level MLflow run (`accuracy`, macro `f1`, macro `recall`, classification report, ROC curve per class for multiclass).
6. Log the final pipeline with `mlflow.sklearn.log_model(...)` and `joblib.dump(...)` to `models/`.

## Deep learning pattern (PyTorch + Lightning + torchmetrics)

1. `L.seed_everything(SEED)` before anything else.
2. Fit the `ColumnTransformer` once on the **full** train set (vectorized, fast), transform train/test, then `train_test_split` the transformed train array into train/val (stratified on the target) — don't refit the transformer per split.
3. Wrap arrays in a small `Dataset` that pre-converts to tensors in `__init__` (avoids per-item overhead); `DataLoader` with `pin_memory=True` when on GPU, modest `num_workers`.
4. Model: a plain MLP (`Linear` + `BatchNorm1d` + `ReLU` + `Dropout`) is the default; a feature-attention gate (`Linear → BatchNorm → ReLU → Linear → Sigmoid`, elementwise-multiplied with the input) is an optional, proven addition when features are heterogeneous — don't add it if the plain MLP already meets the target metric.
5. `LightningModule`: register class weights as a buffer (so `.to(device)` moves them too); track `torchmetrics.Accuracy` and `torchmetrics.F1Score(average="macro")` separately for train/val/test (don't share one instance across stages); `CrossEntropyLoss(weight=self.class_weights)`; `AdamW` + `ReduceLROnPlateau(monitor="val_loss")`.
6. Callbacks: `EarlyStopping(monitor="val_loss")`, `ModelCheckpoint(monitor="val_f1", mode="max", save_top_k=...)`. Use `precision="16-mixed"` when on a CUDA GPU.
7. `mlflow.pytorch.autolog()` before `mlflow.start_run()`; call `trainer.fit(...)` inside the run.
8. Evaluate with `trainer.test(..., ckpt_path="best")` — not the last epoch's weights — then build the classification report / confusion matrix from that checkpoint.
9. Save `state_dict()` to `models/`.

## ds-change note for a training run

Use the **ds-change** note format, with the `Data / model impact` section filled precisely:

```markdown
## Data / model impact
- MLflow experiment / run: <name> / <run_id or "see MLflow UI">
- Metric: macro-F1 0.71 -> 0.78 (test set, data/processed/test_*.parquet, SEED=42)
- Model family / params: LightGBM, n_estimators=180, max_depth=6, num_leaves=40 (from Optuna, 50 trials)
- Artifact: models/ensemble_model.pkl (or models/best_deep_model.pth)
```

Never report a metric without the split, the seed, and where the model artifact landed.

## Anti-patterns

- Fitting `TargetEncoder`/`OneHotEncoder`/`StandardScaler` on test or on train+test combined
- Reusing one `torchmetrics` instance across train/val/test stages
- Reporting the last epoch instead of the best checkpoint
- Training on imbalanced classes without `class_weight` / loss weighting and not mentioning it in the note
- Skipping Optuna's per-family best extraction and only keeping the single global best trial when the goal is an ensemble
- Leaving `%watermark` / `nvidia-smi` cells that fail the whole notebook run on a machine without a GPU
- A training change closed without a `ds-change` note or a `CHANGELOG.md` entry
