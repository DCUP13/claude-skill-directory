-- =====================================================
-- TD_ARIMAESTIMATE - UAF Data Preparation
-- =====================================================
-- Purpose: Prepare time series data for UAF ARIMA parameter estimation
-- Function: TD_ARIMAESTIMATE
-- Framework: Teradata Unbounded Array Framework (UAF)
-- =====================================================

-- INSTRUCTIONS:
-- Replace {USER_DATABASE}, {USER_TABLE}, {TIME_COLUMN},
-- {SERIES_ID_COLUMN}, {VALUE_COLUMN}
-- with your actual database objects and column names

-- ============================================================================
-- STEP 1: Validate Time Series Structure
-- ============================================================================

-- Check time series data structure
SELECT TOP 20
    {TIME_COLUMN},
    {SERIES_ID_COLUMN},
    {VALUE_COLUMN}
FROM {USER_DATABASE}.{USER_TABLE}
ORDER BY {SERIES_ID_COLUMN}, {TIME_COLUMN};

-- ============================================================================
-- STEP 2: Gap Detection and Frequency Analysis
-- ============================================================================

-- Check for gaps in time series
WITH time_diffs AS (
    SELECT
        {TIME_COLUMN} as current_time,
        {SERIES_ID_COLUMN} as series_id,
        {VALUE_COLUMN} as value,
        LAG({TIME_COLUMN}) OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) as prev_time,
        {TIME_COLUMN} - LAG({TIME_COLUMN}) OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) as time_diff
    FROM {USER_DATABASE}.{USER_TABLE}
)
SELECT
    series_id,
    COUNT(*) as total_periods,
    COUNT(DISTINCT time_diff) as distinct_intervals,
    MIN(time_diff) as min_interval,
    MAX(time_diff) as max_interval,
    CASE
        WHEN COUNT(DISTINCT time_diff) = 1 THEN 'Regular intervals - OPTIMAL FOR UAF'
        WHEN COUNT(DISTINCT time_diff) <= 3 THEN 'Nearly regular - acceptable'
        ELSE 'Irregular intervals - preprocessing recommended'
    END as regularity_status
FROM time_diffs
WHERE time_diff IS NOT NULL
GROUP BY series_id;

-- ============================================================================
-- STEP 3: Verify UAF Input Table Requirements
-- ============================================================================

-- UAF SERIES_SPEC requires:
-- 1. A time column (for ROW_AXIS TIMECODE)
-- 2. A series ID column (for SERIES_ID)
-- 3. One or more numeric value columns (for PAYLOAD FIELDS)
-- The source table is referenced directly - no need to create intermediate tables

-- Verify columns exist and have correct types
SELECT
    ColumnName,
    ColumnType,
    Nullable
FROM DBC.ColumnsV
WHERE DatabaseName = '{USER_DATABASE}'
AND TableName = '{USER_TABLE}'
ORDER BY ColumnId;

-- ============================================================================
-- STEP 4: Time Series Statistics and Quality Checks
-- ============================================================================

-- Basic time series statistics per series
SELECT
    {SERIES_ID_COLUMN} as series_id,
    COUNT(*) as n_observations,
    MIN({TIME_COLUMN}) as start_time,
    MAX({TIME_COLUMN}) as end_time,
    MIN(CAST({VALUE_COLUMN} AS FLOAT)) as min_value,
    MAX(CAST({VALUE_COLUMN} AS FLOAT)) as max_value,
    AVG(CAST({VALUE_COLUMN} AS FLOAT)) as mean_value,
    STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as std_dev
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL
GROUP BY {SERIES_ID_COLUMN};

-- ============================================================================
-- STEP 5: Stationarity Assessment (Pre-ARIMA Check)
-- ============================================================================

-- Check for stationarity using rolling statistics
WITH numbered AS (
    SELECT
        {TIME_COLUMN} as time_col,
        {SERIES_ID_COLUMN} as series_id,
        CAST({VALUE_COLUMN} AS FLOAT) as series_value,
        ROW_NUMBER() OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) as seq
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMN} IS NOT NULL
),
rolling_stats AS (
    SELECT
        series_id,
        time_col,
        series_value,
        AVG(series_value) OVER (PARTITION BY series_id ORDER BY seq ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) as rolling_mean_12,
        STDDEV(series_value) OVER (PARTITION BY series_id ORDER BY seq ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) as rolling_std_12
    FROM numbered
)
SELECT
    series_id,
    'Stationarity Assessment' as check_type,
    STDDEV(rolling_mean_12) as mean_variability,
    STDDEV(rolling_std_12) as std_variability,
    CASE
        WHEN STDDEV(rolling_mean_12) / NULLIF(AVG(rolling_mean_12), 0) < 0.1 THEN 'Likely stationary - d=0 may be sufficient'
        WHEN STDDEV(rolling_mean_12) / NULLIF(AVG(rolling_mean_12), 0) < 0.3 THEN 'Moderately non-stationary - d=1 recommended'
        ELSE 'Non-stationary - d=1 or d=2 required'
    END as stationarity_recommendation
