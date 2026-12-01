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

from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split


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
    ckd = pd.read_csv(raw_data)

    # ---- Data validation on the raw data goes here (June) ----

    # remove leading and trailing whitespace from every text column
    text_cols = ckd.select_dtypes(exclude="number").columns
    ckd[text_cols] = ckd[text_cols].apply(lambda s: s.str.strip())

    # stratified split, so both sets keep the share of CKD patients
    train_df, test_df = train_test_split(
        ckd, test_size=test_size, random_state=seed, stratify=ckd["class"]
    )

    # ---- Correlation checks on train_df only go here (June) ----

    Path(write_to).mkdir(parents=True, exist_ok=True)
    train_df.to_csv(Path(write_to) / "ckd_train.csv", index=False)
    test_df.to_csv(Path(write_to) / "ckd_test.csv", index=False)
    click.echo(
        f"Saved {len(train_df)} training rows and {len(test_df)} test rows "
        f"to {write_to}"
    )


if __name__ == "__main__":
    main()
