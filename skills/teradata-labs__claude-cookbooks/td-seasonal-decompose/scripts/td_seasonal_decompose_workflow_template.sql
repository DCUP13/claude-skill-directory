-- Complete TD_SEASONALNORMALIZE UAF Workflow Template
-- Unbounded Array Framework implementation

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table name
-- 3. Replace {TIMESTAMP_COLUMN} with your time column
-- 4. Replace {VALUE_COLUMNS} with your value columns
-- 5. Configure UAF-specific parameters based on your data

-- ============================================================================
-- PREREQUISITE: Run uaf_table_analysis.sql first to understand your data structure
-- ============================================================================

-- 1. UAF Data Preparation
DROP TABLE IF EXISTS uaf_prepared_data;
CREATE MULTISET TABLE uaf_prepared_data AS (
    SELECT
        {TIMESTAMP_COLUMN} as time_index,
        {VALUE_COLUMNS} as series_values,
        ROW_NUMBER() OVER (ORDER BY {TIMESTAMP_COLUMN}) as sequence_id
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMNS} IS NOT NULL
    ORDER BY {TIMESTAMP_COLUMN}
) WITH DATA;

-- 2. TD_SEASONALNORMALIZE Execution
DROP TABLE IF EXISTS td_seasonal_decompose_results;
CREATE MULTISET TABLE td_seasonal_decompose_results AS (
    -- Use EXECUTE FUNCTION syntax:
-- EXECUTE FUNCTION INTO VOLATILE ART(seasonalnormalize_results)
-- TD_SEASONALNORMALIZE(
--     SERIES_SPEC(TABLE_NAME(input_table), SERIES_ID(id_col),
--         ROW_AXIS(TIMECODE(time_col)),
--         PAYLOAD(FIELDS(value_col), CONTENT(REAL))),
--     FUNC_PARAMS(SEASON_CYCLE(12))
-- );
-- SELECT * FROM seasonalnormalize_results
) WITH DATA;

-- 3. Results Analysis and Interpretation
SELECT
    'UAF Analysis Complete' as Status,
    COUNT(*) as ProcessedRows,
    MIN(time_index) as StartTime,
    MAX(time_index) as EndTime,
    CURRENT_TIMESTAMP as CompletionTime
FROM td_seasonal_decompose_results;

-- 4. Results Export (if needed)
SELECT * FROM td_seasonal_decompose_results
ORDER BY time_index;

-- 6. Cleanup (optional)
-- DROP TABLE uaf_prepared_data;
-- DROP TABLE td_seasonal_decompose_results;

/*
UAF CONFIGURATION CHECKLIST:
□ Verify time series data is properly indexed
□ Ensure regular sampling intervals (recommended)
□ Configure function-specific parameters
□ Validate array dimensions for UAF processing
□ Check memory requirements for large datasets
□ Test with subset before full execution
□ Monitor UAF execution performance
□ Validate results quality and interpretation
*/