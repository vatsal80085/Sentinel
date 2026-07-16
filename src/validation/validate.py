"""
Validation engine - rules built from EDA findings on healthcare_clean.csv.
Every rule: loop through rows, check a condition, append a flag dict if it fails.
"""

import json
import pandas as pd

VALID_BLOOD_TYPES = ['B-', 'A+', 'A-', 'O+', 'AB+', 'AB-', 'B+', 'O-']


def validate(df):
    flags = []

    # Rule 1: Billing Amount must be >= 0
    for index, row in df.iterrows():
        if row['Billing Amount'] < 0:
            flags.append({
                "row": index,
                "column": "Billing Amount",
                "issue": f"negative value: {row['Billing Amount']}"
            })

    # Rule 2: Age must be between 0 and 120
    for index, row in df.iterrows():
        if row['Age'] < 0 or row['Age'] > 120:
            flags.append({
                "row": index,
                "column": "Age",
                "issue": f"Invalid Age: {row['Age']}"
            })

    # Rule 3: Duplicate rows
    dup_flags = df.duplicated(keep=False)
    for index, row in df.iterrows():
        if dup_flags[index]:
            flags.append({
                "row": index,
                "issue": f"Duplicate row found: {index}"
            })

    # Rule 4: Gender whitelist
    for index, row in df.iterrows():
        if row['Gender'] != 'Male' and row['Gender'] != 'Female':
            flags.append({
                "row": index,
                "column": "Gender",
                "issue": f"Invalid Gender: {row['Gender']}"
            })

    # Rule 5: Blood Type whitelist
    for index, row in df.iterrows():
        if row['Blood Type'] not in VALID_BLOOD_TYPES:
            flags.append({
                "row": index,
                "column": "Blood Type",
                "issue": f"Invalid Blood Type: {row['Blood Type']}"
            })

    # Rule 6: Discharge Date must not precede Date of Admission
    for index, row in df.iterrows():
        admit_date = pd.to_datetime(row['Date of Admission'])
        discharge_date = pd.to_datetime(row['Discharge Date'])
        if discharge_date < admit_date:
            flags.append({
                "row": index,
                "column": "Discharge Date",
                "issue": f"Discharge ({discharge_date}) before Admission ({admit_date})"
            })

    print(f"[validation] {len(flags)} issues flagged across {len(df)} rows")
    return flags


if __name__ == "__main__":
    df = pd.read_csv("data/processed/dirty.csv")
    flags = validate(df)
    with open("data/processed/flagged_issues.json", "w") as f:
        json.dump(flags, f, indent=2)
    print("[validation] Wrote flagged_issues.json")