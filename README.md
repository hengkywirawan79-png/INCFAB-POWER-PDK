# INCFAB Power PDK v0.4

**Status:** experimental compact-model and measurement-analysis framework. Not a foundry PDK; not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- N-channel silicon power MOSFET research target using ngspice's generic VDMOS model.
- 60 V is a project target label, not a verified breakdown rating.
- Existing v0.2 VDMOS parameters remain illustrative and uncalibrated.

## v0.3 DC extraction
- `scripts/fit_dc_parameters.py`: square-law DC approximation fit for VTO, beta and lambda.
- `data/measurement_schema.md`: DC CSV schema; `data/example_synthetic_dc.csv` is synthetic only.

## v0.4 measured power-device analysis
- `scripts/analyze_power_measurements.py`: analyzes RDS(on), Ciss/Coss/Crss curves, gate-charge points, diode forward I-V and reverse-recovery current integration.
- `data/power_measurement_schema.md`: input schema and test metadata guidance.
- `data/example_synthetic_power.csv`: synthetic software fixture only.
- `tests/test_analyze_power_measurements.py`: unit tests.

Run:
```sh
python scripts/analyze_power_measurements.py data/example_synthetic_power.csv --out power_report.json
python -m unittest discover -s tests -v
```

The analyzer does not fit nonlinear capacitance model coefficients, infer Miller plateau boundaries, de-embed fixture parasitics, or automatically rewrite the ngspice VDMOS card. Reverse-recovery charge is an absolute-current integral over the supplied time window; its meaning depends on the test setup and integration window. The v0.3 square-law fit is not directly interchangeable with VDMOS parameters.

## Existing ngspice regression
Install ngspice and run `sh scripts/run_regression.sh`.

## Qualification boundary
All model-card values remain illustrative. Synthetic CSV files test software only and are not silicon data. Real model extraction requires traceable measurements, device identity, temperature, instrument calibration, repeatability, parasitic de-embedding and independent validation. No verified DRC/LVS, PEX, process recipe, safe-operating-area or fabrication data is included.

## License
Apache-2.0 for original repository contents.
