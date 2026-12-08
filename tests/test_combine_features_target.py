# Test Function for scripts/download_data.py

import pandas as pd
import pytest

from src.combine_features_target import combine_features_target


# Normal case 1: Multiple features and one target
def test_multiple_features():
    features = pd.DataFrame({"age": [40, 50], "bp": [80, 90]})
    targets = pd.DataFrame({"class": ["ckd", "notckd"]})

    result = combine_features_target(features, targets)

    assert result.shape == (2, 3)  # assert = check, check # of rows and columns
    assert list(result.columns) == ["age", "bp", "class"]
    assert result["class"].tolist() == [
        "ckd",
        "notckd",
    ]  # tolist() converts column values into a list for comparison


# Normal case 2: One feature and one target
def test_one_feature():
    features = pd.DataFrame({"age": [40, 50]})
    targets = pd.DataFrame({"class": ["ckd", "notckd"]})

    result = combine_features_target(features, targets)

    assert result.shape == (2, 2)
    assert list(result.columns) == ["age", "class"]
    assert result["age"].tolist() == [40, 50]


# Edge case: Only one observation
def test_one_observation():
    features = pd.DataFrame({"age": [40]})
    targets = pd.DataFrame({"class": ["ckd"]})

    result = combine_features_target(features, targets)

    assert result.shape == (1, 2)
    assert result["class"].tolist() == ["ckd"]


# Error case: Different numbers of rows
def test_different_row_counts():
    features = pd.DataFrame({"age": [40, 50]})
    targets = pd.DataFrame({"class": ["ckd"]})

    with pytest.raises(ValueError):
        combine_features_target(features, targets)
