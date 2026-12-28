"""Compare the model with your own labels in data/feedback.csv."""
import pandas as pd

from analyzer import MODEL, analyze

FIELDS = ["sentiment", "category", "priority"]

df = pd.read_csv("data/feedback.csv", sep=None, engine="python", encoding="utf-8-sig")
df = df.dropna(subset=FIELDS)
if df.empty:
    raise SystemExit("Fill in sentiment, category and priority in data/feedback.csv first.")

correct = dict.fromkeys(FIELDS, 0)
mistakes = []
for row in df.to_dict("records"):
    result = analyze(row["feedback"])
    for field in FIELDS:
        expected = str(row[field]).strip().lower()
        got = getattr(result, field)
        if got == expected:
            correct[field] += 1
        else:
            mistakes.append({"feedback": row["feedback"], "field": field, "expected": expected, "got": got})

print(f"Model: {MODEL}, messages: {len(df)}")
for field in FIELDS:
    print(f"{field}: {correct[field] / len(df):.0%}")
pd.DataFrame(mistakes).to_csv("data/mistakes.csv", index=False)
print("Mistakes saved in data/mistakes.csv")
