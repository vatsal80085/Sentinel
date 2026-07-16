"""
Anomaly injector - deliberately breaks known rows, and remembers exactly
what it broke (ground truth), so benchmark.py can check what validate.py catches.
"""

import json
import random
import pandas as pd

random.seed(42)


def inject_anomalies(df, num_rows_to_break=50):
    dirty_df = df.copy()
    ground_truth = []
    all_indexes = list(dirty_df.index)

    # Break 1: negative Billing Amount
    for index in random.sample(all_indexes, num_rows_to_break):
        original_value = dirty_df.at[index, 'Billing Amount']
        dirty_df.at[index, 'Billing Amount'] = -abs(original_value)
        ground_truth.append({"row": index, "column": "Billing Amount", "issue": "negative value (injected)"})

    # Break 2: invalid Age
    for index in random.sample(all_indexes, num_rows_to_break):
        dirty_df.at[index, 'Age'] = -5
        ground_truth.append({"row": index, "column": "Age", "issue": "invalid age (injected)"})

    # Break 3: invalid Gender
    for index in random.sample(all_indexes, num_rows_to_break):
        dirty_df.at[index, 'Gender'] = "unknown"
        ground_truth.append({"row": index, "column": "Gender", "issue": "invalid gender (injected)"})

    # Break 4: invalid Blood Type
    for index in random.sample(all_indexes, num_rows_to_break):
        dirty_df.at[index, 'Blood Type'] = "Z+"
        ground_truth.append({"row": index, "column": "Blood Type", "issue": "invalid blood type (injected)"})

    # Break 5: Discharge Date before Admission Date
    for index in random.sample(all_indexes, num_rows_to_break):
        dirty_df.at[index, 'Discharge Date'] = dirty_df.at[index, 'Date of Admission']
        ground_truth.append({"row": index, "column": "Discharge Date", "issue": "discharge before admission (injected)"})

    # Break 6: duplicate rows
    rows_to_duplicate = random.sample(all_indexes, num_rows_to_break)
    duplicated_rows = dirty_df.loc[rows_to_duplicate]
    dirty_df = pd.concat([dirty_df, duplicated_rows], ignore_index=True)
    new_indexes = list(dirty_df.index)[-num_rows_to_break:]
    for index in new_indexes:
        ground_truth.append({"row": index, "column": None, "issue": "duplicate row (injected)"})

    print(f"[injection] Injected {len(ground_truth)} known issues across {len(dirty_df)} rows")
    return dirty_df, ground_truth


if __name__ == "__main__":
    df = pd.read_csv("data/raw/healthcare_clean.csv")
    dirty_df, ground_truth = inject_anomalies(df)
    dirty_df.to_csv("data/processed/dirty.csv", index=False)
    with open("data/processed/ground_truth.json", "w") as f:
        json.dump(ground_truth, f, indent=2)
    print("[injection] Wrote dirty.csv and ground_truth.json")