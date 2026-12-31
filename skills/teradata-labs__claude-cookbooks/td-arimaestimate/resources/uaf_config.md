# Teradata ARIMA Parameter Estimation UAF Configuration

## Function Details
- **UAF Function**: TD_ARIMAESTIMATE
- **Category**: UAF Time Series
- **Requires Training**: True
- **Framework**: Teradata Unbounded Array Framework (UAF)

## UAF Syntax

UAF functions use `EXECUTE FUNCTION INTO VOLATILE ART(...)` syntax, **not** `SELECT * FROM function(ON table USING ...)`.

### Basic Non-Seasonal ARIMA
```sql
EXECUTE FUNCTION INTO VOLATILE ART(arima_est_results)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME(database_name.table_name),
        ROW_AXIS(TIMECODE(time_column)),
        SERIES_ID(series_id_column),
        PAYLOAD(FIELDS(value_column), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(p, d, q)),
        ALGORITHM(MLE),
        CONSTANT(1),
        FIT_PERCENTAGE(80),
        FIT_METRICS(1),
        COEFF_STATS(1),
        RESIDUALS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT * FROM arima_est_results;
```

### Seasonal ARIMA
```sql
EXECUTE FUNCTION INTO VOLATILE ART(sarima_est_results)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME(database_name.table_name),
        ROW_AXIS(TIMECODE(time_column)),
        SERIES_ID(series_id_column),
        PAYLOAD(FIELDS(value_column), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(p, d, q)),
        SEASONAL(MODEL_ORDER(P, D, Q), PERIOD(s)),
        ALGORITHM(MLE),
        CONSTANT(1),
        FIT_PERCENTAGE(80),
        FIT_METRICS(1),
        COEFF_STATS(1),
        RESIDUALS(1),
        MAX_ITERATIONS(100)
    )
);
```

### Chaining to TD_ARIMAVALIDATE (via ART_SPEC)
```sql
EXECUTE FUNCTION INTO VOLATILE ART(arima_val_results)
TD_ARIMAVALIDATE(
    ART_SPEC(TABLE_NAME(arima_est_results)),
    FUNC_PARAMS(
        FIT_METRICS(1),
        RESIDUALS(1)
    )
);
```

## Use Cases
- ARIMA parameter estimation
- Seasonal model fitting
- Box-Jenkins methodology
- Time series modeling

## Key Parameters
- **NONSEASONAL(MODEL_ORDER(p, d, q))**: Non-seasonal ARIMA orders
  - **p**: Autoregressive order (0-5 typical, use PACF to determine)
  - **d**: Differencing order (0-2 typical, use stationarity tests)
  - **q**: Moving average order (0-5 typical, use ACF to determine)
- **SEASONAL(MODEL_ORDER(P, D, Q), PERIOD(s))**: Seasonal ARIMA orders
  - **P**: Seasonal AR order
  - **D**: Seasonal differencing order
  - **Q**: Seasonal MA order
  - **s**: Seasonal period (e.g., 12 for monthly, 7 for daily)
- **ALGORITHM(MLE)**: Estimation algorithm (MLE = Maximum Likelihood Estimation)
- **CONSTANT(1)**: Include constant/intercept term (1=yes, 0=no)
- **FIT_PERCENTAGE(80)**: Percentage of data used for fitting (rest for validation)
- **FIT_METRICS(1)**: Include fit statistics (AIC, BIC, etc.) in output
- **COEFF_STATS(1)**: Include coefficient statistics in output
- **RESIDUALS(1)**: Include residuals in output
- **MAX_ITERATIONS(100)**: Maximum iterations for convergence

## SERIES_SPEC Parameters
- **TABLE_NAME(db.table)**: Source data table
- **ROW_AXIS(TIMECODE(col))**: Time column for temporal indexing
- **SERIES_ID(col)**: Column identifying distinct time series
- **PAYLOAD(FIELDS(col), CONTENT(REAL))**: Value column(s) and data type

## Performance Guidelines
- Regular sampling intervals recommended
- Minimum 50 observations per series for reliable estimation
- Use FIT_PERCENTAGE to split data for in-sample/out-of-sample evaluation
- Results stored in volatile ART tables (session-scoped)
- Chain to TD_ARIMAVALIDATE and TD_ARIMAFORECAST via ART_SPEC
