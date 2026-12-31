-- =====================================================
-- TD_SEASONALNORMALIZE - Complete UAF Workflow
-- =====================================================
-- Purpose: Seasonal Decomposition/Normalization using Teradata UAF
-- Function: TD_SEASONALNORMALIZE
-- Framework: Teradata Unbounded Array Framework (UAF)
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {TIME_COLUMN} with your timestamp column
-- 4. Replace {SERIES_ID_COLUMN} with your series identifier column
-- 5. Replace {VALUE_COLUMN} with your numeric value column
-- 6. Configure SEASON_CYCLE based on your data frequency

-- ============================================================================
-- STEP 1: Execute TD_SEASONALNORMALIZE for Seasonal Decomposition
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(seasonal_results)
TD_SEASONALNORMALIZE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        SEASON_CYCLE(12)  -- Period: 12 for monthly, 7 for daily, 4 for quarterly
    )
);

-- ============================================================================
-- STEP 2: Review Decomposition Results
-- ============================================================================

SELECT * FROM seasonal_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Analyze Seasonal Components
-- ============================================================================

SELECT
    ROW_I as time_index,
    CAST(DATAPOINT AS DECIMAL(12,6)) as component_value,
    CASE
        WHEN ROW_I = 0 THEN 'Seasonal factors'
        ELSE 'Normalized/deseasonalized values'
    END as result_type
FROM seasonal_results
ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 4: Summary
-- ============================================================================

SELECT
    'TD_SEASONALNORMALIZE Analysis Complete' as status,
    COUNT(*) as total_result_rows,
    'Use deseasonalized series for ARIMA modeling' as guidance,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM seasonal_results;
-- =====================================================
