-- =====================================================
-- Diagnostic Queries - Linear Regression Analysis
-- =====================================================
-- Purpose: Analyze regression coefficients, model fit, and residuals
-- Focus: Coefficient interpretation, significance, residual analysis
-- =====================================================

-- =====================================================
-- 1. MODEL COEFFICIENTS OVERVIEW
-- =====================================================

-- View all regression coefficients
SELECT
    coefficient_name,
    coefficient_value,
    standard_error,
    t_statistic,
    p_value,
    CASE
        WHEN p_value < 0.001 THEN '***'
        WHEN p_value < 0.01 THEN '**'
        WHEN p_value < 0.05 THEN '*'
        WHEN p_value < 0.1 THEN '.'
        ELSE ''
    END as significance
FROM {database}.lr_model_out
ORDER BY ABS(coefficient_value) DESC;

-- Count significant vs non-significant predictors
SELECT
    CASE
        WHEN p_value < 0.05 THEN 'Significant (p < 0.05)'
        ELSE 'Not Significant (p >= 0.05)'
    END as significance_category,
    COUNT(*) as num_coefficients
FROM {database}.lr_model_out
WHERE coefficient_name <> 'Intercept'
GROUP BY 1;

-- =====================================================
-- 2. COEFFICIENT MAGNITUDE ANALYSIS
-- =====================================================

-- Top predictors by absolute coefficient value
SELECT TOP 20
    coefficient_name,
    coefficient_value,
    ABS(coefficient_value) as abs_coefficient,
    standard_error,
    t_statistic,
    p_value,
    RANK() OVER (ORDER BY ABS(coefficient_value) DESC) as importance_rank
FROM {database}.lr_model_out
WHERE coefficient_name <> 'Intercept'
ORDER BY abs_coefficient DESC;

-- Intercept value
SELECT
    coefficient_name,
    coefficient_value,
    standard_error,
    t_statistic,
    p_value
FROM {database}.lr_model_out
WHERE coefficient_name = 'Intercept';

-- =====================================================
-- 3. RESIDUAL ANALYSIS
-- =====================================================

-- Calculate residuals from predictions
DROP TABLE IF EXISTS {database}.lr_residuals;
CREATE MULTISET TABLE {database}.lr_residuals AS (
    SELECT
        {id_column},
        {target_column} as actual_value,
        prediction as predicted_value,
        ({target_column} - prediction) as residual,
        ABS({target_column} - prediction) as abs_residual,
        ({target_column} - prediction) * ({target_column} - prediction) as squared_residual
    FROM {database}.lr_predictions_out
) WITH DATA;

-- Residual summary statistics
SELECT
    'Residual Summary' as metric_type,
    COUNT(*) as n,
    CAST(AVG(residual) AS DECIMAL(18,6)) as mean_residual,
    CAST(STDDEV(residual) AS DECIMAL(18,6)) as stddev_residual,
    CAST(MIN(residual) AS DECIMAL(18,6)) as min_residual,
    CAST(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY residual) AS DECIMAL(18,6)) as q1_residual,
    CAST(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY residual) AS DECIMAL(18,6)) as median_residual,
    CAST(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY residual) AS DECIMAL(18,6)) as q3_residual,
    CAST(MAX(residual) AS DECIMAL(18,6)) as max_residual
FROM {database}.lr_residuals;

-- Check for residual normality (skewness and kurtosis)
SELECT
    'Residual Distribution' as metric_type,
    CAST(AVG(residual) AS DECIMAL(18,6)) as mean,
    CAST(STDDEV(residual) AS DECIMAL(18,6)) as std_dev,
    CAST(AVG(POWER((residual - sub.mean_r) / NULLIFZERO(sub.std_r), 3)) AS DECIMAL(18,6)) as skewness,
    CAST(AVG(POWER((residual - sub.mean_r) / NULLIFZERO(sub.std_r), 4)) AS DECIMAL(18,6)) as kurtosis
