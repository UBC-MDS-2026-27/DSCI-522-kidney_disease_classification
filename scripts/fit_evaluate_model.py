"""Fit the CKD logistic regression model and evaluate it on the test set.

Uses the features chosen by eda.py. On the training data only, it:
1. tunes the regularization strength C with 5-fold cross-validation (F2 score),
2. checks how many training patients a very small C (0.01) predicts as CKD,
3. picks the highest decision threshold whose out-of-fold recall is at
   least --target-recall,
then fits the final model (C = --c, chosen threshold) on the full training
set, saves it, and evaluates it once on the test set.

Saves to --plot-to: cv_f2_scores.png, precision_recall_curve.png,
confusion_matrix.png. Saves to --table-to: small_c_check.csv,
decision_threshold.csv, test_scores.csv, confusion_matrix_counts.csv.
Saves to --model-to: ckd_final_model.pickle.

Usage (from the repo root):
    uv run python scripts/fit_evaluate_model.py \
        --train data/processed/ckd_train.csv \
        --test data/processed/ckd_test.csv \
        --features results/tables/selected_features.csv \
        --model-to results/models \
        --plot-to results/figures \
        --table-to results/tables \
        --c 1 \
        --target-recall 0.95 \
        --seed 522
"""

import pickle
from pathlib import Path

import altair as alt
import click
import matplotlib

