-- =====================================================
-- Data Preprocessing for TD_LinearRegression
-- =====================================================
-- Purpose: Prepare data for linear regression modeling
-- Operations: Train-test split, validation, assumption checks
-- =====================================================

-- =====================================================
-- 1. DATA QUALITY VALIDATION
-- =====================================================

-- Check basic data quality
SELECT
    COUNT(*) as total_records,
    COUNT(DISTINCT {id_column}) as unique_ids,
    COUNT({target_column}) as non_null_targets,
    COUNT(DISTINCT {target_column}) as unique_target_values,
    CAST((COUNT(*) - COUNT({target_column})) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as target_null_pct
FROM {database}.{table_name};

-- Analyze target variable distribution (should be continuous)
SELECT
    'Target Distribution' as analysis_type,
    CAST(MIN({target_column}) AS DECIMAL(18,4)) as min_value,
    CAST(AVG({target_column}) AS DECIMAL(18,4)) as mean_value,
    CAST(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY {target_column}) AS DECIMAL(18,4)) as median_value,
    CAST(MAX({target_column}) AS DECIMAL(18,4)) as max_value,
    CAST(STDDEV({target_column}) AS DECIMAL(18,4)) as std_dev
FROM {database}.{table_name}
WHERE {target_column} IS NOT NULL;

-- =====================================================
-- 2. TRAIN-TEST SPLIT
-- =====================================================

-- Create train-test split (70-30)
DROP TABLE IF EXISTS {database}.lr_train_test_split;
CREATE MULTISET TABLE {database}.lr_train_test_split AS (
    SELECT
        *,
        CASE
            WHEN RANDOM(1, 100) <= 70 THEN 1
            ELSE 0
        END as train_flag
    FROM {database}.{table_name}
    WHERE {target_column} IS NOT NULL
) WITH DATA;

-- Verify split distribution
SELECT
    train_flag,
    CASE WHEN train_flag = 1 THEN 'Training' ELSE 'Testing' END as dataset,
    COUNT(*) as record_count,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() AS DECIMAL(5,2)) as percentage
FROM {database}.lr_train_test_split
GROUP BY train_flag
ORDER BY train_flag;

-- Verify target distribution is similar in both splits
SELECT
    train_flag,
    CASE WHEN train_flag = 1 THEN 'Training' ELSE 'Testing' END as dataset,
    CAST(AVG({target_column}) AS DECIMAL(18,4)) as avg_target,
    CAST(STDDEV({target_column}) AS DECIMAL(18,4)) as stddev_target,
    CAST(MIN({target_column}) AS DECIMAL(18,4)) as min_target,
    CAST(MAX({target_column}) AS DECIMAL(18,4)) as max_target
FROM {database}.lr_train_test_split
GROUP BY train_flag
ORDER BY train_flag;

-- =====================================================
-- 3. FEATURE VALIDATION
-- =====================================================

-- Check numeric features for issues
SELECT
    'Numeric Features Check' as validation_type,
    COUNT(*) as total_records,
    COUNT({numeric_feature_1}) as non_null_count,
    AVG({numeric_feature_1}) as mean_value,
    STDDEV({numeric_feature_1}) as std_dev,
    MIN({numeric_feature_1}) as min_value,
    MAX({numeric_feature_1}) as max_value
FROM {database}.lr_train_test_split
WHERE train_flag = 1;