FROM {database}.lr_residuals,
    (SELECT AVG(residual) as mean_r, STDDEV(residual) as std_r FROM {database}.lr_residuals) sub;

-- =====================================================
-- 4. R-SQUARED AND MODEL FIT METRICS
-- =====================================================

-- Calculate R-squared, adjusted R-squared, MSE, RMSE, MAE, MAPE
SELECT
    'Model Fit Metrics' as metric_type,
    COUNT(*) as n,
    CAST(1 - (SUM(squared_residual) / NULLIFZERO(SUM((actual_value - avg_actual) * (actual_value - avg_actual))))
        AS DECIMAL(10,6)) as r_squared,
    CAST(AVG(squared_residual) AS DECIMAL(18,6)) as mse,
    CAST(SQRT(AVG(squared_residual)) AS DECIMAL(18,6)) as rmse,
    CAST(AVG(abs_residual) AS DECIMAL(18,6)) as mae,
    CAST(AVG(CASE WHEN actual_value <> 0
        THEN ABS(residual / actual_value) * 100
        ELSE NULL END) AS DECIMAL(10,4)) as mape_pct
FROM (
    SELECT r.*, AVG(actual_value) OVER() as avg_actual
    FROM {database}.lr_residuals r
) sub;

-- =====================================================
-- 5. OUTLIER AND INFLUENTIAL POINT DETECTION
-- =====================================================

-- Identify large residuals (potential outliers)
SELECT
    {id_column},
    actual_value,
    predicted_value,
    residual,
    abs_residual,
    CASE
        WHEN ABS(residual) > 3 * sub.std_r THEN 'Extreme Outlier (>3 SD)'
        WHEN ABS(residual) > 2 * sub.std_r THEN 'Outlier (>2 SD)'
        ELSE 'Normal'
    END as outlier_status
FROM {database}.lr_residuals,
    (SELECT STDDEV(residual) as std_r FROM {database}.lr_residuals) sub
WHERE ABS(residual) > 2 * sub.std_r
ORDER BY abs_residual DESC;

-- Count of outliers by severity
SELECT
    CASE
        WHEN ABS(residual) > 3 * sub.std_r THEN 'Extreme Outlier (>3 SD)'
        WHEN ABS(residual) > 2 * sub.std_r THEN 'Outlier (>2 SD)'
        ELSE 'Normal'
    END as outlier_status,
    COUNT(*) as count,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() AS DECIMAL(5,2)) as pct
FROM {database}.lr_residuals,
    (SELECT STDDEV(residual) as std_r FROM {database}.lr_residuals) sub
GROUP BY 1
ORDER BY 1;

-- =====================================================
-- 6. PREDICTED VS ACTUAL ANALYSIS
-- =====================================================

-- Predicted vs actual value ranges (binned comparison)
SELECT
    CASE
        WHEN predicted_value < sub.p10 THEN 'Decile 1 (lowest)'
        WHEN predicted_value < sub.p20 THEN 'Decile 2'
        WHEN predicted_value < sub.p30 THEN 'Decile 3'
        WHEN predicted_value < sub.p40 THEN 'Decile 4'
        WHEN predicted_value < sub.p50 THEN 'Decile 5'
        WHEN predicted_value < sub.p60 THEN 'Decile 6'
        WHEN predicted_value < sub.p70 THEN 'Decile 7'
        WHEN predicted_value < sub.p80 THEN 'Decile 8'
        WHEN predicted_value < sub.p90 THEN 'Decile 9'
        ELSE 'Decile 10 (highest)'
    END as prediction_decile,
    COUNT(*) as count,
    CAST(AVG(actual_value) AS DECIMAL(18,4)) as avg_actual,
    CAST(AVG(predicted_value) AS DECIMAL(18,4)) as avg_predicted,
    CAST(AVG(residual) AS DECIMAL(18,4)) as avg_residual,
    CAST(AVG(abs_residual) AS DECIMAL(18,4)) as avg_abs_residual
