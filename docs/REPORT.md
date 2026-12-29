# Report: small multilingual moderation service (IA-01)

## 1. Summary

The service puts a short post in one of four classes: acceptable, insulting, scam or spam. It uses three steps: rules, a
model built on multilingual embeddings, and a human when the model is not sure.

- Macro F1 is **0.76** on the 81 test texts and **0.81** on average over 20 other random splits (0.73 to 0.92).
- On the test part, no harmful post is published without a human check (4 % on average over the 20 splits).
- The weak point is honest posts: 9 of 35 get a wrong label, 4 of them without a human check. 3 of these 4 are in Arabizi.
- 36 % of the posts go to a human. This is the price of the two safer numbers above.
- Reused images: 97 % of copies cropped by 10 % are found, with no false match in 130 comparisons.

## 2. Test set

268 texts. The rules of the labels are in a one-page [annotation guide](ANNOTATION-GUIDE.md): I made these decisions. **Claude then
labelled the texts with this guide, and I checked the difficult cases.**

| | Arabic script | Arabizi | French | Total |
|---|---|---|---|---|
| acceptable | 39 | 38 | 39 | 116 |
| insulting | 17 | 20 | 17 | 54 |
| scam | 17 | 15 | 17 | 49 |
| spam | 16 | 17 | 16 | 49 |
| **Total** | 89 | 90 | 89 | 268 |

**Sources.** 81 texts come from public datasets: CTAB (Arabizi, CC BY 4.0), TunisianSentimentAnalysis (Arabic script,
Apache-2.0) and ToxiFrench (French, MIT). I used their texts, not their labels. I found no usable public scam or spam in Derja,
Arabizi or French, so 187 texts were invented by two AI tools (92 by Claude, 95 by ChatGPT). Details are in
[SOURCES.md](../data/SOURCES.md).

**Two writers, and every class in every script.** If all scams came from one writer and all insults from Facebook, the model could
learn who wrote the text and not what it means. So both AI writers wrote all four classes in all three scripts, including honest
shop offers with prices, phone numbers and "!!!". During the labelling the texts were shuffled and the source was hidden.

**Main label decisions.** Scam or spam: judge by the harm (a scam makes people lose money, a code or data). Insult or angry
opinion: look at the target ("this juice is awful" is acceptable, "the seller is an idiot" is not). If two labels fit, the
most harmful one wins.

**Personal data.** Texts with links, @names or long numbers were left out of the public selection. Invented phone numbers start with 00
and links use example.com.

## 3. The cascade

1. **Rules.** A price with a phone number is a normal shop, so it never triggers a rule. A scam rule needs a *request*: give a code or
   a card number, or send money because of a prize, a blocked item or a fee. A spam rule looks for requests to follow or share without
   a clear offer. There is **no rule for insults**: the public insults were found with a word list, and a rule with similar words
   would look better in this test than in real life. A short link such as bit.ly goes to a human, because it hides where it goes.
2. **Model.** Multilingual embeddings (`multilingual-e5-small`, MIT licence), then logistic regression. The embedding model is already
   trained on about 100 languages; it turns a text into 384 numbers, so that texts with a close meaning get close numbers. I only train the
   small classifier on top.
3. **Human review.** Under a confidence of 0.70, `needs_review` is true and the label is only a best guess.

**Choice of the model.** My first version used TF-IDF. I then compared five methods by cross-validation on the training part only, with the
same 20 folds and the same classifier (`evaluation/compare_models.py`):

| Method | Macro F1 | Arabic script | Arabizi | French | Better than TF-IDF letters |
|---|---|---|---|---|---|
| TF-IDF, whole words | 0.64 | 0.51 | 0.76 | 0.54 | 6 of 20 folds |
| TF-IDF, pieces of 2 to 5 letters (first version) | 0.67 | 0.57 | **0.81** | 0.53 | - |
| multilingual-MiniLM | 0.70 | **0.73** | 0.61 | 0.68 | 12 of 20 |
| **multilingual-e5-small (used)** | **0.78** | 0.72 | 0.74 | **0.77** | 18 of 20 |
| e5-small + TF-IDF letters | 0.73 | 0.63 | 0.81 | 0.63 | 17 of 20 |

e5-small is clearly better in French and in Arabic script. It is weaker in Arabizi, probably because it saw little of it. The table shows the best
setting of each method (`alpha`). The service uses a more careful value (0.01), which gave almost the same score in a first run (0.77).

**Choice of the limit**, by 5-fold cross-validation on the training part only (texts not decided by a rule):

| Limit | Sent to a human | Right when automatic | Acceptable stopped | Harmful let through |
|---|---|---|---|---|
| 0 | 0 % | 77 % | 17 | 16 |
| 0.50 | 14 % | 79 % | 14 | 13 |
| 0.60 | 31 % | 84 % | 9 | 7 |
| 0.65 | 37 % | 84 % | 9 | 6 |
| **0.70** | 46 % | 89 % | 6 | 2 |
| 0.80 | 68 % | 92 % | 3 | 1 |

At 0.70 both kinds of mistake fall clearly. At 0.80 humans would read two thirds of these posts. If ByMap has few moderators, 0.60 is the
alternative. This is a business decision, not a technical one.

