"""Download the UCI Chronic Kidney Disease data set and save it unchanged.

Joins the features and the target into one table and writes it as a CSV.

Usage (from the repo root):
    uv run python scripts/download_data.py \
        --uci-id 336 \
        --write-to data/raw/ckd_raw.csv
"""

import os
import sys
from pathlib import Path

import click
from ucimlrepo import fetch_ucirepo

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.combine_features_target import combine_features_target

# import pandas as pd      ## pandas has been added inside the reusable function


@click.command()
@click.option(
    "--uci-id",
    type=int,
    default=336,
    show_default=True,
    help="ID of the data set in the UCI Machine Learning Repository "
    "(336 is Chronic Kidney Disease).",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Path to save the raw data to (.csv).",
)
def main(uci_id, write_to):
    """Download a UCI data set and save its features and target as one CSV."""
    dataset = fetch_ucirepo(id=uci_id)
    #    raw = pd.concat([dataset.data.features, dataset.data.targets], axis=1) # original code
    raw = combine_features_target(
        dataset.data.features, dataset.data.targets
    )  # updated code to work with reusable & test function

    Path(write_to).parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(write_to, index=False)
    click.echo(f"Saved {raw.shape[0]} rows x {raw.shape[1]} columns to {write_to}")


if __name__ == "__main__":
    main()
