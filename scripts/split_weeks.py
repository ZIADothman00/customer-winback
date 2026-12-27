"""Split the original Excel file into one CSV per week (Monday to Sunday).

    python scripts/split_weeks.py

Source: Online Retail II, UCI Machine Learning Repository. Rows are not cleaned here.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
COLUMNS = ["invoice", "stock_code", "description", "quantity",
           "invoice_date", "unit_price", "customer_id", "country"]


def main():
    sheets = pd.read_excel(DATA / "source" / "online_retail_II.xlsx", sheet_name=None,
                           dtype={"Invoice": str, "StockCode": str, "Description": str})
    df = pd.concat(sheets.values(), ignore_index=True)
    df.columns = COLUMNS
    df["customer_id"] = df["customer_id"].astype("Int64")      # 13085, not 13085.0
    monday = (df["invoice_date"] - pd.to_timedelta(df["invoice_date"].dt.day_of_week, unit="D")).dt.date
    out = DATA / "incoming"
    out.mkdir(parents=True, exist_ok=True)
    weeks = 0
    for week, rows in df.groupby(monday):
        rows.to_csv(out / f"sales_week_{week}.csv", index=False)
        weeks += 1
    print(f"{len(df)} rows split into {weeks} weekly files")


if __name__ == "__main__":
    main()
