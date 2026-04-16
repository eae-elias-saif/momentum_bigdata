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


# VERSION 2 — Use Visual Studio Code with Colab Compute

## What this version means

In this version, you write and manage the notebook from **Visual Studio Code**, but run notebook cells using **Colab-backed compute** or a **remote notebook compute flow** instead of your own laptop kernel.

Google indicates Colab is available in VS Code, and VS Code documents the ability to connect notebooks to an existing remote Jupyter server. ([colab.research.google.com][1])

---

## Important note before starting

There are two ideas that often get mixed together:

1. **Author in VS Code, run on a remote Jupyter kernel**
2. **Use Google Colab integration in VS Code**

The exact Colab UX can evolve over time, but the supported pattern is that VS Code notebooks can connect to remote notebook compute, and Google’s Colab materials indicate Colab is available in VS Code. ([colab.research.google.com][1])

So this README presents a practical VS Code workflow:

* create or open the notebook in VS Code
* install the required notebook extensions
* connect the notebook to the available Colab/remote compute option
* run the same LAB 4 notebook cells from VS Code

---

## Step 1 — Install Visual Studio Code extensions

### Action

In VS Code, install:

* **Jupyter**
* **Python**
* **Google Colab** extension if available in your environment

Google’s Colab page indicates Colab is available in VS Code, and VS Code’s documentation explains that Jupyter notebook support is provided natively through the Jupyter extension. ([colab.research.google.com][1])

### Expected outcome

VS Code is ready to open and run notebooks.

### Why it matters

Without notebook support, you cannot open `.ipynb` files or connect to notebook compute.

### Validate step

Open Extensions and confirm the extensions are installed.

### Must see

Jupyter notebook support active in VS Code.

### What you achieved

You prepared VS Code for notebook-based work.

---

## Step 2 — Create the LAB 4 notebook in VS Code

### Action

Create a notebook file, for example:

```text
lab_4_spark_fundamentals_colab.ipynb
```

### Expected outcome

A notebook opens in VS Code.

### Why it matters

This is the file where you will write the full LAB 4 content.

### Validate step

You should be able to add code and markdown cells.

### Must see

A notebook editor in VS Code.

### What you achieved

You created the working notebook.

---

## Step 3 — Connect the notebook to remote compute

### Action

In VS Code:

* open the notebook
* click the **kernel picker** in the top right
* choose the available **Colab** or **existing remote Jupyter** option
* authenticate or paste the remote server URL if prompted

VS Code’s documentation says you can connect to an existing Jupyter server from the kernel picker, select **Existing Jupyter Server**, and provide the running server URL including token information when needed. ([Visual Studio Code][2])

### Expected outcome

The notebook becomes attached to remote compute rather than your local Python environment.

### Why it matters

This is the key difference in Version 2: you author locally in VS Code, but execution happens on remote notebook compute.

### Validate step

Run:

```python
import sys
print(sys.executable)
```

and:

```python
from pyspark.sql import SparkSession
```

### Must see

The notebook runs code successfully on the selected remote kernel.

### What you achieved

You linked VS Code authoring to remote compute.

---

## Step 4 — Upload or make the CSV available to the remote runtime

### Action

Depending on the compute flow, do one of these:

* upload `clients_master_data.csv` through the notebook UI
* use a mounted Drive location
* copy the file into the working runtime path

A simple notebook-side upload pattern is:

```python
from google.colab import files
uploaded = files.upload()
```

### Expected outcome

The file becomes accessible to the notebook runtime.

### Why it matters

Your local laptop filesystem is not automatically the same as the remote compute filesystem.

### Validate step

```python
import os
os.listdir()
```

### Must see

`clients_master_data.csv`

### What you achieved

You aligned your dataset with the remote execution environment.

---

## Step 5 — Install PySpark on the remote notebook environment if needed

### Action

```python
!pip install pyspark -q
```

### Expected outcome

PySpark is available to the notebook runtime.

### Why it matters

Your remote notebook environment must contain the Spark Python package before the lab code can run.

### Validate step

```python
import pyspark
pyspark.__version__
```

### Must see

A valid PySpark version string.

### What you achieved

You enabled Spark execution on remote compute.

---

## Step 6 — Create Spark Session in the remote notebook runtime

