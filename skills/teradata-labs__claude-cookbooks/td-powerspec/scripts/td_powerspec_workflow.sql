-- =====================================================
-- TD_POWERSPEC - Complete UAF Workflow
-- =====================================================
-- Purpose: Power Spectral Density Analysis using Teradata UAF
-- Function: TD_POWERSPEC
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
-- STEP 1: Execute TD_POWERSPEC for Power Spectral Density
-- ============================================================================

EXECUTE FUNCTION INTO VOLATILE ART(powerspec_results)
TD_POWERSPEC(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        FREQ_STYLE("K_RADIANS")  -- Frequency output style
    )
);

-- ============================================================================
-- STEP 2: Review Spectral Results
-- ============================================================================

SELECT * FROM powerspec_results ORDER BY ROW_I, COL_I;

-- ============================================================================
-- STEP 3: Identify Dominant Frequencies
-- ============================================================================

SELECT
    ROW_I as frequency_index,
    CAST(DATAPOINT AS DECIMAL(12,6)) as spectral_power,
    'Higher values indicate dominant frequency components' as interpretation
FROM powerspec_results
ORDER BY CAST(DATAPOINT AS FLOAT) DESC;

-- ============================================================================
-- STEP 4: Summary
-- ============================================================================

SELECT
    'TD_POWERSPEC Analysis Complete' as status,
    COUNT(*) as total_frequency_bins,
    CURRENT_TIMESTAMP as analysis_timestamp
FROM powerspec_results;
-- =====================================================
