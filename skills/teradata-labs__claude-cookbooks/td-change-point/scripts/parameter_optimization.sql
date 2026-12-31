-- =====================================================
-- ChangePointDetection - Parameter Optimization
-- =====================================================
-- Purpose: Optimize parameters for change point detection
-- Function: ChangePointDetection with parameter testing
-- Framework: Teradata Machine Learning Engine (MLE)
-- =====================================================

-- PREREQUISITE: Run mle_data_preparation.sql first

-- This script tests multiple parameter configurations to find optimal settings
-- for your specific time series data and analytical objectives

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE} with your database name
-- 2. Replace {USER_TABLE} with your time series table
-- 3. Replace {SERIES_ID_COLUMN}, {TIME_COLUMN}, {VALUE_COLUMN}
-- 4. Adjust parameter values based on your data characteristics
-- 5. Review comparison results to select best configuration

-- ============================================================================
-- STEP 1: Configuration 1 - Conservative (BIC penalty, binary search)
-- ============================================================================

DROP TABLE IF EXISTS {USER_DATABASE}.changepoint_config1;
CREATE MULTISET TABLE {USER_DATABASE}.changepoint_config1 AS (
    SELECT * FROM ChangePointDetection (
        ON {USER_DATABASE}.{USER_TABLE} AS InputTable
        PARTITION BY {SERIES_ID_COLUMN}
        ORDER BY {TIME_COLUMN}
        USING
        TargetColumn('{VALUE_COLUMN}')
        SegmentationMethod('normal_distribution')
        SearchMethod('binary')
        MaxChangeNum(5)
        Penalty('BIC')
        OutputOption('changepoint')
    ) AS dt
) WITH DATA;

-- ============================================================================
-- STEP 2: Configuration 2 - Moderate (BIC penalty, more change points)
-- ============================================================================

DROP TABLE IF EXISTS {USER_DATABASE}.changepoint_config2;
CREATE MULTISET TABLE {USER_DATABASE}.changepoint_config2 AS (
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

-- ============================================================================
-- STEP 3: Configuration 3 - Sensitive (AIC penalty, more change points)
-- ============================================================================

DROP TABLE IF EXISTS {USER_DATABASE}.changepoint_config3;
CREATE MULTISET TABLE {USER_DATABASE}.changepoint_config3 AS (
    SELECT * FROM ChangePointDetection (
        ON {USER_DATABASE}.{USER_TABLE} AS InputTable
        PARTITION BY {SERIES_ID_COLUMN}
        ORDER BY {TIME_COLUMN}
        USING
        TargetColumn('{VALUE_COLUMN}')
        SegmentationMethod('normal_distribution')
        SearchMethod('binary')
        MaxChangeNum(15)
        Penalty('AIC')
        OutputOption('changepoint')
    ) AS dt
) WITH DATA;

-- ============================================================================
-- STEP 4: Compare Parameter Configurations
-- ============================================================================

-- Compare number of change points detected across configurations
SELECT
    'Config 1 (Conservative: BIC, max=5)' as config_name,
    COUNT(*) as changepoints_detected
FROM {USER_DATABASE}.changepoint_config1

UNION ALL

SELECT
    'Config 2 (Moderate: BIC, max=10)',
    COUNT(*)
FROM {USER_DATABASE}.changepoint_config2

UNION ALL

SELECT
    'Config 3 (Sensitive: AIC, max=15)',
    COUNT(*)
FROM {USER_DATABASE}.changepoint_config3

ORDER BY config_name;

-- ============================================================================
-- STEP 5: Detailed Configuration Comparison
-- ============================================================================

-- View change points from each configuration side by side
SELECT 'Config 1' as source, * FROM {USER_DATABASE}.changepoint_config1
UNION ALL
SELECT 'Config 2' as source, * FROM {USER_DATABASE}.changepoint_config2
UNION ALL
SELECT 'Config 3' as source, * FROM {USER_DATABASE}.changepoint_config3
ORDER BY 1;

-- ============================================================================
-- STEP 6: Parameter Selection Guidance
-- ============================================================================

-- Selection criteria and recommendations
SELECT
    'Parameter Optimization Guidance' as guideline_type,
    'BIC penalty is more conservative (fewer change points)' as bic_note,
    'AIC penalty is less restrictive (more change points)' as aic_note,
    'Binary search is faster; increase MaxChangeNum for more sensitivity' as search_note,
    'Choose configuration that best matches domain knowledge' as recommendation;

-- ============================================================================
-- STEP 7: Best Configuration Summary
-- ============================================================================

SELECT
    'RECOMMENDED CONFIGURATION' as selection_result,
    'Review comparison results above to select optimal parameters' as guidance,
    'Use selected parameters in td_change_point_workflow.sql' as next_step;

-- ============================================================================
-- CLEANUP (Optional)
-- ============================================================================
/*
-- Uncomment to remove test configuration tables after selection
DROP TABLE {USER_DATABASE}.changepoint_config1;
DROP TABLE {USER_DATABASE}.changepoint_config2;
DROP TABLE {USER_DATABASE}.changepoint_config3;
*/

-- ============================================================================
-- PARAMETER OPTIMIZATION CHECKLIST:
-- ============================================================================
/*
[] Multiple parameter configurations tested (BIC vs AIC, varying MaxChangeNum)
[] Results compared across configurations
[] Change point counts evaluated
[] Best configuration identified based on domain knowledge
[] Parameters documented for workflow
[] Ready to proceed with optimized settings
*/
-- =====================================================
