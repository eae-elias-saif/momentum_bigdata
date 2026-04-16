import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_5_ManTradeCoin_Bronze_Catalog")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

bronze_customers_path = "/home/jovyan/work/data/data_lake/bronze/customers/"
bronze_customers_pii_path = "/home/jovyan/work/data/data_lake/bronze/metadata/customer_pii_inventory/"
bronze_transactions_path = "/home/jovyan/work/data/data_lake/bronze/transactions/"
bronze_coins_base_path = "/home/jovyan/work/data/data_lake/bronze/coins/"

# --------------------------------------------------
# Create Bronze database
# --------------------------------------------------
spark.sql("CREATE DATABASE IF NOT EXISTS bronze")
spark.sql("SHOW DATABASES").show(truncate=False)

# --------------------------------------------------
# Load Bronze datasets
# --------------------------------------------------
df_bronze_customers = spark.read.parquet(bronze_customers_path)
df_bronze_transactions = spark.read.parquet(bronze_transactions_path)

# --------------------------------------------------
# Temp views for interactive exploration
# --------------------------------------------------
df_bronze_customers.createOrReplaceTempView("bronze_customers")
df_bronze_transactions.createOrReplaceTempView("bronze_transactions")

# --------------------------------------------------
# Database tables
# --------------------------------------------------
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.customers
    USING PARQUET
    LOCATION '{bronze_customers_path}'
""")

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.customer_pii_inventory
    USING PARQUET
    LOCATION '{bronze_customers_pii_path}'
""")

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.transactions
    USING PARQUET
    LOCATION '{bronze_transactions_path}'
""")

coin_dirs = [
    d for d in os.listdir(bronze_coins_base_path)
    if os.path.isdir(os.path.join(bronze_coins_base_path, d))
]

for coin_dir in coin_dirs:
    coin_path = os.path.join(bronze_coins_base_path, coin_dir)
    temp_view_name = f"bronze_coin_{coin_dir.lower()}"
    table_name = f"bronze.coin_{coin_dir.lower()}"

    df_coin = spark.read.parquet(coin_path)
    df_coin.createOrReplaceTempView(temp_view_name)

    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {table_name}
        USING PARQUET
        LOCATION '{coin_path}'
    """)

    print(f"Temp view created: {temp_view_name}")
    print(f"Catalog table created: {table_name}")

print("Tables inside bronze database:")
spark.sql("SHOW TABLES IN bronze").show(truncate=False)

print("Sample queries")
spark.sql("SELECT COUNT(*) AS total_customers FROM bronze.customers").show()
spark.sql("SELECT COUNT(*) AS total_transactions FROM bronze.transactions").show()