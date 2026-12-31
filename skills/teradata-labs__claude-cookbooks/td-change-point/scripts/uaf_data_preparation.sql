-- =====================================================
-- ChangePointDetection - MLE Data Preparation
-- =====================================================
-- Purpose: Prepare time series data for MLE change point detection
-- Function: ChangePointDetection
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- INSTRUCTIONS:
-- Replace {USER_DATABASE}, {USER_TABLE}, {SERIES_ID_COLUMN},
-- {TIME_COLUMN}, {VALUE_COLUMN} with your actual values

-- ============================================================================
-- STEP 1: Validate Time Series Structure
-- ============================================================================

-- Check time series data structure
SELECT TOP 20
    {SERIES_ID_COLUMN},
    {TIME_COLUMN},
    {VALUE_COLUMN}
FROM {USER_DATABASE}.{USER_TABLE}
ORDER BY {SERIES_ID_COLUMN}, {TIME_COLUMN};

-- ============================================================================
-- STEP 2: Series Distribution Analysis
-- ============================================================================

-- Check how many observations per series (important for PARTITION BY)
SELECT
    {SERIES_ID_COLUMN},
    COUNT(*) as observation_count,
    MIN({TIME_COLUMN}) as start_time,
    MAX({TIME_COLUMN}) as end_time
FROM {USER_DATABASE}.{USER_TABLE}
GROUP BY {SERIES_ID_COLUMN}
ORDER BY observation_count DESC;

-- ============================================================================
-- STEP 3: Gap Detection and Frequency Analysis
-- ============================================================================

-- Check for gaps in time series
WITH time_diffs AS (
    SELECT
        {SERIES_ID_COLUMN},
        {TIME_COLUMN} as current_time,
        {VALUE_COLUMN} as value,
        LAG({TIME_COLUMN}) OVER (
            PARTITION BY {SERIES_ID_COLUMN}
            ORDER BY {TIME_COLUMN}
        ) as prev_time,
        {TIME_COLUMN} - LAG({TIME_COLUMN}) OVER (
            PARTITION BY {SERIES_ID_COLUMN}
            ORDER BY {TIME_COLUMN}
        ) as time_diff
    FROM {USER_DATABASE}.{USER_TABLE}
)
SELECT
    {SERIES_ID_COLUMN},
    COUNT(*) as total_periods,
    COUNT(DISTINCT time_diff) as distinct_intervals,
    MIN(time_diff) as min_interval,
    MAX(time_diff) as max_interval,
    CASE
        WHEN COUNT(DISTINCT time_diff) = 1 THEN 'Regular intervals - optimal for detection'
        WHEN COUNT(DISTINCT time_diff) <= 3 THEN 'Nearly regular - acceptable'
        ELSE 'Irregular intervals - preprocessing recommended'
    END as regularity_status
FROM time_diffs
WHERE time_diff IS NOT NULL
GROUP BY {SERIES_ID_COLUMN};

-- ============================================================================
-- STEP 4: Time Series Statistics and Quality Checks
-- ============================================================================

-- Basic time series statistics per series
SELECT
    {SERIES_ID_COLUMN},
    COUNT(*) as n_observations,
    MIN({TIME_COLUMN}) as start_time,
    MAX({TIME_COLUMN}) as end_time,
    MIN(CAST({VALUE_COLUMN} AS FLOAT)) as min_value,
    MAX(CAST({VALUE_COLUMN} AS FLOAT)) as max_value,
    AVG(CAST({VALUE_COLUMN} AS FLOAT)) as mean_value,
    STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as std_dev,
    STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) / NULLIF(AVG(CAST({VALUE_COLUMN} AS FLOAT)), 0) as coefficient_of_variation
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL
GROUP BY {SERIES_ID_COLUMN};

-- ============================================================================
-- STEP 5: Missing Values and Outlier Detection
-- ============================================================================

-- Check for missing values and outliers
WITH value_stats AS (
    SELECT
        {SERIES_ID_COLUMN},
        AVG(CAST({VALUE_COLUMN} AS FLOAT)) as mean_val,
        STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as std_val
    FROM {USER_DATABASE}.{USER_TABLE}
    GROUP BY {SERIES_ID_COLUMN}
)
SELECT
    t.{SERIES_ID_COLUMN},
    COUNT(*) as total_observations,
    SUM(CASE WHEN t.{VALUE_COLUMN} IS NULL THEN 1 ELSE 0 END) as null_count,
    SUM(CASE
        WHEN ABS(CAST(t.{VALUE_COLUMN} AS FLOAT) - vs.mean_val) > 3 * vs.std_val
        THEN 1 ELSE 0
    END) as potential_outliers,
    CASE
        WHEN SUM(CASE WHEN t.{VALUE_COLUMN} IS NULL THEN 1 ELSE 0 END) = 0
        THEN 'Clean data - ready for MLE'
        ELSE 'Warning - contains missing values'
    END as data_quality_status
FROM {USER_DATABASE}.{USER_TABLE} t
JOIN value_stats vs ON t.{SERIES_ID_COLUMN} = vs.{SERIES_ID_COLUMN}
GROUP BY t.{SERIES_ID_COLUMN};

-- ============================================================================
-- STEP 6: MLE Data Readiness Check
-- ============================================================================

-- Final data readiness assessment
SELECT
    'ChangePointDetection Readiness' as status_type,
    COUNT(DISTINCT {SERIES_ID_COLUMN}) as n_series,
    COUNT(*) as n_total_observations,
    MIN(obs_per_series) as min_obs_per_series,
    AVG(obs_per_series) as avg_obs_per_series,
    CASE
        WHEN MIN(obs_per_series) >= 100 THEN 'EXCELLENT - Sufficient data for robust detection'
        WHEN MIN(obs_per_series) >= 50 THEN 'GOOD - Adequate data for detection'
        WHEN MIN(obs_per_series) >= 30 THEN 'ACCEPTABLE - Minimum data available'
        ELSE 'WARNING - Short series may affect detection quality'
    END as data_sufficiency,
    CASE
        WHEN MIN(obs_per_series) >= 30 THEN 'READY FOR ChangePointDetection'
        ELSE 'PROCEED WITH CAUTION'
    END as readiness
FROM (
    SELECT
        {SERIES_ID_COLUMN},
        COUNT(*) as obs_per_series
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMN} IS NOT NULL
    GROUP BY {SERIES_ID_COLUMN}
) series_counts;

-- ============================================================================
-- MLE DATA PREPARATION CHECKLIST:
-- ============================================================================
/*
[] Time series structure validated
[] Series distribution analyzed (PARTITION BY readiness)
[] Gaps and frequency analyzed per series
[] Time series statistics calculated
[] Missing values identified and handled
[] Outliers detected and reviewed
[] Data sufficiency confirmed per series
[] Ready to proceed to workflow execution
*/
-- =====================================================
