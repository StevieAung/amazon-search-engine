# Amazon Search Engine

A Python and ElasticSearch project for building a simple Amazon product search
engine. The project loads product data from CSV, cleans it with pandas, indexes
products into ElasticSearch, and lets you test searches from a Jupyter notebook.

## Project Structure

```text
amazon-search-engine/
├── data/
│   ├── README.md
│   ├── amazon_products.csv        # local only, ignored by Git
│   └── amazon_categories.csv      # local only, ignored by Git
├── notebooks/
│   └── search_engine.ipynb
├── src/
│   ├── data_preprocessing.py
│   ├── __init__.py
│   ├── search_engine.py
│   └── utils.py
├── app.py
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

## Requirements

- Python 3.10+
- Docker Desktop
- The Amazon products CSV placed at `data/amazon_products.csv`

Large CSV files are ignored by Git so the repository stays small and easy to
share.

## Dataset

Download the Amazon products dataset from Kaggle:

```text
https://www.kaggle.com/datasets/asaniczka/amazon-products-dataset-2023-1-4m-products
```

Place the CSV files in the local `data/` folder:

```text
data/amazon_products.csv
data/amazon_categories.csv
```

These CSV files are intentionally ignored by Git because the product dataset is
large.

## Where to Run Commands

Run all commands from the project root folder:

```text
amazon-search-engine/
```

Python commands should be run with the virtual environment activated:

- `python -m pip install ...`
- `python -m ipykernel ...`
- `jupyter notebook`
- `streamlit run app.py`

Docker commands should be run from the project root, but they do not need the
virtual environment:

- `docker compose up -d`
- `docker compose ps`
- `docker compose down`

## Setup

1. Create a virtual environment:

macOS Terminal:

```bash
python3 -m venv venv
```

Windows PowerShell:

```powershell
py -m venv venv
```

2. Activate the virtual environment:

macOS Terminal:

```bash
source venv/bin/activate
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the project terminal and try
again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

3. Install Python dependencies:

macOS Terminal:

```bash
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m pip install -r requirements.txt
```

4. Register the virtual environment as a Jupyter kernel:

macOS Terminal:

```bash
python -m pip install ipykernel
python -m ipykernel install --user --name amazon-search-engine --display-name "Amazon Search Engine"
```

Windows PowerShell:

```powershell
python -m pip install ipykernel
python -m ipykernel install --user --name amazon-search-engine --display-name "Amazon Search Engine"
```

## Start ElasticSearch

This project uses `docker-compose.yml` as the shared team setup.
Run these Docker commands from the project root folder where
`docker-compose.yml` is located. They are the same on macOS Terminal and
Windows PowerShell.

1. Optional: if port `9200` is already used by another ElasticSearch container,
   stop that container first in Docker Desktop or run:

```bash
docker stop es-local-dev
```

2. Start ElasticSearch:

```bash
docker compose up -d
```

3. Check that the server is running:

macOS Terminal:

```bash
curl http://localhost:9200
```

Windows PowerShell:

```powershell
curl.exe http://localhost:9200
```

You should see a JSON response from ElasticSearch.

4. Optional: check the container status:

```bash
docker compose ps
```

5. Optional: stop the project ElasticSearch server when finished:

```bash
docker compose down
```

## Run the Search Notebook

Run this command from the project root with the virtual environment activated.

1. Start Jupyter:

macOS Terminal:

```bash
jupyter notebook
```

Windows PowerShell:

```powershell
jupyter notebook
```

2. Open:

```text
notebooks/search_engine.ipynb
```

3. Select the project kernel in Jupyter:

```text
Kernel -> Change Kernel -> Amazon Search Engine
```

4. Run the notebook cells from top to bottom.

The notebook will:

- Load `data/amazon_products.csv`.
- Clean the product data.
- Connect to ElasticSearch at `http://localhost:9200`.
- Create the `amazon_products` index.
- Index the full dataset in batches.
- Run example product searches.

Full indexing can take several minutes. To do a quick test first, set
`LIMIT_ROWS = 10_000` in the notebook before running the indexing cell.

## Run the Search UI

1. Make sure ElasticSearch is running from the project root. The virtual
   environment is not required for Docker commands:

```bash
docker compose up -d
```

2. Start the Streamlit app from the project root with the virtual environment
   activated:

macOS Terminal:

```bash
streamlit run app.py
```

Windows PowerShell:

```powershell
streamlit run app.py
```

3. Open the local URL shown in the terminal.

4. Make sure the `amazon_products` index has already been created from the
   notebook indexing workflow.

5. Search from the main search box.

6. Optional: use the filters below the search box to narrow results by category, price range,
   minimum rating, minimum review count, or best-seller status.

If you already built the full index from the notebook, you can search
immediately in the UI without indexing again.

## Collaboration Notes

- Commit source code, notebooks, docs, and configuration files.
- Do not commit large CSV files from `data/`.
- Each collaborator should place their own copy of `amazon_products.csv` inside
  the local `data/` folder.
- Use `docker-compose.yml` as the official project server setup so everyone runs
  the same ElasticSearch version and port.