FROM rolling_stats
WHERE rolling_mean_12 IS NOT NULL
GROUP BY series_id;

-- ============================================================================
-- STEP 6: Seasonal Pattern Detection
-- ============================================================================

-- Detect potential seasonal patterns
WITH numbered AS (
    SELECT
        CAST({VALUE_COLUMN} AS FLOAT) as series_value,
        {SERIES_ID_COLUMN} as series_id,
        ROW_NUMBER() OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) as seq
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMN} IS NOT NULL
),
lag_correlations AS (
    SELECT
        series_id,
        series_value,
        LAG(series_value, 7) OVER (PARTITION BY series_id ORDER BY seq) as lag_7,
        LAG(series_value, 12) OVER (PARTITION BY series_id ORDER BY seq) as lag_12,
        LAG(series_value, 24) OVER (PARTITION BY series_id ORDER BY seq) as lag_24
    FROM numbered
)
SELECT
    series_id,
    'Seasonal Pattern Detection' as analysis_type,
    CAST(CORR(series_value, lag_7) AS DECIMAL(8,4)) as correlation_lag7,
    CAST(CORR(series_value, lag_12) AS DECIMAL(8,4)) as correlation_lag12,
    CAST(CORR(series_value, lag_24) AS DECIMAL(8,4)) as correlation_lag24,
    CASE
        WHEN ABS(CORR(series_value, lag_7)) > 0.5 THEN 'Weekly seasonality detected (period=7)'
        WHEN ABS(CORR(series_value, lag_12)) > 0.5 THEN 'Monthly seasonality detected (period=12)'
        WHEN ABS(CORR(series_value, lag_24)) > 0.5 THEN 'Bi-annual seasonality detected (period=24)'
        ELSE 'No strong seasonal pattern detected'
    END as seasonal_assessment
FROM lag_correlations
GROUP BY series_id;

-- ============================================================================
-- STEP 7: Missing Values and Outlier Detection
-- ============================================================================

-- Check for missing values and outliers
WITH value_stats AS (
    SELECT
        {SERIES_ID_COLUMN} as series_id,
        AVG(CAST({VALUE_COLUMN} AS FLOAT)) as mean_val,
        STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as std_val
    FROM {USER_DATABASE}.{USER_TABLE}
    GROUP BY {SERIES_ID_COLUMN}
)
SELECT
    t.{SERIES_ID_COLUMN} as series_id,
    'Data Quality Check' as check_type,
    COUNT(*) as total_observations,
    SUM(CASE WHEN t.{VALUE_COLUMN} IS NULL THEN 1 ELSE 0 END) as null_count,
    SUM(CASE
        WHEN ABS(CAST(t.{VALUE_COLUMN} AS FLOAT) - vs.mean_val) > 3 * vs.std_val
        THEN 1 ELSE 0
    END) as potential_outliers,
    CASE
        WHEN SUM(CASE WHEN t.{VALUE_COLUMN} IS NULL THEN 1 ELSE 0 END) = 0 THEN 'Clean data - ready for UAF'
        ELSE 'Warning - contains missing values'
    END as data_quality_status
FROM {USER_DATABASE}.{USER_TABLE} t
JOIN value_stats vs ON t.{SERIES_ID_COLUMN} = vs.series_id
GROUP BY t.{SERIES_ID_COLUMN};

-- ============================================================================
-- STEP 8: UAF Data Readiness Check
-- ============================================================================

-- Final data readiness assessment
SELECT
    {SERIES_ID_COLUMN} as series_id,
    'UAF TD_ARIMAESTIMATE Readiness' as status_type,
    COUNT(*) as n_observations,
    CASE
        WHEN COUNT(*) >= 100 THEN 'EXCELLENT - Sufficient data for robust estimation'
        WHEN COUNT(*) >= 50 THEN 'GOOD - Adequate data for parameter estimation'
        WHEN COUNT(*) >= 30 THEN 'ACCEPTABLE - Minimum data available'
        ELSE 'WARNING - Short time series may affect estimation quality'
    END as data_sufficiency,
    CASE
        WHEN COUNT(*) >= 50 THEN 'READY FOR TD_ARIMAESTIMATE'
        ELSE 'PROCEED WITH CAUTION'
    END as readiness
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL
GROUP BY {SERIES_ID_COLUMN};

-- ============================================================================
-- UAF DATA PREPARATION CHECKLIST:
-- ============================================================================
/*
[] Time series structure validated (time column + series ID + value column)
[] Gaps and frequency analyzed per series
[] Input table has required columns for SERIES_SPEC
[] Stationarity assessed (d parameter guidance)
[] Seasonal patterns detected (seasonal parameters)
[] Missing values identified and handled
[] Outliers detected and reviewed
[] Data sufficiency confirmed (>=50 observations recommended)
[] Ready to proceed to TD_ARIMAESTIMATE with EXECUTE FUNCTION syntax
*/
-- =====================================================
