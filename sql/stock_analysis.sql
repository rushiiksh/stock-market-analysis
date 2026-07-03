-- ============================================================
-- STOCK MARKET DATA ANALYSIS - SQL SCRIPTS
-- Project: Indian Stock Market Analysis (2023-2024)
-- Tools: SQLite / PostgreSQL / MySQL compatible
-- ============================================================

-- ============================================================
-- STEP 1: CREATE TABLES
-- (If you're using SQLite DB Browser or any SQL tool)
-- ============================================================

CREATE TABLE IF NOT EXISTS stock_prices (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    Date        DATE NOT NULL,
    Symbol      VARCHAR(20) NOT NULL,
    Sector      VARCHAR(50),
    Open        DECIMAL(10,2),
    High        DECIMAL(10,2),
    Low         DECIMAL(10,2),
    Close       DECIMAL(10,2),
    Volume      BIGINT,
    SMA_20      DECIMAL(10,2),
    SMA_50      DECIMAL(10,2),
    RSI         DECIMAL(6,2),
    MACD        DECIMAL(10,4),
    MACD_Signal DECIMAL(10,4),
    BB_Upper    DECIMAL(10,2),
    BB_Lower    DECIMAL(10,2),
    Daily_Return_Pct DECIMAL(8,4),
    Signal      VARCHAR(10)
);

-- ============================================================
-- STEP 2: IMPORT DATA
-- In SQLite Browser: File > Import > Table from CSV
-- Table name: stock_prices
-- File: stock_data_enriched.csv
-- ============================================================


-- ============================================================
-- SECTION A: BASIC EXPLORATION
-- Goal: Understand the dataset structure first
-- ============================================================

-- A1. See total records and date range
SELECT 
    COUNT(*)            AS Total_Records,
    MIN(Date)           AS From_Date,
    MAX(Date)           AS To_Date,
    COUNT(DISTINCT Symbol) AS Total_Stocks
FROM stock_prices;

-- A2. Check each stock's record count
SELECT 
    Symbol,
    Sector,
    COUNT(*) AS Trading_Days,
    MIN(Date) AS Start,
    MAX(Date) AS End
FROM stock_prices
GROUP BY Symbol, Sector
ORDER BY Symbol;

-- A3. Sample latest 5 rows for TCS
SELECT * 
FROM stock_prices
WHERE Symbol = 'TCS'
ORDER BY Date DESC
LIMIT 5;


-- ============================================================
-- SECTION B: PRICE PERFORMANCE ANALYSIS
-- Goal: Which stock gave best returns?
-- ============================================================

-- B1. Calculate total return for each stock
WITH first_last AS (
    SELECT 
        Symbol,
        Sector,
        FIRST_VALUE(Close) OVER (PARTITION BY Symbol ORDER BY Date) AS Start_Price,
        LAST_VALUE(Close)  OVER (PARTITION BY Symbol ORDER BY Date
                                 ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS End_Price
    FROM stock_prices
)
SELECT DISTINCT
    Symbol,
    Sector,
    ROUND(Start_Price, 2)                               AS Start_Price,
    ROUND(End_Price, 2)                                 AS End_Price,
    ROUND(((End_Price - Start_Price) / Start_Price) * 100, 2) AS Return_Pct
FROM first_last
ORDER BY Return_Pct DESC;

-- B2. Best and worst single trading day per stock
SELECT 
    Symbol,
    MAX(Daily_Return_Pct) AS Best_Day_Return,
    MIN(Daily_Return_Pct) AS Worst_Day_Return,
    ROUND(AVG(Daily_Return_Pct), 4) AS Avg_Daily_Return
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Symbol
ORDER BY Best_Day_Return DESC;

-- B3. Monthly average close price per stock
SELECT 
    Symbol,
    STRFTIME('%Y-%m', Date) AS Month,   -- SQLite syntax; use DATE_FORMAT for MySQL
    ROUND(AVG(Close), 2)    AS Avg_Close,
    ROUND(MAX(High), 2)     AS Month_High,
    ROUND(MIN(Low), 2)      AS Month_Low,
    SUM(Volume)             AS Month_Volume
FROM stock_prices
GROUP BY Symbol, STRFTIME('%Y-%m', Date)
ORDER BY Symbol, Month;


-- ============================================================
-- SECTION C: TECHNICAL INDICATOR ANALYSIS
-- Goal: Find trading signals from RSI, MACD, Bollinger Bands
-- ============================================================

-- C1. RSI Overbought/Oversold zones
-- RSI > 70 = Overbought (potential SELL signal)
-- RSI < 30 = Oversold  (potential BUY signal)
SELECT 
    Symbol,
    Date,
    Close,
    RSI,
    CASE 
        WHEN RSI > 70 THEN 'OVERBOUGHT - Consider Selling'
        WHEN RSI < 30 THEN 'OVERSOLD - Consider Buying'
        ELSE 'NEUTRAL'
    END AS RSI_Zone
FROM stock_prices
WHERE RSI IS NOT NULL
  AND (RSI > 70 OR RSI < 30)
ORDER BY Date DESC, Symbol;

-- C2. Count of BUY vs SELL signals per stock (MACD-based)
SELECT 
    Symbol,
    Signal,
    COUNT(*) AS Days,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY Symbol), 2) AS Pct_Of_Days
FROM stock_prices
WHERE Signal IS NOT NULL
GROUP BY Symbol, Signal
ORDER BY Symbol, Signal;

