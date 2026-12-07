# Radar de Compras Públicas

> **Status: in development (MVP)**

An end-to-end data engineering pipeline for Brazilian public procurement data. It ingests records from the Compras.gov.br open data API, organizes them into Bronze, Silver and Gold layers, validates their quality, stores them in Google Cloud Storage and exposes them for SQL analysis in BigQuery.

This is a portfolio project focused on practical data engineering concepts on Google Cloud Platform (GCP).

## Architecture

```
Compras.gov.br open data API (REST)
              |
              v
       Python pipeline
              |
              v
   Bronze (raw JSON, local)
              |
              v
   Silver (Parquet, local)
              |
              v
        Data quality
              |
              v
        Quality Gate
         /        \
    approved     rejected
        |            |
        v            v
  Gold (Parquet)   pipeline
        |          stops
        v
  Google Cloud Storage
        |
        v
  BigQuery external tables
        |
        v
    SQL analysis
```

Processing runs locally: the pipeline writes the Bronze, Silver and Gold files on the local machine and then uploads them to the cloud. Only storage and analysis happen on GCP.

| Service | Role |
|---|---|
| **Google Cloud Storage** | Data lake: holds the Bronze, Silver and Gold files |
| **BigQuery** | Analytics: runs SQL over the Parquet files in GCS through *external tables*, which query the files in place without loading them into BigQuery storage |

The pipeline runs as seven steps from `scripts/main.py`:

1. Extraction from the API (Bronze)
2. Transformation (Silver)
3. Data quality validation
4. Quality Gate
5. Gold layer generation
6. Upload of all layers to GCS
7. Refresh of the BigQuery external tables

### Execution ID

Every run gets a unique ID such as `execucao_20261206_152646_a53cadc7` (timestamp plus a random suffix). It names the run's folders in every layer and is stored in the Silver `id_execucao` column, so each record can be traced back to the run, the raw files and the API parameters that produced it.

## Data source

