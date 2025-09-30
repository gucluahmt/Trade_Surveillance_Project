# Trade Surveillance Project

## 📌 Introduction

**The Trade Surveillance Project** demonstrates how large volumes of **fixed-income trade** data can be monitored, validated, and transformed into meaningful compliance alerts.
The goal is to ensure that regulatory expectations are met while providing compliance teams with clear, prioritized outputs—reducing false positives and enabling resources to focus on true risks.

This project illustrates how a **Business Analyst with technical expertise** can design scalable surveillance controls, bridge regulatory requirements with data-driven processes, and deliver outcomes that are both regulatory-aligned and operationally effective.

---

## 🎯 Business Objective

Financial institutions must continuously monitor trading activity to comply with regulations (SEC, FINRA, MiFID II) and internal governance policies.  
Key objectives of this project include:

- **Suspicious Activity Detection** – Capture trades from sanctioned countries, off-hours executions, abnormal volumes, or pricing anomalies.  
- **Data Integrity Assurance** – Validate identifiers, currencies, and maturity profiles to prevent downstream inconsistencies.  
- **Actionable Compliance Outputs** – Generate alerts with severity levels (Critical, High, Medium), enabling risk-based investigations.  
- **Scalable Framework** – Design a modular, rule-driven pipeline where additional controls can be introduced without restructuring the system.  

---

## 🗄️ Trade Data Schema

Each record in the dataset (`trades_sample.csv`) represents one fixed-income transaction:

| Field           | Description                                   | Example              |
|-----------------|-----------------------------------------------|----------------------|
| `trade_id`      | Unique trade identifier                       | `T00042`             |
| `isin`          | International Securities Identification No.   | `ISIN003`            |
| `cusip`         | CUSIP identifier                              | `12345678`           |
| `side`          | Trade side                                    | `BUY` / `SELL`       |
| `qty`           | Quantity of securities                        | `250000`             |
| `price`         | Executed price                                | `101.25`             |
| `currency`      | Trade currency                                | `USD`                |
| `trade_ts`      | Trade timestamp (UTC)                         | `2025-09-29T21:30Z`  |
| `trader_id`     | Trader identifier                             | `TR07`               |
| `client_id`     | Client identifier                             | `CL103`              |
| `country`       | Country of execution                          | `RU`                 |
| `maturity_date` | Security maturity date                        | `2030-12-15`         |

---

## ⚖️ Surveillance Rules

The pipeline enforces **10 compliance and data integrity rules**:

1. **Blacklisted Country** (`CNT_BLACK_001`) – Critical  
2. **After-Hours Trading** (`AFTER_HOURS_002`) – Medium  
3. **Price Deviation vs Reference** (`PRICE_DEV_003`) – High  
4. **Missing Identifiers** (`MISSING_ID_004`) – Critical  
5. **Large Trade Volume** (`LARGE_VOL_005`) – High  
6. **Invalid Currency** (`INV_CURR_006`) – Medium  
7. **Maturity Bucket Breach** (`MAT_BUCKET_007`) – Medium / High  
8. **Duplicate Trade** (`DUPLICATE_008`) – Critical  
9. **Client Risk Rating** (`CLIENT_RISK_009`) – Critical  
10. **Inactive Trader** (`INACT_TRADER_010`) – Medium  

---

## 📊 Results (Sample Run)

For a dataset of **10,000 trades**, the pipeline produced **1,248 alerts (~12%)**.  

**Distribution of alerts by rule:**  
- After-Hours Trading → 516  
- Blacklisted Country → 252  
- Price Deviation → 114  
- Large Trade Volume → 160  
- Invalid Currency → 75  
- Maturity Bucket Breach → 50  
- Client Risk Rating → 38  
- Inactive Trader → 26  
- Missing Identifiers → 15  
- Duplicate Trades → 2  

This outcome reflects realistic proportions: most alerts arise from time-based and sanction controls, while rare but critical exceptions (duplicates, missing IDs, client risk) appear at lower frequency, simulating production-like conditions.

---


## 📝 Sample Alert (JSON)

```json
{
  "alert_id": "83bf46b8-accc-45d8-88b0-4973ba0630e7",
  "trade_id": "T00800",
  "rule_id": "AFTER_HOURS_002",
  "priority": "Medium",
  "details": { "trade_ts": "2025-09-29T21:35:00Z" },
  "created_ts": "2025-09-29T22:10:00Z"
}


** Project Structure **

Trade_Surveillance_Project/
│
├── data/
│   ├── input/
│   │   └── trades_sample.csv
│   ├── output/
│   │   └── alerts_out.json
│   └── ref/
│
├── src/
│   ├── data_generator.py
│   ├── pipeline.py
│   └── rules.py
│
├── tests/
│
├── README.md
└── requirements.txt
