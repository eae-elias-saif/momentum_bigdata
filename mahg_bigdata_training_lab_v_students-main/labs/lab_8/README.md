MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 8 — ManTradeCoin: Gold Layer, Analytics, SQL Access, Machine Learning, and BI Consumption

---

## Overview

LAB 8 is the point in the ManTradeCoin journey where the platform becomes a true **business-ready analytical environment**.

In previous labs, students built the foundations of the platform:

* Bronze for raw ingestion
* Silver for trusted and standardized datasets
* Gold dimensions for analytical context

Now, in LAB 8, students move from preparing data to **using data with purpose**.

This lab shows how a modern data platform evolves from a technical storage structure into a real analytical ecosystem capable of supporting:

* star-schema modeling
* SQL analytics
* business reporting
* machine learning preparation
* dashboard consumption
* semantic analysis in Power BI

LAB 8 is divided into five parts. Each part builds on the previous one and expands the value of the Gold layer.

---

## LAB 8.1 — Gold Fact Tables and Strict Star Schema

### What happens in this part

In LAB 8.1, students build the **fact tables** of the Gold layer:

* `fact_customer_transaction`
* `fact_crypto_market`

This is the moment where the analytical model becomes complete.

The dimensions created previously in LAB 7 describe the business context, but the fact tables are what capture the measurable events of the business. In this lab, students define the central events that matter analytically:

* customer trading activity
* market observations for crypto assets

This part uses a **strict star-schema approach**. That means the fact tables are not treated as isolated datasets. They are explicitly connected to the dimensions through surrogate keys. Students must understand that the Gold layer is not just about storing clean data. It is about modeling business reality in a way that supports analysis.

For `fact_customer_transaction`, the model includes not only the customer and date dimensions, but also the related descriptive dimensions such as:

* economic segment
* country
* food preference
* marital status
* coin type

This makes the model richer, more reusable, and closer to what is expected in enterprise analytics.

### What students learn

Students learn:

* what a fact table is
* the difference between facts and dimensions
* how fact grain defines the meaning of a table
* why surrogate keys matter in dimensional modeling
* what a strict star schema looks like in practice
* how business measures are attached to analytical context

This part teaches students that analytics does not begin with dashboards. It begins with correct business modeling.

---

## LAB 8.2 — Exposing the Gold Layer Through Spark Thrift Server

### What happens in this part

In LAB 8.2, students expose the Gold layer through the **Apache Spark Thrift Server**, which implements the HiveServer2 protocol and makes Spark SQL available as a JDBC/ODBC endpoint.

This is a very important transition. Until now, students have mostly worked inside the platform itself. In this part, they learn how to make the platform consumable by external tools.

The Gold layer becomes accessible through SQL to tools such as:

* Power BI
* DBeaver
* Tableau
* SQL clients

This part introduces the idea that a data platform is not complete when the data is only available to engineers. It becomes valuable when analysts, BI developers, and business users can connect to it in a standard way.

Students also begin to see how enterprise analytical platforms commonly separate:

* storage
* transformation
* SQL access
* consumption

### What students learn

Students learn:

* what Spark Thrift Server is
* how Spark SQL can be exposed as a service
* why JDBC/ODBC access matters in real enterprises
* how analytical consumers connect to a platform
* how Gold tables become available for BI and reporting tools
* why SQL endpoints are a bridge between engineering and business consumption

This part teaches students that a data platform must be designed not only to process data, but also to serve it.

---

## LAB 8.3 — Analytical Tasks on Top of the Gold Layer

### What happens in this part

In LAB 8.3, students start using the Gold model for actual analytics.

They no longer focus only on building the model. Instead, they explore what can be done once the Gold layer is ready. This part introduces practical analytical tasks such as:

* KPI creation
* analytical views
* data marts
* cohort analysis
* customer 360 views
* export-ready datasets
* ranking tables
* segmentation datasets
* cross-domain analysis

This part is especially important because it helps students understand that a star schema is not an academic exercise. It is a working structure designed to enable many kinds of business outputs.

Here the Gold layer begins to behave like a real enterprise data product. Students see how the same underlying dimensions and facts can support many different analytical use cases without constantly redesigning the data model.

### What students learn

Students learn:

* how to use a Gold layer to answer business questions
* how to transform facts and dimensions into reusable outputs
* how to design marts and views for specific audiences
* how to produce analytical datasets from a shared model
* how conformed dimensions support multiple business use cases
* how one Gold model can serve reporting, audit, segmentation, and ad-hoc analysis

This part teaches students that the value of dimensional modeling appears when the business starts consuming and reusing it.

---

