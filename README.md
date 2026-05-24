# Amazon Product Search Engine

This is a simple assignment project that builds an Amazon product search engine with Python, pandas, ElasticSearch, and an optional Streamlit UI.

The main implementation is in one notebook:

```text
notebooks/search_engine.ipynb
```

The notebook includes all helper functions and the search engine class, so it can be submitted and explained by itself. The `app.py` UI uses the small reusable modules in `src/`.

## Project Files

```text
amazon-search-engine/
├── notebooks/
│   └── search_engine.ipynb
├── data/
│   ├── README.md
│   ├── amazon_products.csv      # add locally
│   └── amazon_categories.csv    # add locally
├── src/
│   ├── data_preprocessing.py
│   ├── search_engine.py
│   └── utils.py
├── app.py                       # optional Streamlit UI
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## What the Notebook Does

1. Loads the Amazon products CSV.
2. Cleans text, numeric, and boolean fields.
3. Creates an ElasticSearch index.
4. Indexes products in batches.
5. Runs example searches.
6. Measures query retrieval latency.
7. Prints top 10 results for manual Precision@10 evaluation.

## Dataset

Download the Amazon products dataset from Kaggle:

```text
https://www.kaggle.com/datasets/asaniczka/amazon-products-dataset-2023-1-4m-products
```

Place the files here:

```text
data/amazon_products.csv
data/amazon_categories.csv
```

The CSV files are ignored by Git because they are large.

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Optional: register the environment as a Jupyter kernel:

```bash
python -m ipykernel install --user --name amazon-search-engine --display-name "Amazon Search Engine"
```

## Start ElasticSearch

Run this from the project root:

```bash
docker compose up -d
```

Check that ElasticSearch is running:

```bash
curl http://localhost:9200
```

Stop ElasticSearch when finished:

```bash
docker compose down
```

## Run the Assignment Notebook

Start Jupyter:

```bash
jupyter notebook
```

Open:

```text
notebooks/search_engine.ipynb
```

Run the notebook from top to bottom.

For a quick test, set this value in the configuration cell:

```python
LIMIT_ROWS = 10_000
```

For the full assignment run, use:

```python
LIMIT_ROWS = None
```

## Notebook Section Notes

- **Imports and setup:** loads required packages and finds the project folder.
- **Preprocessing helpers:** defines functions for cleaning and preparing CSV rows.
- **Search engine class:** defines indexing and search behavior for ElasticSearch.
- **Dataset check:** verifies the CSV exists and previews the data.
- **Indexing:** creates the index and uploads products in batches.
- **Validation searches:** confirms that product search works.
- **Latency evaluation:** reports mean and p95 query time.
- **Precision@10 evaluation:** prints top results so relevance can be judged manually.

## Run the Search UI

After the notebook has indexed products into ElasticSearch, run the Streamlit UI:

```bash
streamlit run app.py
```

The UI lets you:

- search products by keyword
- filter by category, rating, reviews, best seller status, and price
- view results in a three-column card layout
- see price, stars, reviews, score, category, URL, and ASIN for each result
