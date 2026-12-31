-- =====================================================
-- Parameter Tuning - TD_LinearRegression Optimization
-- =====================================================
-- Purpose: Systematic approach to optimize linear regression parameters
-- Method: Grid search across key hyperparameters
-- =====================================================

-- =====================================================
-- 1. BASELINE MODEL PERFORMANCE
-- =====================================================

-- Train baseline model with default parameters (Gaussian family, no regularization)
DROP TABLE IF EXISTS {database}.lr_baseline_model;
CREATE MULTISET TABLE {database}.lr_baseline_model AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
    ) as dt
) WITH DATA;

-- Evaluate baseline
DROP TABLE IF EXISTS {database}.lr_baseline_predictions;
CREATE MULTISET TABLE {database}.lr_baseline_predictions AS (
    SELECT * FROM TD_LinearRegressionPredict (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 0) AS InputTable
        ON {database}.lr_baseline_model AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- Calculate baseline regression metrics
SELECT
    'Baseline' as model_version,
    'Family=GAUSSIAN, Intercept=true, No regularization' as parameters,
    COUNT(*) as n_predictions,
    CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
        / NULLIFZERO(SUM(({target_column} - AVG({target_column}) OVER()) * ({target_column} - AVG({target_column}) OVER()))))
        AS DECIMAL(10,6)) as r_squared,
    CAST(AVG(({target_column} - prediction) * ({target_column} - prediction)) AS DECIMAL(18,6)) as mse,
    CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse,
    CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as mae
FROM {database}.lr_baseline_predictions;

-- =====================================================
-- 2. FAMILY / DISTRIBUTION TUNING
-- =====================================================

-- Test Inverse Gaussian family (for positive, right-skewed targets)
DROP TABLE IF EXISTS {database}.lr_model_invgaussian;
CREATE MULTISET TABLE {database}.lr_model_invgaussian AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('INVERSE_GAUSSIAN')
        Intercept ('true')
    ) as dt
) WITH DATA;

DROP TABLE IF EXISTS {database}.lr_pred_invgaussian;
CREATE MULTISET TABLE {database}.lr_pred_invgaussian AS (
    SELECT * FROM TD_LinearRegressionPredict (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 0) AS InputTable
        ON {database}.lr_model_invgaussian AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- =====================================================
-- 3. REGULARIZATION TUNING - RIDGE (L2)
-- =====================================================

-- Test Ridge regularization with lambda = 0.01
DROP TABLE IF EXISTS {database}.lr_model_ridge_001;
CREATE MULTISET TABLE {database}.lr_model_ridge_001 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        RegularizationType ('RIDGE')
        RegularizationLambda (0.01)
    ) as dt
) WITH DATA;

-- Test Ridge regularization with lambda = 0.1
DROP TABLE IF EXISTS {database}.lr_model_ridge_01;
CREATE MULTISET TABLE {database}.lr_model_ridge_01 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        RegularizationType ('RIDGE')
        RegularizationLambda (0.1)
    ) as dt
) WITH DATA;

-- Test Ridge regularization with lambda = 1.0
DROP TABLE IF EXISTS {database}.lr_model_ridge_1;
CREATE MULTISET TABLE {database}.lr_model_ridge_1 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        RegularizationType ('RIDGE')
        RegularizationLambda (1.0)
    ) as dt
) WITH DATA;

-- =====================================================
-- 4. REGULARIZATION TUNING - LASSO (L1)
-- =====================================================

-- Test LASSO regularization with lambda = 0.01
DROP TABLE IF EXISTS {database}.lr_model_lasso_001;
CREATE MULTISET TABLE {database}.lr_model_lasso_001 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        RegularizationType ('LASSO')
        RegularizationLambda (0.01)
    ) as dt
) WITH DATA;

-- Test LASSO regularization with lambda = 0.1
DROP TABLE IF EXISTS {database}.lr_model_lasso_01;
CREATE MULTISET TABLE {database}.lr_model_lasso_01 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        RegularizationType ('LASSO')
        RegularizationLambda (0.1)
    ) as dt
) WITH DATA;

-- =====================================================
-- 5. MAX ITERATIONS / TOLERANCE TUNING
-- =====================================================

-- Test with higher MaxIterations and tighter Tolerance
DROP TABLE IF EXISTS {database}.lr_model_tighter;
CREATE MULTISET TABLE {database}.lr_model_tighter AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_train_test_split WHERE train_flag = 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
        MaxIterations (200)
        Tolerance (0.0001)
    ) as dt
) WITH DATA;

-- =====================================================
-- 6. CROSS-VALIDATION APPROACH
-- =====================================================

-- Create 5-fold cross-validation splits
DROP TABLE IF EXISTS {database}.lr_cv_splits;
CREATE MULTISET TABLE {database}.lr_cv_splits AS (
    SELECT
        *,
        MOD(ROW_NUMBER() OVER (ORDER BY {id_column}), 5) + 1 as fold_id
    FROM {database}.lr_train_test_split
    WHERE train_flag = 1
) WITH DATA;

-- Train and evaluate on each fold (example for fold 1)
DROP TABLE IF EXISTS {database}.lr_cv_model_fold1;
CREATE MULTISET TABLE {database}.lr_cv_model_fold1 AS (
    SELECT * FROM TD_LinearRegression (
        ON (SELECT * FROM {database}.lr_cv_splits WHERE fold_id <> 1) AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({feature_columns})
        IDColumn ('{id_column}')
        Family ('GAUSSIAN')
        Intercept ('true')
    ) as dt
) WITH DATA;

