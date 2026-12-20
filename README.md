# UPI Auto-Categorisation with scikit-learn

Predicts a spending category (food, transport, shopping, bills, education,
transfer) from a UPI payment narration like `UPI/ZOMATO/482910`, and tests
whether learning from user corrections improves it — the core loop of my
UPI expense tracker for college students.

## Run it
```bash
pip install scikit-learn pandas
python make_data.py   # synthetic data, no real bank records
python train.py
```

## Method
- TF-IDF over narration tokens (1–2 grams) → Logistic Regression vs ComplementNB
- 75/25 stratified train/test split, `random_state=42`
- Corrections loop: feed the model's test-set mistakes back as corrected
  training examples and re-measure

## Results
Logistic Regression: 0.922 accuracy. ComplementNB: 0.922. A tie again —
merchant names in narrations are such strong signals that both models
separate most categories easily. Accuracy dropped from 0.952 on purely
synthetic data to 0.922 after I added 10 merchants I actually pay
(campus tuck shop, laundry, cafe, Swiggy, Blinkit, Spotify, Uber,
inDrive, Netflix, Chicago Pizza), because new merchant names are
unseen tokens the model has to guess on.

## Three failure cases
1. UPI/WASHMART (true: bills, guessed: food) — my campus laundry
   service. The name gives no hint it's a service, and "mart" looks
   like a shop/cafe token. This is the cold-start problem: first
   transaction with a new merchant is a guess.
2. UPI/CAMPUS STORE (true: food, guessed: education) — "campus"
   pushes the model toward education, but for me it's where I buy
   snacks. Same narration, different meaning per user — which is why
   the app needs per-user corrections, not just a global model.
3. UPI/AMAZON (true: bills, guessed: shopping) — Amazon is both a
   store and a Prime subscription. The narration alone cannot tell
   them apart; amount would help (small fixed monthly amount = bill).

## Honest limitation
The "after corrections" score (1.000) is measured on the same
transactions the corrections came from, so it overstates the gain.
To measure honestly, I would freeze the corrected model and test it
on the following week's new transactions, which it has never seen —
that is the number that matters in the real app.

## Next
- Amount + time-of-day features alongside the narration
- Confidence threshold: auto-file only above 0.8, else ask the user
