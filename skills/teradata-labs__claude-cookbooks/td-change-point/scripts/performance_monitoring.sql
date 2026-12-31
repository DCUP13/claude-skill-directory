-- =====================================================
-- ChangePointDetection - Performance Monitoring
-- =====================================================
-- Purpose: Monitor and optimize ChangePointDetection execution
-- Function: ChangePointDetection performance tracking
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- This script monitors MLE function execution, resource usage,
-- and optimization opportunities for production workloads

-- INSTRUCTIONS:
-- Replace {USER_DATABASE} with your database name

-- ============================================================================
-- MONITORING STAGE 1: Execution Time Tracking
-- ============================================================================

-- Create performance log table (one-time setup)
-- Uncomment and run once to create the table
/*
CREATE MULTISET TABLE {USER_DATABASE}.mle_performance_log (
    execution_id INTEGER,
    function_name VARCHAR(100),
    database_name VARCHAR(100),
    table_name VARCHAR(100),
    start_timestamp TIMESTAMP,
    end_timestamp TIMESTAMP,
    duration_seconds DECIMAL(12,2),
    n_observations INTEGER,
    n_series INTEGER,
    status VARCHAR(50),
    error_message VARCHAR(1000)
) PRIMARY INDEX (execution_id);

-- Create sequence for execution IDs
CREATE SEQUENCE {USER_DATABASE}.mle_execution_seq
    AS INTEGER
    START WITH 1
    INCREMENT BY 1
    MINVALUE 1
    NO MAXVALUE
    NO CYCLE;
*/

-- Log execution start
INSERT INTO {USER_DATABASE}.mle_performance_log (
    execution_id,
    function_name,
    database_name,
    table_name,
    start_timestamp,
    n_observations,
    status
)
SELECT
    NEXT VALUE FOR {USER_DATABASE}.mle_execution_seq,
    'ChangePointDetection',
    '{USER_DATABASE}',
    '{USER_TABLE}',
    CURRENT_TIMESTAMP,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}),
    'RUNNING';

-- ============================================================================
-- MONITORING STAGE 2: Resource Usage Analysis
-- ============================================================================

-- Check table statistics and data distribution
SELECT
    DatabaseName,
    TableName,
    CurrentPerm as current_perm_bytes,
    CurrentPerm / 1024 / 1024 as current_perm_mb,
    PeakPerm as peak_perm_bytes,
    PeakPerm / 1024 / 1024 as peak_perm_mb,
    (PeakPerm - CurrentPerm) / 1024 / 1024 as temp_space_mb
FROM DBC.TableSize
WHERE DatabaseName = '{USER_DATABASE}'
  AND TableName IN ('{USER_TABLE}', 'changepoint_results')
ORDER BY TableName;

-- ============================================================================
-- MONITORING STAGE 3: Query Performance Statistics
-- ============================================================================

-- Monitor recent ChangePointDetection executions
SELECT
    QueryID,
    UserName,
    StartTime,
    CAST((FirstRespTime - StartTime) HOUR(4) TO SECOND(2)) as response_time,
    CAST((LastRespTime - StartTime) HOUR(4) TO SECOND(2)) as total_runtime,
    AMPCPUTime,
    TotalIOCount,
    ReqIOKB / 1024 as req_io_mb,
    UsedIOKB / 1024 as used_io_mb,
    NumResultRows
FROM DBC.QryLog
WHERE QueryText LIKE '%ChangePointDetection%'
  AND LogDate >= CURRENT_DATE - 7
  AND UserName = USER
ORDER BY StartTime DESC;

-- ============================================================================
-- MONITORING STAGE 4: Result Quality Metrics
-- ============================================================================

-- Analyze result quality and completeness
SELECT
    'Result Quality Analysis' as metric_category,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as n_input_observations,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as n_changepoints_detected,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) > 0
        THEN 'Change points detected successfully'
        ELSE 'No change points detected - review parameters'
    END as quality_assessment;

-- ============================================================================
-- MONITORING STAGE 5: Memory and Storage Optimization
-- ============================================================================

-- Analyze result table sizes
SELECT
    'Storage Analysis' as analysis_type,
    (SELECT COUNT(*) FROM {USER_DATABASE}.changepoint_results) as total_result_rows,
    (SELECT SUM(CurrentPerm) / 1024 / 1024
     FROM DBC.TableSize
     WHERE DatabaseName = '{USER_DATABASE}'
       AND TableName = 'changepoint_results') as total_size_mb;

