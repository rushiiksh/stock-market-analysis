"""
STREAMLIT DASHBOARD — Indian Stock Market Analysis
Run: streamlit run python/streamlit_app.py
"""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings

sys.path.append(str(Path(__file__).resolve().parent))
from data_utils import load_stock_data, compute_trend_score, trending_stocks

warnings.filterwarnings("ignore")

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Indian Stock Market Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-title {font-size:2.2rem; font-weight:800; color:#1F3864; margin-bottom:0;}
    .sub-title  {font-size:1rem;  color:#595959; margin-top:0;}
    .kpi-card   {background:#F0F4FF; border-radius:10px; padding:16px; text-align:center;}
    .kpi-value  {font-size:1.8rem; font-weight:700; color:#1F3864;}
    .kpi-label  {font-size:0.85rem; color:#666;}
    .section-hdr{font-size:1.2rem; font-weight:700; color:#2E75B6;
                 border-bottom:2px solid #2E75B6; padding-bottom:4px; margin:20px 0 10px 0;}
</style>
""", unsafe_allow_html=True)

# ── Load Data ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = load_stock_data()
    return compute_trend_score(df)

df = load_data()
symbols = sorted(df["Symbol"].unique())
sectors = sorted(df["Sector"].unique())

PALETTE = ["#1f77b4","#ff7f0e","#2ca02c","#d62728","#9467bd",
           "#8c564b","#e377c2","#7f7f7f","#bcbd22","#17becf"]
SYM_COLOR = dict(zip(symbols, PALETTE))

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/bull--v1.png", width=60)
    st.markdown("## 🏦 Stock Dashboard")
    st.markdown("---")
    selected_symbols = st.multiselect("Select Stocks", symbols, default=["RELIANCE","TCS","HDFCBANK"])
    selected_sector  = st.selectbox("Filter by Sector", ["All"] + sectors)
    selected_trends  = st.multiselect("Trend Type", sorted(df["Trend_Label"].unique()), default=sorted(df["Trend_Label"].unique()))
    selected_signal  = st.selectbox("Signal Filter", ["All", "BUY", "SELL", "HOLD"], index=0)
    date_range       = st.date_input("Date Range",
                                      value=[df["Date"].min().date(), df["Date"].max().date()],
                                      min_value=df["Date"].min().date(),
                                      max_value=df["Date"].max().date())
    st.markdown("---")
    st.caption("Data: Synthetic Nifty50 | 2022–2024")

# ── Filter ────────────────────────────────────────────────────────────────────
fdf = df.copy()
if selected_symbols:
    fdf = fdf[fdf["Symbol"].isin(selected_symbols)]
if selected_sector != "All":
    fdf = fdf[fdf["Sector"]==selected_sector]
if selected_trends:
    fdf = fdf[fdf["Trend_Label"].isin(selected_trends)]
if selected_signal != "All":
    fdf = fdf[fdf["Signal"]==selected_signal]
if len(date_range)==2:
    fdf = fdf[(fdf["Date"].dt.date>=date_range[0]) & (fdf["Date"].dt.date<=date_range[1])]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">📈 Indian Stock Market Analysis Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">10 Nifty50 Stocks  |  2022–2024  |  Technical Indicators: SMA, EMA, RSI, MACD, Bollinger Bands</p>', unsafe_allow_html=True)
st.markdown("---")

# ── KPI Row ───────────────────────────────────────────────────────────────────
total_rows  = len(fdf)
avg_close   = fdf["Close"].mean()
avg_rsi     = fdf["RSI_14"].dropna().mean()
buy_count   = (fdf["Signal"]=="BUY").sum()
avg_trend   = fdf["Trend_Score"].mean()

k1,k2,k3,k4,k5 = st.columns(5)
for col, label, value, fmt in [
    (k1, "Total Records", total_rows, f"{total_rows:,}"),
    (k2, "Avg Close (₹)", avg_close, f"₹{avg_close:,.2f}"),
    (k3, "Avg RSI", avg_rsi, f"{avg_rsi:.1f}"),
    (k4, "BUY Signals 🟢", buy_count, f"{buy_count:,}"),
    (k5, "Trend Score", avg_trend, f"{avg_trend:.1f}"),
]:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{fmt}</div>
            <div class="kpi-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.download_button(
    label="Download Filtered Data",
    data=fdf.to_csv(index=False).encode("utf-8"),
    file_name="filtered_stock_data.csv",
    mime="text/csv"
)

st.markdown("")

# ── Tab Layout ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Price Trends", "📉 Technical Indicators",
    "📦 Returns & Risk", "🏭 Sector Analysis", "🚦 Signals"
])

# ────────────── TAB 1: Price Trends ─────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-hdr">Top Trending Stocks</div>', unsafe_allow_html=True)
    top_trends = trending_stocks(df)
    st.dataframe(top_trends.set_index("Symbol"), use_container_width=True)
    st.bar_chart(top_trends.set_index("Symbol")["Trend_Score"])

    st.markdown('<div class="section-hdr">Normalized Price Performance</div>', unsafe_allow_html=True)
    syms_to_plot = selected_symbols if selected_symbols else symbols[:5]
    price_trends = {}
    dates = None
    for sym in syms_to_plot:
        sub = fdf[fdf.Symbol == sym].dropna(subset=["Close"])
        if len(sub) == 0:
            continue
        norm = sub["Close"] / sub["Close"].iloc[0] * 100
        price_trends[sym] = norm.values
        dates = sub["Date"].values

    if price_trends:
        trend_df = pd.DataFrame(price_trends, index=dates)
        st.line_chart(trend_df)

    st.markdown('<div class="section-hdr">Candlestick — Select Stock</div>', unsafe_allow_html=True)
    cs_sym = st.selectbox("Stock for Candlestick", syms_to_plot if syms_to_plot else symbols)
    cs_df  = df[df.Symbol == cs_sym].tail(60).reset_index(drop=True)
    fig2, ax2 = plt.subplots(figsize=(12,4))
    for idx, row in cs_df.iterrows():
        color = "#26a69a" if row["Close"] >= row["Open"] else "#ef5350"
        ax2.plot([idx, idx], [row["Low"], row["High"]], color=color, linewidth=0.8)
        ax2.add_patch(plt.Rectangle((idx-0.3, min(row["Open"], row["Close"])),
                                     0.6, abs(row["Close"]-row["Open"]), color=color))
    if cs_df["SMA_20"].notna().any():
        ax2.plot(cs_df.index, cs_df["SMA_20"], "orange", linewidth=1.2, linestyle="--", label="SMA20")
        ax2.plot(cs_df.index, cs_df["SMA_50"], "blue", linewidth=1.2, linestyle=":", label="SMA50")
    ax2.set_title(f"{cs_sym} — OHLC (Last 60 Trading Days)")
    ax2.set_ylabel("Price (₹)"); ax2.legend(); ax2.grid(True, alpha=0.3)
    st.pyplot(fig2); plt.close()

# ────────────── TAB 2: Technical Indicators ──────────────────────────────────
with tab2:
    ind_sym = st.selectbox("Select Stock", syms_to_plot if syms_to_plot else symbols, key="ind_sym")
    ind_df  = df[(df.Symbol==ind_sym) & df.RSI_14.notna()].tail(200)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-hdr">RSI (14-day)</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(7,3))
        ax.plot(ind_df["Date"], ind_df["RSI_14"], color="purple", linewidth=1.3)
        ax.axhline(70, color="red",   linestyle="--", linewidth=1, label="Overbought 70")
        ax.axhline(30, color="green", linestyle="--", linewidth=1, label="Oversold 30")
        ax.fill_between(ind_df["Date"], ind_df["RSI_14"], 70, where=ind_df["RSI_14"]>=70, alpha=0.15, color="red")
        ax.fill_between(ind_df["Date"], ind_df["RSI_14"], 30, where=ind_df["RSI_14"]<=30, alpha=0.15, color="green")
        ax.set_ylim(0,100); ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
        st.pyplot(fig); plt.close()

    with c2:
        st.markdown('<div class="section-hdr">MACD & Momentum</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(7,3))
        ax.plot(ind_df["Date"], ind_df["MACD"],        color="blue",   linewidth=1.2, label="MACD")
        ax.plot(ind_df["Date"], ind_df["MACD_Signal"], color="orange", linewidth=1.2, label="Signal")
        hist = ind_df["MACD"] - ind_df["MACD_Signal"]
        ax.bar(ind_df["Date"], hist, color=["#26a69a" if v>=0 else "#ef5350" for v in hist], alpha=0.5)
        ax.axhline(0, color="black", linewidth=0.7)
        ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
        st.pyplot(fig); plt.close()

    st.markdown('<div class="section-hdr">Bollinger Bands</div>', unsafe_allow_html=True)
    bb_df = df[(df.Symbol==ind_sym) & df.BB_Upper.notna()].tail(150)
    fig, ax = plt.subplots(figsize=(12,4))
    ax.plot(bb_df["Date"], bb_df["Close"],    color="navy",  linewidth=1.5, label="Close")
    ax.plot(bb_df["Date"], bb_df["BB_Upper"], color="red",   linestyle="--", linewidth=1, label="Upper")
    ax.plot(bb_df["Date"], bb_df["BB_Mid"],   color="orange",linestyle="--", linewidth=1, label="Mid")
    ax.plot(bb_df["Date"], bb_df["BB_Lower"], color="green", linestyle="--", linewidth=1, label="Lower")
    ax.fill_between(bb_df["Date"], bb_df["BB_Upper"], bb_df["BB_Lower"], alpha=0.07, color="blue")
    ax.legend(); ax.grid(True, alpha=0.3); ax.set_ylabel("Price (₹)")
    st.pyplot(fig); plt.close()

    st.markdown('<div class="section-hdr">Trend Score History</div>', unsafe_allow_html=True)
    trend_series = df[df.Symbol == ind_sym].set_index("Date")["Trend_Score"].tail(100)
    st.line_chart(trend_series)

# ────────────── TAB 3: Returns & Risk ────────────────────────────────────────
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-hdr">Returns Distribution</div>', unsafe_allow_html=True)
        ret_sym = st.selectbox("Stock", syms_to_plot if syms_to_plot else symbols, key="ret_sym")
        sub = df[(df.Symbol==ret_sym) & df.Daily_Return_Pct.notna()]["Daily_Return_Pct"]
        fig, ax = plt.subplots(figsize=(6,4))
        ax.hist(sub, bins=60, color="#1f77b4", alpha=0.6, density=True, edgecolor="none")
        sub.plot.kde(ax=ax, color="navy", linewidth=2)
        ax.axvline(0, color="red", linestyle="--")
        ax.axvline(sub.mean(), color="green", linestyle="--", label=f"Mean={sub.mean():.3f}%")
        ax.set_xlabel("Daily Return %"); ax.legend(fontsize=9)
        ax.set_title(f"{ret_sym} — Return Distribution")
        st.pyplot(fig); plt.close()

    with c2:
        st.markdown('<div class="section-hdr">Risk vs Return (All Stocks)</div>', unsafe_allow_html=True)
        risk_ret = df.groupby("Symbol").agg(
            avg_ret=("Daily_Return_Pct","mean"),
            vol=("Daily_Return_Pct","std"),
            sector=("Sector","first")
        ).reset_index()
        fig, ax = plt.subplots(figsize=(6,4))
        for i, row in risk_ret.iterrows():
            ax.scatter(row["vol"], row["avg_ret"], s=120,
                       color=SYM_COLOR.get(row["Symbol"],"gray"),
                       zorder=3, edgecolors="white")
            ax.annotate(row["Symbol"], (row["vol"], row["avg_ret"]),
                        xytext=(4,3), textcoords="offset points", fontsize=8)
        ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)
        ax.set_xlabel("Volatility (Std)"); ax.set_ylabel("Avg Daily Return")
        ax.set_title("Risk-Return Scatter"); ax.grid(True, alpha=0.3)
        st.pyplot(fig); plt.close()

    st.markdown('<div class="section-hdr">Return Correlation Heatmap</div>', unsafe_allow_html=True)
    pivot = df.pivot_table(index="Date", columns="Symbol", values="Daily_Return_Pct")
    corr  = pivot.corr()
    fig, ax = plt.subplots(figsize=(10,7))
    sns.heatmap(corr, ax=ax, annot=True, fmt=".2f", cmap="RdYlGn",
                center=0, vmin=-0.2, vmax=1, linewidths=0.5, annot_kws={"size":9})
    ax.set_title("Correlation of Daily Returns")
    st.pyplot(fig); plt.close()

# ────────────── TAB 4: Sector Analysis ───────────────────────────────────────
with tab4:
    sector_agg = df.groupby("Sector").agg(
        total_turnover=("Turnover_Cr","sum"),
        avg_rsi=("RSI_14","mean"),
        avg_return=("Daily_Return_Pct","mean"),
        volatility=("Daily_Return_Pct","std")
    ).reset_index().round(3)

    c1, c2 = st.columns(2)
    SECTOR_COLORS = {"Banking":"#1f77b4","IT":"#2ca02c","Energy":"#ff7f0e",
                     "FMCG":"#9467bd","Telecom":"#d62728","Automobile":"#8c564b"}
    with c1:
        fig, ax = plt.subplots(figsize=(6,4))
        ax.bar(sector_agg["Sector"], sector_agg["total_turnover"]/1000,
               color=[SECTOR_COLORS.get(s,"gray") for s in sector_agg["Sector"]])
        ax.set_title("Total Turnover by Sector (₹ Thousands Cr)")
        ax.set_ylabel("Turnover"); ax.grid(True, axis="y", alpha=0.3)
        plt.xticks(rotation=15)
        st.pyplot(fig); plt.close()

    with c2:
        fig, ax = plt.subplots(figsize=(6,4))
        wedges, texts, autotexts = ax.pie(
            sector_agg["total_turnover"],
            labels=sector_agg["Sector"],
            autopct="%1.1f%%",
            colors=[SECTOR_COLORS.get(s,"gray") for s in sector_agg["Sector"]],
            startangle=140)
        ax.set_title("Sector Share of Total Turnover")
        st.pyplot(fig); plt.close()

    st.dataframe(sector_agg.rename(columns={
        "total_turnover":"Total Turnover (Cr)","avg_rsi":"Avg RSI",
        "avg_return":"Avg Daily Return","volatility":"Volatility"
    }), use_container_width=True)

# ────────────── TAB 5: Signals ───────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-hdr">Recent BUY / SELL Signals</div>', unsafe_allow_html=True)
    sigs = fdf[fdf["Signal"].isin(["BUY","SELL"])][
        ["Date","Symbol","Sector","Close","RSI_14","MACD","Signal"]
    ].sort_values("Date", ascending=False).head(100)
    sigs["Date"] = sigs["Date"].astype(str).str[:10]

    def color_signal(val):
        if val=="BUY":  return "background-color: #C6EFCE; color: #375623; font-weight:bold"
        if val=="SELL": return "background-color: #FFCCCC; color: #C00000; font-weight:bold"
        return ""

    st.dataframe(
        sigs.style.applymap(color_signal, subset=["Signal"]),
        use_container_width=True, height=400
    )

    c1, c2 = st.columns(2)
    with c1:
        sig_count = fdf[fdf["Signal"]!="HOLD"].groupby(["Symbol","Signal"]).size().reset_index(name="Count")
        fig, ax = plt.subplots(figsize=(8,4))
        buy_data  = sig_count[sig_count.Signal=="BUY"].set_index("Symbol")["Count"]
        sell_data = sig_count[sig_count.Signal=="SELL"].set_index("Symbol")["Count"]
        x = range(len(buy_data.index))
        ax.bar([i-0.2 for i in x], buy_data.values,  0.4, color="#26a69a", label="BUY")
        ax.bar([i+0.2 for i in x], sell_data.reindex(buy_data.index, fill_value=0).values, 0.4, color="#ef5350", label="SELL")
        ax.set_xticks(list(x)); ax.set_xticklabels(buy_data.index, rotation=30)
        ax.legend(); ax.set_title("Signal Count per Stock"); ax.grid(True, axis="y", alpha=0.3)
        st.pyplot(fig); plt.close()
