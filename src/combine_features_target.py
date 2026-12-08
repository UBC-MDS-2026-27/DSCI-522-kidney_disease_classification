# Function for scripts/download_data.py

import pandas as pd


def combine_features_target(features, targets):
    """Combine features and targets into a single DataFrame.
    Parameters
    ----------
    features : pandas.DataFrame
        DataFrame containing the features.
    targets : pandas.DataFrame
        DataFrame containing the target variables.

    Returns
    -------
    pandas.DataFrame
        Combined DataFrame containing features and targets.

    Raises
    ------
    ValueError
        If features and targets have different numbers of rows.
    """
    if len(features) != len(targets):
        raise ValueError("Features and targets must have the same number of rows.")
    return pd.concat([features, targets], axis=1)
