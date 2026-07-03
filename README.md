# 📈 Indian Stock Market Analysis Project
## A Complete Data Analysis Portfolio Project

---

## 🎯 Project Overview

This is a **complete end-to-end data analysis project** built using:
- **Python** — Data generation, EDA, 10 charts, Streamlit dashboard
- **SQL** — 12 analytical queries on SQLite database
- **Excel** — 5-sheet professional workbook with conditional formatting
- **Power BI** — 5-page interactive report (setup guide included)

**Dataset:** 10 Nifty50 stocks | 3 years (2022–2024) | 7,720 trading records

---

## 📁 Project Structure

```
stock_analysis_project/
│
├── data/
│   ├── generate_data.py       ← Generates synthetic stock data
│   └── stock_data.csv         ← Main dataset (7,720 rows × 20 columns)
│
├── sql/
│   ├── queries.sql            ← 12 analytical SQL queries
│   ├── run_queries.py         ← Runs queries, exports to CSV
│   ├── stock_analysis.db      ← SQLite database
│   └── query_results/         ← 10 CSV result files
│       ├── 01_records_per_stock.csv
│       ├── 02_latest_price.csv
│       ├── 03_total_return.csv
│       ├── 04_best_worst_day.csv
│       ├── 05_sector_rsi.csv
│       ├── 06_signal_counts.csv
│       ├── 07_volatility.csv
│       ├── 08_monthly_avg.csv
│       ├── 09_sector_turnover.csv
│       └── 10_bollinger_breaks.csv
│
├── python/
│   ├── analysis.py            ← 10 analysis charts (matplotlib + seaborn)
│   ├── streamlit_app.py       ← Interactive Streamlit dashboard
│   └── charts/                ← 10 PNG chart files
│       ├── 01_normalised_price_performance.png
│       ├── 02_reliance_candlestick.png
│       ├── 03_rsi_analysis.png
│       ├── 04_tcs_macd.png
│       ├── 05_returns_distribution.png
│       ├── 06_correlation_heatmap.png
│       ├── 07_risk_return_scatter.png
│       ├── 08_sector_turnover.png
│       ├── 09_reliance_monthly_heatmap.png
│       └── 10_sbin_bollinger_bands.png
│
├── excel/
│   ├── build_excel.py                  ← Builds the Excel workbook
│   └── Stock_Market_Analysis.xlsx      ← 5-sheet Excel report
│       ├── 📊 Dashboard      (KPI table + conditional formatting)
│       ├── 📁 Raw Data       (first 2000 rows, color-coded signals)
│       ├── 🏭 Sector Summary (sector aggregations)
│       ├── 📅 Monthly Returns (pivot with heatmap)
│       └── 🚦 Signal Log     (BUY/SELL signal history)
│
├── powerbi/
│   └── PowerBI_Setup_Guide.md  ← Step-by-step Power BI setup
│
└── README.md                   ← This file
```

---

## 🚀 How to Run

### Step 1 — Setup
```bash
pip install pandas numpy matplotlib seaborn openpyxl streamlit
```

### Step 2 — Generate Data
```bash
python data/generate_data.py
```

### Step 3 — Run SQL Analysis
```bash
python sql/run_queries.py
```

### Step 4 — Generate Python Charts
```bash
python python/analysis.py
```

### Step 5 — Build Excel Workbook
```bash
python excel/build_excel.py
```

### Step 6 — Launch Streamlit Dashboard
```bash
streamlit run python/streamlit_app.py
```

### Step 7 — Power BI
Open `powerbi/PowerBI_Setup_Guide.md` and follow the steps.
Load `data/stock_data.csv` into Power BI Desktop.

### Step 8 — Push to GitHub
1. Create a GitHub repository on GitHub.com.
2. In your project folder run:
```bash
git init
git add .
git commit -m "Initial stock analysis project"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```
3. If you use GitHub Desktop, simply add the folder and publish it.

### Install using requirements.txt
Install the required Python packages with:
```bash
pip install -r requirements.txt
```

---

## 📊 Dataset Columns

| Column | Description |
|--------|-------------|
| Date | Trading date (business days only, excludes holidays) |
| Symbol | Stock ticker (e.g., RELIANCE, TCS) |
| Sector | Industry sector |
| Open, High, Low, Close | OHLC prices in ₹ |
| Volume | Number of shares traded |
| Turnover_Cr | Daily turnover in ₹ Crores |
| SMA_20 | 20-day Simple Moving Average |
| SMA_50 | 50-day Simple Moving Average |
| EMA_20 | 20-day Exponential Moving Average |
| RSI_14 | 14-day Relative Strength Index |
| MACD | Moving Average Convergence Divergence |
| MACD_Signal | 9-day EMA of MACD (signal line) |
| BB_Upper/Mid/Lower | Bollinger Bands (20-day, 2σ) |
| Daily_Return_Pct | Daily % change in close price |
| Signal | BUY / SELL / HOLD (based on RSI + MACD) |

---

## 🔬 Technical Indicators Explained

### RSI (Relative Strength Index)
- Range: 0 to 100
- **> 70** → Overbought (potential SELL)
- **< 30** → Oversold (potential BUY)
- Formula: `RSI = 100 - (100 / (1 + RS))` where RS = Avg Gain / Avg Loss

### MACD (Moving Average Convergence Divergence)
- MACD Line = EMA(12) - EMA(26)
- Signal Line = EMA(9) of MACD
- **MACD crosses above Signal** → Bullish (BUY)
- **MACD crosses below Signal** → Bearish (SELL)

### Bollinger Bands
- Middle Band = 20-day SMA
- Upper Band = Middle + 2 × Standard Deviation
- Lower Band = Middle - 2 × Standard Deviation
- Price touching upper band → Overbought
- Price touching lower band → Oversold

### Trading Signal Logic
```
BUY  = RSI < 35 AND MACD > MACD_Signal
SELL = RSI > 65 AND MACD < MACD_Signal
HOLD = Everything else
```

---

## 🏢 Stocks Covered

| Symbol | Sector | Base Price |
|--------|--------|------------|
| RELIANCE | Energy | ₹2,400 |
| TCS | IT | ₹3,500 |
| HDFCBANK | Banking | ₹1,600 |
| INFY | IT | ₹1,450 |
| ICICIBANK | Banking | ₹900 |
| HINDUNILVR | FMCG | ₹2,500 |
| SBIN | Banking | ₹550 |
| BHARTIARTL | Telecom | ₹800 |
| WIPRO | IT | ₹420 |
| TATAMOTORS | Automobile | ₹600 |

---

## 💡 Resume Points for This Project

- Built synthetic financial dataset using **Geometric Brownian Motion** model
- Implemented 5 technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands) from scratch
- Created 12 SQL analytical queries on SQLite database
- Built professional 5-sheet Excel report with **conditional formatting & color scales**
- Generated 10 publication-quality charts using **matplotlib & seaborn**
- Built interactive **Streamlit dashboard** with filters, tabs, and live charts
- Created complete **Power BI report** with 5 pages and DAX measures

---

*Built for portfolio / learning purposes. Data is synthetic.*
