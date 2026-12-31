-- =====================================================
-- Hierarchical Clustering - Model Training Script
-- =====================================================
-- Purpose: Perform hierarchical (agglomerative) clustering
-- Input: Scaled numeric data
-- Output: Cluster assignments and dendrogram
-- =====================================================

-- Step 1: Verify data exists
SELECT 'Data Summary' as check_type, COUNT(*) as total_records
FROM {database}.hclust_scaled_data;

-- Step 2: Train hierarchical clustering model
DROP TABLE IF EXISTS {database}.hclust_model_out;
CREATE MULTISET TABLE {database}.hclust_model_out AS (
    SELECT * FROM TD_HierarchicalClustering (
        ON {database}.hclust_scaled_data AS InputTable
        USING
        InputColumns ({scaled_feature_columns})
        Linkage ('WARD')
        DistanceMethod ('EUCLIDEAN')
        MaxClusters ({k_value})
        Dendrogram ('true')
    ) as dt
) WITH DATA;

-- Step 3: View dendrogram / merge history
SELECT * FROM {database}.hclust_model_out
ORDER BY merge_level;

-- Step 4: View cluster assignments
SELECT cluster_id, COUNT(*) as cluster_size
FROM {database}.hclust_model_out
WHERE result_type = 'assignment'
GROUP BY cluster_id
ORDER BY cluster_size DESC;

-- Step 5: Calculate cluster statistics
SELECT
    cluster_id,
    COUNT(*) as size,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() AS DECIMAL(5,2)) as percentage
FROM {database}.hclust_model_out
WHERE result_type = 'assignment'
GROUP BY cluster_id
ORDER BY cluster_id;

-- =====================================================
-- Usage Notes:
-- =====================================================
-- Parameters for TD_HierarchicalClustering:
--   Linkage: Merge strategy for clusters
--     - 'WARD': Minimizes within-cluster variance (most common)
--     - 'SINGLE': Nearest-neighbor (minimum distance between clusters)
--     - 'COMPLETE': Farthest-neighbor (maximum distance between clusters)
--     - 'AVERAGE': Average distance between all pairs across clusters
--   DistanceMethod: How to measure distance between points
--     - 'EUCLIDEAN': Standard straight-line distance
--     - 'MANHATTAN': Sum of absolute differences
--     - 'COSINE': Angle-based similarity (good for text/sparse data)
--   MaxClusters: Maximum number of clusters to produce
--   Dendrogram: Whether to output the merge tree ('true'/'false')
--
-- Next: Proceed to evaluation.sql
-- =====================================================
