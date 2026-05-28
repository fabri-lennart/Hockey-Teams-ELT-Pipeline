import io
import pandas as pd
from playwright.sync_api import sync_playwright
from google.cloud import storage
from google.cloud import bigquery

PROJECT = "python-pipeline-cicd"
BUCKET = "hockey_teams"
DATASET = "hockey"
TABLE = "raw_teams"
FILENAME = "hockey_teams.csv"


def scrape_teams() -> list:
    # Launch a headless browser, scrape the hockey teams table
    teams = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://www.scrapethissite.com/pages/forms/")
        rows = page.query_selector_all("tr.team")
        for row in rows:
            teams.append({
                "name": row.query_selector("td.name").inner_text().strip(),
                "year": row.query_selector("td.year").inner_text().strip(),
                "wins": row.query_selector("td.wins").inner_text().strip(),
                "losses": row.query_selector("td.losses").inner_text().strip(),
                "ot_losses": row.query_selector("td.ot-losses").inner_text().strip(),
                "pct": row.query_selector("td.pct").inner_text().strip(),
                "gf": row.query_selector("td.gf").inner_text().strip(),
                "ga": row.query_selector("td.ga").inner_text().strip(),
                "diff": row.query_selector("td.diff").inner_text().strip(),
            })
        browser.close()
    return teams


def save_to_gcs(teams: list, bucket_name: str, filename: str) -> str:
    # Convert records to CSV in memory and upload to the bucket
    df = pd.DataFrame(teams)
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(filename)
    blob.upload_from_string(csv_buffer.getvalue(), content_type="text/csv")
    uri = f"gs://{bucket_name}/{filename}"
    print(f"Uploaded CSV to {uri}")
    return uri


def load_to_bigquery(gcs_uri: str) -> None:
    # Load the CSV from GCS into a BigQuery table, overwriting on each run
    client = bigquery.Client()
    table_ref = f"{PROJECT}.{DATASET}.{TABLE}"
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_uri(gcs_uri, table_ref, job_config=job_config)
    job.result()
    print(f"Loaded data into {table_ref}")


if __name__ == "__main__":
    print("Scraping...")
    teams = scrape_teams()
    print(f"{len(teams)} teams extracted")

    print("Uploading to GCS...")
    uri = save_to_gcs(teams, BUCKET, FILENAME)

    print("Loading to BigQuery...")
    load_to_bigquery(uri)

    print("Pipeline complete.")
