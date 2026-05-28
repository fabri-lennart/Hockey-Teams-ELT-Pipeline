# Hockey Teams ELT Pipeline

A serverless **ELT data pipeline** on Google Cloud Platform that scrapes data from a paginated website, lands the raw data in Cloud Storage, and loads it into BigQuery for analysis. The pipeline is fully containerized with Docker and runs serverless on Cloud Run.

This project demonstrates a real-world data engineering pattern: extract from a source, load raw data into a data lake (GCS), then transform inside the warehouse (BigQuery).

---

## Architecture

![Architecture diagram](image/architecture.png)

```
Source website  -->  Docker container  -->  Cloud Storage  -->  BigQuery  -->  SQL analysis
  (HTML table)       (Playwright +          (raw CSV /          (hockey.raw_teams)
                      Python scraper)        bronze layer)
```

| Stage | Tool | Role |
|-------|------|------|
| Extract | Playwright + Python | Scrapes the hockey teams table from the source site |
| Load | Google Cloud Storage | Stores the raw CSV (bronze layer) |
| Transform / Analyze | BigQuery | Loads the CSV into a table, ready for SQL queries |
| Containerization | Docker | Packages the pipeline for reproducible runs |
| Orchestration | Cloud Run + Cloud Scheduler | Runs the container serverless on a schedule |

---

## ELT vs ETL

This pipeline follows the ELT pattern (Extract, Load, Transform) rather than classic ETL:

- Extract: the scraper pulls raw HTML data
- Load: the raw CSV goes straight into GCS and BigQuery, untouched
- Transform: transformations happen inside BigQuery using SQL

ELT is the modern standard for cloud data warehouses because compute is cheap and the warehouse handles heavy transformations far more efficiently than a separate processing step.

---

## Tech stack

- Python 3.11
- Playwright for headless browser scraping
- pandas for data shaping
- google-cloud-storage and google-cloud-bigquery
- Docker for containerization
- uv for dependency management
- Cloud Run Jobs and Cloud Scheduler for serverless scheduling

---

## Project structure

```
cloud_pipeline/
├── main.py            # the pipeline: scrape -> GCS -> BigQuery
├── dockerfile         # container definition
├── pyproject.toml     # project dependencies
├── uv.lock            # locked dependency versions
├── image/
│   └── architecture.png
├── credentials.json   # service account key (gitignored, never commit)
└── README.md
```

---

## Prerequisites

1. A GCP project with billing enabled
2. A GCS bucket (e.g. `hockey_teams`)
3. A BigQuery dataset (e.g. `hockey`) in the same region as the bucket
4. A service account with these roles:
   - Storage Object Admin
   - BigQuery Data Editor
   - BigQuery Job User
5. The service account key downloaded as `credentials.json`
6. Docker Desktop installed and running

---

## Setup

Install dependencies and lock versions:

```bash
uv sync
```

Build the Docker image:

```bash
docker build -t cloud-pipeline .
```

---

## Running locally

The pipeline authenticates to GCP via the `credentials.json` key, mounted into the container at runtime:

```bash
docker run --rm \
  -v ${PWD}/credentials.json:/app/credentials.json \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json \
  cloud-pipeline
```

What each flag does:

- `--rm` removes the container after it finishes
- `-v` mounts the local credentials file into the container
- `-e GOOGLE_APPLICATION_CREDENTIALS` tells the Google client libraries where to find the key

Expected output:

```
Scraping...
25 teams extracted
Uploading to GCS...
Uploaded CSV to gs://hockey_teams/hockey_teams.csv
Loading to BigQuery...
Loaded data into python-pipeline-cicd.hockey.raw_teams
Pipeline complete.
```

