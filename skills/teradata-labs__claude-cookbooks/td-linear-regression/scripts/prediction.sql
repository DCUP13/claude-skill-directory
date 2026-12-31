-- =====================================================
-- TD_LinearRegressionPredict - Prediction Script
-- =====================================================
-- Purpose: Generate predictions using trained linear regression model
-- Input: Trained model table and test data
-- Output: Numeric predictions with residual analysis
-- =====================================================

-- Step 1: Verify model and test data exist
SELECT 'Model exists' as check_type, COUNT(*) as num_coefficients
FROM {database}.lr_model_out;

SELECT 'Test data exists' as check_type, COUNT(*) as record_count
FROM {database}.lr_train_test_split
WHERE train_flag = 0;

-- Step 2: Generate predictions on test set
DROP TABLE IF EXISTS {database}.lr_predictions_out;
CREATE MULTISET TABLE {database}.lr_predictions_out AS (
    SELECT * FROM TD_LinearRegressionPredict (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 0) AS InputTable
        ON {database}.lr_model_out AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- Step 3: View sample predictions with residuals
SELECT TOP 100
    {id_column},
    {target_column} as actual_value,
    CAST(prediction AS DECIMAL(18,4)) as predicted_value,
    CAST(({target_column} - prediction) AS DECIMAL(18,4)) as residual,
    CAST(ABS({target_column} - prediction) AS DECIMAL(18,4)) as abs_error,
    CASE WHEN {target_column} <> 0
        THEN CAST(ABS(({target_column} - prediction) / {target_column}) * 100 AS DECIMAL(10,2))
        ELSE NULL
    END as pct_error
FROM {database}.lr_predictions_out
ORDER BY ABS({target_column} - prediction) DESC;

-- Step 4: Calculate overall prediction metrics
SELECT
    COUNT(*) as total_predictions,
    CAST(AVG(({target_column} - prediction) * ({target_column} - prediction)) AS DECIMAL(18,6)) as mse,
    CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse,
    CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as mae,
    CAST(AVG(CASE WHEN {target_column} <> 0
        THEN ABS(({target_column} - prediction) / {target_column}) * 100
        ELSE NULL END) AS DECIMAL(10,4)) as mape_pct
FROM {database}.lr_predictions_out;

-- Step 5: R-squared calculation
SELECT
    'R-squared' as metric,
    CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
        / NULLIFZERO(SUM(({target_column} - avg_target) * ({target_column} - avg_target))))
        AS DECIMAL(10,6)) as value
FROM (
    SELECT p.*, AVG({target_column}) OVER() as avg_target
    FROM {database}.lr_predictions_out p
) sub;

-- Step 6: Residual analysis - check for patterns
SELECT
    CASE
        WHEN prediction <= sub.p20 THEN '1 - Lowest predictions'
        WHEN prediction <= sub.p40 THEN '2 - Low predictions'
        WHEN prediction <= sub.p60 THEN '3 - Medium predictions'
        WHEN prediction <= sub.p80 THEN '4 - High predictions'
        ELSE '5 - Highest predictions'
    END as prediction_range,
    COUNT(*) as count,
    CAST(AVG({target_column} - prediction) AS DECIMAL(18,4)) as mean_residual,
    CAST(STDDEV({target_column} - prediction) AS DECIMAL(18,4)) as stddev_residual,
    CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,4)) as mean_abs_error
FROM {database}.lr_predictions_out,
    (SELECT
        PERCENTILE_CONT(0.2) WITHIN GROUP (ORDER BY prediction) as p20,
        PERCENTILE_CONT(0.4) WITHIN GROUP (ORDER BY prediction) as p40,
        PERCENTILE_CONT(0.6) WITHIN GROUP (ORDER BY prediction) as p60,
        PERCENTILE_CONT(0.8) WITHIN GROUP (ORDER BY prediction) as p80
     FROM {database}.lr_predictions_out) sub
GROUP BY 1
ORDER BY 1;

-- Step 7: Largest over-predictions (model predicts too high)
SELECT TOP 20
    {id_column},
    {target_column} as actual_value,
    CAST(prediction AS DECIMAL(18,4)) as predicted_value,
    CAST((prediction - {target_column}) AS DECIMAL(18,4)) as over_prediction
FROM {database}.lr_predictions_out
WHERE prediction > {target_column}
ORDER BY (prediction - {target_column}) DESC;

-- Step 8: Largest under-predictions (model predicts too low)
SELECT TOP 20
    {id_column},
    {target_column} as actual_value,
    CAST(prediction AS DECIMAL(18,4)) as predicted_value,
    CAST(({target_column} - prediction) AS DECIMAL(18,4)) as under_prediction
FROM {database}.lr_predictions_out
WHERE {target_column} > prediction
ORDER BY ({target_column} - prediction) DESC;

-- Step 9: Prediction distribution summary
SELECT
    'Actual Values' as distribution,
    CAST(MIN({target_column}) AS DECIMAL(18,4)) as min_val,
    CAST(AVG({target_column}) AS DECIMAL(18,4)) as mean_val,
    CAST(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY {target_column}) AS DECIMAL(18,4)) as median_val,
    CAST(MAX({target_column}) AS DECIMAL(18,4)) as max_val,
    CAST(STDDEV({target_column}) AS DECIMAL(18,4)) as stddev_val
FROM {database}.lr_predictions_out

UNION ALL

SELECT
    'Predicted Values' as distribution,
    CAST(MIN(prediction) AS DECIMAL(18,4)) as min_val,
    CAST(AVG(prediction) AS DECIMAL(18,4)) as mean_val,
    CAST(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY prediction) AS DECIMAL(18,4)) as median_val,
    CAST(MAX(prediction) AS DECIMAL(18,4)) as max_val,
    CAST(STDDEV(prediction) AS DECIMAL(18,4)) as stddev_val
FROM {database}.lr_predictions_out;

-- =====================================================
-- Prediction Summary Report
-- =====================================================

SELECT
    'Linear Regression Predictions Complete' as status,
    (SELECT COUNT(*) FROM {database}.lr_predictions_out) as total_predictions,
    (SELECT CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6))
     FROM {database}.lr_predictions_out) as rmse,
    (SELECT CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6))
     FROM {database}.lr_predictions_out) as mae,
    (SELECT CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
        / NULLIFZERO(SUM(({target_column} - avg_t) * ({target_column} - avg_t)))) AS DECIMAL(10,6))
     FROM (SELECT p.*, AVG({target_column}) OVER() as avg_t FROM {database}.lr_predictions_out p) s) as r_squared;

-- =====================================================
-- Usage Notes:
-- =====================================================
-- 1. Replace placeholders:
--    {database} - Your database name
--    {id_column} - Unique identifier column
--    {target_column} - Target numeric variable
--
-- 2. Prerequisites:
--    - Trained model table (lr_model_out) must exist
--    - Test data must have same features as training data
--    - Features must be preprocessed identically to training
--
-- 3. Output interpretation:
--    - prediction: Predicted numeric value
--    - residual: actual - predicted (positive = under-prediction)
--    - R-squared close to 1.0 indicates good fit
--    - Check residual patterns for systematic bias
--
-- 4. Next steps:
--    - Review residual patterns across prediction ranges
--    - Check for systematic over/under-prediction
--    - Proceed to evaluation.sql for detailed metrics
--
-- =====================================================
