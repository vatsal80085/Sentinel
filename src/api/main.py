"""
API layer - wraps validate() and the QC agent behind one REST endpoint.
"""

import io
import os
import requests
import pandas as pd
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse

from src.validation.validate import validate
from src.agent.qc_agent import build_prompt_text, SYSTEM_PROMPT, OPENROUTER_URL, MODEL

app = FastAPI(title="Sentinel - Data Quality Pipeline")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))
    flags = validate(df)

    report_text = "No issues found."
    if flags:
        prompt_text = build_prompt_text(flags)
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
        report_text = data["choices"][0]["message"]["content"]

    return JSONResponse({
        "row_count": len(df),
        "flagged_count": len(flags),
        "flags": flags,
        "qc_report": report_text,
    })