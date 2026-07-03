"""
SQL RUNNER — Loads CSV into SQLite, runs all analytical queries,
exports results to CSV files for Power BI / Excel use.
"""

import math
import sqlite3
import os
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "stock_data.csv"
DB   = BASE / "sql" / "stock_analysis.db"
OUT  = BASE / "sql" / "query_results"
OUT.mkdir(parents=True, exist_ok=True)

# ── Load CSV into SQLite ────────────────────────────────────────────────────
df = pd.read_csv(DATA)
con = sqlite3.connect(DB)
con.create_function("SQRT", 1, math.sqrt)
df.to_sql("stock_prices", con, if_exists="replace", index=False)
print(f"✅  Loaded {len(df):,} rows into SQLite")

# ── Define all queries ──────────────────────────────────────────────────────
QUERIES = {
    "01_records_per_stock": """
        SELECT Symbol, COUNT(*) AS trading_days
        FROM stock_prices GROUP BY Symbol ORDER BY trading_days DESC
    """,
    "02_latest_price": """
        SELECT Symbol, Sector, Close AS latest_close, Date
        FROM stock_prices
        WHERE Date = (SELECT MAX(Date) FROM stock_prices)
        ORDER BY Close DESC
    """,
    "03_total_return": """
        SELECT Symbol, Sector,
            ROUND(first_close,2) AS start_price,
            ROUND(last_close,2)  AS end_price,
            ROUND((last_close-first_close)/first_close*100,2) AS total_return_pct
        FROM (
            SELECT Symbol, Sector,
                FIRST_VALUE(Close) OVER (PARTITION BY Symbol ORDER BY Date)      AS first_close,
                FIRST_VALUE(Close) OVER (PARTITION BY Symbol ORDER BY Date DESC) AS last_close
            FROM stock_prices
        )
        GROUP BY Symbol ORDER BY total_return_pct DESC
    """,
    "04_best_worst_day": """
        SELECT Symbol,
            ROUND(MAX(Daily_Return_Pct),2) AS best_day_pct,
            ROUND(MIN(Daily_Return_Pct),2) AS worst_day_pct,
            ROUND(AVG(Daily_Return_Pct),4) AS avg_daily_return
        FROM stock_prices WHERE Daily_Return_Pct IS NOT NULL
        GROUP BY Symbol ORDER BY avg_daily_return DESC
    """,
    "05_sector_rsi": """
        SELECT Sector,
            ROUND(AVG(RSI_14),2)           AS avg_rsi,
            ROUND(AVG(Daily_Return_Pct),4) AS avg_daily_return,
            ROUND(AVG(Turnover_Cr),2)      AS avg_turnover_cr
        FROM stock_prices WHERE RSI_14 IS NOT NULL
        GROUP BY Sector ORDER BY avg_rsi DESC
    """,
    "06_signal_counts": """
        SELECT Symbol, Signal, COUNT(*) AS signal_count
        FROM stock_prices WHERE Signal != 'HOLD'
        GROUP BY Symbol, Signal ORDER BY Symbol, Signal
    """,
    "07_volatility": """
        SELECT Symbol, Sector,
            ROUND(AVG(Daily_Return_Pct),4) AS avg_return,
            ROUND(SQRT(AVG(Daily_Return_Pct*Daily_Return_Pct) -
                       AVG(Daily_Return_Pct)*AVG(Daily_Return_Pct)),4) AS volatility_std
        FROM stock_prices WHERE Daily_Return_Pct IS NOT NULL
        GROUP BY Symbol, Sector ORDER BY volatility_std DESC
    """,
    "08_monthly_avg": """
        SELECT Symbol, SUBSTR(Date,1,7) AS Year_Month,
            ROUND(AVG(Close),2)  AS avg_close,
            ROUND(AVG(Volume),0) AS avg_volume
        FROM stock_prices
        GROUP BY Symbol, Year_Month ORDER BY Symbol, Year_Month
    """,
    "09_sector_turnover": """
        SELECT Sector,
            ROUND(SUM(Turnover_Cr),2) AS total_turnover_cr,
            ROUND(AVG(Turnover_Cr),2) AS avg_daily_turnover
        FROM stock_prices GROUP BY Sector ORDER BY total_turnover_cr DESC
    """,
    "10_bollinger_breaks": """
        SELECT Date, Symbol, Close, BB_Upper,
            ROUND(Close-BB_Upper,2) AS above_upper_band
        FROM stock_prices
        WHERE Close > BB_Upper AND BB_Upper IS NOT NULL
        ORDER BY above_upper_band DESC LIMIT 30
    """,
}

# ── Run & Export ────────────────────────────────────────────────────────────
for name, sql in QUERIES.items():
    result = pd.read_sql_query(sql, con)
    path   = OUT / f"{name}.csv"
    result.to_csv(path, index=False)
    print(f"  📄 {name}.csv  ({len(result)} rows)")

con.close()
print("\n✅  All SQL queries executed and saved!")
