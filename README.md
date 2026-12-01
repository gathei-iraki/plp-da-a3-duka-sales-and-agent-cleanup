# Duka Sales Exploration and Agent Data Cleanup

This repository contains two Week 3 analytics engagements. The Duka Electronics notebook explores 1,000 orders from January–June 2026, answers Tasks 1–8 with reproducible pandas analysis, exports the requested Premium online segment, and creates an Excel branch summary. The mobile-money notebook audits a deliberately unreliable transaction extract, applies the reusable `clean_agent_data()` pipeline, validates a left join to the agent register, produces county and weekly summaries, and closes with a six-dimension Data Quality Report and privacy guidance.

## Reproduce the work

Use Python 3 from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py
jupyter nbconvert --to notebook --execute --inplace duka_sales_exploration.ipynb
jupyter nbconvert --to notebook --execute --inplace agent_cleanup.ipynb
```

`generate_data.py` uses the fixed required seeds: 2026 for `duka_sales.csv` and 44 for `agents.csv` plus `agent_transactions.csv`. The three generated raw CSVs are intentionally ignored by Git. Run the Duka notebook first to recreate `outputs/premium_online_coast_capital.csv` and `excel/duka_branch_summary.xlsx`; run the agent notebook to recreate `outputs/agent_transactions_clean.csv`. Both committed notebooks have already been restarted and executed from top to bottom, so all reviewer-facing outputs are visible.

## Duka Executive Summary

- Duka Electronics recorded **KES 85,056,500** in revenue from **1,000** orders during January–June 2026.
- Nairobi led the network with **KES 27,992,500** from **327** orders.
- Laptop sales generated the most product revenue at **KES 20,735,000**, while smartphones led unit volume with **582** units.
- March was the strongest month at **KES 15,214,000**, which was **15.70%** above February's KES 13,149,500.
- The Premium online Nairobi/Mombasa segment contained **118** orders worth **KES 13,721,000**.

## Agent cleaning result

The raw transaction extract contains **612 rows**. Removing the **12 duplicate transaction IDs** leaves **600 cleaned rows**; the validated left join preserves all 600 rows and retains **7 transactions** with unknown agents under county `Unknown`. Missing or invalid amounts are imputed with transaction-type medians and marked by `amount_imputed`, while suspicious values remain available for review under `is_outlier`.

## Repository contents

- `duka_sales_exploration.ipynb` — inspection, derived columns, Tasks 3–8, interpretations and visible outputs.
- `agent_cleanup.ipynb` — audit, pipeline call, merge validation, summaries, export and final Data Quality Report.
- `cleaning_pipeline.py` — reusable transaction cleaning function and log.
- `excel/duka_branch_summary.xlsx` — `SUMIFS` ranking, `XLOOKUP` region field and branch/channel revenue table.
- `outputs/` — the two required committed data deliverables.
- `generate_data.py` — both fixed-seed raw-data generators.

Submit the repository URL on the PLP LMS by Sunday at 23:59 EAT.