DROP TABLE IF EXISTS {database}.lr_cv_predictions_fold1;
CREATE MULTISET TABLE {database}.lr_cv_predictions_fold1 AS (
    SELECT
        1 as fold_id,
        dt.*
    FROM TD_LinearRegressionPredict (
        ON (SELECT * FROM {database}.lr_cv_splits WHERE fold_id = 1) AS InputTable
        ON {database}.lr_cv_model_fold1 AS ModelTable DIMENSION
        USING
        IDColumn ('{id_column}')
        Accumulate ('{id_column}', '{target_column}')
    ) as dt
) WITH DATA;

-- Repeat for folds 2-5...

-- =====================================================
-- 7. MODEL COMPARISON SUMMARY
-- =====================================================

-- Helper: generate predictions for each tuned model
-- (Repeat the predict step for each model variant above)

-- Compare all tuned models using regression metrics
DROP TABLE IF EXISTS {database}.lr_model_comparison;
CREATE MULTISET TABLE {database}.lr_model_comparison AS (
    -- Baseline model (Gaussian, no regularization)
    SELECT
        'Baseline' as model_name,
        'Family=GAUSSIAN, No regularization' as parameters,
        CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
            / NULLIFZERO(SUM(({target_column} - avg_target) * ({target_column} - avg_target))))
            AS DECIMAL(10,6)) as r_squared,
        CAST(AVG(({target_column} - prediction) * ({target_column} - prediction)) AS DECIMAL(18,6)) as mse,
        CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse,
        CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as mae
    FROM (
        SELECT p.*, AVG({target_column}) OVER() as avg_target
        FROM {database}.lr_baseline_predictions p
    ) sub

    UNION ALL

    -- Inverse Gaussian model
    SELECT
        'Inverse Gaussian' as model_name,
        'Family=INVERSE_GAUSSIAN' as parameters,
        CAST(1 - (SUM(({target_column} - prediction) * ({target_column} - prediction))
            / NULLIFZERO(SUM(({target_column} - avg_target) * ({target_column} - avg_target))))
            AS DECIMAL(10,6)) as r_squared,
        CAST(AVG(({target_column} - prediction) * ({target_column} - prediction)) AS DECIMAL(18,6)) as mse,
        CAST(SQRT(AVG(({target_column} - prediction) * ({target_column} - prediction))) AS DECIMAL(18,6)) as rmse,
        CAST(AVG(ABS({target_column} - prediction)) AS DECIMAL(18,6)) as mae
    FROM (
        SELECT p.*, AVG({target_column}) OVER() as avg_target
        FROM {database}.lr_pred_invgaussian p
    ) sub

    -- Add additional model comparisons here (Ridge, LASSO variants)
) WITH DATA;

-- Display ranked models
SELECT
    model_name,
    parameters,
    r_squared,
    mse,
    rmse,
    mae,
    RANK() OVER (ORDER BY r_squared DESC) as r_squared_rank,
    RANK() OVER (ORDER BY rmse ASC) as rmse_rank
FROM {database}.lr_model_comparison
ORDER BY r_squared DESC;

-- =====================================================
-- 8. BEST MODEL SELECTION
-- =====================================================

-- Train final model with optimal parameters
DROP TABLE IF EXISTS {database}.lr_final_optimized_model;
CREATE MULTISET TABLE {database}.lr_final_optimized_model AS (
    SELECT * FROM TD_LinearRegression (
        ON {database}.lr_train_test_split AS InputTable
        USING
        TargetColumn ('{target_column}')
        InputColumns ({best_feature_columns})
        IDColumn ('{id_column}')
        Family ('{optimal_family}')
        Intercept ('true')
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
FROM {database}.lr_final_optimized_model;

SELECT *
FROM {database}.lr_final_optimized_model
ORDER BY ABS(coefficient_value) DESC;

-- =====================================================
-- Usage Instructions:
-- =====================================================
-- 1. Replace placeholders with actual values
-- 2. Parameter tuning workflow:
--    a. Establish baseline performance (Gaussian, no regularization)
--    b. Test alternative Family distributions if target is non-normal
--    c. Test Ridge regularization (L2) to handle multicollinearity
--    d. Test LASSO regularization (L1) for feature selection
--    e. Tune MaxIterations and Tolerance for convergence
--    f. Perform cross-validation for robustness
--    g. Select best model balancing R-squared and simplicity
--
-- 3. Key parameters for TD_LinearRegression:
--    - Family: Distribution family ('GAUSSIAN', 'INVERSE_GAUSSIAN')
--    - LinkFunction: Link function for GLM (default depends on Family)
--    - RegularizationType: 'RIDGE' (L2) or 'LASSO' (L1)
--    - RegularizationLambda: Strength of regularization (higher = more)
--    - MaxIterations: Maximum solver iterations
--    - Tolerance: Convergence tolerance
--    - Intercept: Whether to include intercept term ('true'/'false')
--
-- 4. Model selection criteria:
--    - Highest cross-validated R-squared
--    - Lowest RMSE on test set
--    - Simplest model (fewest non-zero coefficients with LASSO)
--    - Residuals should be approximately normal with constant variance
--
-- =====================================================
