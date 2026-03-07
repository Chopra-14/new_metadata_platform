import pandas as pd
import requests

# API URL (Docker service name)
API_URL = "http://api:5000"

# Dataset path
DATASET_PATH = "/data/openfoodfacts_sample.csv"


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

    print("Running Data Quality Checks...")

    dq_results = {}

    dq_results["row_count_check"] = len(df) > 0
    dq_results["product_name_not_null"] = df["product_name"].isnull().sum() == 0
    dq_results["brand_not_null"] = df["brand"].isnull().sum() == 0
    dq_results["energy_positive"] = df["energy_100g"].min() >= 0
    dq_results["duplicate_products"] = df["product_name"].duplicated().sum() == 0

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

    response = requests.post(
        f"{API_URL}/datasets",
        json=payload
    )

    if response.status_code == 201:
        dataset_id = response.json()["dataset_id"]
        print("Dataset registered successfully:", dataset_id)
        return dataset_id
    else:
        print("Failed to register dataset:", response.text)
        return None


def emit_lineage_event(event_type):

    print(f"Emitting OpenLineage event: {event_type}")

    event = {
        "eventType": event_type,
        "job": {
            "namespace": "food_pipeline",
            "name": "openfoodfacts_ingestion"
        },
        "inputs": [
            {"name": "openfoodfacts"}
        ],
        "outputs": [
            {"name": "processed_openfoodfacts"}
        ]
    }

    response = requests.post(
        f"{API_URL}/openlineage/events",
        json=event
    )

    print("Lineage API response:", response.text)


def main():

    emit_lineage_event("START")

    df = load_dataset()

    dq_results = run_data_quality_checks(df)

    schema = extract_schema(df)
    print("Schema:", schema)

    stats = compute_statistics(df)
    print("Column Statistics:", stats)

    dataset_id = register_dataset(schema)

    if dataset_id:
        emit_lineage_event("COMPLETE")
        print("Pipeline completed successfully")
    else:
        emit_lineage_event("FAIL")
        print("Pipeline failed")


if __name__ == "__main__":
    main()