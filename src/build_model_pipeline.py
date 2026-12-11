# Function for scripts/fit_evaluate_model.py
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

def build_model_pipeline(numeric_features, binary_features, model):
    """Builds the pipeline object that links the preprocessing steps with the modeling.

    Numeric features are imputed with the median, then standardized.
    Binary features (two categories like 'yes'/'no') are imputed with 
    the most frequent value, then one-hot encoded into a single 0/1 column.
    Columns not listed in either argument are dropped.

    Parameters
    ----------
    numeric_features : list of str
        Names of the numeric columns
    binary_features : list of str
        Names of columns with two categories.
    model : sklearn estimator
        Unfitted model to put after preprocessing, for example
        'LogisticRegression(rnadom_state=522)'.

    Returns
    -------
    sklearn.pipeline.Pipeline
        Unfitted pipeline with two steps, 'columntransformer' (the preprocessing) and
        the model. Call 'fit(X, y)' on it, where X contains contains the listed columns.

    Raises
    ------
    TypeError
        If 'numeric_features' and 'binary_features' are not lists of strings or if
        'model' has no fit method.

    Examples
    --------
    >>> from sklearn.linear_model import LogisticRegression
    >>> pipe = build_model_pipeline(["bgr"], ["htn", "dm"], LogisticRegression(random_seed=522))
    """
    for name, features in [
        ("numeric_features", numeric_features),
        ("binary_features", binary_features),
    ]:
        if not isinstance(features, list) or not all(
            isinstance(f, str) for f in features
        ):
            raise TypeError(f"{name} must be a list of column names (str).")
    if not hasattr(model, "fit"):
        raise TypeError("model must be an estimator with a fit method.")
    
    
    binary_transformer = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False),
    )
    numeric_transformer = make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler()
    )
    preprocessor = make_column_transformer(
        (binary_transformer, binary_features),
        (numeric_transformer, numeric_features),
    )
    pipe = make_pipeline(preprocessor, model)
    return pipe
