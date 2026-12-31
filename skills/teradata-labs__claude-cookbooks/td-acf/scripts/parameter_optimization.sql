-- =====================================================
-- TD_ACF - Parameter Optimization
-- =====================================================
-- Purpose: Test different MAXLAGS values for TD_ACF
-- Function: TD_ACF with parameter testing
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- PREREQUISITE: Run uaf_data_preparation.sql first

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE}, {TIME_COLUMN}, {SERIES_ID_COL}, {VALUE_COL}
-- 2. Run each configuration and compare results
-- 3. Select the best MAXLAGS for your analysis

-- ============================================================================
-- STEP 1: Configuration 1 - Conservative (10 lags)
-- ============================================================================

EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_config1)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.uaf_acf_input),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS(10), FUNC_TYPE(0), QSTAT(1), DEMEAN(1), ALPHA(0.05))
);

SELECT 'Config 1: MAXLAGS=10' as config, * FROM acf_config1 ORDER BY 1;

-- ============================================================================
-- STEP 2: Configuration 2 - Moderate (20 lags)
-- ============================================================================

EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_config2)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.uaf_acf_input),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS(20), FUNC_TYPE(0), QSTAT(1), DEMEAN(1), ALPHA(0.05))
);

SELECT 'Config 2: MAXLAGS=20' as config, * FROM acf_config2 ORDER BY 1;

-- ============================================================================
-- STEP 3: Configuration 3 - Extended (30 lags)
-- ============================================================================

EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_config3)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.uaf_acf_input),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS(30), FUNC_TYPE(0), QSTAT(1), DEMEAN(1), ALPHA(0.05))
);

SELECT 'Config 3: MAXLAGS=30' as config, * FROM acf_config3 ORDER BY 1;

-- ============================================================================
-- STEP 4: Compare Results
-- ============================================================================

SELECT 'Config 1: MAXLAGS=10' as config_name, COUNT(*) as result_count FROM acf_config1
UNION ALL
SELECT 'Config 2: MAXLAGS=20', COUNT(*) FROM acf_config2
UNION ALL
SELECT 'Config 3: MAXLAGS=30', COUNT(*) FROM acf_config3
ORDER BY config_name;

-- ============================================================================
-- STEP 5: Guidance
-- ============================================================================

SELECT
    'RECOMMENDED CONFIGURATION' as selection_result,
    'Choose MAXLAGS based on where ACF values decay to within confidence bounds' as guidance,
    'Use selected MAXLAGS in td_acf_workflow.sql' as next_step;

/*
PARAMETER OPTIMIZATION CHECKLIST:
[] Multiple MAXLAGS configurations tested
[] Results compared across configurations
[] Identified lag at which ACF becomes insignificant
[] Parameters documented for workflow
[] Ready to proceed with optimized settings

MAXLAGS SELECTION GUIDELINES:
- Rule of thumb: min(N/4, 40) where N is series length
- For seasonal data: at least 2x the seasonal period
- Look for where ACF decays to within confidence bounds
*/
-- =====================================================
