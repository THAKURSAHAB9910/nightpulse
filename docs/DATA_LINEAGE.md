# NightPulse — Data Lineage

This document traces the exact data flow from immutable raw source files to cleaned datasets, DuckDB analytical tables, verified competition answers, and downstream product components.

## Lineage Diagram

```mermaid
flowchart LR
    subgraph RAW["Raw Immutable Layer (data/raw/extracted)"]
        O["orders.csv (340,249 rows)"]
        C["customers.csv (42,000 rows)"]
        S["stores.csv (28 stores)"]
        R["riders.csv (240 riders)"]
        E["experiment_assignment.csv (42,000 users)"]
        CR["cost_rider_by_hour.csv (24 hours)"]
        CS["cost_sheet.json (margin & fixed rates)"]
    end

    subgraph CLEAN["Standardization & Audit (pipeline.py / 01_clean_pipeline.sql)"]
        TS["1. Normalize UTC (legacy_pos) -> IST (+05:30)"]
        CT["2. Canonicalize 13 city variants -> 4 cities"]
        DD["3. Deduplicate on order_id (-3,702 rows)"]
        TF["4. Filter is_test=True (-900 rows) + log audit"]
        RL["5. Link -R refunds -> parent DELIVERED orders (10,005)"]
    end

    subgraph DW["Analytical Warehouse (data/warehouse/nightpulse.duckdb)"]
        CD["clean_delivered_orders (316,981)"]
        CA["clean_orders_all_status (335,647)"]
        SG["store_night_grid (16 x 56 = 896 store-nights)"]
        EU["experiment_users (42,000 ITT users)"]
    end

    subgraph PROD["Verified Outputs & Product"]
        Q12["12 Business Answers (questions.py)"]
        MOD["Financial, Experiment, City, Customer, Ops, Simulator Engines"]
        AI["Grounded AI Assistant + 40-Q Eval Suite"]
        UI["NightPulse Streamlit + Plotly App"]
        CFO["CFO Executive Report"]
    end

    O --> TS --> CT --> DD --> TF --> RL
    RL --> CD
    TF --> CA
    S --> SG
    CD --> SG
    C --> EU
    E --> EU
    CD --> EU
    CR --> CD
    CS --> CD
    CS --> SG
    CD --> Q12
    SG --> Q12
    EU --> Q12
    Q12 --> MOD --> AI --> UI
    MOD --> CFO
```

## Storage Separation Rules
1. `data/raw/` is strictly read-only and never modified in place.
2. `data/cleaned/` holds normalized Parquet tables (`clean_delivered_orders.parquet`, `clean_orders_all_status.parquet`, `clean_refunds.parquet`, `store_night_grid.parquet`, `experiment_users.parquet`, `audit_summary.json`).
3. `data/warehouse/nightpulse.duckdb` exposes SQL-queryable views and tables so every metric in the UI Evidence Desk and CFO Report can be reproduced directly via SQL.
4. `outputs/` stores generated CSV/JSON tables for the 12 questions, financial sensitivities, experiment statistics, and GenAI evaluation benchmarks.
