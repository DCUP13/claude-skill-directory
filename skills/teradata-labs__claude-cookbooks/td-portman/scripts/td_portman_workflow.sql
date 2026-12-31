-- =====================================================
-- TD_PORTMAN - Complete UAF Workflow
-- =====================================================
-- Purpose: Ljung-Box Portmanteau Test using Teradata UAF
-- Function: TD_PORTMAN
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

-- ============================================================================
-- STEP 1: Execute TD_PORTMAN for Ljung-Box Test
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(portman_results)
TD_PORTMAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        LAGS(12)  -- Number of lags for the portmanteau test
    )
);

-- ============================================================================
-- STEP 2: Review Test Results
-- ============================================================================

SELECT * FROM portman_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Interpret Results
-- ============================================================================

-- H0: No autocorrelation up to lag k
-- H1: Autocorrelation exists at some lag <= k
-- If p-value < 0.05, reject H0 (autocorrelation present)
SELECT
    ROW_I as result_row,
    CAST(DATAPOINT AS DECIMAL(10,6)) as value,
    CASE
        WHEN ROW_I = 0 THEN 'Test statistic / p-value'
        ELSE 'Lag-specific result'
    END as result_type
FROM portman_results
ORDER BY ROW_I;

-- ============================================================================
-- STEP 4: Summary
-- ============================================================================

SELECT
    'TD_PORTMAN Analysis Complete' as status,
    COUNT(*) as total_result_rows,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM portman_results;

-- ============================================================================
-- UAF TD_PORTMAN WORKFLOW CHECKLIST:
-- ============================================================================
/*
[] Data preparation completed
[] LAGS parameter configured
[] EXECUTE FUNCTION INTO VOLATILE ART executed successfully
[] Test statistic and p-value reviewed
[] Autocorrelation conclusion drawn
*/
-- =====================================================
