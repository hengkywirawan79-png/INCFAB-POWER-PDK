# Model validation scorecard CSV schema

Required columns: `metric,condition_id,measured,simulated,unit`.

- `metric`: named scalar characteristic, e.g. `rds_on`, `vth_at_reference_current`, `coss_at_25v`, `eon_windowed`.
- `condition_id`: unique matched condition within each metric. It should encode or reference temperature, bias, load, gate drive, fixture, package and test method.
- `measured`, `simulated`: finite numeric values in the declared unit.
- `unit`: consistent unit for every row of a given metric.

The scorecard reports MAE, RMSE, maximum absolute error, MAPE (excluding near-zero measured references), and RMSE normalized by the measured span. A zero-span metric has undefined NRMSE.

Optional `--max-nrmse-pct` applies a user-reviewed numerical threshold. A threshold pass is only a numerical screening result, not engineering qualification. Do not combine metrics with different units under one metric name. Inputs must be paired under equivalent documented physical test conditions.

This schema does not carry uncertainty, sample weighting, waveform data, de-embedding metadata or calibration provenance. Preserve those in a separate test record. Synthetic fixtures are software tests only; no measured silicon is implied.
