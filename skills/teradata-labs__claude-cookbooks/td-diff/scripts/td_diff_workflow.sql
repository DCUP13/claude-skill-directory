-- =====================================================
-- TD_DIFF - Complete UAF Workflow
-- =====================================================
-- Purpose: Time Series Differencing using Teradata UAF
-- Function: TD_DIFF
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
-- STEP 1: First-Order Differencing (removes linear trend)
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(diff_results)
TD_DIFF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        DIFFERENCES(1)  -- 1=first-order, 2=second-order
    )
);

-- ============================================================================
-- STEP 2: Review Differenced Series
-- ============================================================================

SELECT * FROM diff_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Summary
-- ============================================================================

SELECT
    'TD_DIFF Analysis Complete' as status,
    COUNT(*) as total_result_rows,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM diff_results;

-- ============================================================================
-- STEP 4: Second-Order Differencing (if needed)
-- ============================================================================
/*
EXECUTE FUNCTION INTO VOLATILE ART(diff2_results)
TD_DIFF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(DIFFERENCES(2))
);
SELECT * FROM diff2_results ORDER BY ROW_I, COL_I;
*/
-- =====================================================
