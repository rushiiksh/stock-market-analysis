"""
PYTHON ANALYSIS — Indian Stock Market EDA
Covers: Price trends, Returns, RSI, MACD, Correlation, Volatility, Sector
Outputs: PNG charts saved to python/charts/
"""

import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── Setup ───────────────────────────────────────────────────────────────────
BASE   = Path(__file__).resolve().parents[1]
DATA   = BASE / "data" / "stock_data.csv"
OUTDIR = str(BASE / "python" / "charts") + os.sep
os.makedirs(OUTDIR, exist_ok=True)

PALETTE = ["#1f77b4","#ff7f0e","#2ca02c","#d62728","#9467bd",
           "#8c564b","#e377c2","#7f7f7f","#bcbd22","#17becf"]
SECTOR_COLORS = {
    "Banking":"#1f77b4","IT":"#2ca02c","Energy":"#ff7f0e",
    "FMCG":"#9467bd","Telecom":"#d62728","Automobile":"#8c564b"
}

df = pd.read_csv(DATA, parse_dates=["Date"])
df.sort_values(["Symbol","Date"], inplace=True)
symbols  = sorted(df["Symbol"].unique())
sectors  = df[["Symbol","Sector"]].drop_duplicates()

print(f"Dataset: {len(df):,} rows | {df['Symbol'].nunique()} stocks | {df['Date'].min().date()} → {df['Date'].max().date()}")

# ════════════════════════════════════════════════════════════════════════════
# CHART 1 — Normalised Price Performance (all stocks, base=100)
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(14,6))
for i, sym in enumerate(symbols):
    sub = df[df.Symbol==sym].dropna(subset=["Close"])
    norm = sub["Close"] / sub["Close"].iloc[0] * 100
    ax.plot(sub["Date"], norm, label=sym, color=PALETTE[i], linewidth=1.5)

ax.axhline(100, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
ax.set_title("Normalised Price Performance (Base = 100)", fontsize=15, fontweight="bold")
ax.set_ylabel("Indexed Price (Base 100)", fontsize=11)
ax.set_xlabel("Date")
ax.legend(ncol=2, fontsize=9)
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUTDIR}01_normalised_price_performance.png", dpi=150)
plt.close()
print("✅ Chart 1 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 2 — Candlestick-style OHLC for RELIANCE (last 90 trading days)
# ════════════════════════════════════════════════════════════════════════════
rel = df[df.Symbol=="RELIANCE"].tail(90).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(14, 5))
for idx, row in rel.iterrows():
    color = "#26a69a" if row["Close"] >= row["Open"] else "#ef5350"
    ax.plot([idx, idx], [row["Low"], row["High"]], color=color, linewidth=0.8)
    ax.add_patch(plt.Rectangle((idx-0.3, min(row["Open"],row["Close"])),
                                0.6, abs(row["Close"]-row["Open"]),
                                color=color))

ax.plot(rel.index, rel["SMA_20"], color="orange", linewidth=1.3, label="SMA 20", linestyle="--")
ax.plot(rel.index, rel["SMA_50"], color="blue",   linewidth=1.3, label="SMA 50", linestyle=":")
ax.set_title("RELIANCE — OHLC Candlestick Chart (Last 90 Trading Days)", fontsize=13, fontweight="bold")
ax.set_ylabel("Price (₹)")
ax.legend()
ax.grid(True, alpha=0.3)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(
    lambda x, _: rel["Date"].iloc[int(x)].strftime("%b %y") if 0 <= int(x) < len(rel) else ""))
