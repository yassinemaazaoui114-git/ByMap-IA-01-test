"""Label texts by clicking, in the browser.

    python tools/label_texts.py
"""
import sys
import webbrowser
from pathlib import Path
from typing import Literal

import pandas as pd
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

PAGE = Path(__file__).parent / "label_page.html"
csv_file = "data/dataset.csv"

app = FastAPI()


class Answer(BaseModel):
    id: str
    label: Literal["scam", "insulting", "spam", "acceptable"]


class Correction(BaseModel):
    id: str
    text: str = Field(min_length=1, pattern=r"\S")


def read_texts():
    return pd.read_csv(csv_file, dtype=str, keep_default_na=False)


def change(text_id, column, value):
    table = read_texts()
    table.loc[table["id"] == text_id, column] = value
    table.to_csv(csv_file, index=False, encoding="utf-8")
    return {"saved": True}


@app.get("/")
def page():
    return FileResponse(PAGE)


@app.get("/texts")
def texts():
    # The writer (source) is not sent, so it cannot influence the label
    return read_texts()[["id", "text", "label"]].to_dict(orient="records")


@app.post("/label")
def save_label(answer: Answer):
    return change(answer.id, "label", answer.label)


@app.post("/text")
def save_text(correction: Correction):
    return change(correction.id, "text", " ".join(correction.text.split()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    webbrowser.open("http://127.0.0.1:8010")
    uvicorn.run(app, host="127.0.0.1", port=8010, log_level="warning")
