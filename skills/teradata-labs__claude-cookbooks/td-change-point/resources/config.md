# Teradata Change Point Detection Configuration

## Function Details
- **MLE Function**: ChangePointDetection
- **Category**: Time Series Analysis
- **Requires Training**: False
- **Framework**: Teradata Machine Learning Engine (MLE)

## Use Cases
- Structural break detection
- Change point analysis
- Regime changes
- Anomaly detection

## Key Parameters
- **TargetColumn**: Numeric column to analyze for change points
- **SegmentationMethod**: Statistical model for segments ('normal_distribution', 'poisson', etc.)
- **SearchMethod**: Algorithm for locating change points ('binary', 'linear')
- **MaxChangeNum**: Maximum number of change points to detect
- **Penalty**: Information criterion for model selection ('BIC', 'AIC')
- **OutputOption**: Output format ('changepoint', 'segment', 'verbose')

## MLE SQL Pattern

```sql
SELECT * FROM ChangePointDetection (
    ON {database}.{table} AS InputTable
    PARTITION BY {series_id_column}
    ORDER BY {time_column}
    USING
    TargetColumn('{value_column}')
    SegmentationMethod('normal_distribution')
    SearchMethod('binary')
    MaxChangeNum(10)
    Penalty('BIC')
    OutputOption('changepoint')
) AS dt;
```

## MLE-Specific Considerations
- PARTITION BY enables parallel processing across series
- ORDER BY must use a temporal column for proper time series ordering
- Table operator pattern: ON...PARTITION BY...ORDER BY...USING
- Results can be persisted with CREATE TABLE AS (SELECT * FROM ...)

## Performance Guidelines
- Use PARTITION BY on series ID for parallel AMP processing
- Ensure time column has proper indexing
- Consider data partitioning for very large datasets
- Test with subset before full execution
