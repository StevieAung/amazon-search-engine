"""ElasticSearch helper for indexing and querying Amazon products."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from elasticsearch import Elasticsearch, helpers


class AmazonSearchEngine:
    """Manage an ElasticSearch index for Amazon product search."""

    def __init__(
        self,
        host: str = "http://localhost:9200",
        index_name: str = "amazon_products",
        username: str | None = None,
        password: str | None = None,
    ) -> None:
        self.host = host
        self.index_name = index_name

        auth = (username, password) if username and password else None
        self.client = Elasticsearch([host], http_auth=auth)

    def create_index(self) -> dict[str, Any]:
        """Create the products index if it does not already exist."""
        if self.client.indices.exists(index=self.index_name):
            return {"acknowledged": True, "index": self.index_name, "created": False}

        mapping = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
            },
            "mappings": {
                "properties": {
                    "asin": {"type": "keyword"},
                    "title": {"type": "text"},
                    "imgUrl": {"type": "keyword", "index": False},
                    "productURL": {"type": "keyword", "index": False},
                    "stars": {"type": "float"},
                    "reviews": {"type": "integer"},
                    "price": {"type": "float"},
                    "listPrice": {"type": "float"},
                    "category_id": {"type": "integer"},
                    "isBestSeller": {"type": "boolean"},
                    "boughtInLastMonth": {"type": "integer"},
                }
            },
        }
        response = self.client.indices.create(index=self.index_name, body=mapping)
        return dict(response)

    def delete_index(self) -> dict[str, Any]:
        """Delete the products index if it exists."""
        if not self.client.indices.exists(index=self.index_name):
            return {"acknowledged": True, "index": self.index_name, "deleted": False}

        response = self.client.indices.delete(index=self.index_name)
        return dict(response)

    def count_products(self) -> int:
        """Count indexed product documents."""
        if not self.client.indices.exists(index=self.index_name):
            return 0

        response = self.client.count(index=self.index_name)
        return int(response.get("count", 0))

    def index_products(
        self,
        records: Iterable[dict[str, Any]],
        chunk_size: int = 1_000,
        request_timeout: int = 60,
    ) -> tuple[int, list[Any]]:
        """Bulk index product records into ElasticSearch."""
        actions = (
            {
                "_index": self.index_name,
                "_id": record.get("asin"),
                "_source": record,
            }
            for record in records
        )
        return helpers.bulk(
            self.client,
            actions,
            chunk_size=chunk_size,
            request_timeout=request_timeout,
        )

    def search(self, query: str, size: int = 10) -> list[dict[str, Any]]:
        """Search products by title and return hit sources with scores."""
        body = self._build_search_body(query=query, size=size)
        response = self.client.search(index=self.index_name, body=body)

        results: list[dict[str, Any]] = []
        for hit in response["hits"]["hits"]:
            source = hit.get("_source", {})
            source["_score"] = hit.get("_score")
            results.append(source)
        return results

    def filtered_search(
        self,
        query: str = "",
        size: int = 10,
        category_id: int | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_stars: float | None = None,
        min_reviews: int | None = None,
        best_seller_only: bool = False,
    ) -> list[dict[str, Any]]:
        """Search products with optional product and category filters."""
        body = self._build_search_body(
            query=query,
            size=size,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            min_stars=min_stars,
            min_reviews=min_reviews,
            best_seller_only=best_seller_only,
        )
        response = self.client.search(index=self.index_name, body=body)

        results: list[dict[str, Any]] = []
        for hit in response["hits"]["hits"]:
            source = hit.get("_source", {})
            source["_score"] = hit.get("_score")
            results.append(source)
        return results

    def _build_search_body(
        self,
        query: str = "",
        size: int = 10,
        category_id: int | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_stars: float | None = None,
        min_reviews: int | None = None,
        best_seller_only: bool = False,
    ) -> dict[str, Any]:
        """Build an ElasticSearch query with text search and structured filters."""
        filters: list[dict[str, Any]] = []

        if category_id is not None:
            filters.append({"term": {"category_id": category_id}})

        price_range: dict[str, float] = {}
        if min_price is not None:
            price_range["gte"] = min_price
        if max_price is not None:
            price_range["lte"] = max_price
        if price_range:
            filters.append({"range": {"price": price_range}})

        if min_stars is not None:
            filters.append({"range": {"stars": {"gte": min_stars}}})

        if min_reviews is not None:
            filters.append({"range": {"reviews": {"gte": min_reviews}}})

        if best_seller_only:
            filters.append({"term": {"isBestSeller": True}})

        query = query.strip()
        if query:
            must_clause: dict[str, Any] = {
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "asin"],
                    "fuzziness": "AUTO",
                }
            }
        else:
            must_clause = {"match_all": {}}

        return {
            "query": {
                "bool": {
                    "must": must_clause,
                    "filter": filters,
                }
            },
            "size": size,
        }
