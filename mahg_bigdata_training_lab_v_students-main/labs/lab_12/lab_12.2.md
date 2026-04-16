MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# Full ready-to-paste Python script for Gold Summary Export

## File — `runtime/rag/export_gold_summaries.py`

This script reads the ManTradeCoin Gold parquet tables using PySpark in local mode,
runs four aggregation blocks, and writes eight structured `.txt` summary files into
the `knowledge/` directory of the RAG runtime.

It is designed to run from the project root without Jupyter:

```bash
python runtime/rag/export_gold_summaries.py
```

Set `GOLD_BASE` if your data lake lives at a different path:

```bash
GOLD_BASE=/your/path/to/gold python runtime/rag/export_gold_summaries.py
```

---

```python
import os
from datetime import date
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GOLD_BASE = os.getenv(
    "GOLD_BASE",
    "/home/jovyan/work/data/data_lake/gold"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge"

RUN_DATE = date.today().isoformat()


# ---------------------------------------------------------------------------
# Spark session — local mode, no cluster required
# ---------------------------------------------------------------------------

def get_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("LAB_12_ManTradeCoin_Gold_Export")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.driver.memory", "2g")
        .getOrCreate()
    )


# ---------------------------------------------------------------------------
# Helper — write a summary file
# ---------------------------------------------------------------------------

def write_summary(domain: str, filename: str, lines: list) -> None:
    out_dir = KNOWLEDGE_BASE / domain
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / filename
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Written: {out_path}")


# ---------------------------------------------------------------------------
# Block 1 — Market summaries
# ---------------------------------------------------------------------------

def export_market_summaries(spark: SparkSession) -> None:

    fact_market = spark.read.parquet(f"{GOLD_BASE}/fact_crypto_market")
    dim_coin = spark.read.parquet(f"{GOLD_BASE}/dim_coin_type")

    df = fact_market.join(dim_coin, "coin_type_sk", "left")

    # --- File 1: coin_volatility_report.txt ---

    volatility = (
        df.groupBy("coin_symbol")
        .agg(
            F.round(F.stddev("price_close"), 2).alias("price_stddev"),
            F.round(F.avg("intraday_range"), 2).alias("avg_intraday_range"),
            F.round(F.avg("daily_price_change_pct"), 4).alias("avg_daily_change_pct"),
            F.count("*").alias("observation_days"),
        )
        .orderBy(F.col("price_stddev").desc())
        .limit(10)
        .collect()
    )

    lines = [
        f"[DOMAIN: market | GENERATED: {RUN_DATE}]",
        "TITLE: Coin Volatility Report",
        "",
        "This report summarizes price volatility indicators per coin derived from the Gold market fact table.",
        "",
        "Top 10 coins by price standard deviation (closing price):",
        "",
    ]
    for row in volatility:
        lines.append(
            f"  {row['coin_symbol']}: price_stddev={row['price_stddev']} USDT, "
            f"avg_intraday_range={row['avg_intraday_range']} USDT, "
            f"avg_daily_change={row['avg_daily_change_pct']}%, "
            f"observed over {row['observation_days']} days."
        )
    lines += [
        "",
        "Interpretation: Coins with higher price_stddev and avg_intraday_range represent",
        "greater uncertainty for traders and higher exposure for concentrated portfolios.",
        "",
        "SOURCE: fact_crypto_market JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("market", "coin_volatility_report.txt", lines)

    # --- File 2: market_trend_summary.txt ---

    trend = (
        df.groupBy("coin_symbol")
        .agg(
            F.round(F.avg("price_close"), 2).alias("avg_close_price"),
            F.round(F.sum("daily_price_change"), 2).alias("cumulative_price_change"),
            F.round(F.avg("daily_price_change_pct"), 4).alias("avg_daily_pct"),
            F.round(F.avg("volume"), 2).alias("avg_volume"),
        )
        .collect()
    )

    best = sorted(trend, key=lambda r: r["avg_daily_pct"] or 0, reverse=True)[:5]
    worst = sorted(trend, key=lambda r: r["avg_daily_pct"] or 0)[:5]

    lines = [
        f"[DOMAIN: market | GENERATED: {RUN_DATE}]",
        "TITLE: Market Trend Summary",
        "",
        "This report summarizes cumulative and average price performance per coin.",
        "",
        "Best performing coins (highest avg daily price change %):",
        "",
    ]
    for row in best:
        lines.append(
            f"  {row['coin_symbol']}: avg_daily_pct={row['avg_daily_pct']}%, "
            f"avg_close={row['avg_close_price']} USDT, avg_volume={row['avg_volume']}."
        )
    lines += ["", "Worst performing coins (lowest avg daily price change %):", ""]
    for row in worst:
        lines.append(
            f"  {row['coin_symbol']}: avg_daily_pct={row['avg_daily_pct']}%, "
            f"cumulative_change={row['cumulative_price_change']} USDT."
        )
    lines += [
        "",
        "SOURCE: fact_crypto_market JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("market", "market_trend_summary.txt", lines)


# ---------------------------------------------------------------------------
# Block 2 — Portfolio summaries
# ---------------------------------------------------------------------------

def export_portfolio_summaries(spark: SparkSession) -> None:

    fact_tx = spark.read.parquet(f"{GOLD_BASE}/fact_customer_transaction")
    dim_customer = spark.read.parquet(f"{GOLD_BASE}/dim_customer")
    dim_coin = spark.read.parquet(f"{GOLD_BASE}/dim_coin_type")

    df = (
        fact_tx
        .join(dim_customer, "customer_sk", "left")
        .join(dim_coin, "coin_type_sk", "left")
    )

    # --- File 3: customer_trading_activity.txt ---

    activity = (
        df.groupBy("customer_id", "full_name")
        .agg(
            F.count("*").alias("total_trades"),
            F.round(F.sum("gross_value"), 2).alias("total_gross_value"),
            F.round(F.avg("unit_price"), 2).alias("avg_unit_price"),
            F.countDistinct("coin_symbol").alias("distinct_coins_traded"),
        )
        .orderBy(F.col("total_trades").desc())
        .limit(10)
        .collect()
    )

    lines = [
        f"[DOMAIN: portfolio | GENERATED: {RUN_DATE}]",
        "TITLE: Customer Trading Activity Report",
        "",
        "This report summarizes the top 10 most active customers by number of trades.",
        "",
        "Top 10 most active customers:",
        "",
    ]
    for row in activity:
        lines.append(
            f"  {row['full_name']} (ID: {row['customer_id']}): "
            f"{row['total_trades']} trades, "
            f"total_gross_value={row['total_gross_value']} USDT, "
            f"avg_unit_price={row['avg_unit_price']} USDT, "
            f"distinct_coins={row['distinct_coins_traded']}."
        )
    lines += [
        "",
        "Customers with fewer distinct coins traded may carry higher concentration risk.",
        "",
        "SOURCE: fact_customer_transaction JOIN dim_customer JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("portfolio", "customer_trading_activity.txt", lines)

    # --- File 4: coin_exposure_summary.txt ---

    exposure = (
        df.groupBy("coin_symbol")
        .agg(
            F.count("*").alias("total_trades"),
            F.countDistinct("customer_id").alias("unique_customers"),
            F.round(F.sum("gross_value"), 2).alias("total_gross_value"),
            F.round(F.avg("gross_value"), 2).alias("avg_trade_value"),
        )
        .orderBy(F.col("total_trades").desc())
        .collect()
    )

    lines = [
        f"[DOMAIN: portfolio | GENERATED: {RUN_DATE}]",
        "TITLE: Coin Exposure Summary",
        "",
        "This report shows which coins are most actively traded across all customer portfolios.",
        "",
        "Coins ranked by total trades (portfolio exposure indicator):",
        "",
    ]
    for row in exposure:
        lines.append(
            f"  {row['coin_symbol']}: {row['total_trades']} trades, "
            f"{row['unique_customers']} unique customers, "
            f"total_gross_value={row['total_gross_value']} USDT, "
            f"avg_trade_value={row['avg_trade_value']} USDT."
        )
    lines += [
        "",
        "Coins with very high trade counts concentrated among few customers signal portfolio risk.",
        "",
        "SOURCE: fact_customer_transaction JOIN dim_customer JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("portfolio", "coin_exposure_summary.txt", lines)


# ---------------------------------------------------------------------------
# Block 3 — Risk summaries
# ---------------------------------------------------------------------------

def export_risk_summaries(spark: SparkSession) -> None:

    fact_tx = spark.read.parquet(f"{GOLD_BASE}/fact_customer_transaction")
    dim_customer = spark.read.parquet(f"{GOLD_BASE}/dim_customer")
    dim_coin = spark.read.parquet(f"{GOLD_BASE}/dim_coin_type")

    df = (
        fact_tx
        .join(dim_customer, "customer_sk", "left")
        .join(dim_coin, "coin_type_sk", "left")
    )

    # --- File 5: concentration_risk_report.txt ---
    # Customers whose trades in a single coin represent >= 60% of their total trades.

    customer_total = (
        df.groupBy("customer_id")
        .agg(F.count("*").alias("total_trades"))
    )
    customer_coin = (
        df.groupBy("customer_id", "full_name", "coin_symbol")
        .agg(F.count("*").alias("coin_trades"))
    )
    concentration = (
        customer_coin
        .join(customer_total, "customer_id")
        .withColumn(
            "concentration_pct",
            F.round(F.col("coin_trades") / F.col("total_trades") * 100, 1)
        )
        .filter(F.col("concentration_pct") >= 60)
        .orderBy(F.col("concentration_pct").desc())
        .limit(15)
        .collect()
    )

    lines = [
        f"[DOMAIN: risk | GENERATED: {RUN_DATE}]",
        "TITLE: Concentration Risk Report",
        "",
        "This report identifies customers with >= 60% of their trades in a single coin.",
        "High concentration in one asset exposes the customer to severe downside if that coin drops.",
        "",
        "HIGH CONCENTRATION ALERTS:",
        "",
    ]
    if concentration:
        for row in concentration:
            lines.append(
                f"  ALERT — {row['full_name']} (ID: {row['customer_id']}): "
                f"{row['concentration_pct']}% of trades are in {row['coin_symbol']} "
                f"({row['coin_trades']} out of {row['total_trades']} trades)."
            )
    else:
        lines.append("  No customers exceed the 60% single-coin concentration threshold.")
    lines += [
        "",
        "Recommendation: Customers above 60% single-coin exposure should be flagged for",
        "portfolio review and diversification advisory.",
        "",
        "SOURCE: fact_customer_transaction JOIN dim_customer JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("risk", "concentration_risk_report.txt", lines)

    # --- File 6: high_value_transaction_alerts.txt ---

    p95 = fact_tx.approxQuantile("gross_value", [0.95], 0.01)[0]

    high_value = (
        df.select(
            "transaction_id", "full_name", "customer_id",
            "coin_symbol", "transaction_type",
            "gross_value", "unit_price", "quantity"
        )
        .orderBy(F.col("gross_value").desc())
        .limit(10)
        .collect()
    )

    lines = [
        f"[DOMAIN: risk | GENERATED: {RUN_DATE}]",
        "TITLE: High-Value Transaction Alert Report",
        "",
        f"95th percentile gross_value threshold: {round(p95, 2)} USDT",
        "Transactions above this level represent outlier activity and may require review.",
        "",
        "Top 10 highest gross_value transactions on the platform:",
        "",
    ]
    for row in high_value:
        lines.append(
            f"  {row['transaction_type'].upper()} — {row['full_name']} (ID: {row['customer_id']}): "
            f"{row['quantity']} units of {row['coin_symbol']} at {row['unit_price']} USDT, "
            f"gross_value={row['gross_value']} USDT. (TX: {row['transaction_id']})"
        )
    lines += [
        "",
        "SOURCE: fact_customer_transaction JOIN dim_customer JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("risk", "high_value_transaction_alerts.txt", lines)


# ---------------------------------------------------------------------------
# Block 4 — Financial summaries
# ---------------------------------------------------------------------------

def export_financial_summaries(spark: SparkSession) -> None:

    fact_tx = spark.read.parquet(f"{GOLD_BASE}/fact_customer_transaction")
    dim_coin = spark.read.parquet(f"{GOLD_BASE}/dim_coin_type")
    dim_date = spark.read.parquet(f"{GOLD_BASE}/dim_date")

    df = (
        fact_tx
        .join(dim_coin, "coin_type_sk", "left")
        .join(dim_date, "date_sk", "left")
    )

    # --- File 7: platform_revenue_summary.txt ---

    monthly = (
        df.groupBy("year", "month")
        .agg(
            F.count("*").alias("total_trades"),
            F.round(F.sum("gross_value"), 2).alias("total_volume"),
            F.round(F.avg("gross_value"), 2).alias("avg_trade_value"),
            F.countDistinct("customer_sk").alias("active_customers"),
        )
        .orderBy("year", "month")
        .collect()
    )

    total_trades = sum(r["total_trades"] for r in monthly)
    total_volume = round(sum(r["total_volume"] for r in monthly), 2)

    lines = [
        f"[DOMAIN: financial | GENERATED: {RUN_DATE}]",
        "TITLE: Platform Revenue Summary",
        "",
        f"Total trades on platform: {total_trades}",
        f"Total trading volume (gross_value): {total_volume} USDT",
        "Note: Platform fees are typically 0.1–0.25% of gross_value.",
        "",
        "Monthly breakdown:",
        "",
    ]
    for row in monthly:
        lines.append(
            f"  {row['year']}-{str(row['month']).zfill(2)}: "
            f"{row['total_trades']} trades, "
            f"volume={row['total_volume']} USDT, "
            f"avg_trade={row['avg_trade_value']} USDT, "
            f"active_customers={row['active_customers']}."
        )
    lines += [
        "",
        "SOURCE: fact_customer_transaction JOIN dim_date JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("financial", "platform_revenue_summary.txt", lines)

    # --- File 8: top_coins_by_volume.txt ---

    coin_volume = (
        df.groupBy("coin_symbol")
        .agg(
            F.count("*").alias("total_trades"),
            F.round(F.sum("gross_value"), 2).alias("total_volume"),
            F.countDistinct("customer_sk").alias("unique_customers"),
            F.round(F.avg("unit_price"), 2).alias("avg_price"),
        )
        .orderBy(F.col("total_volume").desc())
        .collect()
    )

    lines = [
        f"[DOMAIN: financial | GENERATED: {RUN_DATE}]",
        "TITLE: Top Coins by Trading Volume (Fee Revenue Indicator)",
        "",
        "Coins generating the most trading volume are the primary contributors to platform fee revenue.",
        "At a 0.1% fee rate, total fee revenue = total_volume * 0.001.",
        "",
        "Coins ranked by total gross_value:",
        "",
    ]
    for row in coin_volume:
        estimated_fees = round((row["total_volume"] or 0) * 0.001, 2)
        lines.append(
            f"  {row['coin_symbol']}: total_volume={row['total_volume']} USDT, "
            f"estimated_fees={estimated_fees} USDT, "
            f"{row['total_trades']} trades, "
            f"{row['unique_customers']} unique customers, "
            f"avg_price={row['avg_price']} USDT."
        )
    lines += [
        "",
        "A small number of high-volume coins typically drive the majority of platform revenue.",
        "",
        "SOURCE: fact_customer_transaction JOIN dim_date JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform",
    ]
    write_summary("financial", "top_coins_by_volume.txt", lines)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    spark = get_spark()
    spark.sparkContext.setLogLevel("WARN")

    print("=== LAB 12 — Gold Summary Export ===\n")

    print("[1/4] Exporting market summaries...")
    export_market_summaries(spark)

    print("[2/4] Exporting portfolio summaries...")
    export_portfolio_summaries(spark)

    print("[3/4] Exporting risk summaries...")
    export_risk_summaries(spark)

    print("[4/4] Exporting financial summaries...")
    export_financial_summaries(spark)

    spark.stop()

    print("\n=== Export complete. Knowledge base enriched. ===")
    print("Next step: python runtime/rag/rag_index_build_or_load.py")
```
