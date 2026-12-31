# Teradata Auto-Correlation Function UAF Configuration

## Function Details
- **UAF Function**: TD_ACF
- **Category**: UAF Time Series
- **Requires Training**: False
- **Framework**: Teradata Unbounded Array Framework (UAF)
- **Invocation**: EXECUTE FUNCTION INTO VOLATILE ART(result_table)

## Correct Syntax

```sql
EXECUTE FUNCTION COLUMNS(OUT_{value_col} AS {value_col}) INTO VOLATILE ART(acf_results)
TD_ACF(
    SERIES_SPEC(
        TABLE_NAME({input_table}),
        SERIES_ID({series_id_col}),
        ROW_AXIS(TIMECODE({time_column})),
        PAYLOAD(FIELDS({value_col}), CONTENT(REAL))
    ),
    FUNC_PARAMS(MAXLAGS({max_lags}), FUNC_TYPE(0), QSTAT(1), DEMEAN(1), ALPHA(0.05))
);
SELECT * FROM acf_results;
```

## Use Cases
- Autocorrelation analysis
- Pattern detection
- Lag dependency identification
- Model diagnostics (checking residual autocorrelation)

## Key Parameters (FUNC_PARAMS)
- **MAXLAGS**: Maximum number of lags to compute. Rule of thumb: min(N/4, 20) where N is series length
- **FUNC_TYPE**: 0 for standard ACF computation
- **QSTAT**: 1 to include Ljung-Box Q-statistics in output, 0 to omit
- **DEMEAN**: 1 to subtract mean before computing, 0 to skip demeaning
- **ALPHA**: Significance level for confidence intervals (e.g., 0.05 for 95% CI)

## SERIES_SPEC Components
- **TABLE_NAME**: The input table containing time series data
- **SERIES_ID**: Column that identifies each distinct time series
- **ROW_AXIS(TIMECODE(...))**: The timestamp column used as time axis
- **PAYLOAD(FIELDS(...), CONTENT(REAL))**: Value column(s) to analyze

## Performance Guidelines
- Regular sampling intervals recommended for accurate ACF
- Adequate data length: at least 4x the MAXLAGS value
- Proper temporal indexing for optimal performance
- Consider data partitioning for very large datasets with many series