matplotlib.use("Agg")  # save figures to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    fbeta_score,
    make_scorer,
    precision_recall_curve,
    precision_score,
    recall_score,
)
from sklearn.model_selection import (
    FixedThresholdClassifier,
    GridSearchCV,
    StratifiedKFold,
    cross_val_predict,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


@click.command()
@click.option(
    "--train",
    type=str,
    required=True,
    help="Path to the training data (.csv) written by clean_split_data.py.",
)
@click.option(
    "--test",
    type=str,
    required=True,
    help="Path to the test data (.csv) written by clean_split_data.py.",
)
@click.option(
    "--features",
    type=str,
    required=True,
    help="Path to selected_features.csv written by eda.py.",
)
@click.option(
    "--model-to",
    type=str,
    required=True,
    help="Folder to save the fitted model (.pickle) to.",
)
@click.option(
    "--plot-to",
    type=str,
    required=True,
    help="Folder to save the figures (.png) to.",
)
@click.option(
    "--table-to",
    type=str,
    required=True,
    help="Folder to save the tables (.csv) to.",
)
@click.option(
    "--c",
    "c_value",
    type=float,
    default=1.0,
    show_default=True,
    help="Regularization strength C of the final logistic regression model.",
)
@click.option(
    "--target-recall",
    type=float,
    default=0.95,
    show_default=True,
    help="Pick the highest decision threshold whose cross-validation "
    "recall is at least this value.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed, so the cross-validation folds and the model are "
    "the same every run.",
)
def main(
    train, test, features, model_to, plot_to, table_to, c_value, target_recall, seed
):
    """Tune, fit and evaluate the CKD model, and save its results."""
    np.random.seed(seed)
    for folder in [model_to, plot_to, table_to]:
        Path(folder).mkdir(parents=True, exist_ok=True)

    # ---- read the data, keeping only the selected features ----
    selected = pd.read_csv(features)["feature"].tolist()
    train_df = pd.read_csv(train)
    test_df = pd.read_csv(test)
    X_train = train_df[selected]
    y_train = train_df["class"].map({"ckd": 1, "notckd": 0})
    X_test = test_df[selected]
    y_test = test_df["class"].map({"ckd": 1, "notckd": 0})

    # ---- preprocessing ----
    # numeric features: impute the median, then standardize;
    # two-level text features: impute the most frequent value, then one-hot
    numeric_features = X_train.select_dtypes(include="number").columns.tolist()
    binary_features = X_train.select_dtypes(exclude="number").columns.tolist()

    binary_transformer = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False),
    )
    numeric_transformer = make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler()
    )
    preprocessor = make_column_transformer(
        (binary_transformer, binary_features),
        (numeric_transformer, numeric_features),
    )
    lr_pipe = make_pipeline(preprocessor, LogisticRegression(random_state=seed))
    cv = StratifiedKFold(n_splits=5)

    # ---- tune C with cross-validation (Figure 3) ----
    grid_search = GridSearchCV(
        estimator=lr_pipe,
        param_grid={"logisticregression__C": np.logspace(-4, 4, 17)},
        n_jobs=1,
        cv=cv,
        scoring=make_scorer(fbeta_score, beta=2),
        return_train_score=True,
    )
    grid_search.fit(X_train, y_train)

    cv_results = grid_search.cv_results_
    c_grid = list(cv_results["param_logisticregression__C"])
    cv_df = pd.DataFrame(
        {
            "param": c_grid * 2,
            "score": list(cv_results["mean_train_score"])
            + list(cv_results["mean_test_score"]),
            "split": ["train"] * len(c_grid) + ["valid"] * len(c_grid),
        }
    )
    alt.Chart(cv_df).mark_line(point=True).encode(
        x=alt.X("param:Q", scale=alt.Scale(type="log"), title="C"),
        y=alt.Y("score:Q", scale=alt.Scale(zero=False), title="F2 Score"),
        color=alt.Color("split:N", title=None),
    ).save(Path(plot_to) / "cv_f2_scores.png", scale_factor=2)

    # ---- how many patients a very small C predicts as CKD ----
    lr_pipe.set_params(logisticregression__C=0.01)
    lr_pipe.fit(X_train, y_train)
    pd.DataFrame(
        {
            "C": [0.01],
            "n_predicted_ckd": [int(lr_pipe.predict(X_train).sum())],
            "n_train": [len(y_train)],
        }
    ).to_csv(Path(table_to) / "small_c_check.csv", index=False)

    # ---- decision threshold from out-of-fold predictions (Figure 4) ----
    lr_pipe.set_params(logisticregression__C=c_value)
    proba = cross_val_predict(lr_pipe, X_train, y_train, cv=cv, method="predict_proba")[
        :, 1
    ]
    precision, recall, thresholds = precision_recall_curve(y_train, proba)
    # highest threshold that still reaches the target recall
    idx = np.where(recall[:-1] >= target_recall)[0][-1]
    threshold = thresholds[idx]

    pd.DataFrame(
        {
            "threshold": [threshold],
            "cv_recall": [recall[idx]],
            "cv_precision": [precision[idx]],
        }
    ).to_csv(Path(table_to) / "decision_threshold.csv", index=False)

    pr_df = pd.DataFrame(
        {"recall": recall[:-1], "precision": precision[:-1], "threshold": thresholds}
    )
    curve = (
        alt.Chart(pr_df)
        .mark_line()
        .encode(
            x=alt.X("recall:Q", title="Recall", scale=alt.Scale(domain=[0, 1])),
            y=alt.Y("precision:Q", title="Precision", scale=alt.Scale(domain=[0, 1])),
        )
    )
    chosen = (
        alt.Chart(
            pd.DataFrame(
                {
                    "recall": [recall[idx]],
                    "precision": [precision[idx]],
                    "label": [f"threshold = {threshold:.2f}"],
                }
            )
        )
        .mark_point(size=100, filled=True, color="red")
        .encode(x="recall:Q", y="precision:Q")
    )
    label = chosen.mark_text(align="left", dx=8, dy=-8).encode(text="label:N")
    baseline = (
        alt.Chart(pd.DataFrame({"y": [y_train.mean()]}))
        .mark_rule(strokeDash=[4, 4], color="gray")
        .encode(y="y:Q")
    )
    (curve + baseline + chosen + label).properties(
        title="Precision-recall curve (out-of-fold, training data)",
        width=400,
        height=300,
    ).save(Path(plot_to) / "precision_recall_curve.png", scale_factor=2)

    # ---- final model on the full training set ----
    final_model = FixedThresholdClassifier(lr_pipe, threshold=threshold)
    final_model.fit(X_train, y_train)
    model_path = Path(model_to) / "ckd_final_model.pickle"
    with open(model_path, "wb") as f:
        pickle.dump(final_model, f)

    # ---- evaluate on the test set (Table 2, Figure 5) ----

    with open(model_path, "rb") as f:
        loaded_model = pickle.load(f)
    y_pred = loaded_model.predict(X_test)
    test_scores = pd.DataFrame(
        {
            "Accuracy": [accuracy_score(y_test, y_pred)],
            "Precision": [precision_score(y_test, y_pred)],
            "Recall": [recall_score(y_test, y_pred)],
            "F1 score": [f1_score(y_test, y_pred)],
            "F2 score": [fbeta_score(y_test, y_pred, beta=2)],
        },
        index=pd.Index(["Logistic Regression"], name="Model"),
    ).round(2)

    # creating DummyClassifier test score
    dummy = DummyClassifier(strategy="constant", constant=1)
    dummy.fit(X_train, y_train)
    dummy_pred = dummy.predict(X_test)
    pd.concat(
        [
            test_scores,
            pd.DataFrame(
                {
                    "Accuracy": [accuracy_score(y_test, dummy_pred)],
                    "Precision": [precision_score(y_test, dummy_pred)],
                    "Recall": [recall_score(y_test, dummy_pred)],
                    "F1 score": [f1_score(y_test, dummy_pred)],
                    "F2 score": [fbeta_score(y_test, dummy_pred, beta=2)],
                },
                index=pd.Index(["Dummy (Always CKD)"], name="Model"),
            ).round(2),
        ]
    ).to_csv(Path(table_to) / "test_scores.csv")

    # rows = true class, columns = predicted class; CKD (1) first
    cm = confusion_matrix(y_test, y_pred, labels=[1, 0])
    tp, fn, fp, tn = (int(v) for v in cm.ravel())
    pd.DataFrame({"tp": [tp], "fn": [fn], "fp": [fp], "tn": [tn]}).to_csv(
        Path(table_to) / "confusion_matrix_counts.csv", index=False
    )

    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay(cm, display_labels=["CKD", "Not CKD"]).plot(
        ax=ax, cmap="Blues", colorbar=False, text_kw={"fontsize": 14}
    )
    ax.set_xlabel("Predicted diagnosis")
    ax.set_ylabel("True diagnosis")
    plt.tight_layout()
    plt.savefig(Path(plot_to) / "confusion_matrix.png", dpi=150)
    plt.close()

    click.echo(f"Decision threshold: {threshold:.2f}")
    click.echo(
        f"Test set: {tp} true positives, {fn} false negatives, "
        f"{fp} false positives, {tn} true negatives"
    )
    click.echo(f"Saved model to {model_to}, figures to {plot_to}, tables to {table_to}")


if __name__ == "__main__":
    main()
