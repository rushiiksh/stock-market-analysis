"""
EXCEL WORKBOOK BUILDER — Indian Stock Market Analysis
Creates a professional multi-sheet Excel file with formatting, formulas, and conditional formatting
"""

import os
from pathlib import Path
import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule, CellIsRule, FormulaRule
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.series import SeriesLabel
import warnings
warnings.filterwarnings("ignore")

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "stock_data.csv"
OUT  = BASE / "excel" / "Stock_Market_Analysis.xlsx"

df = pd.read_csv(DATA, parse_dates=["Date"])
df.sort_values(["Symbol","Date"], inplace=True)

# ── Style helpers ────────────────────────────────────────────────────────────
DARK_BLUE  = "1F3864"
MID_BLUE   = "2E75B6"
LIGHT_BLUE = "D6E4F7"
ORANGE     = "ED7D31"
GREEN      = "375623"
LIGHT_GREEN= "E2EFDA"
RED        = "C00000"
LIGHT_RED  = "FFCCCC"
YELLOW     = "FFFF00"
WHITE      = "FFFFFF"
GRAY       = "F2F2F2"

def hdr_style(cell, bg=DARK_BLUE, fg=WHITE, bold=True, size=11, center=True):
    cell.font      = Font(name="Calibri", bold=bold, color=fg, size=size)
    cell.fill      = PatternFill("solid", fgColor=bg)
    cell.alignment = Alignment(horizontal="center" if center else "left",
                                vertical="center", wrap_text=True)

def sub_hdr(cell, bg=MID_BLUE, fg=WHITE):
    hdr_style(cell, bg=bg, fg=fg, size=10)

def thick_border():
    t = Side(style="medium")
    return Border(left=t, right=t, top=t, bottom=t)

def thin_border():
    t = Side(style="thin", color="BFBFBF")
    return Border(left=t, right=t, top=t, bottom=t)

def set_col_width(ws, col_letter, width):
    ws.column_dimensions[col_letter].width = width

wb = Workbook()

# ════════════════════════════════════════════════════════════════════════════
# SHEET 1 — DASHBOARD (Summary KPIs)
# ════════════════════════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "📊 Dashboard"
ws1.sheet_view.showGridLines = False

# Title banner
ws1.merge_cells("A1:L1")
ws1["A1"] = "🏦  Indian Stock Market Analysis Dashboard  |  2022–2024"
ws1["A1"].font      = Font(name="Calibri", bold=True, size=18, color=WHITE)
ws1["A1"].fill      = PatternFill("solid", fgColor=DARK_BLUE)
ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws1.row_dimensions[1].height = 40

ws1.merge_cells("A2:L2")
ws1["A2"] = "10 Nifty50 Companies  |  Sectors: Banking, IT, Energy, FMCG, Telecom, Automobile  |  7,720 Trading Records"
ws1["A2"].font      = Font(name="Calibri", italic=True, size=11, color="595959")
ws1["A2"].alignment = Alignment(horizontal="center", vertical="center")
ws1.row_dimensions[2].height = 22

# KPI Section header
ws1.merge_cells("A4:L4")
ws1["A4"] = "KEY PERFORMANCE INDICATORS"
hdr_style(ws1["A4"], bg=MID_BLUE, size=12)
ws1.row_dimensions[4].height = 28

# KPI Headers row 5
kpi_headers = ["Stock","Sector","Start Price (₹)","End Price (₹)","Total Return %",
               "Best Day %","Worst Day %","Avg Daily Return","Volatility","Avg RSI",
               "BUY Signals","SELL Signals"]
for c, h in enumerate(kpi_headers, 1):
    cell = ws1.cell(row=5, column=c, value=h)
    sub_hdr(cell)
    cell.border = thin_border()
ws1.row_dimensions[5].height = 35

# KPI Data
STOCKS = ["RELIANCE","TCS","HDFCBANK","INFY","ICICIBANK",
          "HINDUNILVR","SBIN","BHARTIARTL","WIPRO","TATAMOTORS"]

