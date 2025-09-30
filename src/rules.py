from datetime import datetime

# -------------------------
# Rule 1 – Blacklisted Country
# -------------------------
def rule_country_blacklisted(trade):
    blacklisted = {"RU", "IR"}
    if trade.get("country") in blacklisted:
        return {
            "triggered": True,
            "rule_id": "CNT_BLACK_001",
            "priority": "Critical",
            "details": {"country": trade["country"]}
        }
    return {"triggered": False, "rule_id": "CNT_BLACK_001", "priority": "Info", "details": {}}


# -------------------------
# Rule 2 – After-Hours Trading
# -------------------------
def rule_after_hours(trade):
    ts = datetime.fromisoformat(trade["trade_ts"].replace("Z", "+00:00"))
    if ts.hour < 9 or ts.hour > 17:
        return {
            "triggered": True,
            "rule_id": "AFTER_HOURS_002",
            "priority": "Medium",
            "details": {"trade_ts": trade["trade_ts"]}
        }
    return {"triggered": False, "rule_id": "AFTER_HOURS_002", "priority": "Info", "details": {}}


# -------------------------
# Rule 3 – Price Deviation vs Reference
# -------------------------
def rule_price_deviation(trade):
    reference_prices = {"ISIN001": 100.0, "ISIN002": 99.5, "ISIN003": 101.2, "ISIN004": 102.3, "ISIN005": 98.75}
    isin = trade.get("isin")
    if isin not in reference_prices or not trade.get("price"):
        return {"triggered": False, "rule_id": "PRICE_DEV_003", "priority": "Info", "details": {}}

    price = float(trade["price"])
    ref = reference_prices[isin]
    deviation = abs(price - ref) / ref
    if deviation > 0.04:
        return {
            "triggered": True,
            "rule_id": "PRICE_DEV_003",
            "priority": "High",
            "details": {"price": price, "ref": ref, "deviation": round(deviation, 4)}
        }
    return {"triggered": False, "rule_id": "PRICE_DEV_003", "priority": "Info", "details": {}}


# -------------------------
# Rule 4 – Missing Identifiers
# -------------------------
def rule_missing_identifiers(trade):
    if trade.get("isin") == "" and trade.get("cusip") == "":
        return {
            "triggered": True,
            "rule_id": "MISSING_ID_004",
            "priority": "Critical",
            "details": {}
        }
    return {"triggered": False, "rule_id": "MISSING_ID_004", "priority": "Info", "details": {}}


# -------------------------
# Rule 5 – Large Trade Volume
# -------------------------
def rule_large_trade_volume(trade):
    try:
        qty = int(trade.get("qty", 0))
    except ValueError:
        qty = 0
    if qty > 500000:
        return {
            "triggered": True,
            "rule_id": "LARGE_VOL_005",
            "priority": "High",
            "details": {"qty": qty}
        }
    return {"triggered": False, "rule_id": "LARGE_VOL_005", "priority": "Info", "details": {}}


# -------------------------
# Rule 6 – Invalid Currency
# -------------------------
def rule_invalid_currency(trade):
    valid_currencies = {"USD", "EUR"}
    curr = trade.get("currency")
    if curr not in valid_currencies:
        return {
            "triggered": True,
            "rule_id": "INV_CURR_006",
            "priority": "Medium",
            "details": {"currency": curr}
        }
    return {"triggered": False, "rule_id": "INV_CURR_006", "priority": "Info", "details": {}}


# -------------------------
# Rule 7 – Maturity Bucket Breach
# -------------------------
def rule_maturity_bucket(trade):
    try:
        maturity = datetime.fromisoformat(trade["maturity_date"])
        days_to_maturity = (maturity - datetime.utcnow()).days
    except Exception:
        return {"triggered": False, "rule_id": "MAT_BUCKET_007", "priority": "Info", "details": {}}

    if days_to_maturity < 30:
        return {
            "triggered": True,
            "rule_id": "MAT_BUCKET_007",
            "priority": "Medium",
            "details": {"days_to_maturity": days_to_maturity}
        }
    if days_to_maturity > 365 * 20:  # >20 years
        return {
            "triggered": True,
            "rule_id": "MAT_BUCKET_007",
            "priority": "High",
            "details": {"days_to_maturity": days_to_maturity}
        }
    return {"triggered": False, "rule_id": "MAT_BUCKET_007", "priority": "Info", "details": {}}


# -------------------------
# Rule 8 – Duplicate Trade
# -------------------------
# Note: this requires pipeline support to track seen trades
_seen_trades = set()

def rule_duplicate_trade(trade):
    signature = (trade.get("isin"), trade.get("trader_id"), trade.get("qty"), trade.get("price"))
    if signature in _seen_trades:
        return {
            "triggered": True,
            "rule_id": "DUPLICATE_008",
            "priority": "Critical",
            "details": {"isin": trade.get("isin"), "trader": trade.get("trader_id")}
        }
    _seen_trades.add(signature)
    return {"triggered": False, "rule_id": "DUPLICATE_008", "priority": "Info", "details": {}}


# -------------------------
# Rule 9 – Client Risk Rating
# -------------------------
def rule_client_risk(trade):
    high_risk_clients = {"CL007", "CL099", "CL500"}  # can be loaded from data/ref
    client = trade.get("client_id")
    if client in high_risk_clients:
        return {
            "triggered": True,
            "rule_id": "CLIENT_RISK_009",
            "priority": "Critical",
            "details": {"client_id": client}
        }
    return {"triggered": False, "rule_id": "CLIENT_RISK_009", "priority": "Info", "details": {}}


# -------------------------
# Rule 10 – Inactive Trader
# -------------------------
def rule_inactive_trader(trade):
    inactive_traders = {"TR001", "TR050"}  # can be loaded from data/ref
    trader = trade.get("trader_id")
    if trader in inactive_traders:
        return {
            "triggered": True,
            "rule_id": "INACT_TRADER_010",
            "priority": "Medium",
            "details": {"trader_id": trader}
        }
    return {"triggered": False, "rule_id": "INACT_TRADER_010", "priority": "Info", "details": {}}
