-- =====================================================
-- TD_ARIMAESTIMATE - Parameter Optimization
-- =====================================================
-- Purpose: Optimize ARIMA (p,d,q) and seasonal parameters
-- Function: TD_ARIMAESTIMATE with grid search
-- Framework: Teradata Unbounded Array Framework (UAF)
-- Syntax: EXECUTE FUNCTION INTO VOLATILE ART(...)
-- =====================================================

-- PREREQUISITE: Run uaf_data_preparation.sql first

-- This script tests multiple ARIMA configurations to find optimal parameters
-- using AIC and BIC for model selection

-- INSTRUCTIONS:
-- 1. Replace {USER_DATABASE}, {USER_TABLE}, {TIME_COLUMN},
--    {SERIES_ID_COLUMN}, {VALUE_COLUMN} with your values
-- 2. Adjust parameter ranges based on ACF/PACF analysis
-- 3. Review model comparison results
-- 4. Select best model based on AIC/BIC

-- ============================================================================
-- STEP 1: Test Non-Seasonal ARIMA Models
-- ============================================================================

-- ARIMA(0,1,1) - Simple MA model with first-order differencing
EXECUTE FUNCTION INTO VOLATILE ART(arima_011)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(0,1,1)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(0,1,1)' as model, * FROM arima_011 WHERE ROW_I = 0;

-- ARIMA(1,1,0) - Simple AR model with first-order differencing
EXECUTE FUNCTION INTO VOLATILE ART(arima_110)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(1,1,0)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(1,1,0)' as model, * FROM arima_110 WHERE ROW_I = 0;

-- ARIMA(1,1,1) - Mixed ARMA model with first-order differencing
EXECUTE FUNCTION INTO VOLATILE ART(arima_111)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(1,1,1)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(1,1,1)' as model, * FROM arima_111 WHERE ROW_I = 0;

-- ARIMA(2,1,1) - Higher order AR component
EXECUTE FUNCTION INTO VOLATILE ART(arima_211)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(2,1,1)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(2,1,1)' as model, * FROM arima_211 WHERE ROW_I = 0;

-- ARIMA(1,1,2) - Higher order MA component
EXECUTE FUNCTION INTO VOLATILE ART(arima_112)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(1,1,2)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(1,1,2)' as model, * FROM arima_112 WHERE ROW_I = 0;

-- ARIMA(2,1,2) - Comprehensive ARMA model
EXECUTE FUNCTION INTO VOLATILE ART(arima_212)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(2,1,2)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'ARIMA(2,1,2)' as model, * FROM arima_212 WHERE ROW_I = 0;

-- ============================================================================
-- STEP 2: Test Seasonal ARIMA Models (if seasonal pattern detected)
-- ============================================================================

-- SARIMA(1,1,1)(1,1,1,12) - Monthly seasonality
EXECUTE FUNCTION INTO VOLATILE ART(sarima_111_12)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(1,1,1)),
        SEASONAL(MODEL_ORDER(1,1,1), PERIOD(12)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'SARIMA(1,1,1)(1,1,1,12)' as model, * FROM sarima_111_12 WHERE ROW_I = 0;

-- SARIMA(0,1,1)(0,1,1,12) - Seasonal MA model (airline model)
EXECUTE FUNCTION INTO VOLATILE ART(sarima_011_12)
TD_ARIMAESTIMATE(
    SERIES_SPEC(
        TABLE_NAME({USER_DATABASE}.{USER_TABLE}),
        ROW_AXIS(TIMECODE({TIME_COLUMN})),
        SERIES_ID({SERIES_ID_COLUMN}),
        PAYLOAD(FIELDS({VALUE_COLUMN}), CONTENT(REAL))
    ),
    FUNC_PARAMS(
        NONSEASONAL(MODEL_ORDER(0,1,1)),
        SEASONAL(MODEL_ORDER(0,1,1), PERIOD(12)),
        ALGORITHM(MLE),
        FIT_METRICS(1),
        COEFF_STATS(1),
        MAX_ITERATIONS(100)
    )
);

SELECT 'SARIMA(0,1,1)(0,1,1,12)' as model, * FROM sarima_011_12 WHERE ROW_I = 0;

-- ============================================================================
-- STEP 3: Model Selection Guidance
-- ============================================================================

-- Compare fit statistics (AIC/BIC) from the ROW_I = 0 results above
-- Lower AIC/BIC indicates better model
-- Use the best model configuration for TD_ARIMAVALIDATE and TD_ARIMAFORECAST

SELECT
    'Model Selection Guidance' as guideline_type,
    'Compare AIC values from each model fit statistics row (ROW_I = 0)' as criterion,
    'Lower AIC indicates better balance of fit and complexity' as interpretation,
    'Select model with lowest AIC, then validate with TD_ARIMAVALIDATE' as recommendation;

-- ============================================================================
-- PARAMETER OPTIMIZATION CHECKLIST:
-- ============================================================================
/*
[] Multiple ARIMA specifications tested via EXECUTE FUNCTION INTO VOLATILE ART
[] Fit statistics compared across models (ROW_I = 0 rows)
[] Seasonal models tested (if applicable)
[] Best model identified based on information criteria
[] Ready to proceed with selected model to TD_ARIMAVALIDATE
*/
-- =====================================================
