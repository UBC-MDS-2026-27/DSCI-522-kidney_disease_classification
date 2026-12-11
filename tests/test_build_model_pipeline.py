# Tests for src/build_model_pipeline.py

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.build_model_pipeline import build_model_pipeline

X = pd.DataFrame(
    {
        "num": [1.0, 2.0, 6.0, np.nan],
        "bin": ["yes", "no", "yes", np.nan],
        "other": ["a", "b", "c", "d"]
    }
)
y = pd.Series([1, 0, 0, 1])

IMPUTED_NUM = np.array([1.0, 2.0, 6.0, 2.0])
SCALED_NUM = (IMPUTED_NUM - IMPUTED_NUM.mean()) / IMPUTED_NUM.std()
ONEHOT_BIN = [1.0, 0.0, 1.0, 1.0]

# Normal case 1: returns an unfitted pipeline with the given model
# as the last step
def test_returns_pipeline_with_model():
    model = LogisticRegression()

    result = build_model_pipeline(["num"], ["bin"], model)

    assert isinstance(result, Pipeline)
    assert result[-1] is model

# Normal case 2: one numeric and one binary feature are preprocessed correctly
# and the unlisted column is dropped
def test_preprocesses_numeric_and_binary():
    pipe = build_model_pipeline(["num"], ["bin"], LogisticRegression())

    pipe.fit(X, y)
    result = pipe[:-1].transform(X)

    expected = np.column_stack([ONEHOT_BIN, SCALED_NUM])
    np.testing.assert_allclose(result, expected)

# Edge case: only numeric features, no binary features
def test_only_numeric_features():
    pipe = build_model_pipeline(["num"], [], LogisticRegression())

    pipe.fit(X, y)
    result = pipe[:-1].transform(X)

    np.testing.assert_allclose(result, np.column_stack([SCALED_NUM]))

# Error case: a single string instead of a list of column names
def test_string_instead_of_list():
    with pytest.raises(TypeError):
        build_model_pipeline("num", ["bin"], LogisticRegression())