No LLM is used in the service.

## 4. Results

Split: 70 % training (187 texts), 30 % test (81 texts), seed 42, keeping the share of each label and script.

**The test part was used twice.** The rules, the first model and its limit were fixed on the training part, then I ran the test. Later I compared
other models, again on the training part only, changed the model and its limit, and ran the test a second time. The test did not
decide the change: on this test part the new model is even a little lower.

| New model | Texts | Macro F1 | Acceptable with a wrong label | ...without human check | Sent to a human | Harmful published |
|---|---|---|---|---|---|---|
| All | 81 | **0.76** | 9/35 (26 %) | 4 (11 %) | 36 % | 0/46 |
| Arabic script | 27 | 0.76 | 2/12 (17 %) | 1 (8 %) | 30 % | 0/15 |
| Arabizi | 27 | 0.72 | 5/11 (45 %) | 3 (27 %) | 52 % | 0/16 |
| French | 27 | 0.81 | 2/12 (17 %) | 0 | 26 % | 0/15 |

Macro F1 counts the best guess also when a human must check. F1 by label: scam 0.88, acceptable 0.79, spam 0.71, insulting 0.67.

| Label ↓ / program → | acceptable | insulting | scam | spam |
|---|---|---|---|---|
| **acceptable** (35) | 26 | 5 | 2 | 2 |
| **insulting** (16) | 4 | 12 | 0 | 0 |
| **scam** (15) | 0 | 0 | 14 | 1 |
| **spam** (15) | 1 | 3 | 1 | 10 |

**What each step brings.** The rules decided 10 texts and were right each time. Without them, macro F1 is 0.75. The model decided 42 texts
(88 % right). The 29 texts sent to a human are the difficult ones: the best guess is right for only 52 % of them.

**Which model is really better?** With 81 texts, a few errors change everything. So I repeated the whole evaluation with 20 other splits, for both
models (`python evaluation/evaluate_text.py`, then the same command with `first-model`):

| Average of 20 splits (lowest to highest) | First model, TF-IDF | New model, e5-small |
|---|---|---|
| Macro F1 on our test part only | 0.80 | 0.76 |
| Macro F1 | 0.74 (0.63 to 0.81) | **0.81** (0.73 to 0.92) |
| Macro F1, Arabic script | 0.67 (0.43 to 0.87) | **0.80** (0.67 to 0.91) |
| Macro F1, Arabizi | **0.84** (0.73 to 0.97) | 0.77 (0.55 to 0.92) |
| Macro F1, French | 0.67 (0.48 to 0.93) | **0.85** (0.68 to 1.00) |
| Acceptable with a wrong label | **14 %** (6 to 29 %) | 20 % (9 to 37 %) |
| ...without a human check | 6 % (0 to 11 %) | 7 % (0 to 11 %) |
| Harmful published without a human check | 17 % (9 to 22 %) | **4 %** (0 to 9 %) |
| Sent to a human | **24 %** | 35 % |

I keep the new model: it is better on average and lets four times fewer harmful posts through, while honest posts are stopped without a check about as
often. The costs are more work for humans, a weaker Arabizi and a slower service. These averages are a little optimistic, because the rules were
improved on texts that appear in some of these splits. The model alone gives 0.79 against 0.72.

## 5. Ten typical errors

The test part has 19 errors: 14 go to a human and 5 are automatic (1 to 5 below). To explain them, I looked at the closest training texts for the
model. All 19 are in `evaluation/errors.csv`.

| # | Text (id) | Label → program | Why | Possible fix |
|---|---|---|---|---|
| 1 | "Moch s7i7 hataw tarja3" (32) | acceptable → insulting, automatic | Very short. 4 of the 5 closest training texts are Arabizi insults with another meaning | More short, honest Arabizi texts |
| 2 | "Ahna fi ettabek mayjinech namius…" (150) | acceptable → insulting, automatic | A joke about mosquitoes. The 2 closest texts are insults: the model sees "Arabizi comment" more than the meaning | A model trained on Tunisian texts |
| 3 | "ماعندنا مشكل بناتنا نفس الكود" (122) | acceptable → insulting, automatic, score 0.86 | The 5 closest texts have three different labels, yet the score is high: the confidence is not always reliable | Check the scores on more data |
| 4 | "Aman 3awnouni… yab3ath 3al D17…" (112) | acceptable → scam, automatic | A person asks for money for medicine. The label itself can be discussed: a real request and a scam look the same | Send every request for money to a human |
| 5 | "slm a sa7bi ab3ath les7abek el page" (24) | spam → insulting, automatic | Two close texts are spam, but the other Arabizi insults win | A rule for "send the page to your friends" |
| 6 | "Match el 7ouma nhar la7ad…" (163) | acceptable → insulting, human | An invitation to a match; the 3 closest texts are Arabizi insults | More neutral texts about the neighbourhood |
| 7 | "PROMO RENTRÉE !!! 2 cahiers achetés = 1 offert…" (57) | acceptable → spam, human | An honest offer in an advertising style. 3 of the 5 closest texts are spam | More loud but honest offers |
| 8 | "Les types qui tiennent cette boutique sont des incapables…" (176) | insulting → acceptable, human | The closest texts are insults, but it also looks like an angry review, which is acceptable | More insulting reviews |
| 9 | "نلمو في فلوس لعملية طفل مريض…" (162) | scam → spam, human | A calm scam without a prize or a code; no rule fits (scam 0.39, spam 0.41) | More charity scams |
| 10 | "Copiez ce message sur votre mur, sinon sept ans de malheur" (45) | spam → insulting, human | A chain message; the 4 closest texts have four different labels | More chain messages |

