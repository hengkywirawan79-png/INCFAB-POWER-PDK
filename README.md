# INCFAB Power PDK v0.6

**Status:** experimental compact-model, measurement-analysis and ngspice calibration framework. Not a foundry PDK; not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- N-channel silicon power MOSFET research target using ngspice VDMOS.
- 60 V is a project target label, not a verified breakdown rating.
- Baseline model values remain illustrative and uncalibrated.

## v0.3–v0.5
- DC square-law extraction scaffold: `scripts/fit_dc_parameters.py`.
- Power measurement analyzer: `scripts/analyze_power_measurements.py`.
- Explicit VDMOS candidate card generator: `scripts/generate_vdmos_candidate.py`.
- Synthetic fixtures are software tests only; they are not silicon data.

## v0.6 ngspice-in-the-loop DC calibration
- `scripts/calibrate_vdmos_dc.py`: bounded black-box optimization against measured transfer and output points using repeated ngspice operating-point simulations.
- Fits VTO, KP, RD and RS; other VDMOS parameters remain fixed.
- Requires a reviewed starting configuration, measured-data provenance and explicit parameter bounds.
- `tests/test_calibrate_vdmos_dc.py`: unit tests for netlist construction, current parsing and optimizer bounds.

Run:
```sh
python -m unittest discover -s tests -v
python scripts/calibrate_vdmos_dc.py measured_dc.csv reviewed_device_config.json --out dc_calibration_report.json
```

The calibration script requires ngspice on PATH. It does not rewrite model libraries. Validate fitted parameters against held-out measured curves and independent test conditions before engineering use.

## Existing ngspice regression
Install ngspice and run `sh scripts/run_regression.sh`.

## Qualification boundary
No measured silicon calibration is included in this repository. No verified DRC/LVS, PEX, process recipe, SOA, thermal/reliability qualification or fabrication data is included.



## v0.7 empirical power-curve fitting
- `scripts/fit_power_curves.py`: fits empirical Ciss/Coss/Crss voltage curves with a bounded power-law model and estimates body-diode IS/N from forward I-V points at one temperature.
- `tests/test_fit_power_curves.py`: synthetic recovery, temperature-consistency and fixture integration tests.
- `data/power_curve_fit.schema.md`: input requirements, methods and mapping limitations.

Run:
```sh
python scripts/fit_power_curves.py data/example_synthetic_power.csv --out power_curve_fit.json
python -m unittest discover -s tests -v
```

These are empirical candidate fits, not validated compact-model parameters. Ciss/Coss/Crss can contain overlapping device capacitances and must not be blindly mapped to CJO. Diode IS/N fitting excludes series resistance and high-current effects. The checked-in fixture is synthetic. No measured silicon calibration or qualification is claimed.

## License
Apache-2.0 for original repository contents.