fig.tight_layout()
fig.savefig(f"{OUTDIR}02_reliance_candlestick.png", dpi=150)
plt.close()
print("✅ Chart 2 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 3 — RSI Panel for 4 stocks
# ════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(4, 1, figsize=(14, 12), sharex=False)
for ax, sym in zip(axes, ["TCS","HDFCBANK","SBIN","TATAMOTORS"]):
    sub = df[(df.Symbol==sym) & df.RSI_14.notna()].tail(200)
    ax.plot(sub["Date"], sub["RSI_14"], color="purple", linewidth=1.2)
    ax.axhline(70, color="red",   linestyle="--", linewidth=0.9, label="Overbought (70)")
    ax.axhline(30, color="green", linestyle="--", linewidth=0.9, label="Oversold (30)")
    ax.fill_between(sub["Date"], sub["RSI_14"], 70,
                    where=sub["RSI_14"]>=70, alpha=0.2, color="red")
    ax.fill_between(sub["Date"], sub["RSI_14"], 30,
                    where=sub["RSI_14"]<=30, alpha=0.2, color="green")
    ax.set_ylim(0, 100)
    ax.set_title(f"{sym} — RSI (14)", fontsize=11)
    ax.set_ylabel("RSI")
    ax.grid(True, alpha=0.3)

fig.suptitle("RSI Analysis — Overbought & Oversold Zones", fontsize=14, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUTDIR}03_rsi_analysis.png", dpi=150)
plt.close()
print("✅ Chart 3 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 4 — MACD Chart for TCS
# ════════════════════════════════════════════════════════════════════════════
tcs = df[(df.Symbol=="TCS") & df.MACD.notna()].tail(200).reset_index(drop=True)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), gridspec_kw={"height_ratios":[2,1]})

ax1.plot(tcs["Date"], tcs["Close"], color="navy", linewidth=1.5, label="Close")
ax1.set_title("TCS — Price & MACD", fontsize=13, fontweight="bold")
ax1.set_ylabel("Price (₹)")
ax1.legend(); ax1.grid(True, alpha=0.3)

ax2.plot(tcs["Date"], tcs["MACD"],        color="blue",  linewidth=1.2, label="MACD")
ax2.plot(tcs["Date"], tcs["MACD_Signal"], color="orange",linewidth=1.2, label="Signal")
hist = tcs["MACD"] - tcs["MACD_Signal"]
ax2.bar(tcs["Date"], hist,
        color=["#26a69a" if v>=0 else "#ef5350" for v in hist], alpha=0.6, label="Histogram")
ax2.axhline(0, color="black", linewidth=0.8)
ax2.set_ylabel("MACD")
ax2.legend(); ax2.grid(True, alpha=0.3)

