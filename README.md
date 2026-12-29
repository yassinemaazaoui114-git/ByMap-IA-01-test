# Small multilingual moderation service (ByMap test IA-01)

A small Python API that reads a short post in French, Arabic script (Arabic or Derja) or Arabizi and answers `acceptable`,
`insulting`, `scam` or `spam`. When it is not sure, it asks for a human. A second part finds reused images.

**Report: [docs/REPORT.md](docs/REPORT.md)** (choices, results, 10 errors, limits, use of AI).

| Result on the 81 test texts | |
|---|---|
| Macro F1 | 0.76 (Arabic script 0.76, Arabizi 0.72, French 0.81) |
| Macro F1 over 20 other random splits | average 0.81, from 0.73 to 0.92 |
| Acceptable posts given a wrong label | 9 of 35 (26 %); 4 of them without a human check, 3 in Arabizi |
| Harmful posts published without a human check | 0 of 46 (average over the 20 splits: 4 %) |
| Posts sent to a human | 36 % |

## Install

Python 3.12. Windows PowerShell, in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Linux or macOS, the second line is `source .venv/bin/activate`. No key or password is needed, so there is no `.env`.
The first start downloads the embedding model `multilingual-e5-small` (490 MB, MIT licence) from Hugging Face.

## Start the API

```powershell
uvicorn app.main:app
```

Open http://127.0.0.1:8000/docs and try `POST /moderate/text`, or in another PowerShell window:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/moderate/text -Method Post -ContentType "application/json" -Body '{"text": "Votre colis est bloque. Payez 3 DT de frais ici : https://example.com/colis"}'
```

```json
{"label": "scam", "score": 0.95, "decided_by": "rules",
 "reason": "asks to send money because of a prize, a blocked item, a fee or an advance", "needs_review": false}
```

With Docker instead of Python (the build downloads the model, the image takes 1.7 GB):

```powershell
docker build -t bymap-moderation .
docker run --rm -p 8000:8000 bymap-moderation
```

`decided_by` is `rules`, `model` or `human_review`. With `human_review`, `label` is only the best guess of the model.

## Get the numbers of the report

| Command | What it prints |
|---|---|
| `python -m pytest` | The tests |
| `python tools/breakdown.py` | Number of texts by label and script |
| `python evaluation/compare_models.py` | Five models compared (training part only). A few minutes, and one more download of 480 MB |
| `python evaluation/choose_limit.py` | The table used to choose the confidence limit (training part only) |
| `python evaluation/evaluate_text.py` | F1, false positives, confusion matrix, 20 other splits; writes `evaluation/errors.csv` |
| `python evaluation/evaluate_text.py first-model` | The same numbers for the first model (TF-IDF) |
| `python evaluation/evaluate_images.py` | Distances between images, and why the limit is 10 |
| `python evaluation/measure_time.py` | Response time (changes with the computer) |

The seed is fixed (42), so the text and image numbers are the same at each run.

## Folders

- `app/`: cleaning, rules, model, cascade, API, image hashes
- `data/dataset.csv`: 268 labelled texts. Sources and licences: [data/SOURCES.md](data/SOURCES.md)
- `docs/ANNOTATION-GUIDE.md`: the rules for the 4 labels
- `evaluation/`, `tests/`
- `tools/`: labelling page, joining of the texts, drawing of the images
- `Dockerfile`: the same API in a container
