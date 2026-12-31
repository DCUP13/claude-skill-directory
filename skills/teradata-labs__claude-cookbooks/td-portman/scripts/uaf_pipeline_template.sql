-- UAF Pipeline Template for TD_PORTMAN
-- Multi-function workflow for PORTMAN in model preparation pipeline

-- ============================================================================
-- PIPELINE: Model Fit → Residuals → Portmanteau Test → Diagnostics → Model Refinement
-- ============================================================================

-- Stage 1: Data Preparation
EXECUTE FUNCTION INTO VOLATILE ART(portman_results)
TD_PORTMAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        LAGS(12)
    )
);

SELECT * FROM portman_results;

-- Stage 2: Execute TD_PORTMAN with optimal parameters
EXECUTE FUNCTION INTO VOLATILE ART(portman_results)
TD_PORTMAN(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COLUMN}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        LAGS(12)
    )
);

SELECT * FROM portman_results;

-- Stage 3: Results Analysis
SELECT
    'TD_PORTMAN Pipeline Results' as ReportType,
    COUNT(*) as TotalRecords,
    CURRENT_TIMESTAMP as CompletionTime
FROM td_portman_pipeline_results;

-- Stage 4: Export results for downstream processing
SELECT * FROM td_portman_pipeline_results
ORDER BY time_index;

/*
TD_PORTMAN PIPELINE INTEGRATION:

UPSTREAM DEPENDENCIES:
- TD_DATA_PREPARATION: Clean, validated time series data
- Parameter optimization: Optimal function parameters

DOWNSTREAM CONSUMERS:
- Performance monitoring: Track function execution
- Result interpretation: Analyze outputs
- Production deployment: Apply to live data

PIPELINE BEST PRACTICES:
□ Apply optimal parameters from parameter_optimization.sql
□ Validate input data quality before processing
□ Log pipeline execution metadata
□ Monitor performance metrics
□ Handle errors gracefully
□ Document configuration choices

TYPICAL UAF WORKFLOW:
1. TD_DATA_PREPARATION → Clean data
2. TD_PARAMETER_ESTIMATION → Estimate parameters
3. TD_MODEL_SELECTION → Choose best model
4. TD_CROSS_VALIDATION → Validate model
5. TD_SMOOTHING → Clean residuals/signals (if needed)
6. TD_PORTMAN → Diagnostic testing

NEXT STEPS:
- Customize for your specific use case
- Integrate with other UAF functions
- Add domain-specific validations
- Implement automated scheduling
- Monitor pipeline health
*/
