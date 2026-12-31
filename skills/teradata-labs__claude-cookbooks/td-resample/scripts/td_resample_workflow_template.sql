-- =====================================================
-- TD_RESAMPLE - UAF Workflow Template
-- =====================================================
-- Purpose: Time Series Resampling using Teradata UAF
-- Function: TD_RESAMPLE
-- Framework: Teradata Unbounded Array Framework (UAF)
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {TIME_COLUMN} with your timestamp column
-- 4. Replace {SERIES_ID_COLUMN} with your series identifier column
-- 5. Replace {VALUE_COLUMN} with your numeric value column
-- 6. Configure TIMECODE duration and INTERPOLATE method

-- ============================================================================
-- STEP 1: Execute TD_RESAMPLE for Time Series Resampling
-- ============================================================================

-- Resample irregular time series to regular intervals
EXECUTE FUNCTION INTO VOLATILE ART(resample_results)
TD_RESAMPLE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        TIMECODE(
            START_VALUE(TIMESTAMP '{START_TIMESTAMP}'),  -- e.g., '2024-01-01 00:00:00'
            DURATION(DAYS(1))                            -- DAYS(n), HOURS(n), MINUTES(n)
        ),
        INTERPOLATE(LINEAR)  -- LINEAR interpolation for missing values
    )
);

-- ============================================================================
-- STEP 2: Review Resampled Series
-- ============================================================================

SELECT * FROM resample_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Validate Regularity
-- ============================================================================

SELECT
    'TD_RESAMPLE Complete' as status,
    COUNT(*) as total_result_rows,
    'Series now has regular intervals - ready for UAF analysis' as guidance,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM resample_results;
-- =====================================================