## LAB 8.4 — Machine Learning-Oriented Use of the Gold Layer

### What happens in this part

In LAB 8.4, the Gold layer is used as the basis for **Machine Learning preparation**.

Instead of stopping at reporting and dashboards, students now explore how the same facts and dimensions can support ML-related tasks such as:

* feature engineering
* behavioral datasets
* segmentation inputs
* classification targets
* regression datasets
* clustering datasets
* anomaly-oriented inputs
* recommendation-style interaction datasets

This is a powerful step because students begin to understand that Machine Learning does not start with the model. It starts with the data foundation.

A strong Gold layer makes it easier to create reliable, interpretable, and reusable ML-ready datasets. Because the Gold model already has trusted business structure, students can derive features and targets in a controlled and explainable way.

This part does not focus on advanced MLOps or deployment. Instead, it focuses on the analytical preparation needed before any serious model can exist.

### What students learn

Students learn:

* how a Gold layer supports ML use cases
* what feature engineering means in a business data platform
* how to prepare supervised and unsupervised learning datasets
* how to derive labels and behavioral signals from business facts
* why clean dimensions and facts are useful for ML preparation
* how analytics and ML share the same underlying data model

This part teaches students that modern data platforms must support both BI and ML, and that both depend on trusted analytical foundations.

---

## LAB 8.5 — Power BI, Dashboards, and DAX on Top of the Gold Layer

### What happens in this part

In LAB 8.5, students move from the platform and SQL side into the **business consumption layer**.

Using Power BI on top of the Gold model exposed through the Spark Thrift Server, students create:

* dashboard pages
* KPI cards
* trend reports
* segmentation visuals
* customer analysis pages
* market analysis pages
* cross-domain insights
* DAX measures for business logic

This is where the analytical model becomes visible to business stakeholders.

Students learn how a properly designed Gold star schema simplifies BI modeling. Because the dimensions and facts are already clean and structured, Power BI can be used to define relationships, measures, and report logic in a way that is aligned with the platform design.

This part also reinforces the idea that a data platform is not only about ingestion and transformation. It is also about business storytelling, decision support, and analytical communication.

### What students learn

Students learn:

* how to connect Power BI to the Gold layer
* how to model a star schema in Power BI
* how to create DAX measures for KPIs and trends
* how to design dashboards on top of conformed dimensions
* how to combine transaction and market facts in visuals
* how semantic models support business users and decision-making

This part teaches students that the Gold layer is the natural foundation for business intelligence and executive analytics.

---

## What LAB 8 Achieves as a Whole

Taken together, LAB 8 transforms the ManTradeCoin platform into a complete analytical foundation.

By the end of the lab, students will have seen how the same Gold layer can support:

* dimensional modeling
* SQL consumption
* analytical outputs
* machine learning preparation
* dashboarding and BI

This is one of the most important lessons in the course: a strong enterprise data platform should not create separate disconnected worlds for engineers, analysts, and data scientists. A well-designed Gold layer can serve all of them.

LAB 8 also helps students understand the full logical flow of a modern analytical platform:

1. raw data is ingested
2. trusted datasets are standardized
3. dimensions and facts are modeled
4. SQL access is enabled
5. business analytics is produced
6. ML-ready datasets are derived
7. dashboards and semantic consumption are delivered

That sequence is extremely close to what happens in real enterprise environments.

---

## Why LAB 8 Matters

LAB 8 is the momentwhere students stop seeing the platform as only a technical system and begin to see it as a business capability.

It connects data engineering with:

* analytics
* machine learning
* reporting
* decision-making

It also prepares the class for the next major evolution of the platform.

Until this point, the work is mainly batch-oriented and model-oriented.

The next step will be to make the platform dynamic.

---

## Connection to LAB 9

LAB 9 will take the analytical foundation created in LAB 8 and connect it to **streaming and event-driven processing**.

Students will move from a batch analytical platform into a platform that can also react to:

* live transaction producers
* incoming trade files
* real-time and near-real-time data processing patterns

This means LAB 8 provides the analytical destination, while LAB 9 begins to transform the ingestion and processing side into something more continuous and event-driven.

In that sense:

* LAB 8 defines the analytical model and its business value
* LAB 9 begins to feed that model through streaming and event-driven mechanisms

---

## Final Message to Students

LAB 8 is not only about building tables.

It is about understanding how a modern data platform becomes useful.

A Gold layer is valuable because it allows data to be:

* understood
* queried
* reused
* analyzed
* visualized
* transformed into business decisions

That is why this lab is one of the most important in the course.

It brings together engineering, analytics, ML preparation, and BI into one coherent learning experience.

---
