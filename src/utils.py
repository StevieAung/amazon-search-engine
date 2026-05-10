"""Small helper utilities for the Amazon product search project."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pandas as pd


def get_env(name: str, default: str | None = None) -> str:
    """Read an environment variable with an optional default value."""
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def project_path(*parts: str) -> Path:
    """Build a path relative to the project root."""
    root = Path(__file__).resolve().parents[1]
    return root.joinpath(*parts)


def display_results(results: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert search results into a compact DataFrame for notebooks."""
    columns = [
        "_score",
        "asin",
        "title",
        "stars",
        "reviews",
        "price",
        "isBestSeller",
        "productURL",
    ]
    return pd.DataFrame(results).reindex(columns=columns)
