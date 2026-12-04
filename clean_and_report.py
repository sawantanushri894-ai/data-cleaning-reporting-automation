from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).parent
RAW_FILE = BASE_DIR / "raw_data.csv"
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(exist_ok=True)


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    initial_rows = len(df)

    # 1. Remove duplicate rows
    df = df.drop_duplicates().copy()
    after_dedup_rows = len(df)

    # 2. Clean text columns: strip spaces, remove parenthetical notes, standardize case
    df["Client_Name"] = (
        df["Client_Name"]
        .astype(str)
        .str.replace(r"\s*\([^)]*\)", "", regex=True)
        .str.strip()
        .str.title()
    )
    df["Contact_Person"] = (
        df["Contact_Person"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    # 3. Split Dept_Region into Department and Region
    split_cols = (
        df["Dept_Region"]
        .astype(str)
        .str.strip()
        .str.split("_", n=1, expand=True)
    )
    df["Department"] = split_cols[0].str.strip().str.title()
    df["Region"] = (
        split_cols[1].fillna("Unknown").astype(str).str.strip().str.title()
        if split_cols.shape[1] > 1
        else "Unknown"
    )
    df = df.drop(columns=["Dept_Region"])

    # 4. Convert numeric fields safely and handle missing/invalid values
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")
    df["Cost"] = pd.to_numeric(df["Cost"], errors="coerce")

    missing_revenue = int(df["Revenue"].isna().sum())
    missing_cost = int(df["Cost"].isna().sum())

    df["Revenue"] = df["Revenue"].fillna(0.0)
    df["Cost"] = df["Cost"].fillna(0.0)
    df["Payment_Status"] = (
        df["Payment_Status"]
        .fillna("")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
        .str.title()
    )

    # 5. Calculate profit and safe profit margin (avoid division by zero)
    df["Profit"] = df["Revenue"] - df["Cost"]
    df["Profit_Margin_Pct"] = df.apply(
        lambda r: round((r["Profit"] / r["Revenue"]) * 100, 2)
        if r["Revenue"] > 0
        else 0.0,
        axis=1,
    )

    summary = {
        "initial_rows": initial_rows,
        "duplicates_removed": initial_rows - after_dedup_rows,
        "final_rows": len(df),
        "missing_revenue_filled_with_zero": missing_revenue,
        "missing_cost_filled_with_zero": missing_cost,
        "total_revenue": round(float(df["Revenue"].sum()), 2),
        "total_cost": round(float(df["Cost"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
    }
    return df, summary


def generate_reports(df: pd.DataFrame, summary: dict) -> None:
    df.to_csv(OUT_DIR / "cleaned_data.csv", index=False)

    dept_summary = df.groupby("Department", as_index=False)[["Revenue", "Profit"]].sum()

    lines = [
        "AUTOMATED DATA CLEANING & REPORTING SUMMARY",
        "=" * 45,
        f"Initial rows:           {summary['initial_rows']}",
        f"Duplicates removed:     {summary['duplicates_removed']}",
        f"Final clean rows:       {summary['final_rows']}",
        f"Revenue NaN -> 0.0:     {summary['missing_revenue_filled_with_zero']}",
        f"Cost NaN -> 0.0:        {summary['missing_cost_filled_with_zero']}",
        f"Total Revenue:          {summary['total_revenue']}",
        f"Total Cost:             {summary['total_cost']}",
        f"Total Profit:           {summary['total_profit']}",
        "",
        "DEPARTMENT BREAKDOWN",
        "-" * 45,
        dept_summary.to_string(index=False),
    ]
    (OUT_DIR / "automation_report.txt").write_text("\n".join(lines), encoding="utf-8")

    plt.figure(figsize=(8, 4.5))
    x = range(len(dept_summary))
    width = 0.38
    plt.bar([i - width / 2 for i in x], dept_summary["Revenue"], width=width, label="Revenue")
    plt.bar([i + width / 2 for i in x], dept_summary["Profit"], width=width, label="Profit")
    plt.xticks(list(x), dept_summary["Department"])
    plt.title("Revenue and Profit by Department")
    plt.ylabel("Amount")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT_DIR / "department_summary.png", dpi=150)
    plt.close()


def main() -> None:
    raw_df = pd.read_csv(RAW_FILE)
    cleaned_df, summary = clean_data(raw_df)
    generate_reports(cleaned_df, summary)
    print("Pipeline complete. Outputs saved to:", OUT_DIR)


if __name__ == "__main__":
    main()