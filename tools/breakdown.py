# Count our texts by label and by script.
import pandas as pd

texts = pd.read_csv("data/dataset.csv")

print("Number of texts:", len(texts))
print("Columns:", list(texts.columns))

table = pd.crosstab(texts["label"], texts["script"], margins=True, margins_name="Total")
print(table)
