# NightPulse — The Economics of Every Delivery Hour

**Experimentation-led profitability, unit-economics, and operational intelligence for Zippto's 10-minute late-night grocery launch.**

- **Live Dashboard (Public, No Login):** [https://nightpulse.streamlit.app/](https://nightpulse.streamlit.app/)
- **Executive PDF Report & 1-Page CFO Memo:** [`reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf`](https://github.com/THAKURSAHAB9910/nightpulse/blob/main/reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf)
- **Written Report (Markdown):** [`docs/CFO_REPORT.md`](docs/CFO_REPORT.md)
- **Author:** Vishesh Tomar

> **Project Summary (3 Lines):**  
> NightPulse audits 340,249 Zippto order rows across 16 weeks (316,981 delivered orders; fixing UTC timestamps, hidden duplicates, and +6h refund lags) to prove late-night fulfillment earns +₹45.87/order while under-utilized dark-store rent drives −₹24.36 net CM/order (−₹54.67 in Hyderabad). Across 42,000 randomized users, free delivery lifted 8-week night orders +14.85% (p = 1.66e-10) without daytime cannibalization, yet decayed to −0.03% by Week 16 while slashing variable margin/user −33.13%. Reinstating ₹25 pricing alongside hub consolidation swings 8-week night CM to +₹591,954 (all-city 2-hub reform)—delivered in a public Streamlit investigation app with a tool-grounded GenAI assistant (42/42 eval).

---

## Key Analytical Findings

1. **Fulfillment Makes Money; Empty Night Stores Lose It (`−₹24.36/order` Primary; `−₹34.44/order` 1P Sensitivity):** Before dark-store overhead, night orders earn `+₹45.87/order` in variable contribution. However, `₹2,060,800` in fixed night store rent (`16 stores × 56 nights × ₹2,300`) adds `₹70.23/order` overall—and `₹101.80/order` in Hyderabad.
2. **Free Delivery Lifted Trial Volume (+14.85%) But Failed on Margin (−33.13%) and Habit (−0.03% W16):** Weekly lift peaked at `+36.57%` in Week 9 and vanished by Week 16 (`p = 0.994`), while waiving the `₹25` delivery fee eroded `−₹12.73/user` in variable margin.
3. **Geography Dictates Strategy:** At Control's standard `₹25` fee, **Bengaluru** (`44.96` orders/store-night vs `39.1` break-even) turns profitable (`+₹4.88/order`) and **Mumbai** (`40.06/night`) nears break-even (`−₹3.71/order`), whereas **Gurugram (`−₹53.49/order`)** and **Hyderabad (`−₹54.67/order`)** require consolidating 4 stores down to 2 hubs per city.

---

## Verified 12 Challenge Answers (`sql/02_answer_12_questions.sql`)

| # | Question | Verified Answer |
|---|---|---|
| Q1 | Cleaned delivered orders across all 16 weeks | **316,981 delivered orders** |
| Q2 | Net GMV by city since launch, ranked | **#1 Bengaluru ₹32,123,771.74 \| #2 Mumbai ₹29,164,027.49 \| #3 Gurugram ₹17,017,372.66 \| #4 Hyderabad ₹16,815,852.52** |
| Q3 | Night order share since launch | **16.89%** (`29,343 / 173,726`) |
| Q4 | Night and day AOV (gross GMV) since launch | **Night: ₹475.08 \| Day: ₹575.30** |
| Q5 | Night and day on-time delivery % | **Night: 80.31% (15m SLA) \| Day: 66.58% (10m SLA)** |
| Q6 | Night and day contribution margin per order | **Night: −₹24.36 (1P: −₹34.44) \| Day: +₹94.88 (1P: +₹86.76)** |
| Q7 | City with most negative night CM per order | **Hyderabad** (`−₹54.67/order` primary; `−₹63.64/order` 1P) |
| Q8 | Night repeat customer rate | **85.72%** (`7,687 / 8,968`) |
| Q9 | Night and day refund rates (refunded GMV %) | **Night: 2.72% \| Day: 1.81%** |
| Q10 | Duplicate order rows removed | **3,702** (`1,133` exact + `2,569` cross-system/spelling) |
| Q11 | Raw rows stamped in UTC | **102,224** (`30.04%`, `legacy_pos`) |
| Q12 | RCT night orders/user & % lift | **0.7467 vs 0.6501 (+14.85% lift)** |

---

## Repository Structure

```text
nightpulse/
├── app.py                              # Streamlit multipage workspace entry point (Sections A–I)
├── requirements.txt                    # Pinned Python 3.11+ dependencies
├── .streamlit/config.toml              # Midnight Purple public UI theme configuration
├── .github/workflows/ci.yml            # CI: warehouse build, pytest, 42-question GenAI eval
├── sql/
│   ├── 01_clean_pipeline.sql           # DuckDB cleaning pipeline & UTC/+6h refund/duplicate audit
│   └── 02_answer_12_questions.sql      # Verified reproducible SQL for Q1–Q12 & unit economics
├── src/nightpulse/
│   ├── config.py                       # Financial & dataset configuration constants
│   ├── pipeline.py                     # Raw ingestion, canonical cleaning, DuckDB/Parquet warehouse
│   ├── questions.py                    # Programmatic Q1–Q12 runner & definitions
│   ├── financials.py                   # Net-GMV / 1P / Ex-Refund P&L and 896 store-night allocation
│   ├── experiment.py                   # 42k ITT RCT analysis, Welch CIs, balance & Holm/FDR tests
│   ├── cities.py                       # Four-city comparative economics & opportunity matrix
│   ├── customers.py                    # Repeat cohort overlap & order distribution
│   ├── operations.py                   # Hourly cost curves, SLA paradox, store-level breakdown
│   ├── simulator.py                    # Deterministic NightShift sensitivity engine
│   └── ai_assistant.py                 # 8-tool DuckDB-grounded GenAI assistant + fallback + guardrails
├── ui/
│   ├── theme.py                        # Midnight Purple CSS design system & glassmorphic KPI styling
│   ├── charts.py                       # Interactive Plotly visualizations with quadrant/threshold highlights
│   ├── illustrations.py                # Custom animated SVG storytelling artwork per section
│   └── sections/                       # Modular UI panels covering A–I workflows
├── scripts/
│   ├── build_warehouse.py              # Reproducible CLI warehouse builder
│   ├── generate_submission_outputs.py  # Generates CSV/JSON analytical tables
│   ├── generate_pdf_report.py          # Generates 4-page public executive PDF (Page 1 = CFO Memo)
│   └── run_genai_eval.py               # Runs 42-question grounded GenAI benchmark
├── reports/
│   └── NightPulse_CFO_Report_Vishesh_Tomar.pdf  # Final public PDF report (Page 1 = 1-Page CFO Memo)
├── docs/                               # Executive report, data dictionary, quality, lineage & methodology
├── evals/eval_questions.json           # 42 numerical grounding & abstention test cases
└── tests/                              # 16 automated unit, integration, and regression tests
```

---

## Application Modules (`app.py`)

- **A. Pulse Overview:** Headline verdict, 8 operational/financial KPIs, and 16-week margin trajectory.
- **B. Economics Explorer:** Interactive P&L waterfall, 3-basis refund sensitivities, and SQL traceability.
- **C. Experiment Lab:** Randomization & balance checks, ITT CIs, Holm/BH subgroup adjustments, Week 9–16 decay curve.
- **D. City Opportunity Matrix:** 4-city density vs margin quadrant + transparent weight-sensitivity controls.
- **E. Customer Behaviour:** Segment footprint, repeat order histogram, descriptive vs causal caveats.
- **F. Operations Intelligence:** 24-hour rider cost curve, 15m vs 10m SLA paradox, 16-store table.
- **G. NightShift Simulator:** Multi-lever sensitivity engine with Baseline, Upside Reform, and Downside benchmarks.
- **H. Evidence Desk:** All 12 answers, executable DuckDB SQL, cleaning funnel, store-night & `+6h` refund audit.
- **I. AI Research Assistant:** 8 controlled DuckDB tools, OpenAI + deterministic fallback, 5-part citations, abstention guardrails.

---

## Quickstart & Reproducibility

```bash
# 1. Install dependencies (Python 3.11+ / 3.12+)
pip install -r requirements.txt

# 2. Optional: configure OpenAI API key for live LLM synthesis
cp .env.example .env

# 3. Build DuckDB warehouse & verify all 12 SQL answers (auto-downloads competition ZIP if absent)
python scripts/build_warehouse.py

# 4. Run automated unit, integration, and regression tests (16 tests)
pytest -v

# 5. Run the 42-question GenAI grounding evaluation
python scripts/run_genai_eval.py

# 6. Launch NightPulse locally (opens without login)
streamlit run app.py
```

---

## Documentation Index

| Category | Document | Purpose |
|---|---|---|
| Executive Decision | [`reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf`](reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf) | Public 4-page PDF (Page 1 = 1-Page CFO Memo + 12 Qs & Investigation) |
| Executive Decision | [`docs/CFO_REPORT.md`](docs/CFO_REPORT.md) | Topic-first CFO Memorandum & complete humanized analysis |
| Data Engineering | [`docs/DATA_QUALITY_REPORT.md`](docs/DATA_QUALITY_REPORT.md) | Audit of UTC lag, hidden duplicates, test orders & `+6h` refunds |
| Data Engineering | [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) | Complete schema reference across raw CSVs and DuckDB tables |
| Data Engineering | [`docs/DATA_LINEAGE.md`](docs/DATA_LINEAGE.md) | End-to-end lineage from immutable raw files to metrics |
| Analytical Rigor | [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Financial accounting formulas, ITT rules & statistical test derivations |
| Analytical Rigor | [`docs/FEASIBILITY_AND_METHODOLOGY_REPORT.md`](docs/FEASIBILITY_AND_METHODOLOGY_REPORT.md) | Initial dataset feasibility & trap identification audit |
| GenAI & Engineering | [`docs/GENAI_EVAL_REPORT.md`](docs/GENAI_EVAL_REPORT.md) | Grounded evaluation results (`42/42` passing) |
| GenAI & Engineering | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System architecture & dataflow diagram |
| Review & QA | [`docs/RECRUITER_AUDIT_AND_MOCK_INTERVIEW.md`](docs/RECRUITER_AUDIT_AND_MOCK_INTERVIEW.md) | Independent technical review & Q&A defense |