-- Identify optimization opportunities
SELECT
    'Optimization Recommendations' as recommendation_type,
    CASE
        WHEN (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) > 1000000
        THEN 'Large dataset - ensure PARTITION BY distributes work evenly across AMPs'
        ELSE 'Current dataset size is manageable for single-pass processing'
    END as data_partitioning,
    CASE
        WHEN (SELECT COUNT(DISTINCT {SERIES_ID_COLUMN}) FROM {USER_DATABASE}.{USER_TABLE}) > 1000
        THEN 'Many series - good for parallel AMP processing via PARTITION BY'
        ELSE 'Few series - consider if finer partitioning is possible'
    END as partition_optimization;

-- ============================================================================
-- MONITORING STAGE 6: Error Detection and Handling
-- ============================================================================

-- Check for potential data quality issues in input
SELECT
    'Data Quality Checks' as check_category,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE} WHERE {VALUE_COLUMN} IS NULL) as null_values,
    (SELECT COUNT(*)
     FROM {USER_DATABASE}.{USER_TABLE}
     WHERE ABS(CAST({VALUE_COLUMN} AS FLOAT) -
           (SELECT AVG(CAST({VALUE_COLUMN} AS FLOAT)) FROM {USER_DATABASE}.{USER_TABLE})) >
           3 * (SELECT STDDEV(CAST({VALUE_COLUMN} AS FLOAT)) FROM {USER_DATABASE}.{USER_TABLE})) as outliers_3sd,
    (SELECT COUNT(DISTINCT {TIME_COLUMN}) FROM {USER_DATABASE}.{USER_TABLE}) as distinct_timestamps,
    (SELECT COUNT(*) FROM {USER_DATABASE}.{USER_TABLE}) as total_rows;

-- ============================================================================
-- MONITORING STAGE 7: Execution Benchmarking
-- ============================================================================

-- Compare execution times across runs
SELECT
    execution_id,
    function_name,
    n_observations,
    duration_seconds,
    duration_seconds / NULLIF(n_observations, 0) * 1000 as seconds_per_1000_observations,
    status,
    start_timestamp,
    CASE
        WHEN duration_seconds < 10 THEN 'Fast (<10s)'
        WHEN duration_seconds < 60 THEN 'Moderate (<1min)'
        WHEN duration_seconds < 300 THEN 'Slow (<5min)'
        ELSE 'Very slow (>5min)'
    END as performance_category
FROM {USER_DATABASE}.mle_performance_log
WHERE function_name = 'ChangePointDetection'
  AND status = 'COMPLETED'
ORDER BY start_timestamp DESC
LIMIT 20;

-- ============================================================================
-- MONITORING STAGE 8: Production Health Dashboard
-- ============================================================================

-- Overall ChangePointDetection health metrics
SELECT
    'MLE Performance Dashboard' as dashboard_section,
    COUNT(*) as total_executions,
    SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) as successful_executions,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) as failed_executions,
    CAST(AVG(CASE WHEN status = 'COMPLETED' THEN duration_seconds ELSE NULL END) AS DECIMAL(12,2)) as avg_duration_seconds,
    CAST(MIN(CASE WHEN status = 'COMPLETED' THEN duration_seconds ELSE NULL END) AS DECIMAL(12,2)) as min_duration_seconds,
    CAST(MAX(CASE WHEN status = 'COMPLETED' THEN duration_seconds ELSE NULL END) AS DECIMAL(12,2)) as max_duration_seconds,
    CAST(AVG(n_observations) AS INTEGER) as avg_observations
FROM {USER_DATABASE}.mle_performance_log
WHERE function_name = 'ChangePointDetection'
  AND start_timestamp >= CURRENT_TIMESTAMP - INTERVAL '30' DAY;

-- ============================================================================
-- MONITORING STAGE 9: Update Performance Log (Post-Execution)
-- ============================================================================

-- Update execution log with completion metrics
UPDATE {USER_DATABASE}.mle_performance_log
SET
    end_timestamp = CURRENT_TIMESTAMP,
    duration_seconds = CAST((CURRENT_TIMESTAMP - start_timestamp) SECOND(4,2) AS DECIMAL(12,2)),
    status = 'COMPLETED'
WHERE execution_id = (SELECT MAX(execution_id)
                      FROM {USER_DATABASE}.mle_performance_log
                      WHERE function_name = 'ChangePointDetection');

-- ============================================================================
-- PERFORMANCE MONITORING SUMMARY
-- ============================================================================

SELECT
    'Performance Monitoring Complete' as status,
    CURRENT_TIMESTAMP as monitoring_timestamp,
    'Review alerts and optimization recommendations above' as action_required;

-- ============================================================================
-- PERFORMANCE MONITORING CHECKLIST:
-- ============================================================================
/*
[] Execution time tracked and logged
[] Resource usage analyzed (CPU, I/O, storage)
[] Result quality metrics calculated
[] Storage optimization opportunities identified
[] Data quality issues detected
[] Performance benchmarks established
[] Health dashboard metrics updated
[] Performance log updated with results
*/
-- =====================================================
