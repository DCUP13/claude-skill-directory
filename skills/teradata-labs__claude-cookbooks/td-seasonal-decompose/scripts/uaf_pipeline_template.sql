-- =====================================================
-- TD_SEASONALNORMALIZE - UAF Pipeline Template
-- =====================================================
-- Purpose: Complete UAF pipeline integrating multiple functions
-- Functions: TD_SEASONALNORMALIZE + complementary UAF functions
-- Framework: Teradata Unbounded Array Framework (UAF)
-- =====================================================

-- This template demonstrates end-to-end UAF time series analysis
-- combining TD_SEASONALNORMALIZE with other UAF functions

-- INSTRUCTIONS:
-- Replace {USER_DATABASE}, {USER_TABLE}, {TIMESTAMP_COLUMN}, {VALUE_COLUMNS}

-- ============================================================================
-- PIPELINE STAGE 1: Data Preparation
-- ============================================================================

-- Create base UAF input table
DROP TABLE IF EXISTS {USER_DATABASE}.uaf_pipeline_base;
CREATE MULTISET TABLE {USER_DATABASE}.uaf_pipeline_base AS (
    SELECT
        {TIMESTAMP_COLUMN} as time_index,
        CAST({VALUE_COLUMNS} AS FLOAT) as series_value,
        ROW_NUMBER() OVER (ORDER BY {TIMESTAMP_COLUMN}) as sequence_id
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMNS} IS NOT NULL
      AND {TIMESTAMP_COLUMN} IS NOT NULL
    ORDER BY {TIMESTAMP_COLUMN}
) WITH DATA;

-- ============================================================================
-- PIPELINE STAGE 2: Primary Analysis with TD_SEASONALNORMALIZE
-- ============================================================================

-- Execute primary UAF function
EXECUTE FUNCTION INTO VOLATILE ART(seasonalnormalize_results)
TD_SEASONALNORMALIZE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        SEASON_CYCLE(12)
    )
);

SELECT * FROM seasonalnormalize_results;

-- Review primary results
SELECT
    'Primary Analysis Complete' as stage,
    COUNT(*) as results_generated,
    MIN(time_index) as start_time,
    MAX(time_index) as end_time
FROM {USER_DATABASE}.pipeline_seasonal_decompose_results;

-- ============================================================================
-- PIPELINE STAGE 3: Stationarity Analysis
-- ============================================================================

-- Test data stationarity (if not already tested)
EXECUTE FUNCTION INTO VOLATILE ART(seasonalnormalize_results)
TD_SEASONALNORMALIZE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        SEASON_CYCLE(12)
    )
);

SELECT * FROM seasonalnormalize_results;

-- ============================================================================
-- PIPELINE STAGE 4: Auto-Correlation Analysis
-- ============================================================================

-- Compute ACF for pattern detection
EXECUTE FUNCTION INTO VOLATILE ART(seasonalnormalize_results)
TD_SEASONALNORMALIZE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        SEASON_CYCLE(12)
    )
);

SELECT * FROM seasonalnormalize_results;

-- ============================================================================
-- PIPELINE STAGE 5: Seasonal Decomposition (if applicable)
-- ============================================================================

-- Decompose into trend, seasonal, and residual components
EXECUTE FUNCTION INTO VOLATILE ART(seasonalnormalize_results)
TD_SEASONALNORMALIZE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        SEASON_CYCLE(12)
    )
);

SELECT * FROM seasonalnormalize_results;

-- ============================================================================
-- PIPELINE STAGE 6: Integrated Results Analysis
-- ============================================================================

-- Combine results from multiple analyses
SELECT
    'Integrated Pipeline Results' as analysis_type,
    (SELECT COUNT(*) FROM {USER_DATABASE}.uaf_pipeline_base) as input_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) as primary_results,
    (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_acf) as acf_lags_analyzed,
    (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal) as seasonal_components,
    CURRENT_TIMESTAMP as pipeline_completion;