Data comes from the [Compras.gov.br Open Data API](https://dadosabertos.compras.gov.br/swagger-ui/index.html), using the procurement endpoint based on the PNCP (Law 14.133). Request parameters (publication date range, modality, page size) are defined in `scripts/config.py`.

## Data layers

| Layer | Format | Content |
|---|---|---|
| **Bronze** | JSON | Raw API responses, partitioned by `ano=/mes=/dia=/execucao_<timestamp>_<id>/`, plus a `metadados.json` file with the endpoint, parameters, start and end timestamps, and record and page counts of each run |
| **Silver** | Parquet | Cleaned and structured table: selected columns, snake_case names, typed publication date and the `id_execucao` column |
| **Gold** | Parquet | Three aggregated tables: by state (`uf`), by procurement modality and by month (`ano_mes`). Each has the number of procurements, total estimated value and total approved value |

### Silver data dictionary

| Column | Meaning |
|---|---|
| `numero_controle_pncp` | Procurement identifier (PNCP control number) |
| `orgao_razao_social` | Name of the responsible public agency |
| `objeto_compra` | Description of what is being procured |
| `modalidade` | Procurement modality |
| `uf` | State (federative unit) |
| `municipio` | City |
| `valor_total_estimado` | Estimated total value |
| `valor_total_homologado` | Approved (homologated) total value |
| `situacao_compra` | Procurement status |
| `data_publicacao` | Publication date |
| `id_execucao` | ID of the pipeline run that produced the record |

## Data quality

Eight validation rules run on the Silver layer. Each rule has a severity level:

| Rule | Severity |
|---|---|
| Missing identifier | ERRO |
| Duplicated identifier | ERRO |
| Invalid publication date | ERRO |
| Missing estimated value | ERRO |
| Negative estimated value | ERRO |
| Negative approved value | ERRO |
| Estimated value equal to zero | ALERTA |
| Missing approved value | INFO |

The **Quality Gate** stops the pipeline when any ERRO rule has at least one occurrence, so the Gold layer is never generated from data that failed validation. Bronze and Silver are written before this check. ALERTA and INFO results are reported but do not block the run.

Each record with an issue also gets an overall criticality (ERRO if any of its issues is an ERRO, otherwise ALERTA, otherwise INFO). Each run saves two reports in the `qualidade/` folder next to the Silver data: `resumo_qualidade.csv` (all rules) and `contratacoes_com_problemas.csv` (affected records).

Duplicates are checked within a single run only, not across runs.

**Example (run of 2026-12-06, sample of 30 records):** no critical errors, 1 warning occurrence and 7 informational occurrences, so the Quality Gate approved the run.

## SQL analysis

The queries in `sql/analises/` run on the Silver table in BigQuery:

| File | Analysis |
|---|---|
| `01_resumo_geral.sql` | Overall indicators (total procurements, unique IDs, estimated and approved values, suspended procurements) |
| `02_contratacoes_por_uf.sql` | Procurements and values by state, with percentage share |
| `03_contratacoes_por_orgao.sql` | Procurements and values by public agency |
| `04_contratacoes_por_situacao.sql` | Procurements and values by status |

## Tech stack

| Technology | Use |
|---|---|
| Python | Pipeline development |
| Requests | REST API consumption, with retries and exponential backoff (2 s, then 4 s) |
| Pandas | Transformation and aggregation |
| PyArrow | Parquet reading and writing |
| Google Cloud Storage | Storage of the three layers |
| BigQuery | External tables and SQL analysis |
| Git and GitHub | Version control |

## Project structure

```
.
├── requirements.txt
├── scripts/
│   ├── main.py                 # pipeline orchestration and Quality Gate
│   ├── config.py               # API parameters, limits, paths and bucket name
│   ├── extrair_dados.py        # API extraction (pagination, retries, logging)
│   ├── transformar_dados.py    # Bronze -> Silver
│   ├── validar_dados.py        # data quality rules and reports
│   ├── gerar_gold.py           # Silver -> Gold aggregations
│   ├── upload_gcs.py           # upload of the layers to GCS
│   ├── atualizar_bigquery.py   # refresh of BigQuery external tables
│   └── explorar_api.py         # exploratory script used to study the API
└── sql/
    └── analises/               # analytical queries
```

## How to run

### Prerequisites

- Python 3
- A GCP project with billing or a free trial enabled
- The [Google Cloud CLI](https://cloud.google.com/sdk/docs/install)

### Setup

```bash
git clone https://github.com/heitorsoares28/radar-compras-publicas.git
cd radar-compras-publicas

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

gcloud auth application-default login
```

No credentials are stored in the repository. Authentication uses Application Default Credentials, and the authenticated account needs permission to write to the GCS bucket and to edit tables in the BigQuery datasets.

### Configuration

The project ID, region and bucket name must match your own environment:

1. In `scripts/config.py`, set `BUCKET_GCS` to the name of your bucket (bucket names are global).
2. In `scripts/atualizar_bigquery.py`, set `PROJECT_ID` and `LOCALIZACAO` (the original uses `southamerica-east1`).
3. Create the bucket and two BigQuery datasets, `silver` and `gold`, in that same region.
4. Adjust the request parameters in `scripts/config.py` if needed.

### One-time BigQuery setup

Step 7 of the pipeline refreshes tables that already exist (it does not create them). On a brand-new environment, the first full run therefore uploads everything to GCS (steps 1 to 6) and then stops at step 7 because the tables are missing. That is expected. After it, create the four external tables pointing to that run's files:

```sql
CREATE EXTERNAL TABLE `<PROJECT_ID>.silver.contratacoes`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://<BUCKET>/silver/contratacoes/<RUN_ID>/contratacoes.parquet']
);

CREATE EXTERNAL TABLE `<PROJECT_ID>.gold.contratacoes_por_uf`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://<BUCKET>/gold/contratacoes/<RUN_ID>/contratacoes_por_uf.parquet']
);

CREATE EXTERNAL TABLE `<PROJECT_ID>.gold.contratacoes_por_modalidade`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://<BUCKET>/gold/contratacoes/<RUN_ID>/contratacoes_por_modalidade.parquet']
);

CREATE EXTERNAL TABLE `<PROJECT_ID>.gold.contratacoes_por_periodo`
OPTIONS (
  format = 'PARQUET',
  uris = ['gs://<BUCKET>/gold/contratacoes/<RUN_ID>/contratacoes_por_periodo.parquet']
);
```

`<RUN_ID>` is the execution folder name printed by the first run. From then on, every run repoints the tables to its own files.

### Run the pipeline

From the repository root:

```bash
python scripts/main.py
```

Then run the queries in `sql/analises/` in the BigQuery console. They reference the project `radar-compras-publicas`, so replace it with your own project ID.

### Cost notice

Google Cloud services may incur costs depending on storage usage, query processing and resource configuration. The current MVP uses a limited sample to keep cloud consumption low.

## Current scope and known limitations

- **Small sample by design.** During the MVP phase, extraction is limited to 3 pages of 10 records (up to 30 records) per run, to test the pipeline while keeping cloud usage low. This does not represent the full data available in the API.
- **External tables show only the latest run.** Each run repoints the BigQuery tables to that run's files. Earlier runs stay in GCS but are no longer queryable from these tables. A wildcard URI plus a filter on `id_execucao` would keep the history.
- **No deduplication across runs.** Duplicates are only checked inside one run.
- **Analytical queries use the Silver table.** The Gold tables are created and registered in BigQuery, but the current SQL files query Silver.
- **Tables are not created automatically.** See the one-time BigQuery setup above.
- **Configuration is partly hardcoded.** Project ID and region live in `atualizar_bigquery.py` instead of `config.py`.
- **No automated tests yet.**

## Roadmap

- Automated tests for the data quality rules (pytest)
- Create the BigQuery tables automatically when they do not exist
- Keep run history in BigQuery and move configuration to environment variables
- Incremental ingestion with deduplication across runs
- Scale tests with progressively larger volumes, with documented results
- Dashboard for the main indicators
- Later, and one at a time: orchestration, dbt, CI with GitHub Actions and Terraform

## Author

**Heitor Santa Rosa Soares Pinto**, Computer Engineer focused on Data Engineering.

[GitHub](https://github.com/heitorsoares28) | [LinkedIn](https://linkedin.com/in/heitorsoares28)