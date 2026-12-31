-- =====================================================
-- TD_ACF - Complete UAF Workflow
-- =====================================================
-- Purpose: Auto-Correlation Function using Teradata UAF
-- Function: TD_ACF
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- PREREQUISITE: Run uaf_data_preparation.sql first to prepare input table

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {TIME_COLUMN} with your timestamp column
-- 3. Replace {SERIES_ID_COL} with your series identifier column
-- 4. Replace {VALUE_COL} with your numeric value column
-- 5. Adjust FUNC_PARAMS based on your analytical requirements

-- ============================================================================
-- STEP 1: Execute TD_ACF using EXECUTE FUNCTION INTO ART
-- ============================================================================

EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_results)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.uaf_acf_input),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        MAXLAGS(20),
        FUNC_TYPE(0),
        QSTAT(1),
        DEMEAN(1),
        ALPHA(0.05)
    )
);

-- ============================================================================
-- STEP 2: Review Analysis Results
-- ============================================================================

-- View ACF results from the ART result table
SELECT * FROM acf_results
ORDER BY 1;

-- ============================================================================
-- STEP 3: Analysis Completion Summary
-- ============================================================================

SELECT
    'TD_ACF Analysis Complete' as status,
    (SELECT COUNT(*) FROM {USER_DATABASE}.uaf_acf_input) as input_observations,
    (SELECT COUNT(*) FROM acf_results) as output_results,
    CURRENT_TIMESTAMP as analysis_timestamp;

-- Next Steps Recommendations
SELECT
    'Next Steps' as recommendation_type,
    'Results generated successfully - proceed to result_interpretation.sql for detailed analysis' as recommendation;

-- ============================================================================
-- UAF TD_ACF WORKFLOW CHECKLIST:
-- ============================================================================
/*
[] Data preparation completed (uaf_data_preparation.sql)
[] SERIES_SPEC configured with correct TABLE_NAME, SERIES_ID, ROW_AXIS, PAYLOAD
[] FUNC_PARAMS configured (MAXLAGS, FUNC_TYPE, QSTAT, DEMEAN, ALPHA)
[] EXECUTE FUNCTION INTO VOLATILE ART executed successfully
[] Results read from ART result table
[] Ready for interpretation and visualization
*/
-- =====================================================