-- C3. Bollinger Band breakouts (price outside the band = high volatility event)
SELECT 
    Symbol,
    Date,
    Close,
    BB_Upper,
    BB_Lower,
    CASE 
        WHEN Close > BB_Upper THEN 'ABOVE UPPER BAND - High Momentum'
        WHEN Close < BB_Lower THEN 'BELOW LOWER BAND - High Selling Pressure'
    END AS BB_Event
FROM stock_prices
WHERE Close > BB_Upper OR Close < BB_Lower
ORDER BY Date DESC
LIMIT 30;

-- C4. Golden Cross Detection
-- Golden Cross = SMA_20 crosses above SMA_50 (strong BUY signal)
SELECT 
    Symbol,
    Date,
    Close,
    SMA_20,
    SMA_50,
    'GOLDEN CROSS - Strong BUY' AS Event
FROM stock_prices
WHERE SMA_20 > SMA_50
  AND LAG(SMA_20) OVER (PARTITION BY Symbol ORDER BY Date) <= 
      LAG(SMA_50) OVER (PARTITION BY Symbol ORDER BY Date)
ORDER BY Date;


-- ============================================================
-- SECTION D: VOLUME ANALYSIS
-- Goal: High volume = strong price move confirmation
-- ============================================================

-- D1. Average daily volume per stock
SELECT 
    Symbol,
    ROUND(AVG(Volume)) AS Avg_Volume,
    MAX(Volume)        AS Max_Volume_Day,
    MIN(Volume)        AS Min_Volume_Day
FROM stock_prices
GROUP BY Symbol
ORDER BY Avg_Volume DESC;

-- D2. Days with abnormally HIGH volume (above 2x average)
WITH avg_vol AS (
    SELECT Symbol, AVG(Volume) AS Avg_Vol
    FROM stock_prices GROUP BY Symbol
)
SELECT 
    s.Symbol,
    s.Date,
    s.Close,
    s.Volume,
    ROUND(a.Avg_Vol) AS Normal_Avg_Volume,
    ROUND(s.Volume / a.Avg_Vol, 2) AS Times_Normal,
    s.Daily_Return_Pct
FROM stock_prices s
JOIN avg_vol a ON s.Symbol = a.Symbol
WHERE s.Volume > 2 * a.Avg_Vol
ORDER BY Times_Normal DESC
LIMIT 20;


-- ============================================================
-- SECTION E: SECTOR ANALYSIS
-- Goal: Compare IT vs Energy vs Finance sectors
-- ============================================================

-- E1. Sector average daily return comparison
SELECT 
    Sector,
    COUNT(DISTINCT Symbol) AS Stocks_In_Sector,
    ROUND(AVG(Daily_Return_Pct), 4) AS Avg_Daily_Return,
    ROUND(AVG(RSI), 2)              AS Avg_RSI,
    ROUND(AVG(Volume))              AS Avg_Volume
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Sector
ORDER BY Avg_Daily_Return DESC;

-- E2. Best performing stock per sector
WITH ranked AS (
    SELECT 
        Symbol,
        Sector,
        ROUND(AVG(Daily_Return_Pct), 4) AS Avg_Return,
        RANK() OVER (PARTITION BY Sector ORDER BY AVG(Daily_Return_Pct) DESC) AS Rank_In_Sector
    FROM stock_prices
    WHERE Daily_Return_Pct IS NOT NULL
    GROUP BY Symbol, Sector
)
SELECT Symbol, Sector, Avg_Return
FROM ranked
WHERE Rank_In_Sector = 1;


-- ============================================================
-- SECTION F: RISK ANALYSIS
-- Goal: Volatility = standard deviation of returns
-- ============================================================

-- F1. Volatility (risk) per stock
SELECT 
    Symbol,
    ROUND(AVG(Daily_Return_Pct), 4)   AS Avg_Return,
    -- SQLite doesn't have STDDEV natively; use variance formula
    ROUND(
        SQRT(
            AVG(Daily_Return_Pct * Daily_Return_Pct) - 
            AVG(Daily_Return_Pct) * AVG(Daily_Return_Pct)
        ), 4
    ) AS Volatility_StdDev,
    -- Sharpe-like ratio: return / risk (higher = better risk-adjusted return)
    ROUND(
        AVG(Daily_Return_Pct) / 
        NULLIF(SQRT(AVG(Daily_Return_Pct * Daily_Return_Pct) - AVG(Daily_Return_Pct) * AVG(Daily_Return_Pct)), 0),
        4
    ) AS Return_Per_Unit_Risk
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Symbol
ORDER BY Return_Per_Unit_Risk DESC;


-- ============================================================
-- SECTION G: SUMMARY DASHBOARD VIEW
-- Combine all key metrics in one place
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_stock_summary AS
SELECT 
    Symbol,
    Sector,
    ROUND(AVG(Close), 2)            AS Avg_Close_Price,
    ROUND(MAX(High), 2)             AS All_Time_High,
    ROUND(MIN(Low), 2)              AS All_Time_Low,
    ROUND(AVG(Volume))              AS Avg_Volume,
    ROUND(AVG(RSI), 2)              AS Avg_RSI,
    ROUND(AVG(Daily_Return_Pct), 4) AS Avg_Daily_Return,
    ROUND(
        SQRT(AVG(Daily_Return_Pct*Daily_Return_Pct) - AVG(Daily_Return_Pct)*AVG(Daily_Return_Pct)), 4
    ) AS Volatility,
    COUNT(*) AS Total_Trading_Days
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Symbol, Sector;

-- Query the summary
SELECT * FROM vw_stock_summary ORDER BY Avg_Daily_Return DESC;

-- ============================================================
-- END OF SQL SCRIPT
-- ============================================================
