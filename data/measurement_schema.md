# DC measurement CSV schema

Required columns:
- `measurement_type`: `transfer` (sweep VGS at fixed VDS) or `output` (sweep VDS at fixed VGS)
- `vgs_v`: measured gate-source voltage in volts
- `vds_v`: measured drain-source voltage in volts
- `id_a`: measured drain current in amperes

Optional columns such as `temperature_c`, `device_id`, `instrument`, `date_utc`, and `notes` may be added; v0.3 currently preserves none of them in the fit report. Keep raw data immutable and record instrument calibration and device conditions separately.

Use SI units. Include both transfer and output curves, multiple points in each, and avoid mixing devices or temperatures in one fit. Do not use synthetic/example data for device claims.
