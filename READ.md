# Automated Data Cleaning & Reporting Pipeline

## Overall Description
This project implements an automated **Data Cleaning & Reporting Pipeline** in Python using `pandas` and `matplotlib`. It takes a messy raw CSV dataset (`raw_data.csv`), applies deterministic preprocessing and validation rules, calculates key financial metrics safely, exports a clean dataset and text summary report, and generates a visual chart comparing revenue and profit by department.

---

## What Is Inside This Project

```text
data_cleaning_automation/
├── raw_data.csv               # Raw input dataset with duplicates, formatting issues, missing values, and invalid entries
├── clean_and_report.py        # Main Python script for cleaning, metric calculation, reporting, and chart generation
├── README.md                  # Project documentation, workflow explanation, and efficiency takeaways
└── output/                    # Auto-generated folder created when the script runs
    ├── cleaned_data.csv       # Deduplicated, standardized dataset with computed Profit and Profit_Margin_Pct
    ├── automation_report.txt  # Summary log of row counts, cleaning actions, totals, and department breakdown
    └── department_summary.png # Bar chart visualizing Revenue and Profit across departments