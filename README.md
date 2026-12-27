# NightPulse — The Economics of Every Delivery Hour

**Experimentation-led profitability, unit-economics, and operational intelligence for Zippto's 10-minute late-night grocery launch.**

**Live Interactive App:** [https://nightpulse.streamlit.app/](https://nightpulse.streamlit.app/) *(Public — opens without login)*  
**GitHub Repository:** [https://github.com/THAKURSAHAB9910/nightpulse](https://github.com/THAKURSAHAB9910/nightpulse)  
**Executive PDF Report (incl. 1-Page CFO Memo):** [NightPulse_CFO_Report_Vishesh_Tomar.pdf](https://github.com/THAKURSAHAB9910/nightpulse/blob/main/reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf)

> **Three-Line Competition Summary:**  
> NightPulse audits 340,249 Zippto order rows across 16 weeks (316,981 cleaned delivered orders) in DuckDB and SQL to separate genuine late-night demand (16.89% post-launch share) from unprofitable subsidy growth (−₹24.36/order night CM vs +₹94.88 day). Analyzing the 42,000-user randomized experiment proves free delivery lifted 8-week night orders +14.85% without day cannibalization, but its lift decayed to −0.03% by Week 16 while cutting variable margin per user by −33.13%. NightPulse pairs these verified findings with a four-city opportunity matrix, NightShift scenario simulator, and tool-grounded AI research assistant to prescribe a profitable turnaround (+₹591,954 8-week night CM under ₹25 pricing and Tier-2 hub consolidation).

**Author:** Vishesh Tomar (`thakursahab9910`)  
**Challenge:** India AI Open Round 2 — Data Analyst (GenAI)  

---

## Core Findings at a Glance

1. **Night Operations Lose Money Today (−₹24.36/order primary; −₹34.44/order 1P sensitivity):** Variable margin before dark-store rent is positive (+₹45.87/order), but `₹2,060,800` in fixed night store costs (`16 stores × 56 nights × ₹2,300`) adds `₹70.23/order`.
2. **Free Delivery Failed on Profit and Habit:** RCT lift spiked `+36.57%` in Week 9 and converged to `−0.03%` (`p = 0.994`) by Week 16, destroying `−₹12.73/user` (`−33.13%`) in variable contribution.
3. **Geography Separates Winners from Bleeders:** At Control's `₹25` delivery fee, **Bengaluru** (`44.96` orders/store-night vs `39.1` break-even) turns profitable (`+₹4.88/order`) and **Mumbai** (`40.06/night`) nears break-even (`−₹3.71/order`), whereas **Hyderabad (`−₹54.67/order`)** and **Gurugram (`−₹53.49/order`)** require hub consolidation.

---

## Verified 12 Challenge Answers

| # | Question | Verified Answer |
|---|---|---|
| Q1 | Cleaned delivered orders (16 weeks) | **316,981 delivered orders** |
| Q2 | Net GMV by city since launch (ranked) | **#1 Bengaluru ₹32,123,771.74 \| #2 Mumbai ₹29,164,027.49 \| #3 Gurugram ₹17,017,372.66 \| #4 Hyderabad ₹16,815,852.52** |
| Q3 | Night order share since launch | **16.89%** (`29,343 / 173,726`) |
| Q4 | Night & day AOV (gross GMV) | **Night: ₹475.08 \| Day: ₹575.30** |
| Q5 | Night & day on-time delivery % | **Night: 80.31% (15m SLA) \| Day: 66.58% (10m SLA)** |
| Q6 | Night & day CM per order | **Night: −₹24.36 (1P: −₹34.44) \| Day: +₹94.88 (1P: +₹86.76)** |
| Q7 | Worst night CM/order city | **Hyderabad** (`−₹54.67/order` primary; `−₹63.64/order` 1P) |
| Q8 | Night repeat customer rate | **85.72%** (`7,687 / 8,968`) |
| Q9 | Night & day refund rates (GMV %) | **Night: 2.72% \| Day: 1.81%** |
| Q10 | Duplicate order rows removed | **3,702** (`1,133` exact + `2,569` cross-system/spelling) |
| Q11 | Raw rows stamped in UTC | **102,224** (`legacy_pos`) |
| Q12 | RCT night orders/user & % lift | **0.7467 vs 0.6501 (+14.85% lift)** |

---

## Application Modules (`app.py`)

- **A. Pulse Overview:** Headline verdict, 8 operational/financial KPIs, 16-week margin trajectory.
- **B. Economics Explorer:** Interactive P&L waterfall, 3-basis refund sensitivities, SQL traceability.
- **C. Experiment Lab:** Randomization & balance checks, ITT CIs, Holm/BH subgroup adjustments, Week 9–16 decay curve.
- **D. City Opportunity Matrix:** 4-city density vs margin quadrant + transparent weight-sensitivity sliders.
- **E. Customer Behaviour:** Segment footprint, repeat order histogram, descriptive vs causal caveats.
- **F. Operations Intelligence:** 24-hour rider cost curve, 15m vs 10m SLA paradox, 16-store table.
- **G. NightShift Simulator:** Multi-lever sensitivity engine with Baseline/Upside/Downside benchmarks.
- **H. Evidence Desk:** All 12 answers, executable DuckDB SQL, cleaning funnel, store-night & `+6h` refund audit.
- **I. AI Research Assistant:** 8 controlled DuckDB tools, OpenAI + deterministic fallback, 5-part citations, abstention guardrails.

---

## Reproducibility & Local Setup

```bash
# 1. Install dependencies (Python 3.11+ / 3.12+)
pip install -r requirements.txt

# 2. Optional: configure OpenAI API key for live LLM synthesis
cp .env.example .env

# 3. Build DuckDB warehouse & verify all 12 SQL answers (auto-downloads public ZIP if absent)
python scripts/build_warehouse.py

# 4. Run automated unit, integration, and regression tests (16 tests)
pytest -v

# 5. Run the 42-question GenAI grounding evaluation
python scripts/run_genai_eval.py

# 6. Launch NightPulse locally (opens without login)
streamlit run app.py
```

---

## Project Structure & Documentation

- **SQL Pipeline & Queries:** [`sql/01_clean_pipeline.sql`](sql/01_clean_pipeline.sql), [`sql/02_answer_12_questions.sql`](sql/02_answer_12_questions.sql)
- **Analytical Core:** `src/nightpulse/` (`pipeline.py`, `questions.py`, `financials.py`, `experiment.py`, `cities.py`, `customers.py`, `operations.py`, `simulator.py`, `ai_assistant.py`)
- **Governance & Executive Reports:**
  - [`reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf`](reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf) *(Public PDF — Page 1 CFO Memo + Full 12-Question Report)*
  - [`docs/CFO_REPORT.md`](docs/CFO_REPORT.md)
  - [`docs/FEASIBILITY_AND_METHODOLOGY_REPORT.md`](docs/FEASIBILITY_AND_METHODOLOGY_REPORT.md)
  - [`docs/DATA_QUALITY_REPORT.md`](docs/DATA_QUALITY_REPORT.md)
  - [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md)
  - [`docs/DATA_LINEAGE.md`](docs/DATA_LINEAGE.md)
  - [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md)
  - [`docs/GENAI_EVAL_REPORT.md`](docs/GENAI_EVAL_REPORT.md) (`42/42` passing)
  - [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
  - [`docs/RECRUITER_AUDIT_AND_MOCK_INTERVIEW.md`](docs/RECRUITER_AUDIT_AND_MOCK_INTERVIEW.md)
