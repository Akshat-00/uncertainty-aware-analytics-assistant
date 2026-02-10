# Uncertainty-Aware Analytics Assistant

A decision-support analytics system that analyzes business KPIs **while being explicitly honest about uncertainty**.

Instead of always producing confident conclusions, this assistant:
- computes KPIs using SQL and Python
- compares time periods (WoW / MoM)
- evaluates data reliability using simple, explainable rules
- **warns when conclusions are weak**
- **refuses to conclude when data is insufficient or misleading**

This project intentionally avoids complex machine learning.  
AI (LLMs) are treated as an **optional explanation layer**, not a calculation engine.

---

## Why This Project?

Most dashboards always give an answer — even when the data is:
- too small
- too noisy
- incomplete
- dominated by one-off spikes

This project explores a different idea:

> **Refusing to conclude is better than pretending to be confident.**

The goal is not prediction, but **responsible decision support**.

---

## What the System Does

At a high level, the assistant:
1. Loads daily business data (traffic, orders, revenue)
2. Computes KPIs for two comparable time periods
3. Evaluates data quality and reliability
4. Assigns one of three confidence states:
   - **OK** – conclusion is reasonably reliable
   - **WARN** – conclusion exists, but evidence is weak
   - **REFUSE** – insufficient data to draw a conclusion
5. Explains the result in plain English, including *why* confidence is limited

---

## Example Behaviors (Verified)

### ⚠️ WARN — Small but valid change
- Month-over-month revenue change: **−2.5%**
- Data volume is sufficient
- Change is small and may be normal variation

Result:
> The system reports the change but warns that it may not be meaningful.

---

### ⛔ REFUSE — Misleading high percentage
- Segment: APAC + Email + Category D
- Revenue change: **+190%**
- Only **9 orders** in total

Result:
> The system refuses to conclude, explaining that the sample size is too small and the signal is unreliable.

This is the core value of the project.

---

## Core Design Principles

### Separation of concerns
- SQL and Python handle **all calculations**
- Uncertainty is **rule-based and transparent**
- AI is optional and used **only for explanation**, never computation

### Explainability over sophistication
- No deep learning
- No black-box models
- Every decision can be explained in plain English

### Honest uncertainty
- The system must say *“I don’t know yet”* when appropriate

### Finishable scope
- Small, controlled dataset
- Clear rules
- End-to-end working system

---

## Data Overview

The project uses a **synthetic e-commerce dataset** designed to simulate realistic business behavior.

### Grain
One row represents **one day of business activity**, optionally broken down by:
- region
- channel
- product category

### Core variables
- `date` — day of activity
- `sessions` — website visits
- `orders` — completed purchases
- `revenue` — total sales value

### Why synthetic data?
- Full control over structure
- Ability to intentionally inject data quality problems
- Avoids licensing issues
- Enables testing of uncertainty and refusal behavior

Intentional issues added:
- Low-volume segments
- Missing days
- Promotional spike days

---

## Uncertainty Rules (Simplified)

The system evaluates each comparison using deterministic rules, including:

- **Minimum sample size**
  - Revenue / Orders require ≥ 30 orders
  - Conversion-based metrics require ≥ 1,000 sessions
- **Missing data coverage**
  - <80% days present → WARN
  - <60% days present → REFUSE
- **Volatility/noise**
  - High day-to-day variability triggers WARN
- **Outlier dominance**
  - If one day contributes >40% of total → WARN
- **Small change detection**
  - Changes within ±5% treated as tentative

All rules are explicit, inspectable, and explainable.

---

## Explanation Layer

The explanation layer receives a strict payload containing:
- KPI name
- time periods
- computed totals
- percent change
- uncertainty status and reasons

### Two modes

**1. Fallback explainer (default)**
- Fully deterministic
- No external APIs
- Always respects WARN / REFUSE

**2. LLM explainer (optional)**
- OpenAI integration (gated behind API key)
- Used only for wording, never logic
- Can be enabled without refactoring

The project remains complete and usable **without any paid API**.

---

## Running the Project

### 1. Set up the environment
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
### 2. Generate data
```bash
python generate_data.py
```

### 3. Run the Streamlit app
```bash
streamlit run app.py
```

### Tech Stack
- Python: pandas, numpy
- SQL: SQLite via SQLAlchemy
- App: Streamlit
- AI (optional): OpenAI API (explanation only)
