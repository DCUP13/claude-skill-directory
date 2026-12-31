-- =====================================================
-- Diagnostic Queries - Logistic Regression Analysis
-- =====================================================
-- Purpose: Analyze coefficients, odds ratios, and model performance
-- Focus: Coefficient interpretation, significance, classification quality
-- =====================================================

-- =====================================================
-- 1. MODEL COEFFICIENTS OVERVIEW
-- =====================================================

-- View all logistic regression coefficients with significance
SELECT
    coefficient_name,
    coefficient_value,
    standard_error,
    wald_statistic,
    p_value,
    CASE
        WHEN p_value < 0.001 THEN '***'
        WHEN p_value < 0.01 THEN '**'
        WHEN p_value < 0.05 THEN '*'
        WHEN p_value < 0.1 THEN '.'
        ELSE ''
    END as significance
FROM {database}.logreg_model_out
ORDER BY ABS(coefficient_value) DESC;

-- Count significant vs non-significant predictors
SELECT
    CASE
        WHEN p_value < 0.05 THEN 'Significant (p < 0.05)'
        ELSE 'Not Significant (p >= 0.05)'
    END as significance_category,
    COUNT(*) as num_coefficients
FROM {database}.logreg_model_out
WHERE coefficient_name <> 'Intercept'
GROUP BY 1;

-- =====================================================
-- 2. ODDS RATIOS ANALYSIS
-- =====================================================

-- Calculate odds ratios from coefficients
-- Odds Ratio = exp(coefficient): values > 1 increase odds, < 1 decrease odds
SELECT
    coefficient_name,
    coefficient_value,
    CAST(EXP(coefficient_value) AS DECIMAL(18,6)) as odds_ratio,
    CASE
        WHEN EXP(coefficient_value) > 1 THEN 'Increases odds'
        WHEN EXP(coefficient_value) < 1 THEN 'Decreases odds'
        ELSE 'No effect'
    END as direction,
    standard_error,
    p_value,
    -- 95% confidence interval for odds ratio
    CAST(EXP(coefficient_value - 1.96 * standard_error) AS DECIMAL(18,6)) as or_lower_95,
    CAST(EXP(coefficient_value + 1.96 * standard_error) AS DECIMAL(18,6)) as or_upper_95
FROM {database}.logreg_model_out
WHERE coefficient_name <> 'Intercept'
ORDER BY ABS(coefficient_value) DESC;

-- =====================================================
-- 3. COEFFICIENT MAGNITUDE ANALYSIS
-- =====================================================

-- Top predictors by absolute coefficient value
SELECT TOP 20
    coefficient_name,
    coefficient_value,
    ABS(coefficient_value) as abs_coefficient,
    standard_error,
    wald_statistic,
    p_value,
    RANK() OVER (ORDER BY ABS(coefficient_value) DESC) as importance_rank
FROM {database}.logreg_model_out
WHERE coefficient_name <> 'Intercept'
ORDER BY abs_coefficient DESC;

-- Intercept value
SELECT
    coefficient_name,
    coefficient_value,
    standard_error,
    CAST(EXP(coefficient_value) AS DECIMAL(18,6)) as baseline_odds,
    CAST(EXP(coefficient_value) / (1 + EXP(coefficient_value)) AS DECIMAL(10,6)) as baseline_probability
FROM {database}.logreg_model_out
WHERE coefficient_name = 'Intercept';

-- =====================================================
-- 4. PREDICTION ERROR ANALYSIS
-- =====================================================

-- Misclassification analysis by actual class
SELECT
    {target_column} as actual_class,
    prediction as predicted_class,
    COUNT(*) as error_count,
    AVG(confidence) as avg_confidence_when_wrong,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(PARTITION BY {target_column}) AS DECIMAL(5,2)) as pct_of_actual
FROM {database}.logreg_predictions_out
WHERE {target_column} <> prediction
GROUP BY {target_column}, prediction
ORDER BY error_count DESC;

-- High-confidence errors (model is confident but wrong)
SELECT TOP 50
    {id_column},
    {target_column} as actual_class,
    prediction as predicted_class,
    confidence,
    'Model confident but incorrect' as issue_type
FROM {database}.logreg_predictions_out
WHERE {target_column} <> prediction
  AND confidence >= 0.8
ORDER BY confidence DESC;

-- Low-confidence correct predictions
SELECT TOP 50
    {id_column},
    {target_column} as actual_class,
    prediction as predicted_class,
    confidence,
    'Correct but uncertain' as note
