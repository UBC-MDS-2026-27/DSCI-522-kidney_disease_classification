# Function for scripts/eda.py

import pandas as pd


def select_features(data, ranked_features, corr_threshold, n_features):
    """Select the strongest features, skipping any that are too correlated with one already selected.

    Goes through `ranked_features` from strongest to weakest and adds each
    feature unless its absolute Pearson correlation with a feature already
    selected is at or above `corr_threshold`. Stops once `n_features` have
    been selected.

    Parameters
    ----------
    data : pandas.DataFrame
        Training data with one numeric column per feature.
    ranked_features : list of str
        Column names in `data`, ordered from strongest to weakest.
    corr_threshold : float
        Skip a feature if its absolute correlation with an already selected
        feature is this value or higher. Must be greater than 0 and at most 1.
    n_features : int
        Maximum number of features to select. Must be at least 1.

    Returns
    -------
    list of str
        The selected feature names, in ranked order. The list has fewer than
        `n_features` names if not enough features pass the correlation check.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame.
    ValueError
        If `n_features` is less than 1, if `corr_threshold` is not greater
        than 0 and at most 1, or if a name in `ranked_features` is not a
        column of `data`.

    Examples
    --------
    >>> data = pd.DataFrame({"a": [1, 2, 3], "b": [1, 2, 4], "c": [3, 1, 2]})
    >>> select_features(data, ["a", "b", "c"], 0.7, 2)
    ['a', 'c']
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    if n_features < 1:
        raise ValueError("n_features must be at least 1.")
    if not 0 < corr_threshold <= 1:
        raise ValueError("corr_threshold must be between 0 and 1.")
    missing = [f for f in ranked_features if f not in data.columns]
    if missing:
        raise ValueError(f"These features are not columns of data: {missing}")

    selected = []
    for feature in ranked_features:
        too_close = False
        for chosen in selected:
            if abs(data[feature].corr(data[chosen])) >= corr_threshold:
                too_close = True
        if not too_close:
            selected.append(feature)
        if len(selected) == n_features:
            break
    return selected
