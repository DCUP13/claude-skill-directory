-- MLE Time Series Table Analysis Script
-- This script analyzes time series data structure for ChangePointDetection

-- Step 1: Time Series Structure Discovery
SELECT
    ColumnName,
    ColumnType,
    Nullable,
    CASE
        WHEN ColumnType IN ('DATE', 'TIME', 'TIMESTAMP')
        THEN 'TEMPORAL - candidate for ORDER BY'
        WHEN ColumnType IN ('INTEGER', 'BIGINT', 'DECIMAL', 'NUMERIC', 'FLOAT', 'DOUBLE PRECISION')
        THEN 'NUMERIC - candidate for TargetColumn'
        WHEN ColumnType IN ('VARCHAR', 'CHAR', 'CLOB')
        THEN 'TEXT - candidate for PARTITION BY'
        ELSE 'OTHER'
    END as DataCategory
FROM DBC.ColumnsV
WHERE DatabaseName = '{USER_DATABASE}'
AND TableName = '{USER_TABLE}'
ORDER BY ColumnId;

-- Step 2: Time Series Data Profile
SELECT
    'Time Series Statistics' as AnalysisType,
    COUNT(*) as TotalRows,
    MIN({TIME_COLUMN}) as MinTimestamp,
    MAX({TIME_COLUMN}) as MaxTimestamp,
    COUNT(DISTINCT {TIME_COLUMN}) as UniqueTimestamps,
    COUNT(DISTINCT {SERIES_ID_COLUMN}) as UniqueSeries,
    CURRENT_TIMESTAMP as AnalysisTime
FROM {USER_DATABASE}.{USER_TABLE};

-- Step 3: Series Distribution (for PARTITION BY planning)
SELECT
    {SERIES_ID_COLUMN},
    COUNT(*) as ObservationCount,
    MIN({TIME_COLUMN}) as FirstObservation,
    MAX({TIME_COLUMN}) as LastObservation
FROM {USER_DATABASE}.{USER_TABLE}
GROUP BY {SERIES_ID_COLUMN}
ORDER BY ObservationCount DESC;

-- Step 4: Sampling Frequency Analysis
SELECT
    'Sampling Analysis' as MetricType,
    AVG(time_diff) as AvgInterval,
    STDDEV(time_diff) as StdDevInterval,
    MIN(time_diff) as MinInterval,
    MAX(time_diff) as MaxInterval
FROM (
    SELECT
        {TIME_COLUMN},
        {TIME_COLUMN} - LAG({TIME_COLUMN})
        OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) as time_diff
    FROM {USER_DATABASE}.{USER_TABLE}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY {SERIES_ID_COLUMN} ORDER BY {TIME_COLUMN}) > 1
) t;

-- Step 5: Value Column Statistics
SELECT
    '{VALUE_COLUMN}' as ColumnName,
    COUNT(*) as NonNullCount,
    COUNT(*) - COUNT({VALUE_COLUMN}) as NullCount,
    AVG(CAST({VALUE_COLUMN} AS FLOAT)) as MeanValue,
    STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) as StdDev,
    MIN(CAST({VALUE_COLUMN} AS FLOAT)) as MinValue,
    MAX(CAST({VALUE_COLUMN} AS FLOAT)) as MaxValue
FROM {USER_DATABASE}.{USER_TABLE}
WHERE {VALUE_COLUMN} IS NOT NULL;

-- Step 6: MLE Readiness Check
SELECT
    'MLE Readiness' as CheckType,
    CASE
        WHEN COUNT(DISTINCT {SERIES_ID_COLUMN}) >= 1
         AND MIN(obs_count) >= 30
        THEN 'Ready for ChangePointDetection'
        ELSE 'May need preprocessing - check series lengths'
    END as Status,
    COUNT(DISTINCT {SERIES_ID_COLUMN}) as NumberOfSeries,
    SUM(obs_count) as TotalObservations,
    MIN(obs_count) as MinObsPerSeries
FROM (
    SELECT
        {SERIES_ID_COLUMN},
        COUNT(*) as obs_count
    FROM {USER_DATABASE}.{USER_TABLE}
    WHERE {VALUE_COLUMN} IS NOT NULL
    GROUP BY {SERIES_ID_COLUMN}
) series_stats;

/*
MLE-Specific Considerations:
1. Replace {USER_DATABASE} with actual database name
2. Replace {USER_TABLE} with actual table name
3. Replace {SERIES_ID_COLUMN} with column for PARTITION BY
4. Replace {TIME_COLUMN} with temporal column for ORDER BY
5. Replace {VALUE_COLUMN} with numeric value column for TargetColumn
6. Ensure each series has sufficient observations (>=30 recommended)
7. Check for regular sampling intervals within each series
*/
