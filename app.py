"""Streamlit UI for the Amazon product search engine."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from elasticsearch import ElasticsearchException

from src.data_preprocessing import clean_products, load_products, prepare_records
from src.search_engine import AmazonSearchEngine


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "amazon_products.csv"
DEFAULT_CATEGORIES_PATH = PROJECT_ROOT / "data" / "amazon_categories.csv"
DEFAULT_HOST = os.getenv("ELASTICSEARCH_HOST", "http://localhost:9200")
DEFAULT_INDEX = os.getenv("ELASTICSEARCH_INDEX", "amazon_products")


def get_engine(host: str, index_name: str) -> AmazonSearchEngine:
    """Create an ElasticSearch client for the current app run."""
    return AmazonSearchEngine(host=host, index_name=index_name)


@st.cache_data(show_spinner=False)
def load_records(data_path: str, limit: int) -> list[dict[str, Any]]:
    """Load, clean, and serialize product records for indexing."""
    products = load_products(data_path)
    cleaned = clean_products(products)
    if limit > 0:
        cleaned = cleaned.head(limit)
    return prepare_records(cleaned)


@st.cache_data(show_spinner=False)
def load_categories(categories_path: str) -> list[dict[str, Any]]:
    """Load category labels for the UI filter."""
    path = Path(categories_path)
    if not path.exists():
        return []

    categories = pd.read_csv(path)
    categories = categories.rename(columns={"id": "category_id"})
    categories["category_id"] = pd.to_numeric(categories["category_id"], errors="coerce")
    categories = categories.dropna(subset=["category_id", "category_name"])
    categories["category_id"] = categories["category_id"].astype(int)
    categories["category_name"] = categories["category_name"].astype(str).str.strip()
    categories = categories.sort_values("category_name")
    return categories.to_dict(orient="records")


def product_count(engine: AmazonSearchEngine) -> int:
    """Return the number of indexed products, or zero if the index is missing."""
    if not engine.client.indices.exists(index=engine.index_name):
        return 0
    response = engine.client.count(index=engine.index_name)
    return int(response.get("count", 0))


def render_result(result: dict[str, Any], category_names: dict[int, str]) -> None:
    """Render one product search result."""
    title = result.get("title") or "Untitled product"
    url = result.get("productURL") or ""
    image_url = result.get("imgUrl") or ""
    score = result.get("_score")
    stars = result.get("stars")
    reviews = result.get("reviews")
    price = result.get("price")
    is_best_seller = result.get("isBestSeller")
    category_id = result.get("category_id")
    try:
        category_name = category_names.get(int(category_id)) if category_id is not None else None
    except (TypeError, ValueError):
        category_name = None

    with st.container(border=True):
        columns = st.columns([1, 4], vertical_alignment="top")

        with columns[0]:
            if image_url:
                st.image(image_url, width="stretch")

        with columns[1]:
            if url:
                st.markdown(f"#### [{title}]({url})")
            else:
                st.markdown(f"#### {title}")

            facts = []
            if price not in (None, "", 0):
                facts.append(f"${float(price):,.2f}")
            if stars not in (None, ""):
                facts.append(f"{float(stars):.1f} stars")
            if reviews not in (None, ""):
                facts.append(f"{int(reviews):,} reviews")
            if is_best_seller:
                facts.append("Best seller")
            if category_name:
                facts.append(category_name)
            if score is not None:
                facts.append(f"score {float(score):.2f}")

            if facts:
                st.caption(" | ".join(facts))

            asin = result.get("asin")
            if asin:
                st.caption(f"ASIN: {asin}")


def main() -> None:
    st.set_page_config(page_title="Amazon Search Engine", layout="wide")

    st.title("Amazon Product Search")
    st.caption("Search indexed Amazon products from the local ElasticSearch server.")

    with st.sidebar:
        st.header("Search Setup")
        host = st.text_input("ElasticSearch host", value=DEFAULT_HOST)
        index_name = st.text_input("Index name", value=DEFAULT_INDEX)
        data_path = st.text_input("Dataset path", value=str(DEFAULT_DATA_PATH))
        categories_path = st.text_input("Categories path", value=str(DEFAULT_CATEGORIES_PATH))
        result_size = st.slider("Results", min_value=5, max_value=50, value=10, step=5)
        index_limit = st.number_input(
            "Products to index",
            min_value=100,
            max_value=100_000,
            value=1_000,
            step=100,
        )

        engine = get_engine(host, index_name)
        categories = load_categories(categories_path)
        category_names = {category["category_id"]: category["category_name"] for category in categories}

        st.divider()
        st.subheader("Server")
        try:
            if engine.client.ping():
                st.success("ElasticSearch is connected.")
                st.metric("Indexed products", product_count(engine))
            else:
                st.error("ElasticSearch is not responding.")
        except ElasticsearchException as error:
            st.error(f"Connection failed: {error}")

        st.divider()
        st.subheader("Index Data")
        if st.button("Create index", width="stretch"):
            try:
                response = engine.create_index()
                if response.get("created") is False:
                    st.info("Index already exists.")
                else:
                    st.success("Index is ready.")
            except ElasticsearchException as error:
                st.error(f"Could not create index: {error}")

        if st.button("Index products", width="stretch"):
            try:
                with st.spinner("Loading CSV and indexing products..."):
                    records = load_records(data_path, int(index_limit))
                    engine.create_index()
                    indexed_count, errors = engine.index_products(records)
                if errors:
                    st.warning(f"Indexed {indexed_count} products with some errors.")
                else:
                    st.success(f"Indexed {indexed_count} products.")
            except FileNotFoundError as error:
                st.error(str(error))
            except ElasticsearchException as error:
                st.error(f"Could not index products: {error}")

        st.divider()
        st.subheader("Filters")

        st.caption("Category filter")
        category_options = ["All categories"] + [
            category["category_name"] for category in categories
        ]
        selected_category = st.selectbox("Category", category_options)
        category_id_by_name = {
            category["category_name"]: category["category_id"] for category in categories
        }
        selected_category_id = category_id_by_name.get(selected_category)

        st.caption("Product filters")
        min_stars = st.slider("Minimum rating", min_value=0.0, max_value=5.0, value=0.0, step=0.5)
        min_reviews = st.number_input("Minimum reviews", min_value=0, value=0, step=100)
        best_seller_only = st.checkbox("Best sellers only")

        use_price_filter = st.checkbox("Filter by price")
        if use_price_filter:
            min_price, max_price = st.slider(
                "Price range",
                min_value=0.0,
                max_value=1_000.0,
                value=(0.0, 250.0),
                step=5.0,
            )
        else:
            min_price = None
            max_price = None

    query = st.text_input("Search products", placeholder="Try: luggage, wireless headphones, phone case")

    has_filters = any(
        [
            selected_category_id is not None,
            use_price_filter,
            min_stars > 0,
            min_reviews > 0,
            best_seller_only,
        ]
    )
    if not query and not has_filters:
        st.info("Enter a product search term or choose a filter to begin.")
        return

    try:
        results = engine.filtered_search(
            query=query,
            size=result_size,
            category_id=selected_category_id,
            min_price=min_price,
            max_price=max_price,
            min_stars=min_stars if min_stars > 0 else None,
            min_reviews=int(min_reviews) if min_reviews > 0 else None,
            best_seller_only=best_seller_only,
        )
    except ElasticsearchException as error:
        st.error(f"Search failed: {error}")
        return

    heading = f"Results for \"{query}\"" if query else "Filtered products"
    st.subheader(heading)
    if not results:
        st.warning("No matching products found.")
        return

    for result in results:
        render_result(result, category_names)


if __name__ == "__main__":
    main()