row = 6
for i, sym in enumerate(STOCKS):
    sub = df[df.Symbol==sym].sort_values("Date")
    s_price  = sub["Close"].iloc[0]
    e_price  = sub["Close"].iloc[-1]
    tot_ret  = (e_price - s_price)/s_price*100
    best_day = sub["Daily_Return_Pct"].max()
    worst_day= sub["Daily_Return_Pct"].min()
    avg_ret  = sub["Daily_Return_Pct"].mean()
    vol      = sub["Daily_Return_Pct"].std()
    avg_rsi  = sub["RSI_14"].mean()
    buy_sig  = (sub["Signal"]=="BUY").sum()
    sell_sig = (sub["Signal"]=="SELL").sum()
    sector   = sub["Sector"].iloc[0]

    vals = [sym, sector, round(s_price,2), round(e_price,2), round(tot_ret,2),
            round(best_day,2), round(worst_day,2), round(avg_ret,4),
            round(vol,4), round(avg_rsi,2), buy_sig, sell_sig]

    bg = GRAY if i%2==0 else WHITE
    for c, v in enumerate(vals, 1):
        cell = ws1.cell(row=row, column=c, value=v)
        cell.fill      = PatternFill("solid", fgColor=bg)
        cell.font      = Font(name="Calibri", size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = thin_border()
    row += 1

ws1.row_dimensions[row-1]  # last row
for r in range(6, row):
    ws1.row_dimensions[r].height = 22

# Conditional Formatting — Total Return %
ws1.conditional_formatting.add(
    f"E6:E{row-1}",
    ColorScaleRule(start_type="min", start_color="FFCCCC",
                   mid_type="percentile", mid_value=50, mid_color="FFFFFF",
                   end_type="max", end_color="C6EFCE"))

# Avg RSI — highlight overbought (>60) red
from openpyxl.formatting.rule import CellIsRule
ws1.conditional_formatting.add(
    f"J6:J{row-1}",
    CellIsRule(operator="greaterThan", formula=["60"],
               fill=PatternFill("solid", fgColor="FFCCCC")))
ws1.conditional_formatting.add(
    f"J6:J{row-1}",
    CellIsRule(operator="lessThan", formula=["40"],
               fill=PatternFill("solid", fgColor="C6EFCE")))

# Column widths
widths = [14,12,14,14,14,12,12,16,12,10,12,12]
for c, w in enumerate(widths, 1):
    ws1.column_dimensions[get_column_letter(c)].width = w

# ── Notes section ────────────────────────────────────────────────────────────
ws1.merge_cells(f"A{row+1}:L{row+1}")
ws1[f"A{row+1}"] = "📌  Notes: Green = Good performance. Red = Below average. RSI > 60 = Overbought zone. RSI < 40 = Oversold zone."
ws1[f"A{row+1}"].font = Font(name="Calibri", italic=True, size=9, color="595959")
ws1[f"A{row+1}"].alignment = Alignment(horizontal="left")


# ════════════════════════════════════════════════════════════════════════════
# SHEET 2 — RAW DATA (first 2000 rows to keep file manageable)
# ════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("📁 Raw Data")
ws2.sheet_view.showGridLines = False

cols = ["Date","Symbol","Sector","Open","High","Low","Close","Volume",
        "Turnover_Cr","SMA_20","SMA_50","EMA_20","RSI_14","MACD","MACD_Signal",
        "BB_Upper","BB_Lower","Daily_Return_Pct","Signal"]
sample = df[cols].head(2000)

# Header
for c, col in enumerate(cols, 1):
    cell = ws2.cell(row=1, column=c, value=col)
    hdr_style(cell)

# Data
for r_idx, (_, row_data) in enumerate(sample.iterrows(), 2):
    bg = GRAY if r_idx%2==0 else WHITE
    for c_idx, col in enumerate(cols, 1):
        val = row_data[col]
        if col == "Date": val = str(val)[:10]
        if isinstance(val, float) and np.isnan(val): val = None
        cell = ws2.cell(row=r_idx, column=c_idx, value=val)
        cell.fill      = PatternFill("solid", fgColor=bg)
        cell.font      = Font(name="Calibri", size=9)
        cell.alignment = Alignment(horizontal="center")

# Signal coloring
sig_col = cols.index("Signal") + 1
for r in range(2, len(sample)+2):
    cell = ws2.cell(row=r, column=sig_col)
    if cell.value == "BUY":
        cell.fill = PatternFill("solid", fgColor="C6EFCE")
        cell.font = Font(color="375623", bold=True, size=9)
    elif cell.value == "SELL":
        cell.fill = PatternFill("solid", fgColor="FFCCCC")
        cell.font = Font(color=RED, bold=True, size=9)

col_widths2 = [12,12,12,9,9,9,9,12,11,9,9,9,8,9,11,9,9,14,8]
for c, w in enumerate(col_widths2, 1):
    ws2.column_dimensions[get_column_letter(c)].width = w

ws2.freeze_panes = "A2"


# ════════════════════════════════════════════════════════════════════════════
# SHEET 3 — SECTOR SUMMARY with formulas
# ════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("🏭 Sector Summary")
ws3.sheet_view.showGridLines = False

sector_df = df.groupby("Sector").agg(
    Stocks=("Symbol", "nunique"),
    Avg_Close=("Close","mean"),
    Avg_Volume=("Volume","mean"),
    Total_Turnover=("Turnover_Cr","sum"),
    Avg_RSI=("RSI_14","mean"),
    Avg_Daily_Return=("Daily_Return_Pct","mean"),
    Volatility=("Daily_Return_Pct","std"),
).reset_index().round(2)

# Title
ws3.merge_cells("A1:H1")
ws3["A1"] = "SECTOR-WISE PERFORMANCE SUMMARY"
hdr_style(ws3["A1"], bg=DARK_BLUE, size=13)
ws3.row_dimensions[1].height = 30

hdrs = ["Sector","# Stocks","Avg Close (₹)","Avg Volume","Total Turnover (₹Cr)",
        "Avg RSI","Avg Daily Ret %","Volatility %"]
for c, h in enumerate(hdrs, 1):
    cell = ws3.cell(row=2, column=c, value=h)
    sub_hdr(cell)
    cell.border = thin_border()
ws3.row_dimensions[2].height = 30

for r, (_, row_d) in enumerate(sector_df.iterrows(), 3):
    vals = [row_d["Sector"], row_d["Stocks"], round(row_d["Avg_Close"],2),
            int(row_d["Avg_Volume"]), round(row_d["Total_Turnover"],2),
            round(row_d["Avg_RSI"],2), round(row_d["Avg_Daily_Return"],4),
            round(row_d["Volatility"],4)]
    bg = GRAY if r%2==0 else WHITE
    for c, v in enumerate(vals, 1):
        cell = ws3.cell(row=r, column=c, value=v)
        cell.fill      = PatternFill("solid", fgColor=bg)
        cell.font      = Font(name="Calibri", size=10)
        cell.alignment = Alignment(horizontal="center")
        cell.border    = thin_border()
    ws3.row_dimensions[r].height = 22

# RSI conditional
ws3.conditional_formatting.add(
    f"F3:F{2+len(sector_df)}",
    ColorScaleRule(start_type="min", start_color="C6EFCE",
                   end_type="max",   end_color="FFCCCC"))

for c, w in enumerate([16,10,14,14,18,10,14,12],1):
    ws3.column_dimensions[get_column_letter(c)].width = w


# ════════════════════════════════════════════════════════════════════════════
# SHEET 4 — MONTHLY RETURNS PIVOT
# ════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("📅 Monthly Returns")
ws4.sheet_view.showGridLines = False

df["YM"] = df["Date"].dt.to_period("M").astype(str)
monthly = df.groupby(["Symbol","YM"])["Daily_Return_Pct"].mean().reset_index()
pivot   = monthly.pivot(index="Symbol", columns="YM", values="Daily_Return_Pct").round(4)

ws4.merge_cells(f"A1:{get_column_letter(len(pivot.columns)+1)}1")
ws4["A1"] = "MONTHLY AVERAGE DAILY RETURN % — ALL STOCKS"
hdr_style(ws4["A1"], bg=DARK_BLUE, size=12)
ws4.row_dimensions[1].height = 28

ws4.cell(row=2, column=1, value="Symbol")
sub_hdr(ws4.cell(row=2, column=1))
for c, ym in enumerate(pivot.columns, 2):
    cell = ws4.cell(row=2, column=c, value=ym)
    sub_hdr(cell)
    ws4.column_dimensions[get_column_letter(c)].width = 9
ws4.column_dimensions["A"].width = 14

for r, (sym, row_data) in enumerate(pivot.iterrows(), 3):
    ws4.cell(row=r, column=1, value=sym).font = Font(bold=True, size=10)
    for c, val in enumerate(row_data.values, 2):
        cell = ws4.cell(row=r, column=c, value=round(float(val),4) if pd.notna(val) else None)
        cell.font      = Font(size=9)
        cell.alignment = Alignment(horizontal="center")
    ws4.row_dimensions[r].height = 18

# Color scale on all data
ws4.conditional_formatting.add(
    f"B3:{get_column_letter(len(pivot.columns)+1)}{2+len(pivot)}",
    ColorScaleRule(start_type="min", start_color="FFCCCC",
                   mid_type="num", mid_value=0, mid_color="FFFFFF",
                   end_type="max", end_color="C6EFCE"))

ws4.freeze_panes = "B3"

# ════════════════════════════════════════════════════════════════════════════
# SHEET 5 — SIGNAL LOG
# ════════════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("🚦 Signal Log")
ws5.sheet_view.showGridLines = False

signals = df[df["Signal"].isin(["BUY","SELL"])][
    ["Date","Symbol","Sector","Close","RSI_14","MACD","Signal"]
].copy()
signals["Date"] = signals["Date"].astype(str).str[:10]
signals = signals.sort_values("Date", ascending=False).head(500)

ws5.merge_cells("A1:G1")
ws5["A1"] = "TRADING SIGNALS LOG  (BUY / SELL based on RSI + MACD)"
hdr_style(ws5["A1"], bg=DARK_BLUE, size=12)
ws5.row_dimensions[1].height = 28

for c, h in enumerate(["Date","Symbol","Sector","Close (₹)","RSI_14","MACD","Signal"],1):
    cell = ws5.cell(row=2, column=c, value=h)
    sub_hdr(cell)

for r, (_, row_d) in enumerate(signals.iterrows(), 3):
    vals = [row_d["Date"], row_d["Symbol"], row_d["Sector"],
            round(row_d["Close"],2), round(row_d["RSI_14"],2),
            round(row_d["MACD"],4), row_d["Signal"]]
    for c, v in enumerate(vals, 1):
        cell = ws5.cell(row=r, column=c, value=v)
        cell.font      = Font(name="Calibri", size=9)
        cell.alignment = Alignment(horizontal="center")
        if row_d["Signal"] == "BUY":
            cell.fill = PatternFill("solid", fgColor="C6EFCE")
        else:
            cell.fill = PatternFill("solid", fgColor="FFCCCC")
    ws5.row_dimensions[r].height = 18

for c, w in enumerate([12,14,12,12,10,10,10],1):
    ws5.column_dimensions[get_column_letter(c)].width = w
ws5.freeze_panes = "A3"

# ════════════════════════════════════════════════════════════════════════════
# SAVE
# ════════════════════════════════════════════════════════════════════════════
wb.save(OUT)
print(f"✅  Excel workbook saved → {OUT}")
print(f"    Sheets: {[s.title for s in wb.worksheets]}")
