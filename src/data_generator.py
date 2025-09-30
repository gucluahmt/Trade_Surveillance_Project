import csv
import random
from faker import Faker
from datetime import datetime, timedelta
from pathlib import Path

fake = Faker()

N = 10000  # number of trades
OUTPUT_PATH = Path("data/input")
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
output_file = OUTPUT_PATH / "trades_sample.csv"

# Reference ISINs and ref prices
reference_prices = {
    "ISIN001": 100.00,
    "ISIN002": 99.50,
    "ISIN003": 101.25,
    "ISIN004": 102.30,
    "ISIN005": 98.75,
}
isins = list(reference_prices.keys())

# Reference lists for rules
blacklist_countries = ["RU", "IR"]
whitelist_countries = ["US", "GB", "DE", "FR", "JP", "CN", "TR"]

valid_currencies = ["USD", "EUR"]
invalid_currencies = ["TRY", "CNY", "GBP"]

high_risk_clients = {"CL007", "CL099", "CL500"}
inactive_traders = {"TR001", "TR050"}

# Overall alert probability ~12–13% (~1200–1300 alerts)
overall_alert_prob = 0.125

# Base weights for distribution
base_weights = {
    "AFTER_HOURS": 0.40,
    "BLACKLIST": 0.20,
    "PRICE_DEV": 0.10,
    "LARGE_VOL": 0.12,
    "INV_CURR": 0.06,
    "MAT_BUCKET": 0.05,
    "CLIENT_RISK": 0.025,
    "INACT_TRADER": 0.015,
    "MISSING_ID": 0.01,
    "DUPLICATE": 0.005,
}

# Apply small random jitter (+/-3%) so numbers aren’t “round”
rule_weights = {k: v * random.uniform(0.97, 1.03) for k, v in base_weights.items()}

# Normalize weights to sum 1.0
total = sum(rule_weights.values())
rule_weights = {k: v / total for k, v in rule_weights.items()}


def choose_rule():
    r = random.random()
    cum = 0.0
    for k, w in rule_weights.items():
        cum += w
        if r <= cum:
            return k
    return "AFTER_HOURS"


def random_trade_time(target_after_hours=False):
    """Return a timestamp string."""
    base = datetime.utcnow().replace(second=0, microsecond=0)
    if target_after_hours:
        hour = random.choice(list(range(0, 9)) + list(range(18, 24)))
    else:
        hour = random.randint(9, 17)
    minute = random.randint(0, 59)
    dt = base.replace(hour=hour, minute=minute)
    return dt.isoformat() + "Z"


fields = [
    "trade_id", "isin", "cusip", "side", "qty", "price", "currency",
    "trade_ts", "trader_id", "client_id", "country", "maturity_date"
]

with open(output_file, mode="w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    duplicates = []  # store some trades for DUPLICATE rule

    for i in range(1, N + 1):
        trade_id = f"T{i:05d}"
        isin = random.choice(isins)
        cusip = fake.bothify(text="########")
        side = random.choice(["BUY", "SELL"])
        qty = random.randint(1000, 300000)
        ref_price = reference_prices[isin]
        price = round(ref_price * random.uniform(0.99, 1.01), 2)
        currency = "USD"
        trade_ts = random_trade_time(target_after_hours=False)
        trader_id = f"TR{random.randint(1, 200)}"
        client_id = f"CL{random.randint(1, 500)}"
        country = random.choice(whitelist_countries)
        maturity_date = (datetime.utcnow() + timedelta(days=random.randint(30, 3650))).date().isoformat()

        # Decide if this trade will be an alert
        if random.random() < overall_alert_prob:
            rule = choose_rule()
            if rule == "AFTER_HOURS":
                trade_ts = random_trade_time(target_after_hours=True)
            elif rule == "BLACKLIST":
                country = random.choice(blacklist_countries)
            elif rule == "PRICE_DEV":
                price = round(ref_price * random.uniform(0.70, 1.30), 2)
            elif rule == "MISSING_ID":
                isin, cusip = "", ""
            elif rule == "LARGE_VOL":
                qty = random.randint(600000, 2000000)
            elif rule == "INV_CURR":
                currency = random.choice(invalid_currencies)
            elif rule == "MAT_BUCKET":
                if random.random() < 0.5:
                    maturity_date = (datetime.utcnow() + timedelta(days=random.randint(1, 20))).date().isoformat()
                else:
                    maturity_date = (datetime.utcnow() + timedelta(days=random.randint(365*21, 365*30))).date().isoformat()
            elif rule == "DUPLICATE":
                if duplicates:
                    dupe = random.choice(duplicates)
                    isin, cusip, qty, price, trader_id = dupe
                else:
                    duplicates.append((isin, cusip, qty, price, trader_id))
            elif rule == "CLIENT_RISK":
                client_id = random.choice(list(high_risk_clients))
            elif rule == "INACT_TRADER":
                trader_id = random.choice(list(inactive_traders))

        row = {
            "trade_id": trade_id,
            "isin": isin,
            "cusip": cusip,
            "side": side,
            "qty": qty,
            "price": price,
            "currency": currency,
            "trade_ts": trade_ts,
            "trader_id": trader_id,
            "client_id": client_id,
            "country": country,
            "maturity_date": maturity_date,
        }
        writer.writerow(row)

print(f"Generated {N} trades → {output_file}")
