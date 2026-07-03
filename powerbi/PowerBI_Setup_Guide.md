# Power BI Setup Guide — Indian Stock Market Analysis
# ============================================================
# This file explains exactly how to connect Power BI to the
# CSV data files and build each report page.
# ============================================================


## STEP 1 — LOAD DATA INTO POWER BI DESKTOP
---------------------------------------------------------------------------
1. Open Power BI Desktop
2. Click "Get Data" → "Text/CSV"
3. Navigate to the `data/` folder and load `stock_data.csv`
4. In the preview → click "Transform Data" to open Power Query Editor
5. Ensure these column types:
   - Date        → Date
   - Open/High/Low/Close → Decimal Number
   - Volume      → Whole Number
   - RSI_14/MACD → Decimal Number
   - Signal      → Text
6. Click "Close & Apply"


## STEP 2 — CREATE CALCULATED COLUMNS (DAX)
---------------------------------------------------------------------------
Go to "Data" view → click your table → "New Column"

### Daily Return % (verify formula)
Daily_Return_Pct_Check =
    DIVIDE(
        [Close] - [Open],
        [Open],
        0
    ) * 100

### Year-Month (for time series charts)
Year_Month = FORMAT([Date], "YYYY-MM")

### Year
Year = YEAR([Date])

### Quarter
Quarter = "Q" & QUARTER([Date])

### Signal Color (for conditional coloring)
Signal_Color =
    SWITCH(
        [Signal],
        "BUY",  "#26a69a",
        "SELL", "#ef5350",
        "#999999"
    )


## STEP 3 — CREATE MEASURES (DAX)
---------------------------------------------------------------------------
Go to "Report" view → "New Measure"

### Total Turnover
Total Turnover (Cr) = SUM(stock_data[Turnover_Cr])

### Average RSI
Avg RSI = AVERAGE(stock_data[RSI_14])

### Average Close
Avg Close Price = AVERAGE(stock_data[Close])

### Count of BUY Signals
BUY Signal Count = COUNTROWS(FILTER(stock_data, stock_data[Signal] = "BUY"))

### Count of SELL Signals
SELL Signal Count = COUNTROWS(FILTER(stock_data, stock_data[Signal] = "SELL"))

### Latest Close Price
Latest Close = 
    CALCULATE(
        LASTNONBLANK(stock_data[Close], 1),
        ALLEXCEPT(stock_data, stock_data[Symbol])
    )

### 3-Year Total Return %
Total Return % = 
VAR start_price = CALCULATE(FIRSTNONBLANK(stock_data[Close],1), ALLEXCEPT(stock_data, stock_data[Symbol]))
VAR end_price   = CALCULATE(LASTNONBLANK(stock_data[Close],1),  ALLEXCEPT(stock_data, stock_data[Symbol]))
RETURN DIVIDE(end_price - start_price, start_price) * 100

### Volatility
Volatility = STDEV.P(stock_data[Daily_Return_Pct])


## STEP 4 — BUILD REPORT PAGES
---------------------------------------------------------------------------

### PAGE 1 — Executive Dashboard
- 4 KPI Cards (top row):
    Total Turnover (Cr) | Avg RSI | BUY Signals | SELL Signals
- Clustered Bar Chart:
    X-axis: Symbol | Y-axis: Total Return % | Legend: Sector
- Donut Chart:
    Values: Total Turnover | Legend: Sector
- Matrix Table:
    Rows: Symbol | Columns: Year | Values: Avg Close Price

### PAGE 2 — Price Trend Analysis
- Line Chart:
    X-axis: Date | Y-axis: Close | Legend: Symbol
    Add slicer for Symbol to filter individual stocks
- Area Chart:
    X-axis: Year_Month | Y-axis: Avg Close | Legend: Symbol

### PAGE 3 — Technical Indicators
- Line Chart: Date vs RSI_14 (add constant line at 30 and 70)
    Use "Analytics" pane → "Constant Line" → add 30 and 70
- Line Chart: Date vs MACD and MACD_Signal (dual lines)
- Slicer: Symbol (single select)

### PAGE 4 — Sector Analysis
- Stacked Bar Chart:
    X-axis: Sector | Y-axis: Total Turnover (Cr) | Color: Symbol
- Scatter Plot:
    X-axis: Volatility | Y-axis: Avg Return | Size: Total Turnover | Color: Sector
- Waterfall Chart:
    Category: Sector | Values: Total Return %

### PAGE 5 — Signal Dashboard
- Clustered Column Chart:
    X-axis: Symbol | Y-axis: BUY Signal Count and SELL Signal Count (grouped)
- Table Visual:
    Columns: Date, Symbol, Close, RSI_14, MACD, Signal
    Filter: Signal = BUY or SELL
- Card: Latest BUY Signal Date


## STEP 5 — FORMATTING TIPS
---------------------------------------------------------------------------
- Theme: Go to View → Themes → "Executive"
- Font: Segoe UI throughout
- Color palette:
    Primary Blue:  #1F3864
    Accent Orange: #ED7D31
    BUY Green:     #26A69A
    SELL Red:      #EF5350
- Add company logo placeholder to top-left of each page
- Enable "Cross-filter" between all visuals (default behavior)
- Set Date slicer to "Between" style with 2022-01-01 → 2024-12-31 range


## STEP 6 — PUBLISH (optional)
---------------------------------------------------------------------------
1. Click "Publish" in the Home ribbon
2. Sign in to Power BI Service (powerbi.microsoft.com) — free account works
3. Select "My Workspace"
4. Access your report at app.powerbi.com


## FILE LOCATIONS FOR DATA SOURCE
---------------------------------------------------------------------------
Main dataset:  data/stock_data.csv           (7,720 rows, 20 columns)
SQL outputs:   sql/query_results/*.csv        (10 analytical result files)
Excel summary: excel/Stock_Market_Analysis.xlsx

TIP: You can also connect Power BI directly to the SQLite database
     using the ODBC connector with SQLite ODBC driver installed.
