"""
Benchmark - compares validate.py's flags against inject_anomalies.py's ground
truth to compute precision/recall.
"""

import json


def get_flagged_rows(flags_list):
    rows = set()
    for flag in flags_list:
        rows.add(flag['row'])
    return rows


def benchmark():
    with open("data/processed/ground_truth.json") as f:
        ground_truth = json.load(f)
    with open("data/processed/flagged_issues.json") as f:
        flagged = json.load(f)

    injected_rows = get_flagged_rows(ground_truth)
    flagged_rows = get_flagged_rows(flagged)

    true_positives = injected_rows & flagged_rows
    false_negatives = injected_rows - flagged_rows
    false_positives = flagged_rows - injected_rows

    precision = len(true_positives) / len(flagged_rows) if flagged_rows else 0
    recall = len(true_positives) / len(injected_rows) if injected_rows else 0

    print(f"Injected rows: {len(injected_rows)}")
    print(f"Flagged rows: {len(flagged_rows)}")
    print(f"True positives: {len(true_positives)}")
    print(f"False negatives (missed): {len(false_negatives)}")
    print(f"False positives (over-flagged): {len(false_positives)}")
    print(f"Precision: {round(precision, 3)}")
    print(f"Recall: {round(recall, 3)}")

    report = {
        "injected_rows": len(injected_rows),
        "flagged_rows": len(flagged_rows),
        "true_positives": len(true_positives),
        "false_negatives": len(false_negatives),
        "false_positives": len(false_positives),
        "precision": round(precision, 3),
        "recall": round(recall, 3),
    }
    with open("data/processed/benchmark_report.json", "w") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    benchmark()