import pandas as pd
import numpy as np
from pathlib import Path


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_stock_data() -> pd.DataFrame:
    path = get_project_root() / "data" / "stock_data.csv"
    df = pd.read_csv(path, parse_dates=["Date"])
    df.sort_values(["Symbol", "Date"], inplace=True)
    return df


def compute_trend_score(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["Trend_Score"] = 50

    result["Trend_Score"] += np.where(result["Close"] > result["SMA_20"], 18, -10)
    result["Trend_Score"] += np.where(result["SMA_20"] > result["SMA_50"], 16, -8)
    result["Trend_Score"] += np.where(result["MACD"] > result["MACD_Signal"], 8, -5)
    result["Trend_Score"] += np.where(result["RSI_14"].between(35, 65), 8, 0)
    result["Trend_Score"] += np.where(result["Close"] > result["BB_Mid"], 5, 0)

    result["Trend_Score"] = result["Trend_Score"].fillna(50).clip(0, 100)

    conditions = [
        (result["Close"] > result["SMA_20"]) & (result["SMA_20"] > result["SMA_50"]),
        (result["Close"] > result["SMA_20"]),
        (result["Close"] < result["SMA_20"]) & (result["SMA_20"] < result["SMA_50"]),
        (result["Close"] < result["SMA_20"]),
    ]
    choices = ["Strong Uptrend", "Uptrend", "Strong Downtrend", "Downtrend"]
    result["Trend_Label"] = np.select(conditions, choices, default="Sideways")

    volatility = result["Daily_Return_Pct"].abs()
    result["Volatility_Label"] = np.where(volatility > volatility.median(), "High Volatility", "Normal Volatility")

    return result


def trending_stocks(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    last_date = df["Date"].max()
    latest = df[df["Date"] == last_date]
    summary = latest.groupby(["Symbol", "Sector"])[["Trend_Score"]].mean().reset_index()
    return summary.sort_values("Trend_Score", ascending=False).head(top_n)
