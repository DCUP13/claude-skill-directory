# MLE Data Template for Teradata Change Point Detection

## Required Data Structure

### Time Series Table Structure
```sql
CREATE TABLE example_timeseries (
    series_id VARCHAR(50),
    timestamp_col TIMESTAMP,
    value_col FLOAT
);
```

### MLE Input Requirements
- **Series ID column**: Grouping column for PARTITION BY (enables parallel processing)
- **Time column**: Temporal column for ORDER BY (defines time series ordering)
- **Value column**: Numeric column to analyze for change points
- **Regular Sampling**: Consistent time intervals (recommended for best results)
- **Data Quality**: Clean, validated time series data

### Sample Data Format
```sql
INSERT INTO example_timeseries VALUES
('sensor_001', '2024-01-01 00:00:00', 23.5),
('sensor_001', '2024-01-01 01:00:00', 24.1),
('sensor_001', '2024-01-01 02:00:00', 23.8),
('sensor_002', '2024-01-01 00:00:00', 45.2),
('sensor_002', '2024-01-01 01:00:00', 46.0),
('sensor_002', '2024-01-01 02:00:00', 45.7);
```

## MLE Processing Notes
- PARTITION BY series_id enables parallel detection across multiple series
- ORDER BY timestamp_col ensures correct temporal ordering within each partition
- Value column must be numeric (FLOAT, DECIMAL, INTEGER)
- Missing values should be handled before running ChangePointDetection
- Consider time zone consistency across data