FROM {database}.logreg_predictions_out
WHERE {target_column} = prediction
  AND confidence < 0.6
ORDER BY confidence ASC;

-- =====================================================
-- 5. CONFIDENCE DISTRIBUTION ANALYSIS
-- =====================================================

-- Analyze prediction confidence distribution
SELECT
    CASE
        WHEN confidence >= 0.9 THEN '0.90-1.00 (Very High)'
        WHEN confidence >= 0.8 THEN '0.80-0.90 (High)'
        WHEN confidence >= 0.7 THEN '0.70-0.80 (Medium-High)'
        WHEN confidence >= 0.6 THEN '0.60-0.70 (Medium)'
        WHEN confidence >= 0.5 THEN '0.50-0.60 (Medium-Low)'
        ELSE '0.00-0.50 (Low)'
    END as confidence_range,
    COUNT(*) as count,
    SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) as correct,
    CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as accuracy_pct,
    AVG(confidence) as avg_confidence
FROM {database}.logreg_predictions_out
GROUP BY 1
ORDER BY avg_confidence DESC;

-- =====================================================
-- 6. CALIBRATION CHECK
-- =====================================================

-- Check if predicted probabilities match actual event rates
-- (Good calibration: predicted probability ~= actual frequency)
SELECT
    confidence_decile,
    COUNT(*) as count,
    AVG(confidence) as avg_predicted_prob,
    CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS DECIMAL(10,4)) as actual_accuracy,
    CAST(AVG(confidence) - SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS DECIMAL(10,4)) as calibration_gap
FROM (
    SELECT
        p.*,
        NTILE(10) OVER (ORDER BY confidence) as confidence_decile
    FROM {database}.logreg_predictions_out p
) deciled
GROUP BY confidence_decile
ORDER BY confidence_decile;

-- =====================================================
-- 7. MODEL SUMMARY METRICS
-- =====================================================

-- Overall model statistics
SELECT
    'Logistic Regression Model Summary' as metric_type,
    (SELECT COUNT(*) FROM {database}.logreg_model_out) as num_coefficients,
    (SELECT COUNT(*) FROM {database}.logreg_model_out
     WHERE coefficient_name <> 'Intercept' AND p_value < 0.05) as significant_predictors,
    (SELECT COUNT(*) FROM {database}.logreg_model_out
     WHERE coefficient_name <> 'Intercept' AND p_value >= 0.05) as non_significant_predictors;

-- =====================================================
-- 8. DIAGNOSTIC SUMMARY REPORT
-- =====================================================

SELECT
    'Logistic Regression Diagnostic Summary' as report_type,
    (SELECT COUNT(*) FROM {database}.logreg_model_out) as num_coefficients,
    (SELECT COUNT(*) FROM {database}.logreg_model_out
     WHERE coefficient_name <> 'Intercept' AND p_value < 0.05) as significant_predictors,
    (SELECT CAST(AVG(CASE WHEN {target_column} = prediction THEN 100.0 ELSE 0.0 END) AS DECIMAL(5,2))
     FROM {database}.logreg_predictions_out) as test_accuracy,
    (SELECT AVG(confidence) FROM {database}.logreg_predictions_out) as avg_confidence,
    (SELECT COUNT(*) FROM {database}.logreg_predictions_out WHERE confidence < 0.6) as low_confidence_predictions;

-- =====================================================
-- Usage Instructions:
-- =====================================================
-- 1. Replace placeholders with actual values
-- 2. Diagnostic workflow:
--    a. Review coefficients and their significance (p-values)
--    b. Examine odds ratios for effect interpretation
--    c. Analyze misclassification patterns
--    d. Check model calibration
--    e. Identify high-confidence errors
--
-- 3. Key insights to look for:
--    - Which predictors have significant coefficients?
--    - What are the odds ratios (effect sizes)?
--    - Is the model well-calibrated (predicted probs match actuals)?
--    - Where do misclassifications occur?
--    - Are there high-confidence errors indicating systematic issues?
--
-- 4. Red flags:
--    - Many non-significant predictors suggest overfitting or irrelevant features
--    - Very large coefficients may indicate multicollinearity or separation
--    - Poor calibration suggests the model is overconfident or underconfident
--    - Systematic misclassification patterns suggest missing features
--    - High-confidence errors warrant investigation of those data points
--
-- =====================================================