### Action

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_4_ManTradeCoin_VSCode_Colab")
    .master("local[*]")
    .getOrCreate()
)
```

### Expected outcome

A local Spark session starts inside the remote notebook runtime.

### Why it matters

Even though you are using VS Code as the editor, Spark still runs inside the remote compute session.

### Validate step

```python
spark.version
spark.sparkContext.master
```

### Must see

A valid Spark session and `local[*]` or similar.

### What you achieved

You created Spark from VS Code while using remote notebook compute.

---

## Step 7 — Run the full LAB 4 notebook from VS Code

### Action

Run the same LAB 4 steps as in the normal notebook version, using the same code blocks and sequence.

### Recommended output path

Use a notebook-accessible path such as:

```python
output_path = "lab_4_output/clients_master_data_parquet"
```

or a Google Drive-backed path.

### Expected outcome

All LAB 4 transformations, SQL steps, joins, and RDD exercises run from VS Code.

### Why it matters

This gives you the stronger development experience of VS Code while still using remote notebook compute.

### Validate step

Confirm:

* data loads
* schema prints
* joins work
* SQL runs
* Parquet writes
* RDD averages compute

### Must see

Successful notebook cell execution in VS Code.

### What you achieved

You completed LAB 4 from VS Code without relying on your laptop as the execution engine.

---

# Recommended Code Adjustments for Both Colab Versions

## Use local notebook paths instead of Docker lab paths

Replace:

```python
file_path = "data/data_source/customers/clients_master_data.csv"
```

with:

```python
file_path = "clients_master_data.csv"
```

if the file is uploaded directly into the runtime.

---

## Use notebook output paths

Replace:

```python
output_path = "data/lab_4/clients_master_data_parquet"
```

with:

```python
output_path = "lab_4_output/clients_master_data_parquet"
```

or a Drive path such as:

```python
output_path = "/content/drive/MyDrive/mantradecoin/lab_4/clients_master_data_parquet"
```

---

# Which Version Should You Choose?

## Choose Version 1 if:

* you want the easiest setup
* you are teaching beginners
* you want everything inside the browser
* you do not need VS Code features

## Choose Version 2 if:

* you prefer VS Code editing
* you want a more professional notebook authoring experience
* you want to keep notebooks in a local repo while still using remote compute
* you are comfortable managing kernels and notebook connections

---

# Validation Checklist for Both Versions

At the end of the lab, validate:

```python
print("Spark master:", spark.sparkContext.master)
print("Rows:", df_clients_master_data.count())
print("Columns:", df_clients_master_data.columns)

df_clients_master_data.select("economic_social_status").distinct().show()

df_clients_master_data.select("age", "income_eur_year").describe().show()

print("Cached:", df_clients_master_data.is_cached)

print("RDD sample:", rdd_clients.take(3))
print("RDD grouped averages:", rdd_avg_income.collect())
```

You should confirm that:

* Spark session exists
* the CSV loads correctly
* the schema is valid
* `dfdataEconomic` is created
* joins run correctly
* SQL views work
* cache works
* Parquet is written
* RDD operations complete successfully

---

# What You Achieved

By completing either Colab version of LAB 4, you achieved the same core learning outcomes as the Docker-based Spark fundamentals lab:

* loaded a customer dataset into Spark
* explored schema and columns
* transformed and aggregated data
* created a reference DataFrame with explicit schema
* practiced join types
* ran Spark SQL
* cached and persisted data
* completed the full mandatory RDD sequence

---

# Next Session

**LAB 5 — ManTradeCoin: Medallion Design + Batch Bronze + Historic + Catalog + Schema**

In LAB 5, you will move from Spark fundamentals into the first real Data Lake layer design, using the concepts practiced in this lab as the base for Bronze ingestion and schema-preserving storage.

---

# Closing Message

This Google Colab edition gives you two practical ways to complete LAB 4 outside the LAB 3 Docker environment.

* **Version 1** is the fastest path for learning and classroom delivery.
* **Version 2** is closer to a developer workflow, where VS Code is your main editing tool and remote notebook compute runs the code.

This prepares you for the Medallion architecture work that starts in LAB 5.

[1]: https://colab.research.google.com/?hl=en-GB&utm_source=chatgpt.com "Welcome to Colab"
[2]: https://code.visualstudio.com/docs/datascience/jupyter-notebooks "Jupyter Notebooks in VS Code"
