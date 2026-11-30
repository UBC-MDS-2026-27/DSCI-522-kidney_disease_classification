"""Explore the CKD training data and select the features for the model.

Uses the training data only. Saves:
- results/figures/missing_values.png: share of missing values per feature
- results/figures/feature_correlation_heatmap.png: correlations between
  the kept features and the diagnosis
- results/tables/feature_target_correlation.csv: correlation of each kept
  feature with the diagnosis, strongest first
- results/tables/selected_features.csv: the features chosen for the model

Feature selection: drop features missing in more than --missing-threshold
of the training rows, rank the rest by their correlation with the
diagnosis, and add a feature only if its correlation with every feature
already chosen is below --corr-threshold (in absolute value).

Usage (from the repo root):
    uv run python scripts/eda.py \
        --train data/processed/ckd_train.csv \
        --plot-to results/figures \
        --table-to results/tables \
        --missing-threshold 0.1 \
        --corr-threshold 0.7 \
        --n-features 4
"""

from pathlib import Path

import altair as alt
import click
import matplotlib

matplotlib.use("Agg")  # save figures to files, no window
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# readable names for the plots and tables
LABELS = {
    "age": "Age (years)",
    "bp": "Blood pressure (mm Hg)",
    "sg": "Specific gravity",
    "al": "Albumin (0-5)",
    "su": "Sugar (0-5)",
    "rbc": "Red blood cells",
    "pc": "Pus cells",
    "pcc": "Pus cell clumps",
    "ba": "Bacteria",
    "bgr": "Blood glucose random (mg/dL)",
    "bu": "Blood urea (mg/dL)",
    "sc": "Serum creatinine (mg/dL)",
    "sod": "Sodium (mEq/L)",
    "pot": "Potassium (mEq/L)",
    "hemo": "Hemoglobin (g/dL)",
    "pcv": "Packed cell volume (%)",
    "wbcc": "White blood cell count (cells/cumm)",
    "rbcc": "Red blood cell count (millions/cmm)",
    "htn": "Hypertension",
    "dm": "Diabetes mellitus",
    "cad": "Coronary artery disease",
    "appet": "Appetite",
    "pe": "Pedal edema",
    "ane": "Anemia",
    "class": "Diagnosis",
}

# turn the two-level text columns into 0/1, so we can compute correlations
TO_NUMBER = {
    "yes": 1,
    "no": 0,
    "abnormal": 1,
    "normal": 0,
    "present": 1,
    "notpresent": 0,
    "poor": 1,
    "good": 0,
}


@click.command()
@click.option(
    "--train",
    type=str,
    required=True,
    help="Path to the training data (.csv) written by clean_split_data.py.",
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
    "--missing-threshold",
    type=float,
    default=0.1,
    show_default=True,
    help="Drop features missing in more than this share of training rows.",
)
@click.option(
    "--corr-threshold",
    type=float,
    default=0.7,
    show_default=True,
    help="Skip a feature if its absolute correlation with an already "
    "selected feature is this high or higher.",
)
@click.option(
    "--n-features",
    type=int,
    default=4,
    show_default=True,
    help="Number of features to select for the model.",
)
def main(train, plot_to, table_to, missing_threshold, corr_threshold, n_features):
    """Make the EDA figures and tables, and select the model's features."""
    train_df = pd.read_csv(train)
    Path(plot_to).mkdir(parents=True, exist_ok=True)
    Path(table_to).mkdir(parents=True, exist_ok=True)

    # Figure 1: missing values per feature
    pct_missing = train_df.drop(columns="class").isna().mean()
    keep = pct_missing[pct_missing <= missing_threshold].index.tolist()

    missing_df = (
        pct_missing.mul(100)
        .rename("pct_missing")
        .rename_axis("feature")
        .reset_index()
        .assign(feature=lambda d: d["feature"].map(LABELS))
    )
    bars = (
        alt.Chart(missing_df)
        .mark_bar()
        .encode(
            x=alt.X("pct_missing:Q", title="Missing values (% of training patients)"),
            y=alt.Y("feature:N", sort="-x", title=None),
            color=alt.condition(
                alt.datum.pct_missing > missing_threshold * 100,
                alt.value("#d62728"),
                alt.value("#4c78a8"),
            ),
        )
    )
    cutoff = (
        alt.Chart(pd.DataFrame({"x": [missing_threshold * 100]}))
        .mark_rule(strokeDash=[4, 4])
        .encode(x="x:Q")
    )
    (bars + cutoff).properties(width=450, height=380).save(
        Path(plot_to) / "missing_values.png", scale_factor=2
    )

    # Table 1: correlation of each kept feature with the diagnosis
    X_train = train_df[keep].replace(TO_NUMBER).apply(pd.to_numeric)
    y_train = (train_df["class"] == "ckd").astype(int)
    strength = X_train.corrwith(y_train).sort_values(key=abs, ascending=False)

    (
        strength.round(2)
        .rename("Correlation with CKD (r)")
        .rename(index=LABELS)
        .rename_axis("Feature")
        .to_frame()
        .to_csv(Path(table_to) / "feature_target_correlation.csv")
    )

    # Figure 2: correlations between the kept features and the diagnosis
    corr = (
        X_train.assign(ckd=y_train)
        .corr()
        .rename(
            index=LABELS | {"ckd": "CKD diagnosis"},
            columns=LABELS | {"ckd": "CKD diagnosis"},
        )
    )
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        annot_kws={"size": 7},
    )
    plt.tight_layout()
    plt.savefig(Path(plot_to) / "feature_correlation_heatmap.png", dpi=150)
    plt.close()

    # feature selection: strongest first, skipping features that are
    # strongly correlated with one already selected
    selected = []
    for feature in strength.index:
        if all(
            abs(X_train[feature].corr(X_train[c])) < corr_threshold for c in selected
        ):
            selected.append(feature)
        if len(selected) == n_features:
            break

    pd.DataFrame({"feature": selected}).to_csv(
        Path(table_to) / "selected_features.csv", index=False
    )
    click.echo(f"Selected features: {', '.join(selected)}")
    click.echo(f"Saved figures to {plot_to} and tables to {table_to}")


if __name__ == "__main__":
    main()
