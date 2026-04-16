# DATA SOURCE DOCUMENTATION

ManTradeCoin Data Platform

## Source Package Structure

```
data_source/

coins_source_data_sets/
    coin_Aave.csv
    coin_BinanceCoin.csv
    coin_Bitcoin.csv
    coin_Cardano.csv
    ...
    coin_XRP.csv

customers/
    clients_master_data.csv

trades/
    AAVE-USD_2025-06-16.csv
    ADA-USD_2025-06-16.csv
    BTC-USD_2025-06-16.csv
    CRO-USD_2026-02-22.csv
    ...
```

The datasets represent **three independent source domains**:

1️⃣ **Cryptocurrency Market Data**
2️⃣ **Customer Master Data**
3️⃣ **Trading Transactions**

These sources will feed the **Medallion Data Lake architecture**.

---

# 1 — COINS MARKET DATASETS

Directory:

```
coins_source_data_sets/
```

Contains **one file per cryptocurrency**.

Example files:

```
coin_Bitcoin.csv
coin_Ethereum.csv
coin_Solana.csv
coin_Dogecoin.csv
coin_Polkadot.csv
...
```

### Purpose

Historical **daily market price information for each cryptocurrency**.

These datasets are used to build:

```
silver.clean_prices
gold.dim_coin
gold.fact_crypto_market
```

---

# File Format

CSV

Delimiter:

```
,
```

Encoding:

```
UTF-8
```

Rows per file:

Example:

| Coin        | Rows  |
| ----------- | ----- |
| Bitcoin     | ~2991 |
| BinanceCoin | ~1442 |
| Aave        | ~275  |

---

# Schema (ALL COIN FILES)

Every coin dataset shares **the same schema**.

| Column    | Type             | Description                 |
| --------- | ---------------- | --------------------------- |
| SNo       | integer          | Sequential row identifier   |
| Name      | string           | Cryptocurrency full name    |
| Symbol    | string           | Coin ticker symbol          |
| Date      | timestamp string | Market observation date     |
| High      | float            | Highest price of the day    |
| Low       | float            | Lowest price of the day     |
| Open      | float            | Opening price               |
| Close     | float            | Closing price               |
| Volume    | float            | Trading volume              |
| Marketcap | float            | Total market capitalization |

---

# Example Record

```
SNo: 1
Name: Bitcoin
Symbol: BTC
Date: 2013-04-29 23:59:59
High: 147.488
Low: 134.0
Open: 134.444
Close: 144.54
Volume: 0.0
Marketcap: 1603768864.5
```

---

# Column Description

### SNo

Sequential index.

Example:

```
1
2
3
```

Used only for ordering.

---

### Name

Cryptocurrency name.

Examples:

```
Bitcoin
Ethereum
Solana
Dogecoin
```

---

### Symbol

Trading symbol.

Examples:

```
BTC
ETH
SOL
DOGE
ADA
```

Used as **natural key for coin dimension**.

---

### Date

Observation timestamp.

Format:

```
YYYY-MM-DD HH:MM:SS
```

Example:

```
2020-10-05 23:59:59
```

Represents **daily closing data**.

---

### High

Highest trading price of the day.

Example:

```
55.11235847
```

---

### Low

Lowest price during the day.

---

### Open

Opening price for the day.

---

### Close

Closing price for the day.

Often used for analytics.

---

### Volume

Trading volume.

Units:

```
Coin traded volume
```

Some records contain:

```
0.0
```

Possible **data quality issue**.

---

### Marketcap

Total market capitalization.

Formula typically:

```
price × circulating_supply
```

Example:

```
89128128.86
```

---

# Data Quality Observations

Possible issues:

### 1 — Zero Volume

Some records:

```
Volume = 0
```

Could indicate:

• missing data
• inactive trading period

---

### 2 — String timestamp

Date stored as:

```
object (string)
```

Should be converted to:

```
timestamp
```

---

### 3 — File-per-coin pattern

This dataset structure is **not ideal for analytics**.

Needs transformation to:

```
single unified price dataset
```

---

# Recommended Bronze Schema

```
bronze.coins_prices
```

| column              | type      |
| ------------------- | --------- |
| coin_name           | string    |
| symbol              | string    |
| date                | timestamp |
| high                | double    |
| low                 | double    |
| open                | double    |
| close               | double    |
| volume              | double    |
| marketcap           | double    |
| source_file         | string    |
| ingestion_timestamp | timestamp |

---

# 2 — CUSTOMER MASTER DATA

Directory

```
customers/
```

File:

```
clients_master_data.csv
```

---

# File Format

CSV

Delimiter

```
,
```

---

# Schema

| Column                 | Type    | Description                |
| ---------------------- | ------- | -------------------------- |
| client_id              | string  | Unique customer identifier |
| name                   | string  | Customer first name        |
| surname                | string  | Customer last name         |
| country                | string  | Country                    |
| gender                 | string  | Gender                     |
| age                    | integer | Age                        |
| email                  | string  | Email                      |
| marital_status         | string  | Marital status             |
| has_children           | boolean | If customer has children   |
| economic_social_status | string  | Socioeconomic class        |
| income_eur_year        | integer | Annual income              |
| preferred_food         | string  | Lifestyle preference       |

