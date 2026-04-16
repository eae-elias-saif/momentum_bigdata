MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 9 — Producer Scripts

These scripts make the **LAB 9 environment behave like a real trading platform**, generating both **continuous streaming events** and **batch file drops**.

They are designed to work with the architecture already defined:

* streaming → **Spark Structured Streaming (socket)**
* batch files → **folder monitored by Spark**

Both scripts are **ready to copy-paste**.

---

# `trade_stream_producer.py`

Continuous streaming producer for Spark socket ingestion.

This script simulates **live trade events** and sends them through a socket so Spark can consume them with:

```
spark.readStream.format("socket")
```

### Ready-to-use script

```python
import socket
import time
import random
from datetime import datetime

HOST = "localhost"
PORT = 9999

coins = [
    "BTC_USD",
    "ETH_USD",
    "SOL_USD",
    "ADA_USD",
    "XRP_USD",
    "DOGE_USD",
    "BNB_USD",
    "AVAX_USD"
]

transaction_types = ["BUY", "SELL"]


def generate_client_id():
    return f"cli_{random.randint(1,150):03d}"


def generate_trade():
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    client_id = generate_client_id()
    trx_type = random.choice(transaction_types)
    quantity = round(random.uniform(0.01, 5.0), 4)
    price = round(random.uniform(10, 70000), 2)
    coin_pair = random.choice(coins)

    trade = f"{timestamp};{client_id};{trx_type};{quantity};{price};{coin_pair}"
    return trade


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(1)

    print(f"Trade streaming server running on {HOST}:{PORT}")
    print("Waiting for Spark streaming connection...")

    conn, addr = server.accept()
    print(f"Spark connected from {addr}")

    try:
        while True:
            trade = generate_trade()
            conn.send((trade + "\n").encode("utf-8"))
            print(trade)

            time.sleep(random.uniform(0.5, 2.0))

    except KeyboardInterrupt:
        print("Stopping producer...")
        conn.close()
        server.close()


if __name__ == "__main__":
    start_server()
```

---

# What this script produces

Example stream events:

```
2026-05-01T10:32:11;cli_023;BUY;0.45;45000;BTC_USD
2026-05-01T10:32:12;cli_117;SELL;1.21;3150;ETH_USD
2026-05-01T10:32:13;cli_042;BUY;0.09;0.41;DOGE_USD
```

Spark can split fields using `;`.

---

# `generate_random_trades.py`

Batch generator that creates **trade files** in:

```
data/data_source/trades/
```

This simulates:

* partner exchange feeds
* operational batch systems
* file-based ingestion pipelines

Spark will monitor this folder.

---

# Ready-to-use script

```python
import csv
import os
import random
import time
from datetime import datetime

OUTPUT_FOLDER = "/home/jovyan/work/data/data_source/trades"

coins = [
    "BTC_USD",
    "ETH_USD",
    "SOL_USD",
    "ADA_USD",
    "XRP_USD",
    "DOGE_USD",
    "BNB_USD",
    "AVAX_USD"
]

transaction_types = ["BUY", "SELL"]


def generate_client_id():
    return f"cli_{random.randint(1,150):03d}"


def generate_trade():
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    client_id = generate_client_id()
    trx_type = random.choice(transaction_types)
    quantity = round(random.uniform(0.01, 5.0), 4)
    price = round(random.uniform(10, 70000), 2)
    coin_pair = random.choice(coins)

    return [
        timestamp,
        client_id,
        trx_type,
        quantity,
        price,
        coin_pair
    ]


def generate_file():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    filename = f"trades_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(OUTPUT_FOLDER, filename)

    rows = random.randint(50, 200)

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f, delimiter=";")

        for _ in range(rows):
            writer.writerow(generate_trade())

    print(f"Generated file: {filepath} with {rows} trades")


def start_generator():
    print("Starting random trade generator...")
    print("Files will be written to:", OUTPUT_FOLDER)

    try:
        while True:
            generate_file()
            time.sleep(random.randint(10, 30))

    except KeyboardInterrupt:
        print("Stopping generator...")


if __name__ == "__main__":
    start_generator()
```

---

# Example generated CSV

```
2026-05-01T10:35:21;cli_018;BUY;0.45;45000;BTC_USD
2026-05-01T10:35:22;cli_044;SELL;1.21;3150;ETH_USD
2026-05-01T10:35:24;cli_111;BUY;0.09;0.41;DOGE_USD
```

(no header — consistent with your Bronze ingestion rules)

---

# How students run LAB 9

### Terminal 1 — start platform

```
docker compose up
```

---

### Terminal 2 — start streaming producer

```
python trade_stream_producer.py
```

---

### Terminal 3 — start batch generator

```
python generate_random_trades.py
```

---

### Terminal 4 — run Spark notebook

Students run:

```
LAB9_streaming_ingestion.ipynb
```

which:

* consumes the socket stream
* monitors `trades/`
* appends records into Bronze
* triggers Silver incremental
* refreshes Gold

---

# What students will observe

In real time they will see:

**streaming events**

```
BUY BTC_USD
SELL ETH_USD
BUY SOL_USD
```

and **batch file drops**

```
trades_20260501_103521.csv
trades_20260501_103540.csv
```

feeding the **same Bronze transaction table**.

---

# Why this is powerful for your course

This lab now demonstrates **three ingestion patterns used in real enterprise data platforms**:

| Pattern                          | Example              |
| -------------------------------- | -------------------- |
| streaming ingestion              | trading systems      |
| event-driven file ingestion      | partner data feeds   |
| medallion incremental processing | enterprise lakehouse |

Students will experience **real platform behavior**, not toy examples.