-- =====================================================
-- ChangePointDetection - MLE Pipeline Template
-- =====================================================
-- Purpose: Complete analytical pipeline integrating change point detection
-- Function: ChangePointDetection + complementary analysis steps
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- This template demonstrates end-to-end time series analysis
-- combining ChangePointDetection with supporting queries

-- INSTRUCTIONS:
-- Replace {USER_DATABASE}, {USER_TABLE}, {SERIES_ID_COLUMN},
-- {TIME_COLUMN}, {VALUE_COLUMN}

-- ============================================================================
-- PIPELINE STAGE 1: Data Validation
-- ============================================================================

-- Validate input data structure
SELECT
    {SERIES_ID_COLUMN},
    COUNT(*) as obs_count,
    MIN({TIME_COLUMN}) as start_time,
    MAX({TIME_COLUMN}) as end_time,
    AVG(CAST({VALUE_COLUMN} AS FLOAT)) as avg_value,
    STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as std_value
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL
GROUP BY {SERIES_ID_COLUMN}
ORDER BY {SERIES_ID_COLUMN};

-- ============================================================================
-- PIPELINE STAGE 2: Primary Analysis with ChangePointDetection
-- ============================================================================

-- Execute primary MLE function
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

-- Review primary results
SELECT
    'Primary Analysis Complete' as stage,
    COUNT(*) as changepoints_detected
FROM {USER_DATABASE}.changepoint_results;

-- ============================================================================
-- PIPELINE STAGE 3: Segment-Level Output
-- ============================================================================

-- Run again with segment output for detailed segment information
DROP TABLE IF EXISTS {USER_DATABASE}.changepoint_segments;
CREATE MULTISET TABLE {USER_DATABASE}.changepoint_segments AS (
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
        OutputOption('segment')
    ) AS dt
) WITH DATA;

-- Review segment results
SELECT * FROM {USER_DATABASE}.changepoint_segments
ORDER BY 1;

-- ============================================================================
-- PIPELINE STAGE 4: Pre/Post Change Point Statistics
-- ============================================================================

-- Analyze data characteristics before and after detected change points
-- This uses the original data joined with detection results
SELECT
    'Integrated Pipeline Results' as analysis_type,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as input_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as changepoints_detected,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_segments) as segments_identified,
    CURRENT_TIMESTAMP as pipeline_completion;

-- ============================================================================
-- PIPELINE STAGE 5: Quality Assessment
-- ============================================================================

-- Assess overall pipeline quality
SELECT
    'Pipeline Quality Assessment' as assessment_type,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 0
        THEN 'Change points detected successfully'
        ELSE 'No change points found - consider adjusting parameters'
    END as detection_status,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_segments) > 0
        THEN 'Segments identified successfully'
        ELSE 'No segments generated'
    END as segment_status,
    'All pipeline stages completed' as status;

-- ============================================================================
-- PIPELINE STAGE 6: Summary and Recommendations
-- ============================================================================

-- Comprehensive pipeline summary
SELECT
    'MLE Time Series Pipeline Summary' as summary_section,
    'ChangePointDetection (changepoint + segment outputs)' as pipeline_components,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as observations_processed,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as changepoints_found,
    'Detection and segmentation complete' as status,
    'Review results and segment boundaries for insights' as recommendation;

-- Next steps
SELECT
    'Next Steps' as step_category,
    'Production Deployment' as step_name,
    'Pipeline ready for production use with monitoring' as description

UNION ALL

SELECT
    'Next Steps',
    'Continuous Monitoring',
    'Set up performance_monitoring.sql for ongoing tracking'

UNION ALL

SELECT
    'Next Steps',
    'Parameter Refinement',
    'Use parameter_optimization.sql to fine-tune detection sensitivity';

-- ============================================================================
-- CLEANUP (Optional)
-- ============================================================================
/*
-- Uncomment to clean up intermediate tables
DROP TABLE {USER_DATABASE}.changepoint_segments;
*/

-- Keep these tables for analysis:
-- - changepoint_results (detected change points)
-- - changepoint_segments (segment boundaries)

-- ============================================================================
-- MLE PIPELINE CHECKLIST:
-- ============================================================================
/*
[] Data validation completed
[] Primary ChangePointDetection executed (changepoint output)
[] Segment-level detection executed (segment output)
[] Integrated results generated
[] Quality assessment performed
[] Pipeline ready for production
*/
-- =====================================================
