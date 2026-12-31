-- =====================================================
-- Parameter Tuning - TD_LogisticRegression Optimization
-- =====================================================
-- Purpose: Systematic approach to optimize logistic regression parameters
-- Method: Grid search across key hyperparameters
-- =====================================================

-- =====================================================
-- 1. BASELINE MODEL PERFORMANCE
-- =====================================================

-- Train baseline model with default parameters (Binomial family, Logit link)
DROP TABLE IF EXISTS {database}.logreg_baseline_model;
CREATE MULTISET TABLE {database}.logreg_baseline_model AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- Evaluate baseline
DROP TABLE IF EXISTS {database}.logreg_baseline_predictions;
CREATE MULTISET TABLE {database}.logreg_baseline_predictions AS (
    SELECT * FROM TD_LogisticRegressionPredict (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 0) AS InputTable
        ON {database}.logreg_baseline_model AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- Calculate baseline metrics
SELECT
    'Baseline' as model_version,
    'Family=BINOMIAL, Link=LOGIT, MaxIter=50, Tol=0.001' as parameters,
    COUNT(*) as n_predictions,
    CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as accuracy,
    AVG(confidence) as avg_confidence
FROM {database}.logreg_baseline_predictions;

-- =====================================================
-- 2. LINK FUNCTION COMPARISON
-- =====================================================

-- Test PROBIT link function
DROP TABLE IF EXISTS {database}.logreg_model_probit;
CREATE MULTISET TABLE {database}.logreg_model_probit AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('PROBIT')
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

DROP TABLE IF EXISTS {database}.logreg_pred_probit;
CREATE MULTISET TABLE {database}.logreg_pred_probit AS (
    SELECT * FROM TD_LogisticRegressionPredict (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 0) AS InputTable
        ON {database}.logreg_model_probit AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- =====================================================
-- 3. REGULARIZATION TUNING - RIDGE (L2)
-- =====================================================

-- Test Ridge regularization with lambda = 0.01
DROP TABLE IF EXISTS {database}.logreg_model_ridge_001;
CREATE MULTISET TABLE {database}.logreg_model_ridge_001 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        RegularizationType ('RIDGE')
        RegularizationLambda (0.01)
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- Test Ridge regularization with lambda = 0.1
DROP TABLE IF EXISTS {database}.logreg_model_ridge_01;
CREATE MULTISET TABLE {database}.logreg_model_ridge_01 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        RegularizationType ('RIDGE')
        RegularizationLambda (0.1)
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- Test Ridge regularization with lambda = 1.0
DROP TABLE IF EXISTS {database}.logreg_model_ridge_1;
CREATE MULTISET TABLE {database}.logreg_model_ridge_1 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        RegularizationType ('RIDGE')
        RegularizationLambda (1.0)
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- =====================================================
-- 4. REGULARIZATION TUNING - LASSO (L1)
-- =====================================================

-- Test LASSO regularization with lambda = 0.01
DROP TABLE IF EXISTS {database}.logreg_model_lasso_001;
CREATE MULTISET TABLE {database}.logreg_model_lasso_001 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        RegularizationType ('LASSO')
        RegularizationLambda (0.01)
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- Test LASSO regularization with lambda = 0.1
DROP TABLE IF EXISTS {database}.logreg_model_lasso_01;
CREATE MULTISET TABLE {database}.logreg_model_lasso_01 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        RegularizationType ('LASSO')
        RegularizationLambda (0.1)
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

-- =====================================================
-- 5. MAX ITERATIONS / TOLERANCE TUNING
-- =====================================================

-- Test with higher MaxIterations and tighter Tolerance
DROP TABLE IF EXISTS {database}.logreg_model_tighter;
CREATE MULTISET TABLE {database}.logreg_model_tighter AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        MaxIterations (200)
        Tolerance (0.0001)
    ) as dt
) WITH DATA;

-- =====================================================
-- 6. THRESHOLD TUNING
-- =====================================================

-- Test different classification thresholds on baseline predictions
-- Default threshold is 0.5; adjust to optimize precision vs recall

-- Threshold = 0.3 (more sensitive, higher recall)
SELECT
    'Threshold=0.3' as threshold_setting,
    COUNT(*) as n,
    SUM(CASE WHEN confidence >= 0.3 AND {target_column} = prediction THEN 1 ELSE 0 END) as tp_approx,
    CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as accuracy
FROM {database}.logreg_baseline_predictions;

-- Threshold = 0.7 (more specific, higher precision)
SELECT
    'Threshold=0.7' as threshold_setting,
    COUNT(*) as n,
    SUM(CASE WHEN confidence >= 0.7 THEN 1 ELSE 0 END) as high_confidence_predictions,
    CAST(SUM(CASE WHEN confidence >= 0.7 AND {target_column} = prediction THEN 1 ELSE 0 END) * 100.0
        / NULLIFZERO(SUM(CASE WHEN confidence >= 0.7 THEN 1 ELSE 0 END)) AS DECIMAL(5,2)) as precision_at_threshold
FROM {database}.logreg_baseline_predictions;

-- =====================================================
-- 7. CROSS-VALIDATION APPROACH
-- =====================================================