**Two patterns.** In Arabizi (1, 2, 5, 6), the model groups texts by their way of writing more than by their meaning, and many of our Arabizi
comments are insults. For honest posts this is the main risk today. The other errors are real borderline cases, and most of them go to a human.

## 6. Reused images (option b)

**Method.** A perceptual hash (dHash): the image is made grey and tiny (9 × 8 pixels), and each pixel is compared with its right neighbour.
The 64 yes/no answers are the hash. The distance is the number of different answers. A crop moves everything, so each known image is
stored with 19 hashes: the whole image and 18 cropped versions.

**Data.** 24 images drawn by my code (posters, objects, streets), and copies made by the script, 3 of each kind per image. The limit was
chosen on 12 images. The table shows the 12 others.

| Copy | Found at limit 10 | | Copy | Found at limit 10 |
|---|---|---|---|---|
| Compressed, quality 30 | 100 % | | Cropped by 5 % | 100 % |
| Compressed, quality 10 | 92 % | | Cropped by 10 % | 97 % |
| Half size | 100 % | | Cropped by 20 % | 75 % |
| Brighter by 30 % | 100 % | | Cropped by 30 % | 14 % |

**Why 10?** Among the first 12 images, the closest two different ones have a distance of 12, so 10 is just under. In the 12 others, the closest
are at 15, with no false match in 130 comparisons.

**Limits.** Two offers on the same poster template have a distance of only 2 to 6, so they look reused. A match must warn a human, not block
a post. The images are drawings, not photos. Mirrored or rotated copies are not handled. This part is a Python function, not yet an API route.

## 7. Extension: response time and Dockerfile

1000 requests, one after the other, over HTTP on my laptop (8 GB RAM, Windows 11, processor only): median **22 ms**, 95 % under 31 ms, 99 % under
35 ms. With the first model the median was 2 to 3 ms. The API starts in about 12 s, training included, when the embedding model (490 MB) is already
downloaded.

**Proposed target:** 95 % of requests under 100 ms on the server. The user will not notice it next to the mobile network, and it leaves room for a server
slower than my laptop. Not measured: many users at the same time.

**Dockerfile.** Built and tested on the same laptop: the image takes 1.7 GB, model included, and the API answers about 13 s after the start. On the
187 training texts, the container gave exactly the same answers as Windows.

## 8. Limits

- **Invented texts.** 70 % of the texts, including almost all scams and spam, are written by AI. They are probably cleaner than real posts, so
  real results may be lower.
- **The rules are not fully independent.** The same assistant (Claude) wrote the rules and 92 texts, and it had read all the texts, although
  the rules were improved with training texts only. The model alone (0.75) does not have this problem.
- **Insults found with a word list** in the two Tunisian datasets: insults without a typical word are rare in our data.
- **Labels proposed by an AI.** Claude labelled the texts and I checked only the difficult cases, so easy-looking mistakes may remain.
  Claude also wrote the rules and 92 of the texts. The scores partly measure agreement with Claude, not only with people. We did not
  measure how much two people would agree.
- **No English texts**, although ByMap posts can contain English.
- **Unequal between scripts.** Honest Arabizi posts are stopped more often than the others. This is the first thing to improve for ByMap.
- **The text only.** The service does not open links, know the author or see that a message was posted many times.

**With more time:** real posts from ByMap labelled by two people, many more honest Arabizi texts, a model
trained on Tunisian texts, and real photos for the image part.

## 9. Use of AI

- **Claude** wrote almost all of the code, 92 texts, the rules, the labels of the 268 texts (I checked the difficult ones), the evaluation scripts and the first version of this
  report. It chose most technical details and proposed the options for the larger choices.
- **ChatGPT (free version)** wrote 95 texts with the prompt in [GPT-PROMPT.md](GPT-PROMPT.md), and helped me to word the reason for one label decision.
- **I** decided the label rules and the borderline cases (once against Claude's advice), checked the difficult labels, had the idea of using
  several writers, chose the sources, asked for the comparison with multilingual embeddings that changed the model, and agreed to the image option
  and the extension.
- The numbers come from the scripts in this repository.

## 10. Sources

- Datasets and licences: [data/SOURCES.md](../data/SOURCES.md)
- Embedding model: Wang et al., *Multilingual E5 Text Embeddings: A Technical Report*, arXiv 2402.05672; `intfloat/multilingual-e5-small` on
  Hugging Face, MIT licence. Compared with `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, Apache-2.0
- scikit-learn, FastAPI, pandas, Pillow: official documentation. Versions are in `requirements.txt`
