# LAB 4 — ManTradeCoin: Spark Fundamentals with Customer Master Data  
## README — Google Colab Edition

This README explains **two ways** to run LAB 4 with **Google Colab**:

- **Version 1:** run the lab **directly inside Google Colab**
- **Version 2:** work from **Visual Studio Code** while using **Colab compute**

These two options are useful when you want to practice Spark fundamentals outside the LAB 3 Docker stack, while still keeping the same learning goals of LAB 4. Google documents Colab as a browser notebook environment with integrated collaboration and available compute, and Google also indicates Colab is available in VS Code. VS Code’s Jupyter support also documents how to connect a notebook to an existing remote Jupyter server.

---

## Lab Title

**LAB 4 — ManTradeCoin: Spark Fundamentals with Customer Master Data**

---

## Objective

The goal of this Google Colab edition is to complete the same LAB 4 Spark learning path using `clients_master_data.csv`, but with two alternative execution modes:

- a **fully browser-based Colab version**
- a **VS Code authoring workflow connected to Colab compute**

By the end of this lab, you will be able to:

- create a Spark session in Colab
- upload and read `clients_master_data.csv`
- inspect and transform data with Spark DataFrames
- create and join a business lookup DataFrame
- run SQL queries
- write Parquet output
- practice the mandatory RDD operations from LAB 4

---

## Pre-requisites

Before starting either version, make sure you have:

- a **Google account**
- access to **Google Colab**
- the file **`clients_master_data.csv`**
- basic Python notebook knowledge
- for Version 2, **Visual Studio Code** with notebook support

Google describes Colab as a notebook environment for executable code and collaboration, and VS Code documents native Jupyter notebook support plus remote Jupyter server connectivity.

---

## Dataset Used in This Lab

### File
```text
clients_master_data.csv
```

### Purpose

This dataset contains customer master data used to practice Spark fundamentals.

### Main fields

* `client_id`
* `name`
* `surname`
* `country`
* `gender`
* `age`
* `email`
* `marital_status`
* `has_children`
* `economic_social_status`
* `income_eur_year`
* `preferred_food`

### Why this dataset is useful for LAB 4

It includes:

* string fields
* numeric fields
* segmentation data
* customer-level information
* columns suitable for filtering, grouping, aggregation, SQL, and joins

---

# VERSION 1 — Run LAB 4 Directly in Google Colab

## What this version means

In this version, you do everything inside the **Colab browser notebook** itself:

* upload the CSV into the Colab runtime
* install PySpark in the notebook
* create the Spark session locally inside the Colab runtime
* run all DataFrame and RDD exercises there

This is the simplest Colab-based approach because it does not require Docker, Spark master, or external cluster setup.

---

## Version 1 Learning Result

At the end of this version, you will have completed LAB 4 in a fully self-contained notebook using Colab runtime resources.

---

## Step 1 — Open a new Google Colab notebook

### Action

Open Google Colab and create a new notebook.

### Expected outcome

A fresh notebook opens in your browser.

### Why it matters

This notebook becomes your LAB 4 workspace.

### Validate step

You should see:

* a notebook title at the top
* code cells ready to run

### Must see

A `.ipynb` style notebook interface in Colab.

### What you achieved

You created the workspace for the lab.

---

## Step 2 — Upload `clients_master_data.csv`

### Action

In Colab, upload the CSV file using the file panel or with Python:

```python
from google.colab import files
uploaded = files.upload()
```

### Expected outcome

The file is uploaded to the current Colab runtime.

### Why it matters

Colab runtimes are ephemeral, so your notebook needs the file in the active runtime before Spark can read it.

### Validate step

```python
import os
os.listdir()
```

### Must see

`clients_master_data.csv` listed in the current working directory.

### What you achieved

You made the dataset available to the notebook runtime.

---

## Step 3 — Install PySpark in Colab

### Action

```python
!pip install pyspark -q
```

### Expected outcome

PySpark installs into the notebook environment.

### Why it matters

Colab notebooks do not automatically provide a full Spark runtime for your custom lab workflow, so you install PySpark directly in the notebook.

### Validate step

```python
import pyspark
pyspark.__version__
```

