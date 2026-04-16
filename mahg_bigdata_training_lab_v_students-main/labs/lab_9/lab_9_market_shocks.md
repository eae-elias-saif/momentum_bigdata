MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 9 — Market Shock Generator

With the **market shock generator**, students will see:

* sudden pumps
* sudden crashes
* abnormal volume
* volatility spikes
* outlier behavior in dashboards
* more interesting ML training data

Below is a **ready-to-copy-paste** script for:

# `generate_market_shocks.py`

This script creates special CSV files in the same `trades` folder, but with **extreme market conditions**.

It simulates events such as:

* panic selling
* aggressive buying
* flash crashes
* speculative pumps

These files can be processed by the same LAB 9 ingestion pipeline.

---

## Ready-to-use script

```python
import csv
import os
import random
import time
from datetime import datetime

OUTPUT_FOLDER = "/home/jovyan/work/data/data_source/trades"

COINS = {
    "BTC_USD": {"base_min": 35000, "base_max": 70000},
    "ETH_USD": {"base_min": 1800, "base_max": 4500},
    "SOL_USD": {"base_min": 40, "base_max": 250},
    "ADA_USD": {"base_min": 0.25, "base_max": 1.80},
    "XRP_USD": {"base_min": 0.35, "base_max": 2.50},
    "DOGE_USD": {"base_min": 0.05, "base_max": 0.80},
    "BNB_USD": {"base_min": 200, "base_max": 800},
    "AVAX_USD": {"base_min": 15, "base_max": 120},
}

SHOCK_TYPES = ["CRASH", "PUMP"]


def generate_client_id() -> str:
    return f"cli_{random.randint(1, 150):03d}"


def choose_shock_type() -> str:
    return random.choice(SHOCK_TYPES)


def choose_coin() -> str:
    return random.choice(list(COINS.keys()))


def generate_base_price(coin_pair: str) -> float:
    cfg = COINS[coin_pair]
    return round(random.uniform(cfg["base_min"], cfg["base_max"]), 2)


def generate_shocked_price(base_price: float, shock_type: str) -> float:
    if shock_type == "CRASH":
        # Drop between 15% and 55%
        multiplier = random.uniform(0.45, 0.85)
    else:
        # Pump between 20% and 120%
        multiplier = random.uniform(1.20, 2.20)

    shocked = base_price * multiplier
    return round(max(shocked, 0.0001), 4)


def generate_quantity(shock_type: str) -> float:
    if shock_type == "CRASH":
        # Panic sell / heavy liquidation volume
        return round(random.uniform(1.0, 25.0), 4)
    else:
        # Aggressive buying / strong speculative volume
        return round(random.uniform(0.5, 20.0), 4)


def generate_transaction_type(shock_type: str) -> str:
    if shock_type == "CRASH":
        # Mostly sells during crashes
        return random.choices(["SELL", "BUY"], weights=[85, 15], k=1)[0]
    else:
        # Mostly buys during pumps
        return random.choices(["BUY", "SELL"], weights=[85, 15], k=1)[0]


def generate_shock_trade(coin_pair: str, shock_type: str) -> list:
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    client_id = generate_client_id()
    transaction_type = generate_transaction_type(shock_type)
    quantity = generate_quantity(shock_type)

    base_price = generate_base_price(coin_pair)
    shocked_price = generate_shocked_price(base_price, shock_type)

    return [
        timestamp,
        client_id,
        transaction_type,
        quantity,
        shocked_price,
        coin_pair
    ]


def generate_shock_file() -> None:
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    shock_type = choose_shock_type()
    coin_pair = choose_coin()

    filename = (
        f"market_shock_{shock_type.lower()}_"
        f"{coin_pair.lower()}_"
        f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    )
    filepath = os.path.join(OUTPUT_FOLDER, filename)

    rows = random.randint(80, 250)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")

        for _ in range(rows):
            writer.writerow(generate_shock_trade(coin_pair, shock_type))

    print("=" * 80)
    print(f"Generated shock file: {filepath}")
    print(f"Shock type: {shock_type}")
    print(f"Coin: {coin_pair}")
    print(f"Rows: {rows}")
    print("=" * 80)


def start_generator() -> None:
    print("Starting market shock generator...")
    print(f"Output folder: {OUTPUT_FOLDER}")
    print("This script will generate random crash/pump files.")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            generate_shock_file()

            # Wait 30 to 90 seconds between shocks
            sleep_seconds = random.randint(30, 90)
            print(f"Waiting {sleep_seconds} seconds before next shock...\n")
            time.sleep(sleep_seconds)

    except KeyboardInterrupt:
        print("Stopping market shock generator...")


if __name__ == "__main__":
    start_generator()
```

---

# Why this script is useful

This script creates **extreme but plausible anomalies** in your trade flow.

The students can analyze:

* abnormal spikes in trade volume
* sudden price jumps or collapses
* outlier transactions
* volatility clustering
* bias in time windows
* anomaly detection opportunities

---

# Example generated file name

```text
market_shock_crash_btc_usd_20260314_113210.csv
```

or

```text
market_shock_pump_sol_usd_20260314_113455.csv
```

---

# Example generated rows

```text
2026-03-14T11:32:10;cli_021;SELL;12.4811;28750.4500;BTC_USD
2026-03-14T11:32:10;cli_108;SELL;8.2200;30110.1200;BTC_USD
2026-03-14T11:32:10;cli_056;SELL;16.0045;29540.3300;BTC_USD
```

or for a pump:

```text
2026-03-14T11:34:55;cli_091;BUY;4.2010;6120.8800;ETH_USD
2026-03-14T11:34:55;cli_018;BUY;6.8750;5984.4200;ETH_USD
2026-03-14T11:34:55;cli_132;BUY;3.1140;6401.7700;ETH_USD
```

---

# How to use it in LAB 9

Run it in another terminal:

```bash
python generate_market_shocks.py
```

This will drop special files into:

```text
/home/jovyan/work/data/data_source/trades/
```

Your existing batch ingestion process can then pick them up and move them to:

```text
/home/jovyan/work/data/data_source/trades_processed/
```

---

# What students will learn from this

This is especially valuable for:

### BI / dashboards

Students can visualize:

* biggest crash periods
* biggest pump periods
* shock concentration by coin
* abnormal buy/sell imbalance

### ML labs

Students can explore:

* anomaly detection
* outlier filtering
* volatility prediction
* regime change detection
* classification of pump vs crash behavior

### Data engineering

Students can validate:

* whether ingestion handles sudden spikes
* whether late batches affect aggregates
* whether downstream models remain stable

