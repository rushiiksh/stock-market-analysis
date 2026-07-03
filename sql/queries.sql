-- ============================================================
--  STOCK MARKET ANALYSIS — SQL SCRIPTS
--  Database: SQLite (works on any machine, no server needed)
--  Run via: python sql/run_queries.py
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- 1. CREATE TABLE
-- ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS stock_prices (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    Date             TEXT    NOT NULL,
    Symbol           TEXT    NOT NULL,
    Sector           TEXT    NOT NULL,
    Open             REAL,
    High             REAL,
    Low              REAL,
    Close            REAL,
    Volume           INTEGER,
    Turnover_Cr      REAL,
    SMA_20           REAL,
    SMA_50           REAL,
    EMA_20           REAL,
    RSI_14           REAL,
    MACD             REAL,
    MACD_Signal      REAL,
    BB_Mid           REAL,
    BB_Upper         REAL,
    BB_Lower         REAL,
    Daily_Return_Pct REAL,
    Signal           TEXT
);


-- ────────────────────────────────────────────────────────────
-- 2. BASIC EXPLORATION
-- ────────────────────────────────────────────────────────────

-- Q1: How many trading records exist per stock?
SELECT Symbol, COUNT(*) AS trading_days
FROM stock_prices
GROUP BY Symbol
ORDER BY trading_days DESC;

-- Q2: Date range of the dataset
SELECT MIN(Date) AS start_date, MAX(Date) AS end_date FROM stock_prices;

-- Q3: Latest closing price of each stock
SELECT Symbol, Sector, Close AS latest_close, Date
FROM stock_prices
WHERE Date = (SELECT MAX(Date) FROM stock_prices)
ORDER BY Close DESC;


-- ────────────────────────────────────────────────────────────
-- 3. PERFORMANCE ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Q4: Overall return % for each stock (start → end price)
SELECT
    Symbol,
    Sector,
    ROUND(first_close, 2)  AS start_price,
    ROUND(last_close, 2)   AS end_price,
    ROUND((last_close - first_close) / first_close * 100, 2) AS total_return_pct
FROM (
    SELECT
        Symbol, Sector,
        FIRST_VALUE(Close) OVER (PARTITION BY Symbol ORDER BY Date)       AS first_close,
        FIRST_VALUE(Close) OVER (PARTITION BY Symbol ORDER BY Date DESC)  AS last_close
    FROM stock_prices
)
GROUP BY Symbol
ORDER BY total_return_pct DESC;

-- Q5: Best and worst single-day returns per stock
SELECT Symbol,
    ROUND(MAX(Daily_Return_Pct), 2) AS best_day_pct,
    ROUND(MIN(Daily_Return_Pct), 2) AS worst_day_pct,
    ROUND(AVG(Daily_Return_Pct), 4) AS avg_daily_return
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Symbol
ORDER BY avg_daily_return DESC;


-- ────────────────────────────────────────────────────────────
-- 4. SECTOR ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Q6: Average RSI per sector (tells you which sectors are overbought/oversold)
SELECT
    Sector,
    ROUND(AVG(RSI_14), 2) AS avg_rsi,
    ROUND(AVG(Daily_Return_Pct), 4) AS avg_daily_return,
    ROUND(AVG(Turnover_Cr), 2) AS avg_turnover_cr
FROM stock_prices
WHERE RSI_14 IS NOT NULL
GROUP BY Sector
ORDER BY avg_rsi DESC;

-- Q7: Sector-wise total turnover (liquidity measure)
SELECT Sector,
    ROUND(SUM(Turnover_Cr), 2) AS total_turnover_cr,
    ROUND(AVG(Turnover_Cr), 2) AS avg_daily_turnover
FROM stock_prices
GROUP BY Sector
ORDER BY total_turnover_cr DESC;


-- ────────────────────────────────────────────────────────────
-- 5. SIGNAL ANALYSIS (BUY / SELL / HOLD)
-- ────────────────────────────────────────────────────────────

-- Q8: Count of BUY/SELL/HOLD signals per stock
SELECT Symbol, Signal, COUNT(*) AS signal_count
FROM stock_prices
WHERE Signal != 'HOLD'
GROUP BY Symbol, Signal
ORDER BY Symbol, Signal;

-- Q9: Most recent BUY signal per stock
SELECT Symbol, Date, Close, RSI_14, MACD
FROM stock_prices
WHERE Signal = 'BUY'
  AND Date = (
      SELECT MAX(s2.Date) FROM stock_prices s2
      WHERE s2.Symbol = stock_prices.Symbol AND s2.Signal = 'BUY'
  )
ORDER BY Date DESC;


-- ────────────────────────────────────────────────────────────
-- 6. VOLATILITY & RISK
-- ────────────────────────────────────────────────────────────

-- Q10: Volatility (std of daily returns) = risk measure
SELECT
    Symbol,
    Sector,
    ROUND(AVG(Daily_Return_Pct), 4)  AS avg_return,
    -- SQLite has no STDEV; we compute it manually
    ROUND(
        SQRT(AVG(Daily_Return_Pct * Daily_Return_Pct) -
             AVG(Daily_Return_Pct) * AVG(Daily_Return_Pct))
    , 4) AS volatility_std
FROM stock_prices
WHERE Daily_Return_Pct IS NOT NULL
GROUP BY Symbol, Sector
ORDER BY volatility_std DESC;

-- Q11: Monthly average closing price (trend over time)
SELECT
    Symbol,
    SUBSTR(Date, 1, 7) AS Year_Month,
    ROUND(AVG(Close), 2) AS avg_close,
    ROUND(AVG(Volume), 0) AS avg_volume
FROM stock_prices
GROUP BY Symbol, Year_Month
ORDER BY Symbol, Year_Month;


-- ────────────────────────────────────────────────────────────
-- 7. BOLLINGER BAND SIGNALS
-- ────────────────────────────────────────────────────────────

-- Q12: Days when price broke above upper Bollinger Band (overbought)
SELECT Date, Symbol, Close, BB_Upper, BB_Lower,
    ROUND(Close - BB_Upper, 2) AS above_upper_band
FROM stock_prices
WHERE Close > BB_Upper AND BB_Upper IS NOT NULL
ORDER BY above_upper_band DESC
LIMIT 20;
