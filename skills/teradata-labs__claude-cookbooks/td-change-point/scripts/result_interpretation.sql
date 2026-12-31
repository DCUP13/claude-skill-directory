-- =====================================================
-- ChangePointDetection - Result Interpretation
-- =====================================================
-- Purpose: Interpret and analyze change point detection results
-- Function: ChangePointDetection diagnostic analysis
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- PREREQUISITE: Run td_change_point_workflow.sql first

-- INSTRUCTIONS:
-- Replace {USER_DATABASE} with your database name
-- Replace {USER_TABLE}, {SERIES_ID_COLUMN}, {TIME_COLUMN}, {VALUE_COLUMN}

-- ============================================================================
-- STEP 1: Results Overview
-- ============================================================================

-- View all detected change points
SELECT
    'Change Points Detected' as analysis_section,
    COUNT(*) as total_changepoints
FROM {USER_DATABASE}.changepoint_results;

-- Detailed change point listing
SELECT *
FROM {USER_DATABASE}.changepoint_results
ORDER BY 1;

-- ============================================================================
-- STEP 2: Change Points Per Series
-- ============================================================================

-- Analyze how many change points were detected per series
-- (Adjust column names based on actual ChangePointDetection output schema)
SELECT
    'Change Points by Series' as analysis_type,
    COUNT(*) as total_changepoints_all_series
FROM {USER_DATABASE}.changepoint_results;

-- ============================================================================
-- STEP 3: Original Data Around Change Points
-- ============================================================================

-- Compare data before and after detected change points
-- This requires joining results with original data
-- Adjust column names based on actual output schema
SELECT
    'Input vs Results Comparison' as comparison_type,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as input_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as changepoints_detected,
    CAST((SELECT AVG(CAST({VALUE_COLUMN} AS FLOAT)) FROM {USER_DATABASE}.{USER_TABLE}) AS DECIMAL(12,4)) as input_avg,
    CAST((SELECT STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) FROM {USER_DATABASE}.{USER_TABLE}) AS DECIMAL(12,4)) as input_std;

-- ============================================================================
-- STEP 4: Quality Assessment
-- ============================================================================

-- Assess result quality
SELECT
    'Quality Assessment' as check_category,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as total_changepoints,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 0
        THEN 'Change points detected - results available for analysis'
        ELSE 'No change points detected - consider adjusting parameters'
    END as quality_assessment,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) BETWEEN 1 AND 20
        THEN 'Reasonable number of change points'
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 20
        THEN 'Many change points - consider more conservative parameters (BIC, lower MaxChangeNum)'
        ELSE 'No detections - try less restrictive parameters (AIC, higher MaxChangeNum)'
    END as parameter_guidance;

-- ============================================================================
-- STEP 5: Business Interpretation
-- ============================================================================

-- Business-focused interpretation
SELECT
    'Business Interpretation' as section,
    'Detection Summary' as aspect,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 0
        THEN 'Structural breaks detected in time series - review for business impact'
        ELSE 'No structural breaks detected - time series appears stationary'
    END as interpretation

UNION ALL

SELECT
    'Business Interpretation',
    'Recommended Actions',
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) BETWEEN 1 AND 5
        THEN 'Few change points - investigate each for root cause'
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) BETWEEN 6 AND 15
        THEN 'Multiple change points - look for patterns or periodic regime changes'
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 15
        THEN 'Many change points - may indicate high volatility or overly sensitive parameters'
        ELSE 'No change points - time series may be stable or parameters too conservative'
    END

UNION ALL

SELECT
    'Business Interpretation',
    'Next Steps',
    'Use segment output (OutputOption=segment) for detailed segment-level analysis';

-- ============================================================================
-- STEP 6: Key Findings Summary
-- ============================================================================

-- Summarize key findings
SELECT
    'Key Findings Summary' as summary_section,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as total_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as changepoints_found,
    CURRENT_TIMESTAMP as analysis_timestamp;

-- ============================================================================
-- STEP 7: Recommendations
-- ============================================================================

-- Generate actionable recommendations
SELECT
    'Recommendations' as category,
    'Parameter Tuning' as subcategory,
    'Run parameter_optimization.sql to compare BIC vs AIC and different MaxChangeNum values' as recommendation

UNION ALL

SELECT
    'Recommendations',
    'Segment Analysis',
    'Re-run with OutputOption(''segment'') to get detailed segment boundaries and statistics'

UNION ALL

SELECT
    'Recommendations',
    'Production Deployment',
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 0
        THEN 'Results available - validate against domain knowledge before production use'
        ELSE 'Refine parameters and retest before production deployment'
    END;

-- ============================================================================
-- RESULT INTERPRETATION CHECKLIST:
-- ============================================================================
/*
[] Results overview reviewed
[] Change points per series analyzed
[] Data around change points examined
[] Quality assessment performed
[] Business interpretation provided
[] Key findings summarized
[] Recommendations generated
*/
-- =====================================================
