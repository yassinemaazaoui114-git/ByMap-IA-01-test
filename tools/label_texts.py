"""Label texts by clicking, in the browser.

    python tools/label_texts.py data/tricky_texts.csv
"""
import sys
import webbrowser
from pathlib import Path
from typing import Literal

import pandas as pd
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

PAGE = Path(__file__).parent / "label_page.html"
csv_file = "data/tricky_texts.csv"

app = FastAPI()


class Answer(BaseModel):
    id: str
    label: Literal["scam", "insulting", "spam", "acceptable"]


def read_texts():
    return pd.read_csv(csv_file, dtype=str, keep_default_na=False)


@app.get("/")
def page():
    return FileResponse(PAGE)


@app.get("/texts")
def texts():
    return read_texts().to_dict(orient="records")


@app.post("/label")
def save_label(answer: Answer):
    table = read_texts()
    table.loc[table["id"] == answer.id, "label"] = answer.label
    table.to_csv(csv_file, index=False, encoding="utf-8")
    return {"saved": True}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    webbrowser.open("http://127.0.0.1:8010")
    uvicorn.run(app, host="127.0.0.1", port=8010, log_level="warning")