### Must see

A PySpark version string.

### What you achieved

You prepared the Colab notebook to run Spark code.

---

## Step 4 — Create a Spark Session

### Action

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_4_ManTradeCoin_Colab")
    .master("local[*]")
    .getOrCreate()
)

spark
```

### Expected outcome

A Spark Session is created in local mode inside Colab.

### Why it matters

In this version, Colab is not connecting to your LAB 3 Spark cluster. Instead, Spark runs directly inside the notebook runtime with `local[*]`.

### Validate step

```python
spark.version
spark.sparkContext.master
```

### Must see

* a Spark version
* `local[*]` or similar local master output

### What you achieved

You started Spark successfully inside Colab.

---

## Step 5 — Read the CSV into `df_clients_master_data`

### Action

```python
df_clients_master_data = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv("clients_master_data.csv")
)
```

### Expected outcome

The dataset loads into a Spark DataFrame.

### Why it matters

This is the base DataFrame for the full lab.

### Validate step

```python
type(df_clients_master_data)
df_clients_master_data.count()
```

### Must see

A Spark DataFrame object and a row count.

### What you achieved

You loaded the customer master dataset into Spark.

---

## Step 6 — Run the full LAB 4 sequence in Colab

Use the same LAB 4 exercise list as in the Docker version, with the same DataFrame names:

* Create a Spark Session
* Read `clients_master_data.csv` into `df_clients_master_data`
* Show data
* Print schema
* List columns
* Create `dataEconomic`
* Define `StructType` schema
* Create `dfdataEconomic`
* Fix the economic bandwidth ranges
* Select columns
* Filter rows
* Add column
* Rename column
* Drop column
* Add duplicates
* Remove duplicates
* Group by aggregation
* Aggregations
* Sort data
* Join `df_clients_master_data` and `dfdataEconomic`
* Explain inner, left, right, outer joins
* Register temporary tables
* Run Spark SQL
* Cache data
* Write Parquet
* Count rows
* Distinct values
* Describe statistics
* RDD parallelize
* RDD take
* RDD map with lambda
* RDD filter with lambda
* Flip key/value
* groupByKey
* convert grouped values to list
* calculate average

### Important adjustment for Colab

In Colab, write Parquet to a notebook path such as:

```python
output_path = "lab_4_output/clients_master_data_parquet"
```

instead of:

```python
data/lab_4/clients_master_data_parquet
```

### Why it matters

Your LAB 3 Docker paths do not exist in standard Colab runtime, so use notebook-local paths.

---

## Step 7 — Optional: save outputs to Google Drive

### Action

Mount Google Drive:

```python
from google.colab import drive
drive.mount('/content/drive')
```

Then write Parquet to a Drive folder:

```python
output_path = "/content/drive/MyDrive/mantradecoin/lab_4/clients_master_data_parquet"
df_clients_master_data.write.mode("overwrite").parquet(output_path)
```

### Expected outcome

Your output survives after the Colab runtime ends.

### Why it matters

Colab runtimes are temporary, so writing only to local notebook storage may be lost when the session resets.

### Validate step

```python
import os
os.listdir("/content/drive/MyDrive/mantradecoin/lab_4")
```

### Must see

A Parquet output folder.

### What you achieved

You persisted your LAB 4 output beyond the live runtime.

---

## Version 1 Summary

### Best for

* students who want the easiest setup
* browser-only execution
* quick Spark practice
* running LAB 4 without Docker

### Trade-offs

* not connected to the LAB 3 Spark cluster
* local notebook Spark only
* runtime storage can be temporary unless saved to Drive

---

# Next Session

**LAB 5 — ManTradeCoin: Medallion Design + Batch Bronze + Historic + Catalog + Schema**

In LAB 5, you will move from Spark fundamentals into the first real Data Lake layer design, using the concepts practiced in this lab as the base for Bronze ingestion and schema-preserving storage.

---

# Closing Message

This Google Colab edition gives you two practical ways to complete LAB 4 outside the LAB 3 Docker environment.

* **Version 1** is the fastest path for learning and classroom delivery.

This prepares you for the Medallion architecture work that starts in LAB 5.
