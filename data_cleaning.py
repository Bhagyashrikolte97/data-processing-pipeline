"""Functions for loading, cleaning, transforming, and saving tabular data."""
import logging
from pathlib import Path

import pandas as pd


def load_data(file_path):
    """Load a CSV or JSON file into a pandas DataFrame."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    suffix = path.suffix.lower()
    logging.info("Reading input file: %s", path)
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix == ".json":
        return pd.read_json(path)
    raise ValueError("Unsupported input format. Use .csv or .json")


def clean_data(df):
    """Clean column names, duplicates, missing values, and common data types."""
    if df.empty:
        logging.warning("Input data is empty")
        return df.copy()

    result = df.copy()

    # Standardize column names.
    result.columns = (
        result.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    # Remove fully duplicated rows.
    before = len(result)
    result = result.drop_duplicates()
    logging.info("Removed %d duplicate row(s)", before - len(result))

    # Trim whitespace in text columns and treat blank strings as missing.
    text_columns = result.select_dtypes(include=["object"]).columns
    for column in text_columns:
        result[column] = result[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
        result[column] = result[column].replace("", pd.NA)

    # Fill missing numeric values with the column median; text with "Unknown".
    for column in result.columns:
        if pd.api.types.is_numeric_dtype(result[column]):
            if result[column].isna().any():
                median = result[column].median()
                fill_value = 0 if pd.isna(median) else median
                result[column] = result[column].fillna(fill_value)
        else:
            result[column] = result[column].fillna("Unknown")

    # Convert common numeric-looking fields when possible.
    for column in result.columns:
        if column in {"age", "salary", "marks", "score", "quantity"}:
            converted = pd.to_numeric(result[column], errors="coerce")
            if converted.notna().any():
                result[column] = converted.fillna(0)

    logging.info("Cleaning complete; %d row(s), %d column(s)", len(result), len(result.columns))
    return result


def save_data(df, file_path):
    """Save a DataFrame as CSV or JSON based on the output extension."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()

    logging.info("Writing output file: %s", path)
    if suffix == ".csv":
        df.to_csv(path, index=False)
    elif suffix == ".json":
        df.to_json(path, orient="records", indent=2, force_ascii=False)
    else:
        raise ValueError("Unsupported output format. Use .csv or .json")
