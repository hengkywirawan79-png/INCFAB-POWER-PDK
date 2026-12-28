# INCFAB Power PDK v0.5

**Status:** experimental compact-model and measurement-analysis framework. Not a foundry PDK; not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- N-channel silicon power MOSFET research target using ngspice's generic VDMOS model.
- 60 V is a project target label, not a verified breakdown rating.
- Existing baseline model-card values remain illustrative and uncalibrated.

## v0.3 DC extraction
- `scripts/fit_dc_parameters.py`: square-law approximation fit for VTO, beta and lambda.
- `data/measurement_schema.md`: DC CSV schema; example DC data is synthetic only.

## v0.4 measurement analysis
- `scripts/analyze_power_measurements.py`: RDS(on), Ciss/Coss/Crss, gate-charge, diode-forward and reverse-recovery measurement analysis.
- `data/power_measurement_schema.md`: input schema; example power data is synthetic only.

## v0.5 VDMOS candidate generator
- `scripts/generate_vdmos_candidate.py`: validates an explicit ngspice VDMOS parameter configuration and renders a candidate model library.
- `data/vdmos_candidate.schema.md`: configuration contract and engineering boundary.
- `data/example_vdmos_candidate.json`: synthetic software fixture only.
- `tests/test_generate_vdmos_candidate.py`: validation and rendering tests.

Run:
```sh
python scripts/generate_vdmos_candidate.py data/example_vdmos_candidate.json --out generated/candidate.lib
python -m unittest discover -s tests -v
```

**Critical distinction:** the generator does not convert square-law coefficients or measurement summaries into VDMOS parameters. VDMOS parameter extraction requires model-specific fitting, ngspice simulation, measured datasets and validation against held-out curves. The generator emits a candidate only after explicit engineering review is recorded in the configuration.

## Existing ngspice regression
Install ngspice and run `sh scripts/run_regression.sh`.

## Qualification boundary
No measured silicon calibration is included. Synthetic files test software only. No verified DRC/LVS, PEX, process recipe, SOA, thermal/reliability qualification or fabrication data is included.

## License
Apache-2.0 for original repository contents.
