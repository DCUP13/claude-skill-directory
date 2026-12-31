-- =====================================================
-- Model Evaluation - Regression Metrics
-- =====================================================
-- Purpose: Comprehensive evaluation of linear regression model
-- Metrics: R-squared, MSE, RMSE, MAE, MAPE
-- =====================================================

-- =====================================================
-- 1. CORE REGRESSION METRICS
-- =====================================================

-- Calculate primary regression evaluation metrics
SELECT
    'Overall Regression Metrics' as metric_category,
    COUNT(*) as total_samples,
    CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
        / NULLIFZERO(SUM(({target_column} - avg_target) * ({target_column} - avg_target))))
        AS DECIMAL(10,6)) as r_squared,
    CAST(AVG(({target_column} - prediction) * ({target_column} - prediction)) AS DECIMAL(18,6)) as mse,
    CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse,
    CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as mae,
    CAST(AVG(CASE WHEN {target_column} <> 0
        THEN ABS(({target_column} - prediction) / {target_column}) * 100
        ELSE NULL END) AS DECIMAL(10,4)) as mape_pct
FROM (
    SELECT p.*, AVG({target_column}) OVER() as avg_target
    FROM {database}.lr_predictions_out p
) sub;

-- =====================================================
-- 2. RESIDUAL DISTRIBUTION
-- =====================================================

-- Residual statistics
SELECT
    'Residual Statistics' as metric_category,
    CAST(AVG({target_column} - prediction) AS DECIMAL(18,6)) as mean_residual,
    CAST(STDDEV({target_column} - prediction) AS DECIMAL(18,6)) as stddev_residual,
    CAST(MIN({target_column} - prediction) AS DECIMAL(18,6)) as min_residual,
    CAST(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY ({target_column} - prediction)) AS DECIMAL(18,6)) as q1_residual,
    CAST(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY ({target_column} - prediction)) AS DECIMAL(18,6)) as median_residual,
    CAST(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY ({target_column} - prediction)) AS DECIMAL(18,6)) as q3_residual,
    CAST(MAX({target_column} - prediction) AS DECIMAL(18,6)) as max_residual
FROM {database}.lr_predictions_out;

-- =====================================================
-- 3. ERROR DISTRIBUTION BY RANGE
-- =====================================================

-- Analyze prediction error across target value ranges
SELECT
    CASE
        WHEN {target_column} <= sub.p25 THEN 'Q1 (lowest 25%)'
        WHEN {target_column} <= sub.p50 THEN 'Q2 (25-50%)'
        WHEN {target_column} <= sub.p75 THEN 'Q3 (50-75%)'
        ELSE 'Q4 (highest 25%)'
    END as target_quartile,
    COUNT(*) as sample_count,
    CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as avg_abs_error,
    CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse_in_range,
    CAST(AVG(CASE WHEN {target_column} <> 0
        THEN ABS(({target_column} - prediction) / {target_column}) * 100
        ELSE NULL END) AS DECIMAL(10,4)) as mape_in_range
FROM {database}.lr_predictions_out,
    (SELECT
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY {target_column}) as p25,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY {target_column}) as p50,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY {target_column}) as p75
     FROM {database}.lr_predictions_out) sub
GROUP BY 1
ORDER BY 1;

-- =====================================================
-- 4. PREDICTED VS ACTUAL COMPARISON
-- =====================================================

-- Sample of predicted vs actual values
SELECT TOP 50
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

-- =====================================================
-- 5. WORST PREDICTIONS (LARGEST ERRORS)
-- =====================================================

-- Top 20 worst predictions
SELECT TOP 20
    {id_column},
    {target_column} as actual_value,
    CAST(prediction AS DECIMAL(18,4)) as predicted_value,
    CAST(({target_column} - prediction) AS DECIMAL(18,4)) as residual,
    CAST(ABS({target_column} - prediction) AS DECIMAL(18,4)) as abs_error
FROM {database}.lr_predictions_out
ORDER BY ABS({target_column} - prediction) DESC;

-- =====================================================
-- 6. PREDICTION ACCURACY BANDS
-- =====================================================

-- Percentage of predictions within error thresholds
SELECT
    SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val * 0.5 THEN 1 ELSE 0 END) as within_half_rmse,
    CAST(SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val * 0.5 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as pct_within_half_rmse,
    SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val THEN 1 ELSE 0 END) as within_1_rmse,
    CAST(SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as pct_within_1_rmse,
    SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val * 2 THEN 1 ELSE 0 END) as within_2_rmse,
    CAST(SUM(CASE WHEN ABS({target_column} - prediction) <= sub.rmse_val * 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as pct_within_2_rmse
FROM {database}.lr_predictions_out,
    (SELECT SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) as rmse_val
     FROM {database}.lr_predictions_out) sub;

-- =====================================================
-- 7. MODEL PERFORMANCE SUMMARY
-- =====================================================

SELECT
    'Linear Regression Evaluation Summary' as report_type,
    (SELECT COUNT(*) FROM {database}.lr_predictions_out) as total_test_samples,
    (SELECT COUNT(*) FROM {database}.lr_model_out) as num_coefficients,
    (SELECT CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
        / NULLIFZERO(SUM(({target_column} - avg_t) * ({target_column} - avg_t)))) AS DECIMAL(10,6))
     FROM (SELECT p.*, AVG({target_column}) OVER() as avg_t FROM {database}.lr_predictions_out p) s) as r_squared,
    (SELECT CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6))
     FROM {database}.lr_predictions_out) as rmse,
    (SELECT CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6))
     FROM {database}.lr_predictions_out) as mae;

-- =====================================================
-- Usage Notes:
-- =====================================================
-- 1. Replace placeholders:
--    {database} - Your database name
--    {target_column} - Target numeric variable
--
-- 2. Metrics interpretation:
--    - R-squared: Proportion of variance explained (0 to 1, higher is better)
--    - MSE: Mean Squared Error (lower is better)
--    - RMSE: Root Mean Squared Error (same units as target, lower is better)
--    - MAE: Mean Absolute Error (robust to outliers, lower is better)
--    - MAPE: Mean Absolute Percentage Error (scale-independent, lower is better)
--
-- 3. Performance guidelines:
--    - R-squared > 0.7: Good fit
--    - R-squared > 0.9: Excellent fit
--    - MAPE < 10%: Highly accurate
--    - MAPE 10-20%: Good accuracy
--    - Check error distribution across target ranges for bias
--
-- 4. Next steps:
--    - If R-squared is low, check diagnostic_queries.sql for issues
--    - If errors are concentrated in certain ranges, consider transformations
--    - Proceed to parameter_tuning.sql to improve performance
--
-- =====================================================
