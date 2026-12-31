-- =====================================================
-- TD_DICKEY_FULLER - Complete UAF Workflow
-- =====================================================
-- Purpose: Augmented Dickey-Fuller Stationarity Test using Teradata UAF
-- Function: TD_DICKEY_FULLER
-- Framework: Teradata Unbounded Array Framework (UAF)
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {TIME_COLUMN} with your timestamp column
-- 4. Replace {SERIES_ID_COLUMN} with your series identifier column
-- 5. Replace {VALUE_COLUMN} with your numeric value column

-- ============================================================================
-- STEP 1: Execute TD_DICKEY_FULLER for Stationarity Test
-- ============================================================================

-- Test with no deterministic component
EXECUTE FUNCTION INTO VOLATILE ART(df_results)
TD_DICKEY_FULLER(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        ALGORITHM('NONE')  -- 'NONE', 'CONSTANT', 'TREND'
    )
);

-- ============================================================================
-- STEP 2: Review Test Results
-- ============================================================================

SELECT * FROM df_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Interpret Results
-- ============================================================================

-- H0: Series has a unit root (non-stationary)
-- H1: Series is stationary
-- If test statistic < critical value (more negative), reject H0
SELECT
    ROW_I as result_row,
    CAST(DATAPOINT AS DECIMAL(12,6)) as value,
    CASE
        WHEN ROW_I = 0 THEN 'Test statistic and critical values'
        ELSE 'Additional results'
    END as result_category
FROM df_results
ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 4: Test with Constant (if needed)
-- ============================================================================
/*
EXECUTE FUNCTION INTO VOLATILE ART(df_const_results)
TD_DICKEY_FULLER(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(ALGORITHM('CONSTANT'))
);
SELECT * FROM df_const_results ORDER BY ROW_I, COL_I;
*/

-- ============================================================================
-- STEP 5: Summary
-- ============================================================================

SELECT
    'TD_DICKEY_FULLER Test Complete' as status,
    COUNT(*) as total_result_rows,
    'If non-stationary, apply TD_DIFF before ARIMA modeling' as guidance,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM df_results;
-- =====================================================
