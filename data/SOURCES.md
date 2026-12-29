# Where the texts come from

`data/dataset.csv` has a `source` column. The labels of the public datasets were not used: every text was labelled again
by Claude with `docs/ANNOTATION-GUIDE.md`, and the author checked the difficult cases.

| `source` | Origin | Licence | What we did |
|---|---|---|---|
| `CTAB` | Amara, Turki, Hadj Taieb, Ben Aouicha, Ellouze: *CTAB: Corpus of Tunisian Arabizi*, https://doi.org/10.5281/zenodo.4781769 | CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) | 31 comments picked by hand |
| `TunisianSentimentAnalysis` | https://huggingface.co/datasets/hedhoud12/TunisianSentimentAnalysis (also a part of `linagora/Tunisian_Derja_Dataset`) | Apache-2.0 (https://www.apache.org/licenses/LICENSE-2.0) | 30 comments picked by hand |
| `ToxiFrench` | Axel Delaval: *ToxiFrench*, https://huggingface.co/datasets/AxelDlv00/ToxiFrench, arXiv 2508.11281 | MIT, notice below | 20 comments picked by hand from the test file |
| `claude` | Invented by Claude (Anthropic) for this project | - | 92 texts |
| `gpt` | Invented by ChatGPT (OpenAI, free version, December 2026) with the prompt in `docs/GPT-PROMPT.md` | - | 95 texts |

How the public texts were picked: a random draw (seed 42) of short comments without links, @names or long numbers, then a
choice by hand that left out names of private people and sexual content. **Bias:** in the two Tunisian datasets the insulting candidates were
found with a list of insult words, so insults without such a word are rare in our data. Repeated spaces were removed; some
spellings may have been corrected during the labelling.

The images in `data/images/originals` are drawn by `tools/make_images.py`.

## ToxiFrench licence notice

MIT License

Copyright (c) 2025 Axel Delaval

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.