import pandas as pd
import requests
import uuid
import datetime
from soda.scan import Scan
from openlineage.client import OpenLineageClient
from openlineage.client.run import RunEvent, RunState, Run, Job
from openlineage.client.dataset import Dataset as OLDataset

# API URL (Docker service name)
API_URL = "http://api:5000"

# Dataset path
DATASET_PATH = "/data/openfoodfacts_sample.csv"

# Global Run ID for the pipeline
RUN_ID = str(uuid.uuid4())

client = OpenLineageClient(url=API_URL)

def load_dataset():
    print("Loading dataset...")
    df = pd.read_csv(DATASET_PATH)
    print("Dataset loaded successfully")
    return df

def extract_schema(df):
    print("Extracting schema...")
    schema = []
    for col in df.columns:
        schema.append({
            "name": col,
            "type": str(df[col].dtype)
        })
    return schema

def compute_statistics(df):
    print("Computing column statistics...")
    stats = {}
    for col in df.columns:
        stats[col] = {
            "null_fraction": float(df[col].isnull().mean()),
            "distinct_count": int(df[col].nunique())
        }
    return stats

def run_data_quality_checks(df):
    print("Running Data Quality Checks using Soda Core...")

    scan = Scan()
    scan.set_scan_definition_name("openfoodfacts_scan")
    scan.set_data_source_name("pandas")
    scan.add_pandas_dataframe(dataset_name="openfoodfacts", pandas_df=df)
    scan.add_sodacl_yaml_file("dq_checks.yml")
    scan.execute()

    scan_results = scan.get_scan_results()
    
    dq_results = {}
    for check in scan_results.get("checks", []):
        rule_name = check.get("name")
        success = check.get("outcome") in ["pass", "warn"]
        observed = str(check.get("metrics", []))
        dq_results[rule_name] = {
            "success": success,
            "observed_value": observed
        }

    print("Data Quality Results:")
    print(dq_results)

    return dq_results

def register_dataset(schema):
    print("Registering dataset via API...")
    payload = {
        "name": "openfoodfacts",
        "uri": "file:///data/openfoodfacts_sample.csv",
        "description": "Open Food Facts dataset",
        "schema": schema
    }
    response = requests.post(f"{API_URL}/datasets", json=payload)
    if response.status_code == 201:
        dataset_id = response.json()["dataset_id"]
        print("Dataset registered successfully:", dataset_id)
        return dataset_id
    else:
        print("Failed to register dataset:", response.text)
        return None

def store_dq_results(dataset_id, dq_results):
    payload = {
        "dataset_id": dataset_id,
        "dq_results": dq_results
    }
    requests.post(f"{API_URL}/runs/{RUN_ID}/dq_results", json=payload)

def emit_lineage_event(state, dataset_name_in="openfoodfacts", dataset_name_out="processed_openfoodfacts"):
    print(f"Emitting OpenLineage event: {state}")
    
    event = RunEvent(
        eventType=state,
        eventTime=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        run=Run(runId=RUN_ID),
        job=Job(namespace="food_pipeline", name="openfoodfacts_ingestion"),
        inputs=[OLDataset(namespace="food_pipeline", name=dataset_name_in)],
        outputs=[OLDataset(namespace="food_pipeline", name=dataset_name_out)],
        producer="openlineage-python"
    )
    
    client.emit(event)

def main():
    emit_lineage_event(RunState.START)

    try:
        df = load_dataset()
        dq_results = run_data_quality_checks(df)
        schema = extract_schema(df)
        print("Schema:", schema)
        stats = compute_statistics(df)
        print("Column Statistics:", stats)

        dataset_id = register_dataset(schema)
        
        if dataset_id:
            store_dq_results(dataset_id, dq_results)
            emit_lineage_event(RunState.COMPLETE)
            print("Pipeline completed successfully")
        else:
            emit_lineage_event(RunState.FAIL)
            print("Pipeline failed during registration")
    except Exception as e:
        print(f"Pipeline failed: {e}")
        emit_lineage_event(RunState.FAIL)

if __name__ == "__main__":
    main()