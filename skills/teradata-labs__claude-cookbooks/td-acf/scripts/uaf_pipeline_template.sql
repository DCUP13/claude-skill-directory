-- =====================================================
-- TD_ACF - UAF Pipeline Template
-- =====================================================
-- Purpose: Complete UAF pipeline chaining multiple functions via ART tables
-- Functions: TD_ACF + complementary UAF functions
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- This template demonstrates end-to-end UAF time series analysis
-- chaining TD_ACF with other UAF functions using ART result tables

-- INSTRUCTIONS:
-- Replace {USER_DATABASE}, {USER_TABLE}, {TIME_COLUMN}, {SERIES_ID_COL}, {VALUE_COL}

-- ============================================================================
-- PIPELINE STAGE 1: Stationarity Test with TD_DICKEY_FULLER
-- ============================================================================

-- Test whether the series is stationary before ACF analysis
EXECUTE FUNCTION INTO VOLATILE ART(stationarity_results)
TD_DICKEY_FULLER(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(ALGORITHM('NONE'))
);

SELECT 'Stationarity Test Results' as stage, * FROM stationarity_results;

-- ============================================================================
-- PIPELINE STAGE 2: Differencing with TD_DIFF (if non-stationary)
-- ============================================================================

-- Apply first-order differencing if needed
EXECUTE FUNCTION INTO VOLATILE ART(diff_results)
TD_DIFF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(DIFFERENCES(1))
);

SELECT 'Differencing Results' as stage, * FROM diff_results;

-- ============================================================================
-- PIPELINE STAGE 3: ACF Analysis with TD_ACF
-- ============================================================================

-- Compute ACF on the original series
EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_results)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS(20), FUNC_TYPE(0), QSTAT(1), DEMEAN(1), ALPHA(0.05))
);

SELECT 'ACF Results' as stage, * FROM acf_results ORDER BY 1;

-- ============================================================================
-- PIPELINE STAGE 4: PACF Analysis with TD_PACF
-- ============================================================================

-- Compute PACF for AR order identification
EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(pacf_results)
TD_PACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS(20), UNBIASED(0), INPUT_TYPE(DATA_SERIES), ALGORITHM(LEVINSON_DURBIN), ALPHA(0.05))
);

SELECT 'PACF Results' as stage, * FROM pacf_results ORDER BY 1;

-- ============================================================================
-- PIPELINE STAGE 5: Portmanteau Test with TD_PORTMAN
-- ============================================================================

-- Test for white noise (useful after model fitting)
EXECUTE FUNCTION INTO VOLATILE ART(portman_results)
TD_PORTMAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(LAGS(20))
);

SELECT 'Portmanteau Test Results' as stage, * FROM portman_results;

-- ============================================================================
-- PIPELINE SUMMARY
-- ============================================================================

SELECT
    'UAF Time Series Pipeline Complete' as summary,
    'Stationarity + Differencing + ACF + PACF + Portmanteau' as pipeline_stages,
    CURRENT_TIMESTAMP as completion_time;

/*
UAF PIPELINE CHECKLIST:
[] Stationarity test (TD_DICKEY_FULLER) executed
[] Differencing (TD_DIFF) applied if needed
[] ACF (TD_ACF) computed
[] PACF (TD_PACF) computed
[] Portmanteau test (TD_PORTMAN) executed
[] All results stored in volatile ART tables
[] Pipeline ready for model identification
*/
-- =====================================================
