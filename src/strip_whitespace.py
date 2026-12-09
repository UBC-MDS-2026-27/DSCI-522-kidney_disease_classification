# Function for scripts/clean_split_data.py

import pandas as pd


def strip_whitespace(df):
    """Remove leading and trailing whitespace from every text column.

    Numeric columns and missing values are left unchanged.
    The input DataFrame is not modified.

    Parameters
    ----------
    df : pandas.DataFrame
        DataFrame whose text columns may contain stray whitespace,
        e.g. "\\tno" or "ckd\\t".

    Returns
    -------
    pandas.DataFrame
        A copy of `df` with whitespace stripped from every text column.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.

    Examples
    --------
    >>> df = pd.DataFrame({"class": ["ckd\\t", " notckd"], "age": [48.0, 7.0]})
    >>> strip_whitespace(df)["class"].tolist()
    ['ckd', 'notckd']
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")

    result = df.copy()
    text_cols = result.select_dtypes(include=["object", "string"]).columns
    result[text_cols] = result[text_cols].apply(lambda col: col.str.strip())
    return result