fig.tight_layout()
fig.savefig(f"{OUTDIR}04_tcs_macd.png", dpi=150)
plt.close()
print("✅ Chart 4 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 5 — Returns Distribution (histogram + KDE)
# ════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 5, figsize=(18, 7))
for ax, sym in zip(axes.flatten(), symbols):
    sub = df[(df.Symbol==sym) & df.Daily_Return_Pct.notna()]["Daily_Return_Pct"]
    ax.hist(sub, bins=50, color="#1f77b4", alpha=0.6, density=True, edgecolor="none")
    sub.plot.kde(ax=ax, color="navy", linewidth=1.5)
    ax.axvline(0, color="red", linestyle="--", linewidth=0.8)
    ax.set_title(sym, fontsize=10, fontweight="bold")
    ax.set_xlabel("Daily Return %")
    ax.set_xlim(-6, 6)

fig.suptitle("Daily Returns Distribution per Stock", fontsize=14, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUTDIR}05_returns_distribution.png", dpi=150)
plt.close()
print("✅ Chart 5 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 6 — Correlation Heatmap of Daily Returns
# ════════════════════════════════════════════════════════════════════════════
pivot = df.pivot_table(index="Date", columns="Symbol", values="Daily_Return_Pct")
corr  = pivot.corr()

fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, ax=ax, annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, vmin=-0.2, vmax=1, linewidths=0.5, annot_kws={"size":9})
ax.set_title("Correlation of Daily Returns Between Stocks", fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUTDIR}06_correlation_heatmap.png", dpi=150)
plt.close()
print("✅ Chart 6 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 7 — Risk-Return Scatter (Volatility vs Avg Return)
# ════════════════════════════════════════════════════════════════════════════
stats = df.groupby("Symbol").agg(
    avg_return=("Daily_Return_Pct","mean"),
    volatility=("Daily_Return_Pct","std"),
    sector=("Sector","first")
).reset_index()

fig, ax = plt.subplots(figsize=(10, 7))
for _, row in stats.iterrows():
    color = SECTOR_COLORS.get(row["sector"], "gray")
    ax.scatter(row["volatility"], row["avg_return"]*100,
               color=color, s=150, zorder=3, edgecolors="white", linewidth=0.8)
    ax.annotate(row["Symbol"], (row["volatility"], row["avg_return"]*100),
                textcoords="offset points", xytext=(6,4), fontsize=9)

ax.axhline(0, color="gray", linestyle="--", linewidth=0.7)
ax.set_xlabel("Volatility (Std of Daily Returns)", fontsize=11)
ax.set_ylabel("Avg Daily Return (%)", fontsize=11)
ax.set_title("Risk-Return Scatter Plot", fontsize=13, fontweight="bold")
ax.grid(True, alpha=0.3)

# legend
from matplotlib.patches import Patch
handles = [Patch(color=c, label=s) for s,c in SECTOR_COLORS.items()]
ax.legend(handles=handles, title="Sector", fontsize=9)
fig.tight_layout()
fig.savefig(f"{OUTDIR}07_risk_return_scatter.png", dpi=150)
plt.close()
print("✅ Chart 7 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 8 — Sector Turnover (Bar)
# ════════════════════════════════════════════════════════════════════════════
sector_turn = df.groupby("Sector")["Turnover_Cr"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(sector_turn.index, sector_turn.values/1000,
              color=[SECTOR_COLORS.get(s,"gray") for s in sector_turn.index], edgecolor="white")
ax.bar_label(bars, fmt="%.0f K", fontsize=9, padding=4)
ax.set_title("Total Turnover by Sector (₹ Crores, 2022–2024)", fontsize=13, fontweight="bold")
ax.set_ylabel("Turnover (₹ Thousands Cr)")
ax.grid(True, axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUTDIR}08_sector_turnover.png", dpi=150)
plt.close()
print("✅ Chart 8 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 9 — Monthly Heatmap of Returns (RELIANCE)
# ════════════════════════════════════════════════════════════════════════════
rel = df[df.Symbol=="RELIANCE"].copy()
rel["Year"]  = rel["Date"].dt.year
rel["Month"] = rel["Date"].dt.month
monthly = rel.groupby(["Year","Month"])["Daily_Return_Pct"].mean().unstack(level=0)

fig, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(monthly, ax=ax, cmap="RdYlGn", center=0, annot=True, fmt=".2f",
            linewidths=0.5, cbar_kws={"label":"Avg Daily Return %"})
ax.set_yticklabels(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"], rotation=0)
ax.set_title("RELIANCE — Monthly Average Daily Return Heatmap", fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUTDIR}09_reliance_monthly_heatmap.png", dpi=150)
plt.close()
print("✅ Chart 9 saved")

# ════════════════════════════════════════════════════════════════════════════
# CHART 10 — Bollinger Band Chart (SBIN)
# ════════════════════════════════════════════════════════════════════════════
sbin = df[(df.Symbol=="SBIN") & df.BB_Upper.notna()].tail(150)
fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(sbin["Date"], sbin["Close"],    color="navy",  linewidth=1.5, label="Close")
ax.plot(sbin["Date"], sbin["BB_Upper"], color="red",   linewidth=1,   linestyle="--", label="Upper Band")
ax.plot(sbin["Date"], sbin["BB_Mid"],   color="orange",linewidth=1,   linestyle="--", label="Middle Band")
ax.plot(sbin["Date"], sbin["BB_Lower"], color="green", linewidth=1,   linestyle="--", label="Lower Band")
ax.fill_between(sbin["Date"], sbin["BB_Upper"], sbin["BB_Lower"], alpha=0.1, color="blue")
ax.set_title("SBIN — Bollinger Bands (Last 150 Days)", fontsize=13, fontweight="bold")
ax.set_ylabel("Price (₹)")
ax.legend(); ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUTDIR}10_sbin_bollinger_bands.png", dpi=150)
plt.close()
print("✅ Chart 10 saved")

print(f"\n🎉  All 10 charts saved to {OUTDIR}")
