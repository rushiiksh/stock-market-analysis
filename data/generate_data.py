"""
DATA GENERATOR - Indian Stock Market Dataset
Generates 3 years of realistic synthetic stock data for 10 Nifty50 companies
"""

import pandas as pd
import numpy as np

np.random.seed(42)

STOCKS = {
    "RELIANCE":   {"sector": "Energy",      "base_price": 2400, "volatility": 0.018},
    "TCS":        {"sector": "IT",          "base_price": 3500, "volatility": 0.015},
    "HDFCBANK":   {"sector": "Banking",     "base_price": 1600, "volatility": 0.016},
    "INFY":       {"sector": "IT",          "base_price": 1450, "volatility": 0.017},
    "ICICIBANK":  {"sector": "Banking",     "base_price": 900,  "volatility": 0.019},
    "HINDUNILVR": {"sector": "FMCG",        "base_price": 2500, "volatility": 0.012},
    "SBIN":       {"sector": "Banking",     "base_price": 550,  "volatility": 0.022},
    "BHARTIARTL": {"sector": "Telecom",     "base_price": 800,  "volatility": 0.020},
    "WIPRO":      {"sector": "IT",          "base_price": 420,  "volatility": 0.018},
    "TATAMOTORS": {"sector": "Automobile",  "base_price": 600,  "volatility": 0.025},
}

def generate_price_series(base_price, volatility, n_days):
    returns = np.random.normal(0.0003, volatility, n_days)
    return base_price * np.exp(np.cumsum(returns))

holidays = pd.to_datetime([
    "2022-01-26","2022-03-18","2022-04-14","2022-08-15","2022-10-05","2022-10-26",
    "2023-01-26","2023-03-07","2023-03-30","2023-04-14","2023-08-15","2023-10-02",
    "2024-01-26","2024-03-25","2024-04-14","2024-08-15","2024-10-02",
])
trading_dates = pd.bdate_range("2022-01-01", "2024-12-31")
trading_dates = trading_dates[~trading_dates.isin(holidays)]
n_days = len(trading_dates)

all_rows = []
for symbol, info in STOCKS.items():
    close_prices = generate_price_series(info["base_price"], info["volatility"], n_days)
    for i, dt in enumerate(trading_dates):
        close  = round(close_prices[i], 2)
        open_  = round(close * np.random.uniform(0.990, 1.010), 2)
        high   = round(max(open_, close) * np.random.uniform(1.001, 1.025), 2)
        low    = round(min(open_, close) * np.random.uniform(0.975, 0.999), 2)
        volume = int(np.random.lognormal(mean=15, sigma=0.5))
        all_rows.append({
            "Date": str(dt.date()), "Symbol": symbol, "Sector": info["sector"],
            "Open": open_, "High": high, "Low": low, "Close": close,
            "Volume": volume, "Turnover_Cr": round(close * volume / 1e7, 2),
        })

df = pd.DataFrame(all_rows)

def add_indicators(g):
    g = g.sort_values("Date").copy()
    g["SMA_20"]  = g["Close"].rolling(20).mean().round(2)
    g["SMA_50"]  = g["Close"].rolling(50).mean().round(2)
    g["EMA_20"]  = g["Close"].ewm(span=20, adjust=False).mean().round(2)
    delta = g["Close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    g["RSI_14"] = (100 - 100/(1 + gain/loss.replace(0, np.nan))).round(2)
    ema12 = g["Close"].ewm(span=12, adjust=False).mean()
    ema26 = g["Close"].ewm(span=26, adjust=False).mean()
    g["MACD"]        = (ema12 - ema26).round(4)
    g["MACD_Signal"] = g["MACD"].ewm(span=9, adjust=False).mean().round(4)
    g["BB_Mid"]   = g["Close"].rolling(20).mean().round(2)
    g["BB_Upper"] = (g["BB_Mid"] + 2*g["Close"].rolling(20).std()).round(2)
    g["BB_Lower"] = (g["BB_Mid"] - 2*g["Close"].rolling(20).std()).round(2)
    g["Daily_Return_Pct"] = (g["Close"].pct_change()*100).round(4)
    def signal(row):
        if pd.isna(row["RSI_14"]) or pd.isna(row["MACD"]): return "HOLD"
        if row["RSI_14"] < 35 and row["MACD"] > row["MACD_Signal"]: return "BUY"
        if row["RSI_14"] > 65 and row["MACD"] < row["MACD_Signal"]: return "SELL"
        return "HOLD"
    g["Signal"] = g.apply(signal, axis=1)
    return g

df = df.groupby("Symbol", group_keys=False).apply(add_indicators)
df.reset_index(drop=True, inplace=True)

from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
out = BASE / "data" / "stock_data.csv"
df.to_csv(out, index=False)
print(f"✅  Saved {len(df):,} rows × {len(df.columns)} columns")
print("Columns:", df.columns.tolist())
