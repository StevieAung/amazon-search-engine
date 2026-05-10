"""Utilities for loading and preparing Amazon product data."""

from __future__ import annotations

from pathlib import Path
from collections.abc import Iterator
from typing import Any

import pandas as pd


DEFAULT_PRODUCTS_PATH = Path("data/amazon_products.csv")
TEXT_COLUMNS = ("asin", "title", "imgUrl", "productURL")
NUMERIC_COLUMNS = ("stars", "reviews", "price", "listPrice", "category_id", "boughtInLastMonth")
BOOLEAN_COLUMNS = ("isBestSeller",)
TRUE_VALUES = {"true", "1", "yes", "y"}


def load_products(path: str | Path = DEFAULT_PRODUCTS_PATH) -> pd.DataFrame:
    """Load the Amazon products CSV into a DataFrame."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Could not find {csv_path}. Place amazon_products.csv in the data/ directory."
        )

    return pd.read_csv(csv_path, low_memory=False)


def iter_product_chunks(
    path: str | Path = DEFAULT_PRODUCTS_PATH,
    chunksize: int = 10_000,
    limit: int | None = None,
) -> Iterator[pd.DataFrame]:
    """Yield cleaned product DataFrame chunks without loading the full CSV at once."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Could not find {csv_path}. Place amazon_products.csv in the data/ directory."
        )

    rows_seen = 0
    for chunk in pd.read_csv(csv_path, chunksize=chunksize, low_memory=False):
        if limit is not None:
            remaining = limit - rows_seen
            if remaining <= 0:
                break
            chunk = chunk.head(remaining)

        cleaned = clean_products(chunk)
        rows_seen += len(cleaned)
        yield cleaned


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Clean common Amazon product columns and normalize missing values."""
    cleaned = df.copy()

    for column in TEXT_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = cleaned[column].fillna("").astype(str).str.strip()

    for column in NUMERIC_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    for column in BOOLEAN_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = (
                cleaned[column]
                .fillna(False)
                .map(lambda value: value if isinstance(value, bool) else str(value).strip().lower() in TRUE_VALUES)
            )

    if "title" in cleaned.columns:
        cleaned = cleaned[cleaned["title"].str.len() > 0]

    return cleaned


def prepare_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert a cleaned DataFrame into JSON-serializable records for ElasticSearch."""
    records = df.where(pd.notnull(df), None).to_dict(orient="records")

    for record in records:
        if "asin" in record:
            record["asin"] = str(record["asin"])

    return records
