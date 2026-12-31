-- Complete TD_ACF UAF Workflow Template
-- Unbounded Array Framework implementation using EXECUTE FUNCTION INTO ART

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table name
-- 3. Replace {TIME_COLUMN} with your timestamp column
-- 4. Replace {SERIES_ID_COL} with your series identifier column
-- 5. Replace {VALUE_COL} with your numeric value column
-- 6. Configure FUNC_PARAMS based on your data

-- ============================================================================
-- PREREQUISITE: Run uaf_table_analysis.sql first to understand your data structure
-- ============================================================================

-- 1. Execute TD_ACF
EXECUTE FUNCTION COLUMNS(OUT_{VALUE_COL} AS {VALUE_COL}) INTO VOLATILE ART(acf_results)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        SERIES_ID({SERIES_ID_COL}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        PAYLOAD(FIELDS({VALUE_COL}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        MAXLAGS(20),       -- Adjust: max lag to compute
        FUNC_TYPE(0),      -- 0 = standard ACF
        QSTAT(1),          -- 1 = include Q-statistics
        DEMEAN(1),         -- 1 = subtract mean first
        ALPHA(0.05)        -- Significance level for CI
    )
);

-- 2. View Results
SELECT * FROM acf_results
ORDER BY 1;

/*
UAF CONFIGURATION CHECKLIST:
[] Verify SERIES_ID column correctly identifies each series
[] Verify ROW_AXIS TIMECODE column is the timestamp
[] Verify PAYLOAD FIELDS column is the numeric value to analyze
[] Adjust MAXLAGS based on your data length (rule of thumb: N/4)
[] Set ALPHA for desired confidence interval width
[] Results are stored in volatile ART table 'acf_results'
*/
