-- =====================================================
-- TD_DFFT - Apply FFT
-- =====================================================
-- Purpose: Transform time series to frequency domain
-- Function: TD_DFFT
-- Note: This is a transformation, not model training
-- =====================================================

-- Apply FFT
DROP TABLE IF EXISTS {database}.dfft_output;
CREATE MULTISET TABLE {database}.dfft_output AS (
    -- Use EXECUTE FUNCTION syntax:
-- EXECUTE FUNCTION INTO VOLATILE ART(dfft_results)
-- TD_DFFT(
--     SERIES_SPEC(TABLE_NAME(input_table), SERIES_ID(id_col),
--         ROW_AXIS(TIMECODE(time_col)),
--         PAYLOAD(FIELDS(value_col), CONTENT(REAL))),
--     FUNC_PARAMS(-- Configure FFT-specific parameters)
-- );
-- SELECT * FROM dfft_results
) WITH DATA;

-- View FFT results (magnitude spectrum)
SELECT
    frequency_bin,
    CAST(real_part AS DECIMAL(12,6)) as real,
    CAST(imaginary_part AS DECIMAL(12,6)) as imag,
    CAST(SQRT(real_part*real_part + imaginary_part*imaginary_part) AS DECIMAL(12,6)) as magnitude,
    CAST(ATAN2(imaginary_part, real_part) AS DECIMAL(12,6)) as phase
FROM {database}.dfft_output
ORDER BY frequency_bin
LIMIT 50;

-- Power spectrum (squared magnitude)
SELECT
    frequency_bin,
    CAST(POWER(SQRT(real_part*real_part + imaginary_part*imaginary_part), 2) AS DECIMAL(12,6)) as power
FROM {database}.dfft_output
ORDER BY frequency_bin
LIMIT 50;

-- Dominant frequencies (highest power)
SELECT TOP 10
    frequency_bin,
    CAST(POWER(SQRT(real_part*real_part + imaginary_part*imaginary_part), 2) AS DECIMAL(12,6)) as power,
    'Dominant frequency component' as interpretation
FROM {database}.dfft_output
WHERE frequency_bin > 0  -- Exclude DC component
ORDER BY power DESC;

-- FFT summary
SELECT
    'FFT Analysis Summary' as summary_type,
    COUNT(*) as n_frequency_bins,
    (SELECT COUNT(*) FROM {database}.dfft_input) as n_time_points,
    MAX(POWER(SQRT(real_part*real_part + imaginary_part*imaginary_part), 2)) as max_power
FROM {database}.dfft_output;
-- =====================================================
