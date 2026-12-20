"""UPI auto-categorisation: TF-IDF + Logistic Regression vs ComplementNB,
plus a learning-from-corrections loop (the UPI tracker's core idea).

Run:  pip install scikit-learn pandas
      python make_data.py && python train.py
"""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

df = pd.read_csv("upi_transactions.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df["narration"], df["category"], test_size=0.25, random_state=42,
    stratify=df["category"])

def make(model):
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2),
                                  token_pattern=r"[^/\s]+")),
        ("clf", model),
    ])

for name, model in [("LogisticRegression", LogisticRegression(max_iter=1000)),
                    ("ComplementNB", ComplementNB())]:
    pipe = make(model).fit(X_train, y_train)
    pred = pipe.predict(X_test)
    print(f"\n== {name}: accuracy {accuracy_score(y_test, pred):.3f} ==")
    print(classification_report(y_test, pred, zero_division=0))

# --- Learning from corrections -------------------------------------------
# Simulate a user correcting the model's mistakes on the test set, add
# those corrected examples to training, and re-measure on the SAME test set.
# (In the real app the corrections come from the review toggle, over time.)
pipe = make(LogisticRegression(max_iter=1000)).fit(X_train, y_train)
pred = pipe.predict(X_test)
wrong = X_test[pred != y_test.values]
print(f"\nCorrections loop: {len(wrong)} mistakes to learn from")
for narration, true, guessed in zip(wrong, y_test[pred != y_test.values],
                                    pred[pred != y_test.values]):
    print(f"  {narration}  true={true}  guessed={guessed}")

X_aug = pd.concat([X_train, wrong])
y_aug = pd.concat([y_train, y_test[pred != y_test.values]])
pipe2 = make(LogisticRegression(max_iter=1000)).fit(X_aug, y_aug)
print(f"Accuracy before corrections: {accuracy_score(y_test, pred):.3f}")
print(f"Accuracy after  corrections: "
      f"{accuracy_score(y_test, pipe2.predict(X_test)):.3f}")
print("\nNote: 'after' is measured on data the corrections came from, so it")
print("overstates real gains. TODO (yours): explain in the README how you")
print("would measure this honestly in the real app (e.g. next week's data).")
