import os
import glob

from pyspark.sql import SparkSession, Row
from pyspark.sql.functions import current_timestamp, input_file_name, lit

# --------------------------------------------------
# Spark session
# --------------------------------------------------
spark = (
    SparkSession.builder
    .appName("LAB_5_ManTradeCoin_Bronze_Batch")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .getOrCreate()
)

# --------------------------------------------------
# Paths
# --------------------------------------------------
customers_path = "/home/jovyan/work/data/data_source/customers/clients_master_data.csv"
coins_path = "/home/jovyan/work/data/data_source/coins_source_data_sets/"
trades_path = "/home/jovyan/work/data/data_source/trades/"

bronze_base_path = "/home/jovyan/work/data/data_lake/bronze/"
bronze_customers_path = f"{bronze_base_path}customers/"
bronze_transactions_path = f"{bronze_base_path}transactions/"
bronze_coins_path = f"{bronze_base_path}coins/"

# --------------------------------------------------
# PII classification constants
# --------------------------------------------------
PII_COLUMNS = ["name", "surname", "email"]
SENSITIVE_COLUMNS = [
    "country",
    "gender",
    "age",
    "marital_status",
    "has_children",
    "economic_social_status",
    "income_eur_year",
    "preferred_food"
]

# --------------------------------------------------
# 1. Read customers WITHOUT schema enforcement
# --------------------------------------------------
df_customers = (
    spark.read
    .option("header", True)
    .option("inferSchema", False)
    .csv(customers_path)
    .withColumn("record_source", lit("customers_csv"))
    .withColumn("ingestion_timestamp", current_timestamp())
    .withColumn("source_file", input_file_name())
    .withColumn("contains_pii", lit(True))
    .withColumn("pii_columns", lit(",".join(PII_COLUMNS)))
    .withColumn("sensitive_columns", lit(",".join(SENSITIVE_COLUMNS)))
)

print("Customers preview")
df_customers.show(5, truncate=False)
df_customers.printSchema()
print("Customers count:", df_customers.count())

(
    df_customers.write
    .mode("overwrite")
    .parquet(bronze_customers_path)
)

print(f"Customers written to: {bronze_customers_path}")

# --------------------------------------------------
# 2. Read trades WITHOUT schema enforcement
# Only assign column names because source has no header
# --------------------------------------------------
df_trades = (
    spark.read
    .option("header", False)
    .option("sep", ";")
    .option("inferSchema", False)
    .csv(trades_path)
    .toDF(
        "trade_timestamp",
        "client_id",
        "transaction_type",
        "quantity",
        "price",
        "coin_pair"
    )
    .withColumn("record_source", lit("trades_csv"))
    .withColumn("ingestion_timestamp", current_timestamp())
    .withColumn("source_file", input_file_name())
)

print("Trades preview")
df_trades.show(5, truncate=False)
df_trades.printSchema()
print("Trades count:", df_trades.count())

(
    df_trades.write
    .mode("overwrite")
    .parquet(bronze_transactions_path)
)

print(f"Transactions written to: {bronze_transactions_path}")

# --------------------------------------------------
# 3. Read each coin CSV separately WITHOUT schema enforcement
# --------------------------------------------------
coin_files = glob.glob(f"{coins_path}*.csv")

for coin_file in coin_files:
    coin_name = os.path.splitext(os.path.basename(coin_file))[0].upper()

    df_coin = (
        spark.read
        .option("header", True)
        .option("inferSchema", False)
        .csv(coin_file)
        .withColumn("record_source", lit("coin_csv"))
        .withColumn("bronze_dataset", lit(coin_name))
        .withColumn("ingestion_timestamp", current_timestamp())
        .withColumn("source_file", input_file_name())
    )

    coin_output_path = f"{bronze_coins_path}{coin_name}/"

    print(f"Processing coin dataset: {coin_name}")
    df_coin.show(5, truncate=False)
    df_coin.printSchema()
    print(f"{coin_name} count:", df_coin.count())

    (
        df_coin.write
        .mode("overwrite")
        .parquet(coin_output_path)
    )

    print(f"Coin dataset written to: {coin_output_path}")

print("Bronze batch load completed successfully.")

# --------------------------------------------------
# 4. PII inventory table
# --------------------------------------------------
pii_inventory_rows = [
    Row(column_name="client_id", classification="LINK_KEY", action_in_silver="retain_normalized"),
    Row(column_name="name", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="surname", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="email", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="country", classification="QUASI_IDENTIFIER", action_in_silver="retain_or_generalize"),
    Row(column_name="gender", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="age", classification="QUASI_IDENTIFIER", action_in_silver="generalize_to_age_band"),
    Row(column_name="marital_status", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="has_children", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="economic_social_status", classification="SENSITIVE_ATTRIBUTE", action_in_silver="retain_or_generalize"),
    Row(column_name="income_eur_year", classification="SENSITIVE_ATTRIBUTE", action_in_silver="generalize_to_income_band"),
    Row(column_name="preferred_food", classification="SENSITIVE_ATTRIBUTE", action_in_silver="retain"),
]

df_customer_pii_inventory = spark.createDataFrame(pii_inventory_rows)

(
    df_customer_pii_inventory.write
    .mode("overwrite")
    .parquet("/home/jovyan/work/data/data_lake/bronze/metadata/customer_pii_inventory/")
)

print("PII inventory written to: bronze/metadata/customer_pii_inventory/")