-- =====================================================
-- Data Preprocessing for TD_LogisticRegression
-- =====================================================
-- Purpose: Prepare data for logistic regression classification
-- Operations: Train-test split, encoding, validation
-- =====================================================

-- =====================================================
-- 1. DATA QUALITY VALIDATION
-- =====================================================

-- Check basic data quality
SELECT
    COUNT(*) as total_records,
    COUNT(DISTINCT {id_column}) as unique_ids,
    COUNT({target_column}) as non_null_targets,
    COUNT(DISTINCT {target_column}) as unique_classes,
    CAST((COUNT(*) - COUNT({target_column})) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as target_null_pct
FROM {database}.{table_name};

-- Analyze class distribution
SELECT
    {target_column} as class_label,
    COUNT(*) as count,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() AS DECIMAL(5,2)) as percentage
FROM {database}.{table_name}
WHERE {target_column} IS NOT NULL
GROUP BY {target_column}
ORDER BY count DESC;

-- =====================================================
-- 2. TRAIN-TEST SPLIT
-- =====================================================

-- Create stratified train-test split (70-30)
DROP TABLE IF EXISTS {database}.logreg_train_test_split;
CREATE MULTISET TABLE {database}.logreg_train_test_split AS (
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
FROM {database}.logreg_train_test_split
GROUP BY train_flag
ORDER BY train_flag;

-- Verify class balance in splits
SELECT
    train_flag,
    {target_column} as class_label,
    COUNT(*) as count,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY train_flag) AS DECIMAL(5,2)) as pct_within_split
FROM {database}.logreg_train_test_split
GROUP BY train_flag, {target_column}
ORDER BY train_flag, class_label;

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
FROM {database}.logreg_train_test_split
WHERE train_flag = 1;

-- Check categorical features cardinality
SELECT
    '{categorical_feature_1}' as feature_name,
    COUNT(DISTINCT {categorical_feature_1}) as unique_values,
    COUNT(*) as total_records,
    CAST(COUNT(DISTINCT {categorical_feature_1}) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as cardinality_ratio
FROM {database}.logreg_train_test_split
WHERE train_flag = 1;

-- =====================================================
-- 4. CATEGORICAL ENCODING (if needed)
-- =====================================================

-- One-hot encode categorical variables for logistic regression
-- Logistic regression requires numeric inputs, so categorical features
-- must be encoded as dummy variables

-- Example: Create dummy variables for a categorical feature
/*
DROP TABLE IF EXISTS {database}.logreg_encoded_data;
CREATE MULTISET TABLE {database}.logreg_encoded_data AS (
    SELECT
        t.*,
        CASE WHEN {categorical_feature} = 'category1' THEN 1 ELSE 0 END as cat_category1,
        CASE WHEN {categorical_feature} = 'category2' THEN 1 ELSE 0 END as cat_category2,
        CASE WHEN {categorical_feature} = 'category3' THEN 1 ELSE 0 END as cat_category3
    FROM {database}.logreg_train_test_split t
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
FROM {database}.logreg_train_test_split
WHERE train_flag = 1;

-- Optional: Impute missing values
-- Logistic regression cannot handle missing values; imputation is required
/*
DROP TABLE IF EXISTS {database}.logreg_preprocessed;
CREATE MULTISET TABLE {database}.logreg_preprocessed AS (
    SELECT
        {id_column},
        {target_column},
        train_flag,
        COALESCE({numeric_feature_1}, AVG({numeric_feature_1}) OVER()) as {numeric_feature_1},
        COALESCE({numeric_feature_2}, AVG({numeric_feature_2}) OVER()) as {numeric_feature_2},
        COALESCE({categorical_feature_1}, 'UNKNOWN') as {categorical_feature_1}
    FROM {database}.logreg_train_test_split
) WITH DATA;
*/

-- =====================================================
-- 6. FEATURE SCALING (RECOMMENDED)
-- =====================================================

-- Feature scaling is important for logistic regression convergence
-- Standardize numeric features to have mean=0, stddev=1
/*
DROP TABLE IF EXISTS {database}.logreg_scaled_data;
CREATE MULTISET TABLE {database}.logreg_scaled_data AS (
    SELECT
        {id_column},
        {target_column},
        train_flag,
        ({numeric_feature_1} - AVG({numeric_feature_1}) OVER()) / NULLIFZERO(STDDEV({numeric_feature_1}) OVER()) as {numeric_feature_1}_scaled,
        ({numeric_feature_2} - AVG({numeric_feature_2}) OVER()) / NULLIFZERO(STDDEV({numeric_feature_2}) OVER()) as {numeric_feature_2}_scaled
    FROM {database}.logreg_train_test_split
) WITH DATA;
*/

-- =====================================================
-- 7. MULTICOLLINEARITY CHECK
-- =====================================================

-- Check pairwise correlations between numeric features
-- High correlations (>0.8) indicate potential multicollinearity
SELECT
    CAST(CORR({numeric_feature_1}, {numeric_feature_2}) AS DECIMAL(10,4)) as corr_f1_f2
FROM {database}.logreg_train_test_split
WHERE train_flag = 1;

-- =====================================================
-- 8. FINAL PREPROCESSING SUMMARY
-- =====================================================

-- Generate preprocessing summary report
SELECT
    'Preprocessing Complete' as status,
    COUNT(*) as total_records,
    SUM(CASE WHEN train_flag = 1 THEN 1 ELSE 0 END) as training_records,
    SUM(CASE WHEN train_flag = 0 THEN 1 ELSE 0 END) as testing_records,
    COUNT(DISTINCT {target_column}) as num_classes,
    COUNT(*) - COUNT({target_column}) as missing_targets
FROM {database}.logreg_train_test_split;

-- =====================================================
-- Usage Notes:
-- =====================================================
-- 1. Replace placeholders:
--    {database} - Your database name
--    {table_name} - Source table name
--    {id_column} - Unique identifier column
--    {target_column} - Target classification variable
--    {numeric_feature_1}, {numeric_feature_2} - Numeric features
--    {categorical_feature_1} - Categorical features
--
-- 2. Logistic regression preprocessing notes:
--    - Feature scaling IS important for logistic regression convergence
--    - Categorical features MUST be encoded as dummy/indicator variables
--    - Missing values MUST be handled (imputation or removal)
--    - Check for multicollinearity between predictors
--    - Class imbalance should be addressed if severe (consider oversampling
--      or adjusting the classification threshold)
--    - Logistic regression assumes a linear relationship between features
--      and the log-odds of the target
--
-- 3. Next steps:
--    - Review class distribution and balance
--    - Scale numeric features if they have very different ranges
--    - Proceed to model_training.sql
--    - Use logreg_train_test_split table for modeling
--
-- =====================================================
