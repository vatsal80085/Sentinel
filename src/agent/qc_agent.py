"""
QC Agent - sends flagged issues to a free LLM on OpenRouter and saves the
plain-English explanation it returns.

Uses OpenRouter's "openrouter/free" router, which automatically picks
whichever free model is currently available - avoids hardcoding specific
model names that rotate or get retired.
"""

import json
import os
import time
from collections import defaultdict
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"

SYSTEM_PROMPT = """You are a data quality analyst. You will be given a list of
flagged data issues, grouped and sampled by type. Explain the likely root
cause for each group in plain English, and write a short report a human
analyst could act on. Do not invent facts not present in the input."""


def build_prompt_text(flags, sample_per_type=5):
    """Group flags by issue type, keep only a few examples per type."""
    grouped = defaultdict(list)
    for flag in flags:
        issue_type = flag['issue'].split('(')[0].split(':')[0].strip()
        grouped[issue_type].append(flag)

    lines = []
    for issue_type, group in grouped.items():
        lines.append(f"\n{issue_type} — {len(group)} total flagged rows")
        for flag in group[:sample_per_type]:
            lines.append(f"  Row {flag['row']}, column {flag.get('column')}: {flag['issue']}")
    return "\n".join(lines)


def call_openrouter(prompt_text, max_retries=3):
    for attempt in range(max_retries):
        response = requests.post(
            url=OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY')}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt_text},
                ],
            },
        )
        data = response.json()

        if "choices" in data:
            return data["choices"][0]["message"]["content"]

        error = data.get("error", {})
        wait_time = error.get("metadata", {}).get("retry_after_seconds", 3)
        print(f"[agent] Attempt {attempt + 1} failed: {error.get('message')}. Waiting {wait_time}s...")
        time.sleep(wait_time)

    raise RuntimeError("OpenRouter failed after retries — try again later or check your API key")


def generate_qc_report():
    with open("data/processed/flagged_issues.json") as f:
        flags = json.load(f)

    prompt_text = build_prompt_text(flags)
    report_text = call_openrouter(prompt_text)

    with open("data/processed/qc_report.md", "w") as f:
        f.write(report_text)

    print("[agent] Wrote qc_report.md")
    return report_text


if __name__ == "__main__":
    print(generate_qc_report())