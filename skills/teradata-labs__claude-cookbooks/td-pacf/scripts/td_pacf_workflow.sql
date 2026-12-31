-- =====================================================
-- TD_PACF - Complete UAF Workflow
-- =====================================================
-- Purpose: Partial Auto-Correlation using Teradata UAF
-- Function: TD_PACF
-- Framework: Teradata Unbounded Array Framework (UAF)
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- PREREQUISITE: Run uaf_data_preparation.sql first

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {TIME_COLUMN} with your timestamp column
-- 4. Replace {SERIES_ID_COLUMN} with your series identifier column
-- 5. Replace {VALUE_COLUMN} with your numeric value column
-- 6. Configure MAXLAGS based on your data frequency

-- ============================================================================
-- STEP 1: Execute TD_PACF for Partial Autocorrelation Analysis
-- ============================================================================

EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COLUMN} AS {VALUE_COLUMN}) INTO VOLATILE ART(pacf_results)
TD_PACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        MAXLAGS(24),                    -- Maximum number of lags to compute
        UNBIASED(0),                    -- 0=biased (default), 1=unbiased
        INPUT_TYPE(DATA_SERIES),        -- Input is raw data series
        ALGORITHM(LEVINSON_DURBIN),     -- PACF computation algorithm
        ALPHA(0.05)                     -- Significance level for confidence bands
    )
);

-- ============================================================================
-- STEP 2: Review PACF Results
-- ============================================================================

-- View all PACF results (ROW_I = lag, DATAPOINT = PACF value)
SELECT * FROM pacf_results
ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Interpret PACF for AR Order Selection
-- ============================================================================

-- PACF values and significance interpretation
-- Significant spikes indicate AR(p) order for ARIMA modeling
SELECT
    ROW_I as lag_number,
    CAST(DATAPOINT AS DECIMAL(10,6)) as pacf_value,
    CASE
        WHEN ABS(CAST(DATAPOINT AS FLOAT)) > 0.2 THEN 'SIGNIFICANT - potential AR term'
        ELSE 'Not significant'
    END as significance
FROM pacf_results
ORDER BY ROW_I;

-- ============================================================================
-- STEP 4: Results Summary
-- ============================================================================

SELECT
    'TD_PACF Analysis Complete' as status,
    COUNT(*) as total_result_rows,
    COUNT(DISTINCT ROW_I) as distinct_lags,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM pacf_results;

-- ============================================================================
-- STEP 5: AR Order Recommendation
-- ============================================================================

-- Count significant PACF lags to suggest AR order
SELECT
    'AR Order Recommendation' as analysis_type,
    COUNT(*) as significant_lags,
    'Use the number of significant PACF lags as the AR(p) order for ARIMA' as guidance
FROM pacf_results
WHERE ABS(CAST(DATAPOINT AS FLOAT)) > 0.2
AND ROW_I > 0;

-- ============================================================================
-- UAF TD_PACF WORKFLOW CHECKLIST:
-- ============================================================================
/*
[] Data preparation completed (uaf_data_preparation.sql)
[] MAXLAGS configured appropriately for data frequency
[] EXECUTE FUNCTION INTO VOLATILE ART executed successfully
[] PACF values reviewed for significant lags
[] AR(p) order determined from significant spikes
[] Ready to use AR order in TD_ARIMAESTIMATE
*/
-- =====================================================
