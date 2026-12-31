-- Complete ChangePointDetection MLE Workflow Template
-- Machine Learning Engine table-operator implementation

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table name
-- 3. Replace {SERIES_ID_COLUMN} with your partition/grouping column
-- 4. Replace {TIME_COLUMN} with your temporal column
-- 5. Replace {VALUE_COLUMN} with your numeric value column
-- 6. Configure MLE-specific parameters based on your data

-- ============================================================================
-- PREREQUISITE: Run table_analysis.sql first to understand your data structure
-- ============================================================================

-- 1. Data Validation
SELECT TOP 20
    {SERIES_ID_COLUMN},
    {TIME_COLUMN},
    {VALUE_COLUMN}
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL
ORDER BY {SERIES_ID_COLUMN}, {TIME_COLUMN};

-- 2. ChangePointDetection Execution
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

-- 3. Results Analysis and Interpretation
SELECT
    'MLE Analysis Complete' as Status,
    COUNT(*) as ChangePointsDetected,
    CURRENT_TIMESTAMP as CompletionTime
FROM {USER_DATABASE}.changepoint_results;

-- 4. Results Export
SELECT * FROM {USER_DATABASE}.changepoint_results
ORDER BY 1;

-- 5. Cleanup (optional)
-- DROP TABLE {USER_DATABASE}.changepoint_results;

/*
MLE CONFIGURATION CHECKLIST:
[] Verify time series data has proper PARTITION BY column
[] Ensure time column supports ORDER BY for temporal ordering
[] Configure TargetColumn for the value to analyze
[] Set appropriate SegmentationMethod for your data distribution
[] Choose SearchMethod (binary is faster, linear is more thorough)
[] Set MaxChangeNum based on expected number of change points
[] Select Penalty criterion (BIC is more conservative, AIC less so)
[] Test with subset before full execution
[] Monitor MLE execution performance
[] Validate results quality and interpretation
*/
