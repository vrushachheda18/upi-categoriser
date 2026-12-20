"""Generate a synthetic UPI narration dataset (no real bank data).
Run: python make_data.py  -> writes upi_transactions.csv
TODO (yours): add 10 narrations in your own words to EXTRA below and rerun.
"""
import csv, random
random.seed(42)

TEMPLATES = {
    "food": ["UPI/ZOMATO/{n}", "UPI/SWIGGY/{n}", "UPI/DOMINOS PIZZA/{n}",
             "UPI/CHAI POINT/{n}", "UPI/MCDONALDS/{n}", "UPI/BLINKIT GROCERY/{n}"],
    "transport": ["UPI/UBER INDIA/{n}", "UPI/OLA CABS/{n}", "UPI/RAPIDO/{n}",
                  "UPI/IRCTC/{n}", "UPI/INDIAN OIL PETROL/{n}"],
    "shopping": ["UPI/AMAZON PAY/{n}", "UPI/FLIPKART/{n}", "UPI/MYNTRA/{n}",
                 "UPI/ZARA RETAIL/{n}", "UPI/CROMA/{n}"],
    "bills": ["UPI/AIRTEL PREPAID/{n}", "UPI/JIO RECHARGE/{n}",
              "UPI/ELECTRICITY BOARD/{n}", "UPI/NETFLIX/{n}", "UPI/SPOTIFY/{n}"],
    "education": ["UPI/UDEMY/{n}", "UPI/COURSERA/{n}", "UPI/BOOKSTORE CAMPUS/{n}",
                  "UPI/PLAKSHA FEES/{n}"],
    "transfer": ["UPI/RAHUL SHARMA/{n}", "UPI/PRIYA PATEL/{n}",
                 "UPI/MOM/{n}", "UPI/ROOMMATE RENT SHARE/{n}"],
}
# Deliberately ambiguous ones — these are where the model should fail,
# and where "learning from corrections" earns its keep.
AMBIGUOUS = [
    ("UPI/AMAZON/{n}", "bills"),        # Prime subscription, looks like shopping
    ("UPI/AMAZON/{n}", "shopping"),
    ("UPI/BLINKIT/{n}", "food"),
    ("UPI/CAMPUS STORE/{n}", "education"),
    ("UPI/CAMPUS STORE/{n}", "food"),
]
EXTRA = [  # <-- add your own 10 here, e.g. ("UPI/...", "food")
]

rows = []
for cat, temps in TEMPLATES.items():
    for i in range(36):
        t = random.choice(temps)
        rows.append((t.format(n=random.randint(100000, 999999)), cat))
for t, cat in AMBIGUOUS * 6:
    rows.append((t.format(n=random.randint(100000, 999999)), cat))
rows += EXTRA
random.shuffle(rows)

with open("upi_transactions.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["narration", "category"]); w.writerows(rows)
print(f"wrote {len(rows)} rows, categories: {sorted(set(c for _, c in rows))}")
