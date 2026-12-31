-- =====================================================
-- TD_SMOOTHMA - Complete UAF Workflow
-- =====================================================
-- Purpose: Moving Average Smoothing using Teradata UAF
-- Function: TD_SMOOTHMA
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
-- STEP 1: Execute TD_SMOOTHMA for Moving Average Smoothing
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(smoothma_results)
TD_SMOOTHMA(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        MA_TYPE(SIMPLE),    -- SIMPLE, CUMULATIVE, EXPONENTIAL, CENTERED, WEIGHTED
        WINDOW_SIZE(7)      -- Smoothing window size
    )
);

-- ============================================================================
-- STEP 2: Review Smoothed Series
-- ============================================================================

SELECT * FROM smoothma_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Summary
-- ============================================================================

SELECT
    'TD_SMOOTHMA Analysis Complete' as status,
    COUNT(*) as total_result_rows,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM smoothma_results;

-- ============================================================================
-- STEP 4: Compare Smoothing Types (Optional)
-- ============================================================================
/*
-- Exponential smoothing
EXECUTE FUNCTION INTO VOLATILE ART(smooth_exp)
TD_SMOOTHMA(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MA_TYPE(EXPONENTIAL), WINDOW_SIZE(7))
);
SELECT * FROM smooth_exp ORDER BY ROW_I, COL_I;
*/
-- =====================================================
