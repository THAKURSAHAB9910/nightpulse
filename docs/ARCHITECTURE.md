# NightPulse — System Architecture

## Architecture Overview

```mermaid
flowchart TB
    RAW["Immutable Raw Data (data/raw/extracted/*.csv + cost_sheet.json)"]
    SQL["DuckDB Pipeline & Queries (sql/01_clean_pipeline.sql, sql/02_answer_12_questions.sql)"]
    DW["Warehouse & Parquet (nightpulse.duckdb + data/cleaned/*.parquet)"]

    subgraph CORE["Analytical & DS Core (src/nightpulse/)"]
        Q["questions.py (12 Verified Answers)"]
        FIN["financials.py (P&L, Waterfall, Sensitivities)"]
        EXP["experiment.py (ITT, Welch, CIs, Holm/BH, Decay)"]
        CIT["cities.py (Benchmarks & Transparent Opportunity Matrix)"]
        CUS["customers.py (Segments & Repeat Frequency)"]
        OPS["operations.py (Hourly Cost, SLA Paradox, Store Grid)"]
        SIM["simulator.py (NightShift Scenario Engine)"]
    end

    subgraph GENAI["Grounded GenAI Layer"]
        TOOLS["8 Controlled Tool Interfaces"]
        LLM["OpenAI Function Calling (OPENAI_API_KEY) + Deterministic Fallback"]
        EVAL["42-Question Evaluation Benchmark (evals/eval_questions.json)"]
    end

    UI["NightPulse Streamlit + Plotly App (app.py + ui/)"]
    TESTS["Pytest Unit / Integration / Regression Suite (tests/)"]

    RAW --> SQL --> DW
    DW --> Q & FIN & EXP & CIT & CUS & OPS & SIM
    Q & FIN & EXP & CIT & CUS & OPS & SIM --> TOOLS --> LLM
    EVAL --> LLM
    Q & FIN & EXP & CIT & CUS & OPS & SIM --> UI
    LLM --> UI
    CORE --> TESTS
    GENAI --> TESTS
```

## Design Principles
- **Single Source of Analytical Truth:** All KPIs, tables, charts, Q1–Q12 answers, and GenAI tool payloads execute against the exact same DuckDB warehouse (`nightpulse.duckdb`).
- **Zero-Login Public Self-Bootstrapping:** When deployed cleanly (e.g., Streamlit Community Cloud) without committed raw CSVs, `pipeline.ensure_raw_data()` automatically downloads and checksum-validates `zippto_night_owl_v1.1.zip` from the official CloudFront URL and initializes DuckDB on first boot.
- **No-Hallucination AI Guardrails:** The LLM never performs math directly; every number originates from deterministic Python/DuckDB tool responses, accompanied by period, population, source, and caveat citations, plus explicit abstention for missing dimensions.
