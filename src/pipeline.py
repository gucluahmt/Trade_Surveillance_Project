import csv
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Import all 10 rules
from rules import (
    rule_country_blacklisted,
    rule_after_hours,
    rule_price_deviation,
    rule_missing_identifiers,
    rule_large_trade_volume,
    rule_invalid_currency,
    rule_maturity_bucket,
    rule_duplicate_trade,
    rule_client_risk,
    rule_inactive_trader,
)

# Input & Output paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data/input/trades_sample.csv"
OUTPUT_DIR = BASE_DIR / "data/output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "alerts_out.json"


def run_pipeline():
    alerts = []
    rule_functions = [
        rule_country_blacklisted,
        rule_after_hours,
        rule_price_deviation,
        rule_missing_identifiers,
        rule_large_trade_volume,
        rule_invalid_currency,
        rule_maturity_bucket,
        rule_duplicate_trade,
        rule_client_risk,
        rule_inactive_trader,
    ]

    with open(INPUT_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for trade in reader:
            for fn in rule_functions:
                result = fn(trade)
                if result["triggered"]:
                    alerts.append({
                        "alert_id": str(uuid.uuid4()),
                        "trade_id": trade["trade_id"],
                        "rule_id": result["rule_id"],
                        "priority": result["priority"],
                        "details": result["details"],
                        "created_ts": datetime.now(timezone.utc).isoformat()
                    })

    # Save to JSON
    with open(OUTPUT_FILE, "w") as out:
        json.dump(alerts, out, indent=2)

    # Summary
    print(f"Processed {reader.line_num - 1} trades")
    print(f"Generated {len(alerts)} alerts")
    summary = {}
    for a in alerts:
        summary[a["rule_id"]] = summary.get(a["rule_id"], 0) + 1
    print("Alerts per rule:")
    for rule, count in summary.items():
        print(f"  {rule}: {count}")


if __name__ == "__main__":
    run_pipeline()
