-- =====================================================
-- TD_MAMEAN - Complete UAF Workflow
-- =====================================================
-- Purpose: Moving Average Forecasting using Teradata UAF
-- Function: TD_MAMEAN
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
-- STEP 1: Execute TD_MAMEAN for Moving Average Forecast
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(mamean_results)
TD_MAMEAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        WINDOW_SIZE(7),          -- Moving average window size
        FORECAST_PERIODS(12)     -- Number of periods to forecast
    )
);

-- ============================================================================
-- STEP 2: Review Forecast Results
-- ============================================================================

SELECT * FROM mamean_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Summary
-- ============================================================================

SELECT
    'TD_MAMEAN Forecast Complete' as status,
    COUNT(*) as total_result_rows,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM mamean_results;

-- ============================================================================
-- STEP 4: Compare Window Sizes (Optional)
-- ============================================================================
/*
EXECUTE FUNCTION INTO VOLATILE ART(mamean_w3)
TD_MAMEAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(WINDOW_SIZE(3), FORECAST_PERIODS(12))
);

EXECUTE FUNCTION INTO VOLATILE ART(mamean_w14)
TD_MAMEAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(WINDOW_SIZE(14), FORECAST_PERIODS(12))
);
*/
-- =====================================================
