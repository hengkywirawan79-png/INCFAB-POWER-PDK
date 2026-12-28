# VDMOS candidate configuration

The generator accepts JSON with:
- `schema_version`: currently `1.0`
- `model_name`: SPICE-safe model identifier
- `approval`: must be `engineering_reviewed` after independent review
- `provenance`: device_id, temperature_c, data_status and source
- `parameters`: explicit ngspice VDMOS parameters

The generator validates supported parameter names, numeric bounds and selected relationships, then emits a candidate `.lib`. It does **not** infer VDMOS values from the v0.3 square-law fit or v0.4 measurement summary. Those models are not mathematically interchangeable. It also does not prove that a parameter set matches measured silicon.

The committed example config is explicitly synthetic. Do not use it as a real-device model. Preserve raw measurement files and calibration reports alongside any reviewed candidate configuration.
