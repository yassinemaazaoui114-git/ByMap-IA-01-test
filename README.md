# Multilingual Moderation Service

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)

A small Python service that reads a short post in **French**, **Arabic script** (Arabic or Derja) or **Arabizi** and classifies it
as `acceptable`, `insulting`, `scam` or `spam`. When it is not sure, it asks for a human. A second component detects reused images.

Selection test IA-01 for ByMap, final-year internship 2027.

**[Read the report](docs/REPORT.md)** ·
[Annotation guide](docs/ANNOTATION-GUIDE.md) ·
[Data sources and licences](data/SOURCES.md)

## How it works

```mermaid
flowchart LR
    A["Post"] --> B{"1. Rules<br/>clear scam or spam?"}
    B -- "yes" --> R["Automatic decision"]
    B -- "no" --> C{"2. Model<br/>confidence of 0.70 or more?"}
    C -- "yes" --> R
    C -- "no" --> H["3. Human review"]
```

1. **Rules** catch the clear cases, such as a request to pay a fee for a blocked parcel. A price with a phone number never triggers a
   rule, because honest shops write that every day.
2. **Model**: multilingual embeddings (`multilingual-e5-small`), then logistic regression.
3. **Human review** when the confidence is under 0.70, or when a short link hides where it goes.

## Results

Measured on 81 test texts that were not used for training (seed 42):

| | All | Arabic script | Arabizi | French |
|---|---|---|---|---|
| Macro F1 | **0.76** | 0.76 | 0.72 | 0.81 |
| Acceptable posts given a wrong label | 9 of 35 | 2 of 12 | 5 of 11 | 2 of 12 |
| ...without a human check | 4 of 35 | 1 of 12 | 3 of 11 | 0 of 12 |
| Harmful posts published without a human check | **0 of 46** | 0 of 15 | 0 of 16 | 0 of 15 |
| Posts sent to a human | 36 % | 30 % | 52 % | 26 % |

- **Over 20 other random splits**, macro F1 is 0.81 on average (0.73 to 0.92), and 4 % of harmful posts are published without a human check.
- **Known weak point:** honest posts in Arabizi are stopped too often.
- **Data:** 70 % of the 268 texts are written by AI, so results on real posts may be lower.

The [report](docs/REPORT.md) explains the choices, 10 typical errors and the limits.

## Quick start

### With Python 3.12

Windows PowerShell, in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app
```

On Linux or macOS, the second line is `source .venv/bin/activate`. The first start downloads the embedding model (490 MB) from
Hugging Face. No key or password is needed, so there is no `.env` file.

### With Docker

```powershell
docker build -t bymap-moderation .
docker run --rm -p 8000:8000 bymap-moderation
```

The build downloads the model. The image takes 1.7 GB.

## Use the API

Open the interactive page at http://127.0.0.1:8000/docs, or send a request from another PowerShell window:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/moderate/text -Method Post -ContentType "application/json" -Body '{"text": "Votre colis est bloque. Payez 3 DT de frais ici : https://example.com/colis"}'
```

`POST /moderate/text` answers:

```json
{
  "label": "scam",
  "score": 0.95,
  "decided_by": "rules",
  "reason": "asks to send money because of a prize, a blocked item, a fee or an advance",
  "needs_review": false
}
```

| Field | Meaning |
|---|---|
| `label` | `acceptable`, `insulting`, `scam` or `spam`. With `human_review`, it is only the best guess of the model |
| `score` | Confidence from 0 to 1. For a rule it is always 0.95, a value chosen by hand |
| `decided_by` | `rules`, `model` or `human_review` |
| `reason` | A short explanation |
| `needs_review` | `true` when a human must decide |

An empty text, or one of more than 2000 characters, is refused with the code 422.

## Reproduce the numbers

Run these in the project folder, with the environment turned on:

| Command | What it gives |
|---|---|
| `python -m pytest` | The 30 tests |
| `python tools/breakdown.py` | Number of texts by label and script |
| `python evaluation/evaluate_text.py` | F1, false positives, confusion matrix, 20 other splits; writes `evaluation/errors.csv` |
| `python evaluation/evaluate_text.py first-model` | The same numbers for the first model (TF-IDF) |
| `python evaluation/compare_models.py` | Five models compared, on the training part only. Downloads one more model (480 MB) |
| `python evaluation/choose_limit.py` | The table used to choose the confidence limit, on the training part only |
| `python evaluation/evaluate_images.py` | Reused images: share found for each kind of copy, and why the limit is 10 |
| `python evaluation/measure_time.py` | Response time |

The seed is fixed, so the text and image numbers are the same at each run. The response time changes with the computer.

## Project structure

```text
app/          the service: cleaning, rules, model, cascade, API, image hashes
data/         the 268 labelled texts, the raw texts, the images, the sources
docs/         the report, the annotation guide, the prompt used for the ChatGPT texts
evaluation/   the scripts that measure the results
tests/        the automatic tests
tools/        the labelling page and the scripts that build the dataset and the images
Dockerfile    the same API in a container
```

## Use of AI

AI assistants wrote almost all of the code and 187 of the texts. Claude labelled the texts with my annotation guide and I checked the
difficult cases. The details are in
[section 9 of the report](docs/REPORT.md#9-use-of-ai).

## Licences

Public texts: CTAB (CC BY 4.0), TunisianSentimentAnalysis (Apache-2.0) and ToxiFrench (MIT). Embedding model:
`intfloat/multilingual-e5-small` (MIT). Full citations are in [data/SOURCES.md](data/SOURCES.md).