FROM {database}.lr_residuals,
    (SELECT
        PERCENTILE_CONT(0.1) WITHIN GROUP (ORDER BY predicted_value) as p10,
        PERCENTILE_CONT(0.2) WITHIN GROUP (ORDER BY predicted_value) as p20,
        PERCENTILE_CONT(0.3) WITHIN GROUP (ORDER BY predicted_value) as p30,
        PERCENTILE_CONT(0.4) WITHIN GROUP (ORDER BY predicted_value) as p40,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY predicted_value) as p50,
        PERCENTILE_CONT(0.6) WITHIN GROUP (ORDER BY predicted_value) as p60,
        PERCENTILE_CONT(0.7) WITHIN GROUP (ORDER BY predicted_value) as p70,
        PERCENTILE_CONT(0.8) WITHIN GROUP (ORDER BY predicted_value) as p80,
        PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY predicted_value) as p90
     FROM {database}.lr_residuals) sub
GROUP BY 1
ORDER BY avg_predicted;

-- =====================================================
-- 7. HOMOSCEDASTICITY CHECK
-- =====================================================

-- Check if residual variance is constant across predicted values
SELECT
    ntile_group,
    COUNT(*) as count,
    CAST(AVG(predicted_value) AS DECIMAL(18,4)) as avg_predicted,
    CAST(AVG(residual) AS DECIMAL(18,6)) as mean_residual,
    CAST(STDDEV(residual) AS DECIMAL(18,6)) as stddev_residual,
    CAST(VARIANCE(residual) AS DECIMAL(18,6)) as var_residual
FROM (
    SELECT
        r.*,
        NTILE(10) OVER (ORDER BY predicted_value) as ntile_group
    FROM {database}.lr_residuals r
) grouped
GROUP BY ntile_group
ORDER BY ntile_group;

-- =====================================================
-- 8. DIAGNOSTIC SUMMARY REPORT
-- =====================================================

SELECT
    'Linear Regression Diagnostic Summary' as report_type,
    (SELECT COUNT(*) FROM {database}.lr_model_out) as num_coefficients,
    (SELECT COUNT(*) FROM {database}.lr_model_out
     WHERE coefficient_name <> 'Intercept' AND p_value < 0.05) as significant_predictors,
    (SELECT CAST(1 - (SUM(squared_residual) / NULLIFZERO(SUM((actual_value - avg_a) * (actual_value - avg_a)))) AS DECIMAL(10,6))
     FROM (SELECT r.*, AVG(actual_value) OVER() as avg_a FROM {database}.lr_residuals r) s) as r_squared,
    (SELECT CAST(SQRT(AVG(squared_residual)) AS DECIMAL(18,6)) FROM {database}.lr_residuals) as rmse,
    (SELECT CAST(AVG(abs_residual) AS DECIMAL(18,6)) FROM {database}.lr_residuals) as mae,
    (SELECT COUNT(*) FROM {database}.lr_residuals,
        (SELECT STDDEV(residual) as std_r FROM {database}.lr_residuals) sub
     WHERE ABS(residual) > 2 * sub.std_r) as outlier_count;

-- =====================================================
-- Usage Instructions:
-- =====================================================
-- 1. Replace placeholders with actual values
-- 2. Diagnostic workflow:
--    a. Review coefficients and their significance (p-values)
--    b. Check R-squared and overall model fit
--    c. Analyze residuals for normality and constant variance
--    d. Identify outliers and influential points
--    e. Verify homoscedasticity (constant residual variance)
--
-- 3. Key insights to look for:
--    - Which predictors have significant coefficients?
--    - Is R-squared adequate for your use case?
--    - Are residuals approximately normally distributed?
--    - Is residual variance constant (homoscedasticity)?
--    - Are there influential outliers distorting the model?
--
-- 4. Red flags:
--    - Very low R-squared suggests poor model fit
--    - Skewed residuals suggest non-linear relationships
--    - Non-constant residual variance violates assumptions
--    - Many outliers suggest data quality issues or model misfit
--    - Very large coefficients may indicate multicollinearity
--
-- =====================================================
