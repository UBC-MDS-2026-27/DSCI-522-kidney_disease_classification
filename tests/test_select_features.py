# Tests for src/select_features.py

import pandas as pd
import pytest

from src.select_features import select_features

# "b" is almost the same as "a", "c" is not related to "a"
data = pd.DataFrame(
    {
        "a": [1, 2, 3, 4, 5, 6],
        "b": [1, 2, 3, 4, 5, 7],
        "c": [2, 1, 2, 1, 2, 1],
    }
)


# Normal case 1: picks the top features in order
def test_picks_top_features():
    result = select_features(data, ["a", "c"], 0.7, 2)
    assert result == ["a", "c"]


# Normal case 2: skips "b" because it is too close to "a"
def test_skips_correlated_feature():
    result = select_features(data, ["a", "b", "c"], 0.7, 2)
    assert result == ["a", "c"]


# Edge case: asks for more features than can be picked
def test_not_enough_features():
    result = select_features(data, ["a", "b"], 0.7, 4)
    assert result == ["a"]


# Error case: n_features is 0
def test_n_features_zero():
    with pytest.raises(ValueError):
        select_features(data, ["a", "c"], 0.7, 0)
