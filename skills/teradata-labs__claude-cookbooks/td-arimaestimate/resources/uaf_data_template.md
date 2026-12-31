# UAF Data Template for Teradata ARIMA Parameter Estimation

## Required Data Structure

UAF functions reference tables directly via SERIES_SPEC. Your input table needs:

1. **Time column** (TIMESTAMP or DATE) - used in ROW_AXIS(TIMECODE(...))
2. **Series ID column** (VARCHAR or INTEGER) - used in SERIES_ID(...)
3. **Value column** (FLOAT, DECIMAL, or INTEGER) - used in PAYLOAD(FIELDS(...))

### Time Series Table Structure
```sql
CREATE TABLE my_database.sensor_readings (
    reading_time TIMESTAMP,
    sensor_id VARCHAR(50),
    temperature FLOAT
);
```

### Sample Data Format
```sql
INSERT INTO my_database.sensor_readings VALUES
('2024-01-01 00:00:00', 'sensor_001', 23.5),
('2024-01-01 01:00:00', 'sensor_001', 24.1),
('2024-01-01 02:00:00', 'sensor_001', 23.8),
('2024-01-01 00:00:00', 'sensor_002', 18.2),
('2024-01-01 01:00:00', 'sensor_002', 18.9),
('2024-01-01 02:00:00', 'sensor_002', 18.5);
```

### Corresponding UAF Call
```sql
EXECUTE FUNCTION INTO VOLATILE ART(arima_results)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME(my_database.sensor_readings),
        ROW_AXIS(TIMECODE(reading_time)),
        SERIES_ID(sensor_id),
        PAYLOAD(FIELDS(temperature), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(1,1,1)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        RESIDUALS(1)
    )
);

SELECT * FROM arima_results;
```

## UAF Processing Notes
- The source table is referenced directly in TABLE_NAME() - no intermediate table needed
- Multiple series (identified by SERIES_ID) are processed in parallel
- Results are stored in volatile ART tables (session-scoped)
- Time column must have consistent intervals within each series
- Value column must be numeric (REAL content type)
- Missing values should be handled before calling the function
- Consider time zone consistency across data