-- Create 5-fold cross-validation splits
DROP TABLE IF EXISTS {database}.logreg_cv_splits;
CREATE MULTISET TABLE {database}.logreg_cv_splits AS (
    SELECT
        *,
        MOD(ROW_NUMBER() OVER (ORDER BY {id_column}), 5) + 1 as fold_id
    FROM {database}.logreg_train_test_split
    WHERE train_flag = 1
) WITH DATA;

-- Train and evaluate on each fold (example for fold 1)
DROP TABLE IF EXISTS {database}.logreg_cv_model_fold1;
CREATE MULTISET TABLE {database}.logreg_cv_model_fold1 AS (
    SELECT * FROM TD_LogisticRegression (
        ON (SELECT * FROM {database}.logreg_cv_splits WHERE fold_id <> 1) AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('LOGIT')
        MaxIterations (50)
        Tolerance (0.001)
    ) as dt
) WITH DATA;

DROP TABLE IF EXISTS {database}.logreg_cv_predictions_fold1;
CREATE MULTISET TABLE {database}.logreg_cv_predictions_fold1 AS (
    SELECT
        1 as fold_id,
        dt.*
    FROM TD_LogisticRegressionPredict (
        ON (SELECT * FROM {database}.logreg_cv_splits WHERE fold_id = 1) AS InputTable
        ON {database}.logreg_cv_model_fold1 AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- Repeat for folds 2-5...

-- =====================================================
-- 8. MODEL COMPARISON SUMMARY
-- =====================================================

-- Compare all tuned models
DROP TABLE IF EXISTS {database}.logreg_model_comparison;
CREATE MULTISET TABLE {database}.logreg_model_comparison AS (
    -- Baseline model (Logit link, no regularization)
    SELECT
        'Baseline (Logit)' as model_name,
        'Family=BINOMIAL, Link=LOGIT, No regularization' as parameters,
        CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as accuracy,
        AVG(confidence) as avg_confidence
    FROM {database}.logreg_baseline_predictions

    UNION ALL

    -- Probit model
    SELECT
        'Probit' as model_name,
        'Family=BINOMIAL, Link=PROBIT' as parameters,
        CAST(SUM(CASE WHEN {target_column} = prediction THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as accuracy,
        AVG(confidence) as avg_confidence
    FROM {database}.logreg_pred_probit

    -- Add additional model comparisons here (Ridge, LASSO variants)
) WITH DATA;

-- Display ranked models
SELECT
    model_name,
    parameters,
    accuracy,
    avg_confidence,
    RANK() OVER (ORDER BY accuracy DESC) as accuracy_rank
FROM {database}.logreg_model_comparison
ORDER BY accuracy DESC;

-- =====================================================
-- 9. BEST MODEL SELECTION
-- =====================================================

-- Train final model with optimal parameters
DROP TABLE IF EXISTS {database}.logreg_final_optimized_model;
CREATE MULTISET TABLE {database}.logreg_final_optimized_model AS (
    SELECT * FROM TD_LogisticRegression (
        ON {database}.logreg_train_test_split AS InputTable
        USING
        ResponseColumn ('{target_column}')
        InputColumns ({best_feature_columns})
        IDColumn ('{id_column}')
        Family ('BINOMIAL')
        LinkFunction ('{optimal_link_function}')
        RegularizationType ('{optimal_regularization}')
        RegularizationLambda ({optimal_lambda})
        MaxIterations ({optimal_max_iterations})
        Tolerance ({optimal_tolerance})
    ) as dt
) WITH DATA;

-- Final model summary: view coefficients
SELECT
    'Final Optimized Model' as status,
    COUNT(*) as num_coefficients
FROM {database}.logreg_final_optimized_model;

SELECT *
FROM {database}.logreg_final_optimized_model
ORDER BY ABS(coefficient_value) DESC;

-- =====================================================
-- Usage Instructions:
-- =====================================================
-- 1. Replace placeholders with actual values
-- 2. Parameter tuning workflow:
--    a. Establish baseline performance (Binomial, Logit link)
--    b. Compare Logit vs Probit link functions
--    c. Test Ridge regularization (L2) to handle multicollinearity
--    d. Test LASSO regularization (L1) for feature selection
--    e. Tune MaxIterations and Tolerance for convergence
--    f. Tune classification Threshold for precision/recall tradeoff
--    g. Perform cross-validation for robustness
--    h. Select best model balancing accuracy and simplicity
--
-- 3. Key parameters for TD_LogisticRegression:
--    - Family: 'BINOMIAL' for binary classification
--    - LinkFunction: 'LOGIT' (default) or 'PROBIT'
--    - RegularizationType: 'RIDGE' (L2) or 'LASSO' (L1)
--    - RegularizationLambda: Strength of regularization (higher = more)
--    - MaxIterations: Maximum solver iterations
--    - Tolerance: Convergence tolerance
--    - Threshold: Classification threshold (default 0.5)
--
-- 4. Model selection criteria:
--    - Highest cross-validated accuracy (or AUC if available)
--    - Best precision/recall balance for your use case
--    - Simplest model (fewest non-zero coefficients with LASSO)
--    - Good calibration (predicted probabilities match actual rates)
--
-- =====================================================