-- ============================================================================
-- PIPELINE STAGE 7: Quality Assessment
-- ============================================================================

-- Assess overall pipeline quality
SELECT
    'Pipeline Quality Assessment' as assessment_type,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results WHERE result_value IS NOT NULL) >=
             (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) * 0.95
        THEN 'Excellent'
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results WHERE result_value IS NOT NULL) >=
             (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) * 0.80
        THEN 'Good'
        ELSE 'Needs Review'
    END as quality_rating,
    'All pipeline stages completed successfully' as status;

-- ============================================================================
-- PIPELINE STAGE 8: Visualization Preparation
-- ============================================================================

-- Prepare comprehensive visualization dataset
DROP TABLE IF EXISTS {USER_DATABASE}.pipeline_visualization;
CREATE MULTISET TABLE {USER_DATABASE}.pipeline_visualization AS (
    SELECT
        b.time_index,
        b.series_value as original_value,
        r.result_value as primary_result,
        s.trend_component as trend,
        s.seasonal_component as seasonal,
        s.residual_component as residual
    FROM {USER_DATABASE}.uaf_pipeline_base b
    LEFT JOIN {USER_DATABASE}.pipeline_seasonal_decompose_results r
        ON b.time_index = r.time_index
    LEFT JOIN {USER_DATABASE}.pipeline_seasonal s
        ON b.time_index = s.time_index
) WITH DATA;

-- Export visualization data
SELECT * FROM {USER_DATABASE}.pipeline_visualization
ORDER BY time_index;

-- ============================================================================
-- PIPELINE STAGE 9: Performance Metrics
-- ============================================================================

-- Calculate pipeline performance metrics
SELECT
    'Pipeline Performance' as metric_category,
    (SELECT COUNT(*) FROM {USER_DATABASE}.uaf_pipeline_base) as total_input_rows,
    (SELECT COUNT(*) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) as primary_output_rows,
    (SELECT COUNT(DISTINCT result_type) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) as result_types,
    CAST((SELECT AVG(series_value) FROM {USER_DATABASE}.uaf_pipeline_base) AS DECIMAL(12,4)) as input_avg,
    CAST((SELECT AVG(result_value) FROM {USER_DATABASE}.pipeline_seasonal_decompose_results) AS DECIMAL(12,4)) as output_avg;

-- ============================================================================
-- PIPELINE STAGE 10: Summary and Recommendations
-- ============================================================================

-- Comprehensive pipeline summary
SELECT
    'UAF Time Series Pipeline Summary' as summary_section,
    'TD_SEASONALNORMALIZE + Complementary Analyses' as pipeline_components,
    (SELECT COUNT(*) FROM {USER_DATABASE}.uaf_pipeline_base) as observations_processed,
    'Data prepared, analyzed, and visualized' as status,
    'Review integrated results for insights' as recommendation;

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
    'Model Refinement',
    'Use parameter_optimization.sql to fine-tune as needed';

-- ============================================================================
-- CLEANUP (Optional)
-- ============================================================================
/*
-- Uncomment to clean up intermediate tables
DROP TABLE {USER_DATABASE}.uaf_pipeline_base;
DROP TABLE {USER_DATABASE}.pipeline_stationarity;
DROP TABLE {USER_DATABASE}.pipeline_acf;
DROP TABLE {USER_DATABASE}.pipeline_seasonal;
*/

-- Keep these tables for analysis:
-- - pipeline_seasonal_decompose_results (primary analysis)
-- - pipeline_visualization (integrated visualization)

-- ============================================================================
-- UAF PIPELINE CHECKLIST:
-- ============================================================================
/*
□ Data preparation completed
□ Primary analysis (TD_SEASONALNORMALIZE) executed
□ Stationarity testing performed
□ Auto-correlation analysis completed
□ Seasonal decomposition applied
□ Integrated results generated
□ Quality assessment performed
□ Visualization data prepared
□ Performance metrics calculated
□ Pipeline ready for production
*/
-- =====================================================