-- Check categorical features cardinality
SELECT
    '{categorical_feature_1}' as feature_name,
    COUNT(DISTINCT {categorical_feature_1}) as unique_values,
    COUNT(*) as total_records,
    CAST(COUNT(DISTINCT {categorical_feature_1}) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as cardinality_ratio
FROM {database}.lr_train_test_split
WHERE train_flag = 1;

-- =====================================================
-- 4. CATEGORICAL ENCODING (if needed)
-- =====================================================

-- One-hot encode categorical variables for linear regression
-- Linear regression requires numeric inputs, so categorical features
-- must be encoded as dummy variables

-- Example: Create dummy variables for a categorical feature
/*
DROP TABLE IF EXISTS {database}.lr_encoded_data;
CREATE MULTISET TABLE {database}.lr_encoded_data AS (
    SELECT
        t.*,
        CASE WHEN {categorical_feature} = 'category1' THEN 1 ELSE 0 END as cat_category1,
        CASE WHEN {categorical_feature} = 'category2' THEN 1 ELSE 0 END as cat_category2,
        CASE WHEN {categorical_feature} = 'category3' THEN 1 ELSE 0 END as cat_category3
    FROM {database}.lr_train_test_split t
) WITH DATA;
*/

-- =====================================================
-- 5. MISSING VALUE HANDLING
-- =====================================================

-- Check for missing values in features
SELECT
    COUNT(*) as total_records,
    SUM(CASE WHEN {numeric_feature_1} IS NULL THEN 1 ELSE 0 END) as null_feature1,
    SUM(CASE WHEN {numeric_feature_2} IS NULL THEN 1 ELSE 0 END) as null_feature2,
    SUM(CASE WHEN {categorical_feature_1} IS NULL THEN 1 ELSE 0 END) as null_cat1
FROM {database}.lr_train_test_split
WHERE train_flag = 1;

-- Optional: Impute missing values
-- Linear regression cannot handle missing values; imputation is required
/*
DROP TABLE IF EXISTS {database}.lr_preprocessed;
CREATE MULTISET TABLE {database}.lr_preprocessed AS (
    SELECT
        {id_column},
        {target_column},
        train_flag,
        COALESCE({numeric_feature_1}, AVG({numeric_feature_1}) OVER()) as {numeric_feature_1},
        COALESCE({numeric_feature_2}, AVG({numeric_feature_2}) OVER()) as {numeric_feature_2},
        COALESCE({categorical_feature_1}, 'UNKNOWN') as {categorical_feature_1}
    FROM {database}.lr_train_test_split
) WITH DATA;
*/

-- =====================================================
-- 6. MULTICOLLINEARITY CHECK
-- =====================================================

-- Check pairwise correlations between numeric features
-- High correlations (>0.8) indicate potential multicollinearity
SELECT
    CAST(CORR({numeric_feature_1}, {numeric_feature_2}) AS DECIMAL(10,4)) as corr_f1_f2
FROM {database}.lr_train_test_split
WHERE train_flag = 1;

-- =====================================================
-- 7. FINAL PREPROCESSING SUMMARY
-- =====================================================

-- Generate preprocessing summary report
SELECT
    'Preprocessing Complete' as status,
    COUNT(*) as total_records,
    SUM(CASE WHEN train_flag = 1 THEN 1 ELSE 0 END) as training_records,
    SUM(CASE WHEN train_flag = 0 THEN 1 ELSE 0 END) as testing_records,
    COUNT(*) - COUNT({target_column}) as missing_targets
FROM {database}.lr_train_test_split;

-- =====================================================
-- Usage Notes:
-- =====================================================
-- 1. Replace placeholders:
--    {database} - Your database name
--    {table_name} - Source table name
--    {id_column} - Unique identifier column
--    {target_column} - Target numeric variable (continuous)
--    {numeric_feature_1}, {numeric_feature_2} - Numeric features
--    {categorical_feature_1} - Categorical features
--
-- 2. Linear regression preprocessing notes:
--    - Linear regression assumes: linearity, normality of residuals,
--      homoscedasticity (constant variance), and no multicollinearity
--    - Feature scaling is recommended when features have very different scales
--    - Categorical features MUST be encoded as dummy/indicator variables
--    - Missing values MUST be handled (imputation or removal)
--    - Check for multicollinearity between predictors (high pairwise correlations)
--    - Consider log-transforming skewed target variables
--
-- 3. Next steps:
--    - Review target distribution (should be approximately normal)
--    - Check feature correlations for multicollinearity
--    - Proceed to model_training.sql
--    - Use lr_train_test_split table for modeling
--
-- =====================================================