---

# Example Record

```
client_id: cli_001_99
name: Andrés
surname: Fernández
country: Spain
gender: Male
age: 35
email: andres@email.com
marital_status: Married
has_children: True
economic_social_status: Middle class
income_eur_year: 67179
preferred_food: Home cook
```

---

# Column Description

### client_id

Primary key.

Format:

```
cli_XXX_99
```

Example:

```
cli_001_99
cli_032_99
```

Used as **foreign key in trades dataset**.

---

### name / surname

Customer identity attributes.

---

### country

Customer residence.

Example:

```
Spain
France
Germany
```

---

### gender

Possible values:

```
Male
Female
```

---

### age

Integer age.

Example:

```
29
35
41
```

---

### email

Customer email address.

---

### marital_status

Possible values:

```
Single
Married
Divorced
```

---

### has_children

Boolean.

```
True
False
```

---

### economic_social_status

Socioeconomic classification.

Examples:

```
Lower class
Middle class
Upper class
```

---

### income_eur_year

Annual income in euros.

Example:

```
67179
58286
46918
```

---

### preferred_food

Lifestyle attribute.

Examples:

```
Fast food
Home cook
Restaurant lover
```

Used for **behavioral segmentation**.

---

# Data Quality Observations

Potential issues:

### 1 — No timestamp

Dataset lacks:

```
registration_date
```

Customer history cannot be tracked.

---

### 2 — Email uniqueness not guaranteed

Possible duplicates.

---

### 3 — Age static

Age should ideally be calculated from:

```
birthdate
```

---

# Recommended Silver Schema

```
silver.clean_customers
```

---

# 3 — TRADES DATA

Directory

```
trades/
```

Example files:

```
AAVE-USD_2025-06-16.csv
BTC-USD_2025-06-16.csv
DOT-USD_2026-02-22.csv
SOL-USD_2025-06-16.csv
```

Each file represents **a trading session for a coin pair on a specific date**.

---

# File Format

CSV

Delimiter:

```
;
```

Important: **NO HEADER ROW**

---

# Raw Schema

| Position | Column     | Type   | Description     |
| -------- | ---------- | ------ | --------------- |
| 0        | timestamp  | string | Trade timestamp |
| 1        | client_id  | string | Trader ID       |
| 2        | trade_type | string | buy or sell     |
| 3        | quantity   | float  | Quantity traded |
| 4        | price      | float  | Trade price     |
| 5        | pair       | string | Trading pair    |

---

# Example Record

```
2025-06-16 18:46:35;cli_07_99;buy;3535.00000;288.75;AAVE-USD
```

---

# Column Description

### timestamp

Trade execution time.

Format:

```
YYYY-MM-DD HH:MM:SS
```

Example:

```
2025-06-16 18:46:35
```

---

### client_id

Foreign key referencing:

```
customers.clients_master_data
```

Example:

```
cli_07_99
```

---

### trade_type

Trade direction.

Possible values:

```
buy
sell
```

---

### quantity

Amount traded.

Example:

```
3535.00000
44.00000
```

---

### price

Price per unit.

Example:

```
288.75
288.99
```

---

### pair

Trading pair.

Example:

```
BTC-USD
ETH-USD
SOL-USD
```

---

# Data Quality Observations

### 1 — Missing header

Requires schema definition during ingestion.

---

### 2 — No trade ID

Trades lack unique identifier.

Possible surrogate key:

```
hash(timestamp + client_id + pair)
```

---

### 3 — Pair redundancy

Pair name repeated in file name.

Example:

```
BTC-USD_2025-06-16.csv
```

---

# Recommended Bronze Schema

```
bronze.trades
```

| column              | type      |
| ------------------- | --------- |
| timestamp           | timestamp |
| client_id           | string    |
| trade_type          | string    |
| quantity            | double    |
| price               | double    |
| pair                | string    |
| source_file         | string    |
| ingestion_timestamp | timestamp |

---

# Dataset Relationships

```
customers
    |
    | client_id
    |
trades
    |
    | pair -> coin symbol
    |
coins
```

---

# Logical Data Model

```
dim_customer
    |
    | client_id
    |
fact_trades
    |
    | coin_symbol
    |
dim_coin
```

---

# Recommended Medallion Usage

### Bronze

Raw ingestion

```
bronze.customers
bronze.trades
bronze.coins_prices
```

---

### Silver

Clean data

```
silver.clean_customers
silver.clean_trades
silver.clean_prices
```

---

### Gold

Analytics model

```
dim_customer
dim_coin
dim_date
fact_crypto_market
```

Fact grain:

```
1 row = 1 customer trade
```

---

# Summary

| Dataset                | Type             | Purpose                   |
| ---------------------- | ---------------- | ------------------------- |
| coins_source_data_sets | Market data      | Historical crypto prices  |
| customers              | Master data      | Customer demographics     |
| trades                 | Transaction data | Customer trading activity |

