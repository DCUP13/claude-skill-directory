-- =====================================================
-- ChangePointDetection - Complete MLE Workflow
-- =====================================================
-- Purpose: Change Point Detection using Teradata MLE
-- Function: ChangePointDetection
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- PREREQUISITE: Run mle_data_preparation.sql first

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {SERIES_ID_COLUMN} with your partition column
-- 4. Replace {TIME_COLUMN} with your temporal column
-- 5. Replace {VALUE_COLUMN} with your numeric value column
-- 6. Configure parameters based on data analysis

-- ============================================================================
-- STEP 1: Execute ChangePointDetection
-- ============================================================================

-- Execute MLE function and persist results
DROP TABLE IF EXISTS {USER_DATABASE}.changepoint_results;
CREATE MULTISET TABLE {USER_DATABASE}.changepoint_results AS (
    SELECT * FROM ChangePointDetection (
        ON {USER_DATABASE}.{USER_TABLE} AS InputTable
        PARTITION BY {SERIES_ID_COLUMN}
        ORDER BY {TIME_COLUMN}
        USING
        TargetColumn('{VALUE_COLUMN}')
        SegmentationMethod('normal_distribution')
        SearchMethod('binary')
        MaxChangeNum(10)
        Penalty('BIC')
        OutputOption('changepoint')
    ) AS dt
) WITH DATA;

-- ============================================================================
-- STEP 2: Review Detection Results
-- ============================================================================

-- View detected change points
SELECT TOP 100 *
FROM {USER_DATABASE}.changepoint_results
ORDER BY 1;

-- ============================================================================
-- STEP 3: Results Summary Statistics
-- ============================================================================

-- Summarize detection results
SELECT
    'Change Point Detection Summary' as metric_category,
    COUNT(*) as total_changepoints_detected,
    CURRENT_TIMESTAMP as completion_time
FROM {USER_DATABASE}.changepoint_results;

-- ============================================================================
-- STEP 4: Data Quality and Validation
-- ============================================================================

-- Validate results
SELECT
    'Data Quality Check' as check_type,
    COUNT(*) as total_results,
    CASE
        WHEN COUNT(*) > 0
        THEN 'Change points detected successfully'
        ELSE 'No change points detected - review parameters or data'
    END as quality_status
FROM {USER_DATABASE}.changepoint_results;

-- ============================================================================
-- STEP 5: Analysis Completion Summary
-- ============================================================================

-- Comprehensive analysis summary
SELECT
    'ChangePointDetection Analysis Complete' as status,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as input_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as changepoints_detected,
    CURRENT_TIMESTAMP as analysis_timestamp;

-- Next Steps Recommendations
SELECT
    'Next Steps' as recommendation_type,
    'Results generated - proceed to result_interpretation.sql for detailed analysis' as recommendation;

-- ============================================================================
-- CLEANUP (Optional - comment out to preserve results)
-- ============================================================================
-- DROP TABLE {USER_DATABASE}.changepoint_results;

-- ============================================================================
-- MLE ChangePointDetection WORKFLOW CHECKLIST:
-- ============================================================================
/*
[] Data preparation completed (mle_data_preparation.sql)
[] Function parameters configured appropriately
[] MLE function executed successfully
[] Results generated and validated
[] Data quality checks passed
[] Ready for interpretation and visualization
*/
-- =====================================================
