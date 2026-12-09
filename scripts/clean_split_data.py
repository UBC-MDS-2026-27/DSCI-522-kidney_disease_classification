"""Clean the raw Chronic Kidney Disease data and split it into train and test sets.

Removes stray whitespace from every text column (e.g. "\tno", "ckd\t"),
then makes a stratified train/test split by diagnosis. Both output files
keep all columns, so later scripts can check and select features on the
training data only.

Usage (from the repo root):
    uv run python scripts/clean_split_data.py \
        --raw-data data/raw/ckd_raw.csv \
        --write-to data/processed \
        --test-size 0.25 \
        --seed 522
"""

import os
import sys
from pathlib import Path

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.strip_whitespace import strip_whitespace

# Expected data schema
schema = pa.DataFrameSchema(
    {
        "age": pa.Column(float, pa.Check.between(0, 120), nullable=True),
        "bp": pa.Column(float, pa.Check.between(0, 200), nullable=True),
        "sg": pa.Column(float, pa.Check.between(1.005, 1.025), nullable=True),
        "al": pa.Column(float, pa.Check.between(0, 5), nullable=True),
        "su": pa.Column(float, pa.Check.between(0, 5), nullable=True),
        "rbc": pa.Column(str, pa.Check.isin(["normal", "abnormal"]), nullable=True),
        "pc": pa.Column(str, pa.Check.isin(["normal", "abnormal"]), nullable=True),
        "pcc": pa.Column(str, pa.Check.isin(["present", "notpresent"]), nullable=True),
        "ba": pa.Column(str, pa.Check.isin(["present", "notpresent"]), nullable=True),
        "bgr": pa.Column(float, pa.Check.between(0, 500), nullable=True),
        "bu": pa.Column(float, pa.Check.between(0, 400), nullable=True),
        "sc": pa.Column(float, pa.Check.between(0, 80), nullable=True),
        "sod": pa.Column(
            float, pa.Check.between(100, 170, raise_warning=True), nullable=True
        ),
        "pot": pa.Column(
            float, pa.Check.between(2, 10, raise_warning=True), nullable=True
        ),
        "hemo": pa.Column(float, pa.Check.between(0, 20), nullable=True),
        "pcv": pa.Column(float, pa.Check.between(0, 100), nullable=True),
        "wbcc": pa.Column(float, pa.Check.between(0, 30000), nullable=True),
        "rbcc": pa.Column(float, pa.Check.between(0, 10), nullable=True),
        "htn": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
        "dm": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
        "cad": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
        "appet": pa.Column(str, pa.Check.isin(["good", "poor"]), nullable=True),
        "pe": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
        "ane": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
        "class": pa.Column(str, pa.Check.isin(["ckd", "notckd"])),
    },
    strict=True,
    checks=[
        # 3. No empty observations
        pa.Check(
            lambda df: ~df.isna().all(axis="columns"),
            ignore_na=False,
            error="Empty rows found.",
        ),
        # 4. Missingness not beyond expected threshold
        pa.Check(
            lambda df: (df.isna().mean() <= 0.4).all(),
            ignore_na=False,
            error="Missingness exceeds 40%.",
        ),
        # 6. No duplicate observations
        pa.Check(
            lambda df: ~df.duplicated(),
            ignore_na=False,
            error="Duplicate observations found.",
        ),
        # 8. No categorical columns with only one unique value
        pa.Check(
            lambda df: (df.select_dtypes(exclude="number").nunique() > 1).all(),
            error="Categorical columns must contain more than one unique value.",
        ),
        # 9. Expected target distribution
        pa.Check(
            lambda df: df["class"].eq("ckd").mean() >= 0.5
            and df["class"].eq("ckd").mean() <= 0.75,
            error="Share of CKD cases is outside 50% to 75%.",
        ),
    ],
)


@click.command()
@click.option(
    "--raw-data",
    type=str,
    required=True,
    help="Path to the raw data (.csv) written by download_data.py.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to write ckd_train.csv and ckd_test.csv to.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.25,
    show_default=True,
    help="Share of the rows that go into the test set.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed, so the split is the same every run.",
)
def main(raw_data, write_to, test_size, seed):
    """Clean the raw data, split it, and save ckd_train.csv and ckd_test.csv."""
    # ---- Data validation on the raw data goes here (June) ----
    # 1. Check correct data file format
    if not raw_data.endswith(".csv"):
        raise click.ClickException(f"Expected a .csv file, got {raw_data}")

    ckd = pd.read_csv(raw_data)

    # remove leading and trailing whitespace from every text column
    ckd = strip_whitespace(ckd)

    # 2-9. Validate data against the expected schema
    try:
        ckd = schema.validate(ckd, lazy=True)
    except pa.errors.SchemaErrors as err:
        failures = err.failure_cases[
            ["column", "check", "failure_case", "index"]
        ].drop_duplicates(subset=["check", "index"])
        click.echo(failures.to_string(index=False))
        raise click.ClickException(f"{len(failures)} failed checks in {raw_data}")

    click.echo("Data validation checks passed.")

    # stratified split, so both sets keep the share of CKD patients
    train_df, test_df = train_test_split(
        ckd, test_size=test_size, random_state=seed, stratify=ckd["class"]
    )

    # ---- Correlation checks on train_df only go here (June) ----
    features = train_df.select_dtypes(include="number")
    target = train_df["class"].eq("ckd").astype(int)
    threshold = 0.9

    # 10. Feature-target correlation: stop if too strong
    with_target = features.corrwith(target).abs()
    if (with_target > threshold).any():
        raise click.ClickException(
            f"Feature-target correlation above {threshold}:\n{with_target[with_target > threshold]}"
        )
    click.echo(
        f"Feature-target: all below {threshold} (highest {with_target.max():.2f})"
    )

    # 11. Feature-feature correlation: warn if too strong
    pairs = features.corr().abs().stack()
    pairs = pairs[pairs.index.get_level_values(0) < pairs.index.get_level_values(1)]
    strong = pairs[pairs > threshold].round(2)

    if strong.empty:
        click.echo(f"Feature-feature: all below {threshold}")
    else:
        click.echo(f"Warning: {len(strong)} feature pairs above {threshold}:")
        click.echo(strong.to_string())

    Path(write_to).mkdir(parents=True, exist_ok=True)
    train_df.to_csv(Path(write_to) / "ckd_train.csv", index=False)
    test_df.to_csv(Path(write_to) / "ckd_test.csv", index=False)
    click.echo(
        f"Saved {len(train_df)} training rows and {len(test_df)} test rows "
        f"to {write_to}"
    )


if __name__ == "__main__":
    main()
