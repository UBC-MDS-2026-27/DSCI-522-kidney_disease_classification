# Test function for scripts/clean_split_data.py

import pandas as pd
import pytest

from src.strip_whitespace import strip_whitespace


# Normal case 1: tabs and spaces around text values are removed
def test_strips_tabs_and_spaces():
    df = pd.DataFrame({"class": ["ckd\t", " notckd"], "dm": ["\tno", "yes "]})

    result = strip_whitespace(df)

    assert result["class"].tolist() == ["ckd", "notckd"]
    assert result["dm"].tolist() == ["no", "yes"]


# Normal case 2: numeric columns and missing values stay the same
def test_numeric_columns_and_missing_values_unchanged():
    df = pd.DataFrame({"age": [48.0, 7.0], "rbc": [" normal", None]})

    result = strip_whitespace(df)

    assert result["age"].tolist() == [48.0, 7.0]
    assert result["rbc"].iloc[0] == "normal"
    assert pd.isna(result["rbc"].iloc[1])


# Normal case 3: the input DataFrame is not modified
def test_input_not_modified():
    df = pd.DataFrame({"class": ["ckd\t"]})

    strip_whitespace(df)

    assert df["class"].tolist() == ["ckd\t"]


# Edge case: no text columns, so the DataFrame comes back unchanged
def test_no_text_columns():
    df = pd.DataFrame({"age": [48.0, 7.0], "bp": [80.0, 50.0]})

    result = strip_whitespace(df)

    pd.testing.assert_frame_equal(result, df)


# Edge case: empty DataFrame
def test_empty_dataframe():
    df = pd.DataFrame({"class": pd.Series([], dtype="object")})

    result = strip_whitespace(df)

    assert result.shape == (0, 1)


# Error case: input is not a DataFrame
def test_not_a_dataframe():
    with pytest.raises(TypeError):
        strip_whitespace(["ckd\t", " notckd"])
