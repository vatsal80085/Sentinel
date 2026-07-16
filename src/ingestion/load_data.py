"""
Ingestion layer - just reads the raw CSV, no transformation.
"""

import pandas as pd

def load_raw_dataset(path):
    df = pd.read_csv(path)
    print(f"[ingestion] Loaded {len(df)} rows, {len(df.columns)} columns")
    return df


if __name__ == "__main__":
    df = load_raw_dataset("data/raw/healthcare_dataset.csv")
    print(df.head